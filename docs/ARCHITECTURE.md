# Architecture

*AI-ASSISTED (Claude Code, 2026-11-30). Status per part in the table at the bottom.*

## What the system does

It takes the public facts about a local business (from the Maps listing, plus a quick check of the business's website) and suggests how good a website-sales lead it is. That is the opportunity score, a priority and the reasons for it. **I decide**: no business is contacted without me checking it first.

## Workflow (one business)

```mermaid
flowchart LR
    A["Input<br/>CLI flags or one CSV row<br/>(no names / contacts / links)"] --> B["clean_input<br/>trim, drop label,<br/>refuse private + unknown fields"]
    B --> C{"validate<br/>row_errors()"}
    C -- "errors" --> E["'Please fix' list<br/>exit code 2"]
    C -- "valid" --> D["features<br/>to_features()<br/>15 numbers"]
    C -- "valid" --> F["Rule baseline<br/>baseline-v1<br/>strength + need → opportunity"]
    D --> G["ML model (optional, --model logreg)<br/>P(good lead) + top 3 reasons"]
    F --> H["Result<br/>score, priority, reasons,<br/>warnings, time"]
    G --> H
    H --> I["Human review (me)<br/>check listing + site<br/>before any outreach"]
```

## Data and tools around it

```mermaid
flowchart TB
    subgraph collect["Collecting (me, by hand)"]
        M["Google Maps listing"] --> P["data/raw/pilot.csv<br/>features + my label"]
        M --> X["data/private/id_map*.csv<br/>names + links<br/>(git-ignored)"]
        L["scripts/label_app.py<br/>local labelling page"] --> P
        L --> X
    end
    S["scripts/generate_synthetic.py<br/>seed 42"] --> SY["data/synthetic/<br/>synthetic_leads.csv"]
    P --> V["src/validate.py"]
    SY --> V
    V --> PL["src/pipeline.py"]
    PL --> CLI["src/cli.py<br/>score / batch / demo"]
    CLI --> R["results/cli_*.csv<br/>+ .summary.json"]
    P --> DB["scripts/build_db.py → data/leads.db<br/>(SQLite, regenerable)"]
```

## Modules

| File | Job | Called by |
|---|---|---|
| `src/validate.py` | One definition of a valid row (allowed values, ranges, contradictions, duplicates) | check_data, pipeline, scripts, labelling app |
| `src/features.py` | Row → 15 numbers for the model (never reads the label) | pipeline, Week 4 model |
| `src/outreach_scoring.py` | Rule baseline, frozen as tag `baseline-v1` | pipeline, score_leads, run_baseline |
| `src/pipeline.py` | `score_lead(raw)`: clean → validate → features → baseline (→ model) → explained result | cli |
| `src/cli.py` | Command line: `score` (one business), `batch` (a CSV), `demo`; `--model logreg/tree` | me |
| `src/model.py` | Dummy, rule baseline as a classifier, logistic regression, tree; `explain()`; save/load | pipeline, evaluate |
| `scripts/freeze_split.py` | One-time stratified train/test split, hashed (`tests-frozen-v1`) | me, once |
| `scripts/evaluate.py` | Cross-validated metrics, charts, final models → `results/` | me |
| `scripts/label_app.py` + `.html` | Local page for filling features and labelling (127.0.0.1 only) | me |

## Input validation and error handling

- **Every problem is reported at once**, as a list naming the field ("rating out of range (1.0-5.0)"), not just the first one.
- **Bad input never crashes:**
  - Missing or unreadable file, header-only CSV, binary file → one message, exit code 1.
  - Invalid values → "Please fix" list, exit code 2.
  - A missing CLI flag → argparse usage message, exit code 2.
- **A batch keeps going:** bad rows and duplicate IDs are rejected and listed, and the rest are scored.
- **Exit codes:** 0 = scored, 1 = file problem, 2 = invalid input.

Tests W3-P02–P07 and W3-C02–C05 cover this.

## Security, access, privacy and misuse

| Risk | What the system does |
|---|---|
| Personal or identifying data ends up in Git or in results | The scorer **refuses** name, phone, email, address, website, Maps-link and social fields (W3-P03). Names and links live only in `data/private/` (git-ignored). Outputs contain only the ID and the scores. |
| My label leaks into the input (fake "accuracy") | The pipeline drops label columns before scoring, and the features never read them (W3-F01, W3-P05). The labelling page never shows the baseline score (W2-A05). |
| Someone else on the network opens the labelling page | It binds to 127.0.0.1 only, and it has no login because nothing is exposed. |
| Misuse: spamming every business the tool lists | The output is a priority for **my** manual review, not a send list. Every result ends with the human-review step. There's no contact data, so it can't send anything. |
| Scraping Maps against its terms | Not done. Data is entered by hand (decision log). |
| Unfair to some areas or categories | 50 rows from 2 cities. The category fit list favours some trades. This is documented in `data_card.md` and gets checked in the Week 4 error analysis. |
| Over-trust in the number | Warnings on weak inputs ("website not checked", "no reviews", "recency unknown"). The score is labelled as a suggestion. |

## Technical limitations

- **No automatic website checking.** I enter https, mobile-friendly and PageSpeed by hand. An unchecked site is assumed fine (need 25), and the result warns about it.
- **The baseline ignores some features.** Footer year and review recency aren't used by baseline-v1. The ML features include them (`site_outdated`, `recent_review`).
- **Small and local data.** 50 real businesses, Tetovo and Skopje. It isn't tested elsewhere.
- **The ML model is trained on only 30 leads.** Only 4 of them have a website, so it can't judge website quality yet (see Week 4 notes).
- **Command line only.** The labelling page is a separate local tool and doesn't score.

## Status

| Part | Status | Evidence |
|---|---|---|
| Validation + error handling | TESTED | W2-V01–V10, W3-P02–P07, W3-C02–C05 |
| Feature extraction | TESTED | W3-F01–F02 |
| Pipeline + baseline | TESTED | W3-P01 (hand calculation), W2-B01–B08 |
| CLI score / batch / demo | TESTED | W3-C01–C06 |
| Response time | MEASURED | `results/cli_*.summary.json` (well under 1 ms per lead) |
| ML model in the pipeline + CLI | TESTED | W3-P08, W4-M05, W4-M08–M10 |
| Model quality on unseen data | NOT YET RUN | Week 5, frozen test set |
