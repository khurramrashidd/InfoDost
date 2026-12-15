"""End-to-end UI checks with Streamlit's AppTest (no browser), offline: fake
Wikipedia, and the built-in rules instead of online AI."""

from __future__ import annotations

import pytest
from conftest import ROOT
from streamlit.testing.v1 import AppTest

APP = str(ROOT / "app.py")
PAGES = ["views/explore.py", "views/agent.py", "views/learn.py", "views/compare.py", "views/discover.py",
         "views/reading_list.py", "views/mcp.py", "views/about.py"]


def _app(lang: str = "en", wiki_lang: str = "en") -> AppTest:
    at = AppTest.from_file(APP, default_timeout=120)
    at.session_state["lang"] = lang
    at.session_state["wiki_lang"] = wiki_lang
    return at


def _ok(at: AppTest) -> None:
    assert not at.exception, [e.value for e in at.exception]


def _button(at: AppTest, label: str):
    found = [b for b in at.button if b.label == label]
    assert found, [b.label for b in at.button]
    return found[0]


def _text(at: AppTest) -> str:
    return " ".join([m.value for m in at.markdown] + [c.value for c in at.caption])


@pytest.mark.parametrize("lang", ["en", "hi"])
@pytest.mark.parametrize("page", PAGES)
def test_pages_render(page, lang):
    at = _app(lang)
    at.run()
    at.switch_page(page).run()
    _ok(at)
    assert "Ibtidaa Tech" in _text(at)


def test_explore_search_open_and_save():
    at = _app()
    at.run()
    at.text_input[0].input("taj mahal")
    _button(at, "Search").click().run()
    _ok(at)
    assert at.session_state["article"] == {"title": "Taj Mahal", "lang": "en"}
    text = _text(at)
    assert "Mausoleum in Agra" in text and "CC BY-SA 4.0" in text
    assert "Full read" in text and "Other languages" in text
    assert any("History" in e.label for e in at.expander)
    _button(at, "Add to reading list").click().run()
    _ok(at)
    assert at.session_state["reading_list"][0]["title"] == "Taj Mahal"
    _button(at, "Read here").click().run()  # first InfoDost language: Hindi
    _ok(at)
    assert at.session_state["article"] == {"title": "ताजमहल", "lang": "hi"}


def test_explore_results_list_and_disambiguation():
    at = _app()
    at.run()
    at.text_input[0].input("agra")
    _button(at, "Search").click().run()
    _ok(at)
    assert "results for" in _text(at)
    at.session_state["article"] = {"title": "Mercury", "lang": "en"}
    at.run()
    _ok(at)
    _button(at, "Mercury (planet)")


def test_learn_explain_and_quiz():
    at = _app()
    at.session_state["article"] = {"title": "Taj Mahal", "lang": "en"}
    at.run()
    at.switch_page("views/learn.py").run()
    _ok(at)
    _button(at, "Explain simply").click().run()
    _ok(at)
    assert at.session_state["explain"]["res"].provider == "rules"
    _button(at, "Make a quiz").click().run()
    _ok(at)
    quiz = at.session_state["quiz"]["res"].content
    assert len(quiz) >= 3
    rnd = at.session_state["quiz"]["round"]
    for i, q in enumerate(quiz):
        at.radio(key=f"q_{rnd}_{i}").set_value(q["answer"])
    _button(at, "Check my answers").click().run()
    _ok(at)
    assert f"You got {len(quiz)} out of {len(quiz)}." in _text(at)


def test_compare_page():
    at = _app()
    at.run()
    at.switch_page("views/compare.py").run()
    _button(at, "Compare").click().run()
    _ok(at)
    saved = at.session_state["comparison"]
    assert saved["a"]["title"] == "Ganges" and saved["res"].provider == "rules"
    assert any("Himalayas" in x for x in saved["res"].content["similarities"])


def test_discover_on_this_day_and_random():
    at = _app(wiki_lang="hi")
    at.run()
    at.switch_page("views/discover.py").run()
    _ok(at)
    assert "does not publish" in _text(at)
    _button(at, "Surprise me").click().run()
    _ok(at)
    assert at.session_state["random_article"]["title"] == "ताजमहल"


def test_reading_list_exports():
    at = _app()
    at.session_state["reading_list"] = [{"title": "Taj Mahal", "lang": "en", "url": "https://x", "description": "d",
                                         "extract": "Text.", "image": None, "note": ""}]
    at.run()
    at.switch_page("views/reading_list.py").run()
    _ok(at)
    assert "Taj Mahal" in _text(at)
    _button(at, "Remove").click().run()
    _ok(at)
    assert at.session_state["reading_list"] == []


def test_mcp_page_runs_tool():
    at = _app()
    at.run()
    at.switch_page("views/mcp.py").run()
    _ok(at)
    _button(at, "Run tool").click().run()
    _ok(at)
    assert any("ms" in s.value for s in at.success)
    assert at.json and at.json[0].value


def test_agent_chat_offline():
    at = _app()
    at.run()
    at.switch_page("views/agent.py").run()
    at.chat_input[0].set_value("What is the Taj Mahal?").run()
    _ok(at)
    chat = at.session_state["chat"]
    assert chat[0]["role"] == "user" and chat[1]["role"] == "assistant"
    assert "Taj Mahal" in chat[1]["content"] and chat[1]["calls"][0]["tool"] == "get_summary"
    at.chat_input[0].set_value("history of it").run()
    _ok(at)
    assert at.session_state["chat"][-1]["calls"][-1]["args"]["title"] == "Taj Mahal"
