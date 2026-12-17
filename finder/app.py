#!/usr/bin/env python3
"""Lead Finder: pick a country, a city and niches, get businesses with a verdict and a contact.

    python finder/app.py --env-file ~/PycharmProjects/PythonProject/.env
    then open http://127.0.0.1:8770

Runs ONLY on this computer. Results contain names and contacts, so they are saved in
data/private/searches/ (never committed). It never contacts anyone.
This is a separate tool on top of the course project: it uses the Week 5 model as it is and
nothing it finds goes into the training or test data.
"""
import argparse
import json
import os
import re
import sys
import threading
import webbrowser
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(Path(__file__).resolve().parent)]
import sources  # noqa: E402
from judge import NO_SITE, judge, mark_chains  # noqa: E402
from model import load  # noqa: E402
from places import COUNTRIES, NICHES  # noqa: E402
from website import audit, is_social  # noqa: E402

PAGE = Path(__file__).with_name("index.html")
SAVED = ROOT / "data/private/searches"
MAX_NICHES, MAX_EACH, MAX_USD = 5, 50, 5.0


def read_token(env_file=None):
    if env_file:
        for line in env_file.expanduser().read_text(encoding="utf-8").splitlines():
            if line.strip().startswith("APIFY_API_TOKEN="):
                return line.split("=", 1)[1].strip().strip("\"'")
    return os.environ.get("APIFY_API_TOKEN", "").strip()


def clean_search(body):
    """Check the form. Raises ValueError with a message for the page."""
    country, city = body.get("country"), str(body.get("city") or "").strip()
    niches = list(dict.fromkeys(body.get("niches") or []))
    if country not in COUNTRIES:
        raise ValueError("Choose a country.")
    if not 2 <= len(city) <= 60 or re.search(r"[\x00-\x1f]", city):
        raise ValueError("Enter a city.")
    if not niches or any(n not in NICHES for n in niches):
        raise ValueError("Choose at least one niche.")
    if len(niches) > MAX_NICHES:
        raise ValueError(f"Choose at most {MAX_NICHES} niches per search.")
    if body.get("source") not in ("maps", "osm"):
        raise ValueError("Choose a source.")
    try:
        limit, max_usd = int(body.get("limit", 20)), float(body.get("max_usd", 0.5))
    except (TypeError, ValueError):
        raise ValueError("Amount and spending limit must be numbers.") from None
    if not 1 <= limit <= MAX_EACH:
        raise ValueError(f"Businesses per niche must be 1 to {MAX_EACH}.")
    if not 0.1 <= max_usd <= MAX_USD:
        raise ValueError(f"The spending limit must be $0.10 to ${MAX_USD:.0f}.")
    return {"country": country, "city": city, "niches": niches, "source": body["source"],
            "limit": limit, "max_usd": max_usd}


def run_search(search, token, model, say=lambda text: None, check_site=audit):
    """The whole search: collect -> drop doubles and closed -> check websites -> judge."""
    found, notes = [], []
    for niche in search["niches"]:
        args = (search["country"], search["city"], niche, search["limit"])
        try:
            if search["source"] == "maps":
                # the limit is for the whole search, so each niche gets an equal part
                got, note = sources.search_maps(*args, token, search["max_usd"] / len(search["niches"]), say)
            else:
                got, note = sources.search_osm(*args, say)
        except sources.SourceError as exc:
            got, note = [], f"{NICHES[niche][0]}: {exc}"
        found += got
        notes += [note] if note else []
    if not found and notes:
        raise sources.SourceError(" ".join(notes))

    unique = {}
    for b in found:
        if not b["closed"]:
            unique.setdefault((b["name"].casefold(), b["address"].casefold() or b["phone"]), b)
    businesses = list(unique.values())
    mark_chains(businesses)

    say(f"Checking the websites of {len(businesses)} businesses")
    with ThreadPoolExecutor(8) as pool:
        audits = list(pool.map(lambda b: check_site(b["website"]) if b["website"] and not is_social(b["website"])
                               else NO_SITE, businesses))
    order = {"good": 0, "check": 1, "bad": 2}
    results = sorted((judge(b, a, model) for b, a in zip(businesses, audits)),
                     key=lambda r: (order[r["verdict"]], -(r["ai"] or 0)))
    return {"search": {**search, "country_name": COUNTRIES[search["country"]][0],
                       "when": datetime.now().isoformat(timespec="minutes")}, "notes": notes, "results": results}


class Finder:
    """One search at a time; the page polls status()."""

    def __init__(self, token, model, folder=SAVED):
        self.token, self.model, self.folder = token, model, folder
        self.lock = threading.Lock()
        self.state = {"running": False, "step": "", "error": "", "file": ""}

    def start(self, body):
        search = clean_search(body)
        if search["source"] == "maps" and not self.token:
            raise ValueError("Google Maps needs your Apify token. Restart the app with --env-file.")
        with self.lock:
            if self.state["running"]:
                raise ValueError("A search is already running.")
            self.state = {"running": True, "step": "Starting", "error": "", "file": ""}
        threading.Thread(target=self._work, args=(search,), daemon=True).start()

    def _work(self, search):
        try:
            data = run_search(search, self.token, self.model, lambda text: self.state.update(step=text))
            self.folder.mkdir(parents=True, exist_ok=True)
            name = f"{datetime.now():%Y%m%d-%H%M%S}.json"
            (self.folder / name).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
            self.state = {"running": False, "step": "", "error": "", "file": name}
        except sources.SourceError as exc:
            self.state = {"running": False, "step": "", "error": str(exc), "file": ""}
        except Exception as exc:  # the page must never wait forever
            self.state = {"running": False, "step": "", "error": f"Unexpected problem: {type(exc).__name__}", "file": ""}
            raise

    def saved(self):
        out = []
        for path in sorted(self.folder.glob("*.json"), reverse=True)[:30]:
            data = json.loads(path.read_text(encoding="utf-8"))
            out.append({"file": path.name, "count": len(data["results"]), **data["search"]})
        return out

    def open(self, name):
        if not re.fullmatch(r"\d{8}-\d{6}\.json", name):
            raise ValueError("No such search.")
        return json.loads((self.folder / name).read_text(encoding="utf-8"))


def make_handler(finder, port):
    hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}

    class Handler(BaseHTTPRequestHandler):
        def _send(self, status, body, kind="application/json"):
            body = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode()
            self.send_response(status)
            self.send_header("Content-Type", f"{kind}; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Frame-Options", "DENY")
            self.end_headers()
            self.wfile.write(body)

        def _local(self):
            """Other websites open in the browser must not be able to read results or spend money."""
            origin = self.headers.get("Origin")
            ok = self.headers.get("Host") in hosts and (not origin or origin.removeprefix("http://") in hosts)
            if not ok:
                self._send(403, {"error": "local use only"})
            return ok

        def do_GET(self):
            if not self._local():
                return
            try:
                if self.path == "/":
                    self._send(200, PAGE.read_bytes(), "text/html")
                elif self.path == "/api/options":
                    self._send(200, {"countries": COUNTRIES, "niches": {k: v[0] for k, v in NICHES.items()},
                                     "maps_ready": bool(finder.token), "saved": finder.saved()})
                elif self.path == "/api/status":
                    self._send(200, finder.state)
                elif self.path.startswith("/api/saved/"):
                    self._send(200, finder.open(self.path.rsplit("/", 1)[1]))
                else:
                    self._send(404, {"error": "not found"})
            except (ValueError, FileNotFoundError):
                self._send(404, {"error": "No such search."})

        def do_POST(self):
            if not self._local():
                return
            if self.path != "/api/search" or "application/json" not in self.headers.get("Content-Type", ""):
                return self._send(404, {"error": "not found"})
            try:
                body = json.loads(self.rfile.read(min(int(self.headers.get("Content-Length", 0)), 10_000)) or b"{}")
                if not isinstance(body, dict):
                    raise ValueError("Bad request.")
                finder.start(body)
                self._send(202, {"ok": True})
            except ValueError as exc:
                self._send(422, {"error": str(exc)})

        def log_message(self, *args):
            pass

    return Handler


def main():
    parser = argparse.ArgumentParser(description="Find and judge local businesses in a web page on this computer.")
    parser.add_argument("--port", type=int, default=8770)
    parser.add_argument("--env-file", type=Path, help="file with APIFY_API_TOKEN=... (for Google Maps)")
    parser.add_argument("--no-open", action="store_true", help="don't open the browser")
    args = parser.parse_args()
    try:
        token = read_token(args.env_file)
    except OSError as exc:
        parser.error(f"could not read {args.env_file}: {exc.strerror}")
    server = ThreadingHTTPServer(("127.0.0.1", args.port), make_handler(Finder(token, load("logreg")), args.port))
    url = f"http://127.0.0.1:{args.port}"
    print(f"Lead Finder: {url}  (Ctrl+C to stop)")
    print("Google Maps: " + ("ready" if token else "off (no Apify token); OpenStreetMap works"))
    if not args.no_open:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
