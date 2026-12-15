# Week 6 — Defects found in the final retest, corrections and retesting

*AI-ASSISTED (Claude Code, 15.12.2026). Every "before" and "after" is real command output saved in `results/final/defects/`.*

## How the retest was done
1. **Before corrections:** fresh `git clone` of GitHub commit `6920a66` into an empty folder, new virtual environment, `pip install -r requirements.txt`. Then every command in the README was run in order, plus 8 deliberately bad inputs.
2. **Corrections:** each defect was fixed and got its own regression test (W6-F01 to W6-F05), all in commit `e1dce6a`.
3. **Retest after corrections:** `bash scripts/final_retest.sh https://github.com/Meti27/lead-scorer.git` repeats step 1 automatically from GitHub on the fixed commit.
   - Result: 20 of 20 steps gave the expected exit code.
   - 121 automated tests passed.
   - Log: `results/final/clean_retest_e1dce6a.txt`.
   - Test log: 80/80 cases PASS (`docs/TEST_LOG.csv`).

## Defect log

| ID | Found by | Defect (before) | Correction | Retest (after) | Evidence |
|---|---|---|---|---|---|
| DF-01 | Running the README example with `--model logreg` | The review date was left out (unknown). The model's explanation said "a review in the last 3 months: no" and the verdict was NOT A LEAD, P = 0.34. With the date given (1 month) it is GOOD LEAD, P = 0.88. None of the 63 training and test businesses had an unknown date, so the model has never seen one. | Model **unchanged** (it is the model tested in Week 5). The explanation now says "unknown (counted as no)". A warning asks for `--months`. The README example now gives `--months 1`. | W6-F01, W6-F06 PASS | `DF1_before.txt`, `DF1_after.txt` |
| DF-02 | Reading the clean install | `scripts/experiment.py` imports `scipy`, but `requirements.txt` didn't list it. It only worked because scikit-learn happens to install it. | Pinned `scipy==1.18.1` (the version that was installed and tested). | W6-F02 PASS (checks every import against `requirements.txt`) | `DF2_before.txt`, `DF2_after.txt` |
| DF-03 | `git status` after the clean run | The committed `results/baseline_pilot.*` were still from Week 2. They listed the 20 dropped rows B001–B020, plus 30 "problem" rows that have since been completed. | Re-ran `scripts/run_baseline.py data/raw/pilot.csv --name pilot`: 70/70 scored (B021–B090), 0 problems. | W6-F03 PASS | `DF3_before.txt`, `DF3_after.txt` |
| DF-04 | Bad-input probe | A CSV without the feature columns was reported as "Scored 0/1, rejected 1" with **exit code 0**. The errors blamed the values instead of the missing columns. | `validate.missing_columns()` checks the header first. The batch now stops with exit code 1 and names the missing columns. | W6-F04 PASS | `DF4_before.txt`, `DF4_after.txt` |
| DF-05 | Bad-input probe | A star rating with 0 reviews was accepted and scored. Maps never shows a rating without reviews, so this is a typing mistake. | New validation rule. No row in any of the 5 datasets is affected (W6-F05 checks this), so no earlier result changes. | W6-F05 PASS | `DF5_before.txt`, `DF5_after.txt` |

## Not defects, but checked
- **Same results on rerun:**
  - The synthetic data regenerates byte-identically (seed 42).
  - The cross-validation metrics file `results/metrics_cv.csv` regenerates identically.
  - Only timestamps and millisecond timings differ between runs.
- **Frozen test set:** `scripts/experiment.py` correctly refuses to open the test set again (exit 1).
- **Bad input never crashes:** 12 invalid inputs (out-of-range numbers, text instead of numbers, unknown category or photo band, rating with 0 reviews, a missing required option, a missing, empty or binary file, missing columns) gave **0 crashes**. Each gave a clear message, exit code 2 for invalid input or 1 for a file problem (`results/final/invalid_input_probe.csv`).

## Known and not fixed (limitations, not hidden)
- **No "site is broken" feature:** B069 was right partly by luck. Adding it would change the model tested in Week 5 (D021).
- **Unknown review date:** the model still counts it as "no recent review" (DF-01 only makes this visible). The real fix is retraining with unknown dates in the data, which needs new labelled businesses.
