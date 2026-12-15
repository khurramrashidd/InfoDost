"""The InfoDost agent: reads a question, picks MCP tools, calls them through a
real MCP client session, then writes an answer from what the tools returned.

Planning: obvious requests (on this day, random, languages, sections, related,
compare, "history of X", "what is X") are planned by built-in rules with no AI
call. Other questions go to the free AI chain for a JSON tool plan, with the
rules as fallback. Answering: the AI chain writes the answer from the tool
results; if every AI is busy, a rule-based answer is built from the results."""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import date

from . import languages as L
from . import llm, mcp_bridge
from .text import first_sentences, parse_json, trim

MAX_CALLS = 3

MONTHS = {m: i for i, m in enumerate(
    ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october",
     "november", "december"], 1)}
MONTHS.update({m[:3]: i for m, i in list(MONTHS.items())})
MONTHS.update({"जनवरी": 1, "फ़रवरी": 2, "फरवरी": 2, "मार्च": 3, "अप्रैल": 4, "मई": 5, "जून": 6, "जुलाई": 7,
               "अगस्त": 8, "सितंबर": 9, "सितम्बर": 9, "अक्टूबर": 10, "नवंबर": 11, "नवम्बर": 11, "दिसंबर": 12,
               "दिसम्बर": 12})
LANG_WORDS = {
    "english": "en", "hindi": "hi", "marathi": "mr", "bengali": "bn", "bangla": "bn", "tamil": "ta",
    "telugu": "te", "urdu": "ur", "gujarati": "gu", "kannada": "kn", "malayalam": "ml", "punjabi": "pa",
    "spanish": "es", "french": "fr", "हिंदी": "hi", "हिन्दी": "hi", "मराठी": "mr", "बंगाली": "bn", "तमिल": "ta",
    "तेलुगु": "te", "उर्दू": "ur", "गुजराती": "gu", "कन्नड़": "kn", "मलयालम": "ml", "पंजाबी": "pa",
}
SECTION_WORDS = ("history", "geography", "economy", "culture", "etymology", "climate", "architecture",
                 "early life", "career", "demographics", "biography", "education", "politics", "religion",
                 "legacy", "personal life", "death", "awards", "design", "construction")
PRONOUNS = {"it", "its", "he", "his", "she", "her", "they", "their", "them", "this", "that", "there",
            "iska", "uska", "iski", "uski", "inka", "unka", "यह", "वह", "इसका", "उसका", "इसकी", "उसकी", "इनका", "उनका"}

_Q_PREFIX = re.compile(
    r"^(please\s+)?(can you\s+|could you\s+)?(tell me (all )?about|tell me|what (is|are|was|were)|who (is|are|was|were)|"
    r"where (is|are|was)|when (is|was|were|did)|why (is|was|did)|how (is|was|did|does)|explain|describe|define|"
    r"summary of|summarise|summarize|give me|show me|search( for)?|find|look up|about|info on|information on)\s+",
    re.IGNORECASE)
_Q_SUFFIX = re.compile(
    r"\s*(\?|kya hai|kya tha|kaun hai|kaun tha|kaun the|ke baare mein( batao| bataiye| bataen)?|ke bare mein( batao)?|"
    r"क्या है|क्या था|कौन है|कौन था|कौन थे|कहाँ है|के बारे में( बताओ| बताइए| बताएं| बताएँ)?|बताओ|बताइए)\s*$",
    re.IGNORECASE)


@dataclass
class Plan:
    calls: list[tuple[str, dict]]
    by: str  # "rules" or a provider name
    intent: str = "lookup"
    answer_lang: str | None = None
    notes: list[str] = field(default_factory=list)


@dataclass
class Reply:
    text: str
    calls: list[mcp_bridge.ToolCall]
    plan_by: str
    answer_by: str
    topic: str | None = None
    notes: list[str] = field(default_factory=list)


# ------------------------------------------------------------------ helpers
def topic_of(question: str) -> str:
    q = " ".join(question.strip().split())
    for _ in range(3):
        q2 = _Q_SUFFIX.sub("", _Q_PREFIX.sub("", q)).strip(" .!?,:;\"'")
        if q2 == q:
            break
        q = q2
    q = re.sub(r"^(the|a|an)\s+", "", q, flags=re.IGNORECASE)
    return q.strip(" .!?,:;\"'")


def _mentions_pronoun(question: str) -> bool:
    words = {w.lower() for w in re.findall(r"\w+", question)}
    return bool(words & PRONOUNS)


def _named_language(question: str) -> str | None:
    q = question.lower()
    m = re.search(r"\b(?:in|into|to)\s+([a-z]+)\s*(?:language)?\s*\??$", q)
    if m and m.group(1) in LANG_WORDS:
        return LANG_WORDS[m.group(1)]
    for word, code in LANG_WORDS.items():
        if not word.isascii() and word in question and ("में" in question):
            return code
    return None


def _strip_language(question: str) -> str:
    return re.sub(r"\s+(?:in|into|to)\s+[a-z]+\s*(?:language)?\s*\??$", "", question, flags=re.IGNORECASE)


def _date_in(question: str) -> tuple[int, int] | None:
    q = question.lower()
    m = re.search(r"\b(\d{1,2})(?:st|nd|rd|th)?\s+(?:of\s+)?([a-z]+|[ऀ-ॿ]+)", q) or \
        re.search(r"\b([a-z]+)\s+(\d{1,2})(?:st|nd|rd|th)?\b", q)
    if not m:
        return None
    a, b = m.group(1), m.group(2)
    day, month = (a, b) if a.isdigit() else (b, a)
    month_no = MONTHS.get(month) or MONTHS.get(month[:3])
    if not month_no or not day.isdigit():
        return None
    try:
        date(2024, month_no, int(day))
    except ValueError:
        return None
    return month_no, int(day)


_LANG_FILLER = {"which", "what", "other", "how", "many", "languages", "language", "is", "are", "was", "it", "this",
                "available", "in", "on", "wikipedia", "does", "do", "have", "has", "exist", "exists", "written",
                "for", "of", "the", "article", "about", "there", "an", "a", "किन", "कितनी", "भाषाओं", "भाषा", "में",
                "है", "उपलब्ध", "का", "की", "के", "लेख"}


def _without(question: str, filler: set[str]) -> str:
    words = re.findall(r"[\w\-'’.]+", question)
    kept = [w for w in words if w.lower().strip(".") not in filler]
    return " ".join(kept).strip(" .")


# ----------------------------------------------------------------- planning
def rule_plan(question: str, lang: str, last_topic: str | None = None) -> Plan:
    """Plan without AI. intent 'lookup' with a long or odd question is a
    low-confidence plan; the others are confident."""
    q = question.strip()
    low = q.lower()
    guessed = L.guess(q)
    if guessed != "en" and L.get(guessed).script != L.get(lang).script:
        lang = guessed  # a question typed in Tamil script is looked up on Tamil Wikipedia, etc.
    target = _named_language(q)
    if target and target != lang:
        topic = topic_of(_strip_language(q)) or last_topic or ""
        if topic:
            return Plan([("get_article_in_language", {"title": topic, "from_lang": lang, "to_lang": target})],
                        "rules", "language", answer_lang=target)

    if re.search(r"on this day|today in history|this day in history|happened (today|on)|aaj ke din|"
                 r"आज के दिन|आज का दिन|इतिहास में आज|born on|died on", low):
        kind = "selected"
        if re.search(r"\bborn\b|birthday|जन्म", low):
            kind = "births"
        elif re.search(r"\bdied\b|death|मृत्यु|निधन", low):
            kind = "deaths"
        elif re.search(r"holiday|festival|त्योहार|त्यौहार|छुट्टी", low):
            kind = "holidays"
        args = {"kind": kind, "lang": lang, "limit": 8}
        when = _date_in(q)
        if when:
            args.update(month=when[0], day=when[1])
        return Plan([("on_this_day", args)], "rules", "on_this_day")

    if re.search(r"\brandom\b|surprise me|kuch bhi|कुछ भी|कोई भी लेख|any article", low):
        return Plan([("random_article", {"lang": lang})], "rules", "random")

    compare = re.search(r"(?:compare|difference between|differences between|तुलना करो|तुलना)\s+(.+?)\s+"
                        r"(?:and|with|vs\.?|versus|aur|और|से)\s+(.+)", q, re.IGNORECASE) or \
        re.search(r"^(.+?)\s+(?:vs\.?|versus)\s+(.+)$", q, re.IGNORECASE)
    if compare:
        a, b = topic_of(compare.group(1)), topic_of(compare.group(2))
        if a and b:
            return Plan([("get_summary", {"title": a, "lang": lang}), ("get_summary", {"title": b, "lang": lang})],
                        "rules", "compare")

    topic = topic_of(q)
    if (not topic or _mentions_pronoun(q)) and last_topic:
        topic = last_topic

    if re.search(r"(which|what|other|how many) languages?|languages? (is|are) (it|this)|"
                 r"किन भाषाओं|कितनी भाषाओं|भाषाओं में", low):
        t = _without(q, _LANG_FILLER) or topic
        t = last_topic if (_mentions_pronoun(q) and last_topic) else t
        return Plan([("get_languages", {"title": t, "lang": lang, "only_supported": False})], "rules", "languages")

    m = re.search(r"(?:sections?|table of contents|contents|outline)\s+(?:of|for|in)\s+(.+)", q, re.IGNORECASE)
    if m or re.search(r"विषय-सूची|खंड", q):
        t = topic_of(m.group(1)) if m else topic
        return Plan([("list_sections", {"title": t or topic, "lang": lang})], "rules", "sections")

    m = re.search(r"(?:related to|similar to|articles like|links (?:in|of|from))\s+(.+)", q, re.IGNORECASE)
    if m or re.search(r"संबंधित|मिलते-जुलते", q):
        t = topic_of(m.group(1)) if m else topic
        return Plan([("get_related", {"title": t or topic, "lang": lang, "limit": 8})], "rules", "related")

    m = re.search(r"\b(" + "|".join(SECTION_WORDS) + r")\s+of\s+(.+)", q, re.IGNORECASE)
    if m:
        t = topic_of(m.group(2))
        if (_mentions_pronoun(m.group(2)) or not t) and last_topic:
            t = last_topic
        return Plan([("get_summary", {"title": t, "lang": lang}),
                     ("get_section", {"title": t, "section": m.group(1).capitalize(), "lang": lang,
                                      "max_chars": 3500})], "rules", "section")

    if not topic:
        return Plan([], "rules", "empty")
    simple = len(topic.split()) <= 6 and not _mentions_pronoun(q) and "?" not in topic
    return Plan([("get_summary", {"title": topic, "lang": lang})], "rules", "lookup" if simple else "lookup_weak")


def _tool_menu() -> str:
    lines = []
    for t in mcp_bridge.list_tools():
        params = ", ".join(t.params)
        lines.append(f"- {t.name}({params}): {t.description[:220]}")
    return "\n".join(lines)


def ai_plan(question: str, lang: str, history: list[tuple[str, str]], allow_cloud=None) -> Plan | None:
    names = set(mcp_bridge.tool_names())
    system = (
        "You choose Wikipedia tools to answer a question. Available tools:\n" + _tool_menu() + "\n\n"
        f"Rules: at most {MAX_CALLS} calls. Use lang '{lang}' unless the question asks for another language "
        f"({', '.join(L.CODES)}). Prefer get_summary; use get_section for one part of an article (history, "
        "geography...); two get_summary calls to compare two things; resolve 'it/he/she' from the conversation. "
        'Reply with JSON only: {"calls": [{"tool": "get_summary", "args": {"title": "Taj Mahal", "lang": "en"}}]}'
    )
    convo = "\n".join(f"{role}: {trim(text, 300)}" for role, text in history[-4:])
    user = (f"Conversation so far:\n{convo}\n\n" if convo else "") + f"Question: {question}"
    holder: dict = {}

    def accept(reply: str) -> bool:
        data = parse_json(reply)
        calls = data.get("calls") if isinstance(data, dict) else data if isinstance(data, list) else None
        if not isinstance(calls, list):
            return False
        good = []
        for c in calls[:MAX_CALLS]:
            if not isinstance(c, dict) or c.get("tool") not in names:
                continue
            args = mcp_bridge.clean_args(c["tool"], c.get("args") if isinstance(c.get("args"), dict) else {})
            good.append((c["tool"], args))
        if good:
            holder["calls"] = good
            return True
        return False

    res = llm.complete(system, user, accept, max_tokens=300, allow_cloud=allow_cloud)
    if res and res.provider != "rules" and holder.get("calls"):
        return Plan(holder["calls"], res.provider, "ai", notes=res.notes)
    return None


def plan(question: str, lang: str, history: list[tuple[str, str]] | None = None, last_topic: str | None = None,
         allow_cloud=None) -> Plan:
    rules = rule_plan(question, lang, last_topic)
    if rules.intent not in ("lookup_weak", "empty"):
        return rules
    smart = ai_plan(question, lang, history or [], allow_cloud)
    if smart:
        return smart
    if rules.intent == "empty":
        return Plan([("search_articles", {"query": question[:200], "lang": lang, "limit": 5})], "rules", "search")
    return rules


# ---------------------------------------------------------------- answering
def _compact(calls: list[mcp_bridge.ToolCall], budget: int = 6500) -> str:
    drop = {"image", "image_full", "url", "wikidata", "size_bytes", "last_edited", "asked", "attribution"}
    items = []
    for c in calls:
        if not c.ok:
            items.append({"tool": c.tool, "args": c.args, "error": c.error})
            continue
        data = {k: v for k, v in (c.data or {}).items() if k not in drop}
        if "languages" in data and isinstance(data["languages"], list):
            data["languages"] = [f"{x['name']}: {x['title']}" for x in data["languages"][:40]]
        if "entries" in data:
            data["entries"] = [{"year": e.get("year"), "text": e.get("text")} for e in data["entries"]]
        items.append({"tool": c.tool, "args": c.args, "result": data})
    return trim(json.dumps(items, ensure_ascii=False), budget)


def ai_answer(question: str, calls: list[mcp_bridge.ToolCall], answer_lang: str,
              history: list[tuple[str, str]], allow_cloud=None) -> llm.TextResult | None:
    lang_name = L.name(answer_lang)
    system = (
        "You are InfoDost, a friendly guide to Wikipedia by Ibtidaa Tech. Answer the user's question using ONLY "
        f"the tool results below. Write in {lang_name}. Be clear and concise (under 180 words unless the user "
        "asks for more); use short paragraphs or bullets. Put the article titles you used in **bold**. If the "
        "results do not answer the question, say so plainly and suggest what to search instead. Never invent facts."
    )
    convo = "\n".join(f"{role}: {trim(text, 250)}" for role, text in history[-4:])
    user = (f"Conversation so far:\n{convo}\n\n" if convo else "") + \
        f"Question: {question}\n\nTool results (JSON):\n{_compact(calls)}"
    script = L.get(answer_lang).script

    def accept(reply: str) -> bool:
        return len(reply.strip()) > 20 and L.script_share(reply, script) >= 0.4

    return llm.complete(system, user, accept, max_tokens=700, allow_cloud=allow_cloud)


def rules_answer(calls: list[mcp_bridge.ToolCall]) -> str:
    parts: list[str] = []
    for c in calls:
        d = c.data or {}
        if not c.ok:
            parts.append(f"I could not get **{c.args.get('title') or c.args.get('query') or c.tool}**: {c.error}")
            continue
        if c.tool in ("get_summary", "random_article", "get_article_in_language"):
            head = f"**{d['title']}**" + (f" — {d['description']}" if d.get("description") else "")
            if d.get("disambiguation"):
                opts = ", ".join(d.get("options", [])[:12])
                parts.append(f"{head}\n\nThis name can mean several things: {opts}.")
            else:
                parts.append(f"{head}\n\n{first_sentences(d.get('extract', ''), 4)}\n\n[Read on Wikipedia]({d['url']})")
        elif c.tool == "search_articles":
            rows = [f"- **{r['title']}**: {trim(r['snippet'], 140)}" for r in d.get("results", [])]
            parts.append("Here is what I found:\n" + "\n".join(rows) if rows else "No articles matched.")
        elif c.tool == "list_sections":
            rows = [f"{'  ' * (s['level'] - 1)}{s['index']}. {s['title']}" for s in d.get("sections", [])[1:40]]
            parts.append(f"**{d['title']}** has {len(d.get('sections', [])) - 1} sections "
                         f"({d.get('reading_minutes', 0)} min read):\n" + "\n".join(rows))
        elif c.tool == "get_section":
            s = d.get("section", {})
            parts.append(f"**{d['title']} — {s.get('title')}**\n\n{trim(s.get('text', ''), 900)}")
        elif c.tool == "get_full_text":
            parts.append(f"**{d['title']}**\n\n{trim(d.get('text', ''), 900)}")
        elif c.tool == "get_related":
            rows = [f"- **{r['title']}**" for r in d.get("related", [])]
            parts.append(f"Articles related to **{d['title']}**:\n" + "\n".join(rows))
        elif c.tool == "get_languages":
            mine = [f"{x['name']} ({x['title']})" for x in d.get("languages", []) if x.get("in_app")]
            parts.append(f"**{d['title']}** is available in {d.get('count', 0)} other Wikipedia languages."
                         + (f" In InfoDost's languages: {', '.join(mine)}." if mine else ""))
        elif c.tool == "on_this_day":
            rows = [f"- **{e['year']}**: {e['text']}" if e.get("year") else f"- {e['text']}"
                    for e in d.get("entries", [])[:8]]
            head = f"On {date(2024, d['month'], d['day']).strftime('%d %B')}:"
            note = f"\n\n_{d['note']}_" if d.get("note") else ""
            parts.append(head + "\n" + "\n".join(rows) + note)
    return "\n\n".join(parts) or "I could not find anything for that. Try different words."


def topic_from(calls: list[mcp_bridge.ToolCall]) -> str | None:
    for c in calls:
        if c.ok and c.data and c.data.get("title") and c.tool not in ("on_this_day", "search_articles"):
            return c.data["title"]
    return None


def run(question: str, lang: str, answer_lang: str | None = None, history: list[tuple[str, str]] | None = None,
        last_topic: str | None = None, allow_cloud=None,
        on_step: Callable[[str, object], None] | None = None) -> Reply:
    history = history or []
    step = on_step or (lambda kind, payload: None)
    p = plan(question, lang, history, last_topic, allow_cloud)
    step("plan", p)
    calls = mcp_bridge.call_many(p.calls)
    # A lookup that failed: try a search so the user gets something useful.
    if p.calls and not any(c.ok for c in calls) and p.calls[0][0] != "search_articles":
        q = p.calls[0][1].get("title") or question
        calls += mcp_bridge.call_many([("search_articles", {"query": q, "lang": lang, "limit": 5})])
    step("calls", calls)
    answer_lang = L.valid(answer_lang or p.answer_lang or lang)
    notes = list(p.notes)
    res = ai_answer(question, calls, answer_lang, history, allow_cloud) if any(c.ok for c in calls) else None
    if res and res.provider != "rules":
        text, by = res.text.strip(), res.provider
    else:
        text, by = rules_answer(calls), "rules"
    if res:
        notes += res.notes
    return Reply(text=text, calls=calls, plan_by=p.by, answer_by=by, topic=topic_from(calls) or last_topic,
                 notes=notes)
