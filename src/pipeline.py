"""The whole workflow for ONE business, from raw input to an explained result.

    raw input -> clean_input -> validate -> features -> baseline score (+ model, Week 4)
              -> explanation -> human review (me, before any outreach)

score_lead() never raises on bad input: it returns {"ok": False, "errors": [...]}
with plain-English messages, so the CLI (and later anything else) can show the
user what to fix instead of a stack trace.
"""
import time
from datetime import date

from features import to_features
from outreach_scoring import (calculate_business_strength, calculate_digital_need,
                              calculate_opportunity)
from validate import COLUMNS, row_errors

BASELINE_VERSION = "baseline-v1"
LABEL_COLUMNS = {"label", "label_notes", "labelled_on"}
# Fields that would identify a business. The scorer refuses them on purpose: the
# score must not depend on who the business is, and they must never end up in
# results/ or Git. (decision D002, privacy)
PRIVATE_FIELDS = {"name", "business_name", "address", "phone", "email", "website",
                  "url", "maps_url", "maps_link", "owner", "instagram", "facebook"}
# Metadata a single lead typed into the CLI usually doesn't have. Filling these
# in does not change the score: only the 4 completeness points depend on them,
# and every scored lead gets the same 20/20.
DEFAULTS = {"id": "single", "country": "MK", "source": "other"}

HUMAN_REVIEW = ("Check the listing and website yourself before contacting this "
                "business. The score is a suggestion, not a decision.")


def clean_input(raw: dict) -> tuple[dict, list[str]]:
    """Trim values, refuse private/unknown fields, drop labels, fill metadata defaults."""
    errors, row = [], {}
    for key, value in raw.items():
        key = str(key).strip().lower()
        if key in PRIVATE_FIELDS:
            errors.append(f"field '{key}' is not accepted: the scorer never takes "
                          "names, contacts or links (privacy)")
        elif key in LABEL_COLUMNS:
            continue  # my label is the answer; it must never be an input
        elif key not in COLUMNS:
            errors.append(f"unknown field '{key}'")
        else:
            row[key] = "" if value is None else str(value).strip()
    for key, value in DEFAULTS.items():
        row.setdefault(key, value)
        row[key] = row[key] or value
    row.setdefault("collected_on", date.today().isoformat())
    row["collected_on"] = row["collected_on"] or date.today().isoformat()
    for key in COLUMNS:
        row.setdefault(key, "")
    return row, errors


def score_lead(raw: dict, model=None, model_name: str = "model") -> dict:
    """Score one business. `model` is optional (Week 4): anything with a
    predict_proba() method that takes feature vectors in FEATURE_NAMES order."""
    started = time.perf_counter()
    row, errors = clean_input(raw)
    errors += row_errors(row, require_label=False)
    if errors:
        return {"ok": False, "id": row.get("id"), "errors": errors,
                "elapsed_ms": _ms(started)}

    strength, strength_reasons = calculate_business_strength(row)
    need, need_reasons = calculate_digital_need(row)
    opportunity = calculate_opportunity(strength, need)
    features = to_features(row)

    result = {
        "ok": True,
        "id": row["id"],
        "errors": [],
        "baseline": {
            "version": BASELINE_VERSION,
            "business_strength": strength,
            "digital_need": need,
            **opportunity,
        },
        "reasons": strength_reasons + need_reasons,
        "features": features,
        "model": None,
        "warnings": _warnings(row),
        "next_step": HUMAN_REVIEW,
    }
    if model is not None:
        from features import feature_vector  # only needed when a model is loaded
        probability = float(model.predict_proba([feature_vector(row)])[0][1])
        result["model"] = {"name": model_name,
                           "probability_good_lead": round(probability, 3),
                           "says": "good lead" if probability >= 0.5 else "not a lead",
                           "why": []}
        if hasattr(model, "named_steps"):  # logistic regression pipeline: explainable
            from model import explain
            result["model"]["why"] = explain(model, row)
        if not row["months_since_last_review"]:
            # Every training business had a review date, so the model has never seen
            # "unknown"; features.py turns it into "no recent review", which can flip the verdict.
            result["warnings"].append(
                "ML model: review recency unknown is counted as 'no recent review'; "
                "add the months since the last review (--months) for a fair verdict")
    result["elapsed_ms"] = _ms(started)
    return result


def _warnings(row: dict) -> list[str]:
    """Things that don't block scoring but make the score less reliable."""
    warnings = []
    if row["has_website"] == "1" and not any(
            row[c] for c in ("https", "mobile_friendly", "pagespeed_mobile",
                             "has_menu_or_booking")):
        warnings.append("website not checked: digital need assumes the site is fine (25)")
    if row["review_count"] == "0":
        warnings.append("no reviews: business strength is based on category only")
    if not row["months_since_last_review"]:
        warnings.append("review recency unknown")
    return warnings


def _ms(started: float) -> float:
    return round((time.perf_counter() - started) * 1000, 3)
