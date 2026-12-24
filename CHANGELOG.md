# Changelog

## Unreleased

- Fixed: the Read aloud and voice buttons could show twice after the text under them changed

## 1.0.0 – 2026-12-14

First release of InfoDost, the upgrade of MCP Wikipedia Agent (Flask, v2.0).

- Streamlit app with Ibtidaa Tech branding, English and Hindi interface
- 13 Wikipedia languages: en, hi, mr, bn, ta, te, ur, gu, kn, ml, pa, es, fr
- Real MCP server (official MCP Python SDK v2): 10 tools, a resource template and 3 prompts; stdio and
  Streamable HTTP
- Agent chat that calls the MCP tools through an MCP client session, with a visible tool trace and voice input
- Explain simply (3 levels), quizzes, compare two topics, translate (Wikipedia's own article or AI)
- On this day (any date) and random articles
- Reading list with notes, exported as PDF (shaped Indian scripts, Urdu right-to-left) or Markdown
- Free AI chain: Pollinations (no key) > Cloudflare > Groq > Gemini > built-in rules
- Per-visitor and daily limits, one-hour Wikipedia cache, Wikimedia-friendly User-Agent
- Offline test suite (fake Wikipedia, scripted AI) and GitHub Actions workflow
