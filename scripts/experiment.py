#!/usr/bin/env python3
"""Week 5 controlled experiment: every method, trained on the training set, scored ONCE
on the frozen test set, with the same metrics and fixed thresholds.

    python scripts/experiment.py            # the one real run
    python scripts/experiment.py --redraw   # redraw the charts from the saved results only

The plan (question, hypothesis, decision rule) is in docs/weekly/week5/HYPOTHESIS.md and
must be committed before this runs. Safety checks before the test set is read:
  1. results/experiment/RUN_ONCE.json must not exist (the test set is opened once, D017/D021)
  2. train and test files must match the sha256 in data/frozen_test/MANIFEST.json
  3. HYPOTHESIS.md must be committed in Git and unchanged

Writes to results/experiment/:
    test_predictions.csv    raw results: every test business, every method's score and prediction
    comparison.csv / .json  the comparison table (+ bootstrap 95% intervals, confusion matrices)
    comparison_table.xlsx   the same table for the submission
    error_cases_test.csv    businesses the baseline or logistic regression got wrong, with reasons
    verdict.json            the decision rule from HYPOTHESIS.md, applied by code
    run_config.json         exactly what was run (data hashes, models, seed, thresholds)
    fig_test_*.png          charts for the report and slides
    RUN_ONCE.json           the lock that stops a second run
and appends one line to results/model_log.jsonl.
"""
import csv
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from scipy.stats import binomtest  # noqa: E402
from sklearn.base import clone  # noqa: E402
from sklearn.metrics import balanced_accuracy_score, confusion_matrix  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
import model as M  # noqa: E402
from features import FEATURE_NAMES  # noqa: E402
from outreach_scoring import calculate_business_strength, calculate_digital_need  # noqa: E402
from evaluate import (COLOR, GRID, INK, MUTED, NICE, ORDER, _style, load_rows,  # noqa: E402
                      metrics, sha256)

MANIFEST = ROOT / "data/frozen_test/MANIFEST.json"
PLAN = ROOT / "docs/weekly/week5/HYPOTHESIS.md"
OUT = ROOT / "results/experiment"
LOCK = OUT / "RUN_ONCE.json"
MODEL_LOG = ROOT / "results/model_log.jsonl"
N_BOOT = 2000
SHOWN = [("balanced_accuracy", "Balanced acc."), ("precision", "Precision"), ("recall", "Recall"),
         ("f1", "F1"), ("accuracy", "Accuracy"), ("roc_auc", "ROC-AUC"), ("precision_at_5", "P@5")]


# ---------- safety checks ----------

def check_hashes(manifest: dict, root: Path = ROOT) -> tuple[Path, Path]:
    train, test = root / manifest["train"]["file"], root / manifest["test"]["file"]
    for part, path in (("train", train), ("test", test)):
        if sha256(path) != manifest[part]["sha256"]:
            raise SystemExit(f"{path.name} does not match MANIFEST.json: the {part} data changed")
    return train, test


def preregistered(path: Path, root: Path = ROOT) -> bool:
    """True only if the plan is tracked by Git and has no uncommitted changes."""
    rel = str(path.relative_to(root))
    tracked = subprocess.run(["git", "ls-files", "--error-unmatch", rel], cwd=root,
                             capture_output=True).returncode == 0
    clean = subprocess.run(["git", "diff", "--quiet", "HEAD", "--", rel], cwd=root,
                           capture_output=True).returncode == 0
    return tracked and clean


def plan_commit(path: Path, root: Path = ROOT) -> str:
    rel = str(path.relative_to(root))
    return subprocess.run(["git", "log", "-1", "--format=%h %cI", "--", rel], cwd=root,
                          capture_output=True, text=True).stdout.strip()


# ---------- the experiment itself (pure: rows in, results out) ----------

def run(train_rows: list[dict], test_rows: list[dict]) -> dict:
    """Train every method on train_rows, score test_rows once, compute the same metrics."""
    y = np.array([int(r["label"]) for r in test_rows])
    fitted = {name: M.fit(clone(t) if name != "baseline" else t, train_rows)
              for name, t in M.make_models().items()}
    scores = {n: np.asarray(M.probability(fitted[n], test_rows), dtype=float) for n in ORDER}
    preds = {n: np.asarray(M.predict(fitted[n], test_rows), dtype=int) for n in ORDER}
    results = {}
    for n in ORDER:
        results[n] = {
            "metrics": {k: round(float(v), 3) for k, v in metrics(y, preds[n], scores[n]).items()},
            "confusion_matrix": confusion_matrix(y, preds[n], labels=[0, 1]).tolist(),
            "balanced_accuracy_ci95": bootstrap_ci(y, preds[n]),
            "correct": int((preds[n] == y).sum()),
        }
    return {"y": y, "scores": scores, "preds": preds, "fitted": fitted, "results": results,
            "difference_logreg_minus_baseline": paired_difference(y, preds["logreg"], preds["baseline"]),
            "mcnemar_logreg_vs_baseline": mcnemar(y, preds["logreg"], preds["baseline"])}


def _resamples(n: int, y: np.ndarray):
    rng = np.random.default_rng(M.SEED)
    for _ in range(N_BOOT):
        idx = rng.integers(0, n, n)
        if len(set(y[idx])) == 2:          # balanced accuracy needs both classes
            yield idx


def bootstrap_ci(y, pred) -> list[float]:
    vals = [balanced_accuracy_score(y[i], pred[i]) for i in _resamples(len(y), y)]
    return [round(float(np.percentile(vals, 2.5)), 3), round(float(np.percentile(vals, 97.5)), 3)]


def paired_difference(y, pred_a, pred_b) -> dict:
    """Balanced accuracy of a minus b, with a bootstrap 95% interval that resamples
    the SAME businesses for both methods (a paired comparison)."""
    diffs = [balanced_accuracy_score(y[i], pred_a[i]) - balanced_accuracy_score(y[i], pred_b[i])
             for i in _resamples(len(y), y)]
    point = balanced_accuracy_score(y, pred_a) - balanced_accuracy_score(y, pred_b)
    return {"point": round(float(point), 3),
            "ci95": [round(float(np.percentile(diffs, 2.5)), 3),
                     round(float(np.percentile(diffs, 97.5)), 3)]}


def mcnemar(y, pred_a, pred_b) -> dict:
    """Businesses one method gets right and the other wrong; exact two-sided test."""
    a_only = int(((pred_a == y) & (pred_b != y)).sum())
    b_only = int(((pred_b == y) & (pred_a != y)).sum())
    n = a_only + b_only
    p = 1.0 if n == 0 else float(binomtest(a_only, n, 0.5).pvalue)
    return {"a_right_b_wrong": a_only, "b_right_a_wrong": b_only, "p_value": round(p, 3)}


def verdict(lr: dict, base: dict, diff: dict) -> dict:
    """The decision rule from HYPOTHESIS.md, word for word."""
    higher = lr["balanced_accuracy"] > base["balanced_accuracy"]
    p5_ok = lr["precision_at_5"] >= base["precision_at_5"]
    above_zero = diff["ci95"][0] > 0
    if higher and p5_ok and above_zero:
        code, text = "value", "Measurable value: the AI beats the baseline and the gap is outside the noise."
    elif higher and p5_ok:
        code, text = "inconclusive", ("Promising but not proven: the AI scores higher, but the 95% interval "
                                      "of the difference includes 0.")
    else:
        code, text = "no_value", "No measurable value: the AI is not better than the baseline on the test set."
    return {"decision": code, "text": text, "checks": {
        "balanced_accuracy_higher": higher, "precision_at_5_not_lower": p5_ok,
        "difference_ci_above_zero": above_zero}}


# ---------- writing ----------

def baseline_reasons(row: dict) -> str:
    _, strength = calculate_business_strength(row)
    _, need = calculate_digital_need(row)
    return "; ".join(list(strength) + list(need))


def write_outputs(train_rows, test_rows, res, verdict_, out: Path, plan_ref: str) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    y, scores, preds, fitted = res["y"], res["scores"], res["preds"], res["fitted"]
    base = M.RuleBaseline()

    fields = ["id", "city", "category", "has_website", "is_chain", "label", "baseline_score",
              "baseline_pred", "logreg_prob", "logreg_pred", "tree_prob", "tree_pred", "dummy_pred"]
    table = [{"id": r["id"], "city": r["city"], "category": r["category"],
              "has_website": r["has_website"], "is_chain": r["is_chain"], "label": int(y[i]),
              "baseline_score": base.score(r), "baseline_pred": int(preds["baseline"][i]),
              "logreg_prob": round(float(scores["logreg"][i]), 3), "logreg_pred": int(preds["logreg"][i]),
              "tree_prob": round(float(scores["tree"][i]), 3), "tree_pred": int(preds["tree"][i]),
              "dummy_pred": int(preds["dummy"][i])} for i, r in enumerate(test_rows)]
    _csv(out / "test_predictions.csv", fields, table)

    errors = []
    for t, r in zip(table, test_rows):
        wrong = [m for m in ("baseline", "logreg", "tree") if t[f"{m}_pred"] != t["label"]]
        if "baseline" in wrong or "logreg" in wrong:
            errors.append({**t, "wrong": "+".join(wrong), "label_notes": r.get("label_notes", ""),
                           "logreg_explanation": "; ".join(M.explain(fitted["logreg"], r)),
                           "baseline_reasons": baseline_reasons(r)})
    _csv(out / "error_cases_test.csv",
         fields + ["wrong", "label_notes", "logreg_explanation", "baseline_reasons"], errors)

    results = res["results"]
    keys = [k for k, _ in SHOWN]
    rows = []
    for n in ORDER:
        cm = results[n]["confusion_matrix"]
        rows.append({"model": n, **{k: results[n]["metrics"][k] for k in keys},
                     "balanced_accuracy_ci95": results[n]["balanced_accuracy_ci95"],
                     "correct_of_13": results[n]["correct"],
                     "false_alarms": cm[0][1], "missed_leads": cm[1][0]})
    _csv(out / "comparison.csv", list(rows[0]), rows)
    _xlsx(out / "comparison_table.xlsx", rows, res, verdict_)

    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    manifest = json.loads(MANIFEST.read_text())
    config = {
        "timestamp": stamp, "stage": "week5-frozen-test-v1", "plan": plan_ref,
        "data": {"train_file": manifest["train"]["file"], "train_sha256": manifest["train"]["sha256"],
                 "train_rows": len(train_rows), "test_file": manifest["test"]["file"],
                 "test_sha256": manifest["test"]["sha256"], "test_rows": len(test_rows),
                 "test_label_1": int(y.sum()), "test_label_0": int(len(y) - y.sum())},
        "seed": M.SEED, "bootstrap_resamples": N_BOOT, "features": FEATURE_NAMES,
        "models": {n: (repr(t) if n != "baseline" else
                       f"baseline-v1, good if opportunity >= {M.BASELINE_THRESHOLD}")
                   for n, t in M.make_models().items()},
        "thresholds": {"ml": 0.5, "baseline": M.BASELINE_THRESHOLD},
    }
    report = {"config": config, "models": results,
              "difference_logreg_minus_baseline": res["difference_logreg_minus_baseline"],
              "mcnemar_logreg_vs_baseline": res["mcnemar_logreg_vs_baseline"], "verdict": verdict_}
    (out / "comparison.json").write_text(json.dumps(report, indent=2) + "\n")
    (out / "verdict.json").write_text(json.dumps(verdict_, indent=2) + "\n")
    (out / "run_config.json").write_text(json.dumps(config, indent=2) + "\n")

    fig_comparison(results, out / "fig_test_comparison.png", len(test_rows))
    fig_confusion(results, out / "fig_test_confusion.png")
    fig_scores(table, out / "fig_test_scores.png")
    return config


def _csv(path, fields, rows):
    with path.open("w", newline="", encoding="utf-8") as handle:
        w = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def _xlsx(path, rows, res, verdict_):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    wb = Workbook()
    ws = wb.active
    ws.title = "Comparison (test set)"
    head = ["Method"] + [label for _, label in SHOWN] + ["Bal. acc. 95% CI", "Correct (of 13)",
                                                          "False alarms", "Missed leads"]
    ws.append(head)
    for r in rows:
        ws.append([NICE[r["model"]]] + [r[k] for k, _ in SHOWN] +
                  [f"{r['balanced_accuracy_ci95'][0]:.2f}–{r['balanced_accuracy_ci95'][1]:.2f}",
                   r["correct_of_13"], r["false_alarms"], r["missed_leads"]])
    d = res["difference_logreg_minus_baseline"]
    mc = res["mcnemar_logreg_vs_baseline"]
    ws.append([])
    ws.append(["Difference LR − baseline (balanced acc.)", d["point"],
               f"95% CI {d['ci95'][0]:.2f} to {d['ci95'][1]:.2f}"])
    ws.append(["Businesses only LR got right / only baseline got right",
               f"{mc['a_right_b_wrong']} / {mc['b_right_a_wrong']}", f"McNemar exact p = {mc['p_value']}"])
    ws.append(["Decision (rule in HYPOTHESIS.md)", verdict_["text"]])
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="14324A")
        c.alignment = Alignment(wrap_text=True, vertical="center")
    ws.column_dimensions["A"].width = 44
    for col in "BCDEFGHIJKL":
        ws.column_dimensions[col].width = 13
    wb.save(path)


# ---------- charts ----------

def fig_comparison(results, path, n):
    shown = [("balanced_accuracy", "Balanced accuracy"), ("precision", "Precision (good lead)"),
             ("roc_auc", "ROC-AUC"), ("precision_at_5", "Precision@5")]
    fig, axes = plt.subplots(1, 4, figsize=(13, 3.6), sharey=True)
    for ax, (key, title) in zip(axes, shown):
        for i, name in enumerate(ORDER):
            v = results[name]["metrics"][key]
            kw = {}
            if key == "balanced_accuracy":
                lo, hi = results[name]["balanced_accuracy_ci95"]
                kw = {"xerr": [[v - lo], [hi - v]], "error_kw": {"ecolor": INK, "elinewidth": 1, "capsize": 3}}
            ax.barh(i, v, height=0.6, color=COLOR[name], **kw)
            x = (results[name]["balanced_accuracy_ci95"][1] if key == "balanced_accuracy" else v) + 0.04
            ax.text(x, i, f"{v:.2f}", va="center", fontsize=9, color=INK)
        ax.set_xlim(0, 1.3)
        ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0])
        ax.set_title(title, fontsize=10, color=INK, loc="left")
        ax.axvline(0.5, color=GRID, lw=1, zorder=0)
        ax.grid(axis="x", color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        _style(ax)
    axes[0].set_yticks(range(len(ORDER)), [NICE[m] for m in ORDER])
    axes[0].invert_yaxis()
    fig.suptitle(f"Frozen test set, {n} businesses never seen in training; balanced accuracy line = "
                 "bootstrap 95% interval", fontsize=10, color=MUTED, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def fig_confusion(results, path):
    fig, axes = plt.subplots(1, 4, figsize=(13, 3.4))
    for ax, name in zip(axes, ORDER):
        cm = np.array(results[name]["confusion_matrix"])
        ax.imshow(cm, cmap="Blues", vmin=0, vmax=cm.sum())
        for (i, j), v in np.ndenumerate(cm):
            ax.text(j, i, str(v), ha="center", va="center", fontsize=13,
                    color="white" if v > cm.sum() / 2 else INK)
        ax.set_xticks([0, 1], ["not", "good"])
        ax.set_yticks([0, 1], ["not", "good"])
        ax.set_xlabel("predicted")
        ax.set_ylabel("my label")
        ax.set_title(NICE[name], fontsize=10, color=INK, loc="left")
        _style(ax)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def fig_scores(table, path):
    """Every test business: rule score (x) vs model probability (y), coloured by my label."""
    fig, ax = plt.subplots(figsize=(7.2, 4.8))
    ax.axvline(M.BASELINE_THRESHOLD, color=COLOR["baseline"], lw=1, ls="--")
    ax.axhline(0.5, color=COLOR["logreg"], lw=1, ls="--")
    for label, colour, name in [(1, "#1f1f1f", "good lead (my label)"), (0, "#d64545", "not a lead (my label)")]:
        pts = [t for t in table if t["label"] == label]
        ax.scatter([t["baseline_score"] for t in pts], [t["logreg_prob"] for t in pts], s=60,
                   color=colour, edgecolor="white", linewidth=1.5, zorder=3, label=name,
                   marker="o" if label else "X")
        for t in pts:
            if t["baseline_score"] < 90:          # the cluster at the top right is labelled once below
                ax.annotate(t["id"], (t["baseline_score"], t["logreg_prob"]), xytext=(5, 4),
                            textcoords="offset points", fontsize=8, color=MUTED)
    cluster = sorted(t["id"] for t in table if t["baseline_score"] >= 90)
    if cluster:
        ax.text(99, 0.72, f"{len(cluster)} businesses without a website:\n" + ", ".join(cluster[:4]) + ",\n"
                + ", ".join(cluster[4:]), fontsize=7.5, color=MUTED, ha="right", va="top")
    ax.text(M.BASELINE_THRESHOLD + 0.5, 0.3, "rules: good →", fontsize=8, color=COLOR["baseline"])
    ax.text(31, 0.52, "model: good ↑", fontsize=8, color=COLOR["logreg"])
    ax.set_xlim(30, 100)
    ax.set_ylim(-0.03, 1.05)
    ax.set_xlabel("rule baseline opportunity score")
    ax.set_ylabel("logistic regression P(good lead)")
    ax.set_title("Each test business: rules vs model", fontsize=10, color=INK, loc="left")
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    ax.grid(color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    _style(ax)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


# ---------- main ----------

def redraw() -> None:
    """Redraw the charts from the SAVED results only (no training, the test file is not read)."""
    report = json.loads((OUT / "comparison.json").read_text())
    table = [{**r, "label": int(r["label"]), "baseline_score": int(r["baseline_score"]),
              "logreg_prob": float(r["logreg_prob"])} for r in csv.DictReader((OUT / "test_predictions.csv").open())]
    fig_comparison(report["models"], OUT / "fig_test_comparison.png", len(table))
    fig_confusion(report["models"], OUT / "fig_test_confusion.png")
    fig_scores(table, OUT / "fig_test_scores.png")
    print("charts redrawn from results/experiment/ (test set not re-opened)")


def main() -> None:
    if "--redraw" in sys.argv:
        return redraw()
    if LOCK.exists():
        raise SystemExit(f"Refused: the frozen test set was already opened ({LOCK.relative_to(ROOT)}). "
                         "It is opened once (D017, D021); use the saved results.")
    manifest = json.loads(MANIFEST.read_text())
    train_path, test_path = check_hashes(manifest)
    if not preregistered(PLAN):
        raise SystemExit(f"Refused: commit {PLAN.relative_to(ROOT)} before opening the test set.")
    plan_ref = f"{PLAN.relative_to(ROOT)} @ {plan_commit(PLAN)}"

    train_rows, test_rows = load_rows(train_path), load_rows(test_path)
    res = run(train_rows, test_rows)
    r = res["results"]
    verdict_ = verdict(r["logreg"]["metrics"], r["baseline"]["metrics"],
                       res["difference_logreg_minus_baseline"])
    config = write_outputs(train_rows, test_rows, res, verdict_, OUT, plan_ref)
    LOCK.write_text(json.dumps({"opened": config["timestamp"], "test_sha256": manifest["test"]["sha256"],
                                "plan": plan_ref}, indent=2) + "\n")
    with MODEL_LOG.open("a") as handle:
        handle.write(json.dumps({"timestamp": config["timestamp"], "stage": config["stage"],
                                 "data_sha256": {"train": config["data"]["train_sha256"],
                                                 "test": config["data"]["test_sha256"]},
                                 "seed": M.SEED, "models": config["models"],
                                 "metrics_test": {n: r[n]["metrics"] for n in ORDER},
                                 "verdict": verdict_["decision"]}) + "\n")

    y = res["y"]
    print(f"Frozen test set opened once: {len(y)} businesses ({int(y.sum())} good, "
          f"{int(len(y) - y.sum())} not); models trained on {len(train_rows)} training leads.")
    print(f"{'model':10}" + "".join(f"{label:>14}" for _, label in SHOWN) + f"{'correct':>9}")
    for n in ORDER:
        m = r[n]["metrics"]
        print(f"{n:10}" + "".join(f"{m[k]:>14.2f}" for k, _ in SHOWN) + f"{r[n]['correct']:>6}/{len(y)}")
    d, mc = res["difference_logreg_minus_baseline"], res["mcnemar_logreg_vs_baseline"]
    print(f"LR - baseline balanced accuracy: {d['point']:+.2f} (95% CI {d['ci95'][0]:+.2f} to {d['ci95'][1]:+.2f}); "
          f"only LR right {mc['a_right_b_wrong']}, only baseline right {mc['b_right_a_wrong']} (p = {mc['p_value']})")
    print(f"Decision: {verdict_['text']}")
    print("-> results/experiment/ (test_predictions, comparison, error_cases_test, verdict, fig_test_*)")


if __name__ == "__main__":
    main()
