# Project status

Last update: **2026-12-02** (Weeks 2–4 completed; tags: `rubric-v1`, `baseline-v1`, `tests-frozen-v1`). First audit 2026-11-19. Claude Code did the audit (AI-ASSISTED). Meti needs to review it.

States: `EXISTS & WORKS` · `EXISTS, BROKEN` · `EXISTS, INCOMPLETE` · `MISSING`.
Submitted to the course so far: **Week 1 only**. The Week 2 milestone is overdue.

## Confirmed decisions (2026-11-19)
- The **non-AI baseline** is `src/outreach_scoring.py`. Frozen as tag `baseline-v1` (30.11.2026, after the D012 category fix). `rubric-v1` is the *labelling* rubric. It is not a scoring algorithm.
- **Labelling target:** 50 rows (the 20 pilot rows + 30 new ones), all labelled by Meti with rubric-v1. ~15 become the frozen test set and ~35 the training set.
- Synthetic data has **no labels**. It is only used to check the baseline and the pipeline. The ML model is trained and evaluated only on Meti's real labels.

## Environment
| Item | State | Evidence |
|---|---|---|
| `requirements.txt`, `pyproject.toml`, `.venv` | EXISTS & WORKS | `.venv/bin/pytest -q` → 7 passed (2026-11-19) |
| Existing tests (7, unittest style) | EXISTS & WORKS | They now also run under pytest |

## Week 1 — Proposal & Canvas (submitted)
| Deliverable | State | Path |
|---|---|---|
| Project Canvas (markdown copy) | EXISTS | `docs/PROJECT_CANVAS.md` |
| Week 1 report notes / slides outline (retrospective) | EXISTS | `docs/weekly/week1/` |
| Feedback received | MISSING | TODO(Meti) |

## Week 2 — Data model, synthetic data, baseline (milestone)
| Deliverable | State | Path |
|---|---|---|
| Data dictionary + preprocessing + validation rules | EXISTS & WORKS | `docs/data_schema.md` |
| DB schema + builder | EXISTS & WORKS (test W2-D01) | `data/schema.sql`, `scripts/build_db.py` |
| Synthetic dataset + seeded generator | EXISTS & WORKS (W2-S01–S04) | `scripts/generate_synthetic.py`, `data/synthetic/` |
| Non-AI baseline | EXISTS & WORKS; frozen as tag `baseline-v1` | `src/outreach_scoring.py` |
| Baseline output (synthetic + pilot) | EXISTS & WORKS | `results/baseline_*.csv/json` |
| Manual calculations vs code | EXISTS & WORKS (6/6) | `docs/weekly/week2/MANUAL_CALC.md`, `results/manual_calc_check.csv` |
| Input validation | EXISTS & WORKS (W2-V01–V10) | `src/validate.py` |
| Tests: normal, missing/zero, duplicate, edge, invalid | EXISTS & WORKS (77 tests) | `tests/` |
| Test log (expected vs actual, from the real run) | EXISTS & WORKS (39/39 PASS) | `docs/TEST_LOG.csv/.xlsx`, `scripts/build_test_log.py` |
| Week 2 report notes / slides / screenshot list | EXISTS | `docs/weekly/week2/` |
| Screenshots | MISSING | TODO(Meti), list in `docs/weekly/week2/REPORT_NOTES.md` |

## Real pilot data
| Item | State |
|---|---|
| Rows | 70: B021–B090, 11 cities. B001–B020 dropped as bad data (D016), archived in `data/raw/excluded_B001-B020.csv` |
| Labelled | **70 / 70**: 40 good, 23 not, 7 unsure (10%) |
| Frozen test v1 | 13 rows, tag `tests-frozen-v1`, not opened yet |
| Training | v1 30 rows (run 1), v2 50 rows (run 2, + website businesses, D020) |
| Identity maps | `data/private/id_map_B021-B050.csv`, `_B051-B070.csv`, `_B071-B090.csv` (git-ignored) |

## Week 3 — Functional prototype
| Deliverable | State | Path |
|---|---|---|
| Feature extraction for ML (15 features) | EXISTS & WORKS (W3-F01–F02) | `src/features.py` |
| Input → output pipeline | EXISTS & WORKS (W3-P01–P08) | `src/pipeline.py` |
| CLI: score / batch / demo | EXISTS & WORKS (W3-C01–C06) | `src/cli.py`, `data/demo/demo_leads.csv` |
| Validation + error handling (invalid / incomplete / unexpected) | EXISTS & WORKS | `src/validate.py`, `pipeline.clean_input` |
| Architecture diagram + security / privacy / limitations | EXISTS | `docs/ARCHITECTURE.md` |
| Test log | EXISTS & WORKS (55/55 PASS, pytest 93 passed) | `docs/TEST_LOG.csv/.xlsx` |
| Report notes, slides, demo script | EXISTS | `docs/weekly/week3/` |
| Demo video, screenshots | MISSING | TODO(Meti), record with `DEMO_SCRIPT.md` |

## Week 4 — Metrics & evaluation (milestone)
| Deliverable | State | Path |
|---|---|---|
| Targets (written before the run) | EXISTS | `docs/weekly/week4/TARGETS.md` (commit 6fab08b) |
| Models: dummy, rule baseline, logistic regression, tree | EXISTS & WORKS (W4-M04–M05) | `src/model.py` |
| Evaluation script (CV on train only) | EXISTS & WORKS (W4-M07); 2 runs logged | `scripts/evaluate.py` → `results/metrics_cv.*`, `fig_*.png`, `model_log.jsonl` |
| Extend training without touching the test | EXISTS & WORKS (W4-M11) | `scripts/extend_train.py` |
| Model in CLI with explanations | EXISTS & WORKS (W4-M08–M10) | `src/cli.py --model logreg` |
| Results, error analysis, oversight, fairness, limitations | EXISTS | `docs/weekly/week4/REPORT_NOTES.md` |
| Test log | EXISTS & WORKS (66/66 PASS, 104 tests) | `docs/TEST_LOG.csv/.xlsx` |
| Presentation (15 slides, speaker notes) | EXISTS | `docs/weekly/week4/MuhamedIseni_Week4_Presentation.pptx` |
| Weekly progress form (Word) | EXISTS, AI-ASSISTED; "Feedback received" = TODO(Meti) | `docs/weekly/week4/MuhamedIseni_Week4_Report.docx` |
| Screenshots | MISSING | TODO(Meti) |

## Week 5 — Experiment
| Deliverable | State | Path |
|---|---|---|
| Plan: question, hypothesis, decision rule (before the run) | COMPLETED (commit 4effac4) | `docs/weekly/week5/HYPOTHESIS.md` |
| Frozen test set + tag | EXISTS, opened once on 15.12.2026 | `data/frozen_test/test_v1.csv`, tag `tests-frozen-v1`, `results/experiment/RUN_ONCE.json` |
| Experiment (runs once, hash + plan checks) | EXISTS & WORKS (W5-E01–E07) | `scripts/experiment.py` |
| Raw results, comparison, error cases, verdict, model log | COMPLETED | `results/experiment/*`, `results/model_log.jsonl` |
| Result | LR 13/13, baseline 11/13; verdict "promising but not proven" (difference CI 0.00–0.25) | `docs/weekly/week5/REPORT_NOTES.md` |
| Test log | EXISTS & WORKS (73/73 PASS, 114 tests) | `docs/TEST_LOG.csv/.xlsx` |
| Presentation + experimental report | EXISTS, AI-ASSISTED; "Feedback received" = TODO(Meti) | `docs/weekly/week5/` (built by `tools/submission/week5.py`) |

## Week 6 / Final
| Deliverable | State | Path |
|---|---|---|
| Final prototype | TESTED (fresh GitHub clone, 20/20 README steps as expected) | `src/cli.py`, `results/final/clean_retest_e1dce6a.txt` |
| Installation and execution instructions | TESTED (followed literally by `scripts/final_retest.sh`) | `README.md` |
| Demonstration dataset | TESTED (5/6 scored, D006 rejected on purpose) | `data/demo/demo_leads.csv` |
| Final testing | TESTED: 121 pytest tests, 80/80 logged cases PASS | `docs/TEST_LOG.csv/.xlsx` |
| Final KPI results | TESTED: T1–T7 + K1 all met; 0 crashes in 12 invalid inputs | `scripts/final_kpis.py`, `results/final/kpi_results.csv` |
| Defects, corrections, retest | COMPLETED: DF-01–DF-05 fixed, regression tests W6-F01–F05 | `docs/weekly/week6/DEFECTS.md`, `results/final/defects/` |
| Limitations, ethics and privacy | COMPLETED | `README.md`, `docs/data_card.md` |
| Defense notes | COMPLETED (AI-ASSISTED) | `docs/DEFENSE_NOTES.md` |
| Demonstration script | COMPLETED | `docs/weekly/week6/DEMO_SCRIPT.md` |
| Week 6 report + presentation | EXISTS, AI-ASSISTED; "Feedback received" = TODO(Meti) | `docs/weekly/week6/` (built by `tools/submission/week6.py`) |
| Draft final report + presentation | AI-ASSISTED DRAFT — Meti to rewrite | `docs/weekly/week6/MuhamedIseni_Final_*_DRAFT.*`, `docs/final/REPORT_OUTLINE.md` |
| Personal-contribution declaration, AI-log accepted/verified columns | TODO(Meti) | — |
| Recorded final demo video | TODO(Meti) | script: `docs/weekly/week6/DEMO_SCRIPT.md` |
| Live website fetching | NOT BUILT (out of scope) | — |
