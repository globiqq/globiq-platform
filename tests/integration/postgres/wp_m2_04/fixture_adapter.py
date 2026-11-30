"""Job-owned resources and fictional qualification facts for the BE-M02 proof."""

from datetime import datetime
import json
from pathlib import Path
from uuid import UUID

from django.db import connection
from psycopg.types.json import Jsonb

from globiq.platform.authorization.policy import Action, Purpose
from globiq.platform.authorization.ports import Qualification, QualifiedRight, ResourceScope, RightUse, Unavailable

FIXTURE = Path(__file__).with_name("fixtures") / "authorization.json"
DATA = json.loads(FIXTURE.read_bytes())
ORG = UUID(DATA["organization"])
FOREIGN_ORG = UUID(DATA["foreign_organization"])
CASE = UUID(DATA["case"])
FOREIGN_CASE = UUID(DATA["foreign_case"])
COMPARISON = UUID(DATA["comparison"])
ORIGINAL = UUID(DATA["original"])


def qualified_grants(actors):
    roles = {
        "viewer": (Action.READ_LIFECYCLE, ["execution_state", "freshness"]),
        "contributor": (Action.READ_DETAIL, ["comparison_outcome"]),
        "reviewer": (Action.READ_DETAIL, ["comparison_outcome"]),
        "admin": (Action.READ_DETAIL, ["comparison_outcome"]),
    }
    return [
        {
            "use": use.value, "reference": str(reference), "action": action.value,
            "purpose": Purpose.INTERNAL_CASE_WORK.value, "recipient_user_id": actors[actor],
            "fields": fields, "qualification": Qualification.QUALIFIED.value,
            "valid_until": DATA["qualified_until"], "revoked": False,
        }
        for actor, (action, fields) in roles.items()
        for use, reference in (
            (RightUse.DISCLOSE_FROM_SOURCE, ORIGINAL),
            (RightUse.DISCLOSE_DERIVATIVE, COMPARISON),
        )
    ]


def reset_resource(actors):
    with connection.cursor() as cursor:
        cursor.execute("""
            INSERT INTO proof.wp_m2_04_resource (
                id, org, case_id, source_id, source_org, source_case, revision, rights_revision,
                policy_revision, eligible, rights, fields
            ) VALUES (%s,%s,%s,%s,%s,%s,1,1,1,true,%s,%s)
            ON CONFLICT (id) DO UPDATE SET org=excluded.org, case_id=excluded.case_id,
                source_org=excluded.source_org, source_case=excluded.source_case, revision=1,
                rights_revision=1, policy_revision=1, eligible=true, rights=excluded.rights,
                fields=excluded.fields
        """, [COMPARISON, ORG, CASE, ORIGINAL, ORG, CASE, Jsonb(qualified_grants(actors)), Jsonb(DATA["fields"])])


class FixtureOwner:
    def lock_scope(self, organization_id, case_id, resource_id):
        # All adapter state fits in one row. PostgreSQL serializes changes to
        # ownership, lineage, policy and rights against the read until commit.
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT source_id, revision, rights_revision, policy_revision, eligible, rights::text
                FROM proof.wp_m2_04_resource
                WHERE id=%s AND org=%s AND case_id=%s AND source_org=org AND source_case=case_id
                FOR UPDATE
            """, [resource_id, organization_id, case_id])
            row = cursor.fetchone()
        if row is None:
            return None
        source, revision, rights_revision, policy_revision, eligible, grants = row
        try:
            rights = tuple(
                QualifiedRight(
                    RightUse(g["use"]), Action(g["action"]), Purpose(g["purpose"]),
                    g["recipient_user_id"], UUID(g["reference"]), frozenset(g["fields"]),
                    Qualification(g["qualification"]), datetime.fromisoformat(g["valid_until"]), g["revoked"],
                )
                for g in json.loads(grants)
            )
        except (KeyError, TypeError, ValueError) as exc:
            raise Unavailable("Malformed fixture qualification") from exc
        return ResourceScope(organization_id, case_id, resource_id, revision, rights_revision,
                             policy_revision, (source,), eligible, rights)

    def read_fields(self, scope, fields):
        with connection.cursor() as cursor:
            # Deliberately return a row containing extra fields so the product
            # projection must drop them before the caller can serialize it.
            cursor.execute("SELECT fields::text FROM proof.wp_m2_04_resource WHERE id=%s", [scope.resource_id])
            data = json.loads(cursor.fetchone()[0])
            cursor.execute("INSERT INTO proof.wp_m2_04_effect (resource_id) VALUES (%s)", [scope.resource_id])
            cursor.execute("INSERT INTO proof.wp_m2_04_audit (resource_id) VALUES (%s)", [scope.resource_id])
            return data
