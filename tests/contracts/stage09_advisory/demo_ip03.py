"""Runnable demonstration (read-only): the IP03 quantity-discrepancy result at the Stage 09 advisory boundary.

Prints what the contract does with a real Stage 08 result: it is validated, represented as advice, and every Backend mapping that is not
established stays explicit. Nothing is sent, stored or approved. Run: python3 tests/contracts/stage09_advisory/demo_ip03.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "packages", "contracts"))
import stage09_advisory as s09  # noqa: E402


def main():
    with open(os.path.join(HERE, "fixtures", "ip03.cmp.json"), encoding="utf-8") as fh:
        source = json.load(fh)
    result = s09.adapt(source)
    if not result.valid:
        print(json.dumps(result.errors, indent=2))
        return 1
    adv = result.advisory
    finding = next(f for f in adv["findings"] if f["review_required_by_source"])
    summary = {
        "advisory_id": adv["advisory_id"],
        "authority": adv["authority"],
        "source": {k: adv["source"][k] for k in ("comparison_id", "pair_id", "overall_status", "result_category")},
        "relationship": {k: adv["relationship"][k] for k in ("mode", "independently_verified", "backend_link")},
        "documents": [{"role": d["role"], "type": d["source_document_type"], "family_mapping": d["family_mapping"]["status"],
                       "backend_binding": d["backend_binding"]} for d in adv["documents"]],
        "review_required_finding": {
            "id": finding["source_finding_id"], "source_outcome": finding["source_outcome"], "reason_codes": finding["reason_codes"],
            "values": [finding["sides"]["first"]["raw_value"], finding["sides"]["second"]["raw_value"]],
            "outcome_mapping": finding["mappings"]["outcome"]["status"], "units_mapping": finding["mappings"]["units"]["status"],
            "scope_mapping": finding["mappings"]["scope"]["status"],
        },
        "mapping_summary": adv["mapping_summary"],
    }
    print(json.dumps(summary, indent=2, sort_keys=True))
    print("\nNo Backend document-version id exists, no outcome was translated, and nothing was persisted or approved.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
