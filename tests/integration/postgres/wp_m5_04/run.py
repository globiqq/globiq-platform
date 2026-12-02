"""Invoke the existing real PostgreSQL harness with the disposable namespace cases."""

import argparse
from importlib.util import module_from_spec, spec_from_file_location
import os
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
TOOLS = ("/usr/bin/sudo", "/usr/bin/timeout", "/usr/bin/unshare", "/usr/bin/python3.12",
         "/usr/bin/mount", "/usr/sbin/ip")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    args = parser.parse_args()
    spec = spec_from_file_location("existing_worker_runner", HERE.parent / "wp_m5_02/run.py")
    runner = module_from_spec(spec)
    spec.loader.exec_module(runner)
    try:
        runner.verify_environment(args.run_id)
        if not all(os.access(tool, os.X_OK) for tool in TOOLS):
            raise runner.ProofError("BLOCKED_ENV: required Ubuntu namespace tools are unavailable")
        preflight = subprocess.run(
            ["/usr/bin/sudo", "-n", "--", "/usr/bin/unshare", "--net", "--mount", "--pid", "--fork",
             "/usr/bin/true"],
            stdin=subprocess.DEVNULL, capture_output=True, timeout=10,
        )
        if preflight.returncode:
            raise runner.ProofError("BLOCKED_ENV: disposable network, mount or PID namespace creation denied")
    except (runner.ProofError, subprocess.TimeoutExpired) as exc:
        print(exc, flush=True)
        return 2
    sys.path.insert(0, str(HERE))
    sys.path.insert(0, str(HERE.parent / "wp_m5_02"))
    os.environ["GLOBIQ_WP_M5_04_NAMESPACE_PROOF"] = "1"
    try:
        return runner.main()
    finally:
        os.environ.pop("GLOBIQ_WP_M5_04_NAMESPACE_PROOF", None)


if __name__ == "__main__":
    sys.exit(main())
