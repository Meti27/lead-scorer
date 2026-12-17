# Lead Finder

Pick a country, a city and up to 5 niches. You get a list of businesses, each marked **Good lead**, **Bad lead** or **Check yourself**. Good and "check" leads also show the contact to try first.

## Start

```bash
source .venv/bin/activate
python finder/app.py --env-file ~/PycharmProjects/PythonProject/.env
```

The page opens at http://127.0.0.1:8770 and works only on this computer. The env file must contain `APIFY_API_TOKEN=...`; the app uses only that line. Without it, only the free source works. Stop the app with Ctrl+C.

## Sources

| | Google Maps | OpenStreetMap |
|---|---|---|
| Cost | Uses your Apify credit. "Spend at most" is sent to Apify as the limit for the whole search ($0.10–$5, default $0.50) | Free |
| Ratings and reviews | Yes | No, so every business is "Check yourself" |
| Speed | Not measured yet | 38–80 seconds in three test searches; the public server is sometimes overloaded |

## Verdicts

- **Good / Bad lead:** the Week 5 model, unchanged.
- **Check yourself:** there isn't enough to go on. Ratings or photos are missing, the website couldn't be opened, or the last review date is unknown and would change the answer.

## Who to contact first

The order (mobile, social media, landline, email and so on) and the calling times are rules of thumb. They are **not measured**. To find out what works, note who replies and compare after some weeks.

## Limits

- The model learned from 50 businesses in North Macedonia. Verdicts for other countries are untested; the page warns about this.
- The Google Maps source has been tested with saved and made-up data, not yet with a live paid search.
- The website check reads at most two pages per site. "Menu or booking" is found by keywords and can be wrong.
- Searches are saved in `data/private/searches/`, which Git ignores. They contain names and contacts, and so does the CSV download.
- It never contacts anyone. Check the rules for cold calls and emails in the country you contact.

This is separate from the course experiment: nothing found here enters the training or test data.
