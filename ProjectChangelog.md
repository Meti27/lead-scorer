# Project changelog

---
### [2026-11-27] Week 2: data model, synthetic data, baseline, tests
**Changes:** Merged the collected pilot rows B021–B050. Added the shared input validation, the seeded synthetic generator (40 rows + 1 planted duplicate, no labels), the SQLite schema and builder, the baseline runner with a hand-calculation check (6/6), and a test-log builder fed by a real pytest run (51 tests, 25/25 cases PASS). Wrote the Week 1 retrospective notes, the Project Canvas, the Week 2 notes, slides and screenshot list, and updated the README.
**Files:** src/validate.py, src/check_data.py, scripts/{generate_synthetic,build_db,run_baseline,build_test_log}.py, data/schema.sql, data/synthetic/*, data/raw/pilot.csv, tests/test_{validate,baseline_manual,synthetic_and_db}.py, results/*, docs/{data_schema,data_card,decision_log,ai_use_log,STATUS,PROJECT_CANVAS,test_cases.csv,TEST_LOG.csv/.xlsx}, docs/weekly/week1-2/*, README.md, pyproject.toml
**Decisions:** D009–D013 (baseline identity, unlabelled synthetic data, 50-row target, keyword-gap fix pending, reject-don't-fix). An empty rating is valid only with 0 reviews. Moved the outputs from data/results/ to results/.
**TODOs:** Meti to decide D012 (category keyword gap), then tag baseline-v1. Fill the missing B021–B050 fields, recover the B001–B020 ID map, label 50 rows, take the Week 2 screenshots. Next: Week 3 (features, single-lead CLI, architecture).
---
### [2026-11-19] Course audit and environment setup
**Changes:** Audited the repo against the ECS-609 weekly deliverables and saved the brief and the status table. Added a pinned Python environment and pytest config. Converted the AI use log to the professor's 5-column format.
**Files:** docs/COURSE_REQUIREMENTS.md, docs/STATUS.md, requirements.txt, pyproject.toml, .gitignore, docs/ai_use_log.md, ProjectChangelog.md
**Decisions:** The baseline is src/outreach_scoring.py (to be tagged `baseline-v1` once Meti approves). 50 labelled rows target. Synthetic data stays unlabelled.
**TODOs:** Week 2 deliverables (overdue). Meti still has to label the 50 rows.
---
