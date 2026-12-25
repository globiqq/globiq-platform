"""Build, split, validate and fingerprint the draft evaluation dataset (queries + qrels).

All judgments produced here carry ``judgment_status = "provisional_generated"`` and stay that way until the
owner records an approval in ``artifacts/evaluation/approval.json`` (see :func:`approval_state`).
"""
from __future__ import annotations

import hashlib
import json
import math
import random
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

import pandas as pd

from . import query_bank as qb
from .constraints import SUPPORTED_BY_GRAIN, row_violations, split_constraints

JUDGE = "assistant_draft_v1"
STATUS = "provisional_generated"
GRADE_NAMES = {0: "irrelevant", 1: "marginal", 2: "relevant", 3: "highly relevant"}
SPECIAL_FAMILY = {"listing_code": "special_listing_code", "company_code": "special_company", "company_name": "special_company",
                  "attr_unit_M": "attr_units", "attr_unit_M2": "attr_units", "attr_supplier_market": "attr_company_market",
                  "attr_importer_market": "attr_company_market", "attr_wholesale_bahamas": "attr_company_market",
                  "and_coffee_tea": "coffee"}


def family_of(concept: str) -> str:
    if concept in SPECIAL_FAMILY:
        return SPECIAL_FAMILY[concept]
    return qb.CONCEPTS[concept][0]


# ----------------------------------------------------------------------------- helpers
def _ceil_to(value: Decimal, step: Decimal) -> Decimal:
    return (value / step).to_integral_value(rounding="ROUND_CEILING") * step


def _median(values: list[Decimal]) -> Decimal:
    ordered = sorted(values)
    n = len(ordered)
    mid = n // 2
    return ordered[mid] if n % 2 else (ordered[mid - 1] + ordered[mid]) / 2


def _concept_codes(concept: str, min_grade: int = 2) -> set[str]:
    return {c for c, g in qb.CONCEPTS[concept][2].items() if g >= min_grade}


class Context:
    """Frozen look-ups used while drafting."""

    def __init__(self, projections: dict[str, pd.DataFrame], markets: pd.DataFrame):
        self.P, self.L, self.C = projections["product"], projections["listing"], projections["company"]
        self.markets = markets
        self.market_by_name = dict(zip(markets["name"], markets["code"]))
        self.market_name = dict(zip(markets["code"], markets["name"]))
        self.prod_by_code = self.P.set_index("entity_code")
        self.listings_by_code = self.L.groupby("product_code")


def market_code_for(ctx: Context, name: str) -> int:
    if name not in ctx.market_by_name:
        raise KeyError(f"unknown market name {name!r}")
    return int(ctx.market_by_name[name])


# ----------------------------------------------------------------------------- AUTO resolution
def _relevant_listings(ctx: Context, concept: str) -> pd.DataFrame:
    codes = _concept_codes(concept)
    return ctx.L[ctx.L["product_code"].isin(codes) & ctx.L["catalog_visible"]]


def _relevant_companies(ctx: Context, spec: dict) -> pd.DataFrame:
    concept = spec["concept"]
    c = spec["constraints"]
    df = ctx.C
    if concept in qb.CONCEPTS:
        codes = _concept_codes(concept)
        df = df[df["portfolio_codes"].map(lambda p: bool(codes & set(p)))]
    if c.get("role") in ("supplier", "importer"):
        df = df[df["role"] == c["role"]]
    return df


def resolve_auto(spec: dict, ctx: Context) -> tuple[dict, dict]:
    """Return (resolved constraints, text substitutions). Deterministic; no randomness."""
    c = dict(spec["constraints"])
    subs: dict[str, str] = {}
    grain = spec["grain"]
    # explicit market names -> canonical numeric code
    if isinstance(c.get("market_code"), str) and c["market_code"] != "AUTO":
        c["market_code"] = market_code_for(ctx, c["market_code"])
    if c.get("market_code") == "AUTO":
        if grain == "listing":
            counts = _relevant_listings(ctx, spec["concept"])["market_code"].value_counts()
        else:
            counts = _relevant_companies(ctx, {**spec, "constraints": {k: v for k, v in c.items() if k != "market_code"}})["market_code"].value_counts()
        best = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
        c["market_code"] = int(best)
    if "market_code" in c:
        subs["market"] = ctx.market_name[int(c["market_code"])]
    if grain == "listing" and any(c.get(k) == "AUTO" for k in ("max_unit_price_usd", "max_moq", "min_stock")):
        pool = _relevant_listings(ctx, spec["concept"])
        if "market_code" in c:
            pool = pool[pool["market_code"] == c["market_code"]]
        if "unit" in c:
            pool = pool[pool["unit"] == c["unit"]]
        if pool.empty:
            raise ValueError(f"AUTO resolution has no candidates for {spec['text']!r}")
        if c.get("max_unit_price_usd") == "AUTO":
            value = _ceil_to(_median([Decimal(x) for x in pool["price_per_unit"]]), Decimal("0.5"))
            c["max_unit_price_usd"] = format(value, "f")
            subs["price"] = format(value.quantize(Decimal("0.01")), "f")
        if c.get("max_moq") == "AUTO":
            value = _ceil_to(_median([Decimal(x) for x in pool["moq"]]), Decimal("1"))
            c["max_moq"] = int(value)
            subs["moq"] = str(int(value))
        if c.get("min_stock") == "AUTO":
            value = _median([Decimal(x) for x in pool["stock"]]).to_integral_value(rounding="ROUND_FLOOR")
            c["min_stock"] = int(value)
            subs["stock"] = str(int(value))
    return c, subs


# ----------------------------------------------------------------------------- relevance
def _row(qid, grain, entity_id, entity_code, grade, rationale, basis):
    return {"query_id": qid, "grain": grain, "entity_id": entity_id, "entity_code": entity_code, "grade": int(grade),
            "grade_name": GRADE_NAMES[int(grade)], "rationale": rationale, "basis": basis,
            "judgment_status": STATUS, "judged_by": JUDGE, "owner_decision": None}


def _concept_rationale(label, grade, heading):
    word = {3: "directly matches", 2: "clearly falls within", 1: "is a related/marginal neighbour of", 0: "is a hard negative for"}[grade]
    return f"Product '{heading}' {word} the request '{label}'."


def build_qrels_for(spec: dict, qid: str, ctx: Context, constraints: dict) -> list[dict]:
    grain, concept = spec["grain"], spec["concept"]
    rows: list[dict] = []
    P, L, C = ctx.P, ctx.L, ctx.C

    # ---------- special concepts (not product maps)
    if concept == "listing_code":
        hit = L[L["entity_code"] == spec["target"]]
        return [_row(qid, "listing", r.entity_id, r.entity_code, 3, "Exact display-code match.", "identifier") for r in hit.itertuples()]
    if concept == "company_code":
        hit = C[C["entity_code"] == spec["target"]]
        return [_row(qid, "company", r.entity_id, r.entity_code, 3, "Exact display-code match.", "identifier") for r in hit.itertuples()]
    if concept == "company_name":
        hit = C[C["name"] == spec["target"]]
        return [_row(qid, "company", r.entity_id, r.entity_code, 3, "Exact company-name match.", "identifier") for r in hit.itertuples()]
    if concept.startswith("attr_unit_"):
        unit = concept.split("_")[-1]
        return [_row(qid, "product", r.entity_id, r.entity_code, 3, f"Product is sold in unit {unit} (structural attribute).", "structural_attribute")
                for r in P[P["unit"] == unit].itertuples()]
    if concept in ("attr_supplier_market", "attr_importer_market", "attr_wholesale_bahamas"):
        for r in C.itertuples():
            if not row_violations(pd.Series(r._asdict()), constraints, "company"):
                rows.append(_row(qid, "company", r.entity_id, r.entity_code, 3,
                                 "Satisfies every structured company constraint (role / market / business type).", "structural_attribute"))
        return rows
    if concept == "and_coffee_tea":
        coffee, tea = _concept_codes("coffee"), _concept_codes("tea")
        for r in C.itertuples():
            if constraints.get("role") and r.role != constraints["role"]:
                continue
            port = set(r.portfolio_codes)
            has_c, has_t = bool(port & coffee), bool(port & tea)
            if has_c and has_t:
                rows.append(_row(qid, "company", r.entity_id, r.entity_code, 3, "Portfolio contains both a coffee and a tea product.", "portfolio_join"))
            elif has_c or has_t:
                rows.append(_row(qid, "company", r.entity_id, r.entity_code, 1, "Portfolio contains only one of coffee / tea.", "portfolio_join"))
        return rows

    # ---------- concept maps
    family, label, grades, hard_neg = qb.CONCEPTS[concept]
    missing = [c for c in list(grades) + list(hard_neg) if c not in ctx.prod_by_code.index]
    if missing:
        raise KeyError(f"concept {concept} references unknown product codes {missing}")
    heading = {c: ctx.prod_by_code.loc[c, "heading"] for c in list(grades) + list(hard_neg)}

    if grain == "product":
        for code, g in grades.items():
            p = ctx.prod_by_code.loc[code]
            rows.append(_row(qid, "product", p["entity_id"], code, g, _concept_rationale(label, g, heading[code]), "concept_map"))
        for code in hard_neg:
            p = ctx.prod_by_code.loc[code]
            rows.append(_row(qid, "product", p["entity_id"], code, 0, _concept_rationale(label, 0, heading[code]), "hard_negative"))
        return rows

    if grain == "listing":
        for code, g in {**{c: 0 for c in hard_neg}, **grades}.items():
            hn = code in hard_neg and code not in grades
            for l in L[L["product_code"] == code].itertuples():
                series = pd.Series(l._asdict())
                if hn:
                    grade, why, basis = 0, _concept_rationale(label, 0, heading[code]), "hard_negative"
                elif not l.catalog_visible:
                    grade, why, basis = 0, "Listing is inactive and therefore outside the catalog scope (documented visibility policy).", "status_policy"
                else:
                    bad = row_violations(series, constraints, "listing")
                    if bad:
                        grade, why, basis = 0, "Topically relevant but violates mandatory constraint(s): " + ", ".join(bad) + ".", "constraint_violation"
                    else:
                        grade, why, basis = g, _concept_rationale(label, g, heading[code]) + " Listing satisfies every explicit constraint.", "derived_from_product_grade"
                rows.append(_row(qid, "listing", l.entity_id, l.entity_code, grade, why, basis))
        return rows

    if grain == "company":
        for r in C.itertuples():
            port = set(r.portfolio_codes)
            hits = {c: grades[c] for c in port if c in grades and grades[c] > 0}
            if not hits:
                continue
            best_code = max(hits, key=lambda c: (hits[c], c))
            bad = row_violations(pd.Series(r._asdict()), constraints, "company")
            if bad:
                rows.append(_row(qid, "company", r.entity_id, r.entity_code, 0,
                                 "Portfolio is topically relevant but the company violates mandatory constraint(s): " + ", ".join(bad) + ".", "constraint_violation"))
            else:
                rows.append(_row(qid, "company", r.entity_id, r.entity_code, hits[best_code],
                                 f"Portfolio includes product {best_code} ('{heading[best_code]}') judged grade {hits[best_code]} for '{label}'.", "portfolio_join"))
        return rows
    raise ValueError(grain)


# ----------------------------------------------------------------------------- drafting
def draft_dataset(projections: dict[str, pd.DataFrame], markets: pd.DataFrame, *, seed: int, test_fraction: float = 0.3):
    ctx = Context(projections, markets)
    queries, qrels = [], []
    for i, spec in enumerate(qb.SPECS, start=1):
        qid = f"Q{i:03d}"
        constraints, subs = resolve_auto(spec, ctx)
        text = spec["text"].format(**subs) if subs else spec["text"]
        rows = build_qrels_for({**spec, "text": text}, qid, ctx, constraints)
        positives = [r for r in rows if r["grade"] >= 2]
        _, unsupported_here = split_constraints(constraints, spec["grain"])
        unsupported = list(spec.get("unsupported", [])) + [f"{k}={v}" for k, v in unsupported_here.items()]
        intent = qb.INTENT[spec["type"]] if spec["grain"] == "product" else (
            qb.INTENT[spec["type"]] if spec["type"] in ("exact_code", "exact_name", "no_match", "ambiguous") else qb.GRAIN_INTENT[spec["grain"]])
        queries.append({
            "query_id": qid, "text": text, "language": spec["language"], "target_grain": spec["grain"],
            "query_type": spec["type"], "intent": intent,
            "constraints": constraints, "unsupported_constraints": unsupported,
            "expected_behavior": spec.get("expected", "results"),
            "family": family_of(spec["concept"]), "concept": spec["concept"],
            "judgment_scope": "exhaustive_catalog_review_provisional",
            "n_relevant_judged": len(positives), "gloss": spec.get("gloss"), "note": spec.get("note"),
            "judgment_status": STATUS, "split": None,
        })
        qrels.extend(rows)
    assign_splits(queries, seed=seed, test_fraction=test_fraction)
    split_of = {q["query_id"]: q["split"] for q in queries}
    for r in qrels:
        r["split"] = split_of[r["query_id"]]
    return queries, qrels


def assign_splits(queries: list[dict], *, seed: int, test_fraction: float = 0.3) -> None:
    """Family-level split (no family appears in both). Greedy placement followed by hill-climbing toggles that
    reduce the squared deviation of the overall and per-query-type test share from ``test_fraction``."""
    families: dict[str, list[dict]] = defaultdict(list)
    for q in queries:
        families[q["family"]].append(q)
    names = sorted(families)
    random.Random(seed).shuffle(names)
    names.sort(key=lambda f: -len(families[f]))
    total_by_type = Counter(q["query_type"] for q in queries)
    n_total = len(queries)
    fam_counts = {f: Counter(q["query_type"] for q in families[f]) for f in names}

    def cost(test_families: set[str]) -> float:
        by_type: Counter = Counter()
        n_test = 0
        for f in test_families:
            by_type.update(fam_counts[f])
            n_test += sum(fam_counts[f].values())
        total = 3 * (n_test / n_total - test_fraction) ** 2
        for t, n in total_by_type.items():
            total += (by_type[t] / n - test_fraction) ** 2
        return total

    test: set[str] = set()
    for fam in names:
        if cost(test | {fam}) < cost(test):
            test.add(fam)
    for _ in range(50):
        improved = False
        for fam in names:
            candidate = test ^ {fam}
            if cost(candidate) < cost(test) - 1e-12:
                test, improved = candidate, True
        if not improved:
            break
    for q in queries:
        q["split"] = "test" if q["family"] in test else "dev"


# ----------------------------------------------------------------------------- validation
def validate_dataset(queries: list[dict], qrels: list[dict], projections: dict[str, pd.DataFrame]) -> list[dict]:
    """Return a list of check results (never raises). Used by notebook 02 and the automated tests."""
    out = []

    def chk(name, ok, detail=""):
        out.append({"check": name, "passed": bool(ok), "detail": detail})

    ids = [q["query_id"] for q in queries]
    chk("unique_query_ids", len(ids) == len(set(ids)))
    chk("grains_valid", all(q["target_grain"] in projections for q in queries))
    chk("splits_valid", all(q["split"] in ("dev", "test") for q in queries))
    fam_splits = defaultdict(set)
    for q in queries:
        fam_splits[q["family"]].add(q["split"])
    leaks = sorted(f for f, s in fam_splits.items() if len(s) > 1)
    chk("no_family_split_overlap", not leaks, f"leaking families: {leaks}")
    concept_splits = defaultdict(set)
    for q in queries:
        concept_splits[q["concept"]].add(q["split"])
    chk("no_concept_split_overlap", all(len(s) == 1 for s in concept_splits.values()))
    texts = Counter((q["target_grain"], q["text"], json.dumps(q["constraints"], sort_keys=True)) for q in queries)
    chk("no_duplicate_query_definitions", all(n == 1 for n in texts.values()),
        str([k for k, n in texts.items() if n > 1]))
    known = {g: set(df["entity_id"]) for g, df in projections.items()}
    bad_ref = [r for r in qrels if r["entity_id"] not in known[r["grain"]]]
    chk("qrels_reference_existing_entities", not bad_ref, f"{len(bad_ref)} dangling")
    chk("qrels_grades_in_0_3", all(r["grade"] in (0, 1, 2, 3) for r in qrels))
    qset = set(ids)
    chk("qrels_reference_existing_queries", all(r["query_id"] in qset for r in qrels))
    grain_of = {q["query_id"]: q["target_grain"] for q in queries}
    chk("qrels_grain_matches_query_grain", all(grain_of[r["query_id"]] == r["grain"] for r in qrels))
    keys = Counter((r["query_id"], r["entity_id"]) for r in qrels)
    chk("no_duplicate_qrels", all(n == 1 for n in keys.values()))
    chk("all_qrels_provisional", all(r["judgment_status"] == STATUS for r in qrels))
    chk("qrels_split_matches_query_split", all(r["split"] == next(q["split"] for q in queries if q["query_id"] == r["query_id"])
                                              for r in qrels[:: max(1, len(qrels) // 500)]))
    pos = Counter(r["query_id"] for r in qrels if r["grade"] >= 2)
    bad_nomatch = [q["query_id"] for q in queries if q["expected_behavior"] == "no_match" and pos[q["query_id"]] > 0]
    chk("no_match_queries_have_no_relevant", not bad_nomatch, str(bad_nomatch))
    bad_results = [q["query_id"] for q in queries if q["expected_behavior"] in ("results", "clarification") and pos[q["query_id"]] == 0]
    chk("results_queries_have_relevant", not bad_results, str(bad_results))
    bad_cons = []
    for q in queries:
        applicable, _ = split_constraints(q["constraints"], q["target_grain"])
        for k in q["constraints"]:
            if k not in SUPPORTED_BY_GRAIN[q["target_grain"]] and not any(u.startswith(k) for u in q["unsupported_constraints"]):
                bad_cons.append((q["query_id"], k))
    chk("constraints_supported_or_declared_unsupported", not bad_cons, str(bad_cons))
    chk("no_unresolved_auto_constraints", not any("AUTO" in json.dumps(q["constraints"]) for q in queries))
    chk("text_has_no_unfilled_placeholders", not any("{" in q["text"] for q in queries))
    return out


# ----------------------------------------------------------------------------- fingerprint + approval
def dataset_fingerprint(queries: list[dict], qrels: list[dict], release_fingerprint: str) -> str:
    h = hashlib.sha256()
    h.update(release_fingerprint.encode())
    for row in sorted(queries, key=lambda r: r["query_id"]):
        h.update(json.dumps(row, sort_keys=True, ensure_ascii=False).encode())
    for row in sorted(qrels, key=lambda r: (r["query_id"], r["entity_id"])):
        h.update(json.dumps(row, sort_keys=True, ensure_ascii=False).encode())
    return "sha256:" + h.hexdigest()


def approval_state(evaluation_dir: Path, expected_fingerprint: str | None = None) -> dict:
    """Owner approval is a file the *owner* writes; code never creates it. Missing/invalid => not approved."""
    path = Path(evaluation_dir) / "approval.json"
    if not path.is_file():
        return {"approved": False, "reason": "approval.json absent: qrels are provisional"}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        return {"approved": False, "reason": f"approval.json unreadable: {error}"}
    if data.get("approved") is not True or not data.get("approved_by"):
        return {"approved": False, "reason": "approval.json lacks approved=true and approved_by"}
    if expected_fingerprint and data.get("dataset_fingerprint") != expected_fingerprint:
        return {"approved": False, "reason": "approval fingerprint does not match the current dataset (labels changed after approval)"}
    return {"approved": True, "reason": "owner approval on file", "approval": data}


class HeldOutNotApproved(RuntimeError):
    pass


def require_test_approval(evaluation_dir: Path, expected_fingerprint: str | None = None) -> dict:
    state = approval_state(evaluation_dir, expected_fingerprint)
    if not state["approved"]:
        raise HeldOutNotApproved("Held-out test evaluation is blocked: " + state["reason"])
    return state


# ----------------------------------------------------------------------------- pooling audit
GENERIC_LABEL_WORDS = frozenset("""frozen fresh code name lookup heading several readings products product and or the of for with
 from sold hand articles other equipment preparations goods items item parts part pieces""".split())


def audit_concept_coverage(projection: pd.DataFrame) -> pd.DataFrame:
    """Lexical *pooling* audit (NOT relevance truth): for every concept, list products whose full reference
    description shares a distinctive label token (light-stemmed) but which are neither graded nor a declared hard
    negative. These are the places where the manual concept map is most likely to have missed a relevant product,
    so they are surfaced to the owner for review."""
    from .textnorm import N2, tokenize
    docs = {r.entity_code: set(tokenize(r.description + " " + r.name, N2)) for r in projection.itertuples()}
    headings = dict(zip(projection["entity_code"], projection["heading"]))
    rows = []
    for cid, (family, label, grades, hard) in qb.CONCEPTS.items():
        if cid.startswith(("amb_", "nm_", "code_", "heading_", "name_")):
            continue
        distinctive = [t for t in tokenize(label, N2) if len(t) >= 4 and t not in GENERIC_LABEL_WORDS]
        tokens = {distinctive[-1]} if distinctive else set()      # head noun of the concept label only (keeps the list reviewable)
        for code, toks in docs.items():
            hit = tokens & toks
            if hit and code not in grades and code not in hard:
                rows.append({"concept": cid, "label": label, "product_code": code, "heading": headings[code], "shared_tokens": ",".join(sorted(hit))})
    return pd.DataFrame(rows)
