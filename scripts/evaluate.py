#!/usr/bin/env python3
"""Week 4 evaluation: every model, the same metrics, on the TRAINING set only.

    python scripts/evaluate.py

How: stratified 5-fold cross-validation, repeated 10 times (seed 42). Each business
is predicted by a model that was trained without it ("out-of-fold"). The frozen
test set (data/frozen_test/) is never opened here (decision D017).

Writes to results/:
    metrics_cv.json / metrics_cv.csv    mean +- sd over the 10 repeats, bootstrap CIs
    oof_predictions.csv                 per business: label, each model's score
    error_cases_cv.csv                  businesses the baseline or logreg got wrong
    operational.json                    response time, % scored, error rate
    run_config.json, model_log.jsonl    what was run (seed, data hash, params, time)
    models/logreg.joblib, tree.joblib   final models trained on all training rows (used by the CLI)
    logreg_coefficients.csv
    fig_*.png                           charts for the report
"""
import csv
import hashlib
import json
import statistics
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from sklearn.base import clone  # noqa: E402
from sklearn.metrics import (accuracy_score, balanced_accuracy_score,  # noqa: E402
                             confusion_matrix, f1_score, precision_score, recall_score,
                             roc_auc_score, roc_curve)
from sklearn.model_selection import RepeatedStratifiedKFold  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import model as M  # noqa: E402
from features import FEATURE_NAMES  # noqa: E402
from pipeline import score_lead  # noqa: E402

MANIFEST = ROOT / "data/frozen_test/MANIFEST.json"
# The current training file is whatever MANIFEST.json says (v1, v2, ...; see extend_train.py).
TRAIN = ROOT / json.loads(MANIFEST.read_text())["train"]["file"]
RESULTS = ROOT / "results"
N_SPLITS, N_REPEATS, N_BOOT = 5, 10, 2000
N_ROWS = 0  # set in main() from the training file
ORDER = ["dummy", "baseline", "logreg", "tree"]
NICE = {"dummy": "Dummy (always 'good')", "baseline": "Rule baseline (v1)",
        "logreg": "Logistic regression", "tree": "Decision tree (depth 3)"}
# Categorical slots 1-3 in fixed order (dataviz reference palette); dummy = neutral gray.
COLOR = {"baseline": "#257de0", "logreg": "#f47230", "tree": "#00b894", "dummy": "#9c9c9c"}
INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"


def load_rows(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def precision_at_k(y, scores, k):
    """Share of real good leads among the k highest-scored. If every score is the
    same (Dummy) the top k is arbitrary, so the expected value (the base rate) is used."""
    if np.ptp(scores) == 0:
        return float(np.mean(y))
    top = np.argsort(-np.asarray(scores), kind="stable")[:k]
    return float(np.mean(np.asarray(y)[top]))


def metrics(y, pred, scores) -> dict:
    return {
        "accuracy": accuracy_score(y, pred),
        "balanced_accuracy": balanced_accuracy_score(y, pred),
        "precision": precision_score(y, pred, zero_division=0),
        "recall": recall_score(y, pred, zero_division=0),
        "f1": f1_score(y, pred, zero_division=0),
        "roc_auc": roc_auc_score(y, scores),
        "precision_at_5": precision_at_k(y, scores, 5),
        "precision_at_10": precision_at_k(y, scores, 10),
    }


def cross_validate(rows: list[dict]):
    """Return per-repeat metrics and the out-of-fold scores averaged over repeats."""
    y = np.array([int(r["label"]) for r in rows])
    cv = RepeatedStratifiedKFold(n_splits=N_SPLITS, n_repeats=N_REPEATS, random_state=M.SEED)
    models = M.make_models()
    per_repeat = {name: [] for name in models}
    score_sum = {name: np.zeros(len(rows)) for name in models}
    pred_sum = {name: np.zeros(len(rows)) for name in models}
    splits = list(cv.split(np.zeros(len(rows)), y))
    for rep in range(N_REPEATS):
        oof_score = {name: np.zeros(len(rows)) for name in models}
        oof_pred = {name: np.zeros(len(rows), dtype=int) for name in models}
        for train_idx, val_idx in splits[rep * N_SPLITS:(rep + 1) * N_SPLITS]:
            fold_train = [rows[i] for i in train_idx]
            fold_val = [rows[i] for i in val_idx]
            for name, template in models.items():
                fitted = M.fit(clone(template) if name != "baseline" else template, fold_train)
                oof_score[name][val_idx] = M.probability(fitted, fold_val)
                oof_pred[name][val_idx] = M.predict(fitted, fold_val)
        for name in models:
            per_repeat[name].append(metrics(y, oof_pred[name], oof_score[name]))
            score_sum[name] += oof_score[name]
            pred_sum[name] += oof_pred[name]
    mean_score = {n: s / N_REPEATS for n, s in score_sum.items()}
    # A business counts as "predicted good" if it was predicted good in most repeats.
    majority_pred = {n: (p / N_REPEATS >= 0.5).astype(int) for n, p in pred_sum.items()}
    return y, per_repeat, mean_score, majority_pred


def bootstrap_ci(y, pred, metric, seed=M.SEED):
    rng = np.random.default_rng(seed)
    values = []
    for _ in range(N_BOOT):
        idx = rng.integers(0, len(y), len(y))
        if len(set(y[idx])) < 2:
            continue
        values.append(metric(y[idx], pred[idx]))
    return [round(float(np.percentile(values, 2.5)), 3), round(float(np.percentile(values, 97.5)), 3)]


def summarise(y, per_repeat, majority_pred) -> dict:
    out = {}
    for name in ORDER:
        reps = per_repeat[name]
        out[name] = {
            "mean": {k: round(statistics.mean(r[k] for r in reps), 3) for k in reps[0]},
            "sd": {k: round(statistics.pstdev(r[k] for r in reps), 3) for k in reps[0]},
            "confusion_matrix_majority_vote": confusion_matrix(
                y, majority_pred[name], labels=[0, 1]).tolist(),
            "f1_ci95": bootstrap_ci(y, majority_pred[name],
                                    lambda a, b: f1_score(a, b, zero_division=0)),
            "balanced_accuracy_ci95": bootstrap_ci(y, majority_pred[name],
                                                   balanced_accuracy_score),
        }
    return out


def operational(final_logreg) -> dict:
    """Response time and success rate of the full pipeline (with the model) on every
    pilot row (labels ignored) + the synthetic and demo sets."""
    report = {}
    for name, path in {"pilot_all": ROOT / "data/raw/pilot.csv",
                       "synthetic": ROOT / "data/synthetic/synthetic_leads.csv",
                       "demo": ROOT / "data/demo/demo_leads.csv"}.items():
        rows, times, ok, seen = load_rows(path), [], 0, set()
        for row in rows:
            started = time.perf_counter()
            result = score_lead(row, model=final_logreg)
            times.append((time.perf_counter() - started) * 1000)
            ok += result["ok"] and row["id"] not in seen
            seen.add(row["id"])
        report[name] = {"rows": len(rows), "scored": ok, "rejected": len(rows) - ok,
                        "success_rate": round(ok / len(rows), 3),
                        "error_rate": round(1 - ok / len(rows), 3),
                        "ms_median": round(statistics.median(times), 3),
                        "ms_max": round(max(times), 3)}
    return report


# ---------- charts ----------

def _style(ax):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(GRID)
    ax.tick_params(colors=MUTED, labelsize=9)
    ax.yaxis.label.set_color(MUTED)
    ax.xaxis.label.set_color(MUTED)


def fig_metrics(summary, path):
    shown = [("balanced_accuracy", "Balanced accuracy"), ("precision", "Precision (good lead)"),
             ("roc_auc", "ROC-AUC"), ("precision_at_5", "Precision@5")]
    fig, axes = plt.subplots(1, 4, figsize=(13, 3.6), sharey=True)
    for ax, (key, title) in zip(axes, shown):
        for i, name in enumerate(ORDER):
            mean, sd = summary[name]["mean"][key], summary[name]["sd"][key]
            ax.barh(i, mean, height=0.6, color=COLOR[name], xerr=sd,
                    error_kw={"ecolor": INK, "elinewidth": 1, "capsize": 3})
            ax.text(mean + sd + 0.04, i, f"{mean:.2f}", va="center",
                    fontsize=9, color=INK)
        ax.set_xlim(0, 1.3)
        ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0])
        ax.set_title(title, fontsize=10, color=INK, loc="left")
        ax.axvline(0.5, color=GRID, lw=1, zorder=0)
        ax.grid(axis="x", color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        _style(ax)
    axes[0].set_yticks(range(len(ORDER)), [NICE[n] for n in ORDER])
    axes[0].invert_yaxis()
    fig.suptitle(f"Cross-validated on the {N_ROWS} training leads (5-fold x {N_REPEATS}); "
                 "bar = mean, line = +-1 sd", fontsize=10, color=MUTED, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def fig_confusion(summary, path):
    fig, axes = plt.subplots(1, 4, figsize=(13, 3.4))
    for ax, name in zip(axes, ORDER):
        cm = np.array(summary[name]["confusion_matrix_majority_vote"])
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


def fig_roc(y, mean_score, summary, path):
    fig, ax = plt.subplots(figsize=(5.2, 4.6))
    ax.plot([0, 1], [0, 1], color=GRID, lw=1.5, ls="--", label="no skill (0.50)")
    for name in ["baseline", "logreg", "tree"]:
        fpr, tpr, _ = roc_curve(y, mean_score[name])
        ax.plot(fpr, tpr, color=COLOR[name], lw=2,
                label=f"{NICE[name]} ({summary[name]['mean']['roc_auc']:.2f})")
    ax.set_xlabel("false alarm rate (bad leads called good)")
    ax.set_ylabel("hit rate (good leads found)")
    ax.legend(frameon=False, fontsize=8, loc="lower right", labelcolor=INK)
    ax.set_title("ROC, averaged out-of-fold scores", fontsize=10, color=INK, loc="left")
    _style(ax)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def fig_baseline_scores(rows, y, path):
    base = M.RuleBaseline()
    scores = np.array([base.score(r) for r in rows])
    rng = np.random.default_rng(M.SEED)
    fig, ax = plt.subplots(figsize=(6.5, 2.6))
    for label, name in [(0, "not a lead"), (1, "good lead")]:
        s = scores[y == label]
        ax.scatter(s, label + rng.uniform(-0.12, 0.12, len(s)), s=46,
                   color=COLOR["baseline"], edgecolor="white", linewidth=1.5, zorder=3)
    ax.axvline(M.BASELINE_THRESHOLD, color=INK, lw=1, ls="--")
    ax.text(M.BASELINE_THRESHOLD + 0.5, 1.42, "threshold 80 (high)", fontsize=8, color=MUTED)
    ax.set_yticks([0, 1], ["not a lead", "good lead"])
    ax.set_ylim(-0.5, 1.6)
    ax.set_xlabel("baseline opportunity score")
    ax.set_title(f"Rule baseline score vs my label ({N_ROWS} training leads)", fontsize=10,
                 color=INK, loc="left")
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    _style(ax)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def fig_coefficients(coefs, path):
    order = np.argsort(coefs)
    fig, ax = plt.subplots(figsize=(6.5, 4.8))
    colors = [COLOR["logreg"] if c > 0 else COLOR["baseline"] for c in coefs[order]]
    ax.barh(range(len(order)), coefs[order], color=colors, height=0.65)
    ax.set_yticks(range(len(order)), [M.DESCRIBE[FEATURE_NAMES[i]] for i in order])
    ax.axvline(0, color=MUTED, lw=1)
    ax.set_xlabel("weight (standardised): right = more likely a good lead")
    ax.set_title(f"What logistic regression learned (all {N_ROWS} training leads)", fontsize=10,
                 color=INK, loc="left")
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    _style(ax)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


# ---------- main ----------

def main() -> None:
    manifest = json.loads(MANIFEST.read_text())
    if sha256(TRAIN) != manifest["train"]["sha256"]:
        sys.exit(f"{TRAIN.name} does not match MANIFEST.json: the training data changed")
    rows = load_rows(TRAIN)
    global N_ROWS
    N_ROWS = len(rows)
    RESULTS.mkdir(exist_ok=True)

    y, per_repeat, mean_score, majority_pred = cross_validate(rows)
    summary = summarise(y, per_repeat, majority_pred)

    # Final models on all training rows (used by the CLI and for explanations).
    final = {name: M.fit(clone(t) if name != "baseline" else t, rows)
             for name, t in M.make_models().items()}
    M.save(final["logreg"], "logreg")
    M.save(final["tree"], "tree")
    coefs = final["logreg"][-1].coef_[0]
    with (RESULTS / "logreg_coefficients.csv").open("w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["feature", "meaning", "weight_standardised"])
        for i in np.argsort(-np.abs(coefs)):
            writer.writerow([FEATURE_NAMES[i], M.DESCRIBE[FEATURE_NAMES[i]], round(coefs[i], 3)])

    # Per-business out-of-fold results and the error cases.
    base = M.RuleBaseline()
    fields = ["id", "city", "category", "label", "label_notes", "baseline_score",
              "baseline_pred", "logreg_prob", "logreg_pred", "tree_prob", "tree_pred"]
    table = []
    for i, r in enumerate(rows):
        table.append({
            "id": r["id"], "city": r["city"], "category": r["category"], "label": y[i],
            "label_notes": r["label_notes"], "baseline_score": base.score(r),
            "baseline_pred": majority_pred["baseline"][i],
            "logreg_prob": round(mean_score["logreg"][i], 3),
            "logreg_pred": majority_pred["logreg"][i],
            "tree_prob": round(mean_score["tree"][i], 3), "tree_pred": majority_pred["tree"][i]})
    for name, subset in [("oof_predictions.csv", table),
                         ("error_cases_cv.csv", [t for t in table if t["label"] != t["baseline_pred"]
                                                 or t["label"] != t["logreg_pred"]])]:
        with (RESULTS / name).open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields + (
                ["wrong", "logreg_explanation"] if name.startswith("error") else []),
                lineterminator="\n")
            writer.writeheader()
            for t in subset:
                extra = {}
                if name.startswith("error"):
                    wrong = [m for m in ("baseline", "logreg") if t[f"{m}_pred"] != t["label"]]
                    row = next(r for r in rows if r["id"] == t["id"])
                    extra = {"wrong": "+".join(wrong),
                             "logreg_explanation": "; ".join(M.explain(final["logreg"], row))}
                writer.writerow({**t, **extra})

    ops = operational(final["logreg"])
    (RESULTS / "operational.json").write_text(json.dumps(ops, indent=2) + "\n")

    with (RESULTS / "metrics_cv.csv").open("w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        keys = list(summary["logreg"]["mean"])
        writer.writerow(["model"] + keys + ["f1_ci95", "balanced_accuracy_ci95"])
        for name in ORDER:
            s = summary[name]
            writer.writerow([name] + [f"{s['mean'][k]:.3f} ± {s['sd'][k]:.3f}" for k in keys]
                            + [s["f1_ci95"], s["balanced_accuracy_ci95"]])
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    config = {
        "timestamp": stamp, "stage": "week4-cv-train-only",
        "data": {"train_file": str(TRAIN.relative_to(ROOT)), "train_sha256": sha256(TRAIN),
                 "rows": len(rows), "label_1": int(y.sum()), "label_0": int(len(y) - y.sum()),
                 "test_set_opened": False},
        "cv": {"method": "RepeatedStratifiedKFold", "n_splits": N_SPLITS,
               "n_repeats": N_REPEATS, "seed": M.SEED, "bootstrap_resamples": N_BOOT},
        "features": FEATURE_NAMES,
        "models": {n: (repr(t) if n != "baseline" else
                       f"baseline-v1, good if opportunity >= {M.BASELINE_THRESHOLD}")
                   for n, t in M.make_models().items()},
        "thresholds": {"ml": 0.5, "baseline": M.BASELINE_THRESHOLD},
    }
    (RESULTS / "run_config.json").write_text(json.dumps(config, indent=2) + "\n")
    (RESULTS / "metrics_cv.json").write_text(json.dumps(
        {"config": config, "models": summary}, indent=2) + "\n")
    with (RESULTS / "model_log.jsonl").open("a") as handle:
        handle.write(json.dumps({"timestamp": stamp, "stage": config["stage"],
                                 "data_sha256": config["data"]["train_sha256"],
                                 "seed": M.SEED, "models": config["models"],
                                 "metrics_mean": {n: summary[n]["mean"] for n in ORDER}}) + "\n")

    fig_metrics(summary, RESULTS / "fig_metrics_cv.png")
    fig_confusion(summary, RESULTS / "fig_confusion_cv.png")
    fig_roc(y, mean_score, summary, RESULTS / "fig_roc_cv.png")
    fig_baseline_scores(rows, y, RESULTS / "fig_baseline_score_by_label.png")
    fig_coefficients(coefs, RESULTS / "fig_logreg_weights.png")

    print(f"Cross-validated on {len(rows)} training leads ({int(y.sum())} good, "
          f"{int(len(y) - y.sum())} not); test set not opened.")
    print(f"{'model':10} {'bal.acc':>14} {'precision':>14} {'recall':>14} {'F1':>14} "
          f"{'ROC-AUC':>14} {'P@5':>6}")
    for name in ORDER:
        m, s = summary[name]["mean"], summary[name]["sd"]
        cell = lambda k: f"{m[k]:.2f} ± {s[k]:.2f}"  # noqa: E731
        print(f"{name:10} {cell('balanced_accuracy'):>14} {cell('precision'):>14} "
              f"{cell('recall'):>14} {cell('f1'):>14} {cell('roc_auc'):>14} "
              f"{m['precision_at_5']:>6.2f}")
    print(f"Pipeline + model: median {ops['pilot_all']['ms_median']} ms per lead; "
          f"pilot scored {ops['pilot_all']['scored']}/{ops['pilot_all']['rows']}")
    print("-> results/metrics_cv.*, oof_predictions.csv, error_cases_cv.csv, fig_*.png")


if __name__ == "__main__":
    main()
