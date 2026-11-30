# Week 2 — Manual baseline calculations

Status: **TESTED** — the code reproduces all six by-hand results
(evidence: `results/manual_calc_check.csv`, test `W2-B01` in `docs/TEST_LOG.csv`).

These are synthetic businesses S001–S006 from `scripts/generate_synthetic.py`. The expected
numbers were worked out by hand from the rules below and then written into
`data/synthetic/manual_cases_expected.csv`. The test compares the code against that file.

## The baseline rules (src/outreach_scoring.py)

**Business strength (0–100)** = rating points + review points + fit points + completeness points

| Rating | Points | | Review count | Points |
|---|---|---|---|---|
| ≥ 4.8 | 25 | | 100–1500 | 25 |
| 4.5–4.79 | 20 | | 30–99 | 18 |
| 4.2–4.49 | 14 | | 1501–5000 | 16 |
| > 0 and < 4.2 | 6 | | > 5000 | 10 |
| missing | 0 | | 1–29 | 8 |
| | | | 0 | 0 |

- **Fit:** 30 points if the category is one of the project's fit categories (restaurant, cafe, bar, bakery, hotel, clinic, dentist, salon, barber, gym, car_service, shop, trades — rubric check D), **or** contains a keyword from the outreach system (barber, hair, salon, beauty, restaurant, cafe, coffee, clinic, dentist, dental, mechanic, auto, garage, repair, cleaning, wellness, massage, gym). Otherwise (`other`) 10. The category list was added on 30.11.2026 (D012).
- **Completeness:** 5 points each if `city`, `has_hours`, `source` and `collected_on` are filled in, so max 20. It checks that the field is *filled*, not its value, so `has_hours=0` still earns 5.

**Digital need (0–100)**
- No website: 95. If the business has social media only: 85.
- Has a website: start at 25, then add +10 for no HTTPS, +15 if not mobile friendly, +15 if PageSpeed is under 50, and +10 if there's no menu or booking. Max 75.

**Opportunity** = round(0.55 × strength + 0.45 × need). Priority: **high** if ≥ 80, **medium** if ≥ 65, otherwise **low**.

## The six cases

All six have city, source and collected_on filled in. All except S004 have `has_hours=1`.

### M1 — S001: restaurant, social media only (normal)
- Strength: rating 4.8 → 25 · 574 reviews → 25 · restaurant → 30 · completeness 20 → **100**
- Need: no website + social only → **85**
- Opportunity: 0.55×100 + 0.45×85 = 55 + 38.25 = 93.25 → **93 → high**

### M2 — S002: dentist with a modern site (normal; lands just under "medium")
- Strength: 4.5 → 20 · 128 → 25 · dentist → 30 · 20 → **95**
- Need: has a site → 25. HTTPS yes, mobile yes, PageSpeed 53 (not < 50), has booking, so nothing is added → **25**
- Opportunity: 52.25 + 11.25 = 63.5 → **64 → low** (one point under medium)

### M3 — S003: weak shop with a bad site (all four website problems)
- Strength: 4.1 → 6 · 20 reviews → 8 · shop is a fit category → 30 · 20 → **64**
- Need: 25 + 10 (no HTTPS) + 15 (not mobile) + 15 (PageSpeed 34) + 10 (no menu) → **75**
- Opportunity: 35.2 + 33.75 = 68.95 → **69 → medium**
- *Before the D012 fix: "shop" matched no keyword → 10 → strength 44 → 58, low.*

### M4 — S004: gym with missing/zero data
- Strength: no rating → 0 · 0 reviews → 0 · gym → 30 · completeness: `has_hours=0` is still filled in → 20 → **50**
- Need: no website, no social → **95**
- Opportunity: 27.5 + 42.75 = 70.25 → **70 → medium**

### M5 — S005: barber with 1501 reviews and a site that hasn't been audited (edge)
- Strength: 4.8 → 25 · 1501 is just over the 1500 limit → 16 instead of 25 · barber → 30 · 20 → **91**
- Need: has a site, all audit fields empty → nothing added → **25**
- Opportunity: 50.05 + 11.25 = 61.3 → **61 → low**

### M6 — S006: car service without a website (edge: the D012 fix)
- Strength: 4.9 → 25 · 177 → 25 · car_service is a fit category → **30** · 20 → **100**
- Need: no website → **95**
- Opportunity: 55 + 42.75 = 97.75 → **98 → high**
- *Before the D012 fix: "car_service" matched no keyword → 10 → strength 80 → 87. Still high, but 11 points lower than a restaurant with identical numbers.*

## What the hand calculations revealed (problems to discuss)

1. **Category keyword gap (M3, M6) — FIXED.** `car_service`, `hotel`, `bakery`, `bar`, `shop` and `trades` got only 10 fit points, although rubric check D lists them all as good fits. The keyword list came from the outreach system's free-text Maps categories ("Auto repair shop"), not from this project's category codes. Before the fix it affected 19 of 40 synthetic rows. Fixed on 30.11.2026 by adding the category codes (D012). Then frozen as tag `baseline-v1`.
2. **Unaudited website = "no need" (M5).** Empty audit fields add nothing, so a business whose site hasn't been checked yet looks like one with a perfect site (need 25). In the pilot this applies to every website row in B021–B050 until the website checks are filled in.
3. **Review cliff at 1500 (M5).** 1500 reviews gives 25 points, but 1501 gives 16. That's a deliberate rule from the outreach system: very large businesses are less likely to need a freelancer. But it's a hard step, not a gradual one.
4. **Completeness rewards filled-in fields, not good values (M4).** `has_hours=0` earns the same 5 points as `has_hours=1`.
5. **High need only partly rescues weak businesses (M3).** Strength has the larger weight (0.55), so a weak business (4.1 stars, 20 reviews) with a terrible site reaches only medium, not high. That's intended: a business that can't pay is not a lead (rubric check C).
