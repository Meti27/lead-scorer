"""Quick automatic look at a business website: the checks Meti did by hand for the training data,
plus the public contact details on the page. Reads at most two pages per site."""
import html
import ipaddress
import re
import socket
import ssl
import urllib.error
import urllib.request
from datetime import date
from urllib.parse import unquote, urljoin, urlsplit

MAX_BYTES, TIMEOUT = 600_000, 8
SOCIAL = re.compile(r"(?:^|\.)(facebook|instagram|fb)\.com$")
LINK = re.compile(r"""href\s*=\s*["']([^"'<>]+)["']""", re.I)
EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,10}\b")
MENU = re.compile(r"\bmenu|\bmeni\b|мени|\bbook(?:ing| now| online| a )|reserv|rezerv|резерв|appointment|\btermin|"
                  r"закаж|zakaz|porosit|takim|order online|speisekarte|buchen", re.I)
CONTACT = re.compile(r"contact|kontakt|контакт|impressum|contatt|contato", re.I)
NOT_A_PROFILE = re.compile(r"/(?:sharer?|dialog|plugins|tr|p|reel|explore|policies|privacy)(?:[/.?]|$)", re.I)


def is_social(url):
    return bool(SOCIAL.search((urlsplit(url if "//" in url else f"//{url}").hostname or "").lower()))


def _check_public(url):
    """Addresses come from other people's listings: never let one point into the local network."""
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise ValueError("not a web address")
    for info in socket.getaddrinfo(parts.hostname, parts.port or 443, type=socket.SOCK_STREAM):
        if not ipaddress.ip_address(info[4][0]).is_global:
            raise ValueError("not a public address")


class _SafeRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        _check_public(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch(url):
    """(final address, page text)."""
    _check_public(url)
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), _SafeRedirect)
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; lead-finder/1.0)"})
    with opener.open(request, timeout=TIMEOUT) as response:
        raw = response.read(MAX_BYTES)
        charset = response.headers.get_content_charset() or "utf-8"
        try:
            return response.url, raw.decode(charset, "replace")
        except LookupError:
            return response.url, raw.decode("utf-8", "replace")


def visible_text(page):
    page = re.sub(r"(?is)<(script|style|noscript)\b.*?</\1>", " ", page)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"(?s)<[^>]+>", " ", page)))


def contacts(page, base):
    links = [html.unescape(link).strip() for link in LINK.findall(page)]
    found = [unquote(link[7:].split("?")[0]) for link in links if link.lower().startswith("mailto:")]
    found += EMAIL.findall(visible_text(page))
    emails = [e.lower() for e in found if EMAIL.fullmatch(e) and not re.search(r"example\.|sentry|wixpress|\.(png|jpe?g|webp)$", e, re.I)]
    phones = [unquote(link[4:]).strip() for link in links if link.lower().startswith("tel:")]
    full = [urljoin(base, link) for link in links if not re.match(r"(?i)(mailto|tel|javascript|data):|#", link)]
    socials = [u for u in full if is_social(u) and len(urlsplit(u).path) > 1 and not NOT_A_PROFILE.search(urlsplit(u).path)]
    host = urlsplit(base).hostname
    page_link = next((u for u in full if CONTACT.search(u) and urlsplit(u).hostname == host), "")
    unique = lambda values, n: list(dict.fromkeys(values))[:n]  # noqa: E731
    return {"emails": unique(emails, 3), "phones": unique(phones, 2), "socials": unique(socials, 3),
            "contact_page": page_link}


def read_page(page, final_url, today=None):
    """The model's website checks, as '1' / '0' / '' (= could not tell)."""
    year_now, text = (today or date.today()).year, visible_text(page)
    years = [int(y) for m in re.findall(r"(?i)(?:©|\(c\)|copyright)(.{0,60})", text)
             for y in re.findall(r"\b(?:19|20)\d\d\b", m)]
    years = [y for y in years if 1995 <= y <= year_now]
    enough = len(text) > 200  # a page built by JavaScript has almost no text: don't guess
    return {
        "https": "1" if final_url.startswith("https:") else "0",
        "mobile_friendly": "1" if re.search(r"""(?i)<meta[^>]+name\s*=\s*["']?viewport""", page) else "0",
        "footer_year": str(max(years)) if years else "",
        "has_menu_or_booking": "1" if MENU.search(text) else ("0" if enough else ""),
    }


def audit(url, get=fetch):
    """status: ok | broken (the site itself is down) | unknown (we could not check it)."""
    url = url if re.match(r"(?i)https?://", url) else f"http://{url}"
    empty = {"checks": {}, "emails": [], "phones": [], "socials": [], "contact_page": ""}
    try:
        final, page = get(url)
    except urllib.error.HTTPError as exc:
        # 403/429 usually means "no robots", not a broken site
        return {**empty, "status": "broken" if exc.code in (404, 410) or exc.code >= 500 else "unknown"}
    except urllib.error.URLError as exc:
        broken = isinstance(exc.reason, (socket.gaierror, ConnectionRefusedError, ssl.SSLCertVerificationError))
        return {**empty, "status": "broken" if broken else "unknown"}
    except socket.gaierror:
        return {**empty, "status": "broken"}
    except (OSError, ValueError):
        return {**empty, "status": "unknown"}
    result = {"status": "ok", "checks": read_page(page, final), **contacts(page, final)}
    if not result["emails"] and result["contact_page"]:
        try:
            more = contacts(get(result["contact_page"])[1], result["contact_page"])
            for key in ("emails", "phones", "socials"):
                result[key] = result[key] or more[key]
        except (OSError, ValueError):
            pass
    return result
