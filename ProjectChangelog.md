# Project changelog

---
### [2026-12-17] Lead Finder: local web page for finding leads
**Changes:** New separate tool in `finder/`: choose country, city and niches; get businesses with good / bad / check verdicts (Week 5 model unchanged), reasons, and contacts in suggested order. Sources: Google Maps through Apify (spending cap) or OpenStreetMap (free, no verdict). City lookup through Nominatim; a busy Overpass server is retried.
**Files:** finder/*, tests/test_finder.py, README.md, docs/decision_log.md, .gitignore
**Decisions:** D023 (proposed). Contact order is a rule of thumb, not measured. Local only; results saved in data/private/searches/.
**TODOs:** Google Maps source not yet run live (costs Apify credit). Record replies to measure which contact works. AI use log has no entry for this work yet (the file was missing from the working folder).

---
### [2026-12-15] Week 6: final verification, defects fixed, final KPIs, submission drafts
**Changes:** Clean-clone retest from GitHub found 5 defects: DF-01 unknown review date shown to the ML model as "no" (now "unknown (counted as no)" + warning; model unchanged); DF-02 scipy not pinned; DF-03 stale committed pilot baseline results; DF-04 CSV without required columns "scored" with exit 0 (now refused, exit 1); DF-05 rating with 0 reviews accepted (now rejected). Regression tests W6-F01–F07 (121 tests, 80/80 cases PASS). New `scripts/final_kpis.py` (KPI table from results + 12-input crash probe: 0 crashes) and `scripts/final_retest.sh` (fresh clone → every README command → log; 20/20 OK on e1dce6a). README rewritten for the final version. DEFENSE_NOTES, demo script, defect log, Week 6 report/slides and DRAFT final report/slides.
**Files:** src/{validate,cli,pipeline,model}.py, requirements.txt, results/baseline_pilot.*, results/final/*, scripts/final_kpis.py, scripts/final_retest.sh, tests/test_week6_final.py, docs/{test_cases.csv,TEST_LOG.*,STATUS.md,DEFENSE_NOTES.md,decision_log.md,ai_use_log.md,data_card.md}, docs/final/REPORT_OUTLINE.md, docs/weekly/week6/*, tools/submission/week6.py, README.md
**Decisions:** D022 — no model/feature changes after the Week 5 test; defects fixed in validation, messages and docs only.
**TODOs:** Meti: rewrite the final report/slides in own words, personal-contribution declaration, feedback, AI-log accepted/verified columns, record the demo, rehearse DEFENSE_NOTES modifications without AI.
---
### [2026-12-15] Week 5: controlled experiment on the frozen test set
**Changes:** Committed the plan (question, hypothesis, decision rule) before opening the test set (4effac4); added `scripts/experiment.py` (checks hashes + committed plan, runs once, locks) and 7 tests (da040cd); ran it once: logistic regression 13/13, tree 13/13, baseline 11/13, dummy 9/13; LR − baseline balanced accuracy +0.11 (95% CI 0.00–0.25) → verdict "promising but not proven". Baseline misses = the 2 good leads with websites (B029, B069). Wrote Week 5 notes, experimental report, 10-slide deck and the `weekly report/week 5/` bundle. Report/slide/screenshot builders now live in `tools/submission/` (the scratch copies were wiped).
**Files:** docs/weekly/week5/{HYPOTHESIS,REPORT_NOTES}.md, scripts/experiment.py, tests/test_week5_experiment.py, results/experiment/*, results/model_log.jsonl, docs/{decision_log,test_cases,TEST_LOG,STATUS,ai_use_log}.*, README.md, tools/submission/*
**Decisions:** D021 — test the Week 4 models unchanged (no site_broken feature, no tuning); decision rule fixed before the run. `--redraw` only re-renders charts from saved results.
**TODOs:** Meti: confirm the practical decision (use LR as main ranking, rule score alongside), fill "Feedback received", check the AI-assistance wording. Future: test set v2 with new businesses; site_broken feature.
---
### [2026-12-09] Submission bundle for Weeks 1–4
**Changes:** Built `weekly report/week 1..4/` with every file the course asks for: reports as PDF (+ editable .docx), Week 1 canvas and workflow diagram, Week 2 schema/synthetic data/test log/source zip/repo link/ER diagram, Week 3 deck (12 slides, speaker notes), architecture + workflow diagrams, source zip, test log and a 91 s demo video, Week 4 report/deck/results/test log. Screenshots and the video show real command output; Week 2 and 3 output was captured from their own commits (f8274ba, cc270f9) in temporary worktrees, Week 4 from a worktree of HEAD (so `results/model_log.jsonl` was not touched).
**Files:** .gitignore, docs/ai_use_log.md, ProjectChangelog.md (the bundle itself is git-ignored)
**Decisions:** Each week's files reflect that week's state (e.g. Week 2 = 77 tests / 39 cases, Week 3 = 93 / 55). Week 4 report keeps Meti's own shortened AI-assistance wording from the .odt. Bundle not versioned (generated, duplicates repo content).
**TODOs:** Meti: fill "Feedback received" (and Week 1 question 8) in the editable .docx files and re-export; the video is silent; record a voice-over if the course expects narration.
---
### [2026-12-03] Week 4 weekly progress form
**Changes:** Built Meti's Week 4 Weekly Progress Form (.docx) in the course form layout: all form fields, metrics + justification, run-2 results, error analysis, edge cases, limitations, oversight, privacy/ethics, 4 result charts, checkpoint rubric. Every number comes from `results/` and REPORT_NOTES.md.
**Files:** docs/weekly/week4/MuhamedIseni_Week4_Report.docx, docs/STATUS.md, docs/ai_use_log.md, .gitignore
**Decisions:** The classmate's file was used only as a layout template; none of her text, images or metadata are in the output, and her file is git-ignored. LibreOffice lock files are git-ignored.
**TODOs:** Meti: fill "Feedback received", check the AI-assistance wording, read it through before submitting, export to PDF if required.
---
### [2026-12-02] Week 4 presentation
**Changes:** Built the Week 4 PowerPoint (15 slides, native editable charts, speaker notes in first person) from the run-2 results: data, method, metrics, targets vs measured, results, run 1 → run 2, website errors, confusion matrices, learned weights, error analysis, explanations, oversight, fairness/limits, next steps + AI disclosure.
**Files:** docs/weekly/week4/MuhamedIseni_Week4_Presentation.pptx, docs/STATUS.md, docs/ai_use_log.md
**Decisions:** Colours match the result charts (baseline blue, logistic regression orange, tree aqua, dummy grey).
**TODOs:** Meti: rehearse with the speaker notes; Weeks 2–3 presentations if they are still due.
---
### [2026-12-02] Week 4 run 2: website businesses added to training
**Changes:** Merged Meti's B071–B090 (20 businesses with websites; B075 set to a good lead per Meti; source `maps` → `google_maps`; identities moved to `data/private/`). Added `scripts/extend_train.py` (training v2 = v1 + new rows, checks the test hash, never takes test rows). `evaluate.py` now reads the current training file from the manifest, and chart titles use the real row count. Reran: LR balanced accuracy 0.87 ± 0.02 vs baseline 0.75; the site-quality features now carry weight. Rewrote the Week 4 notes around run 1 → run 2. Recorded D019 (B021) and D020.
**Files:** data/raw/pilot.csv, data/train/train_v2.csv, data/frozen_test/MANIFEST.json, scripts/extend_train.py, scripts/evaluate.py, tests/test_week4_model.py, results/*, docs/weekly/week4/*, docs/{decision_log,ai_use_log,data_card,STATUS,test_cases}.*, docs/TEST_LOG.*, README.md
**Decisions:** D019, D020 (new rows go to training only; test v1 frozen).
**TODOs:** Optional before Week 5: a `site_broken` feature (B071/B072/B075/B080). Meti: screenshots, Week 3/4 reports, AI-log columns. Week 5: one run on the frozen test set.
---
### [2026-11-30] Week 4: data v0.3, frozen split, models, evaluation
**Changes:** Dropped B001–B020 (bad data, archived) and merged Meti's labelled B051–B070 (identities moved to `data/private/`, source `google_maps`). Froze the test split (30 train / 13 test, seed 42, hashed, tag `tests-frozen-v1`). Added four models (dummy, rule baseline at ≥ 80, logistic regression, depth-3 tree) with plain-language explanations, and a cross-validated evaluation on the training set only (metrics, CIs, charts, error cases, operational stats, model log). Added `--model` to the CLI. Targets were committed before the first run. 10 new tests; 103 pass, 65/65 logged cases PASS.
**Files:** data/raw/pilot.csv, data/raw/excluded_B001-B020.csv, data/train/, data/frozen_test/, src/model.py, src/pipeline.py, src/cli.py, src/validate.py, scripts/freeze_split.py, scripts/evaluate.py, tests/test_week4_model.py, results/*, docs/weekly/week4/*, docs/{ARCHITECTURE,STATUS,data_card,data_schema,decision_log,ai_use_log,test_cases}.md/csv, README.md
**Decisions:** D016 (drop B001–B020), D017 (freeze test now; Week 4 = CV on train only), D018 (fixed thresholds: baseline ≥ 80, ML ≥ 0.5).
**TODOs:** Meti: re-check B021's label (48-month-old review), screenshots, Week 4 report. Week 5: a single run on the frozen test set, comparison table, verdict. Website-quality features need more labelled businesses with websites.
---
### [2026-11-30] Week 3: functional prototype
**Changes:** Added feature extraction (15 features, no label), a single-lead pipeline (clean → validate → features → baseline → explained result, with a model hook for Week 4) and a CLI (`score`, `batch`, `demo`) with exit codes 0/1/2. Added a demo set, 16 Week 3 tests, the architecture doc with Mermaid diagrams, security/privacy/limitations, and Week 3 notes, slides and demo script. Batch summaries store repo-relative paths, so no home folder ends up in Git.
**Files:** src/features.py, src/pipeline.py, src/cli.py, data/demo/demo_leads.csv, tests/test_week3_prototype.py, docs/ARCHITECTURE.md, docs/weekly/week3/*, docs/test_cases.csv, docs/TEST_LOG.*, docs/STATUS.md, docs/decision_log.md (D014, D015), docs/ai_use_log.md, README.md, results/cli_*
**Decisions:** D014: the scorer refuses identifying fields and drops labels. D015: an unknown website check counts as 0 plus a `site_unaudited` flag.
**TODOs:** Meti: finish labelling B001–B020, record the Week 3 demo, take the screenshots. Week 4: model.py + evaluate.py.
---
### [2026-11-30] Labelling web app
**Changes:** Added a local web page for labelling (`scripts/label_app.py` + `label_app.html`, stdlib only, bound to 127.0.0.1): buttons and keyboard shortcuts for labels, feature dropdowns, a rubric checklist that writes the note, Maps/website/PageSpeed buttons, and a search-and-save box for finding businesses with no saved name (B001–B020). Tested by 5 tests and in Chrome on a scratch copy. 77 tests, 39/39 cases PASS.
**Files:** scripts/label_app.py, scripts/label_app.html, tests/test_label_app.py, docs/test_cases.csv, docs/TEST_LOG.*, README.md, docs/weekly/week2/*, docs/STATUS.md
**Decisions:** Names and links found through the page go only to data/private/id_map_found.csv. The page never receives baseline scores.
**TODOs:** Meti: find B001–B020 on Maps (by rating and review count), fill the features, label all 50 rows.
---
### [2026-11-30] Baseline category fix (D012), baseline-v1 tag, labelling helper
**Changes:** The baseline now gives all 13 rubric fit categories full fit points. Before, car_service/hotel/bakery/bar/shop/trades got 10. Updated the M3/M6 hand calculations by hand and re-checked them (6/6). Tagged `baseline-v1`. Added `scripts/label_helper.py`, an interactive tool that fills missing features and labels pilot rows with saving after each business, plus 7 tests for it. 72 tests, 34/34 logged cases PASS.
**Files:** src/outreach_scoring.py, data/synthetic/manual_cases_expected.csv, scripts/label_helper.py, tests/test_label_helper.py, tests/test_baseline_manual.py, docs/test_cases.csv, docs/TEST_LOG.*, docs/weekly/week2/*, docs/decision_log.md, docs/STATUS.md, README.md, results/*
**Decisions:** D012 accepted. The helper hides the baseline score so the labels stay independent of it.
**TODOs:** Meti: fill B021–B050 features and label the 50 rows with the helper; recover the B001–B020 ID map; take the Week 2 screenshots. Next: Week 3.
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
