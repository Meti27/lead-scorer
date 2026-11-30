# Data schema (pilot.csv)

One row per business. **No names, addresses, phone numbers or emails** in this file. The real name and Maps link for each ID go only in `data/private/id_map.csv`, which is not committed.

Empty cell = not applicable or could not be measured (for example `https` when there is no website).

| Column | Type | Allowed values | How to measure |
|---|---|---|---|
| `id` | text | `B001`, `B002`, … | Assigned in collection order |
| `city` | text | e.g. Tetovo, Skopje, Achern | From the listing |
| `country` | text | MK, DE, … | ISO country code |
| `category` | text | restaurant, cafe, bar, bakery, hotel, clinic, dentist, salon, barber, gym, car_service, shop, trades, other | Main category of the listing |
| `source` | text | maps_manual, google_maps, osm, walk_in, other | Where I found the business. `google_maps` = taken from the Google Maps listing (B051–B070) |
| `collected_on` | date | YYYY-MM-DD | Day the features were recorded |
| `rating` | number | 1.0–5.0 | Average star rating |
| `review_count` | integer | ≥ 0 | Number of reviews |
| `months_since_last_review` | integer | ≥ 0 | Rough age of the newest review in months |
| `photo_count_band` | text | 0, 1-10, 11-50, 50+ | Number of photos on the listing |
| `has_hours` | 0/1 | 0, 1 | Opening hours listed |
| `has_website` | 0/1 | 0, 1 | A website link exists (not counting social media) |
| `social_only` | 0/1 | 0, 1 | Only Facebook / Instagram, no website |
| `https` | 0/1 | 0, 1, empty | Padlock in the browser |
| `mobile_friendly` | 0/1 | 0, 1, empty | Readable without zooming in Chrome DevTools device mode (phone view) |
| `pagespeed_mobile` | integer | 0–100, empty | PageSpeed Insights mobile performance score (optional in pilot) |
| `footer_year` | integer | e.g. 2019, empty | Copyright year in the footer |
| `has_menu_or_booking` | 0/1 | 0, 1, empty | Site shows a menu/price list/services or has booking |
| `is_chain` | 0/1 | 0, 1 | Part of a chain or franchise |
| `label` | text | 1, 0, unsure | From the frozen rubric (see `labelling_rubric.md`) |
| `label_notes` | text | free text | Which check failed, or why unsure |
| `labelled_on` | date | YYYY-MM-DD | Day the label was assigned |

## Not stored (privacy)
Business name, street address, phone number, email, owner names, review texts, photos.

## Validation rules beyond the table (src/validate.py)
- `rating` may be empty **only** when `review_count = 0`, because a listing with no reviews has no star rating.
- `has_website = 1` and `social_only = 1` together is an error, since social-only means "no website".
- `has_website = 0` with `https` or `mobile_friendly` filled in is an error.
- `pagespeed_mobile` must be 0–100, `footer_year` 1995–2100, and `months_since_last_review` a whole number ≥ 0. Each may be empty.
- Duplicate `id`: the first row is kept and later copies are rejected and reported.
- Labels are required by default. `--unlabelled` (or `require_label=False`) allows empty labels for synthetic data and data that isn't labelled yet. A label that *is* filled in must still be valid.

## Preprocessing (Week 2: rule baseline)
The rule baseline needs almost no preprocessing. This is the full path from CSV to score:
1. **Read** the CSV as text (`score_leads.load_csv`). Nothing is converted on read.
2. **Validate** every row (`validate.validate_rows`). Invalid rows are rejected and listed in `results/baseline_<name>_problems.csv`. They are never silently scored or "fixed".
3. **Convert inside the rules** (`outreach_scoring.to_float` / `to_int`). Text becomes numbers, and a missing number becomes 0. Example: a missing rating earns 0 rating points.
4. **Empty website fields mean "not measured"**, not "bad": an empty `https` adds no need points. See MANUAL_CALC finding 2.
5. **In the database**, empty cells are stored as SQL `NULL`, not as empty strings or 0, so "not measured" stays different from "measured 0".

Feature engineering for the ML model (scaling, missing-value indicators, category encoding) is a Week 3–4 step, and it will run inside an sklearn Pipeline so it's fitted on training data only.

## Synthetic dataset (`data/synthetic/synthetic_leads.csv`)
- Same 22 columns as the pilot. IDs `S001`–`S040` (S = synthetic, so they can't be confused with the real `B` rows).
- Generator: `scripts/generate_synthetic.py --seed 42 --n 40`. The same seed gives a byte-identical file (sha256 `759090b0…ee6e` on 2026-11-27).
- S001–S006 are hand-designed cases with hand-calculated scores (`data/synthetic/manual_cases_expected.csv`, `docs/weekly/week2/MANUAL_CALC.md`).
- S007–S040 are random, drawn with Python's `random.Random(seed)`. The distributions are rough guesses chosen to cover every rule branch, not estimates of the real market.
- Row 41 is a deliberate duplicate of S010, to test duplicate handling.
- **No labels, by design** (decision D010).
- `collected_on` is fixed at 2026-01-01 and `source` is `other`.

## Database (`data/schema.sql` → `data/leads.db`)
Built by `python scripts/build_db.py` from the CSVs, which remain the source of truth. The database file is git-ignored and can be regenerated.

| Table | Key | Holds | Relationship |
|---|---|---|---|
| `business` | `id` | All feature columns + `dataset` (pilot / synthetic) | — |
| `label` | `business_id` | label, label_notes, labelled_on, rubric_version | business 1 – 0..1 label |
| `baseline_score` | `business_id` + `baseline_version` | strength, need, opportunity, priority, reasons (JSON) | business 1 – 0..n scores |
| `prediction` | `business_id` + `run_id` + `model` | ML probability and 0/1 prediction | business 1 – 0..n predictions (filled from Week 4) |

Labels, rule scores and predictions are kept in separate tables on purpose: the label is ground truth, and the other two are outputs that get compared against it.
