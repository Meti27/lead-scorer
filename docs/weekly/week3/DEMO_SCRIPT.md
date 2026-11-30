# Week 3 — Demo video script (about 3 minutes)

Record the terminal full screen with a large font. Before you start:
```bash
cd ~/lead-scorer && source .venv/bin/activate && clear
```

---

**0:00 — Intro (say)**
"This is my lead scorer. You give it public facts about a local business and it suggests whether the business is worth offering a website to, and why. I always check a business myself before contacting it."

**0:20 — One valid business**
```bash
python src/cli.py score --category cafe --city Tetovo --rating 4.7 --reviews 38 \
       --photos 11-50 --hours yes --website none
```
Say: "A cafe with good reviews and no website: 91 out of 100, high priority. Here's why: the strength comes from the rating, the reviews and the category, and the need is 95 because it has no website. It also warns me that I didn't enter review recency."

**0:50 — A business with a weak website**
```bash
python src/cli.py score --category car_service --city Skopje --rating 4.6 --reviews 140 \
       --photos 11-50 --hours yes --website yes --https no --mobile no \
       --pagespeed 31 --footer-year 2017 --menu no --months 3
```
Say: "This one has a website, but it has no HTTPS, isn't mobile friendly and is slow. The need goes up to 75, so it's still high priority at 86."

**1:15 — Invalid input**
```bash
python src/cli.py score --category pizzeria --city Tetovo --rating 9 --reviews many \
       --photos lots --hours maybe --website none
echo "exit code: $?"
```
Say: "Bad input doesn't crash it. It lists every problem with the field name, and the exit code is 2."

**1:35 — Privacy: it doesn't take names**
```bash
python src/cli.py score --category cafe --city Tetovo --reviews 38 --photos 11-50 \
       --hours yes --website none --name "Some Cafe"
```
Say: "There's no name field at all. The pipeline also refuses names, phone numbers and links if they come in from a file. That way they can never end up in results or on GitHub."

**1:50 — Batch with a broken row**
```bash
python src/cli.py demo
```
Say: "Six demo businesses. Five scored and one rejected, because a rating of 7.2 isn't possible. The run doesn't stop, and it measures the time per lead: well under a millisecond."

**2:10 — Tests**
```bash
python scripts/build_test_log.py
```
Say: "All 93 automated tests pass. The test log lists each case with its expected and actual result."

**2:30 — Architecture (show `docs/ARCHITECTURE.md` on GitHub)**
Say: "Input, validation, features, then the rule baseline. The ML model plugs in here in Week 4. The last step is always me reviewing the lead."

**2:50 — End**
"Next week: training the model on my labels and comparing it with this baseline."
