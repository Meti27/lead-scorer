# Local Business Website-Lead Scorer

ECS-609 Introduction to Artificial Intelligence · Muhamed Iseni (131939) · SEEU Tetovo

Ranks local businesses by how likely they are to be a good client for a new website, and explains why. It's built for my own freelance outreach. It never sends email, writes messages or contacts anyone.

- **Non-AI baseline:** the explainable rule scorer from my outreach system (`src/outreach_scoring.py`, tag `baseline-v1`): opportunity = 0.55 × business strength + 0.45 × digital need.
- **AI component:** logistic regression (with a depth-3 decision tree for comparison) trained on my own labels (rubric `rubric-v1`), compared with the baseline on a frozen test set.

## Final status (Week 6, 2026-12-15)

| | Status | Evidence |
|---|---|---|
| Prototype: score one business or a CSV, with reasons | TESTED | `src/cli.py`, tests W3-*, W6-F06 |
| Rule baseline, input validation, data model | TESTED | tests W2-*, `results/manual_calc_check.csv` |
| ML model vs baseline, cross-validation (50 training leads) | TESTED | LR balanced accuracy 0.87 vs baseline 0.75, `results/metrics_cv.csv` |
| Frozen test set (13 leads, opened once) | TESTED | LR 13/13, baseline 11/13; verdict **promising but not proven**, `results/experiment/` |
| Final KPIs T1–T7 | all met (see the table) | `results/final/kpi_results.csv` |
| Clean-clone retest | TESTED, 5 defects found and fixed | `docs/weekly/week6/DEFECTS.md`, `results/final/clean_retest_*.txt` |
| Tests | 121 pytest tests, every logged case PASS | `docs/TEST_LOG.csv` |
| Lead Finder page (added after Week 6, outside the course experiment) | TESTED with the free source; Google Maps source not yet run live | [finder/README.md](finder/README.md), `tests/test_finder.py` |
| Contacting businesses automatically | NOT BUILT (out of scope) | — |

Full deliverable tracking: [docs/STATUS.md](docs/STATUS.md). Limitations: [below](#limitations).

## Setup (once)

```bash
git clone https://github.com/Meti27/lead-scorer.git && cd lead-scorer
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```
Tested with Python 3.14 on Linux (the clean retest log records the exact versions). The commands below use `python`; if the venv is not activated (`source .venv/bin/activate`), use `.venv/bin/python`.

## Quick demo (2 minutes)

```bash
python src/cli.py demo                                   # 6 made-up businesses: 5 scored, D006 rejected on purpose
python src/cli.py score --category cafe --city Tetovo --rating 4.7 --reviews 38 --months 1 \
       --photos 11-50 --hours yes --website none --model logreg
python src/cli.py score --category cafe --city Tetovo --rating 9 --reviews 3 \
       --photos 0 --hours yes --website none           # invalid: clear message, exit code 2
```
The demonstration dataset is `data/demo/demo_leads.csv`; the spoken demo is [docs/weekly/week6/DEMO_SCRIPT.md](docs/weekly/week6/DEMO_SCRIPT.md).

## Score a lead (the prototype)

```bash
# One business, typed in (no names or links accepted, on purpose)
python src/cli.py score --category cafe --city Tetovo --rating 4.7 --reviews 38 --months 1 \
       --photos 11-50 --hours yes --website none
#   website: none / social / yes   (with yes, add --https --mobile --pagespeed --footer-year --menu)
#   --months = months since the last review; leave it out only if unknown (the ML model then counts it as "no recent review" and warns)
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

## Tests and final verification

```bash
.venv/bin/pytest -v                          # all tests
.venv/bin/python scripts/build_test_log.py   # run the tests and write docs/TEST_LOG.csv/.xlsx from the result
.venv/bin/python scripts/final_kpis.py       # final KPI table + 12 invalid inputs sent to the CLI (crash count)
bash scripts/final_retest.sh                 # fresh clone + new venv + every README command -> results/final/clean_retest_<commit>.txt
bash scripts/final_retest.sh https://github.com/Meti27/lead-scorer.git   # same, from GitHub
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
| Final KPI table, invalid-input crash count | `scripts/final_kpis.py` | `results/final/kpi_results.csv`, `results/final/invalid_input_probe.csv` |
| Clean-clone retest | `scripts/final_retest.sh` | `results/final/clean_retest_<commit>.txt` |
| Defects: before / after | (captured by hand, commands inside each file) | `results/final/defects/DF*_before.txt`, `DF*_after.txt` |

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
| `scripts/` | Generator, baseline runner, DB builder, evaluation, the one-time experiment, final KPIs and retest, test-log builder |
| `finder/` | Lead Finder: local web page that searches a city and shows verdicts and contacts |
| `data/raw/pilot.csv` | Real pilot: 70 businesses, pseudonymous IDs B021–B090 (B001–B020 dropped, D016) |
| `data/demo/demo_leads.csv` | 6 made-up businesses for the demo (D006 is invalid on purpose) |
| `data/train/`, `data/frozen_test/` | Frozen split v1 (do not edit) |
| `data/synthetic/` | Synthetic dataset + hand-calculated expected scores |
| `data/schema.sql` | SQLite data model |
| `data/samples/outreach_anonymized.csv` | 20 identity-free rows from the outreach system (rule outputs, not labels) |
| `data/private/` | Never committed: ID → name / Maps link |
| `results/` | Everything the scripts produce |
| `docs/` | Rubric, data dictionary (`data_schema.md`), data card, decision log, AI use log, test log, weekly notes |
| `tests/` | pytest suite |

## Limitations

- **Small data:** 50 training and 13 test businesses, one region (North Macedonia). One wrong answer moves test balanced accuracy by about 0.12; the Week 5 difference between AI and rules is not statistically proven.
- **One labeller:** every label is mine, using a rubric that overlaps the features, so the model partly re-learns my rubric.
- **Manual features:** in the course prototype, website checks are typed in by hand; only the separate Lead Finder fetches websites. There is no "site is broken" feature.
- **Unknown review date:** the model never saw one in training and counts it as "no recent review" (it warns; give `--months`).
- **No real outcome yet:** "good lead" is my judgement, not a signed client.

## Ethics and privacy

- The tool only suggests; every lead is checked by me before any contact ("Next step" line on every result). It never contacts anyone.
- Public business features only. Names, links and contacts stay in the git-ignored `data/private/`; the CLI refuses names and URLs.
- Small businesses can be ranked low for reasons outside their control (few reviews in a small town): the score is about website need, not business quality, and is not shared with anyone.
- AI use (Claude Code) is logged in [docs/ai_use_log.md](docs/ai_use_log.md).

## Privacy boundary

Only feature data and pseudonymous IDs belong in Git. Do not commit business names, street addresses, phone numbers, emails, owner names, review text, direct profile URLs, Maps URLs, raw scraper dumps, contact-enrichment results, outreach queues, or ledgers.
