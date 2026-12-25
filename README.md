# InfoDost

**Your friendly guide to Wikipedia in 13 languages, with a real MCP server for AI agents.**
A product of [Ibtidaa Tech](https://ibtidaatech.com) · *From Beginning to Impact*

**Live app:** https://infodost.streamlit.app

InfoDost ("info friend") lets anyone read, hear, translate, compare and learn from Wikipedia in English, Hindi,
Marathi, Bengali, Tamil, Telugu, Urdu, Gujarati, Kannada, Malayalam, Punjabi, Spanish and French. The same
Wikipedia tools are published as a **Model Context Protocol (MCP) server**, so Claude Desktop, Claude Code,
VS Code, Cursor or any MCP app can use them too.

It is free, needs no sign-up, and keeps working when every AI service is busy (built-in rules take over).

> InfoDost is the upgraded version of [MCP Wikipedia Agent](https://github.com/khurramrashidd/mcp-wikipedia-agent)
> (Flask), which still runs at https://mcp-wikipedia-agent.onrender.com.

---

## Features

**Explore**
- Search any of the 13 Wikipedias; "Did you mean" suggestions; ambiguous names show a list of choices
- Article view: description, lead image, summary, all sections, categories, word count and reading time
- Related articles and links, the same article in other languages (open it in one click)
- Map of the place (for articles with coordinates)
- Read aloud in the article's language (browser voices, free)
- Translate: the target language's own Wikipedia article, or a free AI translation
- Download the summary as Markdown

**Ask the agent**
- Chat in English, Hindi, Hinglish or any of the 13 languages; voice input in Chrome / Edge
- The agent chooses MCP tools, calls them through a real MCP client session, and answers only from Wikipedia
- "How I answered" shows every tool call, its arguments and timing
- Understands follow-ups ("When was it built?"), dates ("Who was born on 15 August?"), comparisons, sections
  ("history of Hyderabad"), languages, and "surprise me"
- Answer in any of the 13 languages; read the answer aloud

**Learn**
- Explain simply at three levels: *Like I'm 10*, *Student*, *Expert*, in any of the 13 languages
- Quiz: 3-10 multiple-choice questions from the article, instant scoring with explanations, download as Markdown
- With no AI available, a fill-in-the-blank quiz is built from the article's own sentences

**Compare** two topics side by side: images, summaries, an AI comparison table, similarities and differences.

**Discover**: *On this day* for any date (highlights, events, births, deaths, holidays) and random articles.

**Reading list**: save articles, add notes, export as **PDF** (Indian scripts shaped correctly with HarfBuzz and
Noto fonts, Urdu right-to-left) or Markdown.

**Interface** in English and Hindi, Ibtidaa Tech branding, works on phones.

---

## The MCP server

Built with the official [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk) (v2). Read-only
tools, no key needed.

| Tool | What it does |
|---|---|
| `search_articles` | Search Wikipedia, with snippets |
| `get_summary` | Lead summary, description, image, coordinates, categories; disambiguation options |
| `list_sections` | Table of contents with word counts |
| `get_section` | Text of one section (by number or title) |
| `get_full_text` | Whole article as plain text (length-limited) |
| `get_related` | Similar articles and links |
| `get_languages` | Which Wikipedias have the article |
| `get_article_in_language` | The same article from another language's Wikipedia |
| `on_this_day` | Anniversaries, events, births, deaths, holidays for a date |
| `random_article` | A random article |

Also a resource template `wiki://{lang}/{title}` and three prompts: `explain_simply`, `quiz_me`, `compare_topics`.

### Connect it (Windows paths; change them to your folder)

First set it up once:

```cmd
git clone https://github.com/khurramrashidd/InfoDost.git
cd InfoDost
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

**Claude Desktop**: Settings > Developer > Edit Config, add:

```json
{
  "mcpServers": {
    "infodost": {
      "command": "C:\\path\\to\\InfoDost\\.venv\\Scripts\\python.exe",
      "args": ["C:\\path\\to\\InfoDost\\mcp_server.py"]
    }
  }
}
```

**Claude Code**:

```cmd
claude mcp add infodost -- C:\path\to\InfoDost\.venv\Scripts\python.exe C:\path\to\InfoDost\mcp_server.py
```

**VS Code**: the repo ships `.vscode/mcp.json`. Open the folder, open Copilot Chat in Agent mode and start
`infodost` from the tools list. (On macOS / Linux change `.venv/Scripts/python.exe` to `.venv/bin/python`.)

**Cursor**: Settings > MCP > Add new server, same JSON as Claude Desktop.

**HTTP + MCP Inspector**:

```cmd
python mcp_server.py --http --port 8000
npx @modelcontextprotocol/inspector
```

Then connect the Inspector to `http://127.0.0.1:8000/mcp` (Streamable HTTP).

The web app's MCP page lists the tools live and lets you run any of them from a form.

---

## UN Sustainable Development Goals

**SDG 4 – Quality Education.** InfoDost explains any Wikipedia topic at three levels and makes instant quizzes,
in 13 languages, so students and self-learners can study for free, in the language they think in.

**SDG 16.10 – Public access to information.** Target 16.10 asks for public access to information. InfoDost opens
Wikipedia in 10 Indian languages, reads articles aloud for people who prefer listening, and shows each language's
own articles (written by native editors) before any machine translation.

**SDG 9 – Industry, Innovation and Infrastructure.** An MCP server and a no-key AI chain show how a small
team can build reliable AI tools on free infrastructure, and let other developers plug Wikipedia into their agents.

---

## Free AI, in this order

| # | Service | Key | Used for |
|---|---|---|---|
| 1 | Pollinations | none (optional free key) | agent, explain, quiz, compare, translate |
| 2 | Cloudflare Workers AI (Llama 3.1 8B) | free account ID + token | fallback |
| 3 | Groq (gpt-oss-20b) | free key | fallback |
| 4 | Gemini (Flash) | free key | fallback |
| 5 | Built-in rules | none | always works: rule-based agent, cloze quiz, summary-based explanations |

Services without a key are skipped. Every AI reply is checked (valid JSON, right language and script) before it is
used. Limits protect the free tiers: 40 AI answers per visitor per hour and 800 keyed AI calls per day for the app.

Wikipedia itself needs no key. Responses are cached for an hour and every request sends a descriptive User-Agent,
as the Wikimedia API policy asks.

---

## How it works

```text
You (web app) ──> InfoDost agent ──MCP session──> InfoDost MCP server ──> Wikipedia (13 languages)
                       │                                 ^
                       └──> free AI chain                └── Claude Desktop / Claude Code / VS Code / Cursor
                            (plan + answer)                  (stdio or Streamable HTTP)
```

Obvious requests (dates, random, languages, sections, comparisons, "what is X") are planned by rules with no AI
call; other questions get a JSON tool plan from the AI. Tool results go back to the AI to write the answer.

---

## Project structure

```text
InfoDost/
├── app.py                    # Streamlit entry point
├── mcp_server.py             # MCP server launcher (stdio, or --http)
├── infodost/
│   ├── wiki.py               # Wikipedia client (Action API + On this day feed), cache, User-Agent
│   ├── mcp_server.py         # MCP tools, resource, prompts (official SDK)
│   ├── mcp_bridge.py         # in-process MCP client used by the web app
│   ├── agent.py              # rule + AI planning, MCP calls, answers
│   ├── ai.py                 # explain, quiz, compare, translate (+ rule fallbacks)
│   ├── llm.py                # free AI chain: Pollinations > Cloudflare > Groq > Gemini
│   ├── export.py             # reading list PDF / Markdown, quiz Markdown
│   ├── languages.py          # the 13 languages, scripts, voices
│   ├── i18n.py               # English / Hindi interface text
│   ├── branding.py, ui.py, components.py, guard.py, net.py, config.py, text.py
├── views/                    # explore, agent, learn, compare, discover, reading_list, mcp, about
├── assets/                   # logo, Ibtidaa Tech logo, Noto fonts (OFL)
├── tests/                    # offline tests with a fake Wikipedia
├── .streamlit/               # theme, secrets example
├── .vscode/mcp.json          # VS Code MCP config
└── .github/workflows/tests.yml
```

---

## Run locally (Windows CMD)

```cmd
cd InfoDost
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Open http://localhost:8501. Python 3.11 to 3.13 (3.12 recommended). Keys are optional: copy
`.streamlit\secrets.toml.example` to `.streamlit\secrets.toml` and fill in any you have.

Tests (offline, no internet needed):

```cmd
pip install -r requirements-dev.txt
python -m pytest -q
```

## Deploy on Streamlit Community Cloud

1. Push this repo to GitHub (`khurramrashidd/InfoDost`).
2. On https://share.streamlit.io choose **Create app** > repo `khurramrashidd/InfoDost`, branch `main`,
   main file `app.py`.
3. **Advanced settings**: Python **3.12**. Optionally paste keys from `.streamlit/secrets.toml.example` into Secrets.
4. Set the app URL to `infodost` and deploy. Every push to `main` redeploys it.

## Settings

| Variable | Default | Meaning |
|---|---|---|
| `POLLINATIONS_API_KEY` | – | optional Pollinations key (higher limits) |
| `CLOUDFLARE_ACCOUNT_ID`, `CLOUDFLARE_API_TOKEN` | – | Cloudflare Workers AI |
| `GROQ_API_KEY`, `GROQ_MODEL` | –, `openai/gpt-oss-20b` | Groq |
| `GEMINI_API_KEY`, `GEMINI_MODEL` | –, `gemini-3.6-flash` | Gemini (a newer Flash model is picked if this one is retired) |
| `INFODOST_AI_PER_HOUR` | 40 | AI answers per visitor per hour |
| `INFODOST_WIKI_PER_HOUR` | 400 | Wikipedia lookups per visitor per hour |
| `INFODOST_CLOUD_TEXT_PER_DAY` | 800 | keyed AI calls per day for the whole app |
| `INFODOST_AI_OFFLINE` | 0 | 1 = never call AI services (rules only) |

## Privacy

No sign-up, no database, and InfoDost adds no tracking. Chat, quiz and reading list live only in your browser tab. Questions go to
Wikipedia and, for AI answers, to the free AI service that answers them.

## Credits

- Article text: [Wikipedia](https://www.wikipedia.org), CC BY-SA 4.0. InfoDost always links to the source article.
- Fonts: Noto Sans and Noto Sans / Naskh script families (SIL Open Font License, `assets/fonts/OFL.txt`).
- Built with Streamlit, the MCP Python SDK, httpx, fpdf2 and uharfbuzz.

---

Made by [Khurram Rashid](https://github.com/khurramrashidd) · [Ibtidaa Tech](https://ibtidaatech.com) ·
ibtidaatech@gmail.com · [LinkedIn](https://www.linkedin.com/company/ibtidaatech/) ·
[YouTube](https://www.youtube.com/@IbtidaaTech) · [Instagram](https://www.instagram.com/ibtidaatech/)

## Licence

© 2026 Ibtidaa Tech. All rights reserved. The code is here to read. To use, copy or change it, ask ibtidaatech@gmail.com
first. Parts made by others keep their own licences. See [LICENSE](LICENSE).
