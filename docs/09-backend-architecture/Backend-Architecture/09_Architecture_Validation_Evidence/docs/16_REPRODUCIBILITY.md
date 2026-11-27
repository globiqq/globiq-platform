# How to re-run Stage9 local reference evidence

Prerequisites: Python 3.13+, pytest, jsonschema, referencing, fastapi, httpx and pydantic in a local isolated environment. Do not run with customer data. No Docker/DB server is needed for the included reference tests.

From the unzipped Stage9 root:

```bash
cd spikes
python -m pytest -q -rxX --disable-warnings --junitxml=../evidence/pytest_results.xml
```

The included `inputs/stage6/contracts` source snapshots are exact copies of Stage6 contracts and examples; check `evidence/source_snapshot_sha256.csv` for original/copy SHA256. The tests use an offline `referencing.Registry` and do not fetch the sample `$id` host URLs.

**Expected baseline as originally run:** 72 passed, 1 expected xfail, 0 failed. OS/python/library changes may affect results; compare to `evidence/environment_versions.json` before troubleshooting. XFAIL means that a JSON Schema cannot on its own establish server-side authorization.

**Warning:** This reference is deliberately simplified and **not suitable to run as a customer-facing service**. The `x-user` header is an artificial test caller; it is not authentication, cannot replace secure sessions/OIDC, and must never be deployed.
