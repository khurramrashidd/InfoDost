"""Streamlit glue: languages, shared state, sidebar, header, footer, and the
small widgets the pages share."""

from __future__ import annotations

import html
import re
import uuid
from datetime import datetime

import streamlit as st

from . import APP_NAME, branding, components, config, i18n, llm, wiki
from . import languages as L
from .guard import UsageGuard

PAGES = {
    "explore": "views/explore.py",
    "agent": "views/agent.py",
    "learn": "views/learn.py",
    "compare": "views/compare.py",
    "discover": "views/discover.py",
    "list": "views/reading_list.py",
    "mcp": "views/mcp.py",
    "about": "views/about.py",
}


# ------------------------------------------------------------------ language
def lang() -> str:
    value = st.session_state.get("lang", "en")
    return value if value in i18n.LANGUAGES else "en"


def t(key: str, **kwargs) -> str:
    return i18n.translate(key, lang(), **kwargs)


def wiki_lang() -> str:
    return L.valid(st.session_state.get("wiki_lang_next") or st.session_state.get("wiki_lang", "en"))


def set_wiki_lang(code: str) -> None:
    """Change the sidebar's Wikipedia language on the next run (the widget
    already exists in this run, so it cannot be changed directly)."""
    st.session_state["wiki_lang_next"] = L.valid(code)


def lang_labels() -> dict[str, str]:
    return {code: lg.label for code, lg in L.LANGS.items()}


def lang_select(label: str, key: str, default: str | None = None, help: str | None = None) -> str:
    """Selectbox of the 13 languages (labels built now, so no session lookups
    happen inside format_func)."""
    labels = lang_labels()
    if key not in st.session_state:
        st.session_state[key] = L.valid(default or wiki_lang())
    return st.selectbox(label, L.CODES, key=key, format_func=labels.get, help=help)


# ------------------------------------------------------------ shared objects
@st.cache_resource(show_spinner=False)
def guard() -> UsageGuard:
    return UsageGuard()


def visitor_id() -> str:
    if "visitor" not in st.session_state:
        st.session_state["visitor"] = uuid.uuid4().hex
    return st.session_state["visitor"]


def allow_cloud_text() -> bool:
    return guard().allow_daily("cloud_text")


def use(action: str) -> bool:
    """Count one use of 'ai' or 'wiki' for this visitor; warn and return False at the limit."""
    g, vid = guard(), visitor_id()
    if g.try_use(vid, action):
        return True
    what = t("what_ai") if action == "ai" else t("what_wiki")
    st.warning(t("limit_reached", limit=g.limits[action], what=what, minutes=g.minutes_until_free(vid, action)))
    return False


def fetch(fn, *args, quiet: bool = False, **kwargs):
    """Call a wiki.* function; show a friendly error and return None on failure."""
    if not use("wiki"):
        return None
    try:
        return fn(*args, **kwargs)
    except wiki.NotFound as exc:
        if not quiet:
            st.info(str(exc))
    except (wiki.WikiError, ValueError) as exc:
        if not quiet:
            st.error(t("wiki_error", e=exc))
    return None


# ------------------------------------------------------- article and list
def current() -> dict | None:
    return st.session_state.get("article")


def open_article(title: str, lang_code: str, switch: bool = True) -> None:
    st.session_state["article"] = {"title": title, "lang": L.valid(lang_code)}
    st.session_state.pop("search", None)
    if switch:
        st.switch_page(PAGES["explore"])


def reading_list() -> list[dict]:
    return st.session_state.setdefault("reading_list", [])


def add_to_list(summary: dict) -> str:
    items = reading_list()
    if any(i["title"] == summary["title"] and i["lang"] == summary["lang"] for i in items):
        return "already"
    if len(items) >= config.READING_LIST_SIZE:
        return "full"
    items.append({
        "title": summary["title"], "lang": summary["lang"], "url": summary["url"],
        "description": summary.get("description", ""), "extract": summary.get("extract", ""),
        "image": summary.get("image"), "note": "", "added": datetime.now().isoformat(timespec="minutes"),
    })
    return "added"


def add_button(summary: dict, key: str) -> None:
    if st.button(t("add_list"), key=key, icon=":material/bookmark_add:", width="stretch"):
        status = add_to_list(summary)
        if status == "full":
            st.warning(t("list_full", n=config.READING_LIST_SIZE))
        else:
            st.toast(t(status))


# Widget values on pages that are not shown are forgotten by Streamlit; these
# keys are copied back each run so settings survive page changes.
PERSIST = ("lang", "wiki_lang", "answer_lang", "learn_level", "learn_target", "quiz_n", "cmp_a", "cmp_b",
           "cmp_target", "tr_target", "otd_kind", "otd_date", "mcp_tool")


def keep_widget_state() -> None:
    for key in PERSIST:
        if key in st.session_state:
            st.session_state[key] = st.session_state[key]


# ----------------------------------------------------------------- display
_MD_SPECIAL = re.compile(r"([\\`*_\[\]#$<>|~])")


def md_safe(text: str) -> str:
    """Show plain Wikipedia text through st.markdown without it being read
    as Markdown or LaTeX ('$100' must stay '$100')."""
    return _MD_SPECIAL.sub(r"\\\1", text or "")


def ai_md(text: str) -> str:
    """AI Markdown with dollar signs escaped (Streamlit treats $...$ as LaTeX)."""
    return (text or "").replace("$", r"\$")


def show_text(text: str, lang_code: str, markdown: bool = False) -> None:
    if L.get(lang_code).rtl:
        body = html.escape(text or "", quote=False)
        st.markdown(f'<div class="id-rtl" dir="rtl">\n\n{body}\n\n</div>',
                    unsafe_allow_html=True)
    elif markdown:
        st.markdown(ai_md(text))
    else:
        st.markdown(md_safe(text))


def read_aloud(text: str, lang_code: str, key: str) -> None:
    components.read_aloud(text, L.get(lang_code).speech, t("read_aloud"), t("stop"), key,
                          novoice=t("no_voice", lang=L.name(lang_code)))


def provider_caption(provider: str, notes: list[str] | None = None) -> None:
    if provider == "rules":
        st.caption(t("rules_note"))
    else:
        st.caption(t("made_by", by=llm.PROVIDER_LABELS.get(provider, provider)))
    if notes:
        with st.expander(t("ai_details")):
            for n in notes:
                st.caption(n)


def attribution(url: str) -> None:
    st.markdown(f'<div class="id-attr">{html.escape(t("attribution"))} · '
                f'<a href="{html.escape(url)}" target="_blank">{html.escape(t("open_wiki"))}</a></div>',
                unsafe_allow_html=True)


def hero(title_key: str, text_key: str) -> None:
    st.markdown(f'<div class="id-hero"><h1>{html.escape(t(title_key))}</h1>'
                f'<p>{html.escape(t(text_key))}</p></div>', unsafe_allow_html=True)


# ------------------------------------------------------------------ chrome
def inject_css() -> None:
    st.markdown(branding.css(), unsafe_allow_html=True)


def header() -> None:
    st.markdown(branding.header_html(t("tagline"), t("by")), unsafe_allow_html=True)


def footer() -> None:
    st.markdown(branding.footer_html(datetime.now().year, t("rights")), unsafe_allow_html=True)


def services_html() -> str:
    on = llm.configured()
    rows = []
    for name in llm.ORDER:
        state = f'<span class="on">{t("ai_on")}</span>' if on[name] else f'<span class="off">{t("ai_no_key")}</span>'
        rows.append(f"{len(rows) + 1}. {html.escape(llm.PROVIDER_LABELS[name])}: {state}")
    rows.append(f"{len(rows) + 1}. {html.escape(t('ai_rules'))}")
    return '<div class="id-status">' + "<br>".join(rows) + "</div>"


def sidebar() -> None:
    with st.sidebar:
        st.selectbox(t("ui_language"), list(i18n.LANGUAGES), key="lang", format_func=i18n.LANGUAGES.get)
        if "wiki_lang_next" in st.session_state:
            st.session_state["wiki_lang"] = st.session_state.pop("wiki_lang_next")
        if "wiki_lang" not in st.session_state:
            st.session_state["wiki_lang"] = "en"
        labels = lang_labels()
        st.selectbox(t("wiki_language"), L.CODES, key="wiki_lang", format_func=labels.get,
                     help=t("wiki_language_help"))
        st.caption(t("wiki_free"))
        st.markdown(f"**{t('ai_services')}**")
        st.markdown(services_html(), unsafe_allow_html=True)
        st.caption(t("ai_left", n=guard().remaining(visitor_id(), "ai")))
        n = len(reading_list())
        if n:
            st.caption(t("saved_n", n=n))
        st.divider()
        if branding.IBTIDAA_LOGO.exists():
            st.image(str(branding.IBTIDAA_LOGO), width="stretch")
        st.caption(f"{APP_NAME} · Ibtidaa Tech")
