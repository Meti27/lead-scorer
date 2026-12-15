# Final report — outline with evidence pointers

*DRAFT NOTES — Meti to rewrite. AI-ASSISTED (Claude Code, 15.12.2026). The draft report built from this outline is `docs/weekly/week6/MuhamedIseni_Final_Report_DRAFT.pdf`. Every number points to the file it comes from.*

| # | Section | Content (notes) | Evidence |
|---|---|---|---|
| 1 | Title and student info | Local Business Website-Lead Scorer · Muhamed Iseni · 131939 · ECS-609 · SEEU Tetovo · Fall 2026-27 | — |
| 2 | Abstract | Problem → method → LR 13/13 vs rules 11/13 on the frozen test set → promising but not proven → used with human review | `results/experiment/comparison.csv` |
| 3 | Problem and motivation | Hours of manual checking; most businesses aren't worth contacting | `docs/PROJECT_CANVAS.md` |
| 4 | Target users and requirements | One freelance web developer (me). Functional: score one/batch, validate, explain, rank. Non-functional: < 1 s, offline, private, reproducible | Canvas; T6/T7 |
| 5 | Scope and exclusions | No contacting, scraping, contact finding, message writing, live website fetching | README |
| 6 | System architecture | input → validate → features → baseline / model → explanation → human review | `docs/ARCHITECTURE.md`, Week 3 diagrams |
| 7 | Data and methodology | 70 real businesses (B021–B090, 11 cities), labelled by me with rubric-v1 (40 good / 23 not / 7 unsure). Unsure rows are excluded. Train 50 (31/19), frozen test 13 (9/4). Plus 41 synthetic rows (tests only, no labels) and 6 demo rows | `data/`, `docs/data_card.md`, `data/frozen_test/MANIFEST.json` |
| 8 | Functional implementation | CLI `score` / `batch` / `demo`; exit codes 0/1/2; refuses names and links | `src/cli.py`, `src/pipeline.py` |
| 9 | Non-AI baseline | baseline-v1: 0.55·strength + 0.45·need; high ≥ 80; hand calculations 6/6 | `src/outreach_scoring.py`, `results/manual_calc_check.csv` |
| 10 | AI component | Logistic regression (C = 1, balanced) on 15 features, explained by its top-3 contributions; depth-3 tree for comparison | `src/model.py`, `results/logreg_coefficients.csv` |
| 11 | Experimental methodology | W4: 5-fold × 10 cross-validation on train only. W5: plan committed first (4effac4), test opened once, paired bootstrap + McNemar, decision rule fixed in advance | `docs/weekly/week5/HYPOTHESIS.md` |
| 12 | Results and KPI evaluation | CV: LR balanced accuracy 0.87 vs 0.75. Test: 1.00 vs 0.89, difference +0.11 (CI 0.00–0.25), McNemar p = 0.5. KPIs T1–T7 all met | `results/metrics_cv.csv`, `results/experiment/`, `results/final/kpi_results.csv` |
| 13 | Error and failure analysis | Rules miss good leads that have a website (need capped at 75). Model's known failures: broken sites, thin templates, old reviews. B069 right partly by luck. DF-01 unknown review date | `results/error_cases_cv.csv`, `results/experiment/error_cases_test.csv`, `docs/weekly/week6/DEFECTS.md` |
| 14 | Privacy, ethics and human oversight | Public features only; private ID map git-ignored; every result says "check it yourself"; small businesses aren't judged as businesses | README, `docs/data_card.md` |
| 15 | Limitations | Small data, one labeller, one region, manual features, no broken-site feature, no real sales outcome | README → Limitations |
| 16 | Conclusion and future work | Use LR with the rule score next to it. Next: test set v2 of new businesses, site_broken feature, unknown dates in training, real outcomes | — |
| 17 | AI-use disclosure | Claude Code: code, tests, drafts; labels and data are mine | `docs/ai_use_log.md` |
| 18 | References | scikit-learn; course materials; TODO(Meti): add what you actually used | — |
| 19 | Appendices | Test log, KPI table, defect log, demo script, commit list | `docs/TEST_LOG.xlsx`, `results/final/` |
| — | Personal-contribution declaration | TODO(Meti) | — |
