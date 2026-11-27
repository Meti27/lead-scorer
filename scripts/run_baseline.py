#!/usr/bin/env python3
"""Run the non-AI rule baseline (src/outreach_scoring.py) on a CSV and save the output.

Steps: load CSV -> validate every row -> score the valid rows -> write results.
Invalid rows are NOT silently scored: they are listed in the *_problems.csv file.

Outputs (for --name synthetic):
    results/baseline_synthetic.json          full output incl. plain-English reasons
    results/baseline_synthetic.csv           same, one row per business (easy to screenshot)
    results/baseline_synthetic_problems.csv  rows that failed validation and why
    results/manual_calc_check.csv            expected (hand-calculated) vs actual, if --expected

Usage:
    python scripts/run_baseline.py data/synthetic/synthetic_leads.csv --name synthetic \
        --expected data/synthetic/manual_cases_expected.csv
    python scripts/run_baseline.py data/raw/pilot.csv --name pilot
"""
import argparse
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from score_leads import load_csv, score_rows  # noqa: E402
from validate import validate_rows  # noqa: E402

RESULTS = ROOT / "results"


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def compare_with_expected(scored: list[dict], expected_path: Path) -> list[dict]:
    """Put the hand calculation next to what the code actually produced."""
    by_id = {row["id"]: row for row in scored}
    out = []
    for exp in csv.DictReader(expected_path.open(encoding="utf-8")):
        act = by_id.get(exp["id"])
        row = {"case": exp["case"], "id": exp["id"], "case_type": exp["case_type"]}
        for key, col in [("strength", "business_strength_score"),
                         ("need", "digital_need_score"),
                         ("opportunity", "opportunity_score"),
                         ("priority", "priority")]:
            row[f"expected_{key}"] = exp[f"expected_{key}"]
            row[f"actual_{key}"] = act[col] if act else "NOT SCORED"
        row["match"] = "PASS" if act and all(
            str(row[f"expected_{k}"]) == str(row[f"actual_{k}"])
            for k in ("strength", "need", "opportunity", "priority")) else "FAIL"
        out.append(row)
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the rule baseline on a lead CSV.")
    parser.add_argument("input", type=Path)
    parser.add_argument("--name", required=True, help="output name, e.g. synthetic or pilot")
    parser.add_argument("--expected", type=Path, help="hand-calculated expected scores CSV")
    args = parser.parse_args()

    rows = load_csv(args.input)
    # Labels are not needed to score: the baseline never reads them.
    valid, problems = validate_rows(rows, require_label=False)
    scored = score_rows(valid)

    RESULTS.mkdir(exist_ok=True)
    base = RESULTS / f"baseline_{args.name}"
    base.with_suffix(".json").write_text(
        json.dumps(scored, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    flat = [{**r, "score_reasons": "; ".join(r["score_reasons"])} for r in scored]
    write_csv(base.with_suffix(".csv"), flat, list(flat[0]) if flat else ["id"])
    write_csv(Path(f"{base}_problems.csv"),
              [{"id": i, "problem": p} for i, p in problems], ["id", "problem"])

    print(f"Input rows: {len(rows)} | scored: {len(scored)} | rejected rows: "
          f"{len({i for i, _ in problems})}")
    for row_id, problem in problems:
        print(f"  rejected {row_id}: {problem}")
    print(f"{'id':<6} {'category':<12} {'strength':>8} {'need':>5} {'opp':>4}  priority")
    for r in scored:
        print(f"{r['id']:<6} {r['category']:<12} {r['business_strength_score']:>8} "
              f"{r['digital_need_score']:>5} {r['opportunity_score']:>4}  {r['priority']}")

    if args.expected:
        check = compare_with_expected(scored, args.expected)
        write_csv(RESULTS / "manual_calc_check.csv", check, list(check[0]))
        passed = sum(r["match"] == "PASS" for r in check)
        print(f"\nManual calculation check: {passed}/{len(check)} PASS "
              f"-> results/manual_calc_check.csv")


if __name__ == "__main__":
    main()
