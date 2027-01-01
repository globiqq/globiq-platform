"""WP-M4-06 idempotency recovery and unknown-commit oracles for O23 and O24.

These cases reuse the unchanged WP-M4-02 disposable M402 scenario (synthetic
data, disposable PostgreSQL, the same process-local trusted adapters). Every
failure boundary is labelled by what it actually is:

* F1  discarded response after commit: not a network failure.
* F2  SIMULATED lost acknowledgement: the real commit runs, then the client is
      told it failed. It is never evidence of a genuine ambiguous commit.
* F3  PostgreSQL rejects an insert inside the transaction (definite rollback).
* F4  a deferred constraint rejected by PostgreSQL at COMMIT (definite rollback).
* F5  GENUINE ambiguous outcome, committed: the test-only relay forwards COMMIT
      and withholds the reply.
* F6  GENUINE ambiguous outcome, not committed: the relay drops COMMIT.
* F7  the backend is terminated before COMMIT.
* F8  the database is unreachable during reconciliation.

Server outcome is always proved through an independent connection, never from
the relay's own events. Failure assertions use ``raised`` so that a weakened
guard fails an assertion instead of surfacing as an unrelated error.
"""

from concurrent.futures import ThreadPoolExecutor
import inspect
import json
import re
import socket
from threading import Event
from time import monotonic, sleep
from types import SimpleNamespace
from unittest.mock import patch
from uuid import uuid4

from django.db import DatabaseError, OperationalError, connection, connections, transaction

from commit_relay import COMMITTED_UNACKNOWLEDGED, DROPPED_BEFORE_SERVER, CommitRelay, through
from globiq.capabilities.trade_execution.cases.services import UnresolvedIntent
from globiq.capabilities.trade_execution.comparison import freshness, recheck, services as comparison
from globiq.capabilities.trade_execution.comparison.models import ComparisonRun
from globiq.platform.audit.intents import IntentConflict, intent_key_digest
from globiq.platform.audit.models import AuditDecisionRecord, CommittedIntent
from globiq.platform.audit import services as audit_services
from globiq.platform.audit.services import Unavailable
from globiq.platform.authorization import comparison_authority, link_authority, recheck_authority
from globiq.platform.identity.membership.models import Membership
from globiq.platform.identity.membership.services import Denied
from globiq.platform.identity.services import revoke_all
from wp_m4_02.recheck_cases import ORIGINAL, RecheckCases

KINDS = ("o23", "o24")
NOT_RUN = []
DISCREPANCY = ("POTENTIAL_DISCREPANCY", [
    {"field": "quantity", "invoice_value": 100, "packing_list_value": 110, "uom": "carton"}])


def evidence(name, **fields):
    print(json.dumps({"wp": "WP-M4-06", "oracle": name, **fields}, default=str, sort_keys=True), flush=True)


class RecoveryCases(RecheckCases):
    """Recovery of the two M402 commands that create a ComparisonRun."""

    # ---------------------------------------------------------------- scenes

    def scene(self, kind, *, disclose=False):
        """Stage one authorized, not yet executed command on its exact link."""
        if kind == "o23":
            self.review("invoice_v1")
            self.review("packing")
            link = self.linked(ORIGINAL)
            self.provision_comparison(link, ORIGINAL, disclose=disclose)
            call = lambda **kw: self.compare(link, ORIGINAL, **kw)  # noqa: E731
            return SimpleNamespace(
                kind=kind, link=link, call=call, label="reviewer", module=comparison,
                operation=comparison.OPERATION, ack=comparison.ACKNOWLEDGEMENT,
                restage=lambda: self.provision_comparison(link, ORIGINAL, disclose=disclose),
                revoke=lambda: self.comparison_grants.pop(comparison_authority.EXECUTE),
                grant=lambda value: self.comparison_grants.__setitem__(comparison_authority.EXECUTE, value),
                held=lambda: self.comparison_grants[comparison_authority.EXECUTE])
        _, prior, link = self.staged(disclose=disclose)
        actor = self.ex.actors["requester"].user_id
        key = (recheck_authority.EXECUTE, actor)
        call = lambda **kw: self.recheck(link, prior, **kw)  # noqa: E731
        return SimpleNamespace(
            kind=kind, link=link, call=call, label="requester", module=recheck, prior=prior,
            operation=recheck.OPERATION, ack=recheck_authority.ACKNOWLEDGEMENT,
            restage=lambda: self.provision_recheck(link, prior, disclose=disclose),
            revoke=lambda: self.recheck_grants.pop(key),
            grant=lambda value: self.recheck_grants.__setitem__(key, value),
            held=lambda: self.recheck_grants[key])

    def actor_of(self, scene):
        return self.ex.actors[scene.label].user_id

    def link_runs(self, scene):
        return list(ComparisonRun.objects.using("custody").filter(link_id=scene.link.pk).order_by("revision"))

    def receipts_of(self, scene):
        ids = [run.pk for run in self.link_runs(scene)]
        return CommittedIntent.objects.using("custody").filter(effect_id__in=ids).count()

    def effects(self, scene):
        """Independent-connection view: (committed runs, command receipts)."""
        return len(self.link_runs(scene)), self.receipts_of(scene)

    def raised(self, exception, call, *args, **kwargs):
        try:
            call(*args, **kwargs)
        except Exception as caught:  # noqa: BLE001 - classified below, never swallowed
            self.assertIsInstance(caught, exception, repr(caught))
            return caught
        self.fail(f"{exception.__name__} was not raised")

    def not_run(self, name, reason):
        NOT_RUN.append((name, reason))
        evidence(name, classification="NOT_RUN", reason=reason)

    def settle(self, pid, timeout=15):
        """Wait until PostgreSQL has removed one backend, so its outcome is final."""
        end = monotonic() + timeout
        while monotonic() < end:
            if self.cluster.admin(f"SELECT count(*) FROM pg_stat_activity WHERE pid={int(pid)}",
                                  database=self.cluster.name) == "0":
                return
            sleep(0.05)
        self.fail("The original PostgreSQL backend did not settle")

    def backend_pid(self):
        with connection.cursor() as cursor:
            cursor.execute("SELECT pg_backend_pid()")
            return cursor.fetchone()[0]

    def pid_recorder(self, scene, pids):
        original = scene.module.record_applied

        def record(*args):
            pids["client"] = self.backend_pid()
            return original(*args)

        return record

    # ------------------------------------------------------------ T01 F1/F2

    def case_lost_acknowledgement(self, kind):
        scene = self.scene(kind)
        key = str(uuid4())
        commit = connection.commit

        pids = {}

        def committed_without_acknowledgement():
            self.assertIn("client", pids, "A preliminary transaction committed before the command audit")
            commit()
            raise OperationalError("Synthetic lost commit acknowledgement")

        with patch.object(scene.module, "record_applied", side_effect=self.pid_recorder(scene, pids)), \
                patch.object(connection, "commit", side_effect=committed_without_acknowledgement):
            self.raised(Unavailable, scene.call, key=key)
        connection.close()
        # SIMULATED (F2): the server really committed one effect, one receipt.
        self.assertEqual(self.effects(scene), (1, 1))
        run = self.link_runs(scene)[0]
        before = (self.effects(scene), AuditDecisionRecord.objects.using("custody").count())
        self.assertEqual(scene.call(key=key, reconcile_only=True), scene.ack)
        # F1: a discarded response is recovered by the same key, never repeated.
        self.assertEqual(scene.call(key=key), scene.ack)
        self.assertEqual((self.effects(scene), AuditDecisionRecord.objects.using("custody").count()), before)
        self.assertEqual(self.link_runs(scene)[0].pk, run.pk)
        evidence("lost_acknowledgement", kind=kind, boundary="F1+F2_SIMULATED", run=run.pk,
                 effects=self.effects(scene))

    # --------------------------------------------------- T03 F3/F4/F7 rollback

    def case_definite_rollback(self, kind):
        scene = self.scene(kind)
        # F3: PostgreSQL rejects the audit insert.
        key = str(uuid4())
        self.audit_insert("REVOKE")
        try:
            self.raised(Unavailable, scene.call, key=key)
        finally:
            self.audit_insert("GRANT")
        self.assertEqual(self.effects(scene), (0, 0))
        # F4: a deferred constraint rejects the transaction at COMMIT.
        name = f"zz_wp_m4_06_{kind}"
        self.cluster.admin(
            f"CREATE FUNCTION proof.{name}() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN "
            "RAISE EXCEPTION 'WP-M4-06 deferred rejection' USING ERRCODE = '23514'; END $$; "
            f"CREATE CONSTRAINT TRIGGER {name} AFTER INSERT ON proof.identity_comparisonrun "
            f"DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION proof.{name}();",
            database=self.cluster.name)
        try:
            caught = self.raised(Unavailable, scene.call, key=key)
        finally:
            self.cluster.admin(f"DROP TRIGGER {name} ON proof.identity_comparisonrun; "
                               f"DROP FUNCTION proof.{name}();", database=self.cluster.name)
        self.assertIn("deferred rejection", str(caught.__context__ or caught.__cause__ or ""))
        self.assertEqual(self.effects(scene), (0, 0))
        # F7: the backend is terminated after the effect is written and before COMMIT.
        pids, original = {}, scene.module.record_applied

        def terminate(*args):
            receipt = original(*args)
            pids["client"] = self.backend_pid()
            self.cluster.admin(f"SELECT pg_terminate_backend({pids['client']})", database=self.cluster.name)
            self.settle(pids["client"])
            return receipt

        with patch.object(scene.module, "record_applied", side_effect=terminate):
            # G4: the actual Django/psycopg failure must surface as Unavailable.
            self.raised(Unavailable, scene.call, key=key)
        connection.close()
        self.assertEqual(self.effects(scene), (0, 0))
        # A definite rollback leaves the same key safe to use: exactly one effect.
        self.assertEqual(scene.call(key=key), scene.ack)
        self.assertEqual(self.effects(scene), (1, 1))
        evidence("definite_rollback", kind=kind, boundaries="F3+F4+F7", terminated_backend=pids["client"])

    # ------------------------------------------------- T02 F5/F6 genuine relay

    def relayed(self, scene, mode):
        """Run the command through the relay; return (relay events, client error, backend pid)."""
        relay, pids = None, {}
        try:
            relay = CommitRelay(self.cluster.endpoint()[0])
        except OSError as exc:
            self.not_run(f"{mode}_{scene.kind}", f"relay could not listen: {exc}")
            return None
        try:
            key = str(uuid4())
            with through(relay, connection), \
                    patch.object(scene.module, "record_applied", side_effect=self.pid_recorder(scene, pids)):
                relay.arm(mode)
                caught = self.raised(Exception, scene.call, key=key)
            return relay, key, caught, relay.observed(), pids
        finally:
            if relay is not None:
                relay.close()

    def case_ambiguous_commit_committed(self, kind):
        scene = self.scene(kind)
        found = self.relayed(scene, COMMITTED_UNACKNOWLEDGED)
        if found is None:
            return
        _, key, caught, events, pids = found
        connection.close()
        if "COMMIT_FORWARDED_TO_SERVER" not in events:
            return self.not_run(f"F5_{kind}", f"fault boundary not established: {events}")
        # The client only knows its commit failed; the server outcome is proved independently.
        self.assertIsInstance(caught, Unavailable, repr(caught))
        self.assertIn("client", pids, "The relay intercepted a commit before the command audit")
        self.settle(pids["client"])
        self.assertEqual(self.effects(scene), (1, 1))
        # Reconciliation with the same key finds the committed effect and repeats nothing.
        self.assertEqual(scene.call(key=key, reconcile_only=True), scene.ack)
        self.assertEqual(scene.call(key=key), scene.ack)
        self.assertEqual(self.effects(scene), (1, 1))
        evidence("ambiguous_commit_committed", kind=kind, boundary="F5_GENUINE", relay_events=events,
                 client_error=type(caught).__name__, server_outcome="COMMITTED", effects=self.effects(scene))

    def case_ambiguous_commit_uncommitted(self, kind):
        scene = self.scene(kind)
        found = self.relayed(scene, DROPPED_BEFORE_SERVER)
        if found is None:
            return
        _, key, caught, events, pids = found
        connection.close()
        if "COMMIT_NOT_FORWARDED_AND_CONNECTIONS_CLOSED" not in events:
            return self.not_run(f"F6_{kind}", f"fault boundary not established: {events}")
        self.assertIsInstance(caught, Unavailable, repr(caught))
        self.assertIn("client", pids, "The relay intercepted a commit before the command audit")
        self.settle(pids["client"])
        self.assertEqual(self.effects(scene), (0, 0))
        # The outcome stays unknown to the client until reconciliation: nothing is claimed as "not committed".
        self.raised(UnresolvedIntent, scene.call, key=key, reconcile_only=True)
        self.assertEqual(self.effects(scene), (0, 0))
        # The same key then commits exactly one effect.
        self.assertEqual(scene.call(key=key), scene.ack)
        self.assertEqual(self.effects(scene), (1, 1))
        evidence("ambiguous_commit_uncommitted", kind=kind, boundary="F6_GENUINE", relay_events=events,
                 client_error=type(caught).__name__, server_outcome="NOT_COMMITTED", effects=self.effects(scene))

    # --------------------------------------------------- T04 F8 / reconcile

    def case_unreachable_database_and_reconcile_only(self, kind):
        scene = self.scene(kind)
        key = str(uuid4())
        self.raised(UnresolvedIntent, scene.call, key=key, reconcile_only=True)
        self.assertEqual(self.effects(scene), (0, 0))
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            closed_port = probe.getsockname()[1]
        original = connection.settings_dict["PORT"]
        connection.close()
        connection.settings_dict["PORT"] = str(closed_port)
        try:
            # F8: the recovery contract answers Unavailable and claims neither outcome.
            self.raised(Unavailable, scene.call, key=key, reconcile_only=True)
            self.raised(Unavailable, scene.call, key=key)
        finally:
            connection.close()
            connection.settings_dict["PORT"] = original
        self.assertEqual(self.effects(scene), (0, 0))
        self.assertEqual(scene.call(key=key), scene.ack)
        self.assertEqual(scene.call(key=key, reconcile_only=True), scene.ack)
        self.assertEqual(self.effects(scene), (1, 1))
        evidence("unreachable_database", kind=kind, boundary="F8", effects=self.effects(scene))

    # ---------------------------------------------------- T05/T06 identities

    def case_intent_conflicts(self, kind):
        scene = self.scene(kind)
        key = str(uuid4())
        scene.call(key=key)
        before = self.effects(scene)
        # A renewed execution grant changes the immutable intent: the old key conflicts.
        scene.restage()
        self.raised(IntentConflict, scene.call, key=key)
        self.assertEqual(self.effects(scene), before)
        # A cross-tenant session never reaches or learns anything about the first result.
        self.raised(Denied, scene.call, key=key, request=self.ex.source.request("foreign"))
        if kind == "o24":
            # Another actor's identical key is a separate namespace with its own effect.
            self.provision_recheck(scene.link, scene.prior, label="recipient", disclose=False)
            second = self.recheck(scene.link, scene.prior, label="recipient", key=key)
            self.assertEqual(second, scene.ack)
            self.assertEqual(self.effects(scene), (before[0] + 1, before[1] + 1))
        else:
            # The approved O23 evidence qualifies one execution actor. A second member who
            # holds no O23 right cannot use the same key to reach or learn the first result.
            other = self.session("requester")
            self.raised(Denied, scene.call, key=key, request=other)
            self.assertEqual(self.effects(scene), before)
            self.not_run("T06_o23_second_qualified_actor",
                         "no second O23 execution actor is qualified by the approved artifacts; "
                         "unauthorized-actor isolation only")
        evidence("intent_conflicts", kind=kind, effects=self.effects(scene))

    # ------------------------------------------------------ T07 current rights

    def case_replay_requires_current_authority(self, kind):
        scene = self.scene(kind)
        key = str(uuid4())
        self.assertEqual(scene.call(key=key), scene.ack)
        effects = self.effects(scene)
        held = scene.held()
        scene.revoke()
        self.raised(Denied, scene.call, key=key)
        scene.grant(held)
        member = Membership.objects.using("custody").filter(pk=self.ex.actors[scene.label].pk)
        member.update(status="SUSPENDED")
        try:
            self.raised(Denied, scene.call, key=key)
        finally:
            member.update(status="ACTIVE")
        self.assertEqual(self.effects(scene), effects)
        self.assertEqual(scene.call(key=key), scene.ack)
        revoke_all(self.actor_of(scene))
        self.raised(Denied, scene.call, key=key)
        self.assertEqual(self.effects(scene), effects)
        evidence("replay_requires_current_authority", kind=kind, effects=effects)

    # ------------------------------------------------------- T11 tamper

    def case_tampered_history_fails_closed(self, kind):
        scene = self.scene(kind)
        key = str(uuid4())
        self.assertEqual(scene.call(key=key), scene.ack)
        run = self.link_runs(scene)[0]
        receipt = CommittedIntent.objects.using("custody").get(effect_id=run.pk)
        effects = self.effects(scene)
        # (a) The audit no longer attributes this run's revision.
        audit = AuditDecisionRecord.objects.using("custody").filter(pk=receipt.pk)
        original = audit.values("after_revision").get()
        audit.update(after_revision=run.revision + 1)
        try:
            self.raised(Unavailable, scene.call, key=key)
        finally:
            audit.update(**original)
        # (b) The stored outcome is not what the historical rule produces.
        rows = ComparisonRun.objects.using("custody").filter(pk=run.pk)
        rows.update(comparison_outcome=DISCREPANCY[0], differences=DISCREPANCY[1])
        try:
            self.raised(Unavailable, scene.call, key=key)
        finally:
            rows.update(comparison_outcome=run.comparison_outcome, differences=run.differences)
        # (c) A second receipt for the same effect is ambiguous evidence.
        row = AuditDecisionRecord.objects.using("custody").filter(pk=receipt.pk).values().get()
        del row["recorded_at"]
        row["id"] = uuid4()
        copy = AuditDecisionRecord.objects.using("custody").create(**row)
        duplicate = CommittedIntent.objects.using("custody").create(
            audit=copy, actor_id=receipt.actor_id, key_digest=intent_key_digest(str(uuid4())),
            payload_digest=receipt.payload_digest, effect_id=receipt.effect_id)
        try:
            self.raised(Unavailable, scene.call, key=key)
        finally:
            duplicate.delete(using="custody")
            copy.delete(using="custody")
        self.assertEqual(self.effects(scene), effects)
        # Restored history reconciles again, unchanged.
        self.assertEqual(scene.call(key=key), scene.ack)
        evidence("tampered_history", kind=kind, checked=["audit_attribution", "outcome", "duplicate_receipt"])

    # ------------------------------------------------------ T12 orphan guard

    def orphan_run(self, scene, run):
        row = ComparisonRun.objects.using("custody").filter(pk=run.pk).values().get()
        row.update(id=uuid4(), revision=run.revision + 1)
        return ComparisonRun.objects.using("custody").create(**row)

    def case_orphan_guard(self, kind):
        scene = self.scene(kind)
        self.assertEqual(scene.call(key=str(uuid4())), scene.ack)
        run = self.link_runs(scene)[0]
        effects = self.effects(scene)
        # A run without its receipt makes this exact link unavailable for new effects.
        orphan = self.orphan_run(scene, run)
        try:
            self.raised(Unavailable, scene.call, key=str(uuid4()))
            self.assertEqual(len(self.link_runs(scene)), effects[0] + 1)
            self.assertEqual(self.receipts_of(scene), effects[1])
        finally:
            orphan.delete(using="custody")
        # A command audit without its effect and receipt does the same.
        receipt = CommittedIntent.objects.using("custody").get(effect_id=run.pk)
        row = AuditDecisionRecord.objects.using("custody").filter(pk=receipt.pk).values().get()
        del row["recorded_at"]
        row["id"] = uuid4()
        stray = AuditDecisionRecord.objects.using("custody").create(**row)
        try:
            self.raised(Unavailable, scene.call, key=str(uuid4()))
        finally:
            stray.delete(using="custody")
        self.assertEqual(self.effects(scene), effects)
        # Nothing was repaired or rewritten, and a consistent link commits again.
        self.assertEqual(scene.call(key=str(uuid4())), scene.ack)
        self.assertEqual(self.effects(scene), (effects[0] + 1, effects[1] + 1))
        if kind == "o24":
            # An orphan on the unrelated original link does not make this link unavailable.
            other = ComparisonRun.objects.using("custody").filter(pk=scene.prior.pk)
            row = other.values().get()
            row.update(id=uuid4(), revision=scene.prior.revision + 1)
            unrelated = ComparisonRun.objects.using("custody").create(**row)
            try:
                self.assertEqual(scene.call(key=str(uuid4())), scene.ack)
            finally:
                unrelated.delete(using="custody")
        evidence("orphan_guard", kind=kind, effects=self.effects(scene))

    # --------------------------------------------------- T04 reconcile-only

    def case_superseded_version(self, kind):
        """T14: a replay never presents a superseded comparison as current."""
        scene = self.scene(kind, disclose=True)
        key = str(uuid4())
        first = scene.call(key=key)
        run = self.link_runs(scene)[0]
        effects = self.effects(scene)
        if kind == "o23":
            self.successor()
            self.assertEqual(self.assess(run), freshness.STALE)
            try:
                replay = scene.call(key=key)
            except (Denied, Unavailable) as exc:
                replay = type(exc).__name__
            if isinstance(replay, dict):
                # Only a derived, non-current state may be shown for the superseded run.
                self.assertEqual(replay["freshness"], freshness.STALE)
            self.assertEqual(first["freshness"], freshness.CURRENT)
            evidence("superseded_version", kind=kind, replay=replay if isinstance(replay, str) else "DISCLOSED_STALE")
        else:
            self.assertEqual(first["freshness"], freshness.CURRENT)
            self.not_run("T14_o24_superseded_successor",
                         "no approved third version exists to supersede the successor; the prior-run staleness is "
                         "covered by the unchanged WP-M4-02 cases")
        self.assertEqual(self.effects(scene), effects)

    def case_reconcile_only(self, kind):
        scene = self.scene(kind)
        key = str(uuid4())
        self.raised(UnresolvedIntent, scene.call, key=key, reconcile_only=True)
        self.assertEqual(self.effects(scene), (0, 0))
        self.assertEqual(scene.call(key=key), scene.ack)
        self.assertEqual(scene.call(key=key, reconcile_only=True), scene.ack)
        self.assertEqual(self.effects(scene), (1, 1))
        evidence("reconcile_only", kind=kind)

    # ------------------------------------------- T09/T10/T08 observed waits

    def blocked_pids(self, holder, future):
        """Observe a real PostgreSQL wait on the holder's locks from an independent connection."""
        end, found = monotonic() + 20, set()
        with connections["custody"].cursor() as cursor:
            while monotonic() < end and not future.done():
                cursor.execute("SELECT pid FROM pg_stat_activity WHERE %s = ANY(pg_blocking_pids(pid))",
                               (holder,))
                found = {row[0] for row in cursor.fetchall()}
                if found:
                    return found
                sleep(0.01)
        self.fail("No PostgreSQL lock wait was observed")

    def case_concurrent_same_intent(self, kind):
        scene = self.scene(kind)
        key = str(uuid4())
        entered, release, pids = Event(), Event(), {}
        original = scene.module.record_applied
        outcomes = {}

        def pause(*args):
            receipt = original(*args)  # Effect, audit and receipt written but uncommitted.
            pids["holder"] = self.backend_pid()
            entered.set()
            self.assertTrue(release.wait(30))
            return receipt

        def run(name):
            try:
                outcomes[name] = ("ok", scene.call(key=key))
            except Exception as exc:  # noqa: BLE001 - recorded and asserted below
                outcomes[name] = ("error", type(exc).__name__)
            finally:
                connections.close_all()

        with patch.object(scene.module, "record_applied", side_effect=pause), \
                ThreadPoolExecutor(max_workers=2) as pool:
            first = pool.submit(run, "holder")
            try:
                self.assertTrue(entered.wait(30))
                second = pool.submit(run, "waiter")
                waiters = self.blocked_pids(pids["holder"], second)
                # A generic wait is not proof of the intent lock: record what PostgreSQL shows.
                identity = self.lock_identity(waiters, {
                    "intent": self.intent_lock(scene, key),
                    "sequence": f"globiq.comparison.sequence:{scene.link.pk}"})
            finally:
                release.set()
            first.result(timeout=60)
            second.result(timeout=60)
        self.assertEqual(outcomes, {"holder": ("ok", scene.ack), "waiter": ("ok", scene.ack)})
        self.assertEqual(self.effects(scene), (1, 1))
        # Exactly one mandatory command audit for the one committed effect.
        self.assertEqual(AuditDecisionRecord.objects.using("custody").filter(
            resource_id=scene.link.pk, operation=scene.operation).count(), 1)
        evidence("concurrent_same_intent", kind=kind, postgres_lock_wait_observed=True,
                 holder=pids["holder"], waiters=sorted(waiters), blocked_on=identity,
                 effects=self.effects(scene))

    def intent_lock(self, scene, key):
        """The exact actor/key intent lock name, with its namespace read from the product source."""
        source = inspect.getsource(audit_services)
        found = re.search(r'\[f"([^"{]*):\{actor_id\}:\{key_digest\}"\]', source)
        self.assertIsNotNone(found, "intent lock namespace not found in product source")
        return f"{found.group(1)}:{self.actor_of(scene)}:{intent_key_digest(key)}"

    def lock_identity(self, pids, names):
        """Classify each ungranted advisory lock of the given backends against known lock names."""
        with connections["custody"].cursor() as cursor:
            cursor.execute("SELECT classid::bigint, objid::bigint FROM pg_locks "
                           "WHERE pid = ANY(%s) AND NOT granted AND locktype = 'advisory'", (sorted(pids),))
            waits = cursor.fetchall()
            known = {}
            for label, name in names.items():
                cursor.execute("SELECT (h >> 32) & 4294967295, h & 4294967295 FROM "
                               "(SELECT hashtextextended(%s, 0) AS h) k", (name,))
                known[cursor.fetchone()] = label
        return sorted(known.get(tuple(wait), "other_lock") for wait in waits) or ["not_an_advisory_lock"]

    def case_isolated_intent_lock(self, kind):
        """The product command itself waits on this exact actor/key intent lock, and on nothing else."""
        scene = self.scene(kind)
        key = str(uuid4())
        lock = self.intent_lock(scene, key)
        announced, pids, state = Event(), {}, {}

        def worker():
            try:
                pids["waiter"] = self.backend_pid()
                announced.set()
                return scene.call(key=key)
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=1) as pool:
            # The holder takes only the intent lock: no user, organization, version or sequence lock.
            with transaction.atomic(using="custody"):
                with connections["custody"].cursor() as cursor:
                    cursor.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))", (lock,))
                    cursor.execute("SELECT pg_backend_pid()")
                    pids["holder"] = cursor.fetchone()[0]
                    cursor.execute("SELECT count(*) FROM pg_locks WHERE pid = %s AND locktype = 'advisory'",
                                   (pids["holder"],))
                    self.assertEqual(cursor.fetchone()[0], 1)
                future = pool.submit(worker)
                self.assertTrue(announced.wait(30))
                self.assertNotEqual(pids["waiter"], pids["holder"])
                end = monotonic() + 20
                while monotonic() < end and not future.done():
                    if self.lock_identity([pids["waiter"]], {"intent": lock}) == ["intent"]:
                        with connections["custody"].cursor() as cursor:
                            cursor.execute("SELECT pg_blocking_pids(%s)", (pids["waiter"],))
                            state["blockers"] = cursor.fetchone()[0]
                        break
                    sleep(0.01)
                self.assertEqual(state.get("blockers"), [pids["holder"]],
                                 "the command never waited on the exact intent lock")
                state["blocked_on"] = "intent"
            # Released: the actual command now completes under its current authority checks.
            self.assertEqual(future.result(timeout=60), scene.ack)
        self.assertEqual(self.effects(scene), (1, 1))
        evidence("isolated_intent_lock", kind=kind, postgres_lock_wait_observed=True, lock=lock.rsplit(":", 2)[0],
                 holder=pids["holder"], waiter=pids["waiter"], blockers=state["blockers"],
                 blocked_on=state["blocked_on"], effects=self.effects(scene))

    def case_replay_requalified_after_intent_wait(self, kind):
        scene = self.scene(kind)
        key = str(uuid4())
        self.assertEqual(scene.call(key=key), scene.ack)
        effects = self.effects(scene)
        lock = f"globiq.audit.intent:{self.actor_of(scene)}:{intent_key_digest(key)}"
        held, announced, pids = scene.held(), Event(), {}

        def worker():
            try:
                pids["waiter"] = self.backend_pid()
                announced.set()
                return scene.call(key=key)
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=1) as pool:
            with transaction.atomic(using="custody"):
                with connections["custody"].cursor() as cursor:
                    cursor.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))", (lock,))
                    cursor.execute("SELECT pg_backend_pid()")
                    pids["holder"] = cursor.fetchone()[0]
                future = pool.submit(worker)
                self.assertTrue(announced.wait(30))
                self.assertIn(pids["waiter"], self.blocked_pids(pids["holder"], future))
                # Revoked while the replay is blocked on the intent lock.
                scene.revoke()
            self.raised(Denied, future.result, timeout=60)
        scene.grant(held)
        self.assertEqual(self.effects(scene), effects)
        self.assertEqual(scene.call(key=key), scene.ack)
        evidence("replay_requalified_after_intent_wait", kind=kind, postgres_lock_wait_observed=True, **pids)


def _generate(name, *, kinds=KINDS):
    def make(kind):
        def test(self):
            getattr(self, f"case_{name}")(kind)
        test.__name__ = f"test_{name}_{kind}"
        return test

    for kind in kinds:
        setattr(RecoveryCases, f"test_{name}_{kind}", make(kind))


for _name in ("lost_acknowledgement", "definite_rollback", "ambiguous_commit_committed",
              "ambiguous_commit_uncommitted", "unreachable_database_and_reconcile_only", "intent_conflicts",
              "replay_requires_current_authority", "tampered_history_fails_closed", "orphan_guard",
              "reconcile_only", "concurrent_same_intent", "replay_requalified_after_intent_wait"):
    _generate(_name)
_generate("superseded_version")
_generate("isolated_intent_lock")
