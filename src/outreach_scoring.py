#!/usr/bin/env python3
"""Privacy-safe rule baseline adapted from the outreach-system scorer.

This module intentionally uses only fields allowed in the public course dataset.
It does not use business names, addresses, phone numbers, email addresses, or URLs.
The resulting score is a transparent baseline, not a trained ML prediction.
"""

HIGH_FIT_KEYWORDS = (
    "barber",
    "hair",
    "salon",
    "beauty",
    "restaurant",
    "cafe",
    "coffee",
    "clinic",
    "dentist",
    "dental",
    "mechanic",
    "auto",
    "garage",
    "repair",
    "cleaning",
    "wellness",
    "massage",
    "gym",
)

# The project's own category codes that rubric-v1 check D calls a good fit.
# Added 27.11.2026 (decision D012): the keyword list above was written for free-text
# Maps categories ("Auto repair shop"), so codes like "car_service" or "hotel" matched
# nothing and got only 10 fit points. "other" is deliberately NOT in this set.
HIGH_FIT_CATEGORIES = {
    "restaurant", "cafe", "bar", "bakery", "hotel", "clinic", "dentist",
    "salon", "barber", "gym", "car_service", "shop", "trades",
}


def to_float(value, default=0.0):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def to_int(value, default=0):
    try:
        return int(str(value).replace(",", "").strip())
    except (TypeError, ValueError):
        return default


def _present(value) -> bool:
    return value not in (None, "")


def calculate_business_strength(business: dict) -> tuple[int, list[str]]:
    """Return a transparent 0-100 business-strength score and reasons."""
    rating = to_float(business.get("rating"))
    review_count = to_int(
        business.get("review_count", business.get("reviews_count"))
    )
    combined = " ".join(
        str(business.get(key, "")).lower() for key in ("niche", "category")
    )

    score = 0
    reasons = []

    if rating >= 4.8:
        score += 25
        reasons.append(f"excellent rating ({rating})")
    elif rating >= 4.5:
        score += 20
        reasons.append(f"strong rating ({rating})")
    elif rating >= 4.2:
        score += 14
        reasons.append(f"decent rating ({rating})")
    elif rating > 0:
        score += 6
        reasons.append(f"weak rating ({rating})")

    if 100 <= review_count <= 1500:
        score += 25
        reasons.append(f"strong local review count ({review_count})")
    elif 30 <= review_count < 100:
        score += 18
        reasons.append(f"decent review count ({review_count})")
    elif 1501 <= review_count <= 5000:
        score += 16
        reasons.append(f"very established business ({review_count} reviews)")
    elif review_count > 5000:
        score += 10
        reasons.append(f"very large/high-volume business ({review_count} reviews)")
    elif review_count > 0:
        score += 8
        reasons.append(f"low review count ({review_count})")

    category_code = str(business.get("category", "")).strip().lower()
    if category_code in HIGH_FIT_CATEGORIES or any(
        keyword in combined for keyword in HIGH_FIT_KEYWORDS
    ):
        score += 30
        reasons.append("strong category fit for website services")
    else:
        score += 10
        reasons.append("general local business fit")

    completeness_fields = ("city", "has_hours", "source", "collected_on")
    completeness = sum(5 for field in completeness_fields if _present(business.get(field)))
    score += completeness
    reasons.append(f"privacy-safe data completeness ({completeness}/20)")

    return max(0, min(score, 100)), reasons


def calculate_digital_need(business: dict) -> tuple[int, list[str]]:
    """Estimate website need from the public website-audit fields."""
    has_website = str(business.get("has_website", "")).strip().lower()
    social_only = str(business.get("social_only", "")).strip().lower()

    if has_website in {"0", "false", "no"}:
        if social_only in {"1", "true", "yes"}:
            return 85, ["social presence but no owned website"]
        return 95, ["no owned website found"]

    score = 25
    reasons = []
    if str(business.get("https", "")).strip().lower() in {"0", "false", "no"}:
        score += 10
        reasons.append("website does not use HTTPS")
    if str(business.get("mobile_friendly", "")).strip().lower() in {"0", "false", "no"}:
        score += 15
        reasons.append("website is not mobile friendly")

    pagespeed = to_int(business.get("pagespeed_mobile"), default=-1)
    if 0 <= pagespeed < 50:
        score += 15
        reasons.append(f"low mobile PageSpeed score ({pagespeed})")
    if str(business.get("has_menu_or_booking", "")).strip().lower() in {"0", "false", "no"}:
        score += 10
        reasons.append("missing menu or booking conversion feature")

    return max(0, min(score, 100)), reasons


def calculate_opportunity(business_strength: int, digital_need: int) -> dict:
    """Combine strength and digital need using the outreach-system weighting."""
    opportunity_score = round((business_strength * 0.55) + (digital_need * 0.45))
    if opportunity_score >= 80:
        priority = "high"
    elif opportunity_score >= 65:
        priority = "medium"
    else:
        priority = "low"
    return {"opportunity_score": opportunity_score, "priority": priority}
