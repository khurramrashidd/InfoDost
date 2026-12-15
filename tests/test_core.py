"""Core logic: text helpers, languages, the Wikipedia client, the MCP server
(through a real MCP client session), the agent, AI helpers and exports."""

from __future__ import annotations

import json
import random

import pytest

from infodost import agent, ai, export, llm, mcp_bridge, wiki
from infodost import languages as L
from infodost.guard import UsageGuard
from infodost.text import find_section, parse_json, sentences, split_sections, strip_html, trim


# --------------------------------------------------------------------- text
def test_text_helpers():
    assert strip_html('<span class="searchmatch">Taj</span> &amp; more') == "Taj & more"
    assert sentences("One. Two! ताज है। اردو ہے۔ Three?") == ["One.", "Two!", "ताज है।", "اردو ہے۔", "Three?"]
    assert trim("word " * 100, 50).endswith("…") and len(trim("word " * 100, 50)) <= 52
    secs = split_sections("Lead text.\n\n== A ==\nAlpha.\n=== A1 ===\nSub.\n== B ==\nBeta.")
    assert [(s["title"], s["level"]) for s in secs] == [("Introduction", 1), ("A", 1), ("A1", 2), ("B", 1)]
    assert find_section(secs, "2")["title"] == "A1" and find_section(secs, "b")["text"] == "Beta."
    assert parse_json('Sure!\n```json\n{"a": [1, {"b": "x}"}]}\n```') == {"a": [1, {"b": "x}"}]}
    assert parse_json("no json here") is None


def test_languages():
    assert len(L.LANGS) == 13 and len(L.INDIAN) == 10
    assert L.guess("ताजमहल क्या है") == "hi" and L.guess("தாஜ் மகால்") == "ta" and L.guess("تاج محل") == "ur"
    assert L.guess("Taj Mahal") == "en" and L.valid("XX") == "en" and L.get("ur").rtl
    assert L.script_share("ಕನ್ನಡ", "Kannada") == 1.0


# --------------------------------------------------------------------- wiki
def test_summary_redirect_image_map_categories(fake_wikipedia):
    s = wiki.summary("taj", "en")
    assert s["title"] == "Taj Mahal" and s["description"].startswith("Mausoleum")
    assert s["coordinates"] == {"lat": 27.175, "lon": 78.0421} and s["image"].endswith("taj.jpg")
    assert "Mughal architecture" in s["categories"] and not s["disambiguation"]
    ua = fake_wikipedia[0].headers["User-Agent"]
    assert ua.startswith("InfoDost/") and "ibtidaatech@gmail.com" in ua


def test_cache_avoids_repeat_requests(fake_wikipedia):
    wiki.summary("Taj Mahal", "en")
    n = len(fake_wikipedia)
    wiki.summary("Taj Mahal", "en")
    assert len(fake_wikipedia) == n


def test_search_fallback_and_not_found():
    assert wiki.summary("Ganga", "en")["title"] == "Ganges"  # redirect
    assert wiki.resolve("sun temple konark", "en") == "Konark Sun Temple"  # search fallback
    with pytest.raises(wiki.NotFound):
        wiki.summary("zzzz qqqq", "en")


def test_disambiguation_has_options():
    s = wiki.summary("Mercury", "en")
    assert s["disambiguation"] and "Mercury (planet)" in s["options"]


def test_full_text_languages_related_random():
    f = wiki.full_text("Taj Mahal", "en")
    assert f["words"] > 100 and f["reading_minutes"] == 1 and f["sections"][1]["title"] == "History"
    langs = wiki.languages("Taj Mahal", "en")
    assert [x["lang"] for x in langs["languages"]][:3] == ["hi", "ur", "fr"] and langs["count"] == 4
    assert wiki.in_language("Taj Mahal", "en", "hi")["title"] == "ताजमहल"
    with pytest.raises(wiki.NotFound):
        wiki.in_language("Yamuna", "en", "ta")
    assert "Taj Mahal" not in [r["title"] for r in wiki.related("Taj Mahal", "en")["related"]]
    assert wiki.random_article("en")["title"] == "Konark Sun Temple"


def test_on_this_day_falls_back_to_english():
    d = wiki.on_this_day(1, 26, "selected", "ta")
    assert d["lang"] == "en" and d["asked_lang"] == "ta" and "Tamil" in d["note"]
    assert d["entries"][0]["year"] == 1950 and d["entries"][0]["pages"][0]["title"] == "Republic Day (India)"
    assert wiki.on_this_day(1, 26, "births", "en")["entries"][0]["year"] == 1925
    with pytest.raises(ValueError):
        wiki.on_this_day(2, 30)


# ---------------------------------------------------------------------- mcp
def test_mcp_lists_tools_resource_prompts():
    names = mcp_bridge.tool_names()
    assert len(names) == 10 and {"get_summary", "on_this_day", "get_article_in_language"} <= set(names)
    info = {t.name: t for t in mcp_bridge.list_tools()}
    assert info["get_summary"].read_only and "lang" in info["get_summary"].params
    assert info["on_this_day"].schema["properties"]["kind"]["enum"][0] == "selected"
    extra = mcp_bridge.extras()
    assert extra["resources"][0]["uri"] == "wiki://{lang}/{title}"
    assert [p["name"] for p in extra["prompts"]] == ["explain_simply", "quiz_me", "compare_topics"]


def test_mcp_tool_calls_and_errors():
    calls = mcp_bridge.call_many([
        ("get_section", {"title": "Taj Mahal", "section": "architecture"}),
        ("list_sections", {"title": "Taj Mahal"}),
        ("get_full_text", {"title": "Taj Mahal", "max_chars": 500}),
        ("get_languages", {"title": "Taj Mahal", "only_supported": True}),
        ("get_summary", {"title": "Taj Mahal", "lang": "xx"}),
        ("get_section", {"title": "Taj Mahal", "section": "Cuisine"}),
        ("no_such_tool", {}),
    ])
    sec, toc, full, langs, bad_lang, bad_sec, unknown = calls
    assert sec.ok and sec.data["section"]["title"] == "Architecture" and "CC BY-SA" in sec.data["attribution"]
    assert toc.ok and toc.data["sections"][1] == {"index": 1, "title": "History", "level": 1, "words": 43}
    assert full.ok and full.data["truncated"] and len(full.data["text"]) <= 502
    assert langs.ok and {x["lang"] for x in langs.data["languages"]} == {"hi", "ur", "fr"}
    assert not bad_lang.ok and "Unsupported language" in bad_lang.error
    assert not bad_sec.ok and "History" in bad_sec.error
    assert not unknown.ok and "Unknown tool" in unknown.error


def test_mcp_resource_and_prompt():
    import asyncio

    from mcp import Client

    async def go():
        async with Client(mcp_bridge.server()) as c:
            res = await c.read_resource("wiki://en/Taj%20Mahal")
            prompt = await c.get_prompt("explain_simply", {"topic": "Taj Mahal", "level": "kid", "lang": "hi"})
            return res.contents[0].text, prompt.messages[0].content.text

    md, prompt = asyncio.run(go())
    assert md.startswith("# Taj Mahal") and "CC BY-SA 4.0" in md
    assert "Hindi" in prompt and "kid" in prompt


def test_clean_args_drops_unknown():
    assert mcp_bridge.clean_args("get_summary", {"title": "X", "lang": "hi", "color": "red", "x": None}) == \
        {"title": "X", "lang": "hi"}


# -------------------------------------------------------------------- agent
@pytest.mark.parametrize("question,tool,args", [
    ("What is the Taj Mahal?", "get_summary", {"title": "Taj Mahal"}),
    ("ताजमहल क्या है?", "get_summary", {"title": "ताजमहल", "lang": "hi"}),
    ("taj mahal ke baare mein batao", "get_summary", {"title": "taj mahal"}),
    ("Who was born on 15 August?", "on_this_day", {"kind": "births", "month": 8, "day": 15}),
    ("Surprise me", "random_article", {}),
    ("Which languages is Taj Mahal available in?", "get_languages", {"title": "Taj Mahal"}),
    ("sections of India", "list_sections", {"title": "India"}),
    ("Tell me about Taj Mahal in Hindi", "get_article_in_language", {"to_lang": "hi"}),
    ("history of Delhi", "get_summary", {"title": "Delhi"}),
])
def test_rule_plans(question, tool, args):
    p = agent.rule_plan(question, "en")
    assert p.calls[0][0] == tool
    for k, v in args.items():
        assert p.calls[0][1][k] == v


def test_follow_up_uses_last_topic_and_compare():
    p = agent.rule_plan("history of it", "en", last_topic="Qutub Minar")
    assert p.calls[1] == ("get_section", {"title": "Qutub Minar", "section": "History", "lang": "en",
                                          "max_chars": 3500})
    p = agent.rule_plan("Compare Ganga and Yamuna", "en")
    assert [c[1]["title"] for c in p.calls] == ["Ganga", "Yamuna"]


def test_agent_offline_answers_from_tools():
    r = agent.run("What is the Taj Mahal?", "en")
    assert r.plan_by == "rules" and r.answer_by == "rules" and r.topic == "Taj Mahal"
    assert "**Taj Mahal**" in r.text and r.calls[0].ok
    r = agent.run("When was it finished?", "en", last_topic="Taj Mahal")
    assert r.calls[0].args["title"] == "Taj Mahal"
    r = agent.run("What is zzzz qqqq?", "en")  # lookup fails -> search fallback
    assert [c.tool for c in r.calls] == ["get_summary", "search_articles"]


def test_agent_with_ai_plan_and_answer(scripted_ai):
    replies, _seen = scripted_ai

    def planner(system, user):
        if "choose Wikipedia tools" in system:
            return '{"calls": [{"tool": "get_section", "args": {"title": "Taj Mahal", "section": "History", ' \
                   '"lang": "en", "bogus": 1}}]}'

    def answerer(system, user):
        if "You are InfoDost" in system:
            assert "1648" in user  # tool results reached the answer step
            return "The **Taj Mahal** was completed in 1648."

    replies += [planner, answerer]
    r = agent.run("Why did building the famous tomb in Agra take so many years to finish?", "en")
    assert r.plan_by == "pollinations" and r.answer_by == "pollinations"
    assert r.calls[0].tool == "get_section" and "bogus" not in r.calls[0].args
    assert r.text.startswith("The **Taj Mahal**")


def test_agent_answer_language_check(scripted_ai):
    replies, _ = scripted_ai
    replies.append(lambda s, u: "English only reply that should be rejected for Hindi." if "InfoDost" in s else None)
    r = agent.run("What is the Taj Mahal?", "en", answer_lang="hi")
    assert r.answer_by == "rules" and any("not usable" in n for n in r.notes)


# ----------------------------------------------------------------------- ai
def _taj():
    return wiki.summary("Taj Mahal", "en"), wiki.full_text("Taj Mahal", "en")


def test_explain_rules_and_ai(scripted_ai):
    s, f = _taj()
    replies, seen = scripted_ai
    off = ai.explain_rules(s, f, "kid")
    assert "### Key points" in off and "History" in off
    replies.append(lambda sys_, u: "ताजमहल आगरा में एक सुंदर मक़बरा है। " * 8 if "Hindi" in sys_ else None)
    res = ai.explain(s, f, "kid", "hi")
    assert res.provider == "pollinations" and res.content.startswith("ताजमहल")
    assert "10-year-old" in seen[-1][0] and "Article: Taj Mahal" in seen[-1][1]


def test_quiz_ai_validated_and_shuffled(scripted_ai):
    s, f = _taj()
    replies, _ = scripted_ai
    good = {"question": "Who commissioned the Taj Mahal?", "options": ["Shah Jahan", "Akbar", "Babur", "Humayun"],
            "answer": 0, "explanation": "It was commissioned by Shah Jahan."}
    bad = {"question": "Broken", "options": ["a", "a", "b", "c"], "answer": 0}
    replies.append(lambda sys_, u: "```json\n" + json.dumps({"questions": [good, bad, good | {"question": "Q2?"},
                                                                         good | {"question": "Q3?"}]}) + "\n```")
    res = ai.quiz(s, f, 3, "en", seed=7)
    assert res.provider == "pollinations" and len(res.content) == 3
    for q in res.content:
        assert q["options"][q["answer"]] == "Shah Jahan"


def test_quiz_rules_cloze():
    s, f = _taj()
    res = ai.quiz(s, f, 5, "en", seed=1)
    assert res.provider == "rules" and len(res.content) >= 4
    for q in res.content:
        assert "_____" in q["question"] and len(set(q["options"])) == 4
        assert q["options"][q["answer"]] in q["explanation"]


def test_compare_ai_and_rules(scripted_ai):
    a, b = wiki.summary("Ganga", "en"), wiki.summary("Yamuna", "en")
    rules = ai.compare_rules(a, b, ["Himalayas"])
    assert rules["rows"][0]["a"] == "Major river in South Asia" and any("Himalayas" in x for x in rules["similarities"])
    assert any("Rivers of India" in x for x in rules["similarities"])
    replies, _ = scripted_ai
    replies.append(lambda sys_, u: json.dumps({"overview": "Two great rivers of north India.",
                                               "rows": [{"aspect": "Length", "a": "2,525 km", "b": "1,376 km"},
                                                        {"aspect": "Source", "a": "Himalayas", "b": "Yamunotri"}],
                                               "similarities": ["Both are sacred"], "differences": ["Length"]}))
    res = ai.compare(a, b, "en")
    assert res.provider == "pollinations" and res.content["rows"][0]["a"] == "2,525 km"


def test_translate_needs_target_script(scripted_ai):
    replies, _ = scripted_ai
    assert ai.translate("Hello there friend, this is long enough.", "en", "ta") is None  # every AI busy
    replies.append(lambda s, u: "Still English, so not a Tamil translation at all.")
    assert ai.translate("Hello there friend, this is long enough.", "en", "ta") is None
    replies.insert(0, lambda s, u: "வணக்கம் நண்பரே, இது போதுமான நீளம்.")
    res = ai.translate("Hello there friend, this is long enough.", "en", "ta")
    assert res and res.content.startswith("வணக்கம்")


def test_offline_mode_skips_ai():
    assert llm.complete("s", "u", lambda r: True) is None


def test_strip_ads():
    text = "Real answer here with enough words.\n\n---\n\n**Sponsor**\nBuy things at example.com"
    assert llm.strip_ads(text) == "Real answer here with enough words."
    keep = "Intro paragraph that is long enough.\n\n---\n\nSecond part of a real answer."
    assert llm.strip_ads(keep) == keep


def test_pollinations_keyless_post_then_get(monkeypatch):
    import httpx

    from infodost import net

    seen = []

    def handler(request):
        seen.append((request.method, request.url.host, request.url.path))
        if request.method == "POST":
            return httpx.Response(500, text="down")
        return httpx.Response(200, text="Hello from GET")

    monkeypatch.setattr(llm, "client", lambda transport=None: httpx.Client(transport=httpx.MockTransport(handler)))
    monkeypatch.setattr(llm, "POLLINATIONS_GATE", net.Gate(sleep=lambda s: None))
    assert llm.pollinations_chat("sys", "x" * 9000, 100) == "Hello from GET"
    assert seen[0] == ("POST", "text.pollinations.ai", "/openai") and seen[1][0] == "GET"
    assert len(seen[1][2]) < 4000  # long prompt shortened to fit the URL


# ------------------------------------------------------------------- export
ITEMS = [
    {"title": "Taj Mahal", "lang": "en", "url": "https://en.wikipedia.org/wiki/Taj_Mahal",
     "description": "Mausoleum in Agra", "extract": "The Taj Mahal is a mausoleum. Cost: $1 million.", "note": "Visit!"},
    {"title": "ताजमहल", "lang": "hi", "url": "https://hi.wikipedia.org/wiki/ताजमहल", "description": "",
     "extract": "ताजमहल भारत के आगरा शहर में स्थित है।", "note": "हिन्दी नोट"},
    {"title": "تاج محل", "lang": "ur", "url": "https://ur.wikipedia.org/wiki/تاج_محل", "description": "",
     "extract": "تاج محل آگرہ میں واقع ہے۔", "note": ""},
    {"title": "தாஜ் மகால்", "lang": "ta", "url": "https://ta.wikipedia.org/wiki/x", "description": "",
     "extract": "தாஜ் மகால் ஆக்ராவில் உள்ளது.", "note": ""},
]


def test_exports():
    md = export.reading_list_markdown(ITEMS)
    assert md.startswith("# My InfoDost reading list") and "> **My note:** Visit!" in md and "CC BY-SA 4.0" in md
    pdf = export.reading_list_pdf(ITEMS)
    assert pdf[:5] == b"%PDF-" and len(pdf) > 5000
    assert b"NotoSansTamil" in pdf and b"NotoNaskhArabic" in pdf
    qs = [{"question": "Q?", "options": ["a", "b", "c", "d"], "answer": 2, "explanation": "Because."}]
    qmd = export.quiz_markdown("Taj Mahal", qs)
    assert "- C. c" in qmd and "1. C. c — Because." in qmd


def test_guard_limits():
    now = [1000.0]
    g = UsageGuard(limits={"ai": 2, "wiki": 5}, daily={"cloud_text": 1}, clock=lambda: now[0])
    assert g.try_use("v", "ai") and g.try_use("v", "ai") and not g.try_use("v", "ai")
    assert g.remaining("v", "ai") == 0 and g.remaining("other", "ai") == 2
    now[0] += 3601
    assert g.try_use("v", "ai")
    assert g.allow_daily("cloud_text") and not g.allow_daily("cloud_text")


def test_cloze_handles_hindi():
    s, f = wiki.summary("ताजमहल", "hi"), wiki.full_text("ताजमहल", "hi")
    qs = ai.cloze_quiz(s, f, 3, random.Random(3))
    assert qs and all(len(set(q["options"])) == 4 for q in qs)


def test_stdio_server_starts_and_lists_tools():
    """The real `python mcp_server.py` over stdio, as Claude Desktop runs it."""
    import asyncio
    import sys

    from mcp import Client, StdioServerParameters

    from conftest import ROOT

    async def go():
        params = StdioServerParameters(command=sys.executable, args=[str(ROOT / "mcp_server.py")])
        async with Client(params) as c:
            return [t.name for t in (await c.list_tools()).tools]

    assert len(asyncio.run(go())) == 10
