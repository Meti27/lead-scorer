#!/usr/bin/env python3
"""Command-line prototype: score one business, a whole CSV, or the demo set.

    python src/cli.py score --category cafe --city Tetovo --rating 4.7 --reviews 38 \
                            --photos 11-50 --hours yes --website none
    python src/cli.py batch data/raw/pilot.csv
    python src/cli.py demo

Exit codes: 0 = scored, 2 = invalid input (message says what to fix), 1 = file problem.
No business names, contacts or links are accepted (privacy, see pipeline.py).
"""
import argparse
import csv
import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pipeline import score_lead  # noqa: E402
from validate import missing_columns  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DEMO_FILE = ROOT / "data" / "demo" / "demo_leads.csv"
YES_NO = {"yes": "1", "y": "1", "1": "1", "no": "0", "n": "0", "0": "0"}
WEBSITE = {"none": ("0", "0"), "social": ("0", "1"), "yes": ("1", "0")}


def _yes_no(value):
    """yes/no -> 1/0. Anything else is passed through so the validator names the field."""
    if value is None:
        return ""
    return YES_NO.get(value.strip().lower(), value)


def args_to_row(args) -> dict:
    website = WEBSITE.get(args.website.strip().lower())
    row = {
        "category": args.category, "city": args.city, "rating": args.rating or "",
        "review_count": args.reviews, "photo_count_band": args.photos,
        "months_since_last_review": args.months or "",
        "has_hours": _yes_no(args.hours), "is_chain": "1" if args.chain else "0",
        "https": _yes_no(args.https), "mobile_friendly": _yes_no(args.mobile),
        "pagespeed_mobile": args.pagespeed or "", "footer_year": args.footer_year or "",
        "has_menu_or_booking": _yes_no(args.menu),
    }
    if website is None:
        row["has_website"] = args.website  # the validator will report it
        row["social_only"] = "0"
    else:
        row["has_website"], row["social_only"] = website
    return row


def print_result(result: dict) -> None:
    if not result["ok"]:
        print(f"Could not score lead '{result['id']}'. Please fix:")
        for error in result["errors"]:
            print(f"  - {error}")
        return
    base = result["baseline"]
    print(f"Lead {result['id']}: {base['priority'].upper()} priority "
          f"(opportunity {base['opportunity_score']}/100)")
    print(f"  business strength {base['business_strength']}/100, "
          f"digital need {base['digital_need']}/100  [{base['version']}]")
    print("  Why:")
    for reason in result["reasons"]:
        print(f"    - {reason}")
    if result.get("model"):
        m = result["model"]
        print(f"  ML model ({m['name']}): {m['says'].upper()}, "
              f"P(good lead) = {m['probability_good_lead']:.2f}")
        for reason in m["why"]:
            print(f"    - {reason}")
    for warning in result["warnings"]:
        print(f"  Warning: {warning}")
    print(f"  Next step: {result['next_step']}")
    print(f"  ({result['elapsed_ms']} ms)")


def _show(path: Path) -> str:
    """Path relative to the repo when possible (keeps home folders out of results/)."""
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def load_model(name: str):
    """None for the plain baseline, else the trained model from results/models/."""
    if name == "baseline":
        return None
    from model import load
    return load(name)


def run_batch(path: Path, out: Path, quiet: bool = False, model=None,
              model_name: str = "baseline") -> int:
    try:
        with path.open(newline="", encoding="utf-8-sig") as handle:
            reader = csv.DictReader(handle)
            rows = list(reader)
            missing = missing_columns(reader.fieldnames)
    except FileNotFoundError:
        print(f"File not found: {path}", file=sys.stderr)
        return 1
    except (UnicodeDecodeError, csv.Error) as exc:
        print(f"Could not read {path} as CSV: {exc}", file=sys.stderr)
        return 1
    if not rows:
        print(f"{path} has no data rows.", file=sys.stderr)
        return 1
    if missing:
        print(f"{path} is missing required column(s): {', '.join(missing)}. "
              "Use the pilot CSV format (see docs/data_schema.md).", file=sys.stderr)
        return 1

    results, seen = [], set()
    for row in rows:
        result = score_lead(row, model=model, model_name=model_name)
        if result["ok"] and result["id"] in seen:  # same rule as validate_rows
            result = {**result, "ok": False, "errors": ["duplicate id"]}
        seen.add(result["id"])
        results.append(result)

    ok = [r for r in results if r["ok"]]
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["id", "ok", "priority", "opportunity_score", "business_strength",
                         "digital_need", "model", "model_probability", "model_says",
                         "reasons_or_errors", "elapsed_ms"])
        for r in sorted(results, key=lambda r: -r["baseline"]["opportunity_score"]
                        if r["ok"] else 1):
            if r["ok"]:
                b = r["baseline"]
                m = r.get("model") or {}
                writer.writerow([r["id"], 1, b["priority"], b["opportunity_score"],
                                 b["business_strength"], b["digital_need"],
                                 m.get("name", ""), m.get("probability_good_lead", ""),
                                 m.get("says", ""), "; ".join(r["reasons"] + m.get("why", [])),
                                 r["elapsed_ms"]])
            else:
                writer.writerow([r["id"], 0, "", "", "", "", "", "", "",
                                 "; ".join(r["errors"]), r["elapsed_ms"]])

    times = [r["elapsed_ms"] for r in results]
    summary = {
        "input": _show(path), "output": _show(out), "rows": len(results), "scored": len(ok),
        "rejected": len(results) - len(ok),
        "success_rate": round(len(ok) / len(results), 3),
        "priority_counts": {p: sum(r["baseline"]["priority"] == p for r in ok)
                            for p in ("high", "medium", "low")},
        "ms_per_lead_median": round(statistics.median(times), 3),
        "ms_per_lead_max": round(max(times), 3),
    }
    out.with_suffix(".summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    if not quiet:
        print(f"Scored {summary['scored']}/{summary['rows']} leads "
              f"({summary['success_rate']:.0%}), rejected {summary['rejected']}.")
        print(f"  high {summary['priority_counts']['high']}, "
              f"medium {summary['priority_counts']['medium']}, "
              f"low {summary['priority_counts']['low']}")
        print(f"  median {summary['ms_per_lead_median']} ms per lead, "
              f"max {summary['ms_per_lead_max']} ms")
        for r in results:
            if not r["ok"]:
                print(f"  rejected {r['id']}: {'; '.join(r['errors'])}")
        print(f"  -> {_show(out)}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Local business website-lead scorer.")
    sub = parser.add_subparsers(dest="command", required=True)

    one = sub.add_parser("score", help="score one business typed on the command line")
    one.add_argument("--category", required=True,
                     help="restaurant, cafe, bar, bakery, hotel, clinic, dentist, salon, "
                          "barber, gym, car_service, shop, trades, other")
    one.add_argument("--city", required=True)
    one.add_argument("--reviews", required=True, help="number of Google reviews")
    one.add_argument("--rating", help="star rating 1.0-5.0 (leave out if 0 reviews)")
    one.add_argument("--photos", required=True, help="photo count band: 0, 1-10, 11-50, 50+")
    one.add_argument("--hours", required=True, help="opening hours listed? yes/no")
    one.add_argument("--website", required=True,
                     help="none / social (only Facebook/Instagram) / yes")
    one.add_argument("--months", help="months since the last review")
    one.add_argument("--chain", action="store_true", help="part of a chain")
    one.add_argument("--https", help="website uses https? yes/no")
    one.add_argument("--mobile", help="website mobile friendly? yes/no")
    one.add_argument("--pagespeed", help="mobile PageSpeed score 0-100")
    one.add_argument("--footer-year", help="copyright year in the website footer")
    one.add_argument("--menu", help="website has a menu or booking? yes/no")
    one.add_argument("--json", action="store_true", help="print the full result as JSON")
    model_help = ("baseline (rules only, default) or logreg / tree: also show the ML model "
                  "trained by scripts/evaluate.py")
    one.add_argument("--model", default="baseline", choices=["baseline", "logreg", "tree"],
                     help=model_help)

    many = sub.add_parser("batch", help="score every row of a CSV in the pilot format")
    many.add_argument("file", type=Path)
    many.add_argument("--out", type=Path, help="default: results/cli_<file name>.csv")
    many.add_argument("--model", default="baseline", choices=["baseline", "logreg", "tree"],
                      help=model_help)

    sub.add_parser("demo", help="score the demo set in data/demo/")
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    name = getattr(args, "model", "baseline")
    try:
        model = load_model(name)
    except FileNotFoundError as exc:
        print(exc, file=sys.stderr)
        return 1
    if args.command == "score":
        result = score_lead(args_to_row(args), model=model, model_name=name)
        if args.json:
            print(json.dumps(result, indent=2))
        else:
            print_result(result)
        return 0 if result["ok"] else 2
    if args.command == "batch":
        out = args.out or ROOT / "results" / f"cli_{args.file.stem}.csv"
        return run_batch(args.file, out, model=model, model_name=name)
    return run_batch(DEMO_FILE, ROOT / "results" / "cli_demo.csv")


if __name__ == "__main__":
    sys.exit(main())
