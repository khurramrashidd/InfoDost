"""AI study helpers: explain simply, quiz, compare, translate.

Each one asks the free AI chain (see llm.py) and checks the reply. If every
AI is busy or off, a built-in rule version answers from the article itself,
so every button always gives a result."""

from __future__ import annotations

import random
import re
from collections.abc import Callable
from dataclasses import dataclass, field

from . import languages as L
from . import llm
from .text import first_sentences, parse_json, sentences, trim, useful_sections

LEVELS = {
    "kid": "a curious 10-year-old: very short sentences, everyday words, no jargon",
    "student": "a school or college student: clear and friendly, explain any hard term",
    "expert": "a busy professional: precise and dense, keep key numbers, dates and names",
}


@dataclass
class AIResult:
    content: object  # str (markdown) or dict / list
    provider: str  # pollinations / cloudflare / groq / gemini / rules
    notes: list[str] = field(default_factory=list)

    @property
    def by_ai(self) -> bool:
        return self.provider != "rules"


AllowCloud = Callable[[], bool] | None


# ------------------------------------------------------------------- context
def context(summary: dict, full: dict | None = None, budget: int = 4500) -> str:
    """Article text for the AI: title, description, lead, then sections until
    the budget is used."""
    parts = [f"Article: {summary['title']} ({L.name(summary['lang'])} Wikipedia)"]
    if summary.get("description"):
        parts.append(f"Description: {summary['description']}")
    parts.append(summary.get("extract", ""))
    text = "\n".join(parts)
    if full:
        for s in useful_sections(full.get("sections", []))[1:]:
            chunk = f"\n\n## {s['title']}\n{s['text']}"
            if len(text) + len(chunk) > budget:
                room = budget - len(text) - len(s["title"]) - 8
                if room > 300:
                    text += f"\n\n## {s['title']}\n" + trim(s["text"], room)
                break
            text += chunk
    return trim(text, budget)


def _in_script(target: str) -> Callable[[str], float]:
    script = L.get(target).script
    return lambda reply: L.script_share(reply, script)


def _language_ok(reply: str, target: str, minimum: float = 0.5) -> bool:
    return _in_script(target)(reply) >= minimum


# ----------------------------------------------------------- explain simply
def explain(summary: dict, full: dict | None, level: str = "student", target: str = "en",
            allow_cloud: AllowCloud = None) -> AIResult:
    level = level if level in LEVELS else "student"
    target = L.valid(target)
    lang_name = L.name(target)
    system = (
        "You explain Wikipedia articles simply and accurately. Use ONLY facts from the article text. "
        f"Write for {LEVELS[level]}. Write everything in {lang_name}. Use Markdown with exactly these parts:\n"
        "1. A short explanation (one paragraph, 3-5 sentences).\n"
        "2. A heading '### Key points' then 3-5 bullet points.\n"
        "3. A heading '### Think of it like' then one everyday analogy (1-2 sentences).\n"
        "4. A heading '### Words to know' then up to 4 bullets as '**word**: meaning'.\n"
        f"Translate the three headings into {lang_name}. Do not add a title. Do not invent facts."
    )
    user = f"Explain this article.\n\n{context(summary, full)}"

    def accept(reply: str) -> bool:
        return len(reply.strip()) > 120 and _language_ok(reply, target, 0.45)

    res = llm.complete(system, user, accept, max_tokens=900, allow_cloud=allow_cloud)
    if res and res.provider != "rules":
        return AIResult(res.text.strip(), res.provider, res.notes)
    return AIResult(explain_rules(summary, full, level), "rules", res.notes if res else [])


def explain_rules(summary: dict, full: dict | None, level: str = "student") -> str:
    lead = sentences(summary.get("extract", ""))
    if level == "kid":
        lead = sorted(lead[:5], key=len)[:2] or lead[:2]
        lead.sort(key=lambda s: summary.get("extract", "").find(s))
    else:
        lead = lead[: 3 if level == "student" else 5]
    out = [" ".join(lead) or summary.get("description", "")]
    points = []
    if full:
        for s in useful_sections(full.get("sections", []))[1:6]:
            first = first_sentences(s["text"], 1)
            if first:
                points.append(f"- **{s['title']}**: {trim(first, 220)}")
    if points:
        out.append("### Key points\n" + "\n".join(points))
    return "\n\n".join(out)


# ---------------------------------------------------------------------- quiz
def quiz(summary: dict, full: dict | None, count: int = 5, target: str = "en",
         allow_cloud: AllowCloud = None, seed: int | None = None) -> AIResult:
    count = max(3, min(int(count), 10))
    target = L.valid(target)
    lang_name = L.name(target)
    system = (
        "You write fair multiple-choice quizzes from a Wikipedia article. Use ONLY facts in the article. "
        f"Write in {lang_name}. Reply with JSON only, no other text, in this exact shape:\n"
        '{"questions": [{"question": "...", "options": ["...", "...", "...", "..."], "answer": 0, '
        '"explanation": "one sentence from the article that proves the answer"}]}\n'
        "Exactly 4 different options per question; 'answer' is the index (0-3) of the correct option. "
        "Mix easy and harder questions; no 'all of the above'."
    )
    user = f"Write {count} questions.\n\n{context(summary, full, 5000)}"
    holder: dict = {}

    def accept(reply: str) -> bool:
        qs = validate_quiz(parse_json(reply))
        if len(qs) >= min(3, count) and _language_ok(" ".join(q["question"] for q in qs), target, 0.45):
            holder["qs"] = qs
            return True
        return False

    res = llm.complete(system, user, accept, max_tokens=1800, allow_cloud=allow_cloud)
    rng = random.Random(seed)
    if res and res.provider != "rules" and holder.get("qs"):
        return AIResult(shuffle_options(holder["qs"][:count], rng), res.provider, res.notes)
    return AIResult(cloze_quiz(summary, full, count, rng), "rules", res.notes if res else [])


def validate_quiz(data) -> list[dict]:
    items = data.get("questions") if isinstance(data, dict) else data
    if not isinstance(items, list):
        return []
    good = []
    for q in items:
        if not isinstance(q, dict):
            continue
        question = str(q.get("question", "")).strip()
        options = [str(o).strip() for o in q.get("options", []) if str(o).strip()] \
            if isinstance(q.get("options"), list) else []
        answer = q.get("answer")
        if isinstance(answer, str) and not answer.strip().isdigit():
            answer = next((i for i, o in enumerate(options) if o.lower() == answer.strip().lower()), None)
        try:
            answer = int(answer)
        except (TypeError, ValueError):
            continue
        if not question or len(options) != 4 or len({o.lower() for o in options}) != 4 or not 0 <= answer < 4:
            continue
        good.append({"question": question, "options": options, "answer": answer,
                     "explanation": str(q.get("explanation", "")).strip()})
    return good


def shuffle_options(questions: list[dict], rng: random.Random) -> list[dict]:
    out = []
    for q in questions:
        order = list(range(4))
        rng.shuffle(order)
        out.append({**q, "options": [q["options"][i] for i in order], "answer": order.index(q["answer"])})
    return out


_YEAR = re.compile(r"\b(1[0-9]{3}|20[0-9]{2})\b")
_NUMBER = re.compile(r"\b\d[\d,.]*\d\b|\b\d\b")
_PROPER = re.compile(r"(?<![.!?]\s)(?<!^)\b([A-Z][a-z]+(?:\s+(?:of|de|la|the|and|al)?\s*[A-Z][a-z]+)*)\b")


def cloze_quiz(summary: dict, full: dict | None, count: int, rng: random.Random) -> list[dict]:
    """Fill-in-the-blank questions made from the article's own sentences
    (years, numbers, names), with other values from the article as wrong
    options. Used when no AI is available."""
    texts = [summary.get("extract", "")]
    if full:
        texts += [s["text"] for s in useful_sections(full.get("sections", []))[1:12]]
    pool = [s for t in texts for s in sentences(t) if 30 <= len(s) <= 320]
    title_words = {w.lower() for w in re.findall(r"\w+", summary.get("title", ""))}
    years = sorted({int(y) for s in pool for y in _YEAR.findall(s)})
    names = {n for s in pool for n in _PROPER.findall(s)
             if not ({w.lower() for w in n.split()} & title_words) and len(n) > 3}
    long_words = {w for s in pool for w in re.findall(r"\w{6,}", s) if w.lower() not in title_words}
    questions: list[dict] = []
    used: set[str] = set()
    for s in pool:
        if len(questions) >= count:
            break
        q = (_year_question(s, years, rng) or _name_question(s, names, rng)
             or _word_question(s, long_words, rng))
        if q and q["question"] not in used:
            used.add(q["question"])
            questions.append(q)
    return questions


def _make(sentence: str, answer: str, wrong: list[str], rng: random.Random) -> dict:
    blanked = sentence.replace(answer, "_____", 1)
    options = [answer] + wrong[:3]
    rng.shuffle(options)
    return {"question": blanked, "options": options, "answer": options.index(answer),
            "explanation": sentence}


def _year_question(sentence: str, years: list[int], rng: random.Random) -> dict | None:
    found = _YEAR.findall(sentence)
    if not found:
        return None
    year = int(found[0])
    others = [y for y in years if y != year and str(y) not in sentence]
    rng.shuffle(others)
    wrong = others[:3]
    for delta in (7, -12, 23, -31, 45, 3):
        if len(wrong) >= 3:
            break
        y = year + delta
        if y not in wrong and y != year and y <= 2100:
            wrong.append(y)
    return _make(sentence, str(year), [str(w) for w in wrong], rng)


def _name_question(sentence: str, names: set[str], rng: random.Random) -> dict | None:
    in_sentence = [n for n in names if n in sentence]
    if not in_sentence:
        return None
    answer = max(in_sentence, key=len)
    others = [n for n in names if n not in sentence and n != answer]
    if len(answer.split()) > 1:  # a full name: prefer other full names as wrong options
        multi = [n for n in others if len(n.split()) > 1]
        others = multi if len(multi) >= 3 else others
    if len(others) < 3:
        return None
    return _make(sentence, answer, rng.sample(sorted(others), 3), rng)


def _word_question(sentence: str, words: set[str], rng: random.Random) -> dict | None:
    in_sentence = [w for w in re.findall(r"\w{6,}", sentence) if w in words]
    if not in_sentence:
        return None
    answer = max(in_sentence, key=len)
    upper = answer[:1].isupper()
    others = sorted(w for w in words if w not in sentence and w.lower() != answer.lower()
                    and w[:1].isupper() == upper and not w.lower().endswith("ly"))
    if len(others) < 3:
        return None
    return _make(sentence, answer, rng.sample(others, 3), rng)


# ------------------------------------------------------------------- compare
def compare(a: dict, b: dict, target: str = "en", allow_cloud: AllowCloud = None) -> AIResult:
    target = L.valid(target)
    lang_name = L.name(target)
    system = (
        "You compare two Wikipedia topics fairly, using ONLY facts from the two article texts. "
        f"Write in {lang_name}. Reply with JSON only, in this shape:\n"
        '{"overview": "2-3 sentences", "rows": [{"aspect": "...", "a": "...", "b": "..."}], '
        '"similarities": ["..."], "differences": ["..."]}\n'
        "Give 4-7 rows (for example: what it is, when, where, size or numbers, known for). "
        "Use 'not stated' when an article does not say. 2-4 similarities and 2-4 differences."
    )
    user = (f"A = {a['title']}\n{context(a, None, 2200)}\n\n"
            f"B = {b['title']}\n{context(b, None, 2200)}")
    holder: dict = {}

    def accept(reply: str) -> bool:
        data = parse_json(reply)
        if not isinstance(data, dict):
            return False
        rows = [r for r in data.get("rows", []) if isinstance(r, dict) and r.get("aspect")]
        if len(rows) < 2 or not data.get("overview"):
            return False
        if not _language_ok(str(data.get("overview", "")), target, 0.45):
            return False
        holder["data"] = {
            "overview": str(data["overview"]).strip(),
            "rows": [{"aspect": str(r.get("aspect", "")), "a": str(r.get("a", "")), "b": str(r.get("b", ""))}
                     for r in rows][:8],
            "similarities": [str(x) for x in data.get("similarities", []) if str(x).strip()][:5],
            "differences": [str(x) for x in data.get("differences", []) if str(x).strip()][:5],
        }
        return True

    res = llm.complete(system, user, accept, max_tokens=1200, allow_cloud=allow_cloud)
    if res and res.provider != "rules" and holder.get("data"):
        return AIResult(holder["data"], res.provider, res.notes)
    return AIResult(compare_rules(a, b), "rules", res.notes if res else [])


def compare_rules(a: dict, b: dict, shared_links: list[str] | None = None) -> dict:
    def first(s: dict) -> str:
        return trim(first_sentences(s.get("extract", ""), 1), 260)

    shared_cats = sorted(set(a.get("categories", [])) & set(b.get("categories", [])))
    rows = [
        {"aspect": "Description", "a": a.get("description") or "-", "b": b.get("description") or "-"},
        {"aspect": "In one line", "a": first(a), "b": first(b)},
        {"aspect": "Intro length", "a": f"{a.get('intro_words', 0)} words", "b": f"{b.get('intro_words', 0)} words"},
        {"aspect": "On the map", "a": "Yes" if a.get("coordinates") else "No",
         "b": "Yes" if b.get("coordinates") else "No"},
    ]
    sims = [f"Both are in the category '{c}'." for c in shared_cats[:3]]
    if shared_links:
        sims.append("Both articles link to: " + ", ".join(shared_links[:8]) + ".")
    diffs = []
    if a.get("description") and b.get("description") and a["description"] != b["description"]:
        diffs.append(f"{a['title']}: {a['description']}. {b['title']}: {b['description']}.")
    only_a = sorted(set(a.get("categories", [])) - set(b.get("categories", [])))[:2]
    only_b = sorted(set(b.get("categories", [])) - set(a.get("categories", [])))[:2]
    if only_a:
        diffs.append(f"Only {a['title']} is in: {', '.join(only_a)}.")
    if only_b:
        diffs.append(f"Only {b['title']} is in: {', '.join(only_b)}.")
    return {"overview": f"{a['title']} and {b['title']}, side by side from their Wikipedia introductions.",
            "rows": rows, "similarities": sims, "differences": diffs}


# ----------------------------------------------------------------- translate
def translate(text: str, source: str, target: str, allow_cloud: AllowCloud = None) -> AIResult | None:
    """AI translation of a summary. None when no AI could do it (the caller
    then offers the article from the target language's own Wikipedia)."""
    source, target = L.valid(source), L.valid(target)
    if source == target or not text.strip():
        return AIResult(text, "rules")
    system = (f"Translate the user's text from {L.name(source)} to {L.name(target)}. Keep names, numbers and "
              "dates correct; write naturally for native readers. Reply with the translation only.")
    src = trim(text, 3000)

    def accept(reply: str) -> bool:
        return len(reply.strip()) > len(src) * 0.25 and _language_ok(reply, target, 0.55)

    res = llm.complete(system, src, accept, max_tokens=1600, allow_cloud=allow_cloud)
    if res and res.provider != "rules":
        return AIResult(res.text.strip(), res.provider, res.notes)
    return None
