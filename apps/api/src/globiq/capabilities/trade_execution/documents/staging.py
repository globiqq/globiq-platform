"""Verify the exact approved structured JSON bytes in private fixture custody."""

from dataclasses import dataclass
import hashlib
import json
from pathlib import Path

from django.conf import settings

from ....platform.identity.membership.services import Denied
from .models import Family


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


class CustodyUnavailable(Exception):
    pass


def verify(fixture_id, family):
    fixture = FIXTURES.get(fixture_id)
    if fixture is None or family != fixture.family:
        raise Denied
    if not settings.DOCUMENT_FIXTURE_ROOT:
        raise CustodyUnavailable
    root = Path(settings.DOCUMENT_FIXTURE_ROOT)
    path = root / f"{fixture_id}.content.json"
    try:
        if root.is_symlink() or root.stat().st_mode & 0o222 or path.is_symlink() or not path.is_file() \
                or path.stat().st_mode & 0o222:
            raise CustodyUnavailable
        with path.open("rb") as stream:
            data = stream.read(fixture.byte_count + 1)
    except OSError:
        raise CustodyUnavailable from None
    if len(data) != fixture.byte_count or hashlib.sha256(data).hexdigest() != fixture.digest:
        raise CustodyUnavailable
    metadata = json.loads(data)
    if (metadata["fixture_id"], metadata["document_type"], metadata["version"], metadata["source_file"]) != (
        fixture_id, family, fixture.number, "NONE_NO_PDF_OR_IMAGE",
    ):
        raise CustodyUnavailable
    return fixture
