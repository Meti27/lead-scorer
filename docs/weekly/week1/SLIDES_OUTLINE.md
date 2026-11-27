# Week 1 — Slides outline (retrospective)

1. **Title** — Local Business Website-Lead Scorer · Muhamed Iseni · 131939
2. **The problem** — hours of manual lead checking; most leads aren't worth it
3. **Primary user and need** — me as a freelancer; "who do I contact first, and why?"
4. **Inputs → processing → outputs** — public features → validate → score → ranked list with reasons
5. **Main functionality vs AI vs baseline vs out of scope** — four boxes (from the canvas)
6. **AI component** — binary classifier learning from my rubric labels
7. **Non-AI baseline** — the outreach rule scorer formula
8. **Data plan** — collected by hand, public features only, pseudonymous IDs, 50-row pilot
9. **Labelling rubric v1** — checks A–D, all must pass; `unsure` ≤ 10%
10. **KPIs and testing (proposed targets)** — F1 / precision@5 vs baseline on a frozen test set
11. **Risks, privacy, limitations**
12. **Deliverables and evidence** — table: canvas, rubric, schema → paths
13. **Next steps (Week 2)** — schema, synthetic data, baseline, tests
14. **AI-assistance disclosure** — Claude used for brainstorming and document structure (see `docs/ai_use_log.md`)
