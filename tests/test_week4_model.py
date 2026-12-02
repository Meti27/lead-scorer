"""Week 4 tests: frozen split, models, metrics helpers, model in the CLI.
Case IDs match docs/test_cases.csv."""
import csv
import hashlib
import json
import sys
from pathlib import Path

import cli
import evaluate
import freeze_split
import model as M
import numpy as np
import pytest
from pipeline import score_lead

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return list(csv.DictReader(path.open(encoding="utf-8")))


def lead(i, label, **kw):
    row = {"id": f"T{i:03}", "city": "Tetovo", "country": "MK", "category": "cafe",
           "source": "other", "collected_on": "2026-11-30", "rating": "4.7",
           "review_count": "80", "months_since_last_review": "1", "photo_count_band": "11-50",
           "has_hours": "1", "has_website": "0", "social_only": "0", "is_chain": "0",
           "https": "", "mobile_friendly": "", "pagespeed_mobile": "", "footer_year": "",
           "has_menu_or_booking": "", "label": label, "label_notes": "x", "labelled_on": ""}
    row.update(kw)
    return row


def toy_rows():
    good = [lead(i, "1") for i in range(12)]
    bad = [lead(20 + i, "0", is_chain="1", months_since_last_review="12") for i in range(6)]
    return good + bad + [lead(40, "unsure")]


def test_W4_M01_frozen_split_matches_manifest_and_is_clean():
    manifest = json.loads(freeze_split.MANIFEST.read_text())
    train_file = ROOT / manifest["train"]["file"]  # current training version
    for entry in [manifest["train"], manifest["test"]] + manifest.get("history", []):
        path = ROOT / entry["file"]
        assert hashlib.sha256(path.read_bytes()).hexdigest() == entry["sha256"], \
            f"{path.name} changed after it was recorded"
    train, test = read(train_file), read(freeze_split.TEST_FILE)
    assert not {r["id"] for r in train} & {r["id"] for r in test}  # no business in both
    assert {r["label"] for r in train + test} == {"0", "1"}       # unsure excluded
    assert (len(train), len(test)) == (manifest["train"]["rows"], manifest["test"]["rows"])


def test_W4_M02_split_is_stratified_and_reproducible():
    rows = toy_rows()
    train_a, test_a = freeze_split.split(rows, 0.3, 42)
    train_b, test_b = freeze_split.split(rows, 0.3, 42)
    assert [r["id"] for r in test_a] == [r["id"] for r in test_b]
    assert "T040" not in {r["id"] for r in train_a + test_a}  # unsure left out
    assert sum(r["label"] == "0" for r in test_a) == 2          # 6 bad * 0.3 -> 2


def test_W4_M03_freezing_again_is_refused(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["freeze_split.py"])
    with pytest.raises(SystemExit) as exc:
        freeze_split.main()
    assert "frozen" in str(exc.value)


def test_W4_M04_rule_baseline_never_learns_and_uses_threshold_80():
    rows = toy_rows()[:-1]
    base = M.RuleBaseline()
    before = base.predict(rows).tolist()
    base.fit([{**r, "label": "0"} for r in rows])  # "training" on flipped labels
    assert base.predict(rows).tolist() == before
    scores = [base.score(r) for r in rows]
    assert before == [int(s >= 80) for s in scores]


def test_W4_M05_logreg_learns_toy_pattern_and_explains_in_words():
    rows = toy_rows()[:-1]
    logreg = M.fit(M.make_models()["logreg"], rows)
    p_good, p_chain = M.probability(logreg, [lead(99, ""), lead(98, "", is_chain="1",
                                                                months_since_last_review="12")])
    assert 0 <= p_chain < 0.5 < p_good <= 1
    why = M.explain(logreg, lead(98, "", is_chain="1", months_since_last_review="12"))
    assert why and all("_" not in w for w in why)  # plain words, no column names
    assert any("part of a chain: yes -> lowers" in w for w in why)


def test_W4_M06_metric_helpers_handle_no_skill_models():
    y = np.array([1, 1, 1, 0])
    assert evaluate.precision_at_k(y, np.full(4, 0.5), 2) == 0.75  # tie -> base rate
    assert evaluate.precision_at_k(y, np.array([0.9, 0.1, 0.8, 0.95]), 2) == 0.5
    m = evaluate.metrics(y, np.ones(4, dtype=int), np.full(4, 0.5))
    assert (m["balanced_accuracy"], m["roc_auc"], m["recall"]) == (0.5, 0.5, 1.0)


def test_W4_M07_week4_evaluation_never_reads_the_frozen_test_set():
    source = Path(evaluate.__file__).read_text()
    assert "test_v1" not in source and "TEST_FILE" not in source
    saved = json.loads((ROOT / "results/metrics_cv.json").read_text())
    assert saved["config"]["data"]["test_set_opened"] is False
    assert saved["config"]["data"]["train_sha256"] == json.loads(
        freeze_split.MANIFEST.read_text())["train"]["sha256"]


def test_W4_M08_cli_with_saved_model(capsys):
    args = ["score", "--category", "bakery", "--city", "Tetovo", "--rating", "4.7",
            "--reviews", "300", "--photos", "50+", "--hours", "yes", "--website", "none",
            "--chain", "--months", "1", "--model", "logreg"]
    assert cli.main(args) == 0
    out = capsys.readouterr().out
    assert "ML model (logreg)" in out and "P(good lead)" in out


def test_W4_M09_missing_model_file_is_a_clean_error(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(M, "MODEL_DIR", tmp_path)
    monkeypatch.setattr(M.load, "__defaults__", (tmp_path,))
    assert cli.main(["batch", str(cli.DEMO_FILE), "--model", "tree"]) == 1
    assert "evaluate.py" in capsys.readouterr().err


def test_W4_M10_pipeline_with_model_is_fast_and_scores_every_valid_row():
    logreg = M.load("logreg")
    rows = read(ROOT / "data/raw/pilot.csv")
    results = [score_lead(r, model=logreg) for r in rows]
    assert all(r["ok"] for r in results)
    assert max(r["elapsed_ms"] for r in results) < 100  # target T6
    assert all(0 <= r["model"]["probability_good_lead"] <= 1 for r in results)


def test_W4_M11_extending_training_never_takes_test_rows():
    import extend_train
    train = [lead(1, "1"), lead(2, "0")]
    test = [lead(3, "1")]
    pilot = train + test + [lead(4, "1"), lead(5, "unsure"), lead(6, "0")]
    added = extend_train.new_training_rows(pilot, train, test)
    assert [r["id"] for r in added] == ["T004", "T006"]  # not T003 (test), not unsure
    manifest = json.loads(freeze_split.MANIFEST.read_text())
    current = {r["id"] for r in read(ROOT / manifest["train"]["file"])}
    assert not current & {r["id"] for r in read(freeze_split.TEST_FILE)}
    for old in manifest.get("history", []):  # every older training version is a subset
        assert {r["id"] for r in read(ROOT / old["file"])} <= current
