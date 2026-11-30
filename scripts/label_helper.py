#!/usr/bin/env python3
"""Interactive helper: fill in missing features and label pilot rows, one business at a time.

For each business it:
  1. shows the name and opens the Maps listing (from the PRIVATE id map, never committed)
  2. asks for any feature that is still empty (photo band, website checks, ...)
     -> the rubric says: features FIRST, then the label
  3. asks for the label: 1 / 0 / u(nsure), plus a note for 0 and unsure
  4. saves data/raw/pilot.csv immediately, so quitting at any point loses nothing

It deliberately does NOT show the baseline score: seeing it would bias the label
toward the baseline and make the Week 5 comparison unfair.

Usage:
    python scripts/label_helper.py                # every row that has no label yet
    python scripts/label_helper.py --features-only  # only fill missing features
    python scripts/label_helper.py --id B023        # one specific row (also relabel)
    python scripts/label_helper.py --no-open        # don't open the browser

Keys at the label prompt:
    1 = good lead   0 = not a lead   u = unsure   s = skip   q = save & quit
    o = open Maps again   w = open website   e = edit a feature
"""
import argparse
import csv
import os
import sys
import webbrowser
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from validate import COLUMNS, row_errors  # noqa: E402

PILOT = ROOT / "data/raw/pilot.csv"
PRIVATE = ROOT / "data/private"

# (column, question, allowed answers or None for "whole number", may stay empty?)
BASIC_FIELDS = [
    ("photo_count_band", "Photos on the listing", ["0", "1-10", "11-50", "50+"], False),
    ("months_since_last_review", "Months since the newest review (whole number)", None, True),
]
WEBSITE_FIELDS = [
    ("https", "Padlock / HTTPS? (1 yes, 0 no)", ["0", "1"], True),
    ("mobile_friendly", "Readable on a phone without zooming? (1/0)", ["0", "1"], True),
    ("pagespeed_mobile", "PageSpeed mobile score 0-100 (pagespeed.web.dev)", None, True),
    ("footer_year", "Copyright year in the footer", None, True),
    ("has_menu_or_booking", "Shows menu / prices / services or booking? (1/0)", ["0", "1"], True),
]
RUBRIC = """  Rubric v1: ALL four must pass for 1
    A Active   - open, reviews/photos/hours in the last year
    B Gap      - no site / social only / broken / outdated / bad on phone / missing basics
    C Can pay  - established: steady reviews, real premises (~500 EUR website)
    D Fit      - independent local business, not a chain/government/bank/school"""


# ---------- loading and saving (pure functions, tested in tests/test_label_helper.py) ----------

def load_rows(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def save_rows(path: Path, rows: list[dict]) -> None:
    """Write to a temporary file first, then swap it in. If the program is killed
    mid-write, the old pilot.csv is still intact."""
    tmp = path.with_suffix(".csv.tmp")
    with tmp.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows({c: r.get(c, "") for c in COLUMNS} for r in rows)
    os.replace(tmp, path)


def load_id_map(folder: Path) -> dict:
    """Merge every data/private/id_map*.csv into {id: {name, maps, website, note}}.
    Accepts both column styles used so far (name/business_name, maps_url/maps_link)."""
    out = {}
    for path in sorted(folder.glob("id_map*.csv")):
        for r in csv.DictReader(path.open(encoding="utf-8")):
            if not r.get("id"):
                continue
            out[r["id"]] = {
                "name": r.get("name") or r.get("business_name") or "",
                "maps": r.get("maps_url") or r.get("maps_link") or r.get("url") or "",
                "website": r.get("website_on_maps") or r.get("website") or "",
                "note": r.get("to_check") or "",
            }
    return out


def missing_fields(row: dict) -> list[tuple]:
    """Features that are still empty and should be asked for."""
    fields = [f for f in BASIC_FIELDS if not row.get(f[0], "").strip()]
    if row.get("has_website") == "1":
        fields += [f for f in WEBSITE_FIELDS if not row.get(f[0], "").strip()]
    return fields


def apply_label(row: dict, label: str, note: str, today: str) -> list[str]:
    """Put a label on a copy of the row and validate it. Returns errors (empty = OK);
    the row is changed only if there are no errors."""
    trial = {**row, "label": label, "label_notes": note.strip(), "labelled_on": today}
    errors = row_errors(trial, require_label=True)
    if not errors:
        row.update(trial)
    return errors


# ---------- the interactive part ----------

def ask_field(field, ask) -> str:
    column, question, allowed, may_be_empty = field
    hint = "/".join(allowed) if allowed else "number"
    while True:
        answer = ask(f"  {question} [{hint}]{' (Enter = unknown)' if may_be_empty else ''}: ").strip()
        if answer == "" and may_be_empty:
            return ""
        if allowed and answer in allowed:
            return answer
        if not allowed and answer.isdigit():
            return answer
        print(f"    -> please answer {hint}")


def show(row: dict, info: dict, position: str) -> None:
    print("\n" + "=" * 70)
    print(f"{position}  {row['id']}  {info.get('name') or '(no name in private id map)'}")
    print(f"  {row['category']} in {row['city']} | rating {row['rating'] or '-'} "
          f"| {row['review_count']} reviews | chain={row['is_chain']}")
    site = ("own website" if row["has_website"] == "1"
            else "social media only" if row["social_only"] == "1" else "no website")
    print(f"  {site}" + (f" -> {info['website']}" if info.get("website") else ""))
    if info.get("note"):
        print(f"  your note: {info['note']}")
    if not info.get("maps"):
        print("  ! no Maps link in data/private: search for the business by hand")


def edit_feature(row: dict, ask) -> None:
    column = ask("  which column? ").strip()
    if column not in COLUMNS or column in ("id", "label", "label_notes", "labelled_on"):
        print("    -> not an editable feature column")
        return
    old = row[column]
    row[column] = ask(f"  new value for {column} (now '{old}'): ").strip()
    errors = row_errors(row, require_label=False)
    if errors:
        print("    -> invalid, change undone:", "; ".join(errors))
        row[column] = old


def label_session(rows, id_map, targets, ask=input, open_url=webbrowser.open,
                  save=lambda: None, today=None, features_only=False) -> dict:
    """Walk through the target rows. ask/open_url/save are parameters so the
    tests can drive a whole session without a keyboard or browser."""
    today = today or date.today().isoformat()
    stats = {"labelled": 0, "skipped": 0, "features": 0}
    for n, row in enumerate(targets, start=1):
        info = id_map.get(row["id"], {})
        show(row, info, f"[{n}/{len(targets)}]")
        if info.get("maps"):
            open_url(info["maps"])

        for field in missing_fields(row):
            row[field[0]] = ask_field(field, ask)
            stats["features"] += 1
        save()
        if features_only:
            continue

        print(RUBRIC)
        while True:
            key = ask("  label 1/0/u  (s skip, q quit, o maps, w website, e edit): ").strip().lower()
            if key == "q":
                save()
                return stats
            if key == "s":
                stats["skipped"] += 1
                break
            if key == "o" and info.get("maps"):
                open_url(info["maps"])
            elif key == "w" and info.get("website"):
                open_url(info["website"])
            elif key == "e":
                edit_feature(row, ask)
                save()
            elif key in ("1", "0", "u"):
                label = "unsure" if key == "u" else key
                note = ask("  note (which check failed / why unsure"
                           + ("; optional for 1" if key == "1" else "") + "): ")
                errors = apply_label(row, label, note, today)
                if errors:
                    print("    -> not saved:", "; ".join(errors))
                    continue
                save()
                stats["labelled"] += 1
                break
            else:
                print("    -> unknown key")
    return stats


def main() -> None:
    parser = argparse.ArgumentParser(description="Fill missing features and label pilot rows.")
    parser.add_argument("--file", type=Path, default=PILOT)
    parser.add_argument("--id", help="only this row (also lets you relabel it)")
    parser.add_argument("--features-only", action="store_true")
    parser.add_argument("--no-open", action="store_true", help="don't open the browser")
    args = parser.parse_args()

    rows = load_rows(args.file)
    id_map = load_id_map(PRIVATE)
    if args.id:
        targets = [r for r in rows if r["id"] == args.id]
    elif args.features_only:
        targets = [r for r in rows if missing_fields(r)]
    else:
        targets = [r for r in rows if not r["label"]]
    if not targets:
        print("Nothing to do: no matching rows.")
        return

    print(f"{len(targets)} row(s) to go. Progress is saved after every business.")
    stats = label_session(
        rows, id_map, targets,
        open_url=(lambda url: None) if args.no_open else webbrowser.open,
        save=lambda: save_rows(args.file, rows),
        features_only=args.features_only)

    labels = [r["label"] for r in rows if r["label"]]
    print(f"\nThis session: {stats['labelled']} labelled, {stats['skipped']} skipped, "
          f"{stats['features']} features filled.")
    print(f"Overall: {len(labels)}/{len(rows)} labelled "
          f"(1: {labels.count('1')}, 0: {labels.count('0')}, unsure: {labels.count('unsure')})")
    if labels and labels.count("unsure") / len(rows) > 0.10:
        print("Warning: more than 10% unsure (the rubric allows at most 10%).")
    print("Check the file:  python src/check_data.py data/raw/pilot.csv")


if __name__ == "__main__":
    main()
