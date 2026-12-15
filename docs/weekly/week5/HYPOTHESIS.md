# Week 5 — Experiment plan (written BEFORE the frozen test set is opened)

*Committed on 15.12.2026, before `scripts/experiment.py` was run. Git shows the order. Nothing in this file may be changed after the run. Set by Claude Code under Meti's instruction to do Week 5, using the defaults Meti was shown on 09.12.2026 (no new feature, this hypothesis, this decision rule).*

## Experimental question
Does a model trained on my own labels (logistic regression) pick good website leads better than the rule scorer I already use (baseline-v1), on businesses that neither of them has seen?

## Hypothesis
- **H1:** on the frozen test set, logistic regression has a **higher balanced accuracy** than the rule baseline, and its **precision@5 is not lower**.
- **H0:** no difference: logistic regression is not better than the rules on unseen businesses.
- **What I expect (from Week 4 cross-validation):** logistic regression 0.87 vs baseline 0.75. With only 13 test rows (4 of them bad leads), the real gap can come out much larger or smaller.

## Experimental dataset
- **Training:** `data/train/train_v2.csv`, 50 rows (31 good, 19 not), sha256 `ce9fe34f…`.
- **Test:** `data/frozen_test/test_v1.csv`, 13 rows (9 good, 4 not), sha256 `15a4d934…`. Frozen on 30.11.2026 (tag `tests-frozen-v1`), never opened by any model.
- Every method is scored on exactly these 13 rows, with the same metrics and the thresholds fixed in Week 4.

## Methods and configuration (fixed, nothing tuned on the test set)
| Method | Configuration |
|---|---|
| Dummy | always predicts the most common training label ("good") |
| Rule baseline (non-AI) | baseline-v1 (`src/outreach_scoring.py`), good lead if opportunity ≥ 80 (D018) |
| Logistic regression (AI) | StandardScaler + LogisticRegression(C=1.0, class_weight="balanced", max_iter=1000), 15 features (D015), good if P ≥ 0.5 |
| Decision tree | DecisionTreeClassifier(max_depth=3, class_weight="balanced", random_state=42), good if P ≥ 0.5 |

- All ML models are trained once on all 50 training rows (seed 42), then predict the 13 test rows once.
- **No "site is broken" feature is added** (decided 15.12.2026, D021): adding one now would change the model reported in Week 4, and it is listed as a limitation instead.
- No generative AI is used, so there is no prompt. The model log is `results/model_log.jsonl`.

## Metrics (same as Week 4)
Balanced accuracy (primary), precision, recall, F1, accuracy, ROC-AUC, precision@5, confusion matrix. Uncertainty: a bootstrap 95% interval (2000 resamples of the 13 rows, seed 42) for each model and for the **difference** logistic regression − baseline. Also reported: which businesses one method gets right and the other wrong (exact McNemar test).

## Decision rule: does the AI provide measurable value?
Computed by the script, exactly as written here:
1. **Measurable value:** balanced accuracy LR > baseline, **and** precision@5 LR ≥ baseline, **and** the 95% interval of the difference (LR − baseline) is above 0.
2. **Promising but not proven (inconclusive):** the first two conditions hold, but the interval includes 0.
3. **No measurable value:** balanced accuracy LR ≤ baseline, or precision@5 LR < baseline.

## Rules for the run
- `scripts/experiment.py` checks both file hashes against `MANIFEST.json` and refuses to run if this file is not committed.
- It runs **once**: it writes `results/experiment/RUN_ONCE.json` and refuses to run again. No model, feature, threshold or label changes after the test set is opened; any later idea is reported as future work.
- Every failure is reported, including ones that make the AI look bad.
