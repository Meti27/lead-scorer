#!/usr/bin/env python3
"""Create a privacy-safe research sample from outreach analyzed packets.

The source outreach packets may contain names, addresses, contact details, and URLs.
This importer emits an explicit allowlist of non-identifying features only. Its rule
scores are evidence from the existing outreach baseline, not course target labels.
"""

import argparse
import csv
import json
from pathlib import Path

PUBLIC_FIELDS = (
    "sample_id",
    "source_type",
    "city",
    "country",
    "category",
    "niche",
    "rating",
    "review_count",
    "has_website",
    "presence_type",
    "business_strength_score",
    "digital_need_score",
    "opportunity_score",
    "final_priority_score",
    "priority",
)


def convert_packets(packets: list[dict]) -> list[dict]:
    rows = []
    for index, packet in enumerate(packets, start=1):
        business = packet.get("business", {})
        presence = packet.get("online_presence", {})
        scores = packet.get("scores", {})
        raw_lead = packet.get("raw_lead", {})
        presence_type = presence.get("presence_type", "")
        has_website = bool(raw_lead.get("website")) or presence_type.startswith(
            "official_website"
        )
        rows.append(
            {
                "sample_id": f"O{index:03d}",
                "source_type": packet.get("source", {}).get("type", ""),
                "city": business.get("city", ""),
                "country": business.get("country", ""),
                "category": business.get("category", ""),
                "niche": business.get("niche", ""),
                "rating": business.get("rating", ""),
                "review_count": business.get("reviews_count", ""),
                "has_website": int(has_website),
                "presence_type": presence_type,
                "business_strength_score": scores.get("business_strength_score", ""),
                "digital_need_score": scores.get("digital_need_score", ""),
                "opportunity_score": scores.get("opportunity_score", ""),
                "final_priority_score": scores.get("final_priority_score", ""),
                "priority": scores.get("priority", ""),
            }
        )
    return rows


def write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=PUBLIC_FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Anonymize outreach analyzed packets for course research."
    )
    parser.add_argument("input", type=Path, help="Private analyzed-packets JSON")
    parser.add_argument("output", type=Path, help="Public anonymized CSV")
    args = parser.parse_args()

    packets = json.loads(args.input.read_text(encoding="utf-8"))
    if not isinstance(packets, list):
        raise ValueError("Input must be a JSON list of analyzed packets")
    rows = convert_packets(packets)
    write_csv(args.output, rows)
    print(f"Wrote {len(rows)} anonymized rows -> {args.output}")


if __name__ == "__main__":
    main()
