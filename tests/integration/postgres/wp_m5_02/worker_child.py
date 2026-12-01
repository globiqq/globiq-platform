"""Run one genuine dispatch or protected-execution checkpoint with one login."""

import json
import os
from pathlib import Path
import signal
import sys
from uuid import UUID

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "apps/api/src"))


def main():
    config = json.loads(sys.stdin.readline())
    if os.environ.get("GLOBIQ_ENV") != "ci-synthetic" or config["database"]["HOST"] != "127.0.0.1":
        raise RuntimeError("Unverified worker environment")
    dispatch = config["phase"] == "claim"
    if dispatch:
        if set(config["settings"]) != {"EXTRACTION_WORKER_LEASE_SECONDS"} or os.getuid() != 65534:
            raise RuntimeError("Dispatch process did not receive isolated settings")
        for name in ("environ", "fd"):
            target = Path("/proc") / str(int(config["supervisor"])) / name
            try:
                if name == "fd":
                    tuple(target.iterdir())
                else:
                    target.read_bytes()
            except PermissionError:
                continue
            raise RuntimeError("Dispatch process can access the trusted supervisor")
    os.environ["GLOBIQ_SECRET_KEY"] = config["settings"].get("SECRET_KEY", "isolated-synthetic-dispatch")
    import django
    from django.conf import settings
    from django.db import connection
    from globiq.config import settings as defaults

    settings.configure(**{
        **{k: v for k, v in vars(defaults).items() if k.isupper()},
        **config["settings"], "DATABASES": {"default": config["database"]},
    })
    django.setup()
    from globiq.capabilities.trade_execution.documents import extraction_jobs

    with connection.cursor() as cursor:
        cursor.execute("SELECT current_database(), session_user, current_setting('server_version_num')")
        if cursor.fetchone() != (config["database"]["NAME"], config["database"]["USER"], "170011"):
            raise RuntimeError("Unverified worker target")
        cursor.execute("SET ROLE globiq_extraction_worker" if dispatch else "SET ROLE globiq_extraction_executor")
    job_id = UUID(config["job"])
    try:
        if config["phase"] == "reconcile":
            print(json.dumps({"pid": os.getpid(), "state": extraction_jobs.reconcile(job_id)}), flush=True)
            return
        if dispatch:
            lease = extraction_jobs.claim()
            if lease is None or lease.job_id != job_id:
                raise RuntimeError("Dispatch did not claim the expected job")
            print(json.dumps({"pid": os.getpid(), "state": "CLAIM_COMMITTED", "uid": os.getuid(),
                              "owner": str(lease.owner), "generation": lease.generation}), flush=True)
        elif config["phase"] in ("finish", "lost_ack"):
            lease = extraction_jobs.Lease(job_id, UUID(config["lease"]["owner"]), config["lease"]["generation"])
            extraction_jobs.execute(lease)
            if extraction_jobs.reconcile(lease.job_id) != "COMPLETED":
                raise RuntimeError("Executor did not commit the expected result")
            print(json.dumps({"pid": os.getpid(), "state": "RESULT_COMMITTED"}), flush=True)
        else:
            raise RuntimeError("Unsupported synthetic operation")
        if dispatch and config["hold"]:
            if sys.stdin.readline() != "kill\n":
                raise RuntimeError("Dispatch crash signal missing")
            os.kill(os.getpid(), signal.SIGKILL)
        if config["phase"] == "lost_ack":
            sys.stdin.readline()  # Parent kills the executor at the reported checkpoint.
    finally:
        connection.close()


if __name__ == "__main__":
    main()
