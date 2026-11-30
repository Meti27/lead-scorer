# Week 3 — Functional prototype

*AI-ASSISTED draft notes (Claude Code, 2026-11-30). Meti writes the final report from these.*
Every number below comes from a file in `results/` or `docs/TEST_LOG.csv`, produced by the commands in "How to reproduce".

## Deliverables and status

| Deliverable | Status | Evidence |
|---|---|---|
| System architecture + workflow diagram | COMPLETED | `docs/ARCHITECTURE.md` (Mermaid) |
| First functional prototype (input → output) | TESTED | `src/pipeline.py`, `src/cli.py`, tests W3-P01, W3-C01 |
| Valid input → output example | TESTED | below + W3-P01 (matches the hand calculation) |
| Input validation | TESTED | `src/validate.py` + `clean_input`, W3-P02–P07 |
| Error handling | TESTED | exit codes 0/1/2, W3-C02–C05 |
| Tests for normal cases | TESTED | W3-F01, W3-P01, W3-P08, W3-C01, W3-C06 |
| Tests for invalid / incomplete / unexpected input | TESTED | W3-P02–P07, W3-C02–C05 |
| Security, access, privacy, misuse | COMPLETED | `docs/ARCHITECTURE.md` → table |
| Technical limitations | COMPLETED | `docs/ARCHITECTURE.md` → list |
| Test log | TESTED (55/55 cases PASS, pytest 93 passed) | `docs/TEST_LOG.csv` / `.xlsx` |
| Demo video | TODO(Meti) | record it with `DEMO_SCRIPT.md` |
| Labels (needed for Week 4) | IN PROGRESS | 31 of 50 labelled on 30.11 (17 good, 9 not, 5 unsure) |

## Report questions

**What did I build this week?**
- `src/features.py`: turns a valid row into 15 numbers for the Week 4 model, e.g. rating, log of reviews, photo band, and website problems. It never reads the label.
- `src/pipeline.py`: `score_lead()` does the whole workflow for one business:
  1. Clean the input. Private fields are refused, the label is dropped, and missing metadata is filled in.
  2. Validate it.
  3. Build the features.
  4. Run the rule baseline.
  5. Return the result with reasons, warnings and a reminder to review it by hand.

  It has a slot for the ML model, which gets used in Week 4.
- `src/cli.py`: the prototype you run.
  - `score`: one business typed in as flags.
  - `batch`: any CSV in the pilot format.
  - `demo`: the demo set in `data/demo/`.
- `data/demo/demo_leads.csv`: 6 made-up businesses (D001–D006). One is invalid on purpose (rating 7.2) to show the error handling.
- 16 new tests (W3-*).

**Valid input → output example** (`python src/cli.py score --category cafe --city Tetovo --rating 4.7 --reviews 38 --photos 11-50 --hours yes --website none`)

```
Lead single: HIGH priority (opportunity 91/100)
  business strength 88/100, digital need 95/100  [baseline-v1]
  Why:
    - strong rating (4.7)
    - decent review count (38)
    - strong category fit for website services
    - privacy-safe data completeness (20/20)
    - no owned website found
  Warning: review recency unknown
  Next step: Check the listing and website yourself before contacting this business. ...
```
Hand check:
- Strength = 20 (rating 4.5–4.79) + 18 (30–99 reviews) + 30 (cafe fits) + 20 (complete) = **88**.
- Need = **95** (no website).
- Opportunity = round(0.55 × 88 + 0.45 × 95) = round(48.4 + 42.75) = round(91.15) = **91** → high (≥ 80).

Test W3-P01 checks these exact numbers.

**Invalid input example** (`--category pizzeria --rating 9 --reviews many --photos lots --hours maybe`) → exit code 2:
```
Could not score lead 'single'. Please fix:
  - unknown category 'pizzeria'
  - photo_count_band must be one of ['0', '1-10', '11-50', '50+']
  - has_hours must be 0 or 1
  - review_count must be a whole number >= 0
  - rating out of range (1.0-5.0)
```

**Measured results** (all from `results/cli_*.summary.json`, 30.11.2026)

| Run | Rows | Scored | Rejected | High / Medium / Low | Median ms per lead |
|---|---|---|---|---|---|
| Demo set | 6 | 5 (83%) | 1 (D006: rating 7.2) | 3 / 0 / 2 | 0.076 |
| Synthetic (seed 42) | 41 | 40 (98%) | 1 (S010: duplicate id) | 17 / 10 / 13 | 0.052 |

The synthetic counts match Week 2's `scripts/run_baseline.py` output (17 / 10 / 13), so the new pipeline gives the same scores as the old batch scorer.

**How does validation and error handling work?** See `docs/ARCHITECTURE.md` → "Input validation and error handling".
- Every problem is listed at once.
- Bad rows in a batch are rejected but don't stop the run.
- There is never a stack trace.
- Exit codes: 0 = scored, 1 = file problem, 2 = invalid input.

**Security, privacy, misuse:** see the table in `docs/ARCHITECTURE.md`. The two important points:
- The scorer refuses identifying fields, so names can't leak into results or Git.
- The output is a list for me to review, never a send list.

**Problems encountered**
- Batch summaries first saved absolute paths (`/home/...`), which would have put my home folder into Git. Fixed: they now save paths relative to the repo.
- The baseline doesn't use footer year or review recency. That's a known baseline-v1 limitation; it's frozen, so I don't change it. The ML features include both, so Week 5 can show whether they help.
- An unchecked website looks "fine" to the baseline (need 25). The pipeline now warns about it instead of hiding it.

**Technical limitations:** see `docs/ARCHITECTURE.md`. Website checks are entered by hand, the data is small (2 cities), there's no ML model yet, and it's command line only.

**Plan for Week 4**
- Finish labelling (B001–B020) so all 50 rows have a label.
- `src/model.py`: logistic regression (main model) and a small decision tree, using the 15 features.
- `scripts/evaluate.py`: accuracy, precision, recall, F1, confusion matrix, precision@5, response time and success rate, compared with the baseline. Tables and graphs go into `results/`.
- Keep proposed targets and measured results in separate tables.

## How to reproduce

```bash
source .venv/bin/activate
python src/cli.py demo                                   # results/cli_demo.csv + .summary.json
python src/cli.py batch data/synthetic/synthetic_leads.csv
python src/cli.py score --category cafe --city Tetovo --rating 4.7 --reviews 38 \
       --photos 11-50 --hours yes --website none
python scripts/build_test_log.py                         # docs/TEST_LOG.csv / .xlsx
```

## Screenshots to take (TODO(Meti))

1. `python src/cli.py score ...` (the cafe example above): the valid output
2. The invalid example: the "Please fix" list
3. `python src/cli.py demo`: the batch summary showing D006 rejected
4. `docs/ARCHITECTURE.md` open on GitHub, so the Mermaid diagram renders
5. `python scripts/build_test_log.py`, with `docs/TEST_LOG.xlsx` open on the W3 rows
