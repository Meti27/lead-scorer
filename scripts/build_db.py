#!/usr/bin/env python3
"""Build the SQLite database data/leads.db from the CSV files.

The CSV files stay the source of truth (easy to edit and diff in Git). The database
is a regenerable view of them that shows the data model and its relationships, and
allows SQL queries. It is git-ignored: delete it and run this script again any time.

Usage:
    python scripts/build_db.py
    sqlite3 data/leads.db ".tables"   # then e.g. SELECT * FROM business LIMIT 5;
"""
import json
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from score_leads import load_csv, score_rows  # noqa: E402
from validate import validate_rows  # noqa: E402

DB_PATH = ROOT / "data" / "leads.db"
BASELINE_VERSION = "outreach_scoring-v1"
SOURCES = {"pilot": ROOT / "data/raw/pilot.csv",
           "synthetic": ROOT / "data/synthetic/synthetic_leads.csv"}
BUSINESS_COLUMNS = ["id", "city", "country", "category", "source", "collected_on", "rating",
                    "review_count", "months_since_last_review", "photo_count_band",
                    "has_hours", "has_website", "social_only", "https", "mobile_friendly",
                    "pagespeed_mobile", "footer_year", "has_menu_or_booking", "is_chain"]


def _value(v):
    """Empty CSV cells become SQL NULL (= not measured), not empty strings."""
    return None if v in ("", None) else v


def build(db_path: Path = DB_PATH, sources: dict = SOURCES) -> dict:
    db_path.unlink(missing_ok=True)  # always rebuild from scratch: no stale rows
    con = sqlite3.connect(db_path)
    con.executescript((ROOT / "data/schema.sql").read_text(encoding="utf-8"))
    summary = {}
    for dataset, path in sources.items():
        rows = load_csv(path)
        valid, problems = validate_rows(rows, require_label=False)
        # Rows that fail validation (e.g. the planted duplicate, incomplete pilot rows)
        # are reported, not inserted, so the DB only holds rows that pass the rules.
        for r in valid:
            con.execute(
                f"INSERT INTO business (dataset, {', '.join(BUSINESS_COLUMNS)}) "
                f"VALUES (?, {', '.join('?' * len(BUSINESS_COLUMNS))})",
                [dataset] + [_value(r[c]) for c in BUSINESS_COLUMNS])
            if r.get("label"):
                con.execute("INSERT INTO label VALUES (?, ?, ?, ?, 'rubric-v1')",
                            (r["id"], r["label"], _value(r["label_notes"]),
                             _value(r["labelled_on"])))
        for s in score_rows(valid):
            con.execute("INSERT INTO baseline_score VALUES (?, ?, ?, ?, ?, ?, ?)",
                        (s["id"], BASELINE_VERSION, s["business_strength_score"],
                         s["digital_need_score"], s["opportunity_score"], s["priority"],
                         json.dumps(s["score_reasons"], ensure_ascii=False)))
        summary[dataset] = {"rows_in_csv": len(rows), "inserted": len(valid),
                            "rejected_ids": sorted({i for i, _ in problems})}
    con.commit()
    con.close()
    return summary


if __name__ == "__main__":
    for dataset, info in build().items():
        print(f"{dataset}: {info['inserted']}/{info['rows_in_csv']} rows inserted; "
              f"rejected: {', '.join(info['rejected_ids']) or 'none'}")
    print(f"-> {DB_PATH.relative_to(ROOT)}")
