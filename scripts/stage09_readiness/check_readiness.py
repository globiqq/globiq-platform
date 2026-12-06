#!/usr/bin/env python3
"""Stage 09 readiness validation (Phase 01) - READ-ONLY.

Inspects the repository and reports whether the Backend-owned Human Review lifecycle can be connected to NLP Stages 01-07 and
Stage 08 (cmp-0.1). It changes no product behavior: it reads files, never imports NLP or Backend code, never opens a network or
database connection, never calls an AI service, and writes only the report files named with --json-out / --md-out.

It does NOT translate values, map document families, approve decisions or verify relationships. Where a mapping or approval is
missing it reports the gap (GAP / BLOCKED_POLICY / BLOCKED_CONTRACT / NOT_VERIFIED). A passing check means "this property was
observed", never "ready for production" and never "approved".

Usage:
    python3 scripts/stage09_readiness/check_readiness.py [--root DIR] [--cmp-result FILE ...] [--cmp-dir DIR]
                                                        [--version-registry FILE ...] [--json-out FILE] [--md-out FILE]
Exit code: 0 the report was produced (whatever the statuses); 2 the tool itself failed.
"""
import argparse
import ast
import csv
import hashlib
import io
import json
import os
import re
import subprocess
import sys

TOOL_VERSION = "0.1.0"
REPORT_SCHEMA = "globiq.stage09_readiness_report/1"
STATUSES = ("PASS", "GAP", "BLOCKED_POLICY", "BLOCKED_CONTRACT", "NOT_VERIFIED", "DEFERRED")
SEVERITIES = ("info", "warning", "blocking")

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_CMP_DIR = os.path.join(HERE, "fixtures", "cmp")

NLP_CANDIDATES = ("services/document-processor/ragab_nlp", "services/document-processor/nlp")
BACKEND = "apps/api/src/globiq/capabilities/trade_execution"
BACKEND_SRC = "apps/api/src"
PKG = "docs/05-contracts/stage-09-human-review"
PKG_DOCS = ("README.md", "CURRENT_BACKEND_CAPABILITIES.md", "STAGE08_TO_BACKEND_CONTRACT_MAPPING.md", "HUMAN_REVIEW_ARCHITECTURE.md",
            "HUMAN_REVIEW_WORKFLOW.md", "REVIEW_STATES_AND_TRANSITIONS.md", "AUTHORIZATION_AND_AUDIT.md",
            "DOCUMENT_VERSION_AND_FRESHNESS.md", "INTEGRATION_GAP_ANALYSIS.md", "IMPLEMENTATION_PLAN.md",
            "TEST_AND_ACCEPTANCE_PLAN.md", "OPEN_DECISIONS.md")
BACKEND_COMPONENTS = {
    "field review": "documents/review.py", "review models": "documents/review_models.py",
    "version-scope link": "links/services.py", "link models": "links/models.py",
    "comparison run": "comparison/services.py", "comparison models": "comparison/models.py",
    "finding": "findings/services.py", "finding models": "findings/models.py",
    "freshness (O36)": "comparison/freshness.py", "recheck (O24)": "comparison/recheck.py",
    "recipient projections": "comparison/projection_queries.py", "evidence read": "documents/evidence_read.py",
}
LEDGER = "docs/10-backend-implementation/source-of-truth/APPROVAL_LEDGER.md"
GATES = "docs/10-backend-implementation/Backend-Implementation-Plan/02_Work_Breakdown/06_POLICY_GATED_BACKLOG.md"
M3_EXIT = "docs/10-backend-implementation/source-of-truth/M3_EXIT_RECORD.md"
FIXTURE_INVENTORY = "tests/fixtures/synthetic/invoice_pl/FIXTURE_INVENTORY.csv"

# Proposed (NOT approved) value-state mapping, quoted from OPEN_DECISIONS.md D-04. The tool never applies it.
PROPOSED_VALUE_STATE_MAP = {"extracted": "PRESENT", "not_present": "MISSING", "ambiguous": "AMBIGUOUS", "unreadable": "UNREADABLE",
                            "not_applicable": "NOT_APPLICABLE", "not_processed_failed": "UNAVAILABLE"}
FORBIDDEN_RESULT_KEYS = ("approved", "verified", "certified", "compliant", "decision", "success")
FORBIDDEN_IMPORTS = ("socket", "http", "urllib", "requests", "ssl", "ftplib", "smtplib", "sqlite3", "psycopg", "psycopg2", "django",
                     "openai", "anthropic", "httpx", "aiohttp")
HEX64 = re.compile(r"^[0-9a-f]{64}$")


def sha_bytes(data):
    """SHA-256 over text with CRLF folded to LF, so the fingerprint does not depend on the checkout's line endings."""
    return hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()


def mk(cid, title, group, status, severity, components, findings, evidence=(), blocking=(), decisions=()):
    assert status in STATUSES, status
    assert severity in SEVERITIES, severity
    return {"id": cid, "title": title, "group": group, "status": status, "severity": severity,
            "components": sorted(set(components)), "findings": list(findings), "evidence_paths": sorted(set(evidence)),
            "blocking_dependencies": sorted(set(blocking)), "decision_ids": sorted(set(decisions))}


class Repo:
    """Read-only view of the repository; remembers the hash of every file it read."""

    def __init__(self, root):
        self.root = os.path.abspath(root)
        self.reads = {}

    def abspath(self, rel):
        return os.path.join(self.root, *rel.split("/"))

    def exists(self, rel):
        return os.path.isfile(self.abspath(rel))

    def read_bytes(self, rel):
        try:
            with open(self.abspath(rel), "rb") as fh:
                data = fh.read()
        except OSError:
            return None
        self.reads[rel] = sha_bytes(data)
        return data

    def text(self, rel):
        data = self.read_bytes(rel)
        return None if data is None else data.decode("utf-8-sig", errors="replace")

    def json(self, rel):
        txt = self.text(rel)
        if txt is None:
            return None, "file not found"
        try:
            return json.loads(txt), None
        except ValueError as exc:
            return None, "invalid JSON (%s)" % exc

    def walk(self, rel_dir, suffix):
        base = self.abspath(rel_dir)
        out = []
        for dirpath, dirnames, filenames in os.walk(base):
            dirnames[:] = sorted(d for d in dirnames if d not in ("__pycache__", ".git", "node_modules"))
            for name in sorted(filenames):
                if name.endswith(suffix):
                    full = os.path.join(dirpath, name)
                    out.append(os.path.relpath(full, self.root).replace(os.sep, "/"))
        return sorted(out)

    def tree_fingerprint(self, rel_dirs):
        """Hash of every file under the given directories (used to prove the run changed nothing)."""
        h = hashlib.sha256()
        count = 0
        for rel_dir in rel_dirs:
            base = self.abspath(rel_dir)
            for dirpath, dirnames, filenames in os.walk(base):
                dirnames[:] = sorted(d for d in dirnames if d not in ("__pycache__", ".git", "node_modules"))
                for name in sorted(filenames):
                    full = os.path.join(dirpath, name)
                    try:
                        with open(full, "rb") as fh:
                            digest = sha_bytes(fh.read())
                    except OSError:
                        continue
                    h.update((os.path.relpath(full, self.root).replace(os.sep, "/") + "\0" + digest + "\n").encode("utf-8"))
                    count += 1
        return h.hexdigest(), count


def git_head(root):
    try:
        out = subprocess.run(["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True, timeout=20)
        val = out.stdout.strip()
        return val if out.returncode == 0 and re.match(r"^[0-9a-f]{40}$", val) else None
    except (OSError, subprocess.SubprocessError):
        return None


# ----------------------------------------------------------------------------------------------------------------------
# Context shared by the checks
# ----------------------------------------------------------------------------------------------------------------------
class Context:
    def __init__(self, repo, cmp_paths, registry_paths):
        self.repo = repo
        self.nlp = self._find_nlp()
        self.cmp_paths = cmp_paths
        self.registry_paths = registry_paths
        self.fixture_rows = []
        self.type_decisions = {}
        self.registry = {}
        self._backend_py = None

    def _find_nlp(self):
        for cand in NLP_CANDIDATES:
            if self.repo.exists(cand + "/output/out-0.1.schema.json") or self.repo.exists(cand + "/comparison/contracts/cmp-0.1.schema.json"):
                return cand
        return None

    def backend_py(self):
        if self._backend_py is None:
            self._backend_py = {}
            for rel in self.repo.walk(BACKEND_SRC, ".py"):
                if "/migrations/" in rel:
                    continue
                txt = self.repo.text(rel)
                if txt is not None:
                    self._backend_py[rel] = txt
        return self._backend_py

    def nlp_path(self, tail):
        return None if self.nlp is None else self.nlp + "/" + tail


def jget(obj, *path):
    for key in path:
        if not isinstance(obj, dict) or key not in obj:
            return None
        obj = obj[key]
    return obj


def guarded(check):
    """A check that cannot crash the tool: any unexpected error becomes NOT_VERIFIED."""
    def run(ctx):
        try:
            return check(ctx)
        except Exception as exc:  # noqa: BLE001 - the report must be produced whatever the repository looks like
            return mk(check.__name__.upper(), check.__name__, "error", "NOT_VERIFIED", "warning", [],
                      ["the check could not run: %s: %s" % (type(exc).__name__, exc)])
    run.__name__ = check.__name__
    return run


# ----------------------------------------------------------------------------------------------------------------------
# A. Discovery
# ----------------------------------------------------------------------------------------------------------------------
@guarded
def disc_stage07(ctx):
    cid, title, grp = "DISC-01", "Stage 07 output contract and schema are present", "discovery"
    if ctx.nlp is None:
        return mk(cid, title, grp, "GAP", "blocking", ["stage07"], ["no NLP service root found among: " + ", ".join(NLP_CANDIDATES)])
    sp, cp = ctx.nlp_path("output/out-0.1.schema.json"), ctx.nlp_path("OUTPUT_CONTRACT.md")
    schema, err = ctx.repo.json(sp)
    findings, ok = [], True
    if schema is None:
        return mk(cid, title, grp, "GAP", "blocking", ["stage07"], ["schema %s: %s" % (sp, err)], [sp])
    version = jget(schema, "properties", "schema", "properties", "version", "const")
    if version != "out-0.1":
        ok = False
        findings.append("schema version const is %r, expected 'out-0.1'" % (version,))
    else:
        findings.append("schema name/version: %s / out-0.1 (provisional const: %s)" % (
            jget(schema, "properties", "schema", "properties", "name", "const"), jget(schema, "properties", "schema", "properties", "provisional", "const")))
    sem = jget(schema, "properties", "semantics", "required") or []
    if "processed_is_not_approved" not in sem:
        ok = False
        findings.append("semantics block does not require 'processed_is_not_approved'")
    else:
        findings.append("semantics requires 'processed_is_not_approved', 'location_verified', 'block_level'")
    if not ctx.repo.exists(cp):
        ok = False
        findings.append("contract document missing: " + cp)
    return mk(cid, title, grp, "PASS" if ok else "GAP", "info" if ok else "blocking", ["stage07"], findings, [sp, cp])


@guarded
def disc_stage08(ctx):
    cid, title, grp = "DISC-02", "Stage 08 (cmp-0.1) schema, rules and pair catalogue are present", "discovery"
    if ctx.nlp is None:
        return mk(cid, title, grp, "GAP", "blocking", ["stage08"], ["no NLP service root found"])
    paths = [ctx.nlp_path("comparison/contracts/cmp-0.1.schema.json"), ctx.nlp_path("config/comparison_rules.json"),
             ctx.nlp_path("config/comparison_pairs.json")]
    missing = [p for p in paths if not ctx.repo.exists(p)]
    findings = ["missing: " + p for p in missing]
    schema, err = ctx.repo.json(paths[0])
    ok = not missing and schema is not None
    if schema is not None:
        ver = jget(schema, "properties", "schema", "properties", "version", "const")
        const_false = jget(schema, "properties", "relationship", "properties", "independently_verified", "const") is False
        findings.append("schema version const: %r; relationship.independently_verified const False: %s" % (ver, const_false))
        ok = ok and ver == "cmp-0.1" and const_false
    elif not missing:
        findings.append("schema unreadable: %s" % err)
    return mk(cid, title, grp, "PASS" if ok else "GAP", "info" if ok else "blocking", ["stage08"], findings, paths)


@guarded
def disc_backend(ctx):
    cid, title, grp = "DISC-03", "Backend Human Review components exist in code", "discovery"
    findings, missing = [], []
    for name, tail in sorted(BACKEND_COMPONENTS.items()):
        rel = BACKEND + "/" + tail
        if ctx.repo.exists(rel):
            ctx.repo.read_bytes(rel)
        else:
            missing.append(name)
            findings.append("missing component: %s (%s)" % (name, rel))
    if not missing:
        findings.append("all %d components present (review, link, comparison, finding, freshness, recheck, projections, evidence read)" % len(BACKEND_COMPONENTS))
        findings.append("presence is not acceptance: see the ledger-based checks and the PHASE01_COMPATIBILITY_REPORT for status")
    return mk(cid, title, grp, "PASS" if not missing else "GAP", "info" if not missing else "blocking", ["backend"], findings,
              [BACKEND + "/" + t for t in sorted(BACKEND_COMPONENTS.values())])


@guarded
def disc_package(ctx):
    cid, title, grp = "DISC-04", "Stage 09 architecture package is present", "discovery"
    missing = [d for d in PKG_DOCS if not ctx.repo.exists(PKG + "/" + d)]
    findings = ["missing: " + d for d in missing] or ["all %d architecture documents present" % len(PKG_DOCS)]
    return mk(cid, title, grp, "PASS" if not missing else "GAP", "info" if not missing else "warning", ["stage09_docs"], findings,
              [PKG + "/" + d for d in PKG_DOCS if d not in missing], decisions=["D-02"])


@guarded
def disc_http(ctx):
    cid, title, grp = "DISC-05", "Backend HTTP surface for Human Review", "discovery"
    routes = []
    for rel in ctx.repo.walk(BACKEND_SRC, "urls.py"):
        txt = ctx.repo.text(rel) or ""
        for m in re.finditer(r"path\(\s*[\"']([^\"']*)[\"']", txt):
            routes.append(m.group(1))
    keywords = ("review", "link", "comparison", "finding", "projection", "evidence", "advisory", "disposition")
    review_routes = sorted(r for r in routes if any(k in r for k in keywords))
    findings = ["routes found in urls modules: %d (%s)" % (len(routes), ", ".join(sorted(set(routes))) or "none")]
    if review_routes:
        findings.append("review-related routes: " + ", ".join(review_routes))
        status, sev = "NOT_VERIFIED", "warning"
        findings.append("a review-related route exists; this tool does not assess its authorization or behavior")
    else:
        status, sev = "GAP", "blocking"
        findings.append("no HTTP route exists for review, link, comparison, finding, projection, evidence or advisory operations")
    return mk(cid, title, grp, status, sev, ["backend"], findings, [r for r in ctx.repo.walk(BACKEND_SRC, "urls.py")],
              blocking=["typed DTO contract (S09-WP-1)", "reviewer read API (S09-WP-3)"], decisions=[])


# ----------------------------------------------------------------------------------------------------------------------
# B. Fixture inspection (cmp-0.1 results) - observations only, never translation
# ----------------------------------------------------------------------------------------------------------------------
def walk_keys(obj, out=None):
    out = [] if out is None else out
    if isinstance(obj, dict):
        for k, v in obj.items():
            out.append(k)
            walk_keys(v, out)
    elif isinstance(obj, list):
        for v in obj:
            walk_keys(v, out)
    return out


def validate_cmp_minimal(obj, required=None):
    """Structural check of a cmp-0.1 result (not a full JSON Schema validation)."""
    errors = []
    if not isinstance(obj, dict):
        return ["not a JSON object"]
    required = required or ["schema", "comparison_id", "engine", "pair", "inputs", "relationship", "eligibility",
                            "processing_quality", "findings", "unresolved_issues", "overall_assessment", "limitations"]
    for key in required:
        if key not in obj:
            errors.append("missing key: " + key)
    if jget(obj, "schema", "version") != "cmp-0.1":
        errors.append("schema.version is not 'cmp-0.1'")
    if jget(obj, "relationship", "independently_verified") is not False:
        errors.append("relationship.independently_verified is not False")
    if jget(obj, "eligibility", "status") not in ("eligible", "refused"):
        errors.append("eligibility.status is not eligible/refused")
    bad = sorted({k for k in walk_keys(obj) if k.lower() in FORBIDDEN_RESULT_KEYS})
    if bad:
        errors.append("forbidden decision keys present: " + ", ".join(bad))
    return errors


def load_registry(ctx):
    """Backend-known synthetic digests -> fixture version ids. A digest found here is NOT a verified Backend version."""
    reg = {}
    txt = ctx.repo.text(FIXTURE_INVENTORY)
    if txt:
        for row in csv.DictReader(io.StringIO(txt)):
            if row.get("kind") == "DOCUMENT_CONTENT_MODEL" and HEX64.match(row.get("sha256", "")):
                reg[row["sha256"]] = row.get("document_version_id", "")
    for rel in ctx.registry_paths:
        data, err = ctx.repo.json(rel) if not os.path.isabs(rel) else (None, "absolute path")
        if isinstance(data, dict):
            for k, v in data.items():
                if HEX64.match(str(k)):
                    reg[str(k)] = str(v)
    return reg


def resolve_document_version(digest, registry):
    """Never returns a 'valid' status: only the Backend (database) can issue a document version."""
    if not isinstance(digest, str) or not HEX64.match(digest):
        return "UNKNOWN_MALFORMED_DIGEST"
    if digest in registry:
        return "KNOWN_FIXTURE_DIGEST_NO_BACKEND_VERSION_ID"
    return "UNKNOWN"


def map_document_type(nlp_type, decisions):
    """Report what the recorded decisions say about a type; never invents a mapping."""
    state = decisions.get(nlp_type)
    if state is None:
        return {"state": "NO_RECORDED_DECISION", "backend_family": None}
    return {"state": state[0], "backend_family": state[1]}


def inspect_cmp(obj, ctx, required=None):
    errors = validate_cmp_minimal(obj, required)
    row = {"schema_errors": errors, "schema_ok": not errors}
    if not isinstance(obj, dict):
        return row
    inputs = jget(obj, "inputs") or {}
    sides = [inputs.get("first") or {}, inputs.get("second") or {}]
    row["comparison_id"] = obj.get("comparison_id")
    row["pair_id"] = jget(obj, "pair", "pair_id")
    row["overall_status"] = jget(obj, "overall_assessment", "status")
    row["result_category"] = jget(obj, "overall_assessment", "result_category")
    row["relationship_mode"] = jget(obj, "relationship", "mode")
    row["independently_verified"] = jget(obj, "relationship", "independently_verified")
    row["document_types"] = [s.get("document_type") for s in sides]
    row["type_mapping"] = {t: map_document_type(t, ctx.type_decisions)["state"] for t in row["document_types"] if t}
    row["version_resolution"] = {(s.get("source_digest") or "")[:12] or "none": resolve_document_version(s.get("source_digest"), ctx.registry) for s in sides}
    row["qualifiers"] = sorted(jget(obj, "overall_assessment", "qualifiers") or [])
    findings = obj.get("findings") or []
    counts = {}
    present = without_evidence = 0
    ev_status = {}
    for f in findings:
        counts[f.get("outcome")] = counts.get(f.get("outcome"), 0) + 1
        for side in (f.get("sides") or {}).values():
            if side.get("present"):
                present += 1
                if not side.get("evidence_id"):
                    without_evidence += 1
            key = str(side.get("evidence_status"))
            ev_status[key] = ev_status.get(key, 0) + 1
    row["outcome_counts"] = dict(sorted((str(k), v) for k, v in counts.items()))
    row["sides_present"] = present
    row["sides_present_without_evidence_id"] = without_evidence
    row["evidence_status_counts"] = dict(sorted(ev_status.items()))
    row["source_digests_well_formed"] = all(bool(HEX64.match(s.get("source_digest") or "")) for s in sides)
    issues = []
    for t, st in sorted(row["type_mapping"].items()):
        if st != "MAPPED":
            issues.append("DOCUMENT_TYPE_%s:%s" % (st, t))
    for d, st in sorted(row["version_resolution"].items()):
        issues.append("DOCUMENT_VERSION_%s" % st)
    if "UNITS_NOT_STATED" in row["qualifiers"]:
        issues.append("UNITS_NOT_STATED")
    if row["relationship_mode"] != "dataset_candidate_unverified" and row["relationship_mode"]:
        issues.append("RELATIONSHIP_%s" % str(row["relationship_mode"]).upper())
    if without_evidence:
        issues.append("PRESENT_VALUE_WITHOUT_EVIDENCE_ID")
    if row["overall_status"] == "not_run":
        issues.append("NOTHING_COMPARED_NOTHING_TO_SEND")
    row["issues"] = sorted(set(issues))
    return row


# ----------------------------------------------------------------------------------------------------------------------
# C. Contract compatibility
# ----------------------------------------------------------------------------------------------------------------------
def backend_families(ctx):
    txt = ctx.repo.text(BACKEND + "/documents/models.py") or ""
    block = re.search(r"class Family\(.*?\):(.*?)(?:\nclass |\Z)", txt, re.S)
    return sorted(set(re.findall(r"=\s*\"([A-Z_]+)\"", block.group(1)))) if block else []


def recorded_type_decisions(ctx):
    """Owner decisions about NLP types, found by TEXT in the NLP proposal; absent text means no recorded decision."""
    dec, evidence = {}, []
    if ctx.nlp is None:
        return dec, evidence
    path = ctx.nlp_path("BACKEND_AI_INTEGRATION_PROPOSAL.md")
    txt = ctx.repo.text(path)
    if txt:
        evidence.append(path)
        if re.search(r"`invoice`\s*(?:↔|→|<->)\s*`COMMERCIAL_INVOICE`", txt):
            dec["invoice"] = ("MAPPED", "COMMERCIAL_INVOICE")
        if re.search(r"`packing_slip`\s*(?:→|->)\s*`PACKING_LIST`\s*:\s*not mapped", txt):
            dec["packing_slip"] = ("DECLINED", None)
    return dec, evidence


@guarded
def cmp_types(ctx):
    cid, title, grp = "CMP-01", "Document-type vocabulary: Stage 08 types versus Backend families", "compatibility"
    if ctx.nlp is None:
        return mk(cid, title, grp, "NOT_VERIFIED", "warning", ["stage08", "backend"], ["NLP root not found"])
    pairs, err = ctx.repo.json(ctx.nlp_path("config/comparison_pairs.json"))
    if pairs is None:
        return mk(cid, title, grp, "NOT_VERIFIED", "warning", ["stage08"], ["pair catalogue unreadable: %s" % err])
    dec, ev = recorded_type_decisions(ctx)
    ctx.type_decisions = dec
    families = backend_families(ctx)
    pair_types = {p["id"]: p["types"] for p in pairs.get("pairs", [])}
    used = sorted({t for ts in pair_types.values() for t in ts})
    findings = ["Backend families (code): " + ", ".join(families),
                "Stage 08 pair types in use: " + ", ".join(used)]
    for t in used:
        m = map_document_type(t, dec)
        findings.append("  %s -> %s%s" % (t, m["state"], " (" + m["backend_family"] + ")" if m["backend_family"] else ""))
    usable = [pid for pid, ts in sorted(pair_types.items()) if all(map_document_type(t, dec)["state"] == "MAPPED" for t in ts)]
    findings.append("Stage 08 pairs whose both types have a recorded mapping: %d of %d%s" % (
        len(usable), len(pair_types), " (" + ", ".join(usable) + ")" if usable else ""))
    proposal = ctx.repo.text(ctx.nlp_path("BACKEND_AI_INTEGRATION_PROPOSAL.md")) or ""
    if dec.get("invoice") and re.search(r"\bBD-7\b", proposal):
        findings.append("invoice -> COMMERCIAL_INVOICE is a recorded NLP-owner decision; its acceptance on the Backend side is still an open question in the proposal (BD-7)")
    doc_types, _ = ctx.repo.json(ctx.nlp_path("config/document_types.json"))
    nlp_ids = [t.get("id") for t in (doc_types or {}).get("document_types", [])] if isinstance(doc_types, dict) else []
    if "packing_list" in nlp_ids:
        findings.append("NLP vocabulary also holds 'packing_list' (not used by any Stage 08 pair); no recorded mapping decision for it either: %s" %
                        map_document_type("packing_list", dec)["state"])
    findings.append("Backend pair Invoice <-> Packing List is not one of the %d closed Stage 08 pairs" % len(pair_types))
    if "packing_slip" not in dec:
        findings.append("the recorded decision text for packing_slip was not found; treat it as undecided")
    status = "PASS" if usable and len(usable) == len(pair_types) else "BLOCKED_POLICY"
    return mk(cid, title, grp, status, "blocking", ["stage08", "stage07", "backend"], findings,
              [BACKEND + "/documents/models.py", ctx.nlp_path("config/comparison_pairs.json"), ctx.nlp_path("config/document_types.json")] + ev,
              blocking=["owner decision on packing_slip / PACKING_LIST equivalence (D-PL, Q8)", "Founder approval of any displayed pair (D-03)"],
              decisions=["D-03"])


@guarded
def cmp_run(ctx):
    cid, title, grp = "CMP-02", "cmp-0.1 versus Backend ComparisonRun", "compatibility"
    if ctx.nlp is None:
        return mk(cid, title, grp, "NOT_VERIFIED", "warning", ["stage08", "backend"], ["NLP root not found"])
    schema, _ = ctx.repo.json(ctx.nlp_path("comparison/contracts/cmp-0.1.schema.json"))
    models = ctx.repo.text(BACKEND + "/comparison/models.py")
    if schema is None or models is None:
        return mk(cid, title, grp, "NOT_VERIFIED", "warning", ["stage08", "backend"], ["schema or Backend comparison model unreadable"])
    m = re.search(r"OUTCOMES\s*=\s*\(([^)]*)\)", models)
    backend_outcomes = sorted(re.findall(r"\"([A-Z_]+)\"", m.group(1))) if m else []
    cmp_outcomes = sorted(jget(schema, "$defs", "finding", "properties", "outcome", "enum") or [])
    findings = ["Backend ComparisonRun outcomes: " + ", ".join(backend_outcomes),
                "cmp-0.1 finding outcomes: " + ", ".join(cmp_outcomes),
                "shared outcome names: %s" % (", ".join(sorted(set(backend_outcomes) & set(cmp_outcomes))) or "none")]
    pinned = [n for n in ("comparison_demo_rule_fixed", "comparison_demo_reliance_unknown") if n in models]
    findings.append("Backend DB constraints that pin the demo rule / reliance: " + (", ".join(pinned) or "not found"))
    rule_status = re.search(r"RULE_STATUS\s*=\s*\"([A-Z_]+)\"", models)
    findings.append("Backend rule status: %s" % (rule_status.group(1) if rule_status else "not found"))
    refs = [rel for rel, t in ctx.backend_py().items() if "cmp-0.1" in t or "globiq.document_comparison" in t]
    findings.append("Backend code references to cmp-0.1: %d" % len(refs))
    syn = [rel for rel, t in ctx.backend_py().items() if "cmp-syn-" in t]
    findings.append("note: the Backend builds its own ids 'cmp-syn-<pk>' (%d files); they are unrelated to Stage 08 'cmp_<hash>' ids" % len(syn))
    findings.append("no contract maps a cmp-0.1 result onto a ComparisonRun, and the demo-rule constraints reject any run computed outside the Backend")
    return mk(cid, title, grp, "BLOCKED_CONTRACT", "blocking", ["stage08", "backend"], findings,
              [ctx.nlp_path("comparison/contracts/cmp-0.1.schema.json"), BACKEND + "/comparison/models.py"],
              blocking=["D-01 advisory-versus-rule decision", "WP-G-04 comparison-rule publisher authority"], decisions=["D-01", "D-09"])


@guarded
def cmp_value_states(ctx):
    cid, title, grp = "CMP-03", "Value-state vocabulary: Stage 07 versus Backend candidate states", "compatibility"
    if ctx.nlp is None:
        return mk(cid, title, grp, "NOT_VERIFIED", "warning", ["stage07", "backend"], ["NLP root not found"])
    states, _ = ctx.repo.json(ctx.nlp_path("config/field_states.json"))
    mock = ctx.repo.text(BACKEND + "/documents/mock_extractor.py")
    decisions_doc = ctx.repo.text(PKG + "/OPEN_DECISIONS.md")
    if states is None or mock is None:
        return mk(cid, title, grp, "NOT_VERIFIED", "warning", ["stage07", "backend"], ["field states or Backend extractor unreadable"])
    raw = states.get("states")
    nlp_states = sorted(raw if isinstance(raw, dict) else [s.get("id") for s in (raw or []) if isinstance(s, dict)])
    m = re.search(r"VALUE_STATES\s*=\s*\(([^)]*)\)", mock)
    backend_states = sorted(re.findall(r"\"([A-Z_]+)\"", m.group(1))) if m else []
    findings = ["Stage 07 field states: " + ", ".join(nlp_states), "Backend candidate value states: " + ", ".join(backend_states)]
    unmapped = [s for s in nlp_states if s not in PROPOSED_VALUE_STATE_MAP]
    findings.append("Stage 07 states with no entry in the PROPOSED mapping: %s" % (", ".join(unmapped) or "none"))
    bad_targets = sorted(set(PROPOSED_VALUE_STATE_MAP.values()) - set(backend_states))
    findings.append("proposed targets that are not Backend states: %s" % (", ".join(bad_targets) or "none"))
    findings.append("guard in the proposal: 'ambiguous' maps to %s (never PRESENT: %s)" % (PROPOSED_VALUE_STATE_MAP["ambiguous"], PROPOSED_VALUE_STATE_MAP["ambiguous"] != "PRESENT"))
    open_text = bool(decisions_doc and "Every row is OPEN" in decisions_doc)
    findings.append("the mapping is a proposal (D-04): OPEN_DECISIONS.md states every row is OPEN: %s; this tool applies no mapping" % open_text)
    status = "BLOCKED_CONTRACT" if (unmapped or bad_targets or open_text or not decisions_doc) else "PASS"
    return mk(cid, title, grp, status, "blocking", ["stage07", "backend"], findings,
              [ctx.nlp_path("config/field_states.json"), BACKEND + "/documents/mock_extractor.py", PKG + "/OPEN_DECISIONS.md"],
              blocking=["Founder/contract approval of the value-state mapping (D-04)"], decisions=["D-04"])


def _collect_rule_fields(obj, out):
    if isinstance(obj, dict):
        if "a" in obj and "b" in obj:
            for key in ("a", "b"):
                val = obj[key]
                for item in (val if isinstance(val, list) else [val]):
                    if isinstance(item, str):
                        out.add(item)
        for v in obj.values():
            _collect_rule_fields(v, out)
    elif isinstance(obj, list):
        for v in obj:
            _collect_rule_fields(v, out)


@guarded
def cmp_fields(ctx):
    cid, title, grp = "CMP-04", "Compared fields versus fields the Backend can review, compare and record as findings", "compatibility"
    if ctx.nlp is None:
        return mk(cid, title, grp, "NOT_VERIFIED", "warning", ["stage08", "backend"], ["NLP root not found"])
    rules, _ = ctx.repo.json(ctx.nlp_path("config/comparison_rules.json"))
    models = ctx.repo.text(BACKEND + "/findings/models.py")
    if rules is None or models is None:
        return mk(cid, title, grp, "NOT_VERIFIED", "warning", ["stage08", "backend"], ["rules or Backend finding model unreadable"])
    fields = set()
    _collect_rule_fields(rules, fields)
    backend_fields = sorted(set(re.findall(r"field=\"([a-z_]+)\"", models)))
    unsupported = sorted(f for f in fields if f not in backend_fields)
    findings = ["Stage 08 rule field ids: %d" % len(fields), "Backend finding fields (DB constraint): " + (", ".join(backend_fields) or "none found"),
                "Stage 08 fields with no Backend review/comparison/finding home: %d of %d" % (len(unsupported), len(fields))]
    findings.append("exact-name overlap only; no field-name equivalence is assumed (for example quantity_shipped is not treated as quantity)")
    return mk(cid, title, grp, "GAP", "blocking", ["stage08", "backend"], findings,
              [ctx.nlp_path("config/comparison_rules.json"), BACKEND + "/findings/models.py"],
              blocking=["extension of Backend reviewable fields (policy-gated, S09-WP-8)"], decisions=["D-04", "D-09"])


@guarded
def cmp_units(ctx):
    cid, title, grp = "CMP-05", "Unit policy: Stage 08 default versus Backend rule", "compatibility"
    if ctx.nlp is None:
        return mk(cid, title, grp, "NOT_VERIFIED", "warning", ["stage08", "backend"], ["NLP root not found"])
    rules_path = ctx.nlp_path("config/comparison_rules.json")
    rules_txt = ctx.repo.text(rules_path)
    svc = ctx.repo.text(BACKEND + "/comparison/services.py")
    if rules_txt is None or svc is None:
        return mk(cid, title, grp, "NOT_VERIFIED", "warning", ["stage08", "backend"], ["rules or Backend comparison service unreadable"])
    findings = ["Stage 08 records UNITS_NOT_STATED and still compares unit-less numbers by default: %s" % ("UNITS_NOT_STATED" in rules_txt),
                "Stage 08 offers a strict mode that refuses when no unit exists: %s" % ("refuse_when_no_unit_on_either_side" in rules_txt)]
    func = ""
    try:
        for node in ast.walk(ast.parse(svc)):
            if isinstance(node, ast.FunctionDef) and node.name == "evaluate_quantity":
                func = ast.get_source_segment(svc, node) or ""
    except SyntaxError:
        pass
    findings.append("Backend evaluate_quantity refers to units and returns INCONCLUSIVE otherwise: %s" % (bool(func) and "unit" in func and "INCONCLUSIVE" in func))
    n = sum(1 for r in ctx.fixture_rows if "UNITS_NOT_STATED" in r.get("qualifiers", []))
    findings.append("inspected cmp results carrying UNITS_NOT_STATED: %d of %d" % (n, len(ctx.fixture_rows)))
    findings.append("per the architecture package the stricter Backend rule governs any Backend outcome; the unit policy for advisories is an open decision (D-05)")
    return mk(cid, title, grp, "BLOCKED_POLICY", "blocking", ["stage08", "backend"], findings, [rules_path, BACKEND + "/comparison/services.py"],
              blocking=["Founder decision on unit policy for advisories (D-05)"], decisions=["D-05"])


@guarded
def cmp_evidence(ctx):
    cid, title, grp = "CMP-06", "Evidence identity and source digest requirements", "compatibility"
    if ctx.nlp is None:
        return mk(cid, title, grp, "NOT_VERIFIED", "warning", ["stage07", "stage08", "backend"], ["NLP root not found"])
    s07, _ = ctx.repo.json(ctx.nlp_path("output/out-0.1.schema.json"))
    s08, _ = ctx.repo.json(ctx.nlp_path("comparison/contracts/cmp-0.1.schema.json"))
    ev_models = ctx.repo.text(BACKEND + "/documents/evidence_read.py") or ""
    docs_models = ctx.repo.text(BACKEND + "/documents/models.py") or ""
    mock = ctx.repo.text(BACKEND + "/documents/mock_extractor.py") or ""
    findings = []
    pattern = jget(s07, "$defs", "candidate", "properties", "evidence_id", "pattern")
    findings.append("Stage 07 evidence id pattern: %s" % pattern)
    side_required = jget(s08, "$defs", "side", "required") or []
    findings.append("cmp-0.1 side requires: %s" % ", ".join(side_required))
    findings.append("Backend DocumentVersion carries a digest field: %s" % bool(re.search(r"digest\s*=\s*models\.CharField", docs_models)))
    stage06_refs = [rel for rel, t in ctx.backend_py().items() if re.search(r"\bev_[0-9a-f]{16}\b|\"ev_\"", t)]
    findings.append("Backend files that store or resolve a Stage 06 evidence id: %d" % len(stage06_refs))
    findings.append("Backend evidence read reports original_locator_status UNAVAILABLE: %s" % ("original_locator_status: str = \"UNAVAILABLE\"" in ev_models))
    findings.append("Backend extraction evidence is the constant FICTIONAL_FIXTURE_NO_SOURCE_PDF: %s" % ("FICTIONAL_FIXTURE_NO_SOURCE_PDF" in mock))
    rows = ctx.fixture_rows
    findings.append("inspected cmp results: present values without an evidence id = %d (reported, never filled in)" % sum(r.get("sides_present_without_evidence_id", 0) for r in rows))
    findings.append("Stage 08 evidence is block-level only (Stage 06); word-level confirmation is not claimed")
    return mk(cid, title, grp, "BLOCKED_CONTRACT", "blocking", ["stage07", "stage08", "backend"], findings,
              [ctx.nlp_path("output/out-0.1.schema.json"), ctx.nlp_path("comparison/contracts/cmp-0.1.schema.json"),
               BACKEND + "/documents/evidence_read.py", BACKEND + "/documents/models.py", BACKEND + "/documents/mock_extractor.py"],
              blocking=["WP-M5-01 storage lifecycle", "WP-M5-03 extraction/evidence contract"], decisions=["D-10", "D-11"])


@guarded
def cmp_versions(ctx):
    cid, title, grp = "CMP-07", "Document-version identity: Stage 08 inputs versus Backend versions", "compatibility"
    reg = ctx.registry
    findings = ["Backend-known synthetic digests available to this tool (fixture inventory): %d" % len(reg)]
    states = {}
    for row in ctx.fixture_rows:
        for st in row.get("version_resolution", {}).values():
            states[st] = states.get(st, 0) + 1
    if not ctx.fixture_rows:
        return mk(cid, title, grp, "NOT_VERIFIED", "warning", ["stage08", "backend"], findings + ["no cmp result was supplied, so no input could be resolved"],
                  [FIXTURE_INVENTORY], blocking=["a cmp-0.1 result to inspect"], decisions=["D-11"])
    findings.append("input documents inspected: %d; resolution: %s" % (sum(states.values()), ", ".join("%s=%d" % kv for kv in sorted(states.items()))))
    findings.append("Stage 08 ids (doc_<hex>, out_<hex>) are NLP ids; Backend ids are UUIDs and dv-syn-* fixture ids; no mapping table exists")
    findings.append("a digest match never makes a version valid: only the Backend can issue and bind an exact document version")
    findings.append("unknown versions are never treated as valid; nothing is sent when a version is unknown")
    status = "BLOCKED_CONTRACT"
    return mk(cid, title, grp, status, "blocking", ["stage08", "backend"], findings, [FIXTURE_INVENTORY],
              blocking=["Backend-supplied exact version ids (O16 request/response binding)", "WP-M5-03 contract"], decisions=["D-01", "D-11"])


@guarded
def cmp_relationship(ctx):
    cid, title, grp = "CMP-08", "Relationship provenance stays synthetic and unverified", "compatibility"
    rows = ctx.fixture_rows
    if not rows:
        return mk(cid, title, grp, "NOT_VERIFIED", "warning", ["stage08"], ["no cmp result was supplied"], decisions=["D-15"])
    modes = {}
    for r in rows:
        modes[str(r.get("relationship_mode"))] = modes.get(str(r.get("relationship_mode")), 0) + 1
    verified_true = [r.get("comparison_id") for r in rows if r.get("independently_verified") is not False]
    findings = ["relationship modes in the inspected results: " + ", ".join("%s=%d" % kv for kv in sorted(modes.items())),
                "results with independently_verified other than False: %d" % len(verified_true),
                "no result is treated as a Backend VersionScopeLink; a link can only be created by the independent human act (O22)"]
    ok = not verified_true and all(m in ("synthetic_fixture_assumed", "dataset_candidate_unverified", "unresolved") for m in modes)
    return mk(cid, title, grp, "PASS" if ok else "GAP", "info" if ok else "blocking", ["stage08", "backend"], findings,
              [ctx.nlp_path("comparison/contracts/cmp-0.1.schema.json")] if ctx.nlp else [], decisions=["D-15"])


@guarded
def cmp_scope(ctx):
    cid, title, grp = "CMP-09", "Comparison scope: item code (Stage 08) versus requested lot (Backend)", "compatibility"
    svc = ctx.repo.text(BACKEND + "/comparison/services.py") or ""
    scopes = sorted({str(f.get("scope")) for obj in getattr(ctx, "cmp_objects", []) for f in (obj.get("findings") or [])})
    findings = ["Backend evaluate_quantity requires a requested lot: %s" % ("requested_lot" in svc),
                "Stage 08 finding scopes seen in the inspected results: %s" % (", ".join(scopes) or "none"),
                "Stage 08 aligns items by item code; there is no lot concept in cmp-0.1, and no mapping rule has been defined"]
    return mk(cid, title, grp, "BLOCKED_CONTRACT", "blocking", ["stage08", "backend"], findings, [BACKEND + "/comparison/services.py"],
              blocking=["explicit scope-mapping decision (gap G-04)"], decisions=["D-01"])


# ----------------------------------------------------------------------------------------------------------------------
# D. Policy gates and baseline drift
# ----------------------------------------------------------------------------------------------------------------------
def gate_table(ctx):
    txt = ctx.repo.text(GATES)
    gates = {}
    if txt:
        for m in re.finditer(r"\|\s*`(WP-G-\d+)`\s*([^|]*)\|\s*([^|]*)\|\s*`([A-Z_]+)`", txt):
            gates[m.group(1)] = (m.group(4), m.group(2).strip())
    return gates


def ledger_mentions(ctx, gate_id):
    txt = ctx.repo.text(LEDGER) or ""
    hits = [ln for ln in txt.splitlines() if gate_id in ln and re.search(r"GRANT|APPROV|ACCEPT|VERIFIED", ln)]
    return len(hits)


def _gate_check(ctx, cid, title, gate_ids, code_findings, decisions, deps, components):
    gates = gate_table(ctx)
    findings = list(code_findings)
    status = "BLOCKED_POLICY"
    for gid in gate_ids:
        if gid not in gates:
            findings.append("%s: gate not found in the policy-gated backlog" % gid)
            status = "NOT_VERIFIED"
            continue
        gstatus, name = gates[gid]
        findings.append("%s (%s): gate status %s" % (gid, name, gstatus))
        if not gstatus.startswith("BLOCKED"):
            status = "NOT_VERIFIED"
            findings.append("  the gate status is no longer BLOCKED_*: re-evaluate manually, nothing is assumed")
        n = ledger_mentions(ctx, gid)
        if n:
            findings.append("  the approval ledger has %d row(s) naming %s with approval-like words: review them manually" % (n, gid))
            status = "NOT_VERIFIED"
    return mk(cid, title, "policy", status, "blocking", components, findings, [GATES, LEDGER], blocking=deps, decisions=decisions)


@guarded
def gate_disposition(ctx):
    models = ctx.repo.text(BACKEND + "/findings/models.py") or ""
    code = ["Backend Finding allows only disposition OPEN (constraint finding_open_quantity_only): %s" % ("finding_open_quantity_only" in models)]
    others = [rel for rel, t in ctx.backend_py().items() if re.search(r"RecordFindingDisposition|ProposeFindingDisposition|CLOSED_", t)]
    code.append("Backend files with finding-disposition operations or CLOSED_* values: %d" % len(others))
    r = _gate_check(ctx, "GATE-01", "Finding disposition (O29/O30)", ["WP-G-01"], code, ["D-06"], ["WP-G-01 approved policy"], ["backend"])
    r["evidence_paths"] = sorted(set(r["evidence_paths"] + [BACKEND + "/findings/models.py"]))
    return r


@guarded
def gate_rules(ctx):
    models = ctx.repo.text(BACKEND + "/comparison/models.py") or ""
    status = re.search(r"RULE_STATUS\s*=\s*\"([A-Z_]+)\"", models)
    code = ["Backend comparison rule status: %s (demo only)" % (status.group(1) if status else "not found")]
    r = _gate_check(ctx, "GATE-02", "Production comparison-rule publisher authority", ["WP-G-04"], code, ["D-09", "D-01"], ["WP-G-04 publisher authority"], ["backend", "stage08"])
    r["evidence_paths"] = sorted(set(r["evidence_paths"] + [BACKEND + "/comparison/models.py"]))
    return r


@guarded
def gate_extensions(ctx):
    hits = [rel for rel, t in ctx.backend_py().items()
            if rel.endswith("models.py") and re.search(r"comment|escalat|clarif", t, re.I)]
    findings = ["Backend model files mentioning comment / escalation / clarification: %d" % len(hits),
                "no Stage 6 operation exists for free-text comment, reject-extraction, clarification or escalation; no approved policy permits them"]
    return mk("GATE-03", "Free-text comments, clarification and escalation", "policy", "BLOCKED_POLICY", "blocking", ["backend"], findings,
              [BACKEND + "/documents/review_models.py"], blocking=["policy decisions for each extension (S09-WP-8)"], decisions=["D-07", "D-08"])


@guarded
def gate_data(ctx):
    gates = gate_table(ctx)
    m3 = ctx.repo.text(M3_EXIT) or ""
    findings = []
    status = "BLOCKED_POLICY"
    for gid in ("WP-G-03", "WP-G-07"):
        if gid in gates:
            findings.append("%s (%s): gate status %s" % (gid, gates[gid][1], gates[gid][0]))
            if not gates[gid][0].startswith("BLOCKED"):
                status = "NOT_VERIFIED"
            n = ledger_mentions(ctx, gid)
            if n:
                findings.append("  the approval ledger has %d row(s) naming %s with approval-like words: review them manually" % (n, gid))
                status = "NOT_VERIFIED"
        else:
            findings.append("%s: gate not found" % gid)
            status = "NOT_VERIFIED"
    findings.append("M3 exit record denies customer-data / provider / production authority: %s" % bool(re.search(r"no customer-data", m3, re.I)))
    mock = ctx.repo.text(BACKEND + "/documents/mock_extractor.py") or ""
    models = ctx.repo.text(BACKEND + "/documents/extraction_models.py") or ""
    producer = re.search(r"PRODUCER\s*=\s*\"([^\"]+)\"", models)
    findings.append("Backend extraction producer id: %s (a local mock)" % (producer.group(1) if producer else "not found"))
    io_use = re.findall(r"\bopen\(|import\s+(?:requests|urllib|sklearn|torch|socket)", mock)
    findings.append("mock extractor source uses file I/O, network or model libraries: %s" % ("yes" if io_use else "no"))
    return mk("GATE-04", "Real data, provider egress, retention and reviewer confidentiality", "policy", status, "blocking", ["backend"], findings,
              [GATES, M3_EXIT, BACKEND + "/documents/mock_extractor.py", BACKEND + "/documents/extraction_models.py"],
              blocking=["WP-G-03", "WP-G-07", "M5-04 provider boundary"], decisions=["D-13", "D-16"])


@guarded
def base_drift(ctx):
    cid, title, grp = "BASE-01", "Architecture-package statements versus the current baseline", "baseline"
    readme = ctx.repo.text(PKG + "/README.md")
    caps = ctx.repo.text(PKG + "/CURRENT_BACKEND_CAPABILITIES.md")
    if readme is None:
        return mk(cid, title, grp, "NOT_VERIFIED", "warning", ["stage09_docs"], ["package README not found"], decisions=["D-12", "D-17"])
    findings, drift = [], False
    head = ctx.head
    m = re.search(r"main`\s*at\s*`([0-9a-f]{7,40})`", readme)
    if m and head:
        claimed = m.group(1)
        same = head.startswith(claimed)
        findings.append("package README names baseline %s; inspected HEAD is %s: %s" % (claimed, head[:7], "same" if same else "DIFFERENT"))
        drift = drift or not same
    elif m:
        findings.append("package README names baseline %s; git HEAD could not be read" % m.group(1))
    if caps and re.search(r"Draft PR #76", caps):
        recheck = ctx.repo.exists(BACKEND + "/comparison/recheck.py")
        ledger = ctx.repo.text(LEDGER) or ""
        accepted = bool(re.search(r"WP-M4-02[^|\n]*\|\s*\*\*FOUNDER_VERIFIED\*\*", ledger))
        findings.append("package still describes O24 as Draft PR #76 (not accepted); recheck.py present: %s; ledger shows WP-M4-02 FOUNDER_VERIFIED: %s" % (recheck, accepted))
        drift = drift or (recheck and accepted)
    findings.append("the package documents are preserved unchanged by Phase 01; drift is reported here and in PHASE01_BASELINE_RECORD.md")
    return mk(cid, title, grp, "GAP" if drift else "PASS", "warning" if drift else "info", ["stage09_docs", "backend"], findings,
              [PKG + "/README.md", PKG + "/CURRENT_BACKEND_CAPABILITIES.md", LEDGER], decisions=["D-12", "D-17"])


@guarded
def base_snapshot(ctx):
    cid, title, grp = "BASE-02", "Stage 08 stage-hash snapshot test (known regression, deferred)", "baseline"
    if ctx.nlp is None:
        return mk(cid, title, grp, "NOT_VERIFIED", "warning", ["stage08"], ["NLP root not found"], decisions=["D-14"])
    p = ctx.nlp_path("tests/comparison/stage_source_hashes.json")
    data, err = ctx.repo.json(p)
    deferred = "deferred by the Founder" in (ctx.repo.text(PKG + "/OPEN_DECISIONS.md") or "")
    if data is None:
        return mk(cid, title, grp, "NOT_VERIFIED", "warning", ["stage08"], ["pinned hash file: %s" % err], [p], decisions=["D-14"])
    files = data.get("files") or {}
    absent = sorted(f for f in files if not ctx.repo.exists(ctx.nlp + "/" + f))
    findings = ["pinned files: %d; absent from this checkout: %d" % (len(files), len(absent)),
                "this tool does not recompute the pinned hashes and does not modify the test, the pins or any NLP stage",
                "the regression is recorded as deferred by the Founder: %s" % deferred]
    return mk(cid, title, grp, "DEFERRED" if deferred else "NOT_VERIFIED", "warning", ["stage08"], findings,
              [p, PKG + "/OPEN_DECISIONS.md"], decisions=["D-14"])


# ----------------------------------------------------------------------------------------------------------------------
# E. Integrity of the tool itself
# ----------------------------------------------------------------------------------------------------------------------
@guarded
def integrity_static(ctx):
    cid, title, grp = "INT-01", "The tool uses no network, database or AI libraries and runs only git", "integrity"
    with open(os.path.abspath(__file__), "rb") as fh:
        src = fh.read().decode("utf-8")
    tree = ast.parse(src)
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(a.name.split(".")[0] for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported.add(node.module.split(".")[0])
    forbidden = sorted(imported & set(FORBIDDEN_IMPORTS))
    non_git = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name) and node.func.value.id == "subprocess":
            first = node.args[0] if node.args else None
            if not (isinstance(first, ast.List) and first.elts and isinstance(first.elts[0], ast.Constant) and first.elts[0].value == "git"):
                non_git.append(node.lineno)
    findings = ["imports: " + ", ".join(sorted(imported)), "forbidden imports found: %s" % (", ".join(forbidden) or "none"),
                "subprocess calls that are not a literal git command: %s" % (", ".join(map(str, non_git)) or "none"),
                "the tool never imports NLP or Backend code; it reads files only"]
    ok = not forbidden and not non_git
    return mk(cid, title, grp, "PASS" if ok else "GAP", "info" if ok else "blocking", ["tool"], findings, [])


@guarded
def integrity_semantics(ctx):
    cid, title, grp = "INT-02", "Semantic guards: processed is not approved; no decision keys; assumed links stay unverified", "integrity"
    if ctx.nlp is None:
        return mk(cid, title, grp, "NOT_VERIFIED", "warning", ["stage07", "stage08"], ["NLP root not found"])
    s08, _ = ctx.repo.json(ctx.nlp_path("comparison/contracts/cmp-0.1.schema.json"))
    s07, _ = ctx.repo.json(ctx.nlp_path("output/out-0.1.schema.json"))
    if s08 is None or s07 is None:
        return mk(cid, title, grp, "NOT_VERIFIED", "warning", ["stage07", "stage08"], ["a schema is unreadable"])
    keys = sorted({k for k in walk_keys(s08) if k.lower() in FORBIDDEN_RESULT_KEYS})
    findings = ["Stage 07 semantics requires processed_is_not_approved: %s" % ("processed_is_not_approved" in (jget(s07, "properties", "semantics", "required") or [])),
                "cmp-0.1 schema declares decision-like property names: %s" % (", ".join(keys) or "none"),
                "cmp-0.1 independently_verified is a constant False: %s" % (jget(s08, "properties", "relationship", "properties", "independently_verified", "const") is False)]
    bad = [r.get("comparison_id") for r in ctx.fixture_rows if r.get("schema_errors")]
    findings.append("inspected results with structural errors or forbidden keys: %d" % len(bad))
    ok = "processed_is_not_approved" in (jget(s07, "properties", "semantics", "required") or []) and not keys and not bad \
        and jget(s08, "properties", "relationship", "properties", "independently_verified", "const") is False
    return mk(cid, title, grp, "PASS" if ok else "GAP", "info" if ok else "blocking", ["stage07", "stage08"], findings,
              [ctx.nlp_path("comparison/contracts/cmp-0.1.schema.json"), ctx.nlp_path("output/out-0.1.schema.json")])


STATIC_CHECKS = (disc_stage07, disc_stage08, disc_backend, disc_package, disc_http)
CONTRACT_CHECKS = (cmp_types, cmp_run, cmp_value_states, cmp_fields, cmp_units, cmp_evidence, cmp_versions, cmp_relationship, cmp_scope)
POLICY_CHECKS = (gate_disposition, gate_rules, gate_extensions, gate_data, base_drift, base_snapshot, integrity_static, integrity_semantics)
PROTECTED_DIRS = ("apps/api/src", "apps/web/src", "tests/fixtures")


# ----------------------------------------------------------------------------------------------------------------------
# Report assembly
# ----------------------------------------------------------------------------------------------------------------------
def discover_cmp_paths(cmp_files, cmp_dir):
    paths = list(cmp_files or [])
    if not paths:
        d = cmp_dir or DEFAULT_CMP_DIR
        if os.path.isdir(d):
            paths = [os.path.join(d, n) for n in sorted(os.listdir(d)) if n.endswith(".cmp.json")]
    return paths


def build_report(root, cmp_paths=(), registry_paths=(), head=None):
    repo = Repo(root)
    ctx = Context(repo, list(cmp_paths), list(registry_paths))
    ctx.head = head if head is not None else git_head(repo.root)
    protected = list(PROTECTED_DIRS)
    if ctx.nlp:
        protected.append(ctx.nlp)
    before = repo.tree_fingerprint(protected)

    checks = [c(ctx) for c in STATIC_CHECKS]
    # type decisions and registry first, because the fixture inspection uses them
    ctx.registry = load_registry(ctx)
    dec, _ = recorded_type_decisions(ctx)
    ctx.type_decisions = dec
    ctx.cmp_objects = []
    required = None
    if ctx.nlp:
        s08, _ = repo.json(ctx.nlp_path("comparison/contracts/cmp-0.1.schema.json"))
        required = (s08 or {}).get("required")
    inputs = []
    for p in ctx.cmp_paths:
        try:
            with open(p, "rb") as fh:
                data = fh.read()
            obj = json.loads(data.decode("utf-8-sig"))
        except (OSError, ValueError) as exc:
            ctx.fixture_rows.append({"schema_ok": False, "schema_errors": ["unreadable: %s" % exc], "comparison_id": None})
            inputs.append({"path": os.path.basename(p), "sha256": None})
            continue
        ctx.cmp_objects.append(obj if isinstance(obj, dict) else {})
        row = inspect_cmp(obj, ctx, required)
        row["file"] = os.path.basename(p)
        row["sha256"] = sha_bytes(data)
        ctx.fixture_rows.append(row)
        inputs.append({"path": os.path.basename(p), "sha256": row["sha256"], "comparison_id": row.get("comparison_id")})
    checks += [c(ctx) for c in CONTRACT_CHECKS]
    checks += [c(ctx) for c in POLICY_CHECKS]
    after = repo.tree_fingerprint(protected)
    same = before == after
    checks.append(mk("INT-03", "Protected sources are unchanged by the run", "integrity", "PASS" if same else "GAP", "info" if same else "blocking", ["tool"],
                     ["fingerprint of %d protected files (%s) before and after the run: %s" % (before[1], ", ".join(protected), "identical" if same else "DIFFERENT")], []))

    counts = {s: 0 for s in STATUSES}
    for c in checks:
        counts[c["status"]] += 1
    inspected = {k: v for k, v in sorted(repo.reads.items())}
    fp = hashlib.sha256("".join("%s\0%s\n" % kv for kv in sorted(inspected.items())).encode("utf-8")).hexdigest()
    report = {
        "report_schema": REPORT_SCHEMA,
        "tool_version": TOOL_VERSION,
        "baseline": {"git_commit": ctx.head, "nlp_root": ctx.nlp, "backend_root": BACKEND, "inspected_file_count": len(inspected),
                     "inspected_files_fingerprint": fp},
        "inputs": {"cmp_results": inputs},
        "summary": {"status_counts": counts, "blocking_findings": sorted(c["id"] for c in checks if c["severity"] == "blocking" and c["status"] != "PASS"),
                    "all_checks_pass": counts["PASS"] == len(checks)},
        "checks": checks,
        "cmp_result_inspection": sorted((r for r in ctx.fixture_rows), key=lambda r: str(r.get("file", ""))),
        "integrity": {"protected_files_before_after_identical": same, "protected_file_count": before[1],
                      "writes": "only the report files named on the command line"},
    }
    return report


def validate_report(report):
    """Structural validation of a readiness report (mirrors readiness_report.schema.json)."""
    errors = []
    if not isinstance(report, dict):
        return ["report is not an object"]
    for key in ("report_schema", "tool_version", "baseline", "inputs", "summary", "checks", "cmp_result_inspection", "integrity"):
        if key not in report:
            errors.append("missing key: " + key)
    if report.get("report_schema") != REPORT_SCHEMA:
        errors.append("report_schema mismatch")
    ids = set()
    for i, c in enumerate(report.get("checks", [])):
        for key in ("id", "title", "group", "status", "severity", "components", "findings", "evidence_paths", "blocking_dependencies", "decision_ids"):
            if key not in c:
                errors.append("checks[%d] missing %s" % (i, key))
        if c.get("status") not in STATUSES:
            errors.append("checks[%d] bad status %r" % (i, c.get("status")))
        if c.get("severity") not in SEVERITIES:
            errors.append("checks[%d] bad severity %r" % (i, c.get("severity")))
        if c.get("id") in ids:
            errors.append("duplicate check id " + str(c.get("id")))
        ids.add(c.get("id"))
        for p in c.get("evidence_paths", []):
            if os.path.isabs(p) or "\\" in p or ".." in p.split("/"):
                errors.append("checks[%d] evidence path is not repository-relative: %s" % (i, p))
    counts = (report.get("summary") or {}).get("status_counts") or {}
    if sum(counts.values()) != len(report.get("checks", [])):
        errors.append("summary counts do not add up to the number of checks")
    if (report.get("summary") or {}).get("all_checks_pass") and any(c.get("status") != "PASS" for c in report.get("checks", [])):
        errors.append("all_checks_pass is true although a check is not PASS")
    return errors


def dumps(report):
    return json.dumps(report, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def render_markdown(report):
    L = []
    b = report["baseline"]
    L.append("# Stage 09 readiness report (generated)")
    L.append("")
    L.append("Generated by `scripts/stage09_readiness/check_readiness.py` v%s. Read-only. **Not an approval, a verification or a risk acceptance.**" % report["tool_version"])
    L.append("")
    L.append("| Item | Value |")
    L.append("|---|---|")
    L.append("| Git commit inspected | `%s` |" % (b["git_commit"] or "not available"))
    L.append("| NLP root | `%s` |" % (b["nlp_root"] or "not found"))
    L.append("| Files read | %d (fingerprint `%s`) |" % (b["inspected_file_count"], b["inspected_files_fingerprint"][:16]))
    L.append("| cmp-0.1 results inspected | %d |" % len(report["inputs"]["cmp_results"]))
    L.append("")
    L.append("## Summary")
    L.append("")
    L.append("| Status | Checks |")
    L.append("|---|---|")
    for s in STATUSES:
        L.append("| %s | %d |" % (s, report["summary"]["status_counts"][s]))
    L.append("")
    L.append("All checks pass: **%s**. Blocking, not passing: %s." % ("yes" if report["summary"]["all_checks_pass"] else "no", ", ".join(report["summary"]["blocking_findings"]) or "none"))
    groups = [("discovery", "What exists"), ("compatibility", "What is incompatible or unmapped"), ("policy", "Policy gates that stay blocked"),
              ("baseline", "Baseline notes"), ("integrity", "Tool integrity"), ("error", "Checks that could not run")]
    for key, heading in groups:
        items = [c for c in report["checks"] if c["group"] == key]
        if not items:
            continue
        L.append("")
        L.append("## " + heading)
        for c in items:
            L.append("")
            L.append("### %s - %s: **%s** (%s)" % (c["id"], c["title"], c["status"], c["severity"]))
            for f in c["findings"]:
                L.append("- " + f)
            if c["blocking_dependencies"]:
                L.append("- blocked by: " + "; ".join(c["blocking_dependencies"]))
            if c["decision_ids"]:
                L.append("- decisions: " + ", ".join(c["decision_ids"]))
            if c["evidence_paths"]:
                L.append("- evidence: " + ", ".join("`%s`" % p for p in c["evidence_paths"]))
    L.append("")
    L.append("## cmp-0.1 results inspected")
    L.append("")
    L.append("| File | Pair | Overall | Relationship (verified?) | Type mapping | Version resolution | Issues |")
    L.append("|---|---|---|---|---|---|---|")
    for r in report["cmp_result_inspection"]:
        L.append("| %s | %s | %s / %s | %s (%s) | %s | %s | %s |" % (
            r.get("file", "?"), r.get("pair_id"), r.get("overall_status"), r.get("result_category"), r.get("relationship_mode"),
            r.get("independently_verified"), ", ".join("%s:%s" % kv for kv in sorted((r.get("type_mapping") or {}).items())),
            ", ".join(sorted(set((r.get("version_resolution") or {}).values()))), ", ".join(r.get("issues", [])) or "none"))
    L.append("")
    L.append("## Safe to take forward, and what must stay blocked")
    L.append("")
    st = {c["id"]: c["status"] for c in report["checks"]}
    L.append("Candidates that touch no protected behavior (each still needs an explicit Founder GO; this report authorizes nothing):")
    L.append("- The advisory/ingress **contract documents and schema** (S09-WP-1): documentation only. Final only after D-01, D-03, D-04, D-05 are decided.")
    if st.get("DISC-03") == "PASS":
        L.append("- A **reviewer read path over the existing operations** (S09-WP-3): the components exist (DISC-03); it is a protected read path and needs its own GO.")
    L.append("- **Stage 08 hardening** (S09-WP-2, NLP, additive only) after D-14.")
    L.append("")
    L.append("Must stay blocked: " + "; ".join("%s (%s)" % (c["id"], c["title"]) for c in report["checks"] if c["status"] in ("BLOCKED_POLICY", "BLOCKED_CONTRACT")) + ".")
    L.append("")
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Stage 09 readiness validation (read-only).")
    ap.add_argument("--root", default=None, help="repository root (default: two levels above this script's folder)")
    ap.add_argument("--cmp-result", action="append", default=[], help="a cmp-0.1 result JSON to inspect (repeatable)")
    ap.add_argument("--cmp-dir", default=None, help="directory of *.cmp.json results (default: the bundled synthetic set)")
    ap.add_argument("--version-registry", action="append", default=[], help="optional JSON {sha256: version id} of Backend-known digests (repo-relative)")
    ap.add_argument("--git-commit", default=None, help="record this commit instead of reading git HEAD")
    ap.add_argument("--json-out", default=None)
    ap.add_argument("--md-out", default=None)
    args = ap.parse_args(argv)
    root = args.root or os.path.abspath(os.path.join(HERE, "..", ".."))
    try:
        report = build_report(root, discover_cmp_paths(args.cmp_result, args.cmp_dir), args.version_registry, args.git_commit)
        errors = validate_report(report)
        if errors:
            print("report failed its own validation:\n  " + "\n  ".join(errors), file=sys.stderr)
            return 2
        text = dumps(report)
        if args.json_out:
            with open(args.json_out, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text)
        if args.md_out:
            with open(args.md_out, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(render_markdown(report))
        if not args.json_out and not args.md_out:
            sys.stdout.write(text)
        c = report["summary"]["status_counts"]
        print("stage09-readiness: %d checks | %s" % (len(report["checks"]), " ".join("%s=%d" % (s, c[s]) for s in STATUSES)), file=sys.stderr)
        return 0
    except Exception as exc:  # noqa: BLE001
        print("stage09-readiness: tool error: %s: %s" % (type(exc).__name__, exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
