"""Turn one validated lead row into a small set of numbers (features) for a model.

Used by pipeline.py (single lead) and, from Week 4, by the ML model.

Design rules:
- Small on purpose: ~14 features for ~35 training rows. More features than
  that and the model would just memorise my labels.
- The label columns are NEVER read here (that would leak the answer into the input).
- Only privacy-safe columns: no names, addresses, phone numbers or URLs.
- Unknown website checks (empty https / mobile / pagespeed / footer / menu) count as
  "no evidence of a problem" (0), and a separate flag `site_unaudited` says that the
  site was not checked, so the model can learn that unknown is not the same as fine.
"""
import math

from outreach_scoring import HIGH_FIT_CATEGORIES

BAND_ORDER = {"0": 0, "1-10": 1, "11-50": 2, "50+": 3}
OUTDATED_AFTER_YEARS = 3  # footer year 3+ years before collection = "outdated" site

FEATURE_NAMES = [
    "rating",              # Maps star rating, 0 when the business has no reviews
    "log_reviews",         # log(1 + review_count): 10 -> 100 reviews matters more than 1000 -> 1090
    "recent_review",       # 1 if the last review is at most 3 months old
    "photo_band",          # 0 / 1-10 / 11-50 / 50+  ->  0 / 1 / 2 / 3
    "has_hours",
    "is_chain",
    "high_fit_category",   # same category list as the baseline (rubric-v1 check D)
    "has_website",
    "social_only",
    "site_no_https",       # the next five are 1 only when a website exists AND the check failed
    "site_not_mobile",
    "site_slow",           # mobile PageSpeed below 50
    "site_outdated",       # footer year 3+ years old
    "site_no_menu_or_booking",
    "site_unaudited",      # has a website but none of the checks were filled in
]

_AUDIT_COLUMNS = ("https", "mobile_friendly", "pagespeed_mobile", "footer_year",
                  "has_menu_or_booking")


def _get(row: dict, key: str) -> str:
    return str(row.get(key, "") or "").strip()


def _int_or_none(value: str):
    return int(value) if value.isdigit() else None


def to_features(row: dict) -> dict[str, float]:
    """Return {feature name: number} for one row that already passed validation."""
    reviews = int(_get(row, "review_count") or 0)
    rating = float(_get(row, "rating") or 0) if reviews > 0 else 0.0
    months = _int_or_none(_get(row, "months_since_last_review"))
    has_site = _get(row, "has_website") == "1"

    collected_year = _int_or_none(_get(row, "collected_on")[:4]) or 2026
    footer = _int_or_none(_get(row, "footer_year"))
    speed = _int_or_none(_get(row, "pagespeed_mobile"))

    def failed(column: str) -> float:  # "0" in a website check = the check failed
        return 1.0 if has_site and _get(row, column) == "0" else 0.0

    return {
        "rating": rating,
        "log_reviews": round(math.log1p(reviews), 4),
        "recent_review": 1.0 if months is not None and months <= 3 else 0.0,
        "photo_band": float(BAND_ORDER.get(_get(row, "photo_count_band"), 0)),
        "has_hours": float(_get(row, "has_hours") == "1"),
        "is_chain": float(_get(row, "is_chain") == "1"),
        "high_fit_category": float(_get(row, "category") in HIGH_FIT_CATEGORIES),
        "has_website": float(has_site),
        "social_only": float(_get(row, "social_only") == "1"),
        "site_no_https": failed("https"),
        "site_not_mobile": failed("mobile_friendly"),
        "site_slow": 1.0 if has_site and speed is not None and speed < 50 else 0.0,
        "site_outdated": 1.0 if has_site and footer is not None
                         and footer <= collected_year - OUTDATED_AFTER_YEARS else 0.0,
        "site_no_menu_or_booking": failed("has_menu_or_booking"),
        "site_unaudited": 1.0 if has_site and not any(_get(row, c) for c in _AUDIT_COLUMNS)
                          else 0.0,
    }


def feature_vector(row: dict) -> list[float]:
    """Same numbers as to_features, as a list in FEATURE_NAMES order (for scikit-learn)."""
    features = to_features(row)
    return [features[name] for name in FEATURE_NAMES]
