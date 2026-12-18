"""Product PostgreSQL oracles for the PARTIAL_RESULT attempt pair (WP-M5-03 S3a).

Every constraint case is an UPDATE from a real REQUESTED attempt (or an INSERT of a REQUESTED copy), never a plain
INSERT of a terminal row. The 0008 trigger rejects a terminal INSERT and a non-REQUESTED UPDATE with SQLSTATE 23514, so
such a case would pass with no constraint at all. Every expected rejection therefore also asserts the constraint name
that PostgreSQL reports. The trigger error carries no constraint name.

Each case runs inside a rolled-back savepoint. Nothing here commits.
"""

from contextlib import contextmanager
from itertools import product
import unittest

from django.core.management import call_command
from django.db import IntegrityError, connection, transaction

CONSTRAINT = "extract_attempt_lifecycle"
TABLE = "identity_extractionattempt"
MIGRATION = "0017_extraction_partial_result"
PREDECESSOR = "0016_finding"
REFUSED = "Partial extraction results exist; reversal refused"
DIGEST = "a" * 64

# Set by the runner before any case runs.
STATE = {"attempt": None, "grant": None, "before_def": None, "after_def": None}


class _Rollback(Exception):
    pass


@contextmanager
def rolled_back():
    try:
        with transaction.atomic():
            yield
            raise _Rollback
    except _Rollback:
        pass


def old_rule(state, revision, source_state, failure_code, has_grant, digest):
    """The lifecycle constraint at 0016, written independently of the SQL."""
    if state == "REQUESTED":
        return (revision, source_state, failure_code, has_grant, digest) == (1, "UNCHECKED", "", False, "")
    if state == "COMPLETED":
        return (revision, source_state, failure_code, has_grant) == (2, "VERIFIED", "", True) and digest != ""
    if state == "FAILED":
        return (revision == 2 and has_grant and digest == ""
                and (source_state, failure_code) in {("UNAVAILABLE", "SOURCE_UNAVAILABLE"),
                                                     ("VERIFIED", "INVALID_RESULT")})
    return False


def new_rule(state, revision, source_state, failure_code, has_grant, digest):
    """The lifecycle constraint at 0017: the old rule plus exactly one pair."""
    return old_rule(state, revision, source_state, failure_code, has_grant, digest) or (
        state == "FAILED" and revision == 2 and has_grant and digest == ""
        and (source_state, failure_code) == ("VERIFIED", "PARTIAL_RESULT"))


def definition():
    with connection.cursor() as cursor:
        cursor.execute("SELECT pg_get_constraintdef(oid) FROM pg_constraint WHERE conrelid = %s::regclass AND conname = %s",
                       [TABLE, CONSTRAINT])
        rows = cursor.fetchall()
    return [row[0] for row in rows]


def snapshot():
    with connection.cursor() as cursor:
        cursor.execute(f"SELECT * FROM {TABLE} ORDER BY id")
        return cursor.fetchall()


def update(state, revision, source_state, failure_code, grant, digest, row=None):
    with connection.cursor() as cursor:
        cursor.execute(
            f"UPDATE {TABLE} SET state=%s, revision=%s, source_state=%s, failure_code=%s, result_grant_id=%s, "
            "result_digest=%s WHERE id=%s",
            [state, revision, source_state, failure_code, STATE["grant"] if grant else None, digest,
             row or STATE["attempt"]])
        return cursor.rowcount


def insert(state, revision, source_state, failure_code, grant, digest):
    """Insert a copy of the REQUESTED attempt with a new id and the given lifecycle columns; return the new id."""
    with connection.cursor() as cursor:
        columns = [column.name for column in connection.introspection.get_table_description(cursor, TABLE)]
        overrides = {"id": ("gen_random_uuid()", []), "state": ("%s", [state]), "revision": ("%s", [revision]),
                     "source_state": ("%s", [source_state]), "failure_code": ("%s", [failure_code]),
                     "result_grant_id": ("%s", [STATE["grant"] if grant else None]), "result_digest": ("%s", [digest])}
        expressions, params = [], []
        for column in columns:
            if column in overrides:
                expressions.append(overrides[column][0])
                params += overrides[column][1]
            else:
                expressions.append(connection.ops.quote_name(column))
        cursor.execute(
            f"INSERT INTO {TABLE} ({', '.join(connection.ops.quote_name(c) for c in columns)}) "
            f"SELECT {', '.join(expressions)} FROM {TABLE} WHERE id = %s RETURNING id",
            [*params, STATE["attempt"]])
        return cursor.fetchone()[0]


def verdict(action):
    """'accepted', or the name of the constraint that rejected it ('<unnamed>' for a trigger error)."""
    try:
        with rolled_back():
            action()
    except IntegrityError as exc:
        diag = getattr(exc.__cause__, "diag", None)
        return getattr(diag, "constraint_name", None) or "<unnamed>"
    return "accepted"


def try_update(*args):
    def action():
        if update(*args) != 1:
            raise AssertionError("The proof row was not updated")
    return verdict(action)


def try_insert(*args):
    return verdict(lambda: insert(*args))


class PartialResultCases(unittest.TestCase):
    def test_new_pair_accepted(self):
        def action():
            self.assertEqual(update("FAILED", 2, "VERIFIED", "PARTIAL_RESULT", True, ""), 1)
            with connection.cursor() as cursor:
                cursor.execute(f"SELECT state, revision, source_state, failure_code, result_digest, "
                               f"result_grant_id FROM {TABLE} WHERE id = %s", [STATE["attempt"]])
                self.assertEqual(cursor.fetchone(), ("FAILED", 2, "VERIFIED", "PARTIAL_RESULT", "", STATE["grant"]))
        self.assertEqual(verdict(action), "accepted")

    def test_partial_result_rejected_in_every_other_combination(self):
        cases = {
            "wrong source_state UNAVAILABLE": ("FAILED", 2, "UNAVAILABLE", "PARTIAL_RESULT", True, ""),
            "wrong source_state UNCHECKED": ("FAILED", 2, "UNCHECKED", "PARTIAL_RESULT", True, ""),
            "with a result digest": ("FAILED", 2, "VERIFIED", "PARTIAL_RESULT", True, DIGEST),
            "without a result grant": ("FAILED", 2, "VERIFIED", "PARTIAL_RESULT", False, ""),
            "revision 1": ("FAILED", 1, "VERIFIED", "PARTIAL_RESULT", True, ""),
            "revision 3": ("FAILED", 3, "VERIFIED", "PARTIAL_RESULT", True, ""),
            "as COMPLETED": ("COMPLETED", 2, "VERIFIED", "PARTIAL_RESULT", True, DIGEST),
            "as COMPLETED without a digest": ("COMPLETED", 2, "VERIFIED", "PARTIAL_RESULT", True, ""),
            "lower case code": ("FAILED", 2, "VERIFIED", "partial_result", True, ""),
            "padded code": ("FAILED", 2, "VERIFIED", "PARTIAL_RESULT ", True, ""),
            "other failed code UNSUPPORTED_INPUT": ("FAILED", 2, "VERIFIED", "UNSUPPORTED_INPUT", True, ""),
            "other failed code PRODUCER_FAILURE": ("FAILED", 2, "VERIFIED", "PRODUCER_FAILURE", True, ""),
        }
        for label, args in cases.items():
            with self.subTest(label):
                self.assertEqual(try_update(*args), CONSTRAINT)

    def test_requested_row_with_partial_result_rejected(self):
        self.assertEqual(try_insert("REQUESTED", 1, "UNCHECKED", "", False, ""), "accepted", "Insert control failed")
        self.assertEqual(try_insert("REQUESTED", 1, "UNCHECKED", "PARTIAL_RESULT", False, ""), CONSTRAINT)
        self.assertEqual(try_insert("REQUESTED", 1, "VERIFIED", "PARTIAL_RESULT", False, ""), CONSTRAINT)

    def test_old_pairs_behave_as_before(self):
        accepted = (("FAILED", 2, "UNAVAILABLE", "SOURCE_UNAVAILABLE", True, ""),
                    ("FAILED", 2, "VERIFIED", "INVALID_RESULT", True, ""),
                    ("COMPLETED", 2, "VERIFIED", "", True, DIGEST))
        for args in accepted:
            with self.subTest(args):
                self.assertEqual(try_update(*args), "accepted")
        rejected = (("FAILED", 2, "VERIFIED", "SOURCE_UNAVAILABLE", True, ""),
                    ("FAILED", 2, "UNAVAILABLE", "INVALID_RESULT", True, ""),
                    ("FAILED", 2, "VERIFIED", "", True, ""),
                    ("FAILED", 2, "VERIFIED", "INVALID_RESULT", True, DIGEST),
                    ("FAILED", 2, "UNAVAILABLE", "SOURCE_UNAVAILABLE", False, ""),
                    ("COMPLETED", 2, "VERIFIED", "", True, ""),
                    ("COMPLETED", 2, "UNAVAILABLE", "", True, DIGEST),
                    ("COMPLETED", 1, "VERIFIED", "", True, DIGEST))
        for args in rejected:
            with self.subTest(args):
                self.assertEqual(try_update(*args), CONSTRAINT)

    def test_exhaustive_sweep_matches_independent_oracles(self):
        checked = {"update": 0, "insert": 0, "partial": 0}
        for state, revision, source_state, code, grant, digest in product(
            ("COMPLETED", "FAILED"), (1, 2), ("UNCHECKED", "VERIFIED", "UNAVAILABLE"),
            ("", "SOURCE_UNAVAILABLE", "INVALID_RESULT", "PARTIAL_RESULT", "UNSUPPORTED_INPUT", "PRODUCER_FAILURE",
             "partial_result"),
            (True, False), ("", DIGEST),
        ):
            args = (state, revision, source_state, code, grant, digest)
            got = try_update(*args)
            expected = "accepted" if new_rule(*args) else CONSTRAINT
            self.assertEqual(got, expected, f"UPDATE {args}")
            if code != "PARTIAL_RESULT":
                # Rows that do not involve the new code keep exactly the old verdict.
                self.assertEqual(got == "accepted", old_rule(*args), f"Old verdict changed for UPDATE {args}")
            checked["update"] += 1
            checked["partial"] += code == "PARTIAL_RESULT"
        for revision, source_state, code, grant, digest in product(
            (1, 2), ("UNCHECKED", "VERIFIED", "UNAVAILABLE"), ("", "INVALID_RESULT", "PARTIAL_RESULT"),
            (True, False), ("", DIGEST),
        ):
            args = ("REQUESTED", revision, source_state, code, grant, digest)
            got = try_insert(*args)
            self.assertEqual(got, "accepted" if new_rule(*args) else CONSTRAINT, f"INSERT {args}")
            if code != "PARTIAL_RESULT":
                self.assertEqual(got == "accepted", old_rule(*args), f"Old verdict changed for INSERT {args}")
            checked["insert"] += 1
        self.assertEqual(checked, {"update": 336, "insert": 72, "partial": 48})

    def test_constraint_name_and_definition(self):
        current = definition()
        self.assertEqual(len(current), 1, "Expected exactly one lifecycle constraint under its original name")
        self.assertEqual(current, STATE["after_def"])
        self.assertEqual(current[0].count("PARTIAL_RESULT"), 1)
        for text in ("SOURCE_UNAVAILABLE", "INVALID_RESULT"):
            self.assertEqual(current[0].count(text), 1)
        self.assertNotEqual(STATE["before_def"], STATE["after_def"])
        self.assertNotIn("PARTIAL_RESULT", STATE["before_def"][0])

    def test_reverse_without_partial_row_restores_old_constraint(self):
        with rolled_back():
            before = snapshot()
            self.assertTrue(before, "Populated history is required")
            call_command("migrate", "identity", PREDECESSOR, interactive=False, verbosity=0)
            self.assertEqual(definition(), STATE["before_def"])
            self.assertEqual(snapshot(), before)
            # The old constraint is back: the new pair is rejected again and an old pair is still accepted.
            self.assertEqual(try_update("FAILED", 2, "VERIFIED", "PARTIAL_RESULT", True, ""), CONSTRAINT)
            self.assertEqual(try_update("FAILED", 2, "VERIFIED", "INVALID_RESULT", True, ""), "accepted")
            call_command("migrate", interactive=False, verbosity=0)
            self.assertEqual(definition(), STATE["after_def"])
            self.assertEqual(try_update("FAILED", 2, "VERIFIED", "PARTIAL_RESULT", True, ""), "accepted")
            self.assertEqual(snapshot(), before)

    def test_reverse_refused_with_partial_row_and_schema_unchanged(self):
        with rolled_back():
            row = insert("REQUESTED", 1, "UNCHECKED", "", False, "")
            self.assertEqual(update("FAILED", 2, "VERIFIED", "PARTIAL_RESULT", True, "", row), 1)
            with connection.cursor() as cursor:
                cursor.execute("SET CONSTRAINTS ALL IMMEDIATE")
            before, rows = definition(), snapshot()
            with self.assertRaises(RuntimeError) as refused:
                call_command("migrate", "identity", PREDECESSOR, interactive=False, verbosity=0)
            self.assertEqual(str(refused.exception), REFUSED)
            self.assertEqual(definition(), before)
            self.assertEqual(before, STATE["after_def"])
            self.assertEqual(snapshot(), rows)
            with connection.cursor() as cursor:
                cursor.execute("SELECT count(*) FROM django_migrations WHERE app = 'identity' AND name = %s",
                               [MIGRATION])
                self.assertEqual(cursor.fetchone()[0], 1)
                cursor.execute(f"SELECT count(*) FROM {TABLE} WHERE failure_code = 'PARTIAL_RESULT'")
                self.assertEqual(cursor.fetchone()[0], 1)
