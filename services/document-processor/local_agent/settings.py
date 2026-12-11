"""Limits and locations of the local agent. Everything here is a LOCAL safety bound, not a production policy, and none of it changes an NLP stage rule or threshold."""
import os
import tempfile
from pathlib import Path

PACKAGE_DIR = Path(__file__).resolve().parent
PROCESSOR_DIR = PACKAGE_DIR.parent                       # services/document-processor
NLP_ROOT = PROCESSOR_DIR / "ragab_nlp"                   # the existing seven-stage workspace (unchanged)
REPO_ROOT = PROCESSOR_DIR.parents[1]
CONTRACTS_DIR = REPO_ROOT / "packages" / "contracts"     # the Stage 09 advisory contract (pure code)
FIXTURES_DIR = NLP_ROOT / "evaluation" / "comparison_fixtures"

# Upload / processing bounds.
MAX_UPLOAD_BYTES = 10 * 1024 * 1024        # per PDF; the Intake default (25 MB) is tightened for a local tool
MAX_PAGES = 30                             # a local resource bound applied before the NLP chain runs
MAX_STAGED_UPLOADS = 8                     # uploaded but not yet used files
WORKER_TIMEOUT_S = 240                     # one document through the seven stages
COMPARE_TIMEOUT_S = 90
MAX_RUNS_KEPT = 12                         # oldest runs are deleted beyond this
RUN_TTL_S = 2 * 60 * 60                    # a run folder is deleted after two hours
MAX_JSON_BODY = 16 * 1024                  # request bodies other than a PDF upload
MAX_OUTPUT_READ = 24 * 1024 * 1024         # largest stage file the server will read back

# Excel Trade Reconciliation (the spreadsheet path). Local safety bounds only.
EXCEL_PACKAGE_DIR = PROCESSOR_DIR / "excel_reconciliation"
EXCEL_FIXTURES_DIR = EXCEL_PACKAGE_DIR / "fixtures" / "synthetic"
MAX_XLSX_BYTES = 5 * 1024 * 1024            # per workbook (the engine's own intake limit is the same)
MAX_STAGED_XLSX = 8
XL_WORKER_TIMEOUT_S = 90                    # inspection or reconciliation of two workbooks
XL_MAX_CONCURRENT_WORKERS = 2
MAX_XL_JSON_BODY = 64 * 1024                # a mapping confirmation for two workbooks

DEFAULT_HOST = "127.0.0.1"                 # loopback only; the server refuses any other bind address
DEFAULT_PORT = 8765
ALLOWED_ORIGINS = ("http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:4173", "http://127.0.0.1:4173")


def workspace_base():
    """Private temporary workspace. Default: <system temp>/globiq_local_agent. Never inside the repository, never a user-supplied path from the web interface."""
    configured = os.environ.get("GLOBIQ_LOCAL_AGENT_DIR")
    return Path(configured) if configured else Path(tempfile.gettempdir()) / "globiq_local_agent"
