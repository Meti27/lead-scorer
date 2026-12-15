# Defense notes: how the code works and where to change things

*AI-ASSISTED (Claude Code, 15.12.2026). Line numbers are for commit `e1dce6a` and later. Check them with `grep -n` before the defense, because they move when code is added. Practise every recipe below once **without AI**.*

## The whole flow in one sentence
`cli.py` reads the input. `pipeline.score_lead()` cleans it, checks it with `validate.py`, scores it with the rules (`outreach_scoring.py`), and optionally asks the ML model (`features.py`, then `model.py`). It returns the score, the reasons, warnings and "check it yourself".

## Modules

| File | What it does | Key functions |
|---|---|---|
| `src/validate.py` | What a valid row is. Returns plain-English errors, never crashes. | `row_errors()` (one row), `missing_columns()` (CSV header), `duplicate_ids()`, `validate_rows()` |
| `src/outreach_scoring.py` | **Non-AI baseline** (baseline-v1). Strength from rating, reviews, category fit and completeness; need from website checks; opportunity = 0.55·strength + 0.45·need. | `calculate_business_strength()`, `calculate_digital_need()`, `calculate_opportunity()` |
| `src/features.py` | One row → 15 numbers for the ML model. Never reads the label. | `to_features()`, `feature_vector()`, `FEATURE_NAMES` |
| `src/model.py` | The 4 methods compared (dummy, baseline as classifier, logistic regression, tree), training, probabilities, explanations, save/load. | `make_models()`, `fit()`, `probability()`, `predict()`, `explain()` |
| `src/pipeline.py` | One business end to end. Refuses private fields (names, links). | `clean_input()`, `score_lead()`, `_warnings()` |
| `src/cli.py` | The prototype: `score`, `batch`, `demo`. Exit codes: 0 scored, 1 file problem, 2 invalid input. | `build_parser()`, `print_result()`, `run_batch()` |
| `src/check_data.py` | Checks a whole dataset file and prints a summary. | `main()` |
| `scripts/evaluate.py` | Week 4: 5-fold cross-validation ×10 on the training set only. Saves the models to `results/models/`. | `cross_validate()`, `bootstrap_ci()` |
| `scripts/experiment.py` | Week 5: the one run on the frozen test set. Checks the hashes and that the plan is committed, then locks. | `run()`, `paired_difference()`, `mcnemar()`, `verdict()` |
| `scripts/final_kpis.py` | Week 6: the KPI table from the result files, plus 12 invalid inputs (crash count). | `crash_probe()`, `main()` |
| `scripts/final_retest.sh` | Week 6: fresh clone, new venv, every README command, and a log. | `step` |

## Where to change things

| To change… | Edit | Then run |
|---|---|---|
| Priority bands (high ≥ 80, medium ≥ 65) | `src/outreach_scoring.py:151` and `:153` | `pytest` (W2 manual-calculation tests will fail on purpose: update `data/synthetic/manual_cases_expected.csv` and `docs/weekly/week2/MANUAL_CALC.md`) |
| Strength/need weights (0.55 / 0.45) | `src/outreach_scoring.py:150` | same as above |
| Rating points (4.8 / 4.5 / 4.2) | `src/outreach_scoring.py:71`–`81` | same |
| Review-count points | `src/outreach_scoring.py:84`–`98` | same |
| Category fit (30 vs 10 points) and which categories are "high fit" | `src/outreach_scoring.py:104`, `:107`; list at `:34` (also used by the ML feature `high_fit_category`) | same + `python scripts/evaluate.py` |
| Digital need: no website 95, social only 85, website base 25 + checks | `src/outreach_scoring.py:125`, `:126`, `:128`–`142` | same |
| Baseline-as-classifier cut-off (80) | `src/model.py:27` `BASELINE_THRESHOLD` | `python scripts/evaluate.py` |
| ML decision threshold (0.5) | `src/pipeline.py:94` (CLI) and `src/model.py:102` `predict(threshold=0.5)` | `pytest` |
| Logistic regression C, or the tree depth | `src/model.py:73`, `:74` in `make_models()` | `python scripts/evaluate.py` (retrains and saves `results/models/`) |
| Random seed | `src/model.py:26` `SEED` | `python scripts/evaluate.py` |
| Cross-validation folds/repeats | `scripts/evaluate.py:49` | `python scripts/evaluate.py` |
| "Recent review" (≤ 3 months) | `src/features.py:68` | `python scripts/evaluate.py` |
| "Slow site" (PageSpeed < 50) | `src/features.py:77` (and baseline `src/outreach_scoring.py:138`) | `python scripts/evaluate.py` |
| "Outdated site" (footer 3+ years old) | `src/features.py:19` | `python scripts/evaluate.py` |
| Number of reasons the model shows (3) | `src/model.py:108` `top=3` | `python src/cli.py score … --model logreg` |
| Allowed categories | `src/validate.py:17` | `pytest` |
| Columns a CSV must have | `src/validate.py:27` | `pytest tests/test_week6_final.py` |
| Fields refused for privacy | `src/pipeline.py:23` | `pytest tests/test_week3_prototype.py` (W3-P03) |
| The "check it yourself" sentence | `src/pipeline.py:30` | — |
| Warnings (unknown recency, unchecked site…) | `src/pipeline.py:109` `_warnings()` | — |

**Never** rerun `scripts/experiment.py` after a change. The frozen test set was used once. Any change after that is checked with cross-validation (`scripts/evaluate.py`) only. Say this out loud if asked to "re-test on the test set".

## Likely live-modification requests (step by step)
1. **"Make high priority start at 85."** Change `>= 80` to `>= 85` at `outreach_scoring.py:151`. Run `python src/cli.py demo`: fewer HIGH rows. `pytest` shows which manual calculations changed.
2. **"Give rating more weight than website need."** Change `0.55`/`0.45` at `outreach_scoring.py:150` (they must add up to 1). Demo again.
3. **"Add a new category, e.g. `pharmacy`."** Add it to `CATEGORIES` at `validate.py:17`. If it is a good fit, also add it to `HIGH_FIT_CATEGORIES` at `outreach_scoring.py:34`. Then `python src/cli.py score --category pharmacy …`.
4. **"Make the model stricter: only say good lead above 0.7."** Change `0.5` at `pipeline.py:94`. Score the demo cafe: P = 0.88 is still GOOD LEAD; a lead at 0.6 is not.
5. **"Use a deeper tree."** `max_depth=3` → `5` at `model.py:74`. Run `python scripts/evaluate.py` and compare the tree row in `results/metrics_cv.csv`.
6. **"Stronger regularisation."** `C=1.0` → `C=0.1` at `model.py:73`. Run `python scripts/evaluate.py`. Coefficients shrink (`results/logreg_coefficients.csv`).
7. **"Show 5 reasons instead of 3."** `top: int = 3` → `5` at `model.py:108`.
8. **"Recent review = last 6 months."** `months <= 3` → `<= 6` at `features.py:68`. Run `python scripts/evaluate.py`.
9. **"Reject businesses with more than 10 000 reviews."** In `row_errors()` (`validate.py`), after the review-count check, add `if reviews_ok and int(get("review_count")) > 10000: errors.append("review_count too large")`. Try it with `score --reviews 20000`.
10. **"Add a new feature, e.g. has_photos_50_plus."** Add the name to `FEATURE_NAMES` (`features.py:21`) and the value in `to_features()` (`features.py:51`). Run `python scripts/evaluate.py`. (`pytest` checks there are as many names as values.)
11. **"Print the score as JSON."** It's already there: add `--json` to `score`.
12. **"Make the CLI refuse a website URL."** It already does: `pipeline.py:23` `PRIVATE_FIELDS`, test W3-P03.

## Questions to expect, with short answers
- **Why logistic regression?** 50 training rows: a simple model with one weight per feature that I can explain. The tree is the comparison.
- **Why balanced accuracy?** 62% of the training leads are good. "Always good" already gets high accuracy and F1. Balanced accuracy gives that 0.5.
- **Is the AI better?** On 13 frozen test businesses: 13/13 vs the rules' 11/13. But the 95% interval of the difference touches 0, so by my rule (written down first) it is promising, not proven.
- **What does the model get wrong?** Sites that don't load, thin template sites, and old reviews (Week 4 cross-validation). There's no "site is broken" feature.
- **Privacy?** Only public business features and IDs in Git. Names and links stay in `data/private/` (git-ignored). The CLI refuses names and URLs.
