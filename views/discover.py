"""Discover: On this day (any date) and random articles."""

import html
from datetime import date, datetime, timedelta, timezone

import streamlit as st

from infodost import languages as L
from infodost import ui, wiki
from infodost.text import first_sentences, trim

t = ui.t
IST = timezone(timedelta(hours=5, minutes=30))
ui.hero("discover_title", "discover_text")
lang = ui.wiki_lang()

tab_day, tab_random = st.tabs([t("otd"), t("random")])

with tab_day:
    kinds = {k: t(f"k_{k}") for k in wiki.OTD_KINDS}
    st.session_state.setdefault("otd_date", datetime.now(IST).date())
    st.session_state.setdefault("otd_kind", "selected")
    c1, c2 = st.columns([1, 2])
    with c1:
        day: date = st.date_input(t("date"), key="otd_date", format="DD/MM/YYYY")
    with c2:
        kind = st.segmented_control(t("kind"), list(kinds), key="otd_kind", format_func=kinds.get) or "selected"
    data = ui.fetch(wiki.on_this_day, day.month, day.day, kind, lang, 20)
    if data:
        if data.get("note"):
            st.caption(data["note"])
        if not data["entries"]:
            st.info(t("nothing_day"))
        for i, e in enumerate(data["entries"]):
            year = f"<b>{e['year']}</b> &middot; " if e.get("year") else ""
            st.markdown(f"<div class='id-event' dir='auto'>{year}{html.escape(e['text'])}</div>",
                        unsafe_allow_html=True)
            pages = [p for p in e["pages"] if p.get("title")][:3]
            if pages:
                cols = st.columns(3)
                for j, (col, p) in enumerate(zip(cols, pages)):
                    if col.button(trim(p["title"], 40), key=f"otd_{i}_{j}", width="stretch",
                                  help=p.get("description") or None):
                        ui.open_article(p["title"], data["lang"])
        st.caption(t("attribution"))

with tab_random:
    if st.button(t("random_btn"), type="primary", icon=":material/casino:"):
        s = ui.fetch(wiki.random_article, lang)
        if s:
            st.session_state["random_article"] = s
    s = st.session_state.get("random_article")
    if s:
        with st.container(border=True):
            cols = st.columns([2, 1]) if s.get("image") else [st.container()]
            with cols[0]:
                st.markdown(f"<h3 style='margin:0' dir='auto'>{html.escape(s['title'])}</h3>",
                            unsafe_allow_html=True)
                if s.get("description"):
                    st.caption(s["description"])
                ui.show_text(first_sentences(s["extract"], 4), s["lang"])
                st.caption(L.get(s["lang"]).label)
            if s.get("image"):
                cols[1].image(s["image"], width="stretch")
            c1, c2, c3 = st.columns(3)
            with c1:
                if st.button(t("open_explore"), key="rand_open", width="stretch"):
                    ui.open_article(s["title"], s["lang"])
            with c2:
                ui.add_button(s, key="rand_add")
            with c3:
                ui.read_aloud(s["extract"], s["lang"], key="tts_random")
        ui.attribution(s["url"])
