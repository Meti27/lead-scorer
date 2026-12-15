# Week 5 — Controlled experiment (results)

*AI-ASSISTED draft notes (Claude Code, 15.12.2026). Every number comes from `results/experiment/`, produced by the one run of `scripts/experiment.py` on 15.12.2026. The plan was committed before the run (`HYPOTHESIS.md`, commit 4effac4); the code before the run (da040cd); the results right after (7af0d6a).*

## Deliverables and status

| Deliverable | Status | Evidence |
|---|---|---|
| Experimental question, hypothesis, decision rule (before the run) | COMPLETED | `docs/weekly/week5/HYPOTHESIS.md` (4effac4) |
| Experiment script (runs once, checks hashes + committed plan) | TESTED (W5-E01–E07) | `scripts/experiment.py` |
| Raw results | COMPLETED | `results/experiment/test_predictions.csv` |
| Comparison table | COMPLETED | `results/experiment/comparison.csv` / `.json` / `comparison_table.xlsx` |
| Error / failure cases | COMPLETED | `results/experiment/error_cases_test.csv` + below |
| Model log | COMPLETED | `results/model_log.jsonl` (line 3 = this run), `results/experiment/run_config.json` |
| Verdict by the pre-set rule | COMPLETED | `results/experiment/verdict.json` |
| Test log | TESTED (73/73 cases PASS, 114 tests) | `docs/TEST_LOG.csv` / `.xlsx` |

## Experimental question
Does a model trained on my own labels (logistic regression) pick good website leads better than the rule scorer I already use (baseline-v1), on businesses neither of them has seen?

## Hypothesis (fixed before the run)
- **H1:** logistic regression has a higher balanced accuracy than the baseline on the frozen test set, and its precision@5 is not lower.
- **H0:** no difference.

## Experimental dataset
- **Training:** `data/train/train_v2.csv`, 50 businesses (31 good, 19 not), sha256 `ce9fe34f…`.
- **Test:** `data/frozen_test/test_v1.csv`, 13 businesses (9 good, 4 not), sha256 `15a4d934…`, frozen 30.11.2026 and opened only in this run.
- Contents: ID, city, category and public listing/website facts, plus my label and note. No names, phone numbers or links.
- Every method is scored on exactly the same 13 businesses with the same metrics.

## Methods and configuration
| Method | What it is | Configuration |
|---|---|---|
| Dummy | no-skill floor | always the most common training label ("good") |
| Rule baseline (non-AI) | baseline-v1, my existing outreach scorer | opportunity = round(0.55 × strength + 0.45 × digital need); good if ≥ 80 |
| Logistic regression (AI) | supervised classifier trained on my labels | StandardScaler + LogisticRegression(C=1.0, class_weight="balanced", max_iter=1000); 15 features; good if P ≥ 0.5 |
| Decision tree | second ML model | DecisionTreeClassifier(max_depth=3, class_weight="balanced", random_state=42); good if P ≥ 0.5 |

- Seed 42; bootstrap 2000 resamples.
- No generative AI, so **no prompt**: the model log replaces the prompt log.
- Nothing was tuned on the test set.

## Results (raw → `test_predictions.csv`; table → `comparison.csv`)

| Method | Bal. acc. (95% CI) | Precision | Recall | F1 | Accuracy | ROC-AUC | P@5 | Correct | False alarms | Missed leads |
|---|---|---|---|---|---|---|---|---|---|---|
| Dummy | 0.50 (0.50–0.50) | 0.69 | 1.00 | 0.82 | 0.69 | 0.50 | 0.69 | 9/13 | 4 | 0 |
| **Rule baseline** | **0.89 (0.75–1.00)** | 1.00 | 0.78 | 0.88 | 0.85 | 0.94 | 1.00 | 11/13 | 0 | 2 |
| **Logistic regression** | **1.00 (1.00–1.00)** | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 13/13 | 0 | 0 |
| Decision tree | 1.00 (1.00–1.00) | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 13/13 | 0 | 0 |

**Objective comparison, logistic regression vs baseline:**
- **Difference in balanced accuracy:** +0.11, with a paired bootstrap 95% interval of **0.00 to +0.25**.
- **Business by business:** logistic regression is right on 2 businesses where the baseline is wrong, and wrong on 0 where the baseline is right. The exact McNemar test gives p = 0.5. With only 2 disagreements, no result could be significant.
- **What a perfect score means here:** 13 out of 13 correct is compatible with a true accuracy as low as 0.75 (exact 95% lower bound).

**Compared with Week 4 (cross-validation on the training set):**
- Logistic regression: 0.87 → 1.00 on the test set.
- Baseline: 0.75 → 0.89.
- Both did better on the test set. The test set is easier than the training set (see the limitations).

## Decision (the rule from HYPOTHESIS.md, applied by the script)
| Check | Result |
|---|---|
| Balanced accuracy LR > baseline | yes (1.00 vs 0.89) |
| Precision@5 LR ≥ baseline | yes (1.00 vs 1.00) |
| 95% interval of the difference above 0 | **no** (lower end 0.00) |

→ **"Promising but not proven" (inconclusive).** The AI is better on every metric and is never worse on any business. But the test set is too small to rule out that the gap is luck.

**Practical decision (proposed, Meti to confirm):**
- Use logistic regression as the main ranking in my outreach tool, with the rule score shown next to it. Week 4 (10 × 5-fold cross-validation) and Week 5 point the same way, and the gain comes from a known, explainable weakness of the rules: they miss good leads that already have a weak website.
- Don't claim it is proven. Collect a new set of businesses and test again (test set v2).

## Error analysis (`error_cases_test.csv`)
**Rule baseline: 2 missed leads, both good leads that already have a website:**
- **B029** (car service, thin one-page site, no booking, very active, 177 reviews): rule score 71, model 0.90.
- **B069** (salon, its own domain shows a hosting error page): rule score 74, model 0.81.
- **Why:** the rules give a business with any website a "digital need" of at most 75, so the total rarely reaches 80. This is the same weakness as in Week 4, where the baseline missed 9 of 9 good website leads.
- **No false alarms:** the two chain hotels scored only 55 and 59 because their modern sites give a low digital need. The rules never actually check "chain".

**Logistic regression and the tree: no errors on the test set.**
- The two disagreements with the baseline are both website leads.
- The model's own reasons for B029: no menu or booking (raises the score), has a website (lowers it), a recent review (raises it).

## AI failure cases
There are none on the test set, which is itself a limitation (13 businesses). What is known:
1. **Right partly by luck, B069 (broken domain).** The model has no "site is broken" feature. It scored B069 as good mainly because "no menu/booking" was recorded, which is true only because the site doesn't load. A broken site where a menu had been recorded would probably be missed.
2. **Known failures from Week 4 (out-of-fold, training set) that the test set didn't contain:**
   - Websites that don't load at all (B075, B080).
   - A thin template that passes every technical check (B078).
   - A real lead whose newest review is 4 years old (B021, D019).
3. **Closest calls on the test set:**
   - **B036** (a hotel that isn't a chain, with a modern booking site) got the highest score of the 4 bad leads, 0.23.
   - **B044** (inactive, 7 reviews) got 0.20.
   - Both are still clearly below 0.5.

## Experimental limitations
- **Small test set:** 13 businesses, only 4 bad leads. One mistake moves balanced accuracy by about 0.12, and 2 disagreements can never be significant.
- **An easy test set:**
  - 7 of the 9 good leads have no website, which the rules already handle well.
  - 3 of the 4 bad leads are hotels in one city (2 of them in one chain).
  - The hard cases (broken or thin sites, inactive businesses with old reviews) are nearly absent.
- **One person:** I collected the features and made the labels, using a rubric that looks at the same things as the features. Part of what the model learns is my rubric.
- **Missing feature:** there is no "site is broken" feature (D021). Website checks are entered by hand.
- **How the data was collected:** the 20 extra website businesses went into training only, and they were collected differently from the test businesses.
- **Narrow data:** one region (North Macedonia), collected in November–December 2026.
- **No real outcome:** we don't know which leads actually bought a website. The label is my judgement.

## How to reproduce
```bash
python scripts/experiment.py            # refuses: the test set was already opened (RUN_ONCE.json)
python scripts/experiment.py --redraw   # charts from the saved results, test set not re-read
pytest -q                               # 114 passed; W5-E07 checks the saved run
```
