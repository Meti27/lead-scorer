"""Tests for the labelling helper. A whole session is driven by a scripted list of
answers instead of a keyboard, and the browser is replaced by a list."""
import label_helper as lh
from validate import COLUMNS


def make_row(**overrides):
    row = {c: "" for c in COLUMNS}
    row.update(id="B900", city="Tetovo", country="MK", category="cafe", source="maps_manual",
               collected_on="2026-11-27", rating="4.6", review_count="80",
               photo_count_band="11-50", has_hours="1", has_website="0", social_only="0",
               is_chain="0")
    row.update(overrides)
    return row


def scripted(answers):
    answers = list(answers)
    return lambda prompt="": answers.pop(0)


def test_W2_L01_load_id_map_merges_files_and_column_styles(tmp_path):
    (tmp_path / "id_map.csv").write_text("id,business_name,maps_link\nB001,Old Cafe,http://m/1\n")
    (tmp_path / "id_map_B021.csv").write_text(
        "id,name,maps_url,website_on_maps,to_check\nB021,New Shop,http://m/21,,check site\n")
    m = lh.load_id_map(tmp_path)
    assert m["B001"]["name"] == "Old Cafe" and m["B001"]["maps"] == "http://m/1"
    assert m["B021"]["note"] == "check site"


def test_W2_L02_missing_fields_asks_website_checks_only_when_site_exists():
    no_site = make_row(photo_count_band="")
    assert [f[0] for f in lh.missing_fields(no_site)] == ["photo_count_band", "months_since_last_review"]
    site = make_row(has_website="1", months_since_last_review="2")
    assert [f[0] for f in lh.missing_fields(site)] == [
        "https", "mobile_friendly", "pagespeed_mobile", "footer_year", "has_menu_or_booking"]


def test_W2_L03_label_0_without_note_is_refused_and_row_unchanged():
    row = make_row()
    assert lh.apply_label(row, "0", "", "2026-11-30")
    assert row["label"] == ""
    assert lh.apply_label(row, "0", "D fails: chain", "2026-11-30") == []
    assert (row["label"], row["labelled_on"]) == ("0", "2026-11-30")


def test_W2_L04_full_session_fills_features_then_labels_and_saves():
    row = make_row(photo_count_band="", has_website="1")
    opened, saves = [], []
    answers = ["50+", "",                 # photo band, months unknown
               "1", "0", "", "2019", "0",  # https, mobile, pagespeed unknown, footer, menu
               "x",                       # unknown key -> asked again
               "0", "",                   # label 0 without note -> refused
               "1", "outdated, not mobile"]  # label 1 with note -> saved
    stats = lh.label_session([row], {"B900": {"maps": "http://maps/x"}}, [row],
                             ask=scripted(answers), open_url=opened.append,
                             save=lambda: saves.append(1), today="2026-11-30")
    assert stats == {"labelled": 1, "skipped": 0, "features": 7}
    assert opened == ["http://maps/x"]
    assert (row["photo_count_band"], row["https"], row["mobile_friendly"],
            row["footer_year"]) == ("50+", "1", "0", "2019")
    assert (row["label"], row["label_notes"]) == ("1", "outdated, not mobile")
    assert saves  # saved at least once


def test_W2_L05_quit_stops_and_skip_moves_on():
    a, b = make_row(id="B1"), make_row(id="B2")
    stats = lh.label_session([a, b], {}, [a, b], ask=scripted(["", "s", "", "q"]),
                             open_url=lambda u: None)
    assert stats["skipped"] == 1 and a["label"] == b["label"] == ""


def test_W2_L06_save_is_atomic_and_keeps_columns(tmp_path):
    path = tmp_path / "pilot.csv"
    lh.save_rows(path, [make_row(label="1")])
    assert lh.load_rows(path)[0]["label"] == "1"
    assert path.read_text().splitlines()[0] == ",".join(COLUMNS)
    assert not (tmp_path / "pilot.csv.tmp").exists()


def test_W2_L07_invalid_edit_is_undone():
    row = make_row()
    lh.edit_feature(row, scripted(["rating", "9.9"]))
    assert row["rating"] == "4.6"
