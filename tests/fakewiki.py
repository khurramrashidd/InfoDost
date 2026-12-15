"""A tiny fake Wikipedia for tests: answers the same Action API and Wikifeeds
requests InfoDost makes, from the articles below."""

from __future__ import annotations

import httpx

TAJ_TEXT = """The Taj Mahal is an ivory-white marble mausoleum on the right bank of the river Yamuna in Agra, Uttar Pradesh, India. It was commissioned in 1631 by the fifth Mughal emperor, Shah Jahan, to house the tomb of his beloved wife, Mumtaz Mahal. The tomb is the centrepiece of a 17-hectare complex, which includes a mosque and a guest house.


== History ==
Construction of the mausoleum was completed in 1648, while the surrounding buildings and garden were finished in 1653. The chief architect was Ustad Ahmad Lahauri. About 20,000 artisans worked on the site. In 1983 the Taj Mahal became a UNESCO World Heritage Site.

=== Later years ===
During the Indian Rebellion of 1857 parts of the complex were damaged. Lord Curzon ordered a restoration project that was completed in 1908.

== Architecture ==
The tomb stands on a square plinth. The central dome is about 35 metres high. Calligraphy from the Quran decorates the great gate. Red sandstone from Fatehpur Sikri was also used.

== Tourism ==
The Taj Mahal attracts more than 6 million visitors a year. In 2007 it was declared a winner of the New 7 Wonders of the World initiative.

== See also ==


== References =="""

TAJ_HI_TEXT = """ताजमहल भारत के आगरा शहर में स्थित एक विश्व धरोहर मक़बरा है। इसका निर्माण मुग़ल सम्राट शाहजहाँ ने अपनी पत्नी मुमताज़ महल की याद में करवाया था।


== इतिहास ==
ताजमहल का निर्माण 1632 में शुरू हुआ और 1653 में पूरा हुआ। इसके मुख्य वास्तुकार उस्ताद अहमद लाहौरी थे।"""

ARTICLES = {
    ("en", "Taj Mahal"): {
        "description": "Mausoleum in Agra, India", "text": TAJ_TEXT,
        "image": "https://upload.wikimedia.org/taj.jpg", "coords": (27.175, 78.0421),
        "categories": ["Category:Mughal architecture", "Category:World Heritage Sites in India", "Category:Agra"],
        "langlinks": [("hi", "ताजमहल", "Hindi", "हिन्दी"), ("ur", "تاج محل", "Urdu", "اردو"),
                      ("fr", "Taj Mahal", "French", "français"), ("de", "Taj Mahal", "German", "Deutsch")],
        "links": ["Agra", "Mumtaz Mahal", "Shah Jahan", "Yamuna", "UNESCO"],
    },
    ("hi", "ताजमहल"): {
        "description": "आगरा में मक़बरा", "text": TAJ_HI_TEXT, "image": None, "coords": (27.175, 78.0421),
        "categories": ["श्रेणी:मुग़ल वास्तुकला"], "langlinks": [("en", "Taj Mahal", "English", "English")],
        "links": ["आगरा", "शाहजहाँ"],
    },
    ("ur", "تاج محل"): {
        "description": "آگرہ میں مقبرہ",
        "text": "تاج محل بھارت کے شہر آگرہ میں واقع ایک مقبرہ ہے۔ اسے مغل بادشاہ شاہ جہاں نے 1632 میں بنوانا شروع کیا۔",
        "image": None, "coords": (27.175, 78.0421), "categories": [], "langlinks": [("en", "Taj Mahal", "English", "English")],
        "links": [],
    },
    ("en", "Qutub Minar"): {
        "description": "Minaret in Delhi, India",
        "text": "The Qutub Minar is a minaret and victory tower in Delhi, India. Qutb ud-Din Aibak began it in 1199 "
                "and Iltutmish completed it. It is 72.5 metres tall.\n\n\n== History ==\nThe tower was damaged by "
                "lightning in 1368 and repaired by Firuz Shah Tughlaq.",
        "image": None, "coords": (28.5245, 77.1855), "categories": ["Category:Agra", "Category:Minarets"],
        "langlinks": [("hi", "क़ुतुब मीनार", "Hindi", "हिन्दी")], "links": ["Delhi", "Iltutmish", "UNESCO"],
    },
    ("en", "Ganges"): {
        "description": "Major river in South Asia",
        "text": "The Ganges, also known as the Ganga, is a trans-boundary river of Asia which flows through India "
                "and Bangladesh. It is 2,525 km long and rises in the western Himalayas.",
        "image": "https://upload.wikimedia.org/ganga.jpg", "coords": None,
        "categories": ["Category:Rivers of India", "Category:Sacred rivers"], "langlinks": [],
        "links": ["Bay of Bengal", "Himalayas", "Yamuna"],
    },
    ("en", "Yamuna"): {
        "description": "River in India",
        "text": "The Yamuna is the second-largest tributary river of the Ganges by discharge. It rises from the "
                "Yamunotri Glacier and is 1,376 km long.",
        "image": None, "coords": None, "categories": ["Category:Rivers of India"], "langlinks": [],
        "links": ["Agra", "Himalayas", "Delhi"],
    },
    ("en", "Mercury"): {
        "description": "Topics referred to by the same term", "text": "Mercury may refer to:",
        "image": None, "coords": None, "categories": [], "langlinks": [], "links": ["Mercury (planet)",
                                                                                     "Mercury (element)"],
        "disambiguation": True,
    },
    ("en", "Konark Sun Temple"): {
        "description": "Hindu temple in Odisha, India",
        "text": "Konark Sun Temple is a 13th-century CE Sun temple at Konark in Odisha, India. It is attributed to "
                "king Narasimhadeva I of the Eastern Ganga dynasty about 1250 CE.",
        "image": None, "coords": (19.8876, 86.0945), "categories": ["Category:Sun temples"], "langlinks": [],
        "links": ["Odisha"],
    },
}
REDIRECTS = {("en", "Ganga"): "Ganges", ("en", "taj"): "Taj Mahal"}

OTD = {
    "selected": [
        {"text": "India adopts its constitution and becomes a republic.", "year": 1950,
         "pages": [{"title": "Republic_Day_(India)", "titles": {"normalized": "Republic Day (India)"},
                    "description": "National holiday of India", "extract": "Republic Day honours...",
                    "content_urls": {"desktop": {"page": "https://en.wikipedia.org/wiki/Republic_Day_(India)"}}}]},
        {"text": "Australia Day is first celebrated.", "year": 1808, "pages": []},
    ],
    "births": [{"text": "A famous person is born.", "year": 1925, "pages": []}],
    "deaths": [{"text": "A famous person dies.", "year": 1999, "pages": []}],
    "events": [{"text": "Something happened.", "year": 2001, "pages": []}],
    "holidays": [{"text": "Republic Day (India)", "pages": []}],
}


def _find(lang: str, title: str):
    key = (lang, title)
    if key in REDIRECTS:
        return REDIRECTS[key], True
    for (lg, t) in ARTICLES:
        if lg == lang and t.lower() == title.lower():
            return t, False
    for (lg, t), target in REDIRECTS.items():
        if lg == lang and t.lower() == title.lower():
            return target, True
    return None, False


def _intro(text: str) -> str:
    return text.split("\n\n\n==")[0].split("\n==")[0].strip()


def _page(lang: str, title: str, params) -> dict:
    a = ARTICLES[(lang, title)]
    prop = params.get("prop", "")
    page = {"pageid": abs(hash(title)) % 10000, "ns": 0, "title": title}
    if "info" in prop:
        page.update(fullurl=f"https://{lang}.wikipedia.org/wiki/{title.replace(' ', '_')}", length=len(a["text"]) * 2,
                    touched="2026-12-01T00:00:00Z")
    if "extracts" in prop:
        page["extract"] = _intro(a["text"]) if params.get("exintro") else a["text"]
    if "pageimages" in prop and a.get("image"):
        page["thumbnail"] = {"source": a["image"], "width": 800, "height": 600}
        page["original"] = {"source": a["image"], "width": 2000, "height": 1500}
    if "coordinates" in prop and a.get("coords"):
        page["coordinates"] = [{"lat": a["coords"][0], "lon": a["coords"][1], "primary": True, "globe": "earth"}]
    if "pageprops" in prop:
        page["pageprops"] = {"wikibase_item": "Q9141"}
        if a.get("disambiguation"):
            page["pageprops"]["disambiguation"] = ""
    if "description" in prop and a.get("description"):
        page["description"] = a["description"]
    if "categories" in prop:
        page["categories"] = [{"ns": 14, "title": c} for c in a.get("categories", [])]
    if "links" in prop:
        page["links"] = [{"ns": 0, "title": x} for x in a.get("links", [])][: int(params.get("pllimit", 50))]
    if "langlinks" in prop:
        wanted = params.get("lllang")
        page["langlinks"] = [{"lang": lg, "title": t, "langname": n, "autonym": au,
                              "url": f"https://{lg}.wikipedia.org/wiki/{t}"}
                             for lg, t, n, au in a.get("langlinks", []) if not wanted or lg == wanted]
    return page


def handler(request: httpx.Request, log: list | None = None) -> httpx.Response:
    if log is not None:
        log.append(request)
    host = request.url.host
    lang = host.split(".")[0]
    path = request.url.path
    params = request.url.params
    if "wikipedia.org" not in host:
        return httpx.Response(404)
    if "/api/rest_v1/feed/onthisday/" in path:
        if lang not in ("en", "es", "fr"):
            return httpx.Response(404, json={"title": "Not found"})
        kind = path.split("/onthisday/")[1].split("/")[0]
        return httpx.Response(200, json={kind: OTD.get(kind, [])})
    if path != "/w/api.php":
        return httpx.Response(404)
    if params.get("list") == "random":
        title = "Konark Sun Temple" if lang == "en" else next((t for (lg, t) in ARTICLES if lg == lang), "x")
        return httpx.Response(200, json={"query": {"random": [{"id": 1, "ns": 0, "title": title}]}})
    if params.get("list") == "search":
        q = params.get("srsearch", "")
        limit = int(params.get("srlimit", 10))
        if q.startswith("morelike:"):
            base = q.split(":", 1)[1]
            hits = [t for (lg, t) in ARTICLES if lg == lang and t != base and not ARTICLES[(lg, t)].get("disambiguation")]
        else:
            words = q.lower().split()
            hits = [t for (lg, t) in ARTICLES if lg == lang
                    and (any(w in (t + " " + ARTICLES[(lg, t)]["text"]).lower() for w in words))]
        hits = hits[:limit]
        return httpx.Response(200, json={"query": {
            "searchinfo": {"totalhits": len(hits)},
            "search": [{"ns": 0, "title": t, "snippet": f"<span class=\"searchmatch\">{t}</span> is ...",
                        "wordcount": 900} for t in hits]}})
    if "titles" in params:
        asked = params["titles"]
        title, redirected = _find(lang, asked)
        query: dict = {}
        if redirected and params.get("redirects"):
            query["redirects"] = [{"from": asked, "to": title}]
        if not title:
            query["pages"] = [{"ns": 0, "title": asked, "missing": True}]
        else:
            query["pages"] = [_page(lang, title, params)]
        return httpx.Response(200, json={"batchcomplete": True, "query": query})
    return httpx.Response(400, json={"error": {"code": "badparams", "info": "unsupported in fake"}})


def transport(log: list | None = None) -> httpx.MockTransport:
    return httpx.MockTransport(lambda r: handler(r, log))
