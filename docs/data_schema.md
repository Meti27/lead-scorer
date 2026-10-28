# Data schema (pilot.csv)

One row per business. **No names, addresses, phone numbers or emails** in this file. The real name and Maps link for each ID go only in `data/private/id_map.csv`, which is not committed.

Empty cell = not applicable or could not be measured (for example `https` when there is no website).

| Column | Type | Allowed values | How to measure |
|---|---|---|---|
| `id` | text | `B001`, `B002`, … | Assigned in collection order |
| `city` | text | e.g. Tetovo, Skopje, Achern | From the listing |
| `country` | text | MK, DE, … | ISO country code |
| `category` | text | restaurant, cafe, bar, bakery, hotel, clinic, dentist, salon, barber, gym, car_service, shop, trades, other | Main category of the listing |
| `source` | text | maps_manual, osm, walk_in, other | Where I found the business |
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
