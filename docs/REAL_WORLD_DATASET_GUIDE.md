# Real-world dataset guide

How to build, annotate and evaluate a set of real trade documents with `python -m globiq_ocr.realworld`.

> **Status (v1.0):** the workflow is implemented and tested, but **no real documents with verified ground truth exist
> yet**. Every number in the repository is from synthetic documents.

## Folder structure

A dataset is a folder **outside the repository**. Real trade documents contain personal and commercial data (names,
addresses, IBANs, prices), so never commit them.

```
<dataset>/
  dataset.json            manifest: name, version, source, documents (id, type, split, language, quality,
                          SHA-256 of the original, pages with size and DPI)
  originals/              the files exactly as received, copied read-only, never modified
  pages/<doc_id>/pNNNN.png   page images rendered once from the original (PDF pages at the chosen DPI)
  ground_truth/<doc_id>.json annotations (docs/GROUND_TRUTH_SCHEMA.md)
  runs/<run_id>/
    predictions/<doc_id>/    request.json, response.json (handoff 0.1, unchanged), ocr_trace.json
    results/                 evaluation.json, evaluation.md, fields.csv, run_record.json
    error_analysis/          critical_errors.csv, critical_errors.md
  heldout_runs.log        one line per held-out run: date, run id, commit (no document content)
```

These five parts stay apart: originals, ground truth, predictions, results and error analysis.

- `load_dataset` checks every original against its SHA-256 before a run, and stops if one has changed.
- A run id is never reused, so no run overwrites another.

## What to collect

Variety matters more than volume: many issuers and capture conditions, rather than many copies of one layout.

| Dimension | Aim for |
|---|---|
| Document types | Commercial invoices, packing lists, bills of lading, certificates of origin; then purchase orders, proforma invoices, air waybills, customs declarations |
| Issuers | Many exporters, carriers and chambers. Layout is the main cause of failure, so each new issuer is worth more than another document from a known one |
| Capture | Digital PDFs (text-based), scanner PDFs, phone photos (angle, shadow, glare), faxes or low-resolution scans |
| Damage | Blur, rotation and skew, cropped edges, stamps and signatures over text, handwriting, coloured backgrounds |
| Layout | Item tables with many rows, multi-column headers, totals blocks |
| Language | The languages the platform must serve (currently English and French in OCR; Arabic text is not read) |

**Size.** A first useful baseline is about 30 documents for development and 60 held-out documents, from issuers not
used in development. That gives roughly 1,000 to 2,000 critical values in the held-out set.

How many you need depends on the decision the numbers must support:

- To claim that review catches at least 99% of wrong critical values, with 95% confidence, you need about 300 wrong
  critical values in the held-out set and none of them accepted (rule of three: 0 in *n* gives an upper bound of
  about 3/*n*).
- At a 5–10% error rate, that means 3,000–6,000 critical values, roughly 200–400 documents.
- The evaluation report gives every rate with its 95% interval, plus a document-level bootstrap interval for
  critical exact accuracy. Read the interval, not only the rate.

## Rules

1. **Never modify originals.** Register the file as received. Rotation, cropping and enhancement are the OCR's job,
   and the evaluation must see what production will see.
2. **Choose the split when you register, before any OCR run.** Put all documents from one issuer in the same split,
   so a layout seen in development never counts as held-out evidence.
3. **Development set (`dev`):** look at it as often as you like, and use it for every threshold or switch decision.
4. **Held-out set (`heldout`):** score it once per version. Each run is appended to `heldout_runs.log`.
   - Never change thresholds, rules or the evaluator because of held-out results.
   - If you do, the set has become development data: say so, and collect a new held-out set.
5. **Ground truth is typed from the image by a person, never copied from OCR,** and checked by a second person
   (`docs/GROUND_TRUTH_SCHEMA.md`).
6. **Treat run outputs as confidential.**
   - The command line and logs never print document text.
   - `fields.csv`, `critical_errors.csv` and `critical_errors.md` do contain printed and OCR values: that is
     their purpose. Keep them with the dataset, not in the repository or in chat.
7. **Documents are untrusted input.** The component makes no network connections and treats image content as data
   only. Do not open documents from unknown senders with other tools on the evaluation machine.

## Step by step

Windows PowerShell; on Linux, replace the backticks with `\`. Run from the project folder.

```powershell
# 1. create the dataset (once)
python -m globiq_ocr.realworld init D:\globiq-data\rw --name globiq-realworld --version 0.1

# 2. register each document: type, split, language, quality tags (comma separated)
python -m globiq_ocr.realworld add D:\globiq-data\rw D:\incoming\inv_0007.pdf `
    --doc-type commercial_invoice --split dev --language en --quality digital_pdf,stamp
python -m globiq_ocr.realworld add D:\globiq-data\rw D:\incoming\bl_photo_12.jpg `
    --doc-type bill_of_lading --split heldout --language en --quality photo,skewed
#    PDFs are rendered at 300 DPI (--dpi to change). Image files keep their pixels; their DPI is read from the file.

# 3. annotate ground_truth\<doc_id>.json (skeleton already written), then check it
python -m globiq_ocr.realworld validate D:\globiq-data\rw

# 4. evaluate the development set (runs OCR, writes predictions, results and error analysis)
python -m globiq_ocr.realworld evaluate D:\globiq-data\rw --split dev --run-id dev-v1.0-001

# 5. score the held-out set once per version
python -m globiq_ocr.realworld evaluate D:\globiq-data\rw --split heldout --run-id heldout-v1.0

# 6. compare two runs (for example v0.9 and a later version) on the same documents and annotations
python -m globiq_ocr.realworld compare D:\globiq-data\rw\runs\heldout-v0.9\results\evaluation.json `
    D:\globiq-data\rw\runs\heldout-v1.1\results\evaluation.json --labels v0.9 v1.1 -o compare.md
```

To score saved predictions again without running OCR (after an annotation fix, or with a newer evaluator), use
`evaluate ... --reuse-predictions <earlier run id>`. The run record names the run the predictions came from.

**Evaluating the v0.9 baseline.**

- OCR and review behaviour in v1.0 are identical to v0.9: the v1.0 changes are all in the evaluation package.
  So a v1.0 run *is* the v0.9 baseline.
- After a later version changes behaviour, check out the tag `v0.9-critical-reliability` in a separate folder and
  run the same `evaluate` command there. Use the v1.0 evaluator (copy `src/globiq_ocr/realworld`) so that both runs
  are scored the same way.
- The comparison separates OCR transcription from review decisions, and lists every value whose reading changed.

**Language.** Requests carry no language hint by default, as in production, where Ragab's requests carry none. OCR
therefore uses its default languages (English + French). `--language-hint` sends the annotated language instead.
That is an experiment, and it is recorded in the run record.

## What a run records (reproducibility)

`results/run_record.json`, also at the top of `evaluation.md`:

| Entry | Example |
|---|---|
| `git_commit`, `git_dirty` | `84d9c40…`, `false`. A dirty tree is recorded, never hidden |
| configuration | Every `Thresholds` value (`accept_word_conf`, fill and sharpening switches, …) |
| `dataset_name`, `dataset_version`, `dataset_source` | `globiq-realworld`, `0.1`, `real` |
| `manifest_sha256`, `ground_truth_sha256` | Hashes of the manifest and of all annotations used |
| `evaluated_at` | ISO date and time |
| `bootstrap_seed`, `bootstrap_resamples` | `20261128`, `1000`: the only randomness, for the document-level interval |
| `tesseract`, `python`, `platform` | Versions |
| `language_hint_sent`, `predictions_reused_from` | `false`, or the run id |

The same commit, configuration, dataset and annotations give the same numbers: OCR is deterministic for a given
Tesseract version, and the bootstrap seed is fixed. Change the dataset version whenever you add documents or correct
annotations. The comparison warns when two runs differ in manifest or annotation hashes.

## The synthetic self-check (tooling only)

```powershell
python -m globiq_ocr.realworld selfcheck eval\ocr eval\selfcheck_dev --split dev
```

This converts generated documents into this format and scores the saved synthetic responses with the real-document
evaluator. It then compares the result value by value with the synthetic evaluator. Results:
`docs/REAL_WORLD_EVALUATION_RESULTS.md`.

- The dataset is marked `source: synthetic`.
- Its annotator is "synthetic generator (not a person)".
- Every report of it carries a SYNTHETIC banner.

**It checks the tooling. It is not real-world evidence.** Never add synthetic documents to a real dataset.

## Older real-document path

`python -m globiq_ocr.cli evaluate --source real` (since v0.6) is unchanged, for backward compatibility. It expects
generator-style truth files (`items`, internal field references) and has no field-level annotation, verification
status, read-only originals or held-out log. Use the workflow above for annotated real documents.
