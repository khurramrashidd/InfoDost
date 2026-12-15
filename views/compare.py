"""Compare two topics side by side, with an AI comparison table."""

import html

import pandas as pd
import streamlit as st

from infodost import ai, ui, wiki
from infodost.text import first_sentences

t = ui.t
ui.hero("compare_title", "compare_text")
lang = ui.wiki_lang()

st.session_state.setdefault("cmp_a", "Ganga" if lang == "en" else "")
st.session_state.setdefault("cmp_b", "Yamuna" if lang == "en" else "")
with st.form("compare_form", border=False):
    c1, c2 = st.columns(2)
    c1.text_input(t("first"), key="cmp_a", max_chars=200)
    c2.text_input(t("second"), key="cmp_b", max_chars=200)
    c3, c4 = st.columns([2, 1], vertical_alignment="bottom")
    with c3:
        target = ui.lang_select(t("answer_in"), "cmp_target", default=lang)
    go = c4.form_submit_button(t("compare_btn"), type="primary", icon=":material/compare_arrows:", width="stretch")

if go:
    a_q, b_q = st.session_state["cmp_a"].strip(), st.session_state["cmp_b"].strip()
    if not (a_q and b_q):
        st.warning(t("need_two"))
    else:
        a = ui.fetch(wiki.summary, a_q, lang)
        b = ui.fetch(wiki.summary, b_q, lang)
        if a and b and ui.use("ai"):
            with st.spinner(t("working")):
                res = ai.compare(a, b, target, ui.allow_cloud_text)
                if res.provider == "rules":
                    la = ui.fetch(wiki.links, a["title"], lang, 200, quiet=True) or {"links": []}
                    lb = ui.fetch(wiki.links, b["title"], lang, 200, quiet=True) or {"links": []}
                    shared = sorted(set(la["links"]) & set(lb["links"]))
                    res.content = ai.compare_rules(a, b, shared)
            st.session_state["comparison"] = {"a": a, "b": b, "res": res, "target": target}

saved = st.session_state.get("comparison")
if saved:
    a, b, res = saved["a"], saved["b"], saved["res"]
    cols = st.columns(2, gap="large")
    for col, s, side in ((cols[0], a, "a"), (cols[1], b, "b")):
        with col, st.container(border=True):
            if s.get("image"):
                st.image(s["image"], width="stretch")
            st.markdown(f"<h3 style='margin:0' dir='auto'>{html.escape(s['title'])}</h3>", unsafe_allow_html=True)
            if s.get("description"):
                st.caption(s["description"])
            ui.show_text(first_sentences(s["extract"], 3), s["lang"])
            c1, c2 = st.columns(2)
            with c1:
                ui.add_button(s, key=f"cmp_add_{side}")
            with c2:
                if st.button(t("open_explore"), key=f"cmp_open_{side}", width="stretch"):
                    ui.open_article(s["title"], s["lang"])
    data = res.content
    target = saved["target"]
    st.markdown(f"### {t('overview')}")
    ui.show_text(data["overview"], target if res.by_ai else a["lang"], markdown=res.by_ai)
    table = pd.DataFrame([{t("aspect"): r["aspect"], a["title"]: r["a"], b["title"]: r["b"]} for r in data["rows"]])
    st.table(table.set_index(t("aspect")))
    c1, c2 = st.columns(2)
    with c1:
        st.markdown(f"**{t('similarities')}**")
        st.markdown("\n".join(f"- {ui.ai_md(x)}" for x in data["similarities"]) or "—")
    with c2:
        st.markdown(f"**{t('differences')}**")
        st.markdown("\n".join(f"- {ui.ai_md(x)}" for x in data["differences"]) or "—")
    ui.provider_caption(res.provider, res.notes)
    st.caption(t("attribution"))
