#!/usr/bin/env python3
"""Week 6: the final KPI table, read from the result files that earlier scripts wrote.

Nothing is re-trained and the frozen test set is NOT re-opened: the test-set
column is copied from results/experiment/comparison.json (the one Week 5 run).
The only thing measured here is robustness: a fixed list of invalid inputs is
sent to the CLI and every crash (a Python traceback, or an exit code other than
the documented 1 = file problem / 2 = invalid input) is counted.

Targets T1-T7 are the ones committed before any model was trained
(docs/weekly/week4/TARGETS.md). K1 is the Week 1 canvas KPI.

Usage:  python scripts/final_kpis.py   ->  results/final/kpi_results.csv / .json
"""
import csv
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/final"
CV = ROOT / "results/metrics_cv.json"
TEST = ROOT / "results/experiment/comparison.json"
OPS = ROOT / "results/operational.json"

CAFE = ["--category", "cafe", "--city", "Tetovo", "--photos", "11-50", "--hours", "yes"]
# (what it tries, CLI arguments). Files are created in a temporary folder first.
INVALID_INPUTS = [
    ("rating out of range", ["score", *CAFE, "--rating", "9", "--reviews", "10", "--website", "none"]),
    ("negative review count", ["score", *CAFE, "--rating", "4.5", "--reviews", "-3", "--website", "none"]),
    ("text instead of a number", ["score", *CAFE, "--rating", "good", "--reviews", "many", "--website", "none"]),
    ("unknown category", ["score", "--category", "spaceship", "--city", "Tetovo", "--rating", "4",
                          "--reviews", "5", "--photos", "0", "--hours", "yes", "--website", "none"]),
    ("unknown photo band", ["score", "--category", "cafe", "--city", "Tetovo", "--rating", "4", "--reviews",
                            "5", "--photos", "lots", "--hours", "yes", "--website", "none"]),
    ("rating with 0 reviews", ["score", *CAFE, "--rating", "4.5", "--reviews", "0", "--website", "none"]),
    ("pagespeed out of range", ["score", *CAFE, "--rating", "4.5", "--reviews", "10", "--website", "yes",
                                "--pagespeed", "250"]),
    ("missing required option", ["score", "--category", "cafe"]),
    ("file does not exist", ["batch", "{tmp}/nothere.csv"]),
    ("empty file", ["batch", "{tmp}/empty.csv"]),
    ("not a text file", ["batch", "{tmp}/binary.csv"]),
    ("CSV missing required columns", ["batch", "{tmp}/columns.csv"]),
]


def crash_probe() -> list[dict]:
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "empty.csv").write_text("")
        (t / "binary.csv").write_bytes(b"\xff\xfe\x00garbage")
        (t / "columns.csv").write_text("id,city\nX1,Tetovo\n")
        for what, args in INVALID_INPUTS:
            args = [a.replace("{tmp}", tmp) for a in args]
            if args[0] == "batch":
                args += ["--out", str(t / "out.csv")]
            p = subprocess.run([sys.executable, str(ROOT / "src/cli.py"), *args], capture_output=True,
                               text=True, cwd=ROOT)
            crashed = "Traceback" in p.stdout + p.stderr or p.returncode not in (1, 2)
            # the temporary folder name changes every run; hide it so the saved file only changes when results do
            message = (p.stderr or p.stdout).replace(tmp, "<tmp>").strip().splitlines()
            rows.append({"input": what, "exit_code": p.returncode, "crashed": crashed,
                         "message": " | ".join(message[:3])[:160]})
    return rows


def main() -> None:
    cv = json.loads(CV.read_text())["models"]
    test = json.loads(TEST.read_text())
    tm = {m: test["models"][m]["metrics"] for m in test["models"]}
    ops = json.loads(OPS.read_text())
    probe = crash_probe()
    crashes = sum(r["crashed"] for r in probe)
    # synthetic has 41 rows of which 1 is the planted duplicate: every VALID row should be scored
    valid_scored = (ops["pilot_all"]["scored"] + ops["synthetic"]["scored"] + ops["demo"]["scored"])
    valid_total = (ops["pilot_all"]["rows"] + ops["synthetic"]["rows"] - 1 + ops["demo"]["rows"] - 1)

    def lr(metric, where):
        return cv["logreg"]["mean"][metric] if where == "cv" else tm["logreg"][metric]

    def base(metric, where):
        return cv["baseline"]["mean"][metric] if where == "cv" else tm["baseline"][metric]

    def both(fn):
        return fn("cv"), fn("test")

    kpis = [
        ("T1", "Logistic regression balanced accuracy ≥ 0.70", *both(lambda w: lr("balanced_accuracy", w)),
         lambda v: v >= 0.70),
        ("T2", "LR balanced accuracy higher than the rule baseline",
         *both(lambda w: f"{lr('balanced_accuracy', w):.2f} vs {base('balanced_accuracy', w):.2f}"),
         lambda v: float(v.split(" vs ")[0]) > float(v.split(" vs ")[1])),
        ("T3", "LR ROC-AUC ≥ 0.75 and higher than the baseline's",
         *both(lambda w: f"{lr('roc_auc', w):.2f} vs {base('roc_auc', w):.2f}"),
         lambda v: float(v.split(" vs ")[0]) >= 0.75 and float(v.split(" vs ")[0]) > float(v.split(" vs ")[1])),
        ("T4", "LR precision@5 ≥ 0.80", *both(lambda w: lr("precision_at_5", w)), lambda v: v >= 0.80),
        ("T5", "LR precision higher than the Dummy's",
         *both(lambda w: f"{lr('precision', w):.2f} vs "
                         f"{(cv['dummy']['mean']['precision'] if w == 'cv' else tm['dummy']['precision']):.2f}"),
         lambda v: float(v.split(" vs ")[0]) > float(v.split(" vs ")[1])),
        ("K1", "LR F1 higher than the baseline's (Week 1 canvas KPI)",
         *both(lambda w: f"{lr('f1', w):.2f} vs {base('f1', w):.2f}"),
         lambda v: float(v.split(" vs ")[0]) > float(v.split(" vs ")[1])),
    ]
    rows = []
    for kid, name, cv_v, test_v, ok in kpis:
        rows.append({"id": kid, "kpi": name,
                     "cv_week4": cv_v if isinstance(cv_v, str) else f"{cv_v:.2f}",
                     "test_week5": test_v if isinstance(test_v, str) else f"{test_v:.2f}",
                     "met_cv": "yes" if ok(cv_v) else "no", "met_test": "yes" if ok(test_v) else "no",
                     "source": "results/metrics_cv.json; results/experiment/comparison.json"})
    ms = max(ops[k]["ms_median"] for k in ("pilot_all", "synthetic", "demo"))
    rows.append({"id": "T6", "kpi": "Median response time < 100 ms per lead, including the model",
                 "cv_week4": "", "test_week5": "", "measured": f"{ms:.2f} ms (worst median of 3 runs)",
                 "met": "yes" if ms < 100 else "no", "source": "results/operational.json"})
    rows.append({"id": "T7a", "kpi": "100% of valid rows scored", "cv_week4": "", "test_week5": "",
                 "measured": f"{valid_scored}/{valid_total}", "met": "yes" if valid_scored == valid_total else "no",
                 "source": "results/operational.json (pilot 70, synthetic 40 valid, demo 5 valid)"})
    rows.append({"id": "T7b", "kpi": "0 crashes on invalid input", "cv_week4": "", "test_week5": "",
                 "measured": f"{crashes} crashes in {len(probe)} invalid inputs",
                 "met": "yes" if crashes == 0 else "no", "source": "results/final/invalid_input_probe.csv"})
    for r in rows:
        r.setdefault("measured", "")
        r.setdefault("met", f"CV {r.pop('met_cv')}, test {r.pop('met_test')}" if "met_cv" in r else "")
        r.pop("met_cv", None)
        r.pop("met_test", None)

    OUT.mkdir(parents=True, exist_ok=True)
    fields = ["id", "kpi", "cv_week4", "test_week5", "measured", "met", "source"]
    with (OUT / "kpi_results.csv").open("w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fields, lineterminator="\n")
        w.writeheader()
        w.writerows({k: r.get(k, "") for k in fields} for r in rows)
    with (OUT / "invalid_input_probe.csv").open("w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, ["input", "exit_code", "crashed", "message"], lineterminator="\n")
        w.writeheader()
        w.writerows(probe)
    (OUT / "kpi_results.json").write_text(json.dumps({"kpis": rows, "invalid_input_probe": probe,
                                                       "verdict_week5": test["verdict"]}, indent=2,
                                                      ensure_ascii=False) + "\n")
    width = max(len(r["kpi"]) for r in rows)
    print(f"{'':4} {'KPI':{width}}  {'CV (W4)':>12}  {'test (W5)':>12}  result")
    for r in rows:
        print(f"{r['id']:4} {r['kpi']:{width}}  {r['cv_week4'] or '':>12}  {r['test_week5'] or r['measured']:>12}  "
              f"{r['met']}")
    print(f"-> {OUT.relative_to(ROOT)}/kpi_results.csv, invalid_input_probe.csv")


if __name__ == "__main__":
    main()
