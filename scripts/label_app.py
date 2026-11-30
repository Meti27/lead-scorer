#!/usr/bin/env python3
"""Labelling web app: a local page with buttons instead of the terminal helper.

    python scripts/label_app.py          then open http://127.0.0.1:8765

Runs ONLY on your own computer (127.0.0.1): nobody else on the network can open
it, because the page shows private business names from data/private/.

What it reads and writes:
    data/raw/pilot.csv                 features + labels (committed to Git)
    data/private/id_map*.csv           names / Maps links (never committed)
    data/private/id_map_found.csv      names + links you find through the page

It reuses the rules from label_helper.py and validate.py, so the page and the
terminal helper can never disagree about what a valid row is. Like the terminal
helper, it never shows the baseline score (that would bias the labels).

Only Python's standard library is used: no Flask, nothing to install.
"""
import argparse
import csv
import json
import webbrowser
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import label_helper as lh
from validate import BANDS, row_errors

ROOT = Path(__file__).resolve().parents[1]
PAGE = Path(__file__).with_name("label_app.html")
FOUND_MAP = "id_map_found.csv"

# Feature columns the page may change, with the values each one accepts.
# None = whole number or empty. Labels are handled separately (label endpoint).
EDITABLE = {
    "photo_count_band": sorted(BANDS),
    "months_since_last_review": None,
    "has_hours": ["0", "1"],
    "has_website": ["0", "1"],
    "social_only": ["0", "1"],
    "is_chain": ["0", "1"],
    "https": ["", "0", "1"],
    "mobile_friendly": ["", "0", "1"],
    "pagespeed_mobile": None,
    "footer_year": None,
    "has_menu_or_booking": ["", "0", "1"],
}


class Store:
    """Holds the pilot rows in memory and writes them back after every change."""

    def __init__(self, pilot: Path, private: Path):
        self.pilot, self.private = pilot, private
        self.rows = lh.load_rows(pilot)

    def find(self, row_id: str) -> dict:
        for row in self.rows:
            if row["id"] == row_id:
                return row
        raise KeyError(f"unknown id {row_id}")

    def snapshot(self) -> dict:
        id_map = lh.load_id_map(self.private)
        return {
            "rows": [{**r, "problems": row_errors(r, require_label=False),
                      "identity": id_map.get(r["id"], {})} for r in self.rows],
            "editable": EDITABLE,
        }

    def set_features(self, row_id: str, changes: dict) -> list[str]:
        """Apply feature changes. Each value is checked on its own first; whole-row
        problems (e.g. photo band still empty) are returned as warnings, not blocked,
        so you can save half-finished work."""
        row = self.find(row_id)
        for column, value in changes.items():
            value = str(value).strip()
            allowed = EDITABLE.get(column, "not editable")
            if allowed == "not editable":
                return [f"{column} cannot be changed here"]
            if allowed is None and value and not value.isdigit():
                return [f"{column} must be a whole number or empty"]
            if allowed is not None and value not in allowed:
                return [f"{column} must be one of {allowed}"]
        trial = {**row, **{c: str(v).strip() for c, v in changes.items()}}
        # When a business has no website, its website-check fields must be empty.
        if trial["has_website"] == "0":
            for column in ("https", "mobile_friendly", "pagespeed_mobile", "footer_year",
                           "has_menu_or_booking"):
                trial[column] = ""
        hard = [e for e in row_errors(trial, require_label=False)
                if "photo_count_band" not in e]  # an empty band may be filled later
        if hard:
            return hard
        row.update(trial)
        lh.save_rows(self.pilot, self.rows)
        return []

    def set_label(self, row_id: str, label: str, note: str) -> list[str]:
        row = self.find(row_id)
        if label == "":  # "Clear label"
            row.update(label="", label_notes="", labelled_on="")
            lh.save_rows(self.pilot, self.rows)
            return []
        errors = lh.apply_label(row, label, note, date.today().isoformat())
        if not errors:
            lh.save_rows(self.pilot, self.rows)
        return errors

    def set_identity(self, row_id: str, name: str, maps: str) -> list[str]:
        """Remember a business you found by hand (private file, never committed)."""
        self.find(row_id)  # fail early on a wrong id
        path = self.private / FOUND_MAP
        entries = {}
        if path.exists():
            entries = {r["id"]: r for r in csv.DictReader(path.open(encoding="utf-8"))}
        entries[row_id] = {"id": row_id, "name": name.strip(), "maps_url": maps.strip()}
        self.private.mkdir(parents=True, exist_ok=True)
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=["id", "name", "maps_url"],
                                    lineterminator="\n")
            writer.writeheader()
            writer.writerows(entries[k] for k in sorted(entries))
        return []


def make_handler(store: Store):
    class Handler(BaseHTTPRequestHandler):
        def _send(self, status: int, body: bytes, content_type: str) -> None:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _json(self, payload, status=200):
            self._send(status, json.dumps(payload).encode(), "application/json")

        def do_GET(self):
            if self.path in ("/", "/index.html"):
                self._send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
            elif self.path == "/api/data":
                self._json(store.snapshot())
            else:
                self._json({"errors": ["not found"]}, 404)

        def do_POST(self):
            length = int(self.headers.get("Content-Length", 0))
            try:
                body = json.loads(self.rfile.read(length) or b"{}")
                row_id = body["id"]
                if self.path == "/api/features":
                    errors = store.set_features(row_id, body.get("changes", {}))
                elif self.path == "/api/label":
                    errors = store.set_label(row_id, body.get("label", ""), body.get("note", ""))
                elif self.path == "/api/identity":
                    errors = store.set_identity(row_id, body.get("name", ""), body.get("maps", ""))
                else:
                    return self._json({"errors": ["not found"]}, 404)
            except (KeyError, ValueError) as exc:
                return self._json({"errors": [str(exc)]}, 400)
            self._json({"errors": errors, **store.snapshot()}, 200 if not errors else 422)

        def log_message(self, *args):  # keep the terminal quiet (and names out of it)
            pass

    return Handler


def main() -> None:
    parser = argparse.ArgumentParser(description="Local labelling web app.")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--file", type=Path, default=lh.PILOT)
    parser.add_argument("--private", type=Path, default=lh.PRIVATE,
                        help="folder with the private id maps")
    parser.add_argument("--no-open", action="store_true")
    args = parser.parse_args()

    store = Store(args.file, args.private)
    server = ThreadingHTTPServer(("127.0.0.1", args.port), make_handler(store))
    url = f"http://127.0.0.1:{args.port}"
    print(f"Labelling app running at {url}  (Ctrl+C to stop; every change is saved at once)")
    if not args.no_open:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
