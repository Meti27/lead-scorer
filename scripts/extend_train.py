#!/usr/bin/env python3
"""Add newly labelled businesses to the TRAINING set without touching the frozen test set.

    python scripts/extend_train.py --version v2

New rows = labelled (0/1) rows in data/raw/pilot.csv that are in neither the current
training file nor the frozen test file. They all go into training: the test set v1
stays exactly as frozen (its hash is checked first), so the Week 5 comparison is still
on data no model has seen. MANIFEST.json keeps every training version in "history".
(decision D020)
"""
import argparse
import csv
import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
from freeze_split import MANIFEST, TEST_FILE, sha256, write  # noqa: E402
from validate import validate_rows  # noqa: E402


def read(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def new_training_rows(pilot: list[dict], train: list[dict], test: list[dict]) -> list[dict]:
    taken = {r["id"] for r in train} | {r["id"] for r in test}
    return [r for r in pilot if r["label"] in {"0", "1"} and r["id"] not in taken]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--version", required=True, help="new training version, e.g. v2")
    parser.add_argument("--input", type=Path, default=ROOT / "data/raw/pilot.csv")
    args = parser.parse_args()

    manifest = json.loads(MANIFEST.read_text())
    if sha256(TEST_FILE) != manifest["test"]["sha256"]:
        sys.exit("The frozen test set changed since it was frozen. Stop and check.")
    current = ROOT / manifest["train"]["file"]
    if sha256(current) != manifest["train"]["sha256"]:
        sys.exit(f"{current.name} changed since it was recorded. Stop and check.")
    out = ROOT / f"data/train/train_{args.version}.csv"
    if out.exists():
        sys.exit(f"{out.relative_to(ROOT)} already exists")

    pilot = read(args.input)
    valid, problems = validate_rows(pilot)
    if problems:
        sys.exit(f"Fix the data first ({len(problems)} problems, run src/check_data.py)")
    train, test = read(current), read(TEST_FILE)
    added = new_training_rows(valid, train, test)
    if not added:
        sys.exit("No new labelled rows to add.")

    rows = sorted(train + added, key=lambda r: r["id"])
    write(out, rows)
    count = lambda v: sum(r["label"] == v for r in rows)  # noqa: E731
    manifest.setdefault("history", []).append(manifest["train"])
    manifest["train"] = {
        "file": str(out.relative_to(ROOT)), "sha256": sha256(out), "rows": len(rows),
        "label_1": count("1"), "label_0": count("0"), "version": args.version,
        "created": date.today().isoformat(), "extends": str(current.relative_to(ROOT)),
        "added_ids": [r["id"] for r in added], "source_sha256": sha256(args.input),
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"{out.relative_to(ROOT)}: {len(train)} + {len(added)} = {len(rows)} rows "
          f"({count('1')} good, {count('0')} not). Test set v1 untouched.")


if __name__ == "__main__":
    main()
