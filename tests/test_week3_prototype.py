"""Week 3 tests: features, the single-lead pipeline and the CLI.
Normal cases plus invalid, incomplete and unexpected input. Case IDs match
docs/test_cases.csv."""
import csv

import cli
import pytest
from features import FEATURE_NAMES, feature_vector, to_features
from pipeline import score_lead

# The CLI example from the README. Hand calculation (docs/weekly/week3/REPORT_NOTES.md):
# strength = 20 (rating 4.7) + 18 (38 reviews) + 30 (cafe fits) + 20 (complete) = 88
# need = 95 (no website); opportunity = round(0.55*88 + 0.45*95) = round(91.15) = 91 -> high
CAFE = {"category": "cafe", "city": "Tetovo", "rating": "4.7", "review_count": "38",
        "photo_count_band": "11-50", "has_hours": "1", "has_website": "0",
        "social_only": "0", "is_chain": "0"}


def test_W3_F01_features_never_use_the_label_and_match_the_vector():
    a = to_features({**CAFE, "label": "1"})
    b = to_features({**CAFE, "label": "0", "label_notes": "x"})
    assert a == b
    assert list(a) == FEATURE_NAMES
    assert feature_vector(CAFE) == [a[n] for n in FEATURE_NAMES]
    assert (a["has_website"], a["photo_band"], a["high_fit_category"]) == (0.0, 2.0, 1.0)


def test_W3_F02_website_flags_unaudited_and_outdated():
    unchecked = to_features({**CAFE, "has_website": "1"})
    assert unchecked["site_unaudited"] == 1.0 and unchecked["site_no_https"] == 0.0
    old = to_features({**CAFE, "has_website": "1", "https": "0", "footer_year": "2019",
                       "pagespeed_mobile": "31", "collected_on": "2026-11-01"})
    assert (old["site_unaudited"], old["site_no_https"], old["site_outdated"],
            old["site_slow"]) == (0.0, 1.0, 1.0, 1.0)
    # No reviews: rating is 0 even if a value was typed, log_reviews is 0
    assert to_features({**CAFE, "review_count": "0", "rating": ""})["rating"] == 0.0


def test_W3_P01_normal_lead_matches_hand_calculation():
    result = score_lead(CAFE)
    assert result["ok"] and result["errors"] == []
    assert result["baseline"]["business_strength"] == 88
    assert result["baseline"]["digital_need"] == 95
    assert (result["baseline"]["opportunity_score"], result["baseline"]["priority"]) == (91, "high")
    assert "no owned website found" in result["reasons"]
    assert result["next_step"]  # the human-review reminder is always there


def test_W3_P02_incomplete_input_names_the_missing_fields():
    result = score_lead({"category": "cafe", "city": "Tetovo"})
    assert not result["ok"]
    text = " ".join(result["errors"])
    for field in ("review_count", "photo_count_band", "has_website", "has_hours"):
        assert field in text


def test_W3_P03_private_fields_are_refused():
    result = score_lead({**CAFE, "name": "Some Cafe", "phone": "070 000 000"})
    assert not result["ok"]
    assert sum("privacy" in e for e in result["errors"]) == 2
    assert "Some Cafe" not in str(result)


def test_W3_P04_unknown_field_is_refused():
    assert "unknown field 'stars'" in score_lead({**CAFE, "stars": "5"})["errors"]


def test_W3_P05_label_in_input_is_ignored():
    with_label = score_lead({**CAFE, "label": "0", "label_notes": "not a lead"})
    assert with_label["ok"]
    assert with_label["baseline"] == score_lead(CAFE)["baseline"]


def test_W3_P06_unexpected_types_and_whitespace_are_handled():
    messy = {**CAFE, "rating": 4.7, "review_count": 38, "city": "  Tetovo ",
             "months_since_last_review": None, " Category ": "cafe"}
    del messy["category"]
    result = score_lead(messy)
    assert result["ok"], result["errors"]
    assert result["baseline"]["opportunity_score"] == 91


def test_W3_P07_contradictions_and_out_of_range_are_errors():
    assert not score_lead({**CAFE, "has_website": "1", "social_only": "1"})["ok"]
    assert not score_lead({**CAFE, "rating": "0.5"})["ok"]
    assert not score_lead({**CAFE, "review_count": "-3"})["ok"]
    assert not score_lead({**CAFE, "has_website": "1", "pagespeed_mobile": "140"})["ok"]


def test_W3_P08_optional_model_is_called_with_the_feature_vector():
    class FakeModel:
        def predict_proba(self, rows):
            assert len(rows[0]) == len(FEATURE_NAMES)
            return [[0.25, 0.75]]
    assert score_lead(CAFE)["model"] is None
    assert score_lead(CAFE, model=FakeModel())["model"] == {"probability_good_lead": 0.75}


CLI_OK = ["score", "--category", "cafe", "--city", "Tetovo", "--rating", "4.7",
          "--reviews", "38", "--photos", "11-50", "--hours", "yes", "--website", "none"]


def test_W3_C01_cli_score_valid_input(capsys):
    assert cli.main(CLI_OK) == 0
    out = capsys.readouterr().out
    assert "HIGH priority (opportunity 91/100)" in out and "Next step" in out


def test_W3_C02_cli_invalid_input_exit_2_without_traceback(capsys):
    bad = CLI_OK[:]
    bad[bad.index("4.7")] = "nine"
    bad[bad.index("none")] = "maybe"
    assert cli.main(bad) == 2
    out = capsys.readouterr().out
    assert "Please fix" in out and "rating" in out and "has_website" in out
    assert "Traceback" not in out


def test_W3_C03_cli_missing_required_argument(capsys):
    with pytest.raises(SystemExit) as exc:
        cli.main(["score", "--category", "cafe"])
    assert exc.value.code == 2
    assert "required" in capsys.readouterr().err


def test_W3_C04_batch_bad_files_give_clean_errors(tmp_path, capsys):
    assert cli.run_batch(tmp_path / "missing.csv", tmp_path / "o.csv") == 1
    empty = tmp_path / "empty.csv"
    empty.write_text("id,city\n")
    assert cli.run_batch(empty, tmp_path / "o.csv") == 1
    binary = tmp_path / "photo.csv"
    binary.write_bytes(b"\xff\xd8\xff\xe0 not a csv")
    assert cli.run_batch(binary, tmp_path / "o.csv") == 1
    assert "Traceback" not in capsys.readouterr().err


def test_W3_C05_batch_rejects_bad_and_duplicate_rows_scores_the_rest(tmp_path):
    src = tmp_path / "in.csv"
    rows = [{"id": "X1", **CAFE}, {"id": "X1", **CAFE}, {"id": "X2", **CAFE, "rating": "8"}]
    with src.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    out = tmp_path / "out.csv"
    assert cli.run_batch(src, out, quiet=True) == 0
    written = list(csv.DictReader(out.open()))
    assert [(r["id"], r["ok"]) for r in written] == [("X1", "1"), ("X1", "0"), ("X2", "0")]
    assert "name" not in written[0]  # output carries no identity columns


def test_W3_C06_demo_set_and_response_time(tmp_path, capsys):
    out = tmp_path / "demo.csv"
    assert cli.run_batch(cli.DEMO_FILE, out) == 0
    import json
    summary = json.loads(out.with_suffix(".summary.json").read_text())
    assert (summary["rows"], summary["scored"], summary["rejected"]) == (6, 5, 1)
    assert summary["ms_per_lead_max"] < 50  # generous: measured ~0.1-0.3 ms
