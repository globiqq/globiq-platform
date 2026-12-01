"""Verify the exact approved structured JSON bytes in private fixture custody."""

from dataclasses import dataclass
import hashlib
import json

from django.conf import settings

from ....platform.identity.membership.services import Denied
from .models import Family
from .private_source import CustodyUnavailable, read_stable


@dataclass(frozen=True)
class Fixture:
    family: str
    number: int
    byte_count: int
    digest: str


FIXTURES = {
    "IV-01": Fixture(Family.INVOICE, 1, 2255, "1302f028f0fca6467d082422ae2e7e13f390b2227548bc1017059da438e87b26"),
    "PV-01": Fixture(Family.PACKING, 1, 2255, "f40e5d173f197f84f920a21594bd2815756b2a6229561cde8cb9fefb7538f6da"),
    "IV-02": Fixture(Family.INVOICE, 2, 2265, "ed36d27597a2413a7548333059bec2b68e958ee9860c0e087d9435e4e5d1f963"),
}
EXTRACTION_FIXTURES = {
    **FIXTURES,
    "IV-05": Fixture(Family.INVOICE, 1, 2237, "b5868112435913317c2b62d27d73f68ee828bf8ac81e093154c00f9553e96ea9"),
    "PV-05": Fixture(Family.PACKING, 1, 2243, "d6513bcf35a81c18a2032670a831d5f0a24fe6a77802dad9947306707d069fdf"),
}


def extraction_enabled():
    return settings.SYNTHETIC_ORG_BOOTSTRAP and len(settings.EXTRACTION_AUTHORITY_KEY) >= 32


def intake_fixture(fixture_id):
    return (EXTRACTION_FIXTURES if extraction_enabled() else FIXTURES).get(fixture_id)


def _read(fixture_id, family, fixture):
    if fixture is None or family != fixture.family:
        raise Denied
    data = read_stable(f"{fixture_id}.content.json", fixture.byte_count)
    verify_bytes(fixture_id, family, fixture, data)
    return fixture, data


def verify_bytes(fixture_id, family, fixture, data):
    if len(data) != fixture.byte_count or hashlib.sha256(data).hexdigest() != fixture.digest:
        raise CustodyUnavailable
    try:
        metadata = json.loads(data)
        identity = tuple(metadata[name] for name in ("fixture_id", "document_type", "version", "source_file"))
    except (ValueError, KeyError, TypeError):
        raise CustodyUnavailable from None
    if identity != (fixture_id, family, fixture.number, "NONE_NO_PDF_OR_IMAGE"):
        raise CustodyUnavailable


def read_verified(fixture_id, family):
    return _read(fixture_id, family, FIXTURES.get(fixture_id))


def read_extraction_source(fixture_id, family):
    return _read(fixture_id, family, EXTRACTION_FIXTURES.get(fixture_id) if extraction_enabled() else None)


def verify_intake(fixture_id, family):
    fixture, _ = _read(fixture_id, family, intake_fixture(fixture_id))
    return fixture


def verify(fixture_id, family):
    fixture, _ = read_verified(fixture_id, family)
    return fixture
