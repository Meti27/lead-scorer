"""Validate a lead CSV against the schema and print a short summary.

Usage: python src/check_data.py data/raw/pilot.csv
"""
import csv
import sys
from collections import Counter

COLUMNS = ["id", "city", "country", "category", "source", "collected_on", "rating",
           "review_count", "months_since_last_review", "photo_count_band", "has_hours",
           "has_website", "social_only", "https", "mobile_friendly", "pagespeed_mobile",
           "footer_year", "has_menu_or_booking", "is_chain", "label", "label_notes", "labelled_on"]
CATEGORIES = {"restaurant", "cafe", "bar", "bakery", "hotel", "clinic", "dentist", "salon",
              "barber", "gym", "car_service", "shop", "trades", "other"}
SOURCES = {"maps_manual", "osm", "walk_in", "other"}
BANDS = {"0", "1-10", "11-50", "50+"}
BINARY = ["has_hours", "has_website", "social_only", "is_chain"]
BINARY_OR_EMPTY = ["https", "mobile_friendly", "has_menu_or_booking"]


def check(path):
    errors = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != COLUMNS:
            missing = set(COLUMNS) - set(reader.fieldnames or [])
            extra = set(reader.fieldnames or []) - set(COLUMNS)
            sys.exit(f"Header mismatch. Missing: {sorted(missing)} Extra: {sorted(extra)}")
        rows = list(reader)

    ids = Counter(r["id"] for r in rows)
    for i, r in enumerate(rows, start=2):  # line 1 is the header
        where = f"line {i} ({r['id'] or 'no id'})"
        if ids[r["id"]] > 1:
            errors.append(f"{where}: duplicate id")
        if r["category"] not in CATEGORIES:
            errors.append(f"{where}: unknown category '{r['category']}'")
        if r["source"] not in SOURCES:
            errors.append(f"{where}: unknown source '{r['source']}'")
        if r["photo_count_band"] not in BANDS:
            errors.append(f"{where}: photo_count_band must be one of {sorted(BANDS)}")
        for c in BINARY:
            if r[c] not in {"0", "1"}:
                errors.append(f"{where}: {c} must be 0 or 1")
        for c in BINARY_OR_EMPTY:
            if r[c] not in {"0", "1", ""}:
                errors.append(f"{where}: {c} must be 0, 1 or empty")
        if r["has_website"] == "0" and (r["https"] or r["mobile_friendly"]):
            errors.append(f"{where}: no website but https/mobile_friendly filled in")
        try:
            if not 1.0 <= float(r["rating"]) <= 5.0:
                errors.append(f"{where}: rating out of range")
        except ValueError:
            errors.append(f"{where}: rating is not a number")
        if not r["review_count"].isdigit():
            errors.append(f"{where}: review_count must be a whole number")
        if r["label"] not in {"0", "1", "unsure"}:
            errors.append(f"{where}: label must be 0, 1 or unsure")
        if r["label"] in {"0", "unsure"} and not r["label_notes"].strip():
            errors.append(f"{where}: label {r['label']} needs a label_notes entry")

    print(f"Rows: {len(rows)}")
    if rows:
        labels = Counter(r["label"] for r in rows)
        print("Labels:", dict(labels))
        unsure = labels.get("unsure", 0) / len(rows)
        if unsure > 0.10:
            print(f"Warning: {unsure:.0%} unsure (rubric allows at most 10%)")
        print("Cities:", dict(Counter(r["city"] for r in rows)))
        print("Categories:", dict(Counter(r["category"] for r in rows)))
    if errors:
        print(f"\n{len(errors)} problem(s):")
        for e in errors:
            print(" -", e)
        sys.exit(1)
    print("\nAll checks passed.")


if __name__ == "__main__":
    check(sys.argv[1] if len(sys.argv) > 1 else "data/raw/pilot.csv")
