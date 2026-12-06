# Phase 04 — open gates, decisions needed, and manual verification

**Status: BLOCKED FOR THE PROTECTED PART. Not an approval.** What can safely exist already does (the pure validation component, committed). The rest needs the items below. Nothing here may be read as a waiver of FLV-7, of a policy gate, or of any decision D-01 to D-17 (all remain `OPEN`).

## 1. Why the protected write was not committed
1. **FLV-7 applies** (R3 protected state: a migration, a new append-only record, a future protected write). Its mandatory evidence is blocking when not executed: a service-level P0 suite, fail-closed authorization tests, audit-atomicity tests, a recorded risk acceptance. None of these can exist while no service exists, and no service can be written without an authority design.
2. **D-01** (how Stage 08 enters the Backend) is `OPEN`. The draft implements the recommended option (advisory, never a `ComparisonRun`), but a recommendation is not a decision.
3. **No authorized work package or ledger GO** names this persistence capability; the request to implement Phase 04 is not a ledger event and does not waive the above.
4. **A new authority is needed** and inventing it is not allowed (below).
5. **The draft breaks accepted test scaffolding** (finding F-P4-1).

## 2. Decisions and designs needed (each is the Founder's, or a Backend design needing GO)
| # | Needed | Why |
|---|---|---|
| 1 | **D-01** approved as option A, as a ledger event | the capability exists only if advisory input is the chosen architecture |
| 2 | **Who may submit an advisory, and under which grant** | no existing authority covers it. The existing pattern is a signed, scope-bound grant per operation (as for findings). A new `advisory` authority would name: the operation, organization, case, the two exact versions and digests, the comparison id and the payload digest, an issuer, a validity period and a revision. Candidates: a reviewer/contributor submitting through an authorized session, or a commissioned NLP producer under the worker-authority pattern (this is **D-11**, transport and identity). Either is new authority |
| 3 | **D-03/Q8 handling** | pairs with `packing_slip` stay policy-blocked; the store itself is vocabulary-neutral (`first`/`second`) so it does not decide this, but a display must |
| 4 | **Disclosure policy** | who may read a stored advisory, with what recipient-safe projection, and under which freshness/reliance wording; none is defined, so **no read projection was built** |
| 5 | **Resolution of F-P4-1** | see §3 |
| 6 | **M4 closure position (D-12)** | the write reuses guards (O31, O35, O36, idempotency recovery); the Founder should state whether it may proceed while M4 has no closure record |
| 7 | **FLV-7 risk acceptance** (a ledger event, before merge) | cannot be requested before the evidence exists |

## 3. F-P4-1: the draft breaks accepted suites' database reset (options)
Accepted suites reset by `TRUNCATE` lists that include `identity_documentversion` with no `CASCADE`; the draft's foreign keys (and its append-only truncate trigger) make that fail (`wp_m2_03` proven; `wp_m3_02`, `wp_m3_03`, `wp_m5_01` expected, not run).

| Option | Cost | Trade-off |
|---|---|---|
| **A (recommended)** keep the foreign keys; add one test-only reset helper that the four suites call (it temporarily disables the advisory triggers, truncates the advisory table first, then re-enables them) | edits four accepted suites, a Backend test change needing its own GO | keeps the strongest protection: another tenant's, case's or document's version cannot be referenced even by a buggy service |
| B drop the foreign keys; validate scope and existence in an insert-time trigger and block version deletion with a trigger on `identity_documentversion` | edits an existing table's triggers; weaker (a trigger can be disabled; no referential guarantee) | no test-scaffolding edits, but protection moves from the schema to code |
| C keep the draft out of the Backend until the service exists | none now | defers the evidence, not the problem |

## 4. What a future implementation must still prove (so that it can be accepted)
Service-level P0 negative paths (BOLA across organizations and cases; membership and role revocation between request and commit; a maker acting as their own reviewer; rights; a stale or replaced version; a hold; idempotent replay; conflicting replay; audit failure leaving no artifact; concurrent submissions); fail-closed behavior for unknown or missing membership, role, rights or scope; atomic commit with the audit decision and receipt; no write to any other table; all on a real PostgreSQL, ideally the CI foundation. The pure component and the database-level proof already cover their layers.

## 5. Manual verification (what you can inspect today)
**The committed pure component** (any machine with Python):
```
python3 -m unittest discover -s tests/contracts/stage09_advisory -v          # 63 tests
python3 - <<'EOF'
import sys, json, uuid; sys.path.insert(0, "packages/contracts")
import stage09_advisory as s
adv = s.adapt(json.load(open("tests/contracts/stage09_advisory/fixtures/ip03.cmp.json", encoding="utf-8"))).advisory
d = adv["documents"]
bind = {"organization_id": str(uuid.uuid4()), "case_id": str(uuid.uuid4()),
        "first":  {"document_id": str(uuid.uuid4()), "version_id": str(uuid.uuid4()), "digest": d[0]["source_digest"]},
        "second": {"document_id": str(uuid.uuid4()), "version_id": str(uuid.uuid4()), "digest": d[1]["source_digest"]}}
r = s.prepare_storage(adv, bind); print(r.accepted, sorted(r.record)[:3], r.record["payload_digest"][:16])
bind["second"]["digest"] = "0" * 64; print(s.prepare_storage(adv, bind).errors[0]["code"])   # BINDING_DIGEST_MISMATCH
EOF
```
**The draft database proof** (needs a PostgreSQL 17.11 `bin` folder and the Backend wheels; the draft is a patch **outside** the repository):
```
git worktree add --detach ../s09-draft ecebc0f && cd ../s09-draft
git apply --check "<path>/_stage09_phase04_protected_draft/phase04-protected-draft.patch" && git apply "<path>/_stage09_phase04_protected_draft/phase04-protected-draft.patch"
GLOBIQ_LOCAL_PG_BIN=<postgres bin> GLOBIQ_ENV=ci-synthetic python tests/integration/postgres/local_pg/run_local.py tests/integration/postgres/wp_s09_04/run.py --run-id 1_1
```
Expect `Ran 18 tests ... OK` and `evidence_class: EXECUTED_PRODUCT_DATABASE_LEVEL`. To see F-P4-1, run `.../wp_m2_03/run.py` the same way on the patched and on the unpatched checkout.

## 6. Not delivered (and not claimed)
A service that writes artifacts; an HTTP ingestion route; an advisory read projection; any change to Stage 08, the comparison engine, reviews, links, findings or rechecks; any CI result for Phase 04.
