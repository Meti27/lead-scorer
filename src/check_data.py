"""Validate a lead CSV against the schema and print a short summary.

Usage:
    python src/check_data.py data/raw/pilot.csv              # labels required
    python src/check_data.py data/synthetic/synthetic_leads.csv --unlabelled

The rules themselves live in validate.py so the CLI, the pipeline and this
checker can never disagree about what a valid row is.
"""
import argparse
import csv
import sys
from collections import Counter

try:
    from .validate import COLUMNS, duplicate_ids, row_errors
except ImportError:  # Support `python src/check_data.py ...`.
    from validate import COLUMNS, duplicate_ids, row_errors


def check(path, require_label=True):
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != COLUMNS:
            missing = set(COLUMNS) - set(reader.fieldnames or [])
            extra = set(reader.fieldnames or []) - set(COLUMNS)
            sys.exit(f"Header mismatch. Missing: {sorted(missing)} Extra: {sorted(extra)}")
        rows = list(reader)

    errors = []
    dupes = duplicate_ids(rows)
    for i, r in enumerate(rows, start=2):  # line 1 is the header
        where = f"line {i} ({r['id'] or 'no id'})"
        if r["id"] in dupes:
            errors.append(f"{where}: duplicate id")
        errors.extend(f"{where}: {e}" for e in row_errors(r, require_label=require_label))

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
    parser = argparse.ArgumentParser(description="Validate a lead CSV.")
    parser.add_argument("path", nargs="?", default="data/raw/pilot.csv")
    parser.add_argument("--unlabelled", action="store_true",
                        help="allow empty labels (synthetic / not-yet-labelled data)")
    args = parser.parse_args()
    check(args.path, require_label=not args.unlabelled)
