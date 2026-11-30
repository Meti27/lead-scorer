# Week 2 — Slides outline

1. **Title** — Week 2: Dataset, Data Model and Baseline · Muhamed Iseni · 131939
2. **Recap** — problem, user, AI component vs baseline (one line each)
3. **Data model** — ER diagram: business → label / baseline_score / prediction. *Screenshot 1–2*
4. **Data dictionary** — key fields + validation rules (`docs/data_schema.md`)
5. **Synthetic data** — seed 42, 40 rows + 1 planted duplicate, no labels (and why)
6. **Baseline rules** — strength + need → opportunity formula and thresholds
7. **Manual calculation** — walk through M1 and M6 step by step. *Screenshot 4*
8. **Baseline output** — 17 high / 10 medium / 13 low on synthetic data. *Screenshot 3*
9. **Tests** — 27 cases (normal, missing/zero, duplicate, edge, invalid), 27/27 PASS. *Screenshots 5–6*
10. **Problems found** — category keyword gap: found in the hand calculations, fixed (D012) and re-checked; unaudited site = no need; the rating fix
11. **Real pilot status** — 50 collected, 0 labelled, 30 rows incomplete
12. **Deliverables and evidence** — the table from REPORT_NOTES
13. **Next steps (Week 3)** — features, single-lead CLI, architecture diagram, demo
14. **AI-assistance disclosure** — Claude Code wrote the generator, validation, DB builder, tests and draft notes; I reviewed them, chose the decisions, and wrote the labels and the final report
