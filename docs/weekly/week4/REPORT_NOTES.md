# Week 4 — Results, metrics and evaluation (milestone)

*AI-ASSISTED draft notes (Claude Code, 2026-11-30). Meti writes the final report from these.*
Every number below comes from a file in `results/` or `docs/TEST_LOG.csv`, produced by `python scripts/evaluate.py` and `python scripts/build_test_log.py`. The targets were written down and committed **before** the first evaluation run: see `TARGETS.md` and commit `6fab08b`.

## Deliverables and status

| Deliverable | Status | Evidence |
|---|---|---|
| Selected metrics + justification | COMPLETED | `TARGETS.md` → "Metrics and why" |
| Results so far (cross-validated, training set only) | MEASURED | `results/metrics_cv.csv/.json` |
| Tables and graphs | MEASURED | `results/fig_*.png`, `results/metrics_cv.csv` |
| Expected vs actual | TESTED | targets table below; `docs/TEST_LOG.csv` (65/65 PASS) |
| Normal, boundary and exceptional test cases | TESTED | W4-M01–M10 + all earlier weeks |
| Error and failure analysis | COMPLETED | below, `results/error_cases_cv.csv` |
| User-facing explanations | TESTED | `python src/cli.py score ... --model logreg`, W4-M05, W4-M08 |
| Human oversight and correction procedure | COMPLETED | below |
| Privacy, fairness, security, ethics | COMPLETED | below + `docs/ARCHITECTURE.md` |
| Limitations and unverified components | COMPLETED | below |
| Frozen test set result | NOT YET RUN (on purpose) | opened once in Week 5 (D017) |
| Screenshots / demo | TODO(Meti) | list at the bottom |

## Data used this week

- **Pilot v0.3:** 50 businesses, B021–B070, in 7 cities, all labelled by me: 31 good, 12 not, 7 unsure. I dropped B001–B020 because they turned out to be bad data rather than real businesses (D016).
- **Frozen split v1** (seed 42, stratified, tag `tests-frozen-v1`):
  - **30 training rows** (22 good, 8 not): everything this week.
  - **13 test rows** (9 good, 4 not): not opened until Week 5.
  - **7 unsure rows:** in neither.
- **Method:** stratified 5-fold cross-validation, repeated 10 times. Each business is predicted by a model trained without it.
- **Reported:** the mean ± standard deviation over the 10 repeats, plus a bootstrap 95% interval (2000 resamples).

## Measured results (cross-validated, 30 training leads)

From `results/metrics_cv.csv`:

| Model | Balanced acc. | Precision | Recall | F1 | ROC-AUC | Prec@5 | Prec@10 |
|---|---|---|---|---|---|---|---|
| Dummy (always "good") | 0.50 ± 0.00 | 0.73 ± 0.00 | 1.00 ± 0.00 | 0.85 ± 0.00 | 0.50 | 0.73 | 0.73 |
| Rule baseline (v1, ≥ 80) | 0.75 ± 0.00 | 0.85 ± 0.00 | 1.00 ± 0.00 | 0.92 ± 0.00 | 0.79 | 0.80 | 0.80 |
| **Logistic regression** | **0.91 ± 0.09** | **0.96 ± 0.06** | 0.94 ± 0.02 | **0.95 ± 0.03** | **0.94 ± 0.06** | **1.00** | **0.98** |
| Decision tree (depth 3) | 0.88 ± 0.08 | 0.95 ± 0.05 | 0.91 ± 0.05 | 0.93 ± 0.04 | 0.88 ± 0.09 | 0.92 | 0.94 |

The baseline has an SD of 0 because it's fixed rules: it gives the same answer in every fold.

**Confusion matrices** (majority vote over the 10 repeats; rows = my label, columns = prediction), from `results/fig_confusion_cv.png`:

| | Dummy | Baseline | Log. regression | Tree |
|---|---|---|---|---|
| Not a lead → predicted not / good | 0 / 8 | 4 / 4 | 8 / 0 | 8 / 0 |
| Good lead → predicted not / good | 0 / 22 | 0 / 22 | 1 / 21 | 1 / 21 |

**Bootstrap 95% intervals** (on the majority-vote predictions):

| Model | Balanced accuracy | F1 |
|---|---|---|
| Baseline | 0.56–0.93 | 0.82–0.98 |
| Logistic regression | 0.93–1.00 | 0.92–1.00 |

The intervals are wide because there are only 8 "not a lead" rows.

**Operational** (`results/operational.json`, full pipeline including logistic regression):

| Set | Rows | Scored | Rejected | Median ms / lead |
|---|---|---|---|---|
| Pilot (all 50) | 50 | 50 (100%) | 0 | 0.45 |
| Synthetic | 41 | 40 (97.6%) | 1: the planted duplicate | 0.36 |
| Demo | 6 | 5 (83%) | 1: the planted invalid rating | 0.37 |

The rejections are deliberate test rows. The error rate on valid input is 0%.

**Graphs:**
- `fig_metrics_cv.png`: 4 metrics × 4 models
- `fig_confusion_cv.png`
- `fig_roc_cv.png`
- `fig_baseline_score_by_label.png`: the baseline's score for each training lead, split by my label
- `fig_logreg_weights.png`: what the model learned

## Proposed targets vs measured results

Targets are from `TARGETS.md`, committed before the run.

| # | Target (proposed) | Measured | Met? |
|---|---|---|---|
| T1 | LR balanced accuracy ≥ 0.70 | 0.91 ± 0.09 | Yes (on CV) |
| T2 | LR balanced accuracy > baseline | 0.91 vs 0.75. Even mean − 1 SD (0.82) is above the baseline | Yes on CV. Must be confirmed on the frozen test set in Week 5 |
| T3 | LR ROC-AUC ≥ 0.75 and > baseline | 0.94 vs 0.79 | Yes (on CV) |
| T4 | LR precision@5 ≥ 0.80 | 1.00 | Yes (on CV) |
| T5 | LR precision > Dummy's 0.73 | 0.96 | Yes (on CV) |
| T6 | Median < 100 ms per lead including the model | 0.45 ms (max 0.71 ms on the pilot) | Yes |
| T7 | 100% of valid rows scored, 0 crashes on invalid input | 50/50 pilot; invalid input gives messages (W3-C02–C05, W4-M09) | Yes |

**These are cross-validation results on 30 rows, not the final answer.**
- The final comparison is Week 5, on 13 rows no model has seen.
- With 4 "not a lead" rows in that test set, a single mistake moves balanced accuracy by about 0.12. A small difference there will be "inconclusive", not a win.

## Why these metrics (short version; full table in TARGETS.md)

- **Accuracy and F1 alone would be misleading here.** 73% of the training leads are good, so a model that always says "good" gets F1 0.85 without any skill. That's why the Dummy model is in every table.
- **Balanced accuracy** gives a no-skill model 0.50. It's the headline metric.
- **Precision** matters most to me: a wrong "good lead" costs me a visit or a call.
- **Precision@5 and @10** match how I'd use the tool: "show me the best 5".
- **ROC-AUC** measures ranking quality without depending on the threshold.

## Error and failure analysis

From `results/error_cases_cv.csv`.

**Baseline: 4 false alarms. All 4 are things the rules can't see.**

| Lead | My label | Baseline | Why I said no | Why the baseline said yes |
|---|---|---|---|---|
| B050 (bakery, Tetovo) | 0 | 94 | Part of a bakery chain (fails D, fit) | baseline-v1 ignores `is_chain` |
| B060 (car service, Kumanovo) | 0 | 92 | A branded service point of an oil company (fails D) | Ignores `is_chain` |
| B052 (dentist, Gostivar) | 0 | 86 | 11 reviews, newest about a year old (fails A, active; C, can pay) | Ignores review recency, and has no "too few reviews" penalty strong enough |
| B059 (barber, Tetovo) | 0 | 88 | 16 reviews, 3 photos, no review for 11 months (fails C) | Ignores recency; no website = need 95 outweighs everything |

**Logistic regression and the tree: 1 miss each, the same lead.**

| Lead | My label | LR P(good) | Why |
|---|---|---|---|
| B021 (dentist, Tetovo) | 1 | 0.10 | The newest review is **48 months old**, so `recent_review` = 0, which is the model's strongest positive feature. Under rubric check A (active) that would normally be a "not a lead". My note only says "no website, weak online presence". **TODO(Meti):** re-check B021. Either it's a deliberate judgement call (then say why in the note), or a labelling slip. Don't change the label just because the model disagrees. |

**Failure modes I expect, and how I'd notice them:**
- **Businesses with a website.** Only 4 training rows have one, and all 4 are labelled "not a lead". The model has learned "website ⇒ not a lead" and can't judge site quality: the five site-check features have weight 0 (`fig_logreg_weights.png`). A business with a terrible website (a thin one-page site, a broken domain) is likely to be under-scored. **This is the biggest current weakness.**
- **Activity judged by one number:** the model leans heavily on "a review in the last 3 months". A business that's busy but rarely reviewed looks inactive (see B021).
- **The negative weight on "slow site"** is an artifact of a single row (B022, PageSpeed 32, labelled no because the site is modern otherwise). It isn't a real pattern.

## User-facing explanations

`python src/cli.py score ... --model logreg` prints:
- the baseline's reasons, and
- the model's verdict and probability, with the 3 features that pushed it most, in plain words.

Example (a bakery chain with 300 reviews and no website):
```
Lead single: HIGH priority (opportunity 95/100)
  ...
  ML model (logreg): NOT A LEAD, P(good lead) = 0.17
    - part of a chain: yes -> lowers the score
    - has a website: no -> raises the score
    - number of photos: 50+ -> raises the score
```
How the reasons are computed: each feature's contribution = model weight × how far this business is from the average training business. The biggest 3 by size are shown. Code: `src/model.py → explain()`.

## Human oversight and correction procedure

1. **The tool only ranks.** It never contacts anyone and holds no contact data.
2. **Before contacting any business, I open the listing and the website myself** (the "Next step" line in every result) and confirm the rubric checks A–D.
3. **If I disagree with the tool**, I label the business in the labelling app with a note. Disagreements are exactly the error cases above.
4. **Corrected labels go into the next data version** (pilot v0.4). Then:
   - The frozen test set v1 never changes. A new test set would be v2, with its own tag.
   - The models are retrained with `python scripts/evaluate.py`, and every run is appended to `results/model_log.jsonl`.
5. **When the baseline and the model disagree strongly** (like B050: 95 vs 0.17), I check that business first. These are the most informative cases.

## Privacy, fairness, security, ethics

- **Privacy:**
  - Names, Maps links and websites are only in `data/private/` (git-ignored). B051–B070's identities were moved there from the file they came in.
  - The scorer refuses identifying fields (D014).
  - Results contain IDs, city, category and my notes only.
  - TODO(Meti): a few label notes mention public chain or brand names. That's not personal data, but you may want to shorten them.
- **Fairness / representativeness:**
  - 7 cities, but uneven: 30 training rows, of which Tetovo 7, Gostivar 7, Skopje 1.
  - Baseline errors: Tetovo 2, Gostivar 1, Kumanovo 1. Logistic regression errors: Tetovo 1.
  - Far too few rows to claim the model works equally well across cities or categories. Hotels (1) and barbers (1) are barely represented.
  - The baseline's category list favours some trades (D012). The model learned a small *negative* weight for "category that buys websites", probably noise from 30 rows.
- **Security:** no network access, no secrets, local files only. The labelling page binds to 127.0.0.1 (see ARCHITECTURE).
- **Ethics:** the output is a suggestion for one freelancer's own manual outreach. It isn't for bulk messaging or for judging businesses. A low score says nothing about the business's quality.

## Limitations and unverified components

- **Everything above is cross-validation on 30 rows.** The frozen test result (Week 5) is UNVERIFIED until it's run.
- **The labels and features come from the same person** (me), at the same time. My label may have influenced how I filled in the features. One person's judgement, no second labeller.
- **The rubric overlaps the features.** The rubric (active, website gap, can pay, fit) looks at the same things the features measure (recency, website, reviews, chain). High scores partly mean "the model re-learned my rubric". That *is* the task, but it isn't evidence that it finds clients who will actually buy.
- **Website quality isn't learnable yet** (see failure modes). More businesses with real websites need labelling.
- **7 unsure = 14%**, above the rubric's 10% limit. They're excluded from training and testing.
- **No thresholds were tuned** (D018). The costs of a false alarm vs a missed lead (c_FP / c_FN) aren't set yet: TODO(Meti), optional.
- **No real-world outcome yet** (did the business actually buy?). That's the true target, and it's out of scope for the course.

## How to reproduce

```bash
source .venv/bin/activate
python scripts/freeze_split.py      # already done; refuses to run again (frozen)
python scripts/evaluate.py          # ~30 s: metrics, figures, models, model_log.jsonl
python scripts/build_test_log.py    # docs/TEST_LOG.csv / .xlsx
python src/cli.py score --category bakery --city Tetovo --rating 4.7 --reviews 300 \
       --photos 50+ --hours yes --website none --chain --months 1 --model logreg
```

## Screenshots to take (TODO(Meti))

1. `python scripts/evaluate.py`: the printed results table
2. `results/fig_metrics_cv.png` and `results/fig_confusion_cv.png`
3. `results/fig_logreg_weights.png`, to explain what the model learned
4. The CLI chain example above with `--model logreg` (baseline 95 vs model 0.17)
5. `docs/TEST_LOG.xlsx` filtered to W4 rows
