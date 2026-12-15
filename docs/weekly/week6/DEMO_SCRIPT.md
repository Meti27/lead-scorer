# Demonstration script (final, ~5 minutes)

*AI-ASSISTED draft. Every command and its output is real (checked in the clean retest, `results/final/clean_retest_e1dce6a.txt`). Say it in your own words.*

**Before you start:**
- Open a terminal in the repo with the venv activated (`source .venv/bin/activate`).
- Make the font large and clear the screen.
- No internet is needed. Nothing is ever sent anywhere.

| # | Say | Type | What appears |
|---|---|---|---|
| 1 | "My tool ranks local businesses by how likely they are to buy a website from me, and says why. It never contacts anyone." | — | — |
| 2 | "First, the demonstration dataset: six made-up businesses. One has a mistake in it on purpose." | `python src/cli.py demo` | `Scored 5/6 leads (83%), rejected 1.` and `rejected D006: rating out of range (1.0-5.0)` |
| 3 | "One business typed in: a cafe in Tetovo, 4.7 stars, 38 reviews, last review a month ago, no website." | `python src/cli.py score --category cafe --city Tetovo --rating 4.7 --reviews 38 --months 1 --photos 11-50 --hours yes --website none` | `HIGH priority (opportunity 91/100)`, then the reasons and the "Next step: check it yourself" line |
| 4 | "Same business, now with the AI model, trained on my own labels." | the same command + `--model logreg` | `ML model (logreg): GOOD LEAD, P(good lead) = 0.88`, with its three main reasons |
| 5 | "If I don't know when the last review was, the model never saw that in training. It now tells me instead of hiding it. That was defect DF-01 in my final retest." | the step 4 command without `--months 1` | `NOT A LEAD, P = 0.34`, "unknown (counted as no)", and the warning to add `--months` |
| 6 | "Bad input: a 9-star rating. A clear message, no crash." | `python src/cli.py score --category cafe --city Tetovo --rating 9 --reviews 3 --photos 0 --hours yes --website none` | `Please fix: - rating out of range (1.0-5.0)` (exit code 2) |
| 7 | "The result I can prove: the frozen test set was opened once, and it can't be opened again." | `python scripts/experiment.py` | `Refused: the frozen test set was already opened …` |
| 8 | "The final KPIs, all read from the result files." | `python scripts/final_kpis.py` | the T1–T7 table; `0 crashes in 12 invalid inputs` |
| 9 | "And all the tests." | `pytest -q` | `121 passed` |
| 10 | "To sum up: the AI got 13 of 13 test businesses right, my rules 11. That's promising but not proven on 13 businesses, so I use the model with the rule score next to it, and I check every lead myself." | — | — |

**If something goes wrong live:**
- **`--model logreg` says the model is not found:** run `python scripts/evaluate.py` first (about 30 s). It recreates `results/models/`.
