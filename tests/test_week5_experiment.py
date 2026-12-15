"""Week 5 tests: the controlled experiment. Case IDs match docs/test_cases.csv.

The logic tests (E01-E06) use the TRAINING set only, split in two, so testing the code
never opens the frozen test set. E07 checks the saved results of the one real run."""
import csv
import json
import subprocess
from pathlib import Path

import experiment as X
import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
TRAIN = ROOT / json.loads((ROOT / "data/frozen_test/MANIFEST.json").read_text())["train"]["file"]


def read(path):
    return list(csv.DictReader(path.open(encoding="utf-8")))


def train_halves():
    rows = read(TRAIN)
    return rows[::2], rows[1::2]


def test_W5_E01_every_method_scores_every_row_with_the_same_metrics():
    fit_rows, eval_rows = train_halves()
    res = X.run(fit_rows, eval_rows)
    assert set(res["results"]) == {"dummy", "baseline", "logreg", "tree"}
    for name, r in res["results"].items():
        assert len(res["preds"][name]) == len(eval_rows)
        assert set(r["metrics"]) == {"accuracy", "balanced_accuracy", "precision", "recall", "f1",
                                     "roc_auc", "precision_at_5", "precision_at_10"}
        assert sum(map(sum, r["confusion_matrix"])) == len(eval_rows)
        lo, hi = r["balanced_accuracy_ci95"]
        assert lo <= r["metrics"]["balanced_accuracy"] + 1e-9 and r["metrics"]["balanced_accuracy"] <= hi + 1e-9
    assert res["results"]["dummy"]["metrics"]["balanced_accuracy"] == 0.5
    assert res["results"]["dummy"]["metrics"]["roc_auc"] == 0.5


def test_W5_E02_run_is_reproducible():
    fit_rows, eval_rows = train_halves()
    a, b = X.run(fit_rows, eval_rows), X.run(fit_rows, eval_rows)
    assert a["results"] == b["results"]
    assert a["difference_logreg_minus_baseline"] == b["difference_logreg_minus_baseline"]


@pytest.mark.parametrize("lr,base,ci,expected", [
    ({"balanced_accuracy": 0.9, "precision_at_5": 1.0}, {"balanced_accuracy": 0.6, "precision_at_5": 0.8}, [0.05, 0.5], "value"),
    ({"balanced_accuracy": 0.9, "precision_at_5": 1.0}, {"balanced_accuracy": 0.8, "precision_at_5": 1.0}, [-0.1, 0.3], "inconclusive"),
    ({"balanced_accuracy": 0.7, "precision_at_5": 1.0}, {"balanced_accuracy": 0.7, "precision_at_5": 0.8}, [-0.2, 0.2], "no_value"),
    ({"balanced_accuracy": 0.9, "precision_at_5": 0.6}, {"balanced_accuracy": 0.6, "precision_at_5": 0.8}, [0.05, 0.5], "no_value"),
])
def test_W5_E03_decision_rule_matches_the_plan(lr, base, ci, expected):
    assert X.verdict(lr, base, {"point": 0, "ci95": ci})["decision"] == expected


def test_W5_E04_paired_difference_and_mcnemar():
    y = np.array([1, 1, 1, 1, 0, 0])
    a = np.array([1, 1, 1, 1, 0, 0])          # all right
    b = np.array([1, 1, 0, 0, 1, 0])          # 3 wrong
    d = X.paired_difference(y, a, b)
    assert d["point"] == pytest.approx(1.0 - 0.5 * (0.5 + 0.5))
    assert d["ci95"][0] <= d["point"] <= d["ci95"][1]
    mc = X.mcnemar(y, a, b)
    assert (mc["a_right_b_wrong"], mc["b_right_a_wrong"]) == (3, 0)
    assert mc["p_value"] == 0.25
    assert X.mcnemar(y, a, a)["p_value"] == 1.0


def test_W5_E05_changed_data_is_refused(tmp_path):
    manifest = json.loads((ROOT / "data/frozen_test/MANIFEST.json").read_text())
    for part in ("train", "test"):
        f = tmp_path / manifest[part]["file"]
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text("id,label\nX,1\n")
    with pytest.raises(SystemExit, match="does not match MANIFEST"):
        X.check_hashes(manifest, tmp_path)


def test_W5_E06_uncommitted_plan_is_refused(tmp_path):
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    plan = tmp_path / "plan.md"
    plan.write_text("hypothesis")
    assert not X.preregistered(plan, tmp_path)           # not tracked
    subprocess.run(["git", "add", "plan.md"], cwd=tmp_path, check=True)
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "p"],
                   cwd=tmp_path, check=True)
    assert X.preregistered(plan, tmp_path)               # committed
    plan.write_text("changed after commit")
    assert not X.preregistered(plan, tmp_path)           # edited afterwards


@pytest.mark.skipif(not X.LOCK.exists(), reason="the one real run has not happened yet")
def test_W5_E07_saved_run_matches_the_frozen_test_set_and_cannot_rerun():
    manifest = json.loads((ROOT / "data/frozen_test/MANIFEST.json").read_text())
    lock = json.loads(X.LOCK.read_text())
    assert lock["test_sha256"] == manifest["test"]["sha256"]
    preds = read(X.OUT / "test_predictions.csv")
    test_ids = [r["id"] for r in read(ROOT / manifest["test"]["file"])]
    assert [p["id"] for p in preds] == test_ids
    report = json.loads((X.OUT / "comparison.json").read_text())
    assert report["config"]["data"]["test_sha256"] == manifest["test"]["sha256"]
    for name, r in report["models"].items():
        correct = sum(int(p[f"{name}_pred"]) == int(p["label"]) for p in preds)
        assert correct == r["correct"]
    with pytest.raises(SystemExit, match="already opened"):
        X.main()
