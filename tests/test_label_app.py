"""Tests for the labelling web app's save logic (Store) and its HTTP API.
Everything runs on temporary copies, never on the real pilot.csv."""
import json
import threading
import urllib.request
from http.server import ThreadingHTTPServer

import label_app
import label_helper as lh
from validate import COLUMNS


def make_store(tmp_path, **overrides):
    row = {c: "" for c in COLUMNS}
    row.update(id="B900", city="Tetovo", country="MK", category="cafe", source="maps_manual",
               collected_on="2026-11-27", rating="4.6", review_count="80", has_hours="1",
               has_website="1", social_only="0", is_chain="0")
    row.update(overrides)
    pilot = tmp_path / "pilot.csv"
    lh.save_rows(pilot, [row])
    return label_app.Store(pilot, tmp_path / "private")


def test_W2_A01_features_save_to_disk_and_label_needs_them_first(tmp_path):
    store = make_store(tmp_path)  # photo band still empty
    assert store.set_label("B900", "1", "") != []  # refused: features first
    assert store.set_features("B900", {"photo_count_band": "11-50", "https": "1"}) == []
    assert store.set_label("B900", "1", "") == []
    saved = lh.load_rows(tmp_path / "pilot.csv")[0]
    assert (saved["photo_count_band"], saved["https"], saved["label"]) == ("11-50", "1", "1")


def test_W2_A02_invalid_feature_values_are_refused(tmp_path):
    store = make_store(tmp_path)
    assert store.set_features("B900", {"pagespeed_mobile": "fast"})
    assert store.set_features("B900", {"photo_count_band": "lots"})
    assert store.set_features("B900", {"label": "1"})  # labels go through set_label only
    assert lh.load_rows(tmp_path / "pilot.csv")[0]["pagespeed_mobile"] == ""


def test_W2_A03_switching_website_off_clears_website_checks(tmp_path):
    store = make_store(tmp_path, photo_count_band="50+", https="1", footer_year="2018")
    assert store.set_features("B900", {"has_website": "0"}) == []
    saved = lh.load_rows(tmp_path / "pilot.csv")[0]
    assert (saved["https"], saved["footer_year"]) == ("", "")


def test_W2_A04_clear_label_and_identity_is_private(tmp_path):
    store = make_store(tmp_path, photo_count_band="50+", label="unsure",
                       label_notes="no link", labelled_on="2026-11-30")
    assert store.set_label("B900", "", "") == []
    assert lh.load_rows(tmp_path / "pilot.csv")[0]["label"] == ""
    store.set_identity("B900", "Some Cafe", "https://maps.example/1")
    assert lh.load_id_map(tmp_path / "private")["B900"]["maps"] == "https://maps.example/1"
    assert "Some Cafe" not in (tmp_path / "pilot.csv").read_text()  # name never in pilot


def test_W2_A05_http_api_round_trip(tmp_path):
    store = make_store(tmp_path, photo_count_band="50+")
    server = ThreadingHTTPServer(("127.0.0.1", 0), label_app.make_handler(store))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_address[1]}"
    try:
        page = urllib.request.urlopen(base + "/").read().decode()
        assert "<title>Lead Labeller</title>" in page
        data = json.load(urllib.request.urlopen(base + "/api/data"))
        assert data["rows"][0]["id"] == "B900"
        # The page must never receive a baseline score (it would bias the labels).
        assert "opportunity_score" not in json.dumps(data)
        req = urllib.request.Request(base + "/api/label", method="POST",
                                     data=json.dumps({"id": "B900", "label": "1", "note": ""}).encode(),
                                     headers={"Content-Type": "application/json"})
        assert json.load(urllib.request.urlopen(req))["errors"] == []
        assert lh.load_rows(tmp_path / "pilot.csv")[0]["label"] == "1"
    finally:
        server.shutdown()
