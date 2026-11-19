# Decision log

| ID | Date | Decision | Reason | Alternatives considered |
|---|---|---|---|---|
| D001 | 15.10.2026 | Project: Local Business Website-Lead Scorer | A problem I face weekly as a freelance web developer; I understand the domain well enough to judge labels and errors | Exoplanet Hunter, Soil Profiler |
| D002 | 20.10.2026 | Collect data manually, no automated scraping | Google Maps terms forbid scraping; manual collection keeps it legal and lets me check every row | Scraping tools; paid lead databases |
| D003 | 20.10.2026 | The label is my judgement guided by the rubric, not a formula over the CSV columns | A label computed from the features would just be re-learned by the model (data leakage), making the AI pointless | Rule-based labels |
| D004 | 20.10.2026 | Pseudonymous IDs; real names kept only in an uncommitted private file | No personal or identifying data in the repository | Storing names in the CSV |
| D005 | 20.10.2026 | Freeze rubric v1 before labelling; pilot with 50 businesses first | Prevents labels drifting as I see more data; the pilot tests the rubric and the time per row before full collection | Labelling everything at once |
| D006 | 20.10.2026 | `unsure` label allowed (max 10%), excluded from training | Forcing a 0/1 on unclear cases adds noise | Forced binary labels |
| D007 | 19.11.2026 | Reuse only privacy-safe discovery and qualification logic from the outreach system | The course project should improve real lead selection without publishing contact data or mixing messaging automation into the ML task | Copy the entire outreach system; keep the projects completely separate |
| D008 | 19.11.2026 | Keep outreach rule scores separate from human target labels | Existing scores are a baseline to beat, not ground truth; using them as labels would create circular evaluation and target leakage | Train directly on old rule scores |
