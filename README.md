# Local Business Website-Lead Scorer

ECS-609 Introduction to Artificial Intelligence · Muhamed Iseni (131939) · SEEU Tetovo

Ranks local businesses by how likely they are to be a good client for a new website, and explains why. It's built for my own freelance outreach. It never sends email, writes messages or contacts anyone.

- **Non-AI baseline:** the explainable rule scorer from my outreach system (`src/outreach_scoring.py`): opportunity = 0.55 × business strength + 0.45 × digital need.
- **AI component (planned, Week 4–5):** logistic regression, with a decision tree for comparison, trained on my own labels (rubric `rubric-v1`) and compared with the baseline on a frozen test set.

## Current status (2026-11-30)

| | Status |
|---|---|
| Data model, synthetic data, validation, baseline (Week 2) | TESTED |
| Prototype: pipeline + CLI, architecture (Week 3) | TESTED |
| Tests | 104 pass, 66/66 logged cases PASS |
| Real pilot data | 70 businesses (B021–B090, 11 cities), **all labelled**; frozen test 13 rows; training v2 50 rows |
| ML model + evaluation (Week 4) | Cross-validated on the training set (v2): logistic regression balanced accuracy 0.87 vs rule baseline 0.75 (`results/metrics_cv.csv`). Frozen test: NOT YET RUN (Week 5) |

Full deliverable tracking: [docs/STATUS.md](docs/STATUS.md).

## Setup (once)

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```
Tested with Python 3.14. The commands below use `python`; with the venv not activated, use `.venv/bin/python`.

## Score a lead (the prototype)

```bash
# One business, typed in (no names or links accepted, on purpose)
python src/cli.py score --category cafe --city Tetovo --rating 4.7 --reviews 38 \
       --photos 11-50 --hours yes --website none
#   website: none / social / yes   (with yes, add --https --mobile --pagespeed --footer-year --menu)
#   add --json for the full result, including the 15 model features

# A whole CSV in the pilot format -> results/cli_<name>.csv + .summary.json
python src/cli.py batch data/raw/pilot.csv

# The demo set (5 valid businesses + 1 broken row)
python src/cli.py demo

# Add the ML model's verdict and reasons (after scripts/evaluate.py has run)
python src/cli.py score ... --model logreg
```

## Evaluate the models (Week 4)

```bash
python scripts/extend_train.py --version v3   # add newly labelled rows to training (never to the test set)
python scripts/evaluate.py   # cross-validation on the current training version only; writes results/metrics_cv.*, fig_*.png, models/
```
The frozen test set (`data/frozen_test/`, tag `tests-frozen-v1`) was opened once, in Week 5:
```bash
python scripts/experiment.py            # already run on 15.12.2026; now refuses (results/experiment/RUN_ONCE.json)
python scripts/experiment.py --redraw   # redraw the Week 5 charts from the saved results
```
Plan and decision rule: [docs/weekly/week5/HYPOTHESIS.md](docs/weekly/week5/HYPOTHESIS.md); results: [docs/weekly/week5/REPORT_NOTES.md](docs/weekly/week5/REPORT_NOTES.md).
Exit codes: 0 = scored, 1 = file problem, 2 = invalid input. How it fits together: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Run it

```bash
# 1. Synthetic data (seed 42, reproducible)
python scripts/generate_synthetic.py

# 2. Rule baseline on synthetic data, checked against the hand calculations
python scripts/run_baseline.py data/synthetic/synthetic_leads.csv --name synthetic \
    --expected data/synthetic/manual_cases_expected.csv

# 3. Rule baseline on the real pilot (rows that fail validation are listed, not scored)
python scripts/run_baseline.py data/raw/pilot.csv --name pilot

# 4. SQLite database (data/leads.db, regenerable, git-ignored)
python scripts/build_db.py
sqlite3 data/leads.db ".tables"

# 5. Validate a dataset
python src/check_data.py data/raw/pilot.csv                          # labels required
python src/check_data.py data/synthetic/synthetic_leads.csv --unlabelled
```

## Label the pilot (and fill missing features)

**Easiest: the web page**
```bash
python scripts/label_app.py        # opens http://127.0.0.1:8765 (only on your computer)
```
Buttons for Good lead / Not a lead / Unsure (keys 1 / 0 / U, arrow keys to move), dropdowns for the features, an "Open in Google Maps" button, or "Search Maps" plus a find-and-save box for businesses whose name you don't have yet. Every change is saved straight to `data/raw/pilot.csv`; names and links you add are saved only in `data/private/id_map_found.csv`.

**Terminal version**
```bash
python scripts/label_helper.py                  # every unlabelled row, one business at a time
python scripts/label_helper.py --features-only  # only fill empty features
python scripts/label_helper.py --id B023        # one row (also to relabel)
```
For each business it opens the Maps link from `data/private/`, asks for any empty feature first, then for the label (1 / 0 / u + note), and saves after every business. It never shows the baseline score, so the labels stay independent of it.

## Tests

```bash
.venv/bin/pytest -v                      # all tests
.venv/bin/python scripts/build_test_log.py   # run the tests and write docs/TEST_LOG.csv/.xlsx from the result
```

## Where each number comes from

| Number | Script | File |
|---|---|---|
| Baseline scores and priorities (synthetic) | `scripts/run_baseline.py` | `results/baseline_synthetic.csv` |
| Manual calculation check (6/6) | `scripts/run_baseline.py --expected …` | `results/manual_calc_check.csv` |
| Baseline scores (pilot) + rejected rows | `scripts/run_baseline.py` | `results/baseline_pilot.csv`, `results/baseline_pilot_problems.csv` |
| CLI batch results, success rate, ms per lead | `src/cli.py batch` / `demo` | `results/cli_*.csv`, `results/cli_*.summary.json` |
| Model metrics (CV), confusion matrices, charts | `scripts/evaluate.py` | `results/metrics_cv.csv/.json`, `results/fig_*.png` |
| Response time + success rate with the model | `scripts/evaluate.py` | `results/operational.json` |
| Error cases | `scripts/evaluate.py` | `results/error_cases_cv.csv` |
| Train/test split | `scripts/freeze_split.py` | `data/frozen_test/MANIFEST.json` |
| Week 5 test-set comparison, raw results, error cases, verdict | `scripts/experiment.py` (run once) | `results/experiment/*`, `results/model_log.jsonl` |
| Test pass/fail | `scripts/build_test_log.py` | `docs/TEST_LOG.csv`, `results/pytest_report.xml` |

## Repository layout

| Path | What it holds |
|---|---|
| `src/validate.py` | The input rules: what counts as a valid row |
| `src/outreach_scoring.py` | The non-AI rule baseline |
| `src/features.py` | Row → 15 numbers for the ML model (never reads the label) |
| `src/pipeline.py` | One business: clean → validate → features → baseline → explained result |
| `src/cli.py` | The prototype: `score`, `batch`, `demo` |
| `src/model.py` | The four models compared, plus explanations |
| `src/score_leads.py` | Batch scorer: CSV → ranked JSON with reasons |
| `src/check_data.py` | Dataset checker (prints a summary and the problems) |
| `src/prepare_maps_data.py`, `src/import_outreach_data.py` | Privacy split: public features vs private identity map |
| `scripts/` | Generator, baseline runner, DB builder, test-log builder |
| `data/raw/pilot.csv` | Real pilot, pseudonymous IDs B001–B050 |
| `data/demo/demo_leads.csv` | 6 made-up businesses for the demo (D006 is invalid on purpose) |
| `data/train/`, `data/frozen_test/` | Frozen split v1 (do not edit) |
| `data/synthetic/` | Synthetic dataset + hand-calculated expected scores |
| `data/schema.sql` | SQLite data model |
| `data/samples/outreach_anonymized.csv` | 20 identity-free rows from the outreach system (rule outputs, not labels) |
| `data/private/` | Never committed: ID → name / Maps link |
| `results/` | Everything the scripts produce |
| `docs/` | Rubric, data dictionary (`data_schema.md`), data card, decision log, AI use log, test log, weekly notes |
| `tests/` | pytest suite |

## Privacy boundary

Only feature data and pseudonymous IDs belong in Git. Do not commit business names, street addresses, phone numbers, emails, owner names, review text, direct profile URLs, Maps URLs, raw scraper dumps, contact-enrichment results, outreach queues, or ledgers.
