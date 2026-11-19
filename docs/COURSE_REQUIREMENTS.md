# Course requirements — ECS-609 Intro to AI project (Lead Scorer)

> Copied verbatim from Meti's working brief (2026-11-19) so every future work session has it.
> Note added in the repo (2026-11-19): the tag `rubric-v1` is the **labelling** rubric. The non-AI
> scoring baseline is `src/outreach_scoring.py` (decision D009 in `docs/decision_log.md`).

---

## 0. Who I am and what this is

I'm Muhamed Iseni (Meti), student ID 131939, SEEU Tetovo campus, course **ECS-609 Introduction to Artificial Intelligence** (Fall 2026-27, Prof. Dr. Azir Aliu).

This repo is my **individual, approved project**: **Local Business Website-Lead Scorer** — a tool that takes a local business (name, category, city, website URL or "no website") and outputs a lead score/priority telling a freelance web developer how likely the business is to need a new website. It feeds my own freelance outreach pipeline.

- **Non-AI baseline:** the hand-written rule-based scoring rubric (frozen as git tag `rubric-v1`).
- **AI component:** a trained ML model (classifier or regressor) on website/business features, compared against the baseline on the **same** data, test cases and metrics.
- **Labels:** I (Meti) give the ground-truth labels myself. You never invent labels.

Your job: get the repo to the point where every weekly deliverable below exists, works, and is honestly documented. First audit what already exists, then fill the gaps. Don't rebuild what's already there and working.

---

## 1. Hard rules (from the professor's Academic Integrity policy — not optional)

The course policy **prohibits** inventing results, screenshots, commits, citations or data, and **prohibits** submitting substantially AI-generated code/reports/conclusions as my own original work. So:

1. **Never fabricate.** Every number in any report/table must come from a script you actually ran, with its output saved to `results/`. If something wasn't run, write `NOT YET RUN` / `UNVERIFIED`.
2. **Never fake labels, user feedback, interviews, screenshots or test results.** Leave a clearly marked `TODO(Meti): …` placeholder instead.
3. **Log all your work in `docs/AI_USE_LOG.md`** using the professor's format (one row per meaningful action):
   `| Date / Tool | Purpose | Prompt or action | What Meti accepted / changed | How it was verified |`
   Fill the first three columns yourself; leave the last two as `TODO(Meti)` unless I've told you.
4. **Keep `docs/DECISION_LOG.md`**: date, decision, alternatives considered, reason. Mark which decisions are proposals awaiting my approval.
5. **Status labels everywhere** (the professor requires this distinction in every weekly report): `PLANNED` · `COMPLETED` · `TESTED` (with evidence link) · `INCOMPLETE/UNVERIFIED` · `AI-ASSISTED`. A feature only counts as complete when there's code + a test/demo/measured output for it.
6. **Report prose and conclusions:** draft as bullet-point *notes* and outlines for me to write up in my own words, not polished final prose. Mark these files `DRAFT NOTES — Meti to rewrite`.
7. **Keep the code explainable.** I have an oral defense with a professor-chosen live modification and **no AI allowed**. Prefer simple, readable code (scikit-learn, pandas, SQLite) over clever abstractions. Comment the *why*. Add `docs/DEFENSE_NOTES.md` explaining every module, where to change things (e.g. "to change the threshold, edit X line Y"), and likely modification requests.
8. **Data & privacy:** only public business info (name, category, city, public website signals). No personal data (owner names, personal phones/emails). Use anonymized IDs (`biz_0001`) in committed datasets. Week 2 baseline must use **synthetic data only**.
9. **Freeze test cases before tuning.** Put the evaluation test set in `data/frozen_test/` and tag it (e.g. `tests-frozen-v1`) before any model tuning. Never tune on it.
10. Don't push, tag, or rewrite history without telling me. Small, descriptive commits (repository history is graded evidence).

---

## 2. How I'm graded (so you prioritize correctly)

| Component | Points |
|---|---|
| Weekly progress (best 10 of 13 checkpoints, 0–4 each) | 40 |
| Project milestones (weeks 2, 4, 7, 12; 5 each) | 20 |
| Final working product (functionality, AI method, evaluation, personalisation, responsible use) | 25 |
| Individual defense (oral Qs, live demo, live modification) | 10 |
| Documentation & reflection (README, Data Card, Decision Log, AI disclosure, reflection) | 5 |

Weekly rubric: 4 = complete, well-explained, independently demonstrated · 3 = objective done with valid evidence · 2 = partial · 1 = minimal · 0 = no verifiable evidence. Late work is capped (≤24h → max 3/4, 24–72h → max 2/4).

"A successful project is not necessarily complex. It solves a clear problem, uses an appropriate AI method, works reliably, is evaluated honestly and can be explained fully by its author."

**Every week I must submit:** a presentation adapted to my project, a weekly progress report, evidence of completed work, current code/repo link, and a specific plan for next week. The professor's example project (SmartAttend AI) is a *structure* template only — do not copy its topic, data, tech or results.

---

## 3. Target repo structure

```
lead-scorer/
├── README.md                  # what, why, install, run, demo, results summary, limitations
├── requirements.txt / pyproject.toml
├── src/lead_scorer/
│   ├── features.py            # website/business feature extraction
│   ├── baseline.py            # rule-based scorer (rubric-v1) — NO AI
│   ├── model.py               # ML model train/predict
│   ├── validate.py            # input validation
│   ├── pipeline.py            # input → features → score → output
│   └── cli.py                 # (and/or a minimal web UI / Streamlit) for the demo
├── data/
│   ├── schema.sql             # or schema.json
│   ├── synthetic/             # generator script + generated dataset
│   ├── pilot/                 # anonymized real public-business data (labels by Meti)
│   └── frozen_test/           # frozen evaluation set
├── scripts/                   # generate_synthetic.py, run_baseline.py, train.py, evaluate.py, experiment.py
├── tests/                     # pytest: normal, missing/zero, duplicate, edge, invalid inputs
├── results/                   # raw outputs, metrics JSON/CSV, plots (all script-generated)
└── docs/
    ├── COURSE_REQUIREMENTS.md # this file
    ├── PROJECT_CANVAS.md
    ├── DATA_DICTIONARY.md
    ├── DATA_CARD.md
    ├── ARCHITECTURE.md        # with Mermaid diagram
    ├── TEST_LOG.csv           # id, week, case type, input, expected, actual, pass/fail, evidence
    ├── AI_USE_LOG.md
    ├── DECISION_LOG.md
    ├── DEFENSE_NOTES.md
    ├── weekly/week1..week6/   # report notes + slide outline per week
    └── final/                 # final report outline, presentation outline, demo script
```

Adapt to what already exists — don't move working code around just to match this.

---

## 4. Deliverables week by week

For **each** week create `docs/weekly/weekN/REPORT_NOTES.md` (answers to the professor's report questions, as notes) and `docs/weekly/weekN/SLIDES_OUTLINE.md` (slide-by-slide outline, ~10–14 slides, ending with Deliverables & Evidence table + Next Steps + AI-assistance disclosure slide). Every week's notes must contain the status labels from §1.5 and a concrete plan for the next week.

### Week 1 — Project Proposal & AI Project Canvas (4 pts)
Define one specific user, one clear problem, one measurable AI capability; small enough for six weeks. Must separate: (1) main software functionality, (2) AI component, (3) non-AI baseline, (4) out-of-scope features.
**Prepare:** completed Project Canvas · problem statement · primary user & need · functional + non-functional requirements · inputs → processing → expected outputs · initial data model/schema · non-AI baseline · proposed KPIs & testing method · risks, privacy, limitations · 60-second pitch.
**Report questions:** What problem did I select? Who is the primary user? What will the minimum working version do? What exactly is the AI component? What is my non-AI baseline? How will I measure success? What's out of scope? What feedback did I receive (`TODO(Meti)`)? What will I complete next week?
**Files:** `MuhamedIseni_Week1_Canvas.pdf`, `MuhamedIseni_Week1_Report.pdf`, optional diagrams/mockups. → produce the markdown sources; I'll export to PDF.

### Week 2 — Dataset, Data Model & Baseline System (milestone)
Build the data structure and a simple working solution **without AI**, on **synthetic data only**, whose outputs can be checked by hand.
**Prepare:** DB schema / structured data model · data dictionary for every field · synthetic dataset (+ reproducible generator with fixed seed) · preprocessing description · non-AI baseline implementation (rubric-v1) · manual calculation / expected-output examples · ≥4 important test cases · test log with expected vs actual · repo link · startup instructions.
**Required evidence:** screenshot of DB/data structure · screenshot of baseline output · tests for: a normal case, missing/zero data, duplicate data, one relevant edge case · expected-vs-actual comparison · run instructions. (Generate the outputs to screenshot; list in notes exactly which screenshots I need to take — don't fake them.)
**Report questions:** What did I implement? Entities & relationships? How was the synthetic data created? What rules does the baseline use? Which tests passed/failed? Problems encountered? Plan for Week 3?
**Files:** `MuhamedIseni_Week2_Report.pdf`, schema file, synthetic dataset, source/repo link, `Week2_Test_Log.xlsx` or `.csv`.

### Week 3 — Functional Prototype Development
Complete workflow from input to output.
**Prepare:** system architecture · workflow description · first functional prototype · valid input → output example · input validation · error handling · tests for normal cases · tests for invalid/incomplete/unexpected inputs · security, access, privacy, misuse considerations · technical limitations · short demo.
**Submit:** Week 3 presentation · progress report · updated source code · architecture/workflow diagram (Mermaid in `ARCHITECTURE.md`) · test log · short demo video (write me a `docs/weekly/week3/DEMO_SCRIPT.md` so I can record it).

### Week 4 — Results, Metrics & Evaluation (milestone)
Show how the system produces, displays and evaluates results. Choose metrics that fit the task (classification: accuracy, precision, recall, F1, confusion matrix; regression/ranking: MAE/MSE, precision@k; plus response time, % successful cases, error rate, comparison with baseline).
**Prepare:** selected metrics + justification for each · results so far · tables/graphs (generated by `scripts/evaluate.py` into `results/`) · expected vs actual · normal, boundary and exceptional test cases · error & failure analysis · user-facing explanations (why a lead got its score) · human-oversight & correction procedure (I review before outreach) · privacy, fairness, security, ethics · limitations & unverified components.
**Rule:** clearly separate *proposed targets* from *actual measured results*. A target is never shown as a result.
**Submit:** Week 4 presentation · report · results tables/graphs · updated test log · screenshots/demo.

### Week 5 — AI Experiment & Model Comparison
Controlled experiment: AI component vs the non-AI baseline (and optionally a second ML model), using the **same data, same test cases, same metrics**.
**Prepare:** experimental question · hypothesis · experimental dataset (frozen test set) · description of the model · prompt (only if generative AI is used) · model parameters/config · raw results · baseline results · objective comparison table · error analysis · AI failure cases (concrete examples) · decision on whether AI adds measurable value (state honestly even if it doesn't) · experimental limitations.
**Submit:** Week 5 presentation · experimental report · test dataset · model log (`results/model_log.jsonl` with params, seed, data version, metrics, timestamp) · comparison table · updated source code.

### Week 6 — Final Verification & Defense Preparation
Finish the product and retest the whole workflow end to end. Any functionality without evidence → marked incomplete/unverified.
**Prepare:** final prototype · install & run instructions · demonstration dataset · complete final testing · final KPI results · evidence of defects and corrections (log them in TEST_LOG with before/after) · retesting after corrections · system limitations · ethics & privacy · AI-use disclosure · final report · final presentation · demonstration script.
**Submit:** Week 6 presentation · progress report · final source code · README · dataset · final test log · draft final report · draft final presentation.

### Final — Report, Prototype & Individual Defense
**Must have:** final report · final presentation · source/repo link · README + install instructions · dataset · test log with actual results · AI-vs-baseline comparison · prototype demo or video · AI-use disclosure · personal-contribution declaration (`TODO(Meti)` — I write this).
**Final report structure (outline in `docs/final/REPORT_OUTLINE.md`, with notes + pointers to evidence for each section):**
Title & student info · Abstract · Problem & motivation · Target users & requirements · Scope & exclusions · System architecture · Data & methodology · Functional implementation · Non-AI baseline · AI component · Experimental methodology · Results & KPI evaluation · Error & failure analysis · Privacy, ethics & human oversight · Limitations · Conclusion & future work · AI-use disclosure · References · Appendices.

---

## 5. How to work

1. **Audit first.** Read the whole repo, git log and tags (`rubric-v1` etc.). Write `docs/STATUS.md`: a table of every deliverable in §4 → `EXISTS & WORKS` / `EXISTS, BROKEN` / `MISSING`, with file paths. Show me this before building anything big.
2. Ask me anything you genuinely can't infer (e.g. label definition, score scale, which features are in rubric-v1). Don't guess on things that change results.
3. Then work week by week in order. After each week: run all tests, regenerate results, update TEST_LOG, AI_USE_LOG, DECISION_LOG, STATUS.md, and commit with a message like `week2: synthetic data generator + baseline tests`.
4. Keep `README.md` current: one-command setup, one-command demo, how to run tests, how to reproduce every number in the results.
5. At the end, give me a checklist of everything **I** must still do myself (labels, screenshots, recording the demo video, rewriting report prose in my own words, PDF exports, feedback received, personal-contribution declaration, filling "accepted/changed/verified" in the AI log).

## 6. Definition of done
- `pytest` passes; tests cover normal, missing/zero, duplicate, edge and invalid inputs.
- Every metric in any doc traces to a file in `results/` produced by a committed script.
- Baseline vs AI comparison on the frozen test set exists, with an honest verdict.
- README, Data Card, Data Dictionary, Architecture, Decision Log, AI Use Log, Defense Notes all present.
- Weekly notes + slide outlines for weeks 1–6 and final outline exist, with status labels.
- I can run the demo end-to-end from a clean clone with the README instructions.
