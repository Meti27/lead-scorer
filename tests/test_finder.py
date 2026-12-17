"""Lead Finder (finder/): made-up businesses and fake web pages only; no network, no cost."""
import http.client
import json
import sys
import threading
import urllib.error
from datetime import datetime, timezone
from http.server import ThreadingHTTPServer
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "finder"))
import app  # noqa: E402
import judge as J  # noqa: E402
import sources  # noqa: E402
import website  # noqa: E402
from model import load  # noqa: E402

MODEL = load("logreg")
ITEM = {"title": "Test Cafe", "city": "Tetovo", "address": "Street 1", "phoneUnformatted": "+38970123456",
        "totalScore": 4.7, "reviewsCount": 38, "imagesCount": 30, "openingHours": [{"day": "Monday"}],
        "url": "https://maps.example/1", "reviews": [{"publishedAtDate": "2026-12-01T10:00:00Z", "name": "A Reviewer",
                                                      "text": "private"}]}
NOW = datetime(2026, 12, 17, tzinfo=timezone.utc)


def biz(**changes):
    return {**sources.from_maps({**ITEM}, "MK", "Tetovo", "cafe", NOW), **changes}


def test_maps_record_is_mapped_and_reviewers_are_dropped():
    b = biz()
    assert (b["rating"], b["review_count"], b["photos"], b["months_since_last_review"]) == (4.7, 38, 30, 0)
    assert "Reviewer" not in json.dumps(b) and "private" not in json.dumps(b)


def test_same_verdict_as_the_command_line_example():
    out = J.judge(biz(months_since_last_review=1), J.NO_SITE, MODEL)
    assert (out["verdict"], out["ai"], out["rules"]) == ("good", 88, 91)
    assert out["contacts"][0]["link"] == "tel:+38970123456"


def test_missing_data_gives_check_not_a_guess():
    unknown_date = J.judge(biz(months_since_last_review=None), J.NO_SITE, MODEL)
    assert unknown_date["verdict"] == "check" and "last review" in unknown_date["why"][0]
    assert J.judge(biz(review_count=None, rating=None, photos=None), J.NO_SITE, MODEL)["verdict"] == "check"
    down = J.judge(biz(website="http://x.mk"), {**J.NO_SITE, "status": "broken"}, MODEL)
    assert down["verdict"] == "check" and "doesn't load" in down["why"][0]


def test_bad_lead_has_no_contact_advice():
    good_site = {**J.NO_SITE, "status": "ok", "emails": ["a@x.mk"], "checks": {
        "https": "1", "mobile_friendly": "1", "footer_year": "2026", "has_menu_or_booking": "1"}}
    out = J.judge(biz(website="https://x.mk", is_chain=True, months_since_last_review=12), good_site, MODEL)
    assert out["verdict"] == "bad" and out["contacts"] == []


@pytest.mark.parametrize("raw,country,expected", [
    ("070 123 456", "MK", ("+38970123456", "mobile")), ("044 123 456", "MK", ("+38944123456", "landline")),
    ("0049 (0)151 2345678", "DE", ("+491512345678", "mobile")), ("06 1234 5678", "IT", ("+390612345678", "landline")),
    ("+1 212 555 0100", "US", ("+12125550100", "phone")), ("", "MK", ("", ""))])
def test_phone_numbers(raw, country, expected):
    assert J.phone_number(raw, country) == expected


def test_contact_order_depends_on_the_business():
    audit = {**J.NO_SITE, "emails": ["info@x.mk"]}
    assert J.contact_options(biz(niche="hotel", phone="044123456"), audit)[0]["kind"] == "email"
    assert J.contact_options(biz(phone="", website="https://instagram.com/testcafe"), audit)[0]["kind"] == "instagram"


def test_chain_needs_two_addresses():
    rows = [biz(), biz(address="Street 2"), biz(name="Other", address="Street 3")]
    J.mark_chains(rows)
    assert [r["is_chain"] for r in rows] == [True, True, False]


def test_website_checks_and_contacts():
    page = ('<meta name="viewport" content="x"><script>var a="no@script.com"</script><p>' + "Welcome text. " * 20 +
            '© 2021</p><a href="mailto:Info@Shop.mk?subject=x">m</a><a href="https://facebook.com/shop">f</a>'
            '<a href="https://facebook.com/sharer/sharer.php">s</a>')
    out = website.audit("shop.mk", get=lambda url: ("http://shop.mk/", page))
    assert out["checks"] == {"https": "0", "mobile_friendly": "1", "footer_year": "2021", "has_menu_or_booking": "0"}
    assert out["emails"] == ["info@shop.mk"] and out["socials"] == ["https://facebook.com/shop"]


def test_blocked_is_not_broken_and_local_addresses_are_refused():
    def answer(code):
        def get(url):
            raise urllib.error.HTTPError(url, code, "", {}, None)
        return get
    assert website.audit("x.mk", get=answer(403))["status"] == "unknown"
    assert website.audit("x.mk", get=answer(500))["status"] == "broken"
    for url in ("http://127.0.0.1/", "http://192.168.1.1/", "file:///etc/passwd"):
        with pytest.raises(ValueError):
            website.fetch(url)


def test_paid_run_sends_cap_and_keeps_token_out_of_the_address(monkeypatch):
    calls = []

    def fake(url, data=None, headers=None, timeout=70):
        calls.append((url, data, headers))
        if "/runs?" in url:
            return {"data": {"id": "r", "status": "RUNNING", "defaultDatasetId": "d"}}
        if "actor-runs" in url:
            return {"data": {"id": "r", "status": "SUCCEEDED", "defaultDatasetId": "d"}}
        return [ITEM]
    monkeypatch.setattr(sources, "_request", fake)
    found, note = sources.search_maps("MK", "Tetovo", "cafe", 5, "SECRET", 0.25)
    assert len(found) == 1 and note == "" and "maxTotalChargeUsd=0.25" in calls[0][0]
    assert json.loads(calls[0][1])["maxCrawledPlacesPerSearch"] == 5
    assert all("SECRET" not in url for url, _, _ in calls)


def test_whole_search_drops_closed_and_doubles_and_splits_the_budget(monkeypatch):
    budgets = []

    def fake(country, city, niche, limit, token, usd, say):
        budgets.append(usd)
        return [biz(), biz(name="Gone", closed=True)], ""
    monkeypatch.setattr(sources, "search_maps", fake)
    search = app.clean_search({"country": "MK", "city": "Tetovo", "niches": ["cafe", "bar"], "source": "maps"})
    out = app.run_search(search, "t", MODEL)
    assert [r["name"] for r in out["results"]] == ["Test Cafe"] and budgets == [0.25, 0.25]


@pytest.mark.parametrize("change", [{"country": "ZZ"}, {"city": ""}, {"niches": []}, {"niches": ["x"]}, {"limit": 500},
                                    {"max_usd": 99}, {"max_usd": "nan"}, {"source": "x"}])
def test_bad_form_is_refused(change):
    with pytest.raises(ValueError):
        app.clean_search({"country": "MK", "city": "Tetovo", "niches": ["cafe"], "source": "maps", **change})


def test_server_is_local_only(tmp_path):
    server = ThreadingHTTPServer(("127.0.0.1", 0), None)
    port = server.server_address[1]
    server.RequestHandlerClass = app.make_handler(app.Finder("", MODEL, tmp_path), port)
    threading.Thread(target=server.serve_forever, daemon=True).start()

    def call(method, path, headers=None, body=None):
        c = http.client.HTTPConnection("127.0.0.1", port)
        c.request(method, path, body, headers or {})
        return c.getresponse().status
    js = {"Content-Type": "application/json"}
    good = json.dumps({"country": "MK", "city": "Tetovo", "niches": ["cafe"], "source": "maps"})
    assert call("GET", "/") == 200 and call("GET", "/api/options") == 200
    assert call("GET", "/api/options", {"Host": "evil.example"}) == 403
    assert call("POST", "/api/search", {**js, "Origin": "https://evil.example"}, good) == 403
    assert call("POST", "/api/search", js, good) == 422  # no token: refused before any request
    assert call("GET", "/api/saved/../../x") == 404
    server.shutdown()


def test_busy_map_server_is_retried_then_reported(monkeypatch):
    monkeypatch.setattr(sources, "find_city", lambda country, city: (42.0, 20.9))
    monkeypatch.setattr(sources.time, "sleep", lambda seconds: None)
    busy = sources.SourceError("busy", busy=True)
    place = {"type": "node", "id": 1, "lat": 42.0, "lon": 20.9, "tags": {"name": "Test Cafe"}}
    replies = [busy, {"elements": [place]}]

    def fake(url, data=None, headers=None, timeout=70):
        reply = replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply
    monkeypatch.setattr(sources, "_request", fake)
    found, note = sources.search_osm("MK", "Tetovo", "cafe", 5)
    assert len(found) == 1 and note == "" and not replies
    replies[:] = [busy] * 3
    with pytest.raises(sources.SourceError):
        sources.search_osm("MK", "Tetovo", "cafe", 5)
    assert not replies
    replies[:] = [sources.SourceError("bad request"), {"elements": []}]
    with pytest.raises(sources.SourceError):
        sources.search_osm("MK", "Tetovo", "cafe", 5)
    assert len(replies) == 1  # only a busy server is retried


def test_unknown_city_is_a_clear_message(monkeypatch):
    monkeypatch.setattr(sources, "_request", lambda *a, **k: [])
    with pytest.raises(sources.SourceError, match="No city called Nowhereville"):
        sources.find_city("MK", "Nowhereville")
