# Week 3 — Slides outline

1. **Title**: Week 3: Functional Prototype · Muhamed Iseni · 131939
2. **Recap**: problem, user (me, selling websites to local businesses), baseline vs AI. One line each.
3. **Architecture**: the workflow Mermaid diagram from `docs/ARCHITECTURE.md`. *Screenshot 4*
4. **Workflow step by step**: clean → validate → features → baseline (→ model in Week 4) → explanation → my review.
5. **Live input → output**: the cafe example: 91/100 high, with the reasons. *Screenshot 1*
6. **Hand check**: 88 / 95 / 91, the same numbers the test W3-P01 checks.
7. **Validation and errors**: the invalid example, exit codes 0/1/2, a batch keeps going. *Screenshots 2–3*
8. **Features for the model**: the 15 features. The label is never read. Why "unaudited" is its own flag.
9. **Tests**: 16 new (normal, invalid, incomplete, unexpected, privacy, timing). 55/55 test-log cases PASS. *Screenshot 5*
10. **Performance**: under 0.1 ms median per lead. Synthetic 40/41 scored (the 1 is the planted duplicate).
11. **Security, privacy, misuse**: refuses names and contacts, label leakage blocked, local-only labelling page, the output isn't a send list.
12. **Limitations**: manual website checks, 2 cities, the baseline ignores footer year and recency, no model yet.
13. **Labelling progress**: 31 of 50 on 30.11 (17 / 9 / 5 unsure). Finishing B001–B020.
14. **Next (Week 4)**: logistic regression + tree, evaluate.py, metrics vs baseline, targets kept separate from results.
15. **AI-assistance disclosure**: Claude Code wrote features, pipeline, CLI, tests and the draft notes. I reviewed them, made the decisions and did the labelling.
