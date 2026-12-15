"""Small text helpers shared by the Wikipedia client, the AI fallbacks and the
exports."""

from __future__ import annotations

import html
import json
import re

WORDS_PER_MINUTE = 200
_TAG = re.compile(r"<[^>]+>")
_HEADING = re.compile(r"^(={2,6})\s*(.+?)\s*\1\s*$", re.MULTILINE)
_SENTENCE_END = re.compile(r"(?<=[.!?।॥۔])\s+|(?<=[.!?।॥۔])(?=[\"'”’)]?\s)")


def strip_html(value: str) -> str:
    return html.unescape(_TAG.sub("", value or "")).strip()


def word_count(text: str) -> int:
    return len((text or "").split())


def reading_minutes(words: int) -> int:
    return max(1, round(words / WORDS_PER_MINUTE)) if words else 0


def clean(text: str) -> str:
    """Tidy plain text from Wikipedia: collapse blank lines and spaces."""
    text = (text or "").replace(" ", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def sentences(text: str) -> list[str]:
    parts = [p.strip() for p in _SENTENCE_END.split(clean(text).replace("\n", " ")) if p and p.strip()]
    return [p for p in parts if len(p) > 1]


def first_sentences(text: str, n: int = 3) -> str:
    return " ".join(sentences(text)[:n])


def trim(text: str, limit: int) -> str:
    """Cut at a sentence or word boundary near `limit` characters."""
    text = text or ""
    if len(text) <= limit:
        return text
    cut = text[:limit]
    for mark in (". ", "। ", "۔ ", "\n", " "):
        pos = cut.rfind(mark)
        if pos > limit * 0.6:
            return cut[: pos + 1].rstrip() + " …"
    return cut.rstrip() + " …"


SKIP_SECTIONS = {
    "references", "external links", "see also", "notes", "further reading", "bibliography",
    "sources", "citations", "footnotes", "explanatory notes", "works cited",
    "संदर्भ", "सन्दर्भ", "बाहरी कड़ियाँ", "इन्हें भी देखें", "टीका टिप्पणी", "संदर्भ ग्रंथ",
    "références", "liens externes", "voir aussi", "notes et références",
    "referencias", "enlaces externos", "véase también", "notas",
}


def split_sections(full_text: str, intro_title: str = "Introduction") -> list[dict]:
    """Split TextExtracts output (exsectionformat=wiki, '== Heading ==') into
    sections: [{index, title, level, text, words}]. Index 0 is the lead."""
    text = clean(full_text)
    sections: list[dict] = []
    matches = list(_HEADING.finditer(text))
    lead_end = matches[0].start() if matches else len(text)
    sections.append({"index": 0, "title": intro_title, "level": 1, "text": text[:lead_end].strip()})
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        sections.append({
            "index": i + 1,
            "title": m.group(2).strip(),
            "level": len(m.group(1)) - 1,
            "text": text[m.end():end].strip(),
        })
    for s in sections:
        s["words"] = word_count(s["text"])
    return sections


def useful_sections(sections: list[dict]) -> list[dict]:
    return [s for s in sections if s["text"] and s["title"].strip().lower() not in SKIP_SECTIONS]


def find_section(sections: list[dict], wanted: str | int) -> dict | None:
    """Find a section by number or by (partial, case-insensitive) title."""
    if isinstance(wanted, int) or (isinstance(wanted, str) and wanted.strip().isdigit()):
        idx = int(wanted)
        return next((s for s in sections if s["index"] == idx), None)
    key = str(wanted).strip().lower()
    if not key:
        return None
    exact = next((s for s in sections if s["title"].lower() == key), None)
    if exact:
        return exact
    return next((s for s in sections if key in s["title"].lower()), None)


def parse_json(text: str):
    """Pull the first JSON object or array out of an AI reply (handles ```json
    fences and chatter around it). Returns None when nothing parses."""
    if not text:
        return None
    text = text.strip()
    fence = re.search(r"```(?:json)?\s*(.+?)```", text, re.DOTALL)
    if fence:
        text = fence.group(1).strip()
    for opener, closer in (("{", "}"), ("[", "]")):
        start = text.find(opener)
        while start != -1:
            depth, in_str, esc = 0, False, False
            for i in range(start, len(text)):
                ch = text[i]
                if in_str:
                    if esc:
                        esc = False
                    elif ch == "\\":
                        esc = True
                    elif ch == '"':
                        in_str = False
                    continue
                if ch == '"':
                    in_str = True
                elif ch == opener:
                    depth += 1
                elif ch == closer:
                    depth -= 1
                    if depth == 0:
                        try:
                            return json.loads(text[start:i + 1])
                        except json.JSONDecodeError:
                            break
            start = text.find(opener, start + 1)
    return None


def slug(value: str, limit: int = 60) -> str:
    value = re.sub(r"[^\w\s-]", "", value or "", flags=re.UNICODE).strip()
    value = re.sub(r"[\s_-]+", "_", value)
    return (value[:limit] or "infodost").strip("_")
