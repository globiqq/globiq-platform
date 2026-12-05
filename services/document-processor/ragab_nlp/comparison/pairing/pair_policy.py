"""Pair eligibility and relationship provenance.

Three things are kept apart and never merged into one success flag:
  1. RELATIONSHIP provenance : why the two documents are being compared at all (a declared synthetic fixture, an unverified dataset candidate, or nothing).
  2. FIELD outcomes          : what the rules say (MATCH, MISMATCH ...).
  3. PROCESSING quality      : what the seven stages did to each document.

There is no `verified` relationship mode. A shared reference number is not a relationship (config/comparison_pairs.json, preconditions). This module only decides whether a comparison MAY run and
how its relationship must be labelled; it never links documents by looking at their values.
"""
import sys

sys.dont_write_bytecode = True

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from comparison.models import vocabulary as V  # noqa: E402

PAIRS_PATH = ROOT / "config" / "comparison_pairs.json"
RULES_PATH = ROOT / "config" / "comparison_rules.json"


def load_pair_catalogue(path=None):
    return json.loads(Path(path or PAIRS_PATH).read_text(encoding="utf-8-sig"))


def load_rules(path=None):
    return json.loads(Path(path or RULES_PATH).read_text(encoding="utf-8-sig"))


# ------------------------------------------------------------------------------------------------------------- relationship claims
def claim_from_fixture_manifest(manifest_path, case_id=None):
    """A trusted TEST-FIXTURE assumption: a manifest says these synthetic documents form one test transaction. It is bound to the documents' SHA-256, so it cannot silently apply to other bytes."""
    p = Path(manifest_path)
    m = json.loads(p.read_text(encoding="utf-8-sig"))
    return {"mode": V.REL_SYNTHETIC, "source": {"kind": "fixture_manifest", "file": p.name, "fixture_id": m.get("fixture_id"), "case_id": case_id or m.get("case_id"),
                                                "synthetic": m.get("synthetic"), "pair_id": m.get("pair_id"), "statement": (m.get("relationship") or {}).get("statement"),
                                                "document_digests": sorted(d.get("sha256") for d in m.get("documents", []) if d.get("sha256"))}}


def claim_from_audit(manifest_path, set_id):
    """An UNVERIFIED dataset candidate taken from the readiness audit's manifest (read-only): the audit's own category is carried through, never upgraded."""
    p = Path(manifest_path)
    m = json.loads(p.read_text(encoding="utf-8-sig"))
    for s in m.get("sets", []):
        if s.get("set") == set_id:
            status = s.get("dataset_pair_status") or ""
            digits = [c for c in status.split("_")[1:2] if c.isdigit()]
            docs = [d.get("sha256_original_bytes") for d in s.get("documents", []) if d.get("sha256_original_bytes")]
            return {"mode": V.REL_DATASET, "source": {"kind": "audit_manifest", "file": p.name, "set": set_id, "pair_id": s.get("pair"), "audit_status": status,
                                                      "audit_category": int(digits[0]) if digits else None, "title": s.get("title"), "document_digests": sorted(set(docs))}}
    raise KeyError("set %r is not in %s" % (set_id, p.name))


def claim_unresolved(reason="no relationship was declared"):
    return {"mode": V.REL_UNRESOLVED, "source": {"kind": "none", "reason": reason}}


def _label(mode):
    return {V.REL_SYNTHETIC: "ASSUMED - synthetic test fixture (trusted fixture assumption, NOT verified)",
            V.REL_DATASET: "EXPERIMENTAL - unverified dataset candidate (NOT verified)",
            V.REL_UNRESOLVED: "UNRESOLVED - no relationship declared"}[mode]


def evaluate_relationship(claim, digest_a, digest_b, pair_id, experimental=False):
    """-> (relationship record, refusal reasons). The record states the provenance; `independently_verified` is ALWAYS false."""
    claim = claim or claim_unresolved()
    mode = claim.get("mode")
    src = dict(claim.get("source") or {})
    reasons = []
    caveats = ["Relationship provenance is separate from field outcomes and from document processing quality.",
               "A repeated reference number or a similar name is not proof that two documents belong together."]
    if mode == V.REL_SYNTHETIC:
        basis = "declared by the fixture manifest %s (case %s); the manifest says the documents are SYNTHETIC and form one test transaction" % (src.get("fixture_id"), src.get("case_id"))
        caveats.append("The assumption makes the comparison runnable. It does not say the contents agree: the extracted values are still compared and real differences are reported.")
        if src.get("synthetic") is not True:
            reasons.append({"code": "RELATIONSHIP_CLAIM_INVALID", "detail": "the fixture manifest does not declare synthetic: true; the fixture assumption is only allowed for declared synthetic documents"})
        if pair_id and src.get("pair_id") not in (None, pair_id):
            reasons.append({"code": "RELATIONSHIP_CLAIM_INVALID", "detail": "the fixture manifest declares pair %r, the comparison is for %r" % (src.get("pair_id"), pair_id)})
        missing = [d[:12] for d in (digest_a, digest_b) if d and d not in (src.get("document_digests") or [])]
        if missing:
            reasons.append({"code": "RELATIONSHIP_CLAIM_INVALID", "detail": "the manifest does not list the documents with SHA-256 starting %s: the assumption cannot be applied to other bytes" % ", ".join(missing)})
    elif mode == V.REL_DATASET:
        basis = "dataset candidate from the readiness audit (%s, set %s, audit status %s): documentary evidence only, no explicit link exists in the dataset" % (src.get("file"), src.get("set"), src.get("audit_status"))
        caveats.append("Experimental mode: the pair is exercised to test the engine. The relationship stays unverified; a result must not be read as a statement about the real business transaction.")
        if not experimental:
            reasons.append({"code": "EXPERIMENTAL_MODE_REQUIRED", "detail": "dataset candidate pairs are only compared in explicitly labelled experimental mode (--experimental)"})
        missing = [d[:12] for d in (digest_a, digest_b) if d and d not in (src.get("document_digests") or [])]
        if missing:
            reasons.append({"code": "RELATIONSHIP_CLAIM_INVALID", "detail": "the audit manifest set does not list the documents with SHA-256 starting %s" % ", ".join(missing)})
        if pair_id and src.get("pair_id") not in (None, pair_id):
            reasons.append({"code": "RELATIONSHIP_CLAIM_INVALID", "detail": "the audit set is for pair %r, the comparison is for %r" % (src.get("pair_id"), pair_id)})
    else:
        mode = V.REL_UNRESOLVED
        basis = src.get("reason") or "no relationship was declared"
        reasons.append({"code": "RELATIONSHIP_UNRESOLVED", "detail": "no declared relationship: the engine does not link documents by their contents and refuses an authoritative comparison"})
    record = {"mode": mode, "label": _label(mode), "basis": basis, "source": src, "independently_verified": False, "caveats": caveats}
    return record, reasons


# ------------------------------------------------------------------------------------------------------------- pair resolution
def resolve_pair(type_x, type_y, requested_pair_id, catalogue, rules):
    """-> (pair dict or None, {"A": view role index, ...} orientation or None, reasons). Only the configured pairs; nothing is added."""
    reasons = []
    for t, name in ((type_x, "first"), (type_y, "second")):
        if not t:
            reasons.append({"code": "TYPE_UNRESOLVED", "detail": "the %s document has no resolved document type" % name})
    if reasons:
        return None, None, reasons
    pairs = {p["id"]: p for p in catalogue.get("pairs", [])}
    if requested_pair_id:
        cand = [pairs[requested_pair_id]] if requested_pair_id in pairs else []
        if not cand:
            return None, None, [{"code": "PAIR_NOT_CONFIGURED", "detail": "pair %r is not one of the configured pairs %s" % (requested_pair_id, sorted(pairs))}]
    else:
        cand = [p for p in pairs.values() if sorted(p["types"]) == sorted([type_x, type_y])]
    if not cand:
        return None, None, [{"code": "PAIR_NOT_CONFIGURED", "detail": "%s <-> %s is not a configured comparison pair (configured: %s). No pair is added silently." %
                             (type_x, type_y, ", ".join("%s<->%s" % tuple(p["types"]) for p in pairs.values()))}]
    pair = cand[0]
    if sorted(pair["types"]) != sorted([type_x, type_y]):
        return None, None, [{"code": "PAIR_TYPES_MISMATCH", "detail": "pair %r needs %s and %s, the documents are %s and %s" % (pair["id"], pair["types"][0], pair["types"][1], type_x, type_y)}]
    if pair["id"] not in rules.get("pairs", {}):
        return None, None, [{"code": "PAIR_NOT_CONFIGURED", "detail": "pair %r is configured but config/comparison_rules.json has no rule set for it" % pair["id"]}]
    first_is_a = (type_x == pair["types"][0])
    return pair, {"A": "x" if first_is_a else "y", "B": "y" if first_is_a else "x"}, []
