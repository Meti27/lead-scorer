#!/usr/bin/env python3
"""Split the labelled pilot ONCE into a training set and a frozen test set.

    python scripts/freeze_split.py            # writes v1; refuses to overwrite it

- `unsure` rows go in neither (rubric: excluded from training and testing, D006).
- Stratified: the test set keeps the same share of good / not-good leads.
- Seed 42, so the same input always gives the same split.
- MANIFEST.json stores a SHA-256 hash of both files; a test checks the hash, so the
  test set cannot change silently. Week 4 uses ONLY the training file (cross-
  validation). The test file is opened exactly once, in Week 5 (decision D017).
"""
import argparse
import csv
import hashlib
import json
import sys
from datetime import date
from pathlib import Path

from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from validate import COLUMNS, validate_rows  # noqa: E402

TEST_FILE = ROOT / "data/frozen_test/test_v1.csv"
TRAIN_FILE = ROOT / "data/train/train_v1.csv"
MANIFEST = ROOT / "data/frozen_test/MANIFEST.json"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def split(rows: list[dict], test_size: float, seed: int):
    usable = [r for r in rows if r["label"] in {"0", "1"}]
    train, test = train_test_split(usable, test_size=test_size, random_state=seed,
                                   stratify=[r["label"] for r in usable])
    order = lambda r: r["id"]  # noqa: E731 - stable file order
    return sorted(train, key=order), sorted(test, key=order)


def write(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows({c: r[c] for c in COLUMNS} for r in rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--input", type=Path, default=ROOT / "data/raw/pilot.csv")
    parser.add_argument("--test-size", type=float, default=0.3)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--force", action="store_true",
                        help="overwrite an existing frozen split (don't, once results exist)")
    args = parser.parse_args()

    if MANIFEST.exists() and not args.force:
        sys.exit(f"{MANIFEST.relative_to(ROOT)} exists: the test set is frozen. "
                 "Use --force only if you really mean to replace it.")
    with args.input.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    valid, problems = validate_rows(rows)
    if problems:
        sys.exit(f"Fix the data first ({len(problems)} problems, run src/check_data.py)")

    train, test = split(valid, args.test_size, args.seed)
    write(TRAIN_FILE, train)
    write(TEST_FILE, test)
    count = lambda rs, v: sum(r["label"] == v for r in rs)  # noqa: E731
    manifest = {
        "version": "v1",
        "created": date.today().isoformat(),
        "source": str(args.input.resolve().relative_to(ROOT)),
        "source_sha256": sha256(args.input),
        "seed": args.seed,
        "test_size": args.test_size,
        "excluded_unsure": count(valid, "unsure"),
        "train": {"file": str(TRAIN_FILE.relative_to(ROOT)), "sha256": sha256(TRAIN_FILE),
                  "rows": len(train), "label_1": count(train, "1"), "label_0": count(train, "0")},
        "test": {"file": str(TEST_FILE.relative_to(ROOT)), "sha256": sha256(TEST_FILE),
                 "rows": len(test), "label_1": count(test, "1"), "label_0": count(test, "0")},
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
