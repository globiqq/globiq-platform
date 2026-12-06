# Synthetic `cmp-0.1` results used by the readiness tool

Six real Stage 08 (`cmp-0.1`) results, produced by the **unchanged** Stage 08 command line from the committed synthetic golden Stage 07 outputs. They are inputs to the readiness tool's compatibility inspection. They are **not** comparison approvals, say nothing about real documents, and none of their relationships is verified (`independently_verified` is `false` in every file).

| File | Pair | Golden inputs (`first`, `second`) | Relationship source | Result |
|---|---|---|---|---|
| `ip01.cmp.json` | `invoice_packing_slip` | `inv_base`, `ps_base` | fixture manifest `IP01_invoice_packing_same_template` | compared, matched within the checked scope |
| `ip04.cmp.json` | `invoice_packing_slip` | `inv_base`, `ps_partial` | fixture manifest `IP04_invoice_packing_partial_shipment` | compared, potential mismatch (partial shipment, `UNITS_NOT_STATED`) |
| `ci01.cmp.json` | `credit_note_invoice` | `cn_full`, `inv_base` | fixture manifest `CI01_credit_note_full` | compared, matched within the checked scope |
| `g01.cmp.json` | `grn_po` | `grn_base`, `po_base` | fixture manifest `G01_grn_po_matched` | compared, matched within the checked scope |
| `g11.cmp.json` | `grn_po` | `REFUSED_DEMO_D`, `po_base` | fixture manifest `G11_refused_document` | **refused** (a document was not processed); nothing compared |
| `g13.cmp.json` | `grn_po` | `grn_base`, `po_base` | none (relationship `unresolved`) | **refused**; nothing compared |

## How they were produced (reproducible, nothing outside the repository is read)

From `services/document-processor/` with `ragab_nlp` (or `nlp`) as the NLP root, writing **outside** the repository:

```
python ragab_nlp/comparison/run_comparison.py --a ragab_nlp/tests/comparison/golden_outputs/<first>.07_output.json \
    --b ragab_nlp/tests/comparison/golden_outputs/<second>.07_output.json \
    --fixture-manifest ragab_nlp/evaluation/comparison_fixtures/manifests/<manifest>.json \
    --out-json <dir>/<name>.cmp.json --out-report <dir>/<name>.report.md
```

`g13` is the same command without `--fixture-manifest`. Stage 08 is deterministic: re-running `ip01` produced a byte-identical file.

## Integrity

SHA-256 of each file (line endings folded to LF by the tool before hashing):

```
481786b92f003493012b7e106a0b29949428d25a07c4fe3379ebac5930ca34c1  ci01.cmp.json
031868765f48850f5df002048224ac86f5c6427d66710cef36d8f5dc4b13ad56  g01.cmp.json
db78a67a10d876596e754eee2d5f56bfd659e411d09b530ad6921549e11f2776  g11.cmp.json
75dee4f727244ec0e99d09a503ca626d2ef156c3509d4ad5174ec3013bb2b928  g13.cmp.json
7a6587a9c4a01fc0880ccf2d604e0ea00ef58029cec000bd6c644ba22f4f5935  ip01.cmp.json
a1531f1070fded4fefc164bc0fd69cceffa7297404b6761246517def10a40189  ip04.cmp.json
```

If Stage 08 changes (`engine.rules_version` differs from `cmp-rules-0.1.0`), regenerate the files with the commands above and review the diff; do not edit them by hand.
