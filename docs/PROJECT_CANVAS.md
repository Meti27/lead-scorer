# AI Project Canvas — Local Business Website-Lead Scorer

Muhamed Iseni · 131939 · ECS-609 Introduction to AI · SEEU Tetovo · Fall 2026-27
*AI-ASSISTED: assembled on 2026-11-27 from the Week 1 decisions (D001–D006) and README. Meti reviews it.*

| Block | Content |
|---|---|
| **Problem** | As a freelance web developer, I spend hours each week opening Maps listings and websites one by one to find businesses that would buy a website. Most of the ones I check are not worth contacting. |
| **Primary user** | One freelance web developer (me), doing outreach to local businesses in North Macedonia. |
| **User need** | A ranked shortlist: "which of these businesses should I contact first, and why?" |
| **Main software functionality** | Take a business's public features → validate them → score → rank → show the reasons. It never contacts anyone. |
| **AI component** | A supervised binary classifier (logistic regression; decision tree for comparison) that predicts P(good lead) from public features. It learns from my labels. |
| **Non-AI baseline** | The existing rule scorer from my outreach system: opportunity = 0.55 × business strength + 0.45 × digital need, high/medium/low at 80/65. |
| **Out of scope** | Sending emails or messages; finding contact details; scraping; writing outreach text; judging how good a business is; anything outside public listing and website signals. |
| **Inputs** | Category, city, rating, review count, review recency, photo band, opening hours, website yes/no, social-only, HTTPS, mobile-friendly, PageSpeed, footer year, menu/booking, chain. |
| **Processing** | Validation → features → rule score and/or model probability → explanation. |
| **Outputs** | Score 0–100 (rule) or probability 0–1 (model), priority, and a plain-English list of reasons. |
| **Data** | 50 real businesses collected by hand (public features only, pseudonymous IDs) + 40 synthetic rows for testing. Labels: mine, using the frozen rubric `rubric-v1`. |
| **Functional requirements** | Score one business or a CSV batch; reject invalid input with a clear message; explain every score; produce a ranked list. |
| **Non-functional requirements** | < 1 s per lead; runs offline on a laptop; no personal data in the repo; reproducible (fixed seeds, pinned versions); code I can explain line by line. |
| **KPIs (proposed targets, not results)** | Model F1 on the frozen test set higher than the baseline's; precision@5 ≥ baseline; 100% of valid inputs scored; 0 crashes on invalid input. |
| **Testing method** | pytest with normal, missing/zero, duplicate, edge and invalid cases; hand-calculated baseline examples; a test set frozen before any tuning. |
| **Risks** | Too few labels; labels from one person; regional skew; website features measured partly by eye; the model just copying the rule score. |
| **Privacy** | No names, addresses, phones, emails or URLs in Git; the ID map stays in `data/private/` (git-ignored). |
| **Limitations** | 50 rows gives wide error bars; North Macedonia only; features are recorded by hand and age over time. |

## 60-second pitch
Every week I look for local businesses that need a website. Most I check aren't worth contacting: they already have a good site, they're a chain, or they're too small to pay. My project learns my own judgement. I label real businesses as good or bad leads using a fixed rubric, then train a simple, explainable model on public signals like reviews, ratings and website quality. I compare it against the rule-based scorer I already use, on the same frozen test set. If the model ranks real leads higher than the rules do, it becomes part of my outreach tool. If it doesn't, I'll have measured that honestly.
