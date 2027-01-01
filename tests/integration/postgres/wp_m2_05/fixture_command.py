"""Fixed PostgreSQL-only command to exercise the product BE-M12 primitives."""

from dataclasses import dataclass
import json
from pathlib import Path
import secrets
from uuid import UUID, uuid4

from django.contrib.auth import get_user_model
from django.db import DatabaseError, IntegrityError, connection, transaction
from django.http import HttpRequest

from globiq.platform.audit.intents import Intent, IntentConflict, InvalidIntent, positive_revision
from globiq.platform.audit.services import AppliedDecision, Unavailable, locked_receipt, record_applied
from globiq.platform.identity.membership.models import Membership, MembershipStatus, Organization, Role
from globiq.platform.identity.membership.services import Denied, actor_now, locked_org, users_locked
from globiq.platform.identity.models import AccountSecurity
from globiq.platform.identity.services import resolve
from sign_in_fixture import enter_company_of

FIXTURE = Path(__file__).with_name("fixtures") / "intent.json"
DATA = json.loads(FIXTURE.read_bytes())
ORG, FOREIGN_ORG = (UUID(DATA[k]) for k in ("organization", "foreign_organization"))
RESOURCE, SECOND, FOREIGN = (UUID(DATA[k]) for k in ("resource", "second_resource", "foreign_resource"))
CREDENTIAL = secrets.token_urlsafe(24)


def provision_identities():
    Organization.objects.create(pk=ORG, name="Fictional Audit Tenant", slug="audit-fixture")
    Organization.objects.create(pk=FOREIGN_ORG, name="Fictional Audit Neighbor", slug="audit-neighbor")
    actors = {}
    for name in ("actor", "peer", "foreign"):
        user = get_user_model().objects.create_user(username=f"synthetic-m205-{name}", password=CREDENTIAL)
        AccountSecurity.objects.create(user=user)
        member = Membership.objects.create(
            user=user, organization_id=FOREIGN_ORG if name == "foreign" else ORG,
            status=MembershipStatus.ACTIVE, role=Role.CONTRIBUTOR,
        )
        actors[name] = (user.pk, member.pk)
    return actors


@dataclass(frozen=True)
class Reply:
    status: str
    effect_id: UUID | None = None


def _parse(payload):
    if type(payload) is not dict or len(payload) != 3 or set(payload) != {"resource_id", "revision", "increment"}:
        raise InvalidIntent("Unsupported command payload")
    target, revision, increment = payload["resource_id"], payload["revision"], payload["increment"]
    if type(target) is not UUID or not positive_revision(revision) or type(increment) is not int or not 1 <= increment <= 9:
        raise InvalidIntent("Unsupported command fields")
    return target, revision, increment


def _member(actor_id):
    enter_company_of(actor_id)
    member = Membership.objects.filter(user_id=actor_id, status=MembershipStatus.ACTIVE).first()
    if member is None or member.role != Role.CONTRIBUTOR:
        raise Denied
    return member


def _lock_resource(organization_id, resource_id):
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT revision, policy_revision, allowed_effect, allowed_disclosure
            FROM proof.wp_m2_05_resource WHERE id=%s AND organization_id=%s FOR UPDATE
        """, [resource_id, organization_id])
        row = cursor.fetchone()
    if row is None or not all(row[2:]):
        raise Denied
    return row[:2]


def _apply(resource_id, revision, increment):
    effect_id = uuid4()
    with connection.cursor() as cursor:
        cursor.execute("""
            UPDATE proof.wp_m2_05_resource SET revision=revision+1, value=value+%s
            WHERE id=%s AND revision=%s
        """, [increment, resource_id, revision])
        if cursor.rowcount != 1:
            raise IntentConflict("Stale resource")
        cursor.execute("""
            INSERT INTO proof.wp_m2_05_effect (id, resource_id, revision) VALUES (%s,%s,%s)
        """, [effect_id, resource_id, revision + 1])
    return effect_id


class FixtureCommand:
    """Own the entire transaction. A reconciliation call never executes _apply."""

    def submit(self, request, key, payload):
        return self._attempt(request, key, payload, reconcile=False)

    def reconcile(self, request, key, payload):
        return self._attempt(request, key, payload, reconcile=True)

    def _attempt(self, request, key, payload, *, reconcile):
        if not isinstance(request, HttpRequest):
            return Reply("DENIED")
        completing = False
        try:
            target, revision, increment = _parse(payload)
            if connection.in_atomic_block or not connection.get_autocommit():
                raise Unavailable("Command must own the transaction")
            with transaction.atomic(durable=True):
                reply = self._execute(request, key, target, revision, increment, reconcile)
                completing = True
            return reply
        except InvalidIntent:
            return Reply("INVALID")
        except Denied:
            return Reply("DENIED")
        except IntentConflict:
            return Reply("CONFLICT")
        except IntegrityError:
            return Reply("UNAVAILABLE")
        except DatabaseError as exc:
            if completing or getattr(exc.__cause__, "sqlstate", None) == "55P03":
                return Reply("UNKNOWN")
            return Reply("UNAVAILABLE")
        except Unavailable:
            return Reply("UNAVAILABLE")

    def _execute(self, request, key, target, revision, increment, reconcile):
        resolved = resolve(request)
        if resolved is None:
            raise Denied
        actor_id = resolved[1].user_id
        users_locked(actor_id)
        member = _member(actor_id)
        tenant = locked_org(member.organization_id)
        intent = Intent.bind(
            key=key, actor_id=actor_id, membership_id=member.pk, organization_id=tenant.pk,
            operation="synthetic_increment", purpose="synthetic_proof",
            resource_id=target, resource_revision=revision, schema_version=1, fields=(increment,),
        )
        current_revision, policy_revision = _lock_resource(tenant.pk, target)
        try:
            receipt = locked_receipt(intent)
        except IntentConflict:
            actor_now(request, actor_id)
            raise
        # Lock acquisition can wait. Revalidate session lifetime immediately
        # before mutation/disclosure; the owner still holds scope and role locks.
        actor_now(request, actor_id)
        if receipt is not None:
            if (current_revision, policy_revision, member.revision) != (
                receipt.audit.after_revision, receipt.audit.policy_revision, receipt.audit.membership_revision,
            ):
                raise Denied
            return Reply("COMMITTED", receipt.effect_id)
        if reconcile:
            return Reply("NO_COMMITTED_RESULT")
        if current_revision != revision:
            raise IntentConflict("Stale resource")
        effect_id = _apply(target, revision, increment)
        record_applied(intent, AppliedDecision(uuid4(), member.revision, policy_revision, revision + 1, effect_id))
        return Reply("COMMITTED", effect_id)
