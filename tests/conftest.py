"""Test setup: fully offline. Wikipedia is a fake (tests/fakewiki.py) plugged
into the real client, and the AI chain is either off (built-in rules) or a
scripted fake, so no test ever touches the internet."""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
TESTS = Path(__file__).resolve().parent
for p in (ROOT, TESTS):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

os.environ["INFODOST_AI_OFFLINE"] = "1"
KEYS = ("POLLINATIONS_API_KEY", "CLOUDFLARE_ACCOUNT_ID", "CLOUDFLARE_API_TOKEN", "GROQ_API_KEY", "GEMINI_API_KEY")
for _k in KEYS:
    os.environ[_k] = ""

import infodost.config as _cfg  # noqa: E402

_real_get_secret = _cfg.get_secret


def _test_get_secret(name: str, default: str = "") -> str:
    """Ignore a developer's real .streamlit/secrets.toml while testing."""
    if name in KEYS or name.startswith("INFODOST_"):
        return os.environ.get(name, "") or default
    return _real_get_secret(name, default)


_cfg.get_secret = _test_get_secret

import fakewiki  # noqa: E402

from infodost import wiki  # noqa: E402


@pytest.fixture(autouse=True)
def fake_wikipedia():
    log: list = []
    wiki.set_transport(fakewiki.transport(log))
    yield log
    wiki.set_transport(None)


@pytest.fixture
def scripted_ai(monkeypatch):
    """Turn the AI chain on, with Pollinations replaced by `replies`: a list of
    functions (system, user) -> str|None tried in order; None means 'not me'."""
    from infodost import llm

    monkeypatch.setenv("INFODOST_AI_OFFLINE", "0")
    replies: list = []
    seen: list[tuple[str, str]] = []

    def fake(system, user, max_tokens, transport=None):
        seen.append((system, user))
        for fn in replies:
            out = fn(system, user)
            if out is not None:
                return out
        raise llm.ServiceError("busy", 429)

    monkeypatch.setitem(llm.PROVIDERS, "pollinations", fake)
    return replies, seen
