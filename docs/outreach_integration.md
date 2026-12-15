# Outreach-system integration

## Purpose

The operational outreach system and the university lead-scorer solve connected problems, but they are not identical:

- The outreach system discovers businesses, researches contact channels, prioritizes leads, and prepares outreach queues.
- The course project studies the narrower AI question: can public, privacy-safe business features rank promising website leads better than a transparent rule baseline?

This repository therefore reuses only the data preparation and qualification logic needed for the AI project.

## Selected and adapted

### From `scripts/scoring.py`

The rating, review-count, category-fit, and score-reason logic became `src/outreach_scoring.py`. Its data-completeness component was changed to use only course-safe fields. It no longer rewards addresses, phone numbers, or Maps URLs.

### From `scripts/analyze_presence.py`

The separation between business strength and digital need was retained. The course version calculates website need from `has_website`, `social_only`, HTTPS, mobile friendliness, PageSpeed, and menu/booking features. Opportunity remains a weighted combination:

```text
opportunity = 0.55 × business strength + 0.45 × digital need
```

### From `scripts/scraper.py`

The useful transformation boundary became `src/prepare_maps_data.py`: raw records are split into a public feature table and a private identity map. The API-calling and outreach-specific output code was not copied.

### Existing analyzed data

`src/import_outreach_data.py` exports an explicit allowlist of non-identifying columns from private analyzed packets. The committed `data/samples/outreach_anonymized.csv` contains 20 such rows. The exported priority fields are outputs of the old rule system, not human labels and not ML ground truth.

## Deliberately excluded

These outreach-system components are outside the AI-course scoring scope and could expose contact data or create messaging side effects:

- Contact discovery and Tavily caches
- Emails, phone numbers, social-profile URLs, addresses, and Maps URLs
- Demo matching and message drafting
- Email and Telegram queue generation
- Dispatch scripts
- Outreach ledgers, opt-out records, and delivery state
- API credentials, `.env` files, logs, raw dumps, and virtual environments

## How this improves the real outreach system

The existing rule baseline remains usable immediately. Once the course dataset has enough independently assigned labels, logistic regression and a decision tree can be evaluated against it. If a trained model performs better and remains interpretable, the outreach pipeline can later consume its probability as one qualification signal. Eligibility filters and suppression rules should remain separate from the ML probability.

## Claim boundary

What works now:

- Privacy-safe feature preparation
- Outreach-data anonymization
- Explainable rule-based scoring
- Ranking output
- Automated tests

What is now done (December 2026):

- Human labels for 70 real businesses (B021–B090)
- Logistic regression and a decision tree, evaluated against the rule baseline (cross-validation in Week 4, the frozen test set once in Week 5: logistic regression 13/13, rules 11/13, "promising but not proven")

What is not complete:

- A larger training dataset and a second, unseen test set
- Integration of the trained model into the live outreach pipeline (the CLI can already output its probability: `--model logreg`)
