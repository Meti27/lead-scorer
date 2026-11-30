# Week 2 — Dataset, data model and baseline system (milestone)

*AI-ASSISTED draft notes (Claude Code, 2026-11-27). Meti writes the final report from these.*
Every number below comes from a file in `results/` or `docs/TEST_LOG.csv`, produced by the commands in "How to reproduce".

## Deliverables and status

| Deliverable | Status | Evidence |
|---|---|---|
| Structured data model (SQLite) | TESTED | `data/schema.sql`, `scripts/build_db.py`, test W2-D01 |
| Data dictionary for every field | COMPLETED | `docs/data_schema.md` |
| Synthetic dataset + seeded generator | TESTED | `data/synthetic/synthetic_leads.csv`, `scripts/generate_synthetic.py`, tests W2-S01–S04 |
| Preprocessing description | COMPLETED | `docs/data_schema.md` → "Preprocessing" |
| Non-AI baseline running on synthetic data | TESTED | `results/baseline_synthetic.csv`, tests W2-B01–B06 |
| Manual calculations vs code | TESTED (6/6 match) | `docs/weekly/week2/MANUAL_CALC.md`, `results/manual_calc_check.csv` |
| Input validation | TESTED | `src/validate.py`, tests W2-V01–V10 |
| Test log, expected vs actual | TESTED (39/39 cases PASS) | `docs/TEST_LOG.csv` / `.xlsx`, `results/pytest_report.xml` |
| Startup instructions | COMPLETED | `README.md` |
| Screenshots | TODO(Meti) | see the list at the bottom |
| Real pilot data | INCOMPLETE | 50 rows collected, 0 labelled; B021–B050 missing photo band, review recency and website checks |

## Report questions

**What did I implement?**
- `src/validate.py`: one shared set of input rules, used by the data checker, the batch scorer and the database builder
- `scripts/generate_synthetic.py`: a reproducible synthetic dataset (seed 42) in the same format as the real pilot
- `data/schema.sql` + `scripts/build_db.py`: a SQLite data model built from the CSVs
- `scripts/run_baseline.py`: runs the rule baseline on any CSV and saves the scores, the reasons and the rejected rows
- `scripts/build_test_log.py`: runs pytest and writes the test log from the real result
- `scripts/label_helper.py`: an interactive tool to fill missing features and label the real pilot, one business at a time (hides the baseline score so the labels stay independent)
- 70 new automated tests (77 including the 7 pre-existing ones)

**Entities and relationships**
- `business` (features) 1 — 0..1 `label` (my judgement, rubric-v1)
- `business` 1 — 0..n `baseline_score` (one per baseline version)
- `business` 1 — 0..n `prediction` (one per model run, from Week 4)
- They're separate tables so ground truth (labels) can't be mixed up with outputs (scores, predictions).

**How was the synthetic data created?**
- Python `random.Random(42)`. The same seed gives a byte-identical file, which a test checks.
- S001–S006 are designed by hand to hit specific rule branches. S007–S040 are random. Row 41 is a planted duplicate of S010.
- Distributions are rough guesses chosen to cover all branches, not market estimates.
- No labels: generating labels would be inventing ground truth (D010).

**What rules does the baseline use?**
- Strength = rating points + review points + category fit + completeness. Need = website signals. Opportunity = round(0.55·strength + 0.45·need); high ≥ 80, medium ≥ 65.
- Full table in `MANUAL_CALC.md`.
- Result on synthetic data: 40 rows scored → 17 high / 10 medium / 13 low (`results/baseline_synthetic.csv`). One row rejected (the planted duplicate).

**Which tests passed / failed?**
- 77/77 pytest tests passed. They group into 39 logged cases, and all 39 PASS (`docs/TEST_LOG.csv`).
- Coverage by required type:
  - normal: W2-V01, W2-B01 (M1, M2)
  - regression (D012 fix): W2-B07
  - missing/zero: W2-V02–V04, W2-B01 (M4)
  - duplicate: W2-V05, W2-S04, W2-D01
  - edge: W2-V06, W2-B02, W2-B03, W2-B01 (M5, M6)
  - invalid: W2-V07, V08, V10

**Problems encountered**
1. **Baseline category gap (found and fixed).** `car_service`, `hotel`, `bakery`, `bar`, `shop` and `trades` got 10 fit points instead of 30, although the rubric calls them good fits. It affected 19 of 40 synthetic rows. The hand calculation for M6 exposed it. It was fixed by adding the project's category codes (D012), the cases were re-checked (still 6/6 PASS, with M3 and M6 updated), and the baseline was then frozen as tag `baseline-v1`.
2. **A website that hasn't been checked looks like a perfect one.** Empty audit fields add no need points (MANUAL_CALC finding 2).
3. **A missing rating used to be rejected even with 0 reviews.** That was wrong, because Maps shows no rating without reviews. It's now valid only when review_count = 0.
4. **30 of the 50 real pilot rows can't be scored yet** (missing `photo_count_band`). The run lists each of them in `results/baseline_pilot_problems.csv`.
5. **The B001–B020 ID map is lost**, which blocks labelling those rows until it's recovered.

## How to reproduce every number above
```bash
python scripts/generate_synthetic.py
python scripts/run_baseline.py data/synthetic/synthetic_leads.csv --name synthetic \
    --expected data/synthetic/manual_cases_expected.csv
python scripts/build_db.py
python scripts/build_test_log.py
```

## Plan for Week 3 (specific)
- `src/features.py`: turn a row into the numeric features the model will use
- `src/pipeline.py` + `src/cli.py`: score **one** business from the command line, or a CSV batch, with clear error messages
- Tests for invalid, incomplete and unexpected CLI input, plus a response-time measurement
- `docs/ARCHITECTURE.md` with a Mermaid workflow diagram, plus a demo script
- Meti: fill in the missing pilot fields and label the 50 rows with `scripts/label_helper.py`

## Screenshots to take (TODO(Meti))
1. **Data structure:** `sqlite3 data/leads.db ".schema business"`, then `SELECT id, category, rating, review_count, has_website FROM business WHERE dataset='synthetic' LIMIT 8;`
2. **Relationships:** `SELECT b.id, b.category, s.opportunity_score, s.priority FROM business b JOIN baseline_score s ON s.business_id=b.id WHERE b.dataset='synthetic' ORDER BY s.opportunity_score DESC LIMIT 10;`
3. **Baseline output:** the terminal table printed by the `run_baseline.py` command above, including the "Manual calculation check: 6/6 PASS" line
4. **Expected vs actual:** `results/manual_calc_check.csv` opened in VS Code or a spreadsheet
5. **Tests:** `.venv/bin/pytest -v` (the end, showing "77 passed")
6. **Test log:** `docs/TEST_LOG.xlsx`
7. **Duplicate handling:** `python src/check_data.py data/synthetic/synthetic_leads.csv --unlabelled` (shows the two S010 lines)
