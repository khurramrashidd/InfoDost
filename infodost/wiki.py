"""Wikipedia client: the MediaWiki Action API (search, summaries, full text,
links, languages, random) and the Wikifeeds "On this day" feed. No key needed.

Every response is cached in memory for an hour (shared by all visitors and by
the MCP server), and every request carries a descriptive User-Agent as the
Wikimedia API policy asks."""

from __future__ import annotations

import logging
import threading
import time
from collections import OrderedDict
from datetime import date

import httpx

from . import APP_VERSION, COMPANY, REPO_URL, config
from . import languages as L
from .text import clean, reading_minutes, split_sections, strip_html, word_count

logging.getLogger("httpx").setLevel(logging.WARNING)  # keep request lines out of the app and MCP logs

USER_AGENT = f"InfoDost/{APP_VERSION} ({REPO_URL}; {COMPANY['email']}) httpx"
TIMEOUT = httpx.Timeout(20.0, connect=10.0)
OTD_KINDS = ("selected", "events", "births", "deaths", "holidays")
_CATEGORY_PREFIXES = ("Category:", "श्रेणी:", "वर्ग:", "Catégorie:", "Categoría:")


class WikiError(Exception):
    """Wikipedia could not be reached or answered with an error."""


class NotFound(WikiError):
    """No article matched."""


# --------------------------------------------------------------------- cache
class _TTLCache:
    def __init__(self, size: int = 512):
        self._data: OrderedDict[tuple, tuple[float, object]] = OrderedDict()
        self._size = size
        self._lock = threading.Lock()

    def get(self, key: tuple):
        with self._lock:
            item = self._data.get(key)
            if not item:
                return None
            stamp, value = item
            if time.time() - stamp > config.WIKI_CACHE_SECONDS:
                self._data.pop(key, None)
                return None
            self._data.move_to_end(key)
            return value

    def put(self, key: tuple, value) -> None:
        with self._lock:
            self._data[key] = (time.time(), value)
            self._data.move_to_end(key)
            while len(self._data) > self._size:
                self._data.popitem(last=False)

    def clear(self) -> None:
        with self._lock:
            self._data.clear()


_cache = _TTLCache()
_transport: httpx.BaseTransport | None = None  # tests plug a mock transport in here


def set_transport(transport: httpx.BaseTransport | None) -> None:
    global _transport
    _transport = transport
    _cache.clear()


def clear_cache() -> None:
    _cache.clear()


def _client() -> httpx.Client:
    return httpx.Client(timeout=TIMEOUT, transport=_transport, follow_redirects=True,
                        headers={"User-Agent": USER_AGENT, "Api-User-Agent": USER_AGENT})


def api_url(lang: str) -> str:
    return f"https://{L.valid(lang)}.wikipedia.org/w/api.php"


def page_url(title: str, lang: str) -> str:
    from urllib.parse import quote

    return f"https://{L.valid(lang)}.wikipedia.org/wiki/{quote(title.replace(' ', '_'), safe='')}"


def _get_json(url: str, params: dict | None = None) -> dict:
    key = (url, tuple(sorted((params or {}).items())))
    cached = _cache.get(key)
    if cached is not None:
        return cached
    try:
        with _client() as c:
            r = c.get(url, params=params)
    except httpx.HTTPError as exc:
        raise WikiError(f"Could not reach Wikipedia ({type(exc).__name__}).") from exc
    if r.status_code == 404:
        raise NotFound("Not found on Wikipedia.")
    if r.status_code >= 400:
        raise WikiError(f"Wikipedia answered HTTP {r.status_code}.")
    try:
        data = r.json()
    except ValueError as exc:
        raise WikiError("Wikipedia sent an unreadable answer.") from exc
    _cache.put(key, data)
    return data


def _api(lang: str, **params) -> dict:
    params = {"action": "query", "format": "json", "formatversion": "2", "utf8": "1", **params}
    data = _get_json(api_url(lang), {k: str(v) for k, v in params.items()})
    if "error" in data:
        err = data["error"]
        raise WikiError(err.get("info") or err.get("text") or str(err))
    return data


def _pages(data: dict) -> list[dict]:
    return data.get("query", {}).get("pages", []) or []


def _clean_title(value: str) -> str:
    return " ".join((value or "").replace("_", " ").split())


# -------------------------------------------------------------------- search
def search(query: str, lang: str = "en", limit: int = 5) -> dict:
    query = " ".join((query or "").split())[:300]
    if not query:
        raise NotFound("Empty search.")
    lang = L.valid(lang)
    limit = max(1, min(int(limit), 20))
    data = _api(lang, list="search", srsearch=query, srlimit=limit, srinfo="suggestion|totalhits",
                srprop="snippet|wordcount|timestamp")
    q = data.get("query", {})
    results = [{
        "title": item["title"],
        "snippet": strip_html(item.get("snippet", "")),
        "words": item.get("wordcount", 0),
        "url": page_url(item["title"], lang),
    } for item in q.get("search", [])]
    info = q.get("searchinfo", {})
    return {"query": query, "lang": lang, "total": info.get("totalhits", len(results)),
            "suggestion": info.get("suggestion"), "results": results}


def resolve(title: str, lang: str = "en") -> str:
    """Exact title if the page exists (following redirects), else the best
    search hit. Raises NotFound."""
    title = _clean_title(title)
    if not title:
        raise NotFound("Empty title.")
    data = _api(lang, titles=title, redirects=1, prop="info")
    pages = _pages(data)
    if pages and not pages[0].get("missing") and not pages[0].get("invalid"):
        return pages[0]["title"]
    hits = search(title, lang, 1)["results"]
    if not hits:
        raise NotFound(f"No {L.name(lang)} Wikipedia article found for '{title}'.")
    return hits[0]["title"]


# ------------------------------------------------------------------- summary
def summary(title: str, lang: str = "en") -> dict:
    """Lead section, description, image, coordinates and categories of the
    article that best matches `title`."""
    lang = L.valid(lang)
    asked = _clean_title(title)
    resolved = resolve(asked, lang)
    data = _api(
        lang, titles=resolved, redirects=1,
        prop="extracts|pageimages|coordinates|pageprops|info|description|categories",
        exintro=1, explaintext=1, piprop="thumbnail|original", pithumbsize=800, coprimary="primary",
        ppprop="disambiguation|wikibase_item", inprop="url", clshow="!hidden", cllimit=30,
    )
    pages = _pages(data)
    if not pages or pages[0].get("missing"):
        raise NotFound(f"No {L.name(lang)} Wikipedia article found for '{asked}'.")
    p = pages[0]
    extract = clean(p.get("extract", ""))
    coords = next((c for c in p.get("coordinates", []) or [] if c.get("globe", "earth") == "earth"), None)
    disambiguation = "disambiguation" in (p.get("pageprops") or {})
    result = {
        "title": p["title"],
        "lang": lang,
        "description": p.get("description", ""),
        "extract": extract,
        "url": p.get("fullurl") or page_url(p["title"], lang),
        "image": (p.get("thumbnail") or {}).get("source"),
        "image_full": (p.get("original") or {}).get("source"),
        "coordinates": {"lat": coords["lat"], "lon": coords["lon"]} if coords else None,
        "disambiguation": disambiguation,
        "wikidata": (p.get("pageprops") or {}).get("wikibase_item"),
        "categories": [_category(c["title"]) for c in p.get("categories", []) or []][:20],
        "intro_words": word_count(extract),
        "size_bytes": p.get("length", 0),
        "last_edited": p.get("touched", ""),
        "asked": asked,
    }
    if disambiguation:
        result["options"] = links(p["title"], lang, 25)["links"]
    return result


def _category(raw: str) -> str:
    for prefix in _CATEGORY_PREFIXES:
        if raw.startswith(prefix):
            return raw[len(prefix):]
    return raw.split(":", 1)[-1]


# ----------------------------------------------------------------- full text
def full_text(title: str, lang: str = "en") -> dict:
    lang = L.valid(lang)
    resolved = resolve(title, lang)
    data = _api(lang, titles=resolved, redirects=1, prop="extracts|info", explaintext=1,
                exsectionformat="wiki", inprop="url")
    pages = _pages(data)
    if not pages or pages[0].get("missing"):
        raise NotFound(f"No {L.name(lang)} Wikipedia article found for '{title}'.")
    p = pages[0]
    text = clean(p.get("extract", ""))
    sections = split_sections(text, "Introduction")
    plain = "\n\n".join(s["text"] for s in sections if s["text"])
    words = word_count(plain)
    return {
        "title": p["title"],
        "lang": lang,
        "url": p.get("fullurl") or page_url(p["title"], lang),
        "text": text,
        "sections": sections,
        "words": words,
        "reading_minutes": reading_minutes(words),
    }


# ------------------------------------------------------------- links, related
def links(title: str, lang: str = "en", limit: int = 30) -> dict:
    lang = L.valid(lang)
    limit = max(1, min(int(limit), 200))
    data = _api(lang, titles=title, redirects=1, prop="links", plnamespace=0, pllimit=limit)
    pages = _pages(data)
    found = [lk["title"] for lk in (pages[0].get("links", []) if pages else [])]
    return {"title": pages[0]["title"] if pages else title, "lang": lang, "links": found[:limit]}


def related(title: str, lang: str = "en", limit: int = 8) -> dict:
    """Articles on similar subjects (CirrusSearch 'morelike')."""
    lang = L.valid(lang)
    resolved = resolve(title, lang)
    limit = max(1, min(int(limit), 20))
    data = _api(lang, list="search", srsearch=f"morelike:{resolved}", srlimit=limit, srprop="snippet")
    items = [{"title": i["title"], "snippet": strip_html(i.get("snippet", "")), "url": page_url(i["title"], lang)}
             for i in data.get("query", {}).get("search", [])]
    return {"title": resolved, "lang": lang, "related": items}


# ------------------------------------------------------------------ languages
def languages(title: str, lang: str = "en") -> dict:
    """The same article in other Wikipedia languages."""
    lang = L.valid(lang)
    resolved = resolve(title, lang)
    data = _api(lang, titles=resolved, redirects=1, prop="langlinks", lllimit="max",
                llprop="url|langname|autonym", llinlanguagecode="en")
    pages = _pages(data)
    raw = pages[0].get("langlinks", []) if pages else []
    items = [{
        "lang": ll["lang"],
        "title": ll.get("title", ""),
        "name": ll.get("langname", ll["lang"]),
        "autonym": ll.get("autonym", ""),
        "url": ll.get("url") or page_url(ll.get("title", ""), ll["lang"]),
        "in_app": ll["lang"] in L.LANGS,
    } for ll in raw]
    items.sort(key=lambda x: (not x["in_app"], L.CODES.index(x["lang"]) if x["in_app"] else 0, x["name"]))
    return {"title": resolved, "lang": lang, "count": len(items), "languages": items}


def in_language(title: str, from_lang: str, to_lang: str) -> dict:
    """Summary of the same article in another language's Wikipedia."""
    from_lang, to_lang = L.valid(from_lang), L.valid(to_lang)
    if from_lang == to_lang:
        return summary(title, to_lang)
    resolved = resolve(title, from_lang)
    data = _api(from_lang, titles=resolved, redirects=1, prop="langlinks", lllang=to_lang, llprop="url")
    pages = _pages(data)
    raw = pages[0].get("langlinks", []) if pages else []
    if not raw or not raw[0].get("title"):
        raise NotFound(f"'{resolved}' has no {L.name(to_lang)} Wikipedia article yet.")
    return summary(raw[0]["title"], to_lang)


# --------------------------------------------------------------------- random
def random_title(lang: str = "en") -> str:
    lang = L.valid(lang)
    # Never cached: every call should give a new article.
    try:
        with _client() as c:
            r = c.get(api_url(lang), params={"action": "query", "format": "json", "formatversion": "2",
                                             "list": "random", "rnnamespace": "0", "rnlimit": "1"})
    except httpx.HTTPError as exc:
        raise WikiError(f"Could not reach Wikipedia ({type(exc).__name__}).") from exc
    if r.status_code >= 400:
        raise WikiError(f"Wikipedia answered HTTP {r.status_code}.")
    items = r.json().get("query", {}).get("random", [])
    if not items:
        raise WikiError("Wikipedia did not return a random article.")
    return items[0]["title"]


def random_article(lang: str = "en") -> dict:
    return summary(random_title(lang), lang)


# ---------------------------------------------------------------- on this day
def on_this_day(month: int | None = None, day: int | None = None, kind: str = "selected",
                lang: str = "en", limit: int = 12) -> dict:
    """Events, births, deaths or holidays for a date. Only some Wikipedias
    publish this feed; for the others InfoDost uses English and says so."""
    today = date.today()
    month = int(month or today.month)
    day = int(day or today.day)
    date(2024, month, day)  # validates (2024 is a leap year, so 29 Feb is allowed)
    kind = kind if kind in OTD_KINDS else "selected"
    lang = L.valid(lang)
    limit = max(1, min(int(limit), 40))
    used, note = lang, ""
    try:
        data = _feed(used, kind, month, day)
        if not data.get(kind):
            raise NotFound("empty")
    except WikiError:
        if lang == "en":
            raise
        used = "en"
        note = f"{L.name(lang)} Wikipedia does not publish an 'On this day' feed, so this list is from English Wikipedia."
        data = _feed(used, kind, month, day)
    entries = []
    for item in data.get(kind, [])[:limit]:
        pages = [{
            "title": _clean_title((pg.get("titles") or {}).get("normalized") or pg.get("title", "")),
            "description": pg.get("description", ""),
            "extract": pg.get("extract", ""),
            "image": (pg.get("thumbnail") or {}).get("source"),
            "url": ((pg.get("content_urls") or {}).get("desktop") or {}).get("page")
            or page_url(pg.get("title", ""), used),
        } for pg in item.get("pages", [])[:4]]
        entries.append({"year": item.get("year"), "text": item.get("text", ""), "pages": pages})
    return {"month": month, "day": day, "kind": kind, "lang": used, "asked_lang": lang, "note": note,
            "entries": entries}


def _feed(lang: str, kind: str, month: int, day: int) -> dict:
    url = f"https://{lang}.wikipedia.org/api/rest_v1/feed/onthisday/{kind}/{month:02d}/{day:02d}"
    return _get_json(url)
