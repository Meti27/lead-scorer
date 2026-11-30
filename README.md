# Local Business Website-Lead Scorer

ECS-609 Introduction to Artificial Intelligence · Muhamed Iseni (131939) · SEEU Tetovo

Ranks local businesses by how likely they are to be a good client for a new website, and explains why. It's built for my own freelance outreach. It never sends email, writes messages or contacts anyone.

- **Non-AI baseline:** the explainable rule scorer from my outreach system (`src/outreach_scoring.py`): opportunity = 0.55 × business strength + 0.45 × digital need.
- **AI component (planned, Week 4–5):** logistic regression, with a decision tree for comparison, trained on my own labels (rubric `rubric-v1`) and compared with the baseline on a frozen test set.

## Current status (2026-11-27)

| | Status |
|---|---|
| Data model, synthetic data, validation, baseline, test log (Week 2) | TESTED: 77 tests pass, 39/39 logged cases PASS |
| Real pilot data | 50 businesses collected; **0 labelled**; B021–B050 still missing the photo band, review recency and website checks |
| ML model, evaluation | NOT YET BUILT (Weeks 3–5) |

Full deliverable tracking: [docs/STATUS.md](docs/STATUS.md).

## Setup (once)

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```
Tested with Python 3.14. The commands below use `python`; with the venv not activated, use `.venv/bin/python`.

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
| Test pass/fail | `scripts/build_test_log.py` | `docs/TEST_LOG.csv`, `results/pytest_report.xml` |

## Repository layout

| Path | What it holds |
|---|---|
| `src/validate.py` | The input rules: what counts as a valid row |
| `src/outreach_scoring.py` | The non-AI rule baseline |
| `src/score_leads.py` | Batch scorer: CSV → ranked JSON with reasons |
| `src/check_data.py` | Dataset checker (prints a summary and the problems) |
| `src/prepare_maps_data.py`, `src/import_outreach_data.py` | Privacy split: public features vs private identity map |
| `scripts/` | Generator, baseline runner, DB builder, test-log builder |
| `data/raw/pilot.csv` | Real pilot, pseudonymous IDs B001–B050 |
| `data/synthetic/` | Synthetic dataset + hand-calculated expected scores |
| `data/schema.sql` | SQLite data model |
| `data/samples/outreach_anonymized.csv` | 20 identity-free rows from the outreach system (rule outputs, not labels) |
| `data/private/` | Never committed: ID → name / Maps link |
| `results/` | Everything the scripts produce |
| `docs/` | Rubric, data dictionary (`data_schema.md`), data card, decision log, AI use log, test log, weekly notes |
| `tests/` | pytest suite |

## Privacy boundary

Only feature data and pseudonymous IDs belong in Git. Do not commit business names, street addresses, phone numbers, emails, owner names, review text, direct profile URLs, Maps URLs, raw scraper dumps, contact-enrichment results, outreach queues, or ledgers.
