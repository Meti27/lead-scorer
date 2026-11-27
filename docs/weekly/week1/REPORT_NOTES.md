# Week 1 — Report notes (retrospective)

*Week 1 was submitted in October as PDFs, which aren't in the repo. These notes rebuild it from the repo (README, decision log D001–D006, rubric) so the repo has a Week 1 record. AI-ASSISTED.*

| Item | Status | Evidence |
|---|---|---|
| Project selected and approved | COMPLETED | D001 in `docs/decision_log.md` |
| Project Canvas | COMPLETED (submitted as PDF); markdown copy rebuilt | `docs/PROJECT_CANVAS.md` |
| Labelling rubric v1 | COMPLETED, frozen | `docs/labelling_rubric.md`, tag `rubric-v1` |
| Initial schema | COMPLETED | `docs/data_schema.md` |
| Feedback received | TODO(Meti) | — |

**What problem did I select?** Finding local businesses that are worth offering a website to takes hours of manual checking. Most businesses I check aren't good leads.

**Who is the primary user?** Me, as a freelance web developer doing local outreach.

**What will the minimum working version do?** Score a business from its public features, rank a list, and show why each score was given.

**What exactly is the AI component?** A supervised binary classifier (logistic regression, with a decision tree to compare) trained on my rubric labels. It outputs P(good lead).

**What is my non-AI baseline?** The rule scorer from my outreach system (0.55 × strength + 0.45 × digital need). See D009.

**How will I measure success?** F1, precision and recall on a frozen test set, plus precision@5 for ranking, all compared with the baseline. Also response time and the share of inputs handled.

**What's out of scope?** Contacting businesses, finding contact details, scraping, writing messages.

**What feedback did I receive?** TODO(Meti)

**Plan for Week 2:** data model, data dictionary, a seeded synthetic dataset, the baseline running on it with hand-checked examples, and a test log.
