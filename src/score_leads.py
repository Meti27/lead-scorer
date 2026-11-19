#!/usr/bin/env python3
"""Score privacy-safe lead rows with the outreach rule baseline.

This command deliberately excludes the human label from its output and never uses it
as an input feature. That keeps the baseline independent from the course target.
"""

import argparse
import csv
import json
from pathlib import Path

try:
    from .outreach_scoring import (
        calculate_business_strength,
        calculate_digital_need,
        calculate_opportunity,
    )
except ImportError:  # Support `python src/score_leads.py ...`.
    from outreach_scoring import (
        calculate_business_strength,
        calculate_digital_need,
        calculate_opportunity,
    )


def score_rows(rows: list[dict]) -> list[dict]:
    scored_rows = []
    for row in rows:
        strength, strength_reasons = calculate_business_strength(row)
        digital_need, need_reasons = calculate_digital_need(row)
        opportunity = calculate_opportunity(strength, digital_need)
        scored_rows.append(
            {
                "id": row.get("id"),
                "city": row.get("city"),
                "country": row.get("country"),
                "category": row.get("category"),
                "business_strength_score": strength,
                "digital_need_score": digital_need,
                **opportunity,
                "score_reasons": strength_reasons + need_reasons,
            }
        )
    return sorted(
        scored_rows,
        key=lambda item: item["opportunity_score"],
        reverse=True,
    )


def load_csv(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run the explainable outreach rule baseline on public lead features."
    )
    parser.add_argument("input", type=Path, help="Privacy-safe input CSV")
    parser.add_argument("--output", type=Path, help="Optional JSON output path")
    args = parser.parse_args()

    result = score_rows(load_csv(args.input))
    payload = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload + "\n", encoding="utf-8")
        print(f"Scored {len(result)} leads -> {args.output}")
    else:
        print(payload)


if __name__ == "__main__":
    main()
