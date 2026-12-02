# Week 4 — Proposed targets (written BEFORE any model was trained or evaluated)

*Note 02.12.2026: training set v2 (50 rows, 62% good) was added after run 1 (D020). The targets below were NOT changed.*

*Committed on 30.11.2026, before `scripts/evaluate.py` was first run. The Git history shows the order. These are **targets, not results**. Measured results are in `REPORT_NOTES.md` and `results/`.*

## Data these targets apply to
- **Training set:** `data/train/train_v1.csv`, 30 rows (22 good leads, 8 not). Evaluated with cross-validation:
  - Stratified 5-fold, repeated 10 times, seed 42.
  - Each business is scored by a model that never saw it.
- **Frozen test set:** `data/frozen_test/test_v1.csv`, 13 rows. It is **not used in Week 4**; it's opened once in Week 5.
- **Base rate:** 73% of the training leads are good (22 of 30). So a model that always says "good lead" already gets precision 0.73, recall 1.0 and F1 ≈ 0.85. Accuracy and F1 alone can't show skill here, which is why the Dummy model is in the comparison.

## Metrics and why

| Metric | Why it fits this task |
|---|---|
| Precision (good lead) | Every false "good lead" costs me a visit or a call. This is the cost I feel most. |
| Recall (good lead) | Missed good leads are lost sales, but there are always more businesses to look at, so this matters less than precision. |
| F1 | Standard summary of precision and recall, reported because the course asks for it. Misleading here, because of the 73% base rate (see above). |
| Balanced accuracy | The mean of the recall for good and for bad leads. A model that always says "good" gets 0.5, so it exposes no-skill models. |
| Confusion matrix | Shows exactly which mistakes happen. |
| ROC-AUC | How well the score *ranks* good leads above bad ones, independent of the threshold. Always-the-same-answer = 0.5. |
| Precision@5 / @10 | How I'll actually use it: "give me the 5 (or 10) best leads". The share of those that are really good. |
| Response time per lead | It's interactive. A slow tool won't get used. |
| % successfully scored, error rate | How many valid inputs get a score, and how many inputs are rejected. |

## Proposed targets

| # | Target | Compared with |
|---|---|---|
| T1 | Logistic regression balanced accuracy ≥ 0.70 | Dummy = 0.50 |
| T2 | Logistic regression balanced accuracy **higher than the rule baseline** | baseline-v1 at threshold 80 |
| T3 | Logistic regression ROC-AUC ≥ 0.75 and higher than the baseline's | baseline-v1 opportunity score |
| T4 | Precision@5 ≥ 0.80 for logistic regression (≥ 4 of the top 5 are real good leads) | base rate 0.73 |
| T5 | Precision (good lead) higher than the Dummy's 0.73 | Dummy |
| T6 | Median response time < 100 ms per lead, including the model | — |
| T7 | 100% of valid rows scored; 0 crashes on invalid input | — |

## Honest expectations
- **With only 30 training rows, the numbers will move a lot between folds.** I report mean ± standard deviation over the 10 repeats, plus a bootstrap 95% interval for F1. A difference smaller than that spread is "no clear difference", not a win.
- **The baseline may well do this well.** My rubric (active, website gap, can pay, fit) overlaps with what the rule baseline measures. If the ML model doesn't beat it, I'll say so.
