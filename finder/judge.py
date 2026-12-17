"""Verdict and contact advice for one business found by the search.

The verdict comes from the course project's model, unchanged. Where its inputs are missing
the answer is "check", never a guess. The contact order is a rule of thumb, NOT something
measured: no reply data exists yet.
"""
import re
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from pipeline import score_lead  # noqa: E402

from places import NICHES  # noqa: E402
from website import is_social  # noqa: E402

# country: (calling code, start of a mobile number after it). Others are shown as plain "phone".
MOBILE = {"MK": ("389", "7"), "XK": ("383", "4"), "AL": ("355", "6"), "RS": ("381", "6"), "ME": ("382", "6"),
          "BA": ("387", "6"), "HR": ("385", "9"), "SI": ("386", "[3-7][01]"), "BG": ("359", "[89][789]"),
          "GR": ("30", "69"), "DE": ("49", "1[567]"), "AT": ("43", "6[5-9]"), "CH": ("41", "7[5-9]"),
          "IT": ("39", "3"), "ES": ("34", "[67]"), "PT": ("351", "9"), "FR": ("33", "[67]"), "NL": ("31", "6"),
          "BE": ("32", "4"), "GB": ("44", "7"), "IE": ("353", "8"), "SE": ("46", "7")}
DESK = {"hotel", "clinic", "dentist", "lawyer", "accountant", "real_estate", "vet"}  # someone reads the inbox
CALL_TIME = {"restaurant": "Call between 15:00 and 17:00, after lunch service.",
             "cafe": "Call mid-morning, after the first rush.", "bar": "Call in the late afternoon, before it fills up.",
             "bakery": "Call after 11:00, when the morning rush is over.",
             "salon": "Call early in the week; Fridays and Saturdays are full.",
             "barber": "Call early in the week; Fridays and Saturdays are full.",
             "gym": "Call around midday, between the busy hours."}


def photo_band(count):
    return "0" if count == 0 else "1-10" if count <= 10 else "11-50" if count <= 50 else "50+"


def phone_number(raw, country):
    """(international number, 'mobile' | 'landline' | 'phone') or ('', '')."""
    number = re.sub(r"(?!^\+)\D", "", (raw or "").replace("(0)", "").strip())
    if len(number.lstrip("+")) < 6:
        return "", ""
    code, mobile = MOBILE.get(country, ("", ""))
    if number.startswith("00"):
        number = "+" + number[2:]
    if not number.startswith("+") and code:
        # Italy keeps its leading 0; everywhere else in the table it is dropped
        number = f"+{code}" + (number if country == "IT" else number.removeprefix("0"))
    if not code or not number.startswith(f"+{code}"):
        return number, "phone"
    return number, "mobile" if re.match(mobile, number[len(code) + 1:]) else "landline"


def mark_chains(businesses):
    """Same website, or same name at another address, more than once in the results = a chain."""
    def keys(b):
        site = b["website"] if b["website"] and not is_social(b["website"]) else ""
        host = (urlsplit(site if "//" in site else f"//{site}").hostname or "").removeprefix("www.")
        return [k for k in (host, b["name"].casefold().strip()) if k]

    places = {}
    for b in businesses:
        for key in keys(b):
            places.setdefault(key, set()).add(b["address"] or b["maps_url"])
    for b in businesses:
        b["is_chain"] = any(len(places[key]) > 1 for key in keys(b))


def to_row(b, audit, months):
    """The anonymous feature row for the scorer. The name and contacts never go in."""
    social = bool(b["website"]) and is_social(b["website"])
    site = bool(b["website"]) and not social
    return {
        "id": "search", "city": b["city"], "country": b["country"], "category": NICHES[b["niche"]][1],
        "source": b["source"], "collected_on": date.today().isoformat(),
        "rating": "" if b["rating"] is None else str(b["rating"]), "review_count": str(b["review_count"]),
        "months_since_last_review": str(months), "photo_count_band": photo_band(b["photos"]),
        "has_hours": str(int(b["has_hours"])), "has_website": str(int(site)),
        "social_only": str(int(not site and bool(social or b["socials"]))), "is_chain": str(int(b.get("is_chain", False))),
        **(audit.get("checks", {}) if site else {}),
    }


def verdict(b, audit, model):
    """{'verdict': good|bad|check, 'why': [...], 'ai': 0-100 or None, 'rules': 0-100 or None}"""
    if b["review_count"] is None or b["photos"] is None:
        return {"verdict": "check", "ai": None, "rules": None,
                "why": ["This source has no ratings, reviews or photo counts, so the model can't judge it. "
                        "Open the Maps listing to decide."]}
    known = b["months_since_last_review"]
    # Unknown review date: ask the model both ways and only answer if both agree.
    tries = [known] if known is not None else [1, 12]
    results = [score_lead(to_row(b, audit, m), model=model, model_name="logreg") for m in tries]
    if not results[0]["ok"]:
        return {"verdict": "check", "ai": None, "rules": None, "why": results[0]["errors"]}
    chances = [r["model"]["probability_good_lead"] for r in results]
    out = {"ai": round(100 * min(chances)), "rules": results[0]["baseline"]["opportunity_score"],
           "why": [line.replace(" -> raises the score", " (for)").replace(" -> lowers the score", " (against)")
                   for line in results[0]["model"]["why"]]}
    if audit["status"] in ("broken", "unknown"):  # the score would rest on checks that never ran
        why = ("The website doesn't load. That can be a strong reason to offer a new one, but the model never learned "
               "that. Open it yourself." if audit["status"] == "broken"
               else "The website couldn't be checked automatically. Open it yourself.")
        return {"verdict": "check", "ai": None, "rules": None, "why": [why]}
    answers = {c >= 0.5 for c in chances}
    if len(answers) == 2:
        return {**out, "ai": None, "verdict": "check", "why": ["It depends on how recent the last review is, and that date is missing. "
                                                   "Good lead if there's a review from the last 3 months."]}
    return {**out, "verdict": "good" if answers == {True} else "bad"}


def contact_options(b, audit):
    """Ways to reach the business, best first: [{kind, label, value, link, why}]"""
    options = []

    def add(score, kind, label, value, link, why):
        if all(o["link"] != link for o in options):
            options.append({"score": score, "kind": kind, "label": label, "value": value, "link": link, "why": why})

    for raw in [b["phone"], *audit["phones"]]:
        number, kind = phone_number(raw, b["country"])
        if kind == "mobile":
            add(90, "phone", "Call the mobile", number, f"tel:{number}",
                "A mobile on the listing is often the owner's. Follow up with a message on the same number.")
            add(72, "whatsapp", "WhatsApp", number, f"https://wa.me/{number.lstrip('+')}",
                "Works only if this mobile uses WhatsApp.")
        elif number:
            add(76, "phone", "Call", number, f"tel:{number}", "A short call gets an answer on the spot. Ask for the owner.")
    for address in dict.fromkeys([*b["emails"], *audit["emails"]]):
        add(80 if b["niche"] in DESK else 60, "email", "Email", address, f"mailto:{address}",
            "This kind of business has someone reading the inbox." if b["niche"] in DESK
            else "Easy to ignore. Better as a follow-up than as the first contact.")
    own = [b["website"]] if b["website"] and is_social(b["website"]) else []
    for url in dict.fromkeys([*own, *b["socials"], *audit["socials"]]):
        url = url if "//" in url else f"https://{url}"
        name = "Instagram" if "instagram" in url.lower() else "Facebook"
        active = bool(own) or not b["website"]
        add(82 if active else 50, name.lower(), f"{name} message", urlsplit(url).path.strip("/") or name, url,
            "They use social media instead of a website, so messages are likely to be seen." if active
            else "Use it if nobody answers elsewhere.")
    if audit["contact_page"]:
        add(40, "form", "Contact page", urlsplit(audit["contact_page"]).hostname, audit["contact_page"], "Last resort: forms are often unread.")
    options.sort(key=lambda o: -o["score"])
    return [{k: v for k, v in o.items() if k != "score"} for o in options]


NO_SITE = {"status": "none", "checks": {}, "emails": [], "phones": [], "socials": [], "contact_page": ""}


def judge(b, audit, model):
    result = {**b, "niche_label": NICHES[b["niche"]][0], "site_status": audit["status"], "checks": audit["checks"],
              **verdict(b, audit, model), "contacts": [], "call_tip": ""}
    if result["verdict"] != "bad":
        result["contacts"] = contact_options(b, audit)
        if any(c["kind"] == "phone" for c in result["contacts"]):
            result["call_tip"] = CALL_TIME.get(b["niche"], "Call on a weekday morning.")
    return result
