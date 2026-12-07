"""TEST STUB (not the worker): reports a failure in the extraction stage and writes no Output file."""
import argparse
import json
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--pdf")
ap.add_argument("--out-dir")
ap.add_argument("--max-pages")
ap.add_argument("--max-bytes")
a = ap.parse_args()
stages = ["intake", "reading", "understanding", "extraction", "interpretation", "evidence", "output"]
status = {"worker": "stub", "document_sha256": "0" * 64, "stages": [{"stage": s, "ran": i <= 3, "native_status": ("accepted" if i == 0 else "error" if i == 3 else "completed" if i < 3 else "not_run"), "error": None} for i, s in enumerate(stages)],
          "failed_stage": "extraction", "error": {"type": "ValueError", "message": "simulated failure"}, "output_file": None, "source_unchanged": True}
Path(a.out_dir, "worker_status.json").write_text(json.dumps(status), encoding="utf-8")
