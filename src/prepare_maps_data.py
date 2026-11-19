#!/usr/bin/env python3
"""Convert raw Maps results into public features plus a private identity map.

This is the privacy boundary extracted from the outreach-system scraper. Raw Maps data
must remain outside Git. Only the public CSV should be considered for committing.
"""

import argparse
import csv
import json
from pathlib import Path

PUBLIC_FIELDS = (
    "id",
    "city",
    "country",
    "category",
    "source",
    "collected_on",
    "rating",
    "review_count",
    "months_since_last_review",
    "photo_count_band",
    "has_hours",
    "has_website",
    "social_only",
    "https",
    "mobile_friendly",
    "pagespeed_mobile",
    "footer_year",
    "has_menu_or_booking",
    "is_chain",
    "label",
    "label_notes",
    "labelled_on",
)


def normalize_category(value: str) -> str:
    text = str(value or "").lower()
    rules = (
        (("restaurant", "food"), "restaurant"),
        (("cafe", "coffee"), "cafe"),
        (("barber",), "barber"),
        (("hair", "beauty", "salon"), "salon"),
        (("dentist", "dental"), "dentist"),
        (("clinic", "medical"), "clinic"),
        (("gym", "fitness"), "gym"),
        (("mechanic", "auto repair", "car repair"), "car_service"),
        (("shop", "store"), "shop"),
    )
    for keywords, normalized in rules:
        if any(keyword in text for keyword in keywords):
            return normalized
    return "other"


def _first(item: dict, *keys, default=""):
    for key in keys:
        value = item.get(key)
        if value not in (None, ""):
            return value
    return default


def prepare_rows(
    items: list[dict], start_id: int, collected_on: str
) -> tuple[list[dict], list[dict]]:
    public_rows = []
    private_rows = []
    for offset, item in enumerate(items):
        business_id = f"B{start_id + offset:03d}"
        categories = item.get("categories") or []
        category = categories[0] if isinstance(categories, list) and categories else _first(
            item, "categoryName", "category"
        )
        website = str(_first(item, "website", default="")).strip()
        hours = _first(item, "openingHours", "openingHoursDisplay", default="")
        public_rows.append(
            {
                "id": business_id,
                "city": _first(item, "city"),
                "country": str(_first(item, "countryCode", "country")).upper(),
                "category": normalize_category(category),
                "source": "other",
                "collected_on": collected_on,
                "rating": _first(item, "totalScore", "rating"),
                "review_count": _first(item, "reviewsCount", "reviews_count", "review_count", default=0),
                "months_since_last_review": "",
                "photo_count_band": "",
                "has_hours": "1" if hours else "0",
                "has_website": "1" if website else "0",
                "social_only": "",
                "https": "",
                "mobile_friendly": "",
                "pagespeed_mobile": "",
                "footer_year": "",
                "has_menu_or_booking": "",
                "is_chain": "",
                "label": "",
                "label_notes": "",
                "labelled_on": "",
            }
        )
        private_rows.append(
            {
                "id": business_id,
                "name": _first(item, "title", "name"),
                "maps_link": _first(item, "url", "googleMapsUrl", "google_maps_url"),
            }
        )
    return public_rows, private_rows


def write_csv(path: Path, rows: list[dict], fields) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Split raw Maps data into public features and a private ID map."
    )
    parser.add_argument("input", type=Path, help="Private raw Maps JSON list")
    parser.add_argument("public_output", type=Path, help="Public feature CSV")
    parser.add_argument("private_output", type=Path, help="Private ignored ID-map CSV")
    parser.add_argument("--start-id", type=int, default=1)
    parser.add_argument("--collected-on", required=True, help="YYYY-MM-DD")
    args = parser.parse_args()

    items = json.loads(args.input.read_text(encoding="utf-8"))
    if not isinstance(items, list):
        raise ValueError("Input must be a JSON list of Maps records")
    public_rows, private_rows = prepare_rows(items, args.start_id, args.collected_on)
    write_csv(args.public_output, public_rows, PUBLIC_FIELDS)
    write_csv(args.private_output, private_rows, ("id", "name", "maps_link"))
    print(f"Prepared {len(public_rows)} rows")
    print(f"Public: {args.public_output}")
    print(f"Private (do not commit): {args.private_output}")


if __name__ == "__main__":
    main()
