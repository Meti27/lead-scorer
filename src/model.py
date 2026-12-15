"""The models compared in Weeks 4-5, all with the same interface (fit / predict_proba).

    dummy     always predicts the most common label: the "no skill" floor
    baseline  the frozen rule scorer (baseline-v1): opportunity >= 80 ("high") -> 1.
              Not trained: the threshold was fixed in Week 2, before any labels.
    logreg    logistic regression on the 15 features: the main AI component
    tree      decision tree, depth 3: a second, rule-like ML model

Kept deliberately small: ~30 training rows can't support a big model.
To change a model, edit make_models() below (e.g. C, max_depth).
"""
from pathlib import Path

import joblib
import numpy as np
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

from features import FEATURE_NAMES, feature_vector
from outreach_scoring import (calculate_business_strength, calculate_digital_need,
                              calculate_opportunity)

SEED = 42
BASELINE_THRESHOLD = 80  # = the "high" priority cut-off of baseline-v1 (D018)
MODEL_DIR = Path(__file__).resolve().parents[1] / "results" / "models"

# Plain words for each feature, used in explanations.
DESCRIBE = {
    "rating": "star rating", "log_reviews": "number of reviews",
    "recent_review": "a review in the last 3 months", "photo_band": "number of photos",
    "has_hours": "opening hours listed", "is_chain": "part of a chain",
    "high_fit_category": "a category that buys websites", "has_website": "has a website",
    "social_only": "only Facebook/Instagram", "site_no_https": "site without HTTPS",
    "site_not_mobile": "site not mobile friendly", "site_slow": "slow site (PageSpeed < 50)",
    "site_outdated": "outdated site (old footer year)",
    "site_no_menu_or_booking": "site without menu/booking",
    "site_unaudited": "site not checked yet",
}


class RuleBaseline:
    """baseline-v1 wrapped as a classifier. fit() does nothing on purpose: the rules
    never learn from labels. Works on raw rows, not feature vectors."""
    uses_rows = True

    def fit(self, rows, labels=None):
        return self

    def score(self, row: dict) -> int:
        strength, _ = calculate_business_strength(row)
        need, _ = calculate_digital_need(row)
        return calculate_opportunity(strength, need)["opportunity_score"]

    def predict_proba(self, rows):
        # opportunity/100 is not a real probability; it is only used for ranking
        # (ROC-AUC, precision@k). The class decision uses the fixed threshold.
        scores = np.array([self.score(r) / 100 for r in rows])
        return np.column_stack([1 - scores, scores])

    def predict(self, rows):
        return np.array([int(self.score(r) >= BASELINE_THRESHOLD) for r in rows])


def make_models() -> dict:
    return {
        "dummy": DummyClassifier(strategy="most_frequent"),
        "baseline": RuleBaseline(),
        "logreg": make_pipeline(
            StandardScaler(),
            LogisticRegression(C=1.0, class_weight="balanced", max_iter=1000)),
        "tree": DecisionTreeClassifier(max_depth=3, class_weight="balanced",
                                       random_state=SEED),
    }


def to_xy(rows: list[dict]):
    X = np.array([feature_vector(r) for r in rows])
    y = np.array([int(r["label"]) for r in rows])
    return X, y


def fit(model, rows: list[dict]):
    if getattr(model, "uses_rows", False):
        return model.fit(rows)
    X, y = to_xy(rows)
    return model.fit(X, y)


def probability(model, rows: list[dict]) -> np.ndarray:
    """P(good lead) for each row (baseline: opportunity/100)."""
    if getattr(model, "uses_rows", False):
        return model.predict_proba(rows)[:, 1]
    proba = model.predict_proba(np.array([feature_vector(r) for r in rows]))
    if proba.shape[1] == 1:  # a model that only ever saw one class
        return np.full(len(rows), float(model.classes_[0]))
    return proba[:, 1]


def predict(model, rows: list[dict], threshold: float = 0.5) -> np.ndarray:
    if getattr(model, "uses_rows", False):
        return model.predict(rows)
    return (probability(model, rows) >= threshold).astype(int)


def explain(logreg, row: dict, top: int = 3) -> list[str]:
    """Why logistic regression gave this score: the features that pushed it up or
    down most. Contribution = coefficient x standardised value (how far this
    business is from the average training business, times how much that matters)."""
    scaler, clf = logreg[0], logreg[-1]
    z = scaler.transform([feature_vector(row)])[0]
    contributions = clf.coef_[0] * z
    order = np.argsort(-np.abs(contributions))[:top]
    values = feature_vector(row)
    reasons = []
    for i in order:
        if abs(contributions[i]) < 0.05:
            continue
        direction = "raises" if contributions[i] > 0 else "lowers"
        reasons.append(f"{_plain(FEATURE_NAMES[i], values[i], row)} -> {direction} the score")
    return reasons


def _plain(name: str, value: float, row: dict) -> str:
    """'has a website: no' instead of 'has_website (0.0)'."""
    if name == "log_reviews":
        return f"number of reviews: {row.get('review_count', '?')}"
    if name == "rating":
        return f"star rating: {value:g}"
    if name == "photo_band":
        return f"number of photos: {row.get('photo_count_band', '?')}"
    if name == "recent_review" and not str(row.get("months_since_last_review", "") or "").strip():
        return f"{DESCRIBE[name]}: unknown (counted as no)"
    return f"{DESCRIBE[name]}: {'yes' if value else 'no'}"


def save(model, name: str, folder: Path = MODEL_DIR) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{name}.joblib"
    joblib.dump(model, path)
    return path


def load(name: str, folder: Path = MODEL_DIR):
    path = folder / f"{name}.joblib"
    if not path.exists():
        raise FileNotFoundError(f"{path} not found: run python scripts/evaluate.py first")
    return joblib.load(path)
