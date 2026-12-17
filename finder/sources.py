"""Where businesses come from. Both sources return the same plain dictionary per business.

maps  Google Maps through Meti's own Apify account (the actor the outreach system uses).
      Costs money per search, so every run gets a hard spending cap.
osm   OpenStreetMap through the public Overpass server. Free, but it has no ratings or
      reviews, so those businesses can't get a verdict from the model.
"""
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from functools import lru_cache

from places import COUNTRIES, NICHES

APIFY = "https://api.apify.com/v2"
ACTOR = "compass~crawler-google-places"
OVERPASS = "https://overpass-api.de/api/interpreter"
NOMINATIM = "https://nominatim.openstreetmap.org/search"
OSM_RADIUS_M = 6000
RUN_LIMIT_SECONDS = 15 * 60


RETRY_WAITS = (5, 15)  # seconds; the free Overpass server is often overloaded for a moment


class SourceError(Exception):
    """A problem worth showing to the user as it is."""

    def __init__(self, message, busy=False):
        super().__init__(message)
        self.busy = busy


def _request(url, data=None, headers=None, timeout=70):
    request = urllib.request.Request(url, data=data, headers={"User-Agent": "lead-finder/1.0", **(headers or {})})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return json.loads(response.read() or b"null")
    except urllib.error.HTTPError as exc:
        host = urllib.parse.urlsplit(url).hostname
        hint = {401: "the API token was not accepted", 402: "the account has no credit left",
                403: "access was refused", 429: "too many requests, wait a minute",
                502: "the server is overloaded, try again in a few minutes",
                503: "the server is overloaded, try again in a few minutes",
                504: "the server is overloaded, try again in a few minutes"}.get(exc.code, "request failed")
        raise SourceError(f"{host}: {hint} (HTTP {exc.code}).", busy=exc.code in (429, 502, 503, 504)) from exc
    except ValueError as exc:  # an error page instead of data
        raise SourceError(f"{urllib.parse.urlsplit(url).hostname} sent an unreadable answer. Try again later.") from exc
    except OSError as exc:  # includes URLError and timeouts
        raise SourceError(f"Could not reach {urllib.parse.urlsplit(url).hostname}. Check your connection.") from exc


# ---------------------------------------------------------------- Google Maps
def search_maps(country, city, niche, limit, token, max_usd, say=lambda text: None):
    """One niche in one city. Returns (businesses, note); note is '' or a warning."""
    if not token:
        raise SourceError("No Apify token found. Start the app with --env-file (see finder/README.md).")
    auth = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    body = {"searchStringsArray": [NICHES[niche][2]], "locationQuery": f"{city}, {COUNTRIES[country][0]}",
            "maxCrawledPlacesPerSearch": limit, "language": "en", "skipClosedPlaces": True,
            "maxReviews": 1, "reviewsSort": "newest"}  # the newest review date is a model input
    cap = urllib.parse.urlencode({"maxTotalChargeUsd": f"{max_usd:.2f}"})
    run = _request(f"{APIFY}/actors/{ACTOR}/runs?{cap}", json.dumps(body).encode(), auth)["data"]
    run_url, started = f"{APIFY}/actor-runs/{run['id']}", time.monotonic()
    while run["status"] in ("READY", "RUNNING", "TIMING-OUT", "ABORTING"):
        if time.monotonic() - started > RUN_LIMIT_SECONDS:
            _request(f"{run_url}/abort", b"", auth)
            break
        say(f"Google Maps is collecting {NICHES[niche][0].lower()}")
        run = _request(f"{run_url}?waitForFinish=10", headers=auth)["data"]
    items = _request(f"{APIFY}/datasets/{run['defaultDatasetId']}/items?format=json&clean=true", headers=auth) or []
    if run["status"] != "SUCCEEDED" and not items:
        raise SourceError(f"The Google Maps run ended as {run['status']} without results.")
    note = "" if run["status"] == "SUCCEEDED" else f"{NICHES[niche][0]}: the run stopped early, so results are partial."
    return [from_maps(item, country, city, niche) for item in items if item.get("title")], note


def _months_since(value, today=None):
    try:
        then = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None
    if then.tzinfo is None:
        then = then.replace(tzinfo=timezone.utc)
    return max(0, int(((today or datetime.now(timezone.utc)) - then).days // 30.44))


def from_maps(item, country, city, niche, today=None):
    """Keep only what is needed. Reviewer names and review texts are never kept."""
    reviews = int(item.get("reviewsCount") or 0)
    dates = [r.get("publishedAtDate") for r in item.get("reviews") or [] if r.get("publishedAtDate")]
    images = item.get("imagesCount")
    return {
        "name": item["title"], "niche": niche, "country": country, "city": item.get("city") or city,
        "address": item.get("address") or "", "phone": item.get("phoneUnformatted") or item.get("phone") or "",
        "website": item.get("website") or "", "emails": [], "socials": [],
        "maps_url": item.get("url") or "", "source": "google_maps",
        "rating": item.get("totalScore") if reviews else None, "review_count": reviews,
        "months_since_last_review": _months_since(max(dates), today) if dates else None,
        "photos": int(images) if images is not None else None, "has_hours": bool(item.get("openingHours")),
        "closed": bool(item.get("permanentlyClosed") or item.get("temporarilyClosed")),
    }


# ---------------------------------------------------------------- OpenStreetMap
@lru_cache(maxsize=64)
def find_city(country, city):
    """(latitude, longitude). Understands local and English spellings."""
    query = urllib.parse.urlencode({"format": "json", "limit": 1, "city": city, "countrycodes": country.lower()})
    hits = _request(f"{NOMINATIM}?{query}", timeout=20)
    if not hits:
        raise SourceError(f"No city called {city} found in {COUNTRIES[country][0]}. Check the spelling.")
    return float(hits[0]["lat"]), float(hits[0]["lon"])


def osm_query(point, niche, limit):
    near = f"(around:{OSM_RADIUS_M},{point[0]},{point[1]})"
    finds = "".join(f'nwr{near}["{key}"~"^({value})$"]["name"];' for key, value in NICHES[niche][3])
    return f"[out:json][timeout:50];({finds});out center tags {limit};"


def search_osm(country, city, niche, limit, say=lambda text: None):
    say(f"OpenStreetMap is looking up {NICHES[niche][0].lower()}")
    body = urllib.parse.urlencode({"data": osm_query(find_city(country, city), niche, limit)}).encode()
    for wait in (*RETRY_WAITS, None):
        try:
            reply = _request(OVERPASS, body)
            break
        except SourceError as exc:
            if wait is None or not exc.busy:
                raise
            say("OpenStreetMap is busy, trying again")
            time.sleep(wait)
    if reply.get("remark"):
        raise SourceError("OpenStreetMap ran out of time on this search. Try again in a minute.")
    return [from_osm(e, country, city, niche) for e in reply.get("elements", [])], ""


def from_osm(element, country, city, niche):
    tags = element.get("tags", {})

    def first(*keys):
        return next((tags[k].split(";")[0].strip() for k in keys if tags.get(k)), "")

    socials = []
    for key, host in (("instagram", "instagram.com"), ("facebook", "facebook.com")):
        value = first(f"contact:{key}", key)
        if value:
            socials.append(value if value.startswith("http") else f"https://www.{host}/{value.lstrip('@')}")
    name = tags.get("name:en") or tags["name"]
    query = urllib.parse.urlencode({"api": 1, "query": f"{name} {city}"})
    email = first("contact:email", "email")
    return {
        "name": name, "niche": niche, "country": country, "city": tags.get("addr:city") or city,
        "address": " ".join(filter(None, (tags.get("addr:street"), tags.get("addr:housenumber")))),
        "phone": first("contact:mobile", "mobile", "contact:phone", "phone"),
        "website": first("contact:website", "website"), "emails": [email] if email else [], "socials": socials,
        "maps_url": f"https://www.google.com/maps/search/?{query}", "source": "osm",
        "rating": None, "review_count": None, "months_since_last_review": None, "photos": None,
        "has_hours": bool(tags.get("opening_hours")), "closed": False,
    }
