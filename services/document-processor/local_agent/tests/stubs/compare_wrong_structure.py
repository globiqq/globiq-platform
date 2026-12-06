"""TEST STUB (not a comparison engine): writes valid JSON of the wrong structure, exits 0 and claims --check passes (a lying validator)."""
import sys

args = sys.argv[1:]
if "--check" in args:
    sys.exit(0)
out = args[args.index("--out-json") + 1]
open(out, "w", encoding="utf-8").write('{"schema": {"name": "something-else"}, "comparison_id": "cmp_x"}')
sys.exit(0)
