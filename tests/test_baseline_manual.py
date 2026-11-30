"""Week 2 baseline tests: the code must reproduce the hand calculations exactly.

Expected values come from data/synthetic/manual_cases_expected.csv, which was written
by hand from docs/weekly/week2/MANUAL_CALC.md, NOT by running the code.
Case IDs (W2-Bxx) match docs/test_cases.csv."""
import csv
from pathlib import Path

import pytest

import generate_synthetic
from outreach_scoring import (calculate_business_strength, calculate_digital_need,
                              calculate_opportunity)

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = list(csv.DictReader(
    (ROOT / "data/synthetic/manual_cases_expected.csv").open(encoding="utf-8")))
SYNTHETIC = {r["id"]: r for r in generate_synthetic.generate(seed=42, n=40)}


def score(row):
    strength, _ = calculate_business_strength(row)
    need, _ = calculate_digital_need(row)
    return strength, need, calculate_opportunity(strength, need)


@pytest.mark.parametrize("exp", EXPECTED, ids=[e["case"] for e in EXPECTED])
def test_W2_B01_manual_calculation_matches_code(exp):
    strength, need, opp = score(SYNTHETIC[exp["id"]])
    assert strength == int(exp["expected_strength"])
    assert need == int(exp["expected_need"])
    assert opp["opportunity_score"] == int(exp["expected_opportunity"])
    assert opp["priority"] == exp["expected_priority"]


@pytest.mark.parametrize("opportunity, priority", [(80, "high"), (79, "medium"),
                                                   (65, "medium"), (64, "low")])
def test_W2_B02_priority_thresholds(opportunity, priority):
    # opportunity = round(0.55*s + 0.45*n); choose s=n so the score equals the input.
    assert calculate_opportunity(opportunity, opportunity)["priority"] == priority


@pytest.mark.parametrize("reviews, points", [("99", 18), ("100", 25), ("1500", 25),
                                             ("1501", 16), ("5001", 10), ("0", 0)])
def test_W2_B03_review_count_band_edges(reviews, points):
    base = dict(category="other", rating="")  # rating/category fixed: only reviews vary
    s, _ = calculate_business_strength({**base, "review_count": reviews})
    # "other" gives 10 fit points, no rating 0, no completeness fields 0.
    assert s == 10 + points


def test_W2_B04_social_only_scores_lower_need_than_nothing_at_all():
    nothing, _ = calculate_digital_need({"has_website": "0", "social_only": "0"})
    social, _ = calculate_digital_need({"has_website": "0", "social_only": "1"})
    assert (nothing, social) == (95, 85)


def test_W2_B05_baseline_never_reads_the_label():
    row = dict(SYNTHETIC["S001"])
    with_label = score({**row, "label": "1"})
    other_label = score({**row, "label": "0", "label_notes": "x"})
    assert with_label == other_label


def test_W2_B06_every_score_has_reasons():
    for row in SYNTHETIC.values():
        _, strength_reasons = calculate_business_strength(row)
        need, need_reasons = calculate_digital_need(row)
        assert strength_reasons, row["id"]
        # A fully modern site has no need reasons by design (need stays at 25).
        assert need_reasons or need == 25, row["id"]


@pytest.mark.parametrize("category", ["restaurant", "cafe", "bar", "bakery", "hotel", "clinic",
                                      "dentist", "salon", "barber", "gym", "car_service",
                                      "shop", "trades"])
def test_W2_B07_every_rubric_fit_category_gets_full_fit_points(category):
    # Regression test for D012: before the fix, car_service/hotel/bakery/bar/shop/trades got 10.
    s, reasons = calculate_business_strength({"category": category, "rating": "", "review_count": "0"})
    assert s == 30
    assert "strong category fit for website services" in reasons


def test_W2_B08_other_category_gets_general_fit_only():
    s, _ = calculate_business_strength({"category": "other", "rating": "", "review_count": "0"})
    assert s == 10
