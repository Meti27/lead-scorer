"""Week 2 tests for the synthetic generator and the SQLite data model.
Case IDs (W2-Sxx, W2-Dxx) match docs/test_cases.csv."""
import csv
import sqlite3

import build_db
import generate_synthetic
from validate import COLUMNS, duplicate_ids


def test_W2_S01_same_seed_gives_identical_data():
    assert generate_synthetic.generate(seed=42) == generate_synthetic.generate(seed=42)


def test_W2_S02_different_seed_gives_different_data():
    assert generate_synthetic.generate(seed=42) != generate_synthetic.generate(seed=7)


def test_W2_S03_synthetic_rows_have_no_labels():
    # Labels are Meti's judgement of real businesses; synthetic data must never carry one.
    rows = generate_synthetic.generate()
    assert all(r["label"] == r["label_notes"] == r["labelled_on"] == "" for r in rows)


def test_W2_S04_exactly_one_planted_duplicate_and_schema_columns():
    rows = generate_synthetic.generate(seed=42, n=40)
    assert len(rows) == 41
    assert duplicate_ids(rows) == {"S010"}
    assert all(list(r) == COLUMNS for r in rows)


def test_W2_D01_database_builds_and_rejects_invalid_rows(tmp_path):
    synth = tmp_path / "synthetic.csv"
    with synth.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(generate_synthetic.generate(seed=42, n=40))
    db = tmp_path / "test.db"
    summary = build_db.build(db, {"synthetic": synth})

    assert summary["synthetic"] == {"rows_in_csv": 41, "inserted": 40, "rejected_ids": ["S010"]}
    con = sqlite3.connect(db)
    assert con.execute("SELECT COUNT(*) FROM business").fetchone()[0] == 40
    assert con.execute("SELECT COUNT(*) FROM baseline_score").fetchone()[0] == 40
    assert con.execute("SELECT COUNT(*) FROM label").fetchone()[0] == 0  # synthetic: none
    # Every score belongs to a business (relationship holds).
    orphans = con.execute("SELECT COUNT(*) FROM baseline_score s LEFT JOIN business b "
                          "ON s.business_id = b.id WHERE b.id IS NULL").fetchone()[0]
    assert orphans == 0
    # Empty CSV cells are stored as NULL ("not measured"), not as empty strings.
    assert con.execute("SELECT rating FROM business WHERE id='S004'").fetchone()[0] is None
