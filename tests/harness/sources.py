"""Read-only access to the harness inputs, from the Git index.

Inputs are read as committed blobs (via scripts/docs_integrity/gitdata.py), so
results do not depend on local line endings or untracked files. The protected
originals are only read; nothing from them is imported or executed.
"""
import csv
import hashlib
import io
import json
import os
import posixpath
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'scripts', 'docs_integrity'))
import gitdata  # noqa: E402

ARCH = 'docs/09-backend-architecture/Backend-Architecture'
PLAN = 'docs/10-backend-implementation/Backend-Implementation-Plan'
STAGE6 = f'{ARCH}/06_Interactions_and_API_Contracts/contracts'
STAGE11_COPY = f'{ARCH}/11_Detailed_Backend_Design/source_stage6_contracts'
OPENAPI = f'{ARCH}/11_Detailed_Backend_Design/proposed_openapi.json'
PRODUCT_TESTS = f'{PLAN}/02_Work_Breakdown/registers/TEST_TO_WORK_PACKAGE.csv'
LEDGER = 'docs/10-backend-implementation/source-of-truth/APPROVAL_LEDGER.md'
FIXTURES = 'tests/harness/FIXTURES.csv'
INVOICE_PL = 'tests/fixtures/synthetic/invoice_pl'
INVOICE_PL_INVENTORY = f'{INVOICE_PL}/FIXTURE_INVENTORY.csv'

ROOT = gitdata.repo_root(HERE)
_index = None


def index():
    global _index
    if _index is None:
        _index = gitdata.Index(ROOT)
    return _index


def read(path):
    return index().read(path)


def has(path):
    return path in index().oid


def sha256(path):
    return hashlib.sha256(read(path)).hexdigest()


def load_json(path):
    return json.loads(read(path).decode('utf-8'))


def listdir(folder, suffix):
    """Tracked files directly inside `folder` ending in `suffix`, sorted."""
    prefix = folder.rstrip('/') + '/'
    return sorted(p for p in index().paths()
                  if p.startswith(prefix) and '/' not in p[len(prefix):] and p.endswith(suffix))


def contract_names(folder=STAGE6):
    return [posixpath.basename(p)[:-len('.schema.json')] for p in listdir(f'{folder}/schemas', '.schema.json')]


def read_csv(path):
    return list(csv.DictReader(io.StringIO(read(path).decode('utf-8-sig'))))


def ledger_text():
    return read(LEDGER).decode('utf-8') if has(LEDGER) else ''


def fixture_digest():
    """SHA-256 over the qualified fixture manifest's (path, sha256) pairs, as committed."""
    rows = sorted((r['path'], r['sha256']) for r in read_csv(FIXTURES))
    return hashlib.sha256(''.join(f'{p}\0{h}\n' for p, h in rows).encode('utf-8')).hexdigest()


def git(*args):
    out = subprocess.run(['git', '-C', ROOT, *args], capture_output=True, text=True)
    return out.stdout.strip() if out.returncode == 0 else ''
