# Local Business Website-Lead Scorer

ECS-609 Introduction to Artificial Intelligence · Muhamed Iseni (131939) · Tetovo

This project turns the useful qualification parts of the existing outreach system into a privacy-safe, explainable AI course project. It ranks local businesses by website opportunity. It does not send email, create outreach messages, or contact businesses.

The current rule score is a transparent baseline. The planned core ML method is logistic regression, compared fairly with a small decision tree after enough human-labelled data exists.

## Current status

- 20 pseudonymous pilot businesses are present in `data/raw/pilot.csv`.
- The 20 human target labels are still blank, so `check_data.py` correctly reports 20 label errors.
- A working outreach-derived rule baseline can already score the public features.
- A separate 20-row anonymized outreach sample demonstrates how existing operational data can be reused without publishing names or contact details.
- No logistic-regression or decision-tree model is claimed yet.

## Repository layout

| Path | What it holds |
|---|---|
| `docs/labelling_rubric.md` | Frozen v1 rules for human target labels (tag `rubric-v1`) |
| `docs/data_schema.md` | Pilot CSV fields and measurement rules |
| `docs/data_card.md` | Provenance, privacy, intended use, and limitations |
| `docs/outreach_integration.md` | What was selected from the outreach system and what was deliberately excluded |
| `data/raw/pilot.csv` | Public pseudonymous pilot data |
| `data/samples/outreach_anonymized.csv` | 20-row identity-free sample exported from existing outreach analysis |
| `data/results/pilot_rule_scores.json` | Explainable baseline scores for the current pilot |
| `data/private/` | Never committed; maps IDs to names and source links |
| `src/check_data.py` | Validates the labelled pilot schema |
| `src/prepare_maps_data.py` | Splits raw Maps results into public features and a private identity map |
| `src/import_outreach_data.py` | Allowlist-based anonymizer for existing outreach analyzed packets |
| `src/outreach_scoring.py` | Privacy-safe rule baseline adapted from the outreach scorer/presence logic |
| `src/score_leads.py` | CLI that ranks public feature rows without reading the human label |
| `tests/` | Automated tests for privacy boundaries and scoring behavior |

## Run the project

Validate the course pilot:

```bash
python3 src/check_data.py data/raw/pilot.csv
```

The current expected result is 20 label errors because labels are intentionally unfinished.

Run the rule baseline:

```bash
python3 src/score_leads.py data/raw/pilot.csv \
  --output data/results/pilot_rule_scores.json
```

Create an anonymized research sample from a private outreach analyzed-packets file:

```bash
python3 src/import_outreach_data.py \
  /private/path/analyzed_packets.json \
  data/samples/outreach_anonymized.csv
```

Prepare raw Maps records while keeping identity data private:

```bash
python3 src/prepare_maps_data.py \
  /private/path/raw_maps.json \
  /tmp/public_rows.csv \
  data/private/id_map.csv \
  --start-id 21 \
  --collected-on YYYY-MM-DD
```

Run all tests:

```bash
python3 -m unittest discover -s tests -v
```

## Privacy boundary

Only feature data and pseudonymous IDs belong in Git. Do not commit business names, street addresses, phone numbers, emails, owner names, review text, direct profile URLs, Maps URLs, raw scraper dumps, contact-enrichment results, outreach queues, or ledgers.
