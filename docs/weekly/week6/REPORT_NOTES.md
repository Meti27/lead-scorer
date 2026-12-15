# Week 6 — Final verification (report notes)

*DRAFT NOTES — Meti to rewrite. AI-ASSISTED (Claude Code, 15.12.2026). Every number comes from a file in `results/` or `docs/TEST_LOG.csv`.*

## Deliverables and status

| Deliverable | Status | Evidence |
|---|---|---|
| Final prototype (`score`, `batch`, `demo`, with or without the model) | TESTED | `src/cli.py`; W3-*, W6-F06; `results/final/clean_retest_e1dce6a.txt` |
| Installation and execution instructions | TESTED (followed literally from a fresh GitHub clone) | `README.md` → Setup, Quick demo; `scripts/final_retest.sh` |
| Demonstration dataset | TESTED | `data/demo/demo_leads.csv` (6 made-up businesses, D006 invalid on purpose): 5/6 scored |
| Complete final testing | TESTED | 121 pytest tests, 80/80 logged cases PASS (`docs/TEST_LOG.csv`); 20/20 retest steps OK |
| Final KPI results | TESTED | `results/final/kpi_results.csv`: T1–T7 and K1 all met |
| Evidence of defects and corrections | COMPLETED | `docs/weekly/week6/DEFECTS.md`, `results/final/defects/DF*_before/after.txt` |
| Retesting after corrections | TESTED | regression tests W6-F01–F05; clean retest of commit `e1dce6a` |
| System limitations | COMPLETED | README → Limitations; DEFECTS.md → Known and not fixed |
| Ethics and privacy | COMPLETED | README → Ethics and privacy; `docs/data_card.md` |
| AI-use disclosure | COMPLETED (accepted/verified columns: TODO(Meti)) | `docs/ai_use_log.md` |
| Draft final report, draft final presentation | AI-ASSISTED DRAFT | `docs/weekly/week6/`, outline in `docs/final/REPORT_OUTLINE.md` |
| Demonstration script | COMPLETED | `docs/weekly/week6/DEMO_SCRIPT.md` |
| Defense notes (where to change what) | COMPLETED | `docs/DEFENSE_NOTES.md` |
| Feedback received | TODO(Meti) | — |
| Personal-contribution declaration | TODO(Meti) | — |

## What I did this week
- **Retest:** cloned the repository from GitHub into an empty folder, installed it from `requirements.txt` and ran every README command, plus 8 deliberately bad inputs.
- **Defects:** found 5 (DF-01 to DF-05). Fixed each and added a regression test for it.
- **Repeatable retest:** wrote `scripts/final_retest.sh`, which repeats the whole retest from a fresh clone. On the fixed commit: 20/20 steps OK, 121 tests passed.
- **KPIs:** wrote `scripts/final_kpis.py`. It builds the final KPI table from the result files and counts crashes on 12 invalid inputs: 0.
- **Documents:**
  - README for the final version: status, quick demo, limitations, ethics.
  - Defense notes.
  - Demo script.
  - Draft final report and presentation.

## Final KPI results (`results/final/kpi_results.csv`)

| ID | Target (fixed before training, `docs/weekly/week4/TARGETS.md`) | Cross-validation (W4) | Frozen test (W5) | Met |
|---|---|---|---|---|
| T1 | LR balanced accuracy ≥ 0.70 | 0.87 | 1.00 | yes / yes |
| T2 | LR balanced accuracy > rule baseline | 0.87 vs 0.75 | 1.00 vs 0.89 | yes / yes |
| T3 | LR ROC-AUC ≥ 0.75 and > baseline | 0.93 vs 0.77 | 1.00 vs 0.94 | yes / yes |
| T4 | LR precision@5 ≥ 0.80 | 1.00 | 1.00 | yes / yes |
| T5 | LR precision > Dummy | 0.93 vs 0.62 | 1.00 vs 0.69 | yes / yes |
| K1 | LR F1 > baseline (Week 1 canvas) | 0.89 vs 0.77 | 1.00 vs 0.88 | yes / yes |
| T6 | Median time < 100 ms per lead incl. model | 0.54 ms | | yes |
| T7 | 100% valid rows scored; 0 crashes | 115/115; 0 of 12 | | yes |

**Honest reading:**
- Every target is met.
- The Week 5 decision rule (written before the test) still says **promising but not proven**: the 95% interval of the AI − rules difference (0.00 to +0.25) touches 0.
- Meeting a target is not the same as proving the AI is better.

## Problems encountered
- **DF-01:** the README's own example left out the review date. The model then quietly flipped to "not a lead". It is now visible and documented. The model itself is unchanged.
- **DF-03:** committed result files can go stale without anyone noticing. Test W6-F03 now ties them to the pilot data.

## Decision made this week
- **D022:** fix defects only in validation, messages and documentation. Don't retrain or change the model or the features after the Week 5 test, so that the reported result stays the tested one.

## Next steps (final submission)
- **TODO(Meti):**
  - rewrite the final report and presentation in your own words;
  - fill "Feedback received" and the AI-log accepted/verified columns;
  - write the personal-contribution declaration;
  - rehearse `DEMO_SCRIPT.md` and the modifications in `DEFENSE_NOTES.md` without AI.
