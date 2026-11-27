"""Week 2 input-validation tests: normal, missing/zero, duplicate, edge and invalid rows.
Case IDs (W2-Vxx) match docs/test_cases.csv and docs/TEST_LOG.csv."""
import pytest

from validate import COLUMNS, duplicate_ids, row_errors, validate_rows


def make_row(**overrides) -> dict:
    """A valid, fully-filled row; each test changes only what it is about."""
    row = {c: "" for c in COLUMNS}
    row.update(id="S900", city="Tetovo", country="MK", category="cafe", source="other",
               collected_on="2026-01-01", rating="4.6", review_count="120",
               months_since_last_review="2", photo_count_band="50+", has_hours="1",
               has_website="1", social_only="0", https="1", mobile_friendly="1",
               pagespeed_mobile="70", footer_year="2024", has_menu_or_booking="1",
               is_chain="0", label="1", labelled_on="2026-11-27")
    row.update(overrides)
    return row


def test_W2_V01_normal_row_is_valid():
    assert row_errors(make_row()) == []


def test_W2_V02_zero_reviews_and_empty_rating_is_valid():
    # A listing with no reviews has no star rating: empty is correct, not an error.
    assert row_errors(make_row(review_count="0", rating="")) == []


def test_W2_V03_missing_rating_with_reviews_is_rejected():
    errors = row_errors(make_row(rating=""))
    assert any("rating" in e for e in errors)


def test_W2_V04_missing_optional_website_fields_are_valid():
    # Website exists but was not audited yet: empty audit fields are allowed.
    row = make_row(https="", mobile_friendly="", pagespeed_mobile="", footer_year="",
                   has_menu_or_booking="")
    assert row_errors(row) == []


def test_W2_V05_duplicate_id_is_detected_and_first_copy_kept():
    rows = [make_row(id="S1"), make_row(id="S1", rating="3.0"), make_row(id="S2")]
    assert duplicate_ids(rows) == {"S1"}
    valid, problems = validate_rows(rows)
    assert [r["id"] for r in valid] == ["S1", "S2"]
    assert valid[0]["rating"] == "4.6"  # the FIRST copy survives
    assert problems == [("S1", "duplicate id (an earlier row with this id was kept)")]


@pytest.mark.parametrize("rating, ok", [("1.0", True), ("5", True), ("5.1", False),
                                        ("0.9", False), ("abc", False)])
def test_W2_V06_rating_boundaries(rating, ok):
    assert (row_errors(make_row(rating=rating)) == []) is ok


@pytest.mark.parametrize("field, value", [
    ("category", "casino"),          # not in the allowed category list
    ("has_website", "yes"),          # must be 0/1
    ("review_count", "-3"),          # negative
    ("review_count", "12.5"),        # not whole
    ("pagespeed_mobile", "140"),     # out of 0-100
    ("photo_count_band", ""),        # required band missing
    ("label", "maybe"),              # not 0/1/unsure
])
def test_W2_V07_invalid_values_are_rejected(field, value):
    assert row_errors(make_row(**{field: value})) != []


def test_W2_V08_contradictory_website_fields_are_rejected():
    assert row_errors(make_row(has_website="0", social_only="0", https="1")) != []
    assert row_errors(make_row(has_website="1", social_only="1")) != []


def test_W2_V09_unlabelled_rows_allowed_only_when_requested():
    row = make_row(label="")
    assert row_errors(row, require_label=False) == []
    assert any("label" in e for e in row_errors(row, require_label=True))


def test_W2_V10_label_0_needs_a_note():
    assert any("label_notes" in e for e in row_errors(make_row(label="0")))
    assert row_errors(make_row(label="0", label_notes="B fails: modern site")) == []
