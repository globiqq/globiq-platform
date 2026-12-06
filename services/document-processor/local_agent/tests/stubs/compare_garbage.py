"""TEST STUB (not a comparison engine): writes a result that is not JSON and exits 0."""
import sys

args = sys.argv[1:]
if "--check" in args:
    sys.exit(0)
out = args[args.index("--out-json") + 1]
open(out, "w", encoding="utf-8").write("this is { not json")
sys.exit(0)
