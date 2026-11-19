# Project status

Last audit: **2026-11-19** (commit `6c4c353`, tags: `rubric-v1`). Claude Code did the audit (AI-ASSISTED). Meti needs to review it.

States: `EXISTS & WORKS` · `EXISTS, BROKEN` · `EXISTS, INCOMPLETE` · `MISSING`.
Submitted to the course so far: **Week 1 only**. The Week 2 milestone is overdue.

## Confirmed decisions (2026-11-19)
- The **non-AI baseline** is `src/outreach_scoring.py`. To be frozen as tag `baseline-v1`, which Meti has to approve before it is created. `rubric-v1` is the *labelling* rubric. It is not a scoring algorithm.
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
| Problem, user, baseline, scope (as text) | EXISTS (scattered) | `README.md`, `docs/decision_log.md` D001–D006 |
| Project Canvas | MISSING in repo | → `docs/PROJECT_CANVAS.md` |
| Week 1 report notes / slides outline | MISSING in repo (the submitted PDFs are not in the repo) | → `docs/weekly/week1/` |
| Feedback received | MISSING | TODO(Meti) |

## Week 2 — Data model, synthetic data, baseline (milestone, overdue)
| Deliverable | State | Path |
|---|---|---|
| Data dictionary (pilot CSV) | EXISTS & WORKS | `docs/data_schema.md` |
| DB schema (SQL) | MISSING | → `data/schema.sql`, `scripts/build_db.py` |
| Synthetic dataset + seeded generator | MISSING | → `scripts/generate_synthetic.py`, `data/synthetic/` |
| Preprocessing description | MISSING | → `docs/data_schema.md` |
| Non-AI baseline | EXISTS & WORKS (not frozen with a tag) | `src/outreach_scoring.py`, `src/score_leads.py` |
| Baseline output | EXISTS (pilot only, no synthetic) | `data/results/pilot_rule_scores.json` |
| Manual calculation examples | MISSING | → `docs/weekly/week2/MANUAL_CALC.md` |
| Tests: normal | EXISTS | `tests/test_score_leads.py`, `tests/test_outreach_scoring.py` |
| Tests: missing/zero, duplicate, edge, invalid | MISSING | → `tests/` |
| Test log (expected vs actual) | MISSING | → `docs/TEST_LOG.csv` |
| Data validator | EXISTS & WORKS (it correctly reports 20 blank labels in the pilot) | `src/check_data.py` |
| Run instructions | EXISTS | `README.md` |
| Week 2 report notes / slides / screenshot list | MISSING | → `docs/weekly/week2/` |

## Week 3 — Functional prototype
| Deliverable | State | Path |
|---|---|---|
| Single-lead input validation | MISSING (only a batch CSV checker exists) | → `src/validate.py` |
| Feature extraction for ML | MISSING | → `src/features.py` |
| Input → output pipeline + CLI demo | EXISTS, INCOMPLETE (batch CSV → JSON only) | `src/score_leads.py` → `src/pipeline.py`, `src/cli.py` |
| Privacy-safe data preparation | EXISTS & WORKS | `src/prepare_maps_data.py`, `src/import_outreach_data.py` |
| Architecture diagram | MISSING | → `docs/ARCHITECTURE.md` |
| Demo script | MISSING | → `docs/weekly/week3/DEMO_SCRIPT.md` |

## Week 4 — Metrics & evaluation
| Deliverable | State | Path |
|---|---|---|
| ML model code | MISSING | → `src/model.py` |
| Evaluation script + metrics/plots | MISSING | → `scripts/evaluate.py`, `results/` |
| Labelled data | MISSING — 0 of 50 labelled | TODO(Meti) |

## Week 5 — Experiment
| Deliverable | State | Path |
|---|---|---|
| Frozen test set + tag | MISSING (blocked by labels) | → `data/frozen_test/`, tag `tests-frozen-v1` |
| Experiment, comparison, model log | MISSING (blocked by labels) | → `scripts/experiment.py`, `results/model_log.jsonl` |

## Week 6 / Final
| Deliverable | State | Path |
|---|---|---|
| Data card, decision log, AI use log | EXISTS & WORKS (need new entries) | `docs/data_card.md`, `docs/decision_log.md`, `docs/ai_use_log.md` |
| Defense notes | MISSING | → `docs/DEFENSE_NOTES.md` |
| Final report / presentation outline, demo script | MISSING | → `docs/final/` |
| Clean-clone end-to-end check | NOT YET RUN | — |
