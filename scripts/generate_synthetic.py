#!/usr/bin/env python3
"""Generate a reproducible SYNTHETIC lead dataset (no real businesses).

Why synthetic data: the Week 2 baseline must be checkable by hand, on data that
contains no real business. Synthetic rows have NO labels on purpose. A label is
Meti's judgement about a real business. Generating one would be inventing ground
truth, and an ML model trained on it would just re-learn the generator's rules.

Output (pilot schema, so every script works on both datasets):
    data/synthetic/synthetic_leads.csv

Rows:
    S001-S006  hand-designed cases with hand-calculated expected baseline scores
               (data/synthetic/manual_cases_expected.csv, docs/weekly/week2/MANUAL_CALC.md)
    S007-...   random rows drawn with a fixed seed
    last row   a deliberate DUPLICATE of S010, to test duplicate handling

Usage:
    python scripts/generate_synthetic.py            # seed 42, 40 unique rows
    python scripts/generate_synthetic.py --seed 7 --n 100 --output /tmp/x.csv
"""
import argparse
import csv
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from validate import COLUMNS  # noqa: E402

CITIES = ["Tetovo", "Skopje", "Gostivar", "Kumanovo", "Bitola", "Ohrid", "Struga"]
CATEGORIES = ["restaurant", "cafe", "bar", "bakery", "hotel", "clinic", "dentist",
              "salon", "barber", "gym", "car_service", "shop", "trades"]
COLLECTED_ON = "2026-01-01"  # fixed, so the file is byte-identical for the same seed

# Common fields for the hand-designed cases.
_FIXED = dict(city="Tetovo", country="MK", source="other", collected_on=COLLECTED_ON,
              months_since_last_review="1", photo_count_band="11-50", has_hours="1",
              is_chain="0")

# S001-S006: each one exercises a different branch of the baseline (see MANUAL_CALC.md).
MANUAL_CASES = [
    # M1 normal: strong restaurant, social media only -> high
    dict(id="S001", category="restaurant", rating="4.8", review_count="574",
         has_website="0", social_only="1"),
    # M2 normal: good dentist with a modern site -> lands 1 point under "medium"
    dict(id="S002", category="dentist", rating="4.5", review_count="128",
         has_website="1", social_only="0", https="1", mobile_friendly="1",
         pagespeed_mobile="53", footer_year="2026", has_menu_or_booking="1"),
    # M3 bad site: weak shop with every website problem -> low despite high need
    dict(id="S003", category="shop", rating="4.1", review_count="20",
         has_website="1", social_only="0", https="0", mobile_friendly="0",
         pagespeed_mobile="34", footer_year="2015", has_menu_or_booking="0"),
    # M4 missing/zero: no rating, 0 reviews, no hours, no website
    dict(id="S004", category="gym", rating="", review_count="0", has_hours="0",
         photo_count_band="0", months_since_last_review="", has_website="0",
         social_only="0"),
    # M5 edge: 1501 reviews (just over the 1500 band) + site never audited
    dict(id="S005", category="barber", rating="4.8", review_count="1501",
         has_website="1", social_only="0", photo_count_band="50+"),
    # M6 edge: car_service is a rubric "fit" category but matches no baseline keyword
    dict(id="S006", category="car_service", rating="4.9", review_count="177",
         has_website="0", social_only="0"),
]


def _photo_band(reviews: int) -> str:
    if reviews == 0:
        return "0"
    if reviews <= 15:
        return "1-10"
    return "11-50" if reviews <= 150 else "50+"


def random_row(rng: random.Random, row_id: str) -> dict:
    """One plausible-looking business. Distributions are rough guesses chosen to
    cover every baseline branch, NOT estimates of the real market."""
    reviews = int(rng.lognormvariate(4.0, 1.4))  # mostly 10-500, occasional thousands
    has_website = rng.random() < 0.45
    row = dict(
        id=row_id,
        city=rng.choice(CITIES),
        country="MK",
        category=rng.choice(CATEGORIES),
        source="other",
        collected_on=COLLECTED_ON,
        rating=f"{rng.uniform(3.5, 5.0):.1f}",
        review_count=str(reviews),
        months_since_last_review=str(rng.randint(0, 24)),
        photo_count_band=_photo_band(reviews),
        has_hours="1" if rng.random() < 0.9 else "0",
        has_website="1" if has_website else "0",
        social_only="0",
        is_chain="1" if rng.random() < 0.1 else "0",
    )
    if has_website:
        row.update(
            https="1" if rng.random() < 0.8 else "0",
            mobile_friendly="1" if rng.random() < 0.65 else "0",
            # ~20% of sites not measured yet -> empty, like in the real pilot
            pagespeed_mobile="" if rng.random() < 0.2 else str(rng.randint(15, 98)),
            footer_year="" if rng.random() < 0.3 else str(rng.randint(2012, 2026)),
            has_menu_or_booking="1" if rng.random() < 0.6 else "0",
        )
    else:
        row["social_only"] = "1" if rng.random() < 0.6 else "0"
    return row


def generate(seed: int = 42, n: int = 40) -> list[dict]:
    if n < len(MANUAL_CASES) + 4:
        raise ValueError(f"n must be at least {len(MANUAL_CASES) + 4}")
    rng = random.Random(seed)  # own generator: results do not depend on global state
    rows = [{**_FIXED, **case} for case in MANUAL_CASES]
    rows += [random_row(rng, f"S{i:03d}") for i in range(len(rows) + 1, n + 1)]
    rows.append(dict(rows[9]))  # duplicate of S010 (index 9) -> tests duplicate handling
    return [{col: row.get(col, "") for col in COLUMNS} for row in rows]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--n", type=int, default=40, help="number of unique rows")
    parser.add_argument("--output", type=Path,
                        default=ROOT / "data/synthetic/synthetic_leads.csv")
    args = parser.parse_args()

    rows = generate(args.seed, args.n)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} rows ({args.n} unique + 1 duplicate), seed={args.seed} -> {args.output}")


if __name__ == "__main__":
    main()
