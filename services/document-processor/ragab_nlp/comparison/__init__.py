"""Document Comparison 0.1 - a deterministic, rule-based consumer of finished Stage 07 (out-0.1) Output documents.

It runs AFTER the seven NLP stages and never edits them: it reads two `07_output.json` files, a declared relationship and its own rule catalogue (config/comparison_rules.json), and writes one
comparison result (schema cmp-0.1) plus a human-readable report. No ML model, no PDF access, no Backend. A comparison result is NOT an approval and NOT a compliance certification.

Import convention (same as the other stages: scripts add their folder to sys.path): put the project root (the folder that holds `comparison/`) on sys.path, then `import comparison`.
"""
import sys

sys.dont_write_bytecode = True

ENGINE_VERSION = "0.1"
SCHEMA_NAME = "globiq.document_comparison"
SCHEMA_VERSION = "cmp-0.1"
