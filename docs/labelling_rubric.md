# Labelling rubric (version 1)

**Status:** frozen on 20.10.2026, git tag `rubric-v1`. Any change creates v2, is recorded in the decision log, and the affected rows are relabelled.

## The question each label answers

> "Is this business worth contacting with a website offer?"

- `1` = good lead
- `0` = not a good lead
- `unsure` = cannot decide. Write a note. Keep these to at most 10% of the rows; they are left out of training.

The label is **my judgement**, guided by the four checks below. It is not a formula computed from the CSV columns. If it were, the model would only re-learn the formula (data leakage). The checks use things I see by eye that the features do not capture, such as how dated a site looks or how much effort the business puts into its presentation.

## The four checks (all four must pass for `1`)

### A. Active business
Passes if the business is clearly operating: not marked as closed, and it has recent reviews or recently updated photos or hours.
Fails if it is closed, has no sign of activity in the last year, or the listing looks abandoned.

### B. Website gap
Passes if **any** of these is true:
- no website at all
- only a Facebook or Instagram page
- the site is broken, a placeholder, or "under construction"
- the site looks clearly outdated by eye (design from roughly before 2018), is hard to use on a phone, or is missing basic information customers need (menu, prices, services, booking, opening hours)

Fails if the site is modern, works well on a phone and covers the basics.

### C. Ability to pay
Passes if the business looks established enough to pay about €500 for a website: a steady stream of reviews, a real physical location, and decent photos or premises.
Fails if it looks very small or informal (few reviews, no premises) or is clearly struggling.

### D. Fit
Passes if it is an independent local business where a website brings customers: restaurant, café, bar, bakery, hotel or guesthouse, clinic or dentist, beauty salon or barber, gym, car service, local shop, tradesperson.
Fails for chains and franchises (the website is controlled centrally), government offices, banks, schools, and categories I cannot serve.

## Worked examples

| Case | A | B | C | D | Label |
|---|---|---|---|---|---|
| Restaurant, 300+ reviews, no website, recent photos | ✓ | ✓ | ✓ | ✓ | **1** |
| Dentist, modern fast site with online booking | ✓ | ✗ | ✓ | ✓ | **0** |
| Barber with Instagram only, 12 reviews, home-based | ✓ | ✓ | ✗ | ✓ | **0** |
| McDonald's branch with no own site | ✓ | ✓ | ✓ | ✗ | **0** |
| Bakery with an old site that does not work on mobile, 150 reviews | ✓ | ✓ | ✓ | ✓ | **1** |
| Café with a site that looks half-modern, unclear whether it is worth it | ✓ | ? | ✓ | ✓ | **unsure** + note |

## Labelling procedure

1. Fill in all feature columns **first**, then decide the label. This stops the label from influencing how features are recorded.
2. Write a short `label_notes` entry for every `0` and every `unsure` (which check failed).
3. Record the date in `labelled_on`.
4. Consistency check (later week): relabel a random 20 rows without looking at the old labels and report the agreement.
