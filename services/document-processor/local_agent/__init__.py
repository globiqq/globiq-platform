"""Local Document Agent (Stage 09 Phase 06): a bounded, LOCAL, SYNTHETIC-DATA-ONLY driver for the existing NLP Stages 01-07 and the Stage 08 comparison.

What it is: orchestration. It saves two PDFs into a private, temporary run folder, runs the existing seven-stage chain on each (in a controlled subprocess), runs the existing Stage 08
engine on the two Stage 07 outputs under an explicitly declared relationship, adapts the result with the existing Stage 09 advisory contract and writes a reproducible report.

What it is not: no NLP stage is re-implemented here, nothing is written to the Backend (no ComparisonRun, Finding, DocumentVersion, review or link), no Backend module is imported, and
no result is an approval, a verified relationship or a production record. See docs/05-contracts/stage-09-human-review/phase06/.
"""

AGENT_NAME = "globiq.local_document_agent"
AGENT_VERSION = "local-agent/1"
WORKER_VERSION = "local-agent-worker/1"
RUN_SCHEMA = "local-agent-run/1"
