"""Bounded synthetic walkthrough of the Stage 09 boundaries (Phases 02, 04, 05). Read-only; stores and sends nothing.

Each boundary is reported for what it is. Where nothing is connected, it says so; no step is simulated to look connected.

  python3 tests/contracts/stage09_advisory/demo_phase04_05.py [--write-advisory PATH]

--write-advisory writes the validated advisory JSON (the file the Review Workspace can preview locally); the path must not exist.
"""
import argparse
import json
import os
import sys
from uuid import uuid4

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "packages", "contracts"))
import stage09_advisory as s09  # noqa: E402


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--write-advisory", default=None)
    args = parser.parse_args(argv)
    with open(os.path.join(HERE, "fixtures", "ip03.cmp.json"), encoding="utf-8") as fh:
        source = json.load(fh)

    print("1. Stage 08 result (a real, unchanged cmp-0.1 output)")
    print("   comparison", source["comparison_id"], "| category", source["overall_assessment"]["result_category"],
          "| relationship", source["relationship"]["mode"], "(independently_verified:", source["relationship"]["independently_verified"], ")")

    print("2. Stage 09 advisory contract validation (pure)")
    adapted = s09.adapt(source)
    if not adapted.valid:
        print("   REJECTED:", [e["code"] for e in adapted.errors])
        return 1
    advisory = adapted.advisory
    print("   VALID", advisory["advisory_id"], "| authority:", advisory["authority"]["class"], "| Backend bindings:",
          {d["backend_binding"]["status"] for d in advisory["documents"]}, "| pair displayable:", advisory["mapping_summary"]["pair_displayable_against_backend"])

    print("3. Pre-persistence validation (pure) with SYNTHETIC bindings supplied by this script, NOT looked up in any Backend")
    docs = advisory["documents"]
    bindings = {"organization_id": str(uuid4()), "case_id": str(uuid4()),
                "first": {"document_id": str(uuid4()), "version_id": str(uuid4()), "digest": docs[0]["source_digest"]},
                "second": {"document_id": str(uuid4()), "version_id": str(uuid4()), "digest": docs[1]["source_digest"]}}
    decision = s09.prepare_storage(advisory, bindings)
    print("   accepted:", decision.accepted, "| payload digest", decision.record["payload_digest"][:16], "| this is NOT an authorization")
    bad = json.loads(json.dumps(bindings))
    bad["second"]["digest"] = "0" * 64
    print("   a version whose digest differs is refused:", s09.prepare_storage(advisory, bad).errors[0]["code"])

    print("4. Authorized immutable persistence: NOT CONNECTED")
    print("   The database-level draft was verified on a local PostgreSQL 17.11 but is not in this repository; no service writes advisories.")
    print("5. Backend read projection of a stored advisory: NOT CONNECTED (nothing is stored, no projection exists)")
    print("6. Human Review interface: reads the five existing Backend routes, and previews an advisory FILE locally")
    print("   (labelled machine advice, not a review result, not verified, not linked to any Backend version)")

    if args.write_advisory:
        if os.path.exists(args.write_advisory):
            print("   refusing to overwrite", args.write_advisory)
            return 1
        with open(args.write_advisory, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps(advisory, indent=2, sort_keys=True) + "\n")
        print("   wrote", args.write_advisory)
    return 0


if __name__ == "__main__":
    sys.exit(main())
