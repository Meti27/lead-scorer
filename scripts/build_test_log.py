#!/usr/bin/env python3
"""Run the test suite and write the test log (expected vs actual) from the REAL run.

docs/test_cases.csv  : hand-written case list (id, week, type, input, expected)
pytest --junitxml    : what actually happened
docs/TEST_LOG.csv    : the two merged (+ docs/TEST_LOG.xlsx for submission)

A case is PASS only if every pytest test belonging to it passed in this run.
A case with no matching test is logged as NOT RUN, never as PASS.

Usage:  python scripts/build_test_log.py
"""
import csv
import subprocess
import sys
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CASES = ROOT / "docs/test_cases.csv"
JUNIT = ROOT / "results/pytest_report.xml"
LOG_CSV = ROOT / "docs/TEST_LOG.csv"
FIELDS = ["id", "week", "case_type", "input", "expected", "actual", "pass_fail",
          "evidence", "run_date"]


def run_pytest() -> list[dict]:
    """Run pytest once; return one dict per executed test."""
    JUNIT.parent.mkdir(exist_ok=True)
    subprocess.run([sys.executable, "-m", "pytest", "-q", f"--junitxml={JUNIT}"], cwd=ROOT)
    results = []
    for case in ET.parse(JUNIT).getroot().iter("testcase"):
        failure = case.find("failure")
        if failure is None:
            failure = case.find("error")
        results.append({
            "name": case.get("name", "").split("[")[0],  # drop [param] suffix
            "param": case.get("name", ""),
            "file": case.get("classname", "").replace(".", "/"),
            "ok": failure is None and case.find("skipped") is None,
            "message": "" if failure is None else (failure.get("message") or "")[:200],
        })
    return results


def matching(case_test: str, results: list[dict]) -> list[dict]:
    if case_test.endswith(".py"):  # a whole file, e.g. the pre-existing tests
        stem = case_test.removesuffix(".py")
        return [r for r in results if r["file"].startswith(stem)]
    return [r for r in results if r["name"] == case_test]


def main() -> None:
    results = run_pytest()
    today = date.today().isoformat()
    rows = []
    for case in csv.DictReader(CASES.open(encoding="utf-8")):
        hits = matching(case["test"], results)
        failed = [h for h in hits if not h["ok"]]
        if not hits:
            actual, verdict = "no test found in this run", "NOT RUN"
        elif failed:
            actual = f"{len(failed)}/{len(hits)} failed: " + "; ".join(
                f"{h['param']}: {h['message']}" for h in failed)
            verdict = "FAIL"
        else:
            actual = f"as expected ({len(hits)}/{len(hits)} test runs passed)"
            verdict = "PASS"
        rows.append({**{k: case[k] for k in ("id", "week", "case_type", "input", "expected")},
                     "actual": actual, "pass_fail": verdict,
                     "evidence": f"{case['test']} -> results/pytest_report.xml",
                     "run_date": today})

    with LOG_CSV.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    try:  # the course asks for .xlsx or .csv; write both when openpyxl is available
        import pandas as pd
        pd.DataFrame(rows, columns=FIELDS).to_excel(LOG_CSV.with_suffix(".xlsx"), index=False)
    except ImportError:
        print("pandas/openpyxl not installed: skipped TEST_LOG.xlsx")

    counts = {v: sum(r["pass_fail"] == v for r in rows) for v in ("PASS", "FAIL", "NOT RUN")}
    print(f"Test log: {counts} -> {LOG_CSV.relative_to(ROOT)}")
    sys.exit(1 if counts["FAIL"] or counts["NOT RUN"] else 0)


if __name__ == "__main__":
    main()
