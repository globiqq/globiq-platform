"""Run one real worker lifecycle checkpoint with only the run-owned worker login."""

import json
import os
from pathlib import Path
import sys
from uuid import UUID

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "apps/api/src"))


def main():
    config = json.loads(sys.stdin.readline())
    if os.environ.get("GLOBIQ_ENV") != "ci-synthetic" or config["database"]["HOST"] != "127.0.0.1":
        raise RuntimeError("Unverified worker environment")
    os.environ["GLOBIQ_SECRET_KEY"] = config["settings"]["SECRET_KEY"]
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
        cursor.execute("SET ROLE globiq_extraction_worker")
    try:
        if config["phase"] == "reconcile":
            print(extraction_jobs.reconcile(UUID(config["job"])), flush=True)
            return
        lease = extraction_jobs.claim()
        if lease is None or lease.job_id != UUID(config["job"]):
            raise RuntimeError("Worker did not claim the expected job")
        if config["phase"] == "claim":
            print("CLAIM_COMMITTED", flush=True)
        else:
            extraction_jobs.execute(lease)
            if extraction_jobs.reconcile(lease.job_id) != "COMPLETED":
                raise RuntimeError("Worker did not commit the expected result")
            print("RESULT_COMMITTED", flush=True)
        if config["phase"] in ("claim", "lost_ack"):
            sys.stdin.readline()  # Parent kills this process at the reported checkpoint.
    finally:
        connection.close()


if __name__ == "__main__":
    main()
