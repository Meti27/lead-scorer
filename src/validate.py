"""Input validation for lead rows: one place that defines what a valid row is.

Used by:
- check_data.py   (validates a whole CSV file and prints a report)
- pipeline.py     (validates one business before scoring it)
- scripts/*.py    (validates synthetic and pilot data before scoring)

Every check returns a plain-English error message instead of raising, so the
user sees *what* is wrong with *which* field instead of a stack trace.
"""
from collections import Counter

COLUMNS = ["id", "city", "country", "category", "source", "collected_on", "rating",
           "review_count", "months_since_last_review", "photo_count_band", "has_hours",
           "has_website", "social_only", "https", "mobile_friendly", "pagespeed_mobile",
           "footer_year", "has_menu_or_booking", "is_chain", "label", "label_notes", "labelled_on"]
CATEGORIES = {"restaurant", "cafe", "bar", "bakery", "hotel", "clinic", "dentist", "salon",
              "barber", "gym", "car_service", "shop", "trades", "other"}
# google_maps: taken from the Google Maps listing (B051-B070); maps_manual = my own manual pass (B021-B050)
SOURCES = {"maps_manual", "google_maps", "osm", "walk_in", "other"}
BANDS = {"0", "1-10", "11-50", "50+"}
BINARY = ["has_hours", "has_website", "social_only", "is_chain"]
BINARY_OR_EMPTY = ["https", "mobile_friendly", "has_menu_or_booking"]
LABELS = {"0", "1", "unsure"}
# Columns a file must have before any row can be scored. The others may be absent: they count as
# empty, and pipeline.py fills id-less single input, country and source with defaults.
REQUIRED_COLUMNS = ["id", "category", "rating", "review_count", "photo_count_band",
                    "has_hours", "has_website", "social_only", "is_chain"]


def missing_columns(fieldnames) -> list[str]:
    """Required columns that a CSV header lacks (empty list = header is fine)."""
    present = {str(name).strip() for name in (fieldnames or [])}
    return [c for c in REQUIRED_COLUMNS if c not in present]


def _is_whole_number(value) -> bool:
    return str(value).strip().isdigit()


def row_errors(row: dict, require_label: bool = True) -> list[str]:
    """Return a list of problems with one row (empty list = valid).

    require_label=False is for synthetic or not-yet-labelled data: the label
    columns may then be empty, but if a label IS present it must still be valid.
    """
    errors = []
    get = lambda key: str(row.get(key, "") or "").strip()  # noqa: E731 - tiny helper

    if not get("id"):
        errors.append("id is missing")
    if get("category") not in CATEGORIES:
        errors.append(f"unknown category '{get('category')}'")
    if get("source") not in SOURCES:
        errors.append(f"unknown source '{get('source')}'")
    if get("photo_count_band") not in BANDS:
        errors.append(f"photo_count_band must be one of {sorted(BANDS)}")
    for column in BINARY:
        if get(column) not in {"0", "1"}:
            errors.append(f"{column} must be 0 or 1")
    for column in BINARY_OR_EMPTY:
        if get(column) not in {"0", "1", ""}:
            errors.append(f"{column} must be 0, 1 or empty")

    # Website-audit fields only make sense when a website exists.
    if get("has_website") == "0" and (get("https") or get("mobile_friendly")):
        errors.append("no website but https/mobile_friendly filled in")
    # social_only means "social media instead of a website", so both cannot be 1.
    if get("has_website") == "1" and get("social_only") == "1":
        errors.append("has_website=1 and social_only=1 contradict each other")

    reviews_ok = _is_whole_number(get("review_count"))
    if not reviews_ok:
        errors.append("review_count must be a whole number >= 0")
    # A listing with zero reviews has no star rating at all, so empty is valid there.
    no_reviews = reviews_ok and int(get("review_count")) == 0
    if no_reviews and get("rating"):
        # Maps shows no star rating until there is a review, so this is a typing mistake.
        errors.append("rating given but review_count is 0 (a listing without reviews has no rating)")
    elif not (get("rating") == "" and no_reviews):
        try:
            if not 1.0 <= float(get("rating")) <= 5.0:
                errors.append("rating out of range (1.0-5.0)")
        except ValueError:
            errors.append("rating is missing or not a number (only allowed empty with 0 reviews)")
    months = get("months_since_last_review")
    if months and not _is_whole_number(months):
        errors.append("months_since_last_review must be a whole number >= 0 or empty")
    speed = get("pagespeed_mobile")
    if speed and not (_is_whole_number(speed) and 0 <= int(speed) <= 100):
        errors.append("pagespeed_mobile must be 0-100 or empty")
    year = get("footer_year")
    if year and not (_is_whole_number(year) and 1995 <= int(year) <= 2100):
        errors.append("footer_year must be a plausible year or empty")

    label = get("label")
    if require_label or label:
        if label not in LABELS:
            errors.append("label must be 0, 1 or unsure")
        if label in {"0", "unsure"} and not get("label_notes"):
            errors.append(f"label {label} needs a label_notes entry")
    return errors


def duplicate_ids(rows: list[dict]) -> set[str]:
    """IDs that occur more than once. A duplicate would be counted twice in
    training/evaluation, so it must be fixed before any scoring run."""
    counts = Counter(str(r.get("id", "")).strip() for r in rows)
    return {row_id for row_id, n in counts.items() if n > 1 and row_id}


def validate_rows(rows: list[dict], require_label: bool = True):
    """Split rows into (valid_rows, problems).

    problems is a list of (id, message). For duplicate IDs the FIRST row is
    kept and later copies are rejected, so a batch run still scores everything
    it safely can.
    """
    valid, problems, seen = [], [], set()
    for row in rows:
        row_id = str(row.get("id", "")).strip() or "no id"
        errors = row_errors(row, require_label=require_label)
        if row_id in seen:
            errors.append("duplicate id (an earlier row with this id was kept)")
        seen.add(row_id)
        if errors:
            problems.extend((row_id, e) for e in errors)
        else:
            valid.append(row)
    return valid, problems
