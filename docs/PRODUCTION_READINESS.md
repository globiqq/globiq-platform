# Production readiness — Globiq OCR component v1.0

## Verdict

| Condition | v1.0 recommendation | Deciding reason |
|---|---|---|
| 1. Controlled testing | **Ready** | Behaviour is deterministic, traceable and explained, and the real-document evaluation workflow is implemented and checked |
| 2. Human-reviewed document processing | **Ready for a supervised pilot only, with the review rules below. Not yet for routine processing** | No real-document evidence. Synthetic data shows a silent failure mode, truncated values at cropped edges and under stamps, that the automatic review does not catch |
| 3. Unattended production processing | **Not ready** | Zero real documents evaluated. Even on synthetic data, wrong values are accepted, and every rate is unmeasured on real documents |

v1.0 changed no OCR or review behaviour. What it changed is the ability to measure: real documents can now be
registered, annotated, evaluated, compared and analysed. Until a real held-out set has been scored, every statement
below about error rates comes from synthetic documents and says so.

## Evidence base

| Evidence | Exists? | Where |
|---|---|---|
| Real trade documents with verified ground truth | **No** | — |
| Real-document evaluation workflow, tests and reports | Yes | `REAL_WORLD_DATASET_GUIDE.md`, `GROUND_TRUTH_SCHEMA.md`, `src/globiq_ocr/realworld/` (79 tests) |
| New evaluator agrees with the synthetic evaluator on the same responses | Yes, synthetic | Same reading on 100% of 18,382 values; text metrics identical (`REAL_WORLD_EVALUATION_RESULTS.md` §2) |
| v1.0 OCR output identical to v0.9 | Yes, synthetic | 132/132 documents, 6,479/6,479 blocks (§3); 0 readings changed (§4) |
| Synthetic held-out 3 (independent for v0.9), through the new evaluator | Yes, synthetic | Critical exact 90.97%; 1 silent error on visible values; 17 accepted readings of values a person could not read (14 truncated); warning recall 99.76%; 23% of critical values to review |
| Processing time | Yes, synthetic | Median 2.8 s per page, p95 5.4 s (2-core container) |

## 1. Controlled testing

**Evidence.**

- 451 automated tests pass.
- OCR is deterministic: the same image gives the same response.
- Every critical value comes with a decision and its reasons.
- `ocr_trace.json` records which pass read each block.
- Each evaluation run records commit, configuration, dataset version, annotation hash, date and seed.
- Reports separate OCR transcription from review decisions.

**Remaining risks.**

- Synthetic results can be mistaken for real-world performance. Reports of synthetic datasets carry a banner for
  this reason.
- Reports contain document values. They must be kept with the confidential dataset.

**Known limitations.**

- English and French only. Arabic text is not read.
- Tesseract on CPU: about 3 s per page, up to 4 passes on blurry pages.

**Critical failure scenarios.** Low impact in this setting: a wrong value shows up in an evaluation report, not in a
shipment record.

**Recommendation. Ready.** Use it now to collect and evaluate real documents:

- development and held-out sets, split by issuer;
- held-out scored once per version (`REAL_WORLD_DATASET_GUIDE.md`).

## 2. Human-reviewed document processing

**Evidence.**

- Synthetic held-out 3, visible values: 421 of 422 wrong critical values were not auto-accepted. The one escape
  was net weight `2,575.87` read as `2,975.87`.
- Accepted values were 99.98% accurate.
- No real-document measurement exists.

**Remaining risks.**

- **Truncation at the page edge or under a stamp.** On synthetic held-out 3, review accepted 17 readings of
  values a person could not read; 14 were truncated numbers (`475,412.22` → `475,412`, `54.16` → `54.1`). The pages carry
  `cropped_edge` or `occluded` flags, but those flags do not trigger review.
- **Confident digit misreads** in columns with no arithmetic check, such as packing-list weights, volumes and
  packages.
- **Unknown real error rates.** Real photographs, stamps and layouts may behave differently. Synthetic blur, for
  example, is not real motion blur.
- **Review load.** 23% of critical values go to review, and 74% of those are correct, mostly from the blurry-page
  rule. Reviewers who see mostly correct values may start approving without looking.

**Known limitations.**

- The `review()` policy (`ACCEPT_CONFIDENCE=80`, `REVIEW_PAGE_FLAGS=("blurry",)`, unit and column rules, line
  arithmetic) was chosen on synthetic data.
- The sharpening and fill switches were decided on synthetic data.
- `sharpen_gate` is off by default.

**Critical failure scenarios.**

- A cropped photo of an invoice: the amount column loses its last digits. `475,412` is accepted and passed to the
  NLP side as the line amount.
- A stamp over the unit-price column: `54.16` becomes `54.1` and is accepted.
- A packing list with one confident misread digit in a weight: well-formed, inside the column's range, accepted.

**Recommendation. Ready for a supervised pilot on real documents, under these rules:**

1. A person checks every critical value marked `needs_review` or `rejected` against the image region
   (`source_box`).
2. A person also checks **every critical value on pages flagged `cropped_edge` or `occluded`**, even when it was
   accepted. This is a process rule for the pilot, not a change to the system; v1.0 does not change review
   behaviour.
3. Every correction is recorded with the document. The pilot's documents, once annotated, become the real
   development and held-out sets.

**Not yet for routine processing** where people check only the flagged values. That needs the silent-error rate on
a real held-out set, and an agreed limit for it.

## 3. Unattended production processing

**Evidence.** None on real documents.

**Remaining risks.**

- Every risk listed under condition 2, with no person to catch it.
- Auto-accepted values feed customs, payment and logistics decisions directly.

**Known limitations.**

- Even on synthetic data, 5 of 7 engineering targets were missed in v0.9.
- Wrong values are still accepted: 1 visible plus 14 truncated values on held-out 3.

**Critical failure scenarios.**

- A truncated invoice amount or weight enters a customs declaration or a letter-of-credit check.
- A misread container number or IBAN passes its format check while not matching the paper. A valid checksum is not
  proof of a correct reading.

**Recommendation. Not ready.** Do not process documents unattended. Reconsider only after all of these:

- a real held-out set of a few hundred documents has been scored, from issuers not used in tuning;
- its silent-error rate, with its interval, is below a limit agreed with the platform owners;
- the truncation and column-total safeguards have been measured on real documents.

## Operational facts (synthetic held-out 3, 2-core container)

- Time per page: median 2.8 s, p95 5.4 s. Page timeout 60 s. Peak memory about 260 MB per worker.
- Offline, CPU only. v1.0 adds no runtime dependency; `jsonschema` is only used by an optional test.
- Document text is never logged. Evaluation reports do contain values and are confidential.

## Before production, in order

1. **Build the real dataset** (`REAL_WORLD_DATASET_GUIDE.md`):
   - a development set and a held-out set, split by issuer;
   - two-person verified annotations.
2. **Run the v1.0 baseline** on both sets and fill in the template in `REAL_WORLD_EVALUATION_RESULTS.md`. v1.0 is
   behaviourally identical to v0.9, so this is the v0.9 baseline.
3. **Test the edge rule** on the real development set, behind a feature switch: send to review any value whose OCR
   block touches the image edge on a `cropped_edge` page. On synthetic dev it caught 34 wrong or unverifiable
   readings for 16 correct ones. Then add a per-line stamp flag.
4. **Add a column-total check** (Σ items = printed total) for packages, weights and volumes, and measure it on real
   packing lists and B/Ls.
5. **Re-check the review policy and the sharpening and fill switches** on the real development set, not on the
   held-out set.
6. **Agree go/no-go criteria** for routine human-reviewed processing and for any auto-acceptance, based on the real
   held-out silent-error rate and its interval.
