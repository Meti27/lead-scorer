# Week 4 — Results, metrics and evaluation (milestone)

*AI-ASSISTED draft notes (Claude Code, 2026-11-30, updated 2026-12-02). Meti writes the final report from these.*
Every number below comes from a file in `results/` or `docs/TEST_LOG.csv`, produced by `python scripts/evaluate.py` and `python scripts/build_test_log.py`. The targets were written down and committed **before** the first evaluation run: see `TARGETS.md` and commit `6fab08b`.

## Deliverables and status

| Deliverable | Status | Evidence |
|---|---|---|
| Selected metrics + justification | COMPLETED | `TARGETS.md` → "Metrics and why" |
| Results so far (cross-validated, training set only) | MEASURED (2 runs) | `results/metrics_cv.csv/.json`, `results/model_log.jsonl` |
| Tables and graphs | MEASURED | `results/fig_*.png`, `results/metrics_cv.csv` |
| Expected vs actual | TESTED | targets table below; `docs/TEST_LOG.csv` (66/66 PASS) |
| Normal, boundary and exceptional test cases | TESTED | W4-M01–M11 + all earlier weeks |
| Error and failure analysis | COMPLETED | below, `results/error_cases_cv.csv` |
| User-facing explanations | TESTED | `python src/cli.py score ... --model logreg`, W4-M05, W4-M08 |
| Human oversight and correction procedure | COMPLETED | below |
| Privacy, fairness, security, ethics | COMPLETED | below + `docs/ARCHITECTURE.md` |
| Limitations and unverified components | COMPLETED | below |
| Frozen test set result | NOT YET RUN (on purpose) | opened once in Week 5 (D017) |
| Screenshots / demo | TODO(Meti) | list at the bottom |

## Data used this week

- **Pilot v0.4:** 70 businesses, B021–B090, in 11 cities, all labelled by me: 40 good, 23 not, 7 unsure (exactly the 10% limit). B001–B020 were dropped as bad data (D016).
- **Frozen test set v1** (tag `tests-frozen-v1`): 13 rows (9 good, 4 not). Frozen on 30.11 and **not opened** this week.
- **Training set:**
  - v1 (30.11): 30 rows.
  - v2 (02.12): v1 + 20 new businesses **with websites** (B071–B090), 50 rows in total: 31 good, 19 not. Built by `scripts/extend_train.py`, which checks the test set's hash first and can never add a test row (D020, test W4-M11).
- **Method:** stratified 5-fold cross-validation, repeated 10 times (seed 42). Each business is predicted by a model trained without it.
- **Reported:** mean ± SD over the repeats, plus a bootstrap 95% interval.

### Why run 2 exists

Run 1 (30 rows) showed a gap: only 4 training businesses had a website, and all 4 were labelled "not a lead". So the model learned "website = not a lead", and every site-quality feature had weight 0. Meanwhile the frozen test set has 5 businesses with a website out of 13. I collected 20 more businesses with websites: about half outdated or broken, about half modern. I added them to training only and reran. Both runs are in `results/model_log.jsonl`.

## Measured results: run 2 (current), 50 training leads

From `results/metrics_cv.csv`:

| Model | Balanced acc. | Precision | Recall | F1 | ROC-AUC | Prec@5 | Prec@10 |
|---|---|---|---|---|---|---|---|
| Dummy (always "good") | 0.50 ± 0.00 | 0.62 | 1.00 | 0.77 | 0.50 | 0.62 | 0.62 |
| Rule baseline (v1, ≥ 80) | 0.75 ± 0.00 | 0.85 | 0.71 | 0.77 | 0.77 | 0.80 | 0.80 |
| **Logistic regression** | **0.87 ± 0.02** | **0.93 ± 0.03** | **0.85 ± 0.02** | **0.89 ± 0.01** | **0.93 ± 0.02** | **1.00** | **1.00** |
| Decision tree (depth 3) | 0.81 ± 0.06 | 0.88 ± 0.06 | 0.80 ± 0.04 | 0.84 ± 0.05 | 0.79 ± 0.06 | 0.82 | 0.91 |

**Confusion matrices** (majority vote over the 10 repeats), from `results/fig_confusion_cv.png`:

| | Baseline | Log. regression | Tree |
|---|---|---|---|
| Not a lead → predicted not / good | 15 / 4 | 17 / 2 | 17 / 2 |
| Good lead → predicted not / good | 9 / 22 | 5 / 26 | 5 / 26 |

**Bootstrap 95% intervals, balanced accuracy:**

| Model | Interval |
|---|---|
| Baseline | 0.62–0.87 |
| Logistic regression | 0.76–0.96 |
| Tree | 0.76–0.95 |

The intervals overlap a little. The per-repeat spread is tighter: logistic regression's mean − 2 SD = 0.83, which is still above the baseline's 0.75.

### Run 1 vs run 2 (logistic regression vs baseline)

From `results/model_log.jsonl`:

| | Rows | LR balanced acc. | LR ROC-AUC | Baseline balanced acc. | Baseline ROC-AUC |
|---|---|---|---|---|---|
| Run 1 (train v1) | 30 | 0.91 ± 0.09 | 0.94 | 0.75 | 0.79 |
| Run 2 (train v2) | 50 | 0.87 ± 0.02 | 0.93 | 0.75 | 0.77 |

The run-2 number is a little lower but far more stable (SD 0.02 vs 0.09), and it now includes the harder website cases. I trust it more than run 1.

### Where the errors are

| Training leads | n | Good | Baseline errors | LR errors |
|---|---|---|---|---|
| Without a website | 26 | 22 | 4 | 2 |
| **With a website** | 24 | 9 | **9** | 5 |

The baseline missed **every** good lead that has a website (9 of 9). Its "digital need" for a business with a website is at most 75, so the opportunity score almost never reaches 80. Logistic regression finds 5 of those 9.

**Operational** (`results/operational.json`, full pipeline with logistic regression):

| Set | Rows | Scored | Median ms / lead |
|---|---|---|---|
| Pilot (all 70) | 70 | 70 (100%) | 0.53 |
| Synthetic | 41 | 40 (the planted duplicate rejected) | 0.53 |
| Demo | 6 | 5 (the planted invalid rating rejected) | 0.53 |

**Graphs:**
- `fig_metrics_cv.png`
- `fig_confusion_cv.png`
- `fig_roc_cv.png`
- `fig_baseline_score_by_label.png`
- `fig_logreg_weights.png`

## Proposed targets vs measured results (run 2)

Targets are from `TARGETS.md`, committed before run 1. They are unchanged. Note that the base rate is now 62%, not 73%.

| # | Target (proposed) | Measured | Met? |
|---|---|---|---|
| T1 | LR balanced accuracy ≥ 0.70 | 0.87 ± 0.02 | Yes (CV) |
| T2 | LR balanced accuracy > baseline | 0.87 vs 0.75 | Yes (CV). Must be confirmed on the frozen test set in Week 5 |
| T3 | LR ROC-AUC ≥ 0.75 and > baseline | 0.93 vs 0.77 | Yes (CV) |
| T4 | LR precision@5 ≥ 0.80 | 1.00 | Yes (CV) |
| T5 | LR precision > Dummy (0.73 in run 1; 0.62 now) | 0.93 | Yes (CV) |
| T6 | Median < 100 ms per lead including the model | 0.53 ms | Yes |
| T7 | 100% of valid rows scored, 0 crashes on invalid input | 70/70; invalid input → messages (W3-C02–C05, W4-M09) | Yes |

**These are cross-validation results, not the final answer.** Week 5 runs once on the 13 frozen test rows. With 4 "not a lead" rows there, one mistake moves balanced accuracy by about 0.12. A small difference there will be called "inconclusive".

## Why these metrics (short version; full table in TARGETS.md)

- **Accuracy and F1 flatter a model that always says "good"** (F1 0.77 here), so the Dummy model is in every table.
- **Balanced accuracy** (no-skill = 0.50) is the headline.
- **Precision** matters most to me, because a wrong "good lead" costs me a visit or a call.
- **Precision@5 and @10** match how I'd use the tool.
- **ROC-AUC** measures ranking quality without depending on the threshold.

## What the model learned (`results/logreg_coefficients.csv`, `fig_logreg_weights.png`)

| Pushes towards "good lead" | Pushes towards "not a lead" |
|---|---|
| Site without menu/booking (+1.42) | Has a website (−1.68) |
| A review in the last 3 months (+0.98) | Part of a chain (−1.00) |
| Outdated site (+0.52), only Facebook/Instagram (+0.49) | Opening hours listed (−0.40), slow site (−0.37)* |
| Site not mobile friendly (+0.43), no HTTPS (+0.41) | |

The site-quality features had weight 0 in run 1 and now carry real weight, so the model can tell a weak website from a good one. That is my rubric's check B ("website gap"), learned from examples.

\* The negative weights on "slow site" and "opening hours listed" go against intuition. With 50 rows these are most likely noise. I'll mention them as such, not explain them away.

## Error and failure analysis (run 2, `results/error_cases_cv.csv`)

**Baseline false alarms (4), the same as run 1:** 2 chains (B050, B060; the baseline ignores `is_chain`) and 2 inactive businesses with few reviews (B052, B059; it ignores recency).

**Baseline misses (9): every good lead with a website**, e.g. B071 (domain with a WordPress "critical error" page), B072 (parked domain) and B076 (Wix site that overflows on phones). Its need score can't go high enough for a business with a site.

**Logistic regression errors (7):**

| Lead | My label | LR P(good) | What went wrong |
|---|---|---|---|
| B021 (dentist) | 1 | 0.32 | Newest review 4 years old. My judgement: still a lead, because reviews are rare here (D019). The model trusts recency. |
| B052 (dentist) | 0 | 0.61 | Only 11 reviews, newest a year old. The model and the baseline both say yes. |
| B073 (dentist) | 1 | 0.17 | Outdated (footer 2020) but **has** a booking form, so the strongest site feature doesn't fire. |
| B078 (dentist) | 1 | 0.12 | A thin free template that looks "modern" on paper: https, mobile, recent footer. The features can't see "thin". |
| B075 (other) | 1 | 0.31 | Site renders blank, newest review a year old. |
| B080 (other) | 1 | 0.21 | **Dead domain**. All site checks are empty, so it looks like an unchecked site. |
| B087 (other) | 0 | 0.53 | Modern site but no prices or booking, so "no menu/booking" pushes it up. Borderline. |

**Failure modes and fixes (to decide before Week 5, see below):**
1. **A broken or dead website isn't a feature.** B071, B072, B075 and B080 are all "has a website, but it doesn't work". The model sees only `has_website = 1` plus whatever checks happened to be filled in. A `site_broken` (0/1) column would capture this directly.
2. **"Thin" or "low-effort" sites look fine on the technical checks** (B078). That's a rubric judgement, and the current features can't express it.
3. **Recency in a low-review market** (B021, D019): the model leans on "review in the last 3 months", which under-counts real activity in North Macedonia.

## User-facing explanations

`python src/cli.py score ... --model logreg` prints:
- the baseline's reasons, and
- the model's verdict and probability, with the 3 features that pushed it most, in plain words.

Each feature's contribution is its model weight × how far this business is from the average training business. Code: `src/model.py → explain()`. Example (a bakery chain with 300 reviews, no website):
```
  ML model (logreg): NOT A LEAD, P(good lead) = 0.10
    - part of a chain: yes -> lowers the score
    - has a website: no -> raises the score
    ...
```

## Human oversight and correction procedure

1. **The tool only ranks.** It never contacts anyone and holds no contact data.
2. **Before contacting any business**, I open the listing and the website myself (the "Next step" line in every result) and confirm the rubric checks A–D.
3. **If I disagree**, I re-label it in the labelling app with a note (e.g. D019 for B021).
4. **New or corrected labels become a new data version.**
   - New rows go to training through `extend_train.py`.
   - The frozen test set v1 never changes.
   - Every retraining run is appended to `results/model_log.jsonl`. This week did exactly this: run 1 → website gap found → 20 website businesses added → run 2.
5. **When the baseline and the model disagree strongly** (B050: 94 vs 0.26; B071: 68 vs 0.98), I check those first.

## Privacy, fairness, security, ethics

- **Privacy:**
  - Names, Maps links and websites stay in `data/private/` (git-ignored); the new batch's identities were moved there.
  - The scorer refuses identifying fields (D014).
  - TODO(Meti): a few label notes name public chains or brands (not personal data). Shorten them if you prefer.
- **Fairness / representativeness:**
  - 11 cities, but uneven.
  - Skopje: 9 training rows, 5 baseline errors (mostly website businesses) vs 1 for LR.
  - Several cities have only 1–3 rows, far too few to claim equal performance anywhere.
  - Category "other" is now 16 of 70 rows. It's a mixed bag (shops, agencies, services), so the model can't learn anything category-specific from it.
- **Security:** local files only, no network access, no secrets; the labelling page binds to 127.0.0.1.
- **Ethics:** a suggestion list for one freelancer's own manual outreach. Not for bulk messaging, and not a judgement of the business. A low score says nothing about the business's quality.

## Limitations and unverified components

- **Everything above is cross-validation on 50 rows.** The frozen test result (Week 5) is UNVERIFIED until it's run.
- **One person did both the labels and the features**, at the same time. No second labeller.
- **The rubric overlaps the features**, so the model is partly re-learning my rubric. That's the task, but it isn't evidence of real sales.
- **Broken sites and "thin" sites aren't captured by the features** (see failure modes).
- **The two new batches were collected differently** (B071–B090: website businesses only). That over-represents websites in training compared with the real mix. Precision and recall on random businesses may differ.
- **No thresholds tuned** (D018). The costs of a false alarm vs a miss (c_FP/c_FN) aren't set: TODO(Meti), optional.
- **No real-world outcome** (did they buy?): out of scope.

## How to reproduce

```bash
source .venv/bin/activate
python scripts/extend_train.py --version v2   # already done; refuses to overwrite
python scripts/evaluate.py                    # ~45 s: metrics, figures, models, appends to model_log.jsonl
python scripts/build_test_log.py
python src/cli.py score --category bakery --city Tetovo --rating 4.7 --reviews 300 \
       --photos 50+ --hours yes --website none --chain --months 1 --model logreg
```

## Screenshots to take (TODO(Meti))

1. `python scripts/evaluate.py`: the printed table
2. `results/fig_metrics_cv.png` and `fig_confusion_cv.png`
3. `results/fig_logreg_weights.png`
4. The CLI chain example with `--model logreg`
5. `docs/TEST_LOG.xlsx` filtered to the W4 rows
