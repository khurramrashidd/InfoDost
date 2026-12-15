"""InfoDost MCP server (official MCP Python SDK).

Ten read-only Wikipedia tools, one resource template and three prompts. The
same server is used three ways:

- stdio, for Claude Desktop, Claude Code, VS Code, Cursor:
      python mcp_server.py
- Streamable HTTP, if you host it yourself:
      python mcp_server.py --http --port 8000      ->  http://127.0.0.1:8000/mcp
- in-process, by the InfoDost web app's agent (see infodost/mcp_bridge.py)

The tools only fetch facts. The thinking is left to whichever AI calls them.
"""

from __future__ import annotations

import argparse
from typing import Annotated, Literal

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations
from pydantic import Field

from . import APP_NAME, APP_VERSION, REPO_URL, wiki
from . import languages as L
from .text import find_section, trim

LangCode = Annotated[
    str,
    Field(description="Wikipedia language code: en, hi, mr, bn, ta, te, ur, gu, kn, ml, pa, es or fr"),
]
ATTRIBUTION = "Text from Wikipedia, CC BY-SA 4.0"
READ_ONLY = ToolAnnotations(readOnlyHint=True, openWorldHint=True, idempotentHint=True)

INSTRUCTIONS = (
    "InfoDost gives you facts from Wikipedia in 13 languages (English, Hindi, Marathi, Bengali, Tamil, "
    "Telugu, Urdu, Gujarati, Kannada, Malayalam, Punjabi, Spanish, French). Start with get_summary or "
    "search_articles; use list_sections and get_section for detail instead of get_full_text when you can. "
    "When you use the facts, name the article and say the text is from Wikipedia (CC BY-SA 4.0)."
)


def _run(fn, *args, **kwargs):
    try:
        return fn(*args, **kwargs)
    except wiki.NotFound as exc:
        raise ToolError(str(exc)) from exc
    except wiki.WikiError as exc:
        raise ToolError(f"Wikipedia problem: {exc}") from exc
    except ValueError as exc:  # bad date, etc.
        raise ToolError(str(exc)) from exc


def _lang(code: str) -> str:
    code = (code or "en").strip().lower()
    if code not in L.LANGS:
        raise ToolError(f"Unsupported language '{code}'. Use one of: {', '.join(L.CODES)}.")
    return code


def build_server(log_level: str = "INFO") -> MCPServer:
    server = MCPServer(
        APP_NAME,
        log_level=log_level,
        title="InfoDost: Wikipedia in 13 languages",
        instructions=INSTRUCTIONS,
        website_url=REPO_URL,
        version=APP_VERSION,
    )

    @server.tool(annotations=READ_ONLY)
    def search_articles(
        query: Annotated[str, Field(description="Words to search for")],
        lang: LangCode = "en",
        limit: Annotated[int, Field(ge=1, le=20, description="How many results")] = 5,
    ) -> dict:
        """Search Wikipedia and return matching article titles with short snippets."""
        return _run(wiki.search, query, _lang(lang), limit)

    @server.tool(annotations=READ_ONLY)
    def get_summary(
        title: Annotated[str, Field(description="Article title or a topic; the best match is used")],
        lang: LangCode = "en",
    ) -> dict:
        """Lead summary of an article: description, intro text, image, map coordinates, categories.
        If the topic is ambiguous, 'disambiguation' is true and 'options' lists the choices."""
        data = _run(wiki.summary, title, _lang(lang))
        data["attribution"] = ATTRIBUTION
        return data

    @server.tool(annotations=READ_ONLY)
    def list_sections(title: Annotated[str, Field(description="Article title or topic")],
                      lang: LangCode = "en") -> dict:
        """Table of contents of an article: section numbers, titles, levels and word counts."""
        data = _run(wiki.full_text, title, _lang(lang))
        return {
            "title": data["title"], "lang": data["lang"], "url": data["url"],
            "words": data["words"], "reading_minutes": data["reading_minutes"],
            "sections": [{k: s[k] for k in ("index", "title", "level", "words")} for s in data["sections"]],
        }

    @server.tool(annotations=READ_ONLY)
    def get_section(
        title: Annotated[str, Field(description="Article title or topic")],
        section: Annotated[str, Field(description="Section number from list_sections, or its title")],
        lang: LangCode = "en",
        max_chars: Annotated[int, Field(ge=200, le=20000)] = 6000,
    ) -> dict:
        """Plain text of one section of an article."""
        data = _run(wiki.full_text, title, _lang(lang))
        found = find_section(data["sections"], section)
        if not found:
            names = ", ".join(f"{s['index']}: {s['title']}" for s in data["sections"][:40])
            raise ToolError(f"No section '{section}' in '{data['title']}'. Sections: {names}")
        return {"title": data["title"], "lang": data["lang"], "url": data["url"],
                "section": {"index": found["index"], "title": found["title"],
                            "text": trim(found["text"], max_chars), "words": found["words"]},
                "attribution": ATTRIBUTION}

    @server.tool(annotations=READ_ONLY)
    def get_full_text(
        title: Annotated[str, Field(description="Article title or topic")],
        lang: LangCode = "en",
        max_chars: Annotated[int, Field(ge=500, le=60000)] = 15000,
    ) -> dict:
        """Whole article as plain text with '== Section ==' headings (shortened to max_chars)."""
        data = _run(wiki.full_text, title, _lang(lang))
        return {"title": data["title"], "lang": data["lang"], "url": data["url"], "words": data["words"],
                "reading_minutes": data["reading_minutes"], "truncated": len(data["text"]) > max_chars,
                "text": trim(data["text"], max_chars), "attribution": ATTRIBUTION}

    @server.tool(annotations=READ_ONLY)
    def get_related(
        title: Annotated[str, Field(description="Article title or topic")],
        lang: LangCode = "en",
        limit: Annotated[int, Field(ge=1, le=20)] = 8,
    ) -> dict:
        """Articles on similar subjects, plus the first links found in the article."""
        rel = _run(wiki.related, title, _lang(lang), limit)
        lk = _run(wiki.links, rel["title"], lang, 40)
        rel["links"] = lk["links"]
        return rel

    @server.tool(annotations=READ_ONLY)
    def get_languages(
        title: Annotated[str, Field(description="Article title or topic")],
        lang: LangCode = "en",
        only_supported: Annotated[bool, Field(description="Only InfoDost's 13 languages")] = False,
    ) -> dict:
        """Which other Wikipedia languages have this article, with their titles and links."""
        data = _run(wiki.languages, title, _lang(lang))
        if only_supported:
            data["languages"] = [x for x in data["languages"] if x["in_app"]]
        return data

    @server.tool(annotations=READ_ONLY)
    def get_article_in_language(
        title: Annotated[str, Field(description="Article title or topic in from_lang")],
        from_lang: LangCode = "en",
        to_lang: LangCode = "hi",
    ) -> dict:
        """The same article from another language's Wikipedia (written by its own editors, not machine-translated)."""
        data = _run(wiki.in_language, title, _lang(from_lang), _lang(to_lang))
        data["attribution"] = ATTRIBUTION
        return data

    @server.tool(annotations=READ_ONLY)
    def on_this_day(
        month: Annotated[int | None, Field(ge=1, le=12, description="Month 1-12; empty = today")] = None,
        day: Annotated[int | None, Field(ge=1, le=31, description="Day 1-31; empty = today")] = None,
        kind: Literal["selected", "events", "births", "deaths", "holidays"] = "selected",
        lang: LangCode = "en",
        limit: Annotated[int, Field(ge=1, le=40)] = 10,
    ) -> dict:
        """What happened on a date: selected anniversaries, events, births, deaths or holidays."""
        return _run(wiki.on_this_day, month, day, kind, _lang(lang), limit)

    @server.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True, idempotentHint=False))
    def random_article(lang: LangCode = "en") -> dict:
        """A random article's summary, for discovery."""
        data = _run(wiki.random_article, _lang(lang))
        data["attribution"] = ATTRIBUTION
        return data

    @server.resource("wiki://{lang}/{title}", name="article", title="Wikipedia article (summary)",
                     description="Lead summary of a Wikipedia article as Markdown, e.g. wiki://hi/ताजमहल",
                     mime_type="text/markdown")
    def article(lang: str, title: str) -> str:
        data = _run(wiki.summary, title, _lang(lang))
        desc = f"*{data['description']}*\n\n" if data["description"] else ""
        return f"# {data['title']}\n\n{desc}{data['extract']}\n\nSource: {data['url']} ({ATTRIBUTION})"

    @server.prompt(title="Explain a topic simply")
    def explain_simply(topic: str, level: str = "student", lang: str = "en") -> str:
        """Explain a topic from Wikipedia for a 'kid', 'student' or 'expert', in any of the 13 languages."""
        return (f"Use the InfoDost tools to read the Wikipedia article about '{topic}' (language: {lang}). "
                f"Then explain it for a {level} in {L.name(lang)}: a short explanation, 3-5 key points, "
                f"one everyday analogy and up to 4 words to know. Use only facts from the article and name it.")

    @server.prompt(title="Quiz me")
    def quiz_me(topic: str, questions: int = 5, lang: str = "en") -> str:
        """Make a multiple-choice quiz from a Wikipedia article."""
        return (f"Use get_summary and get_section to read about '{topic}' on {L.name(lang)} Wikipedia. "
                f"Write {questions} multiple-choice questions (4 options each) in {L.name(lang)}, one at a "
                f"time; wait for my answer, then tell me if I was right and why, quoting the article.")

    @server.prompt(title="Compare two topics")
    def compare_topics(first: str, second: str, lang: str = "en") -> str:
        """Compare two Wikipedia topics side by side."""
        return (f"Use get_summary for '{first}' and '{second}' ({L.name(lang)} Wikipedia). Compare them in a "
                f"table (what they are, when, where, key numbers), then list similarities and differences. "
                f"Use only facts from the articles and name both.")

    return server


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="InfoDost MCP server (Wikipedia tools).")
    parser.add_argument("--http", action="store_true", help="serve Streamable HTTP instead of stdio")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args(argv)
    server = build_server()
    if args.http:
        print(f"InfoDost MCP server on http://{args.host}:{args.port}/mcp  (Ctrl+C to stop)", flush=True)
        server.run("streamable-http", host=args.host, port=args.port)
    else:
        server.run("stdio")


if __name__ == "__main__":
    main()
