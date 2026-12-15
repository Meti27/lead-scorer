"""Week 6 final verification: one regression test per defect found in the clean-clone
retest (docs/weekly/week6/DEFECTS.md), plus end-to-end checks of the README commands
and of the final KPI table."""
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

import cli
import model as model_module
from pipeline import score_lead
from validate import row_errors

ROOT = Path(__file__).resolve().parents[1]
PY = sys.executable
CAFE = {"category": "cafe", "city": "Tetovo", "rating": "4.7", "review_count": "38",
        "photo_count_band": "11-50", "has_hours": "1", "has_website": "0", "social_only": "0",
        "is_chain": "0"}


def _cli(*args):
    return subprocess.run([PY, str(ROOT / "src/cli.py"), *args], capture_output=True, text=True, cwd=ROOT)


def test_W6_F01_unknown_review_recency_is_flagged_for_the_model():
    """DF-01: unknown recency was explained as 'no' and silently flipped the model's verdict."""
    logreg = model_module.load("logreg")
    unknown = score_lead(dict(CAFE), model=logreg, model_name="logreg")
    known = score_lead({**CAFE, "months_since_last_review": "1"}, model=logreg, model_name="logreg")
    assert any("review recency unknown is counted as 'no recent review'" in w for w in unknown["warnings"])
    assert not any(w.startswith("ML model:") for w in known["warnings"])
    assert not any("a review in the last 3 months: no" in r for r in unknown["model"]["why"])
    assert any("unknown (counted as no)" in r for r in unknown["model"]["why"])
    # the model itself is unchanged (the Week 5 model): same probabilities as before the fix
    assert unknown["model"]["probability_good_lead"] < 0.5 < known["model"]["probability_good_lead"]
    # without a model nothing changes for the baseline
    assert not any(w.startswith("ML model:") for w in score_lead(dict(CAFE))["warnings"])


def test_W6_F02_every_imported_package_is_pinned():
    """DF-02: scipy was imported by experiment.py but missing from requirements.txt."""
    pinned = {line.split("==")[0].strip().lower() for line in
              (ROOT / "requirements.txt").read_text().splitlines() if "==" in line}
    pip_name = {"sklearn": "scikit-learn"}
    stdlib = set(sys.stdlib_module_names)
    local = {p.stem for d in ("src", "scripts") for p in (ROOT / d).glob("*.py")}
    imported = set()
    for d in ("src", "scripts"):
        for path in (ROOT / d).glob("*.py"):
            for m in re.finditer(r"^\s*(?:from|import)\s+([A-Za-z_]\w*)", path.read_text(), re.M):
                imported.add(m.group(1))
    third_party = {pip_name.get(n, n).lower() for n in imported - stdlib - local - {"src"}}
    assert third_party, "found no imports at all"
    assert third_party <= pinned, f"not pinned: {sorted(third_party - pinned)}"


def test_W6_F03_committed_pilot_baseline_matches_the_pilot():
    """DF-03: results/baseline_pilot.csv still listed the dropped rows B001-B020."""
    pilot = {r["id"] for r in csv.DictReader((ROOT / "data/raw/pilot.csv").open(encoding="utf-8"))}
    scored = {r["id"] for r in csv.DictReader((ROOT / "results/baseline_pilot.csv").open(encoding="utf-8"))}
    problems = {r["id"] for r in csv.DictReader(
        (ROOT / "results/baseline_pilot_problems.csv").open(encoding="utf-8"))}
    assert scored | problems == pilot
    assert not any(i <= "B020" for i in scored | problems)


def test_W6_F04_csv_missing_required_columns_is_refused(tmp_path, capsys):
    """DF-04: a CSV without the feature columns was 'scored' 0/1 with exit code 0."""
    src = tmp_path / "in.csv"
    src.write_text("id,city\nX1,Tetovo\n")
    out = tmp_path / "out.csv"
    assert cli.run_batch(src, out, quiet=True) == 1
    err = capsys.readouterr().err
    assert "missing required column(s)" in err and "review_count" in err
    assert not out.exists()


def test_W6_F05_rating_with_zero_reviews_is_rejected_and_no_dataset_has_one():
    """DF-05: a star rating with 0 reviews (impossible on Maps) was accepted."""
    assert any("rating given but review_count is 0" in e for e in
               row_errors({**CAFE, "id": "X", "source": "other", "review_count": "0", "rating": "4.5"},
                          require_label=False))
    assert row_errors({**CAFE, "id": "X", "source": "other", "review_count": "0", "rating": ""},
                      require_label=False) == []
    for f in ("data/raw/pilot.csv", "data/train/train_v2.csv", "data/frozen_test/test_v1.csv",
              "data/demo/demo_leads.csv", "data/synthetic/synthetic_leads.csv"):
        rows = list(csv.DictReader((ROOT / f).open(encoding="utf-8")))
        assert not [r["id"] for r in rows if r["review_count"] == "0" and r["rating"].strip()], f


def test_W6_F06_readme_commands_work_end_to_end():
    """The commands a new user copies from the README: score (with and without the model),
    demo, and an invalid input. Exit codes as documented, no traceback anywhere."""
    readme = (ROOT / "README.md").read_text()
    first = re.search(r"python src/cli\.py score (.+?)(?:\n(?!\s+--)|$)", readme, re.S).group(1)
    args = [a for a in first.replace("\\\n", " ").split() if a]
    runs = [_cli("score", *args), _cli("score", *args, "--model", "logreg"), _cli("demo"),
            _cli("score", "--category", "cafe", "--city", "Tetovo", "--rating", "9", "--reviews", "3",
                 "--photos", "0", "--hours", "yes", "--website", "none")]
    assert [r.returncode for r in runs] == [0, 0, 0, 2]
    assert all("Traceback" not in r.stdout + r.stderr for r in runs)
    assert "HIGH priority" in runs[0].stdout
    assert "GOOD LEAD" in runs[1].stdout  # the README example gives the model every input it needs
    assert "Scored 5/6 leads" in runs[2].stdout and "rejected D006" in runs[2].stdout


def test_W6_F07_final_kpis_match_their_source_files():
    """Every number in results/final/kpi_results.csv is read from a results file, not typed in."""
    p = subprocess.run([PY, str(ROOT / "scripts/final_kpis.py")], capture_output=True, text=True, cwd=ROOT)
    assert p.returncode == 0, p.stderr
    kpis = {r["id"]: r for r in csv.DictReader((ROOT / "results/final/kpi_results.csv").open(encoding="utf-8"))}
    cv = json.loads((ROOT / "results/metrics_cv.json").read_text())["models"]
    test = json.loads((ROOT / "results/experiment/comparison.json").read_text())["models"]
    assert kpis["T1"]["cv_week4"] == f"{cv['logreg']['mean']['balanced_accuracy']:.2f}"
    assert kpis["T1"]["test_week5"] == f"{test['logreg']['metrics']['balanced_accuracy']:.2f}"
    assert kpis["T2"]["test_week5"] == (f"{test['logreg']['metrics']['balanced_accuracy']:.2f} vs "
                                        f"{test['baseline']['metrics']['balanced_accuracy']:.2f}")
    assert kpis["T7b"]["measured"].startswith("0 crashes")
    probe = list(csv.DictReader((ROOT / "results/final/invalid_input_probe.csv").open(encoding="utf-8")))
    assert len(probe) >= 10 and all(r["crashed"] == "False" for r in probe)
    assert {r["exit_code"] for r in probe} <= {"1", "2"}
