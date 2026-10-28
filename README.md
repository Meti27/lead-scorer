# Local Business Website-Lead Scorer

ECS-609 Introduction to Artificial Intelligence · Muhamed Iseni (131939) · Tetovo

Ranks local businesses by how likely they are to be a good website client.
Baseline: a rule ("no website or weak website = lead"). Core AI method: logistic regression (compared with a decision tree).

## Repository layout

| Path | What it holds |
|---|---|
| `docs/labelling_rubric.md` | How every business is labelled. **Frozen as v1** (git tag `rubric-v1`) |
| `docs/data_schema.md` | Every CSV column, its type and how it is measured |
| `docs/data_card.md` | Where the data comes from, size, licence, privacy, known limits |
| `docs/decision_log.md` | Technical and scope decisions with reasons |
| `docs/ai_use_log.md` | Every use of AI tools: tool, purpose, prompt, accepted/changed, how checked |
| `data/raw/pilot.csv` | Pilot dataset (first 50 businesses), pseudonymous |
| `data/private/` | **Not committed.** Maps business IDs to real names/links for my own use |
| `src/check_data.py` | Validates the CSV against the schema and prints a summary |

## Check the data

```bash
python src/check_data.py data/raw/pilot.csv
```
