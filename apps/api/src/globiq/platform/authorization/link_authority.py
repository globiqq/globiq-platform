"""BE-M07 trusted facts. Positive issuers exist only in the disposable test runner."""

from dataclasses import dataclass
from uuid import UUID

from . import scope_review_authority as review
from .review_authority import PersonBinding, Validity

PURPOSE = "internal_synthetic_version_scope_link"
OPERATION = "confirm_version_scope_link"
MAPPING = "syn-m307-mapping-a"
RELATION = ("SYN-SHIP-M307-01", "LOT-SYN-A", "SYN-INV-LINE-01", "SYN-PL-LINE-01")
PROJECTION = ("reference", "revision", "disposition")


@dataclass(frozen=True)
class LinkProfile:
    mapping_ref: str
    revision: int
    relation: tuple[str, str, str, str]
    endpoints: tuple[tuple[str, str, str, str], tuple[str, str, str, str]]
    mapping_digest: str
    attestation_ref: str
    attestation_digest: str
    evidence_digest: str
    # Added for WP-M4-02. The defaults reproduce the accepted S1 and S2
    # behaviour exactly: one implicit pair per mapping, version 1 on both
    # endpoints, the ambient review package, and O23 as the only comparison.
    pair_ref: str | None = None
    version_numbers: tuple[int, int] = (1, 1)
    package: str | None = None
    operations: tuple[str, ...] = ("O22", "LINK_READ", "O23")

    def permits(self, operation):
        return type(operation) is str and operation in self.operations

    def expected_number(self, side):
        return self.version_numbers[0 if side == "invoice" else 1]


S1 = LinkProfile(
    MAPPING, 1, RELATION,
    (
        ("invoice", "IV-01", "COMMERCIAL_INVOICE", "1302f028f0fca6467d082422ae2e7e13f390b2227548bc1017059da438e87b26"),
        ("packing", "PV-01", "PACKING_LIST", "f40e5d173f197f84f920a21594bd2815756b2a6229561cde8cb9fefb7538f6da"),
    ),
    review.MAPPING_DIGEST, review.ATTESTATION_REF, review.ATTESTATION_DIGEST, review.EVIDENCE_DIGEST,
)
S2 = LinkProfile(
    "syn-m307-mapping-b", 1, ("SYN-SHIP-M307-03", "LOT-SYN-A", "SYN-INV-LINE-03", "SYN-PL-LINE-03"),
    (
        ("invoice", "IV-03", "COMMERCIAL_INVOICE", "b5c551a4074d52f321a4f189c06ee31a6748c999576e98cd288c67ef295f1544"),
        ("packing", "PV-03", "PACKING_LIST", "9c2462c4c73c946321174179a77d9ccdc2bdc983fd6ad25df96d7599f77ab13d"),
    ),
    "a9d4b00686ac7704637b6f9a9b659cfa1b48d0785211ecdc49211586cee3c636",
    "syn-m307-mapping-attestation-s2-r1",
    "67c4d590e2b883e98e822f0c13e4953e5996f207e9557f2002de38c20aa1d2da",
    "8b507a3ad378411ce38e4e0e9c5569fc051940215808a02b55b0c39dc35b9938",
)


# WP-M4-02 registered immutable pair profiles (L-077/L-078). Both profiles
# share one mapping revision; they are distinguished by their exact pair and
# exact source versions, never by the mapping reference alone.
M402_MAPPING = "syn-m402-mapping-r1"
M402_SHIPMENT = "SYN-SHIP-M402-01"
M402_LOT = "LOT-SYN-A"
M402_PACKING_LINE = "SYN-PL-LINE-M402-01"
IV01 = "1302f028f0fca6467d082422ae2e7e13f390b2227548bc1017059da438e87b26"
IV02 = "ed36d27597a2413a7548333059bec2b68e958ee9860c0e087d9435e4e5d1f963"
PV01 = "f40e5d173f197f84f920a21594bd2815756b2a6229561cde8cb9fefb7538f6da"
M402_PACKING_ENDPOINT = ("packing", "PV-01", "PACKING_LIST", PV01)

M402_ORIGINAL = LinkProfile(
    M402_MAPPING, 1, (M402_SHIPMENT, M402_LOT, "SYN-INV-LINE-M402-01", M402_PACKING_LINE),
    (("invoice", "IV-01", "COMMERCIAL_INVOICE", IV01), M402_PACKING_ENDPOINT),
    review.M402_MAPPING_DIGEST, review.M402_ATTESTATION_REF, review.M402_ATTESTATION_DIGEST,
    review.M402_EVIDENCE_DIGEST,
    pair_ref="syn-m402-original-r1", version_numbers=(1, 1), package=review.M402,
    operations=("O22", "LINK_READ", "O23"),
)
M402_RECHECK = LinkProfile(
    M402_MAPPING, 1, (M402_SHIPMENT, M402_LOT, "SYN-INV-LINE-M402-02", M402_PACKING_LINE),
    (("invoice", "IV-02", "COMMERCIAL_INVOICE", IV02), M402_PACKING_ENDPOINT),
    review.M402_MAPPING_DIGEST, review.M402_ATTESTATION_REF, review.M402_ATTESTATION_DIGEST,
    review.M402_EVIDENCE_DIGEST,
    pair_ref="syn-m402-recheck-r1", version_numbers=(2, 1), package=review.M402,
    operations=("O22", "LINK_READ", "O24"),
)
# IV-02 is the qualified successor of IV-01 only; no other lineage is permitted.
M402_SUCCESSION = (M402_ORIGINAL.pair_ref, M402_RECHECK.pair_ref)
_PAIRS = {profile.pair_ref: profile for profile in (M402_ORIGINAL, M402_RECHECK)}


def profile_for(mapping_ref):
    if type(mapping_ref) is str:
        return {S1.mapping_ref: S1, S2.mapping_ref: S2}.get(mapping_ref)
    return None


def profile_for_pair(pair_ref):
    """Resolve one registered immutable pair profile by its exact pair reference.

    Both M402 profiles share a mapping reference, so resolution by mapping
    alone is ambiguous and is deliberately not offered for them.
    """
    if type(pair_ref) is not str:
        return None
    return _PAIRS.get(pair_ref)


@dataclass(frozen=True)
class Grant:
    reference: UUID
    issuer: str
    actor: PersonBinding
    scope: tuple  # organization, case, invoice document/version, packing document/version
    coverage: tuple
    relation: tuple
    mapping_ref: str
    attestation_digest: str
    action: str
    purpose: str
    fields: tuple
    policy_revision: int
    scope_revision: int
    validity: Validity


def qualified_grant(scope, actor_id, action):
    """Writers must serialize on the same actor, organization and exact version locks."""
    return None
