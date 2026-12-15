"""Learn: explain an article simply (three levels, 13 languages) and quiz
yourself on it."""

import streamlit as st

from infodost import ai, export, ui, wiki
from infodost.text import slug

t = ui.t
ui.hero("learn_title", "learn_text")

art = ui.current()
lang = ui.wiki_lang()
with st.form("learn_topic", border=False):
    c1, c2 = st.columns([5, 1], vertical_alignment="bottom")
    topic = c1.text_input(t("topic"), value=art["title"] if art else "", placeholder=t("topic_ph"), max_chars=200)
    if c2.form_submit_button(t("load"), width="stretch") and topic.strip():
        ui.open_article(topic.strip(), art["lang"] if art and topic.strip() == art["title"] else lang, switch=False)
        st.rerun()

art = ui.current()
if not art:
    st.stop()
s = ui.fetch(wiki.summary, art["title"], art["lang"])
if not s:
    st.stop()
if s.get("disambiguation"):
    st.info(t("disambig", t=s["title"]) + " " + ", ".join(s.get("options", [])[:10]))
    st.stop()
full = ui.fetch(wiki.full_text, s["title"], s["lang"], quiet=True)

st.markdown(f"### {ui.md_safe(s['title'])}")
if s.get("description"):
    st.caption(s["description"])

levels = {"kid": t("lvl_kid"), "student": t("lvl_student"), "expert": t("lvl_expert")}
c1, c2 = st.columns(2)
with c1:
    st.session_state.setdefault("learn_level", "student")
    level = st.segmented_control(t("level"), list(levels), key="learn_level", format_func=levels.get) or "student"
with c2:
    target = ui.lang_select(t("explain_in"), "learn_target", default=s["lang"])

tab_explain, tab_quiz = st.tabs([t("tab_explain"), t("tab_quiz")])

with tab_explain:
    key = ("explain", s["title"], s["lang"], level, target)
    if st.button(t("explain_btn"), type="primary", icon=":material/lightbulb:") and ui.use("ai"):
        with st.spinner(t("working")):
            res = ai.explain(s, full, level, target, ui.allow_cloud_text)
        st.session_state["explain"] = {"key": key, "res": res}
    saved = st.session_state.get("explain")
    if saved and saved["key"] == key:
        res = saved["res"]
        with st.container(border=True):
            ui.show_text(res.content, target if res.by_ai else s["lang"], markdown=True)
        c1, c2 = st.columns(2)
        with c1:
            ui.read_aloud(res.content, target if res.by_ai else s["lang"], key="tts_explain")
        with c2:
            st.download_button(t("download_md"), f"# {s['title']}\n\n{res.content}\n\n{s['url']}\n",
                               file_name=f"{slug(s['title'])}_explained.md", mime="text/markdown",
                               icon=":material/download:")
        ui.provider_caption(res.provider, res.notes)
        ui.attribution(s["url"])

with tab_quiz:
    st.session_state.setdefault("quiz_n", 5)
    n = st.slider(t("quiz_n"), 3, 10, key="quiz_n")
    qkey = ("quiz", s["title"], s["lang"], n, target)
    if st.button(t("quiz_btn"), type="primary", icon=":material/quiz:") and ui.use("ai"):
        with st.spinner(t("working")):
            res = ai.quiz(s, full, n, target, ui.allow_cloud_text)
        st.session_state["quiz"] = {"key": qkey, "res": res, "round": st.session_state.get("quiz_round", 0) + 1}
        st.session_state["quiz_round"] = st.session_state["quiz"]["round"]
        st.session_state.pop("quiz_checked", None)
    saved = st.session_state.get("quiz")
    if saved and saved["key"] == qkey:
        res = saved["res"]
        questions = res.content
        if not questions:
            st.info(t("quiz_empty"))
        else:
            rnd = saved["round"]
            with st.form(f"quiz_form_{rnd}"):
                for i, q in enumerate(questions):
                    st.markdown(f"**{i + 1}. {ui.ai_md(q['question'])}**")
                    st.radio(q["question"], list(range(4)), index=None, key=f"q_{rnd}_{i}",
                             format_func=dict(enumerate(q["options"])).get, label_visibility="collapsed")
                if st.form_submit_button(t("check"), type="primary"):
                    st.session_state["quiz_checked"] = rnd
            if st.session_state.get("quiz_checked") == rnd:
                score = 0
                for i, q in enumerate(questions):
                    picked = st.session_state.get(f"q_{rnd}_{i}")
                    right = q["options"][q["answer"]]
                    if picked == q["answer"]:
                        score += 1
                        st.success(f"{i + 1}. {t('correct')} {q.get('explanation', '')}")
                    else:
                        st.error(f"{i + 1}. {t('wrong', a=right)} {q.get('explanation', '')}")
                st.markdown(f"### {t('score', s=score, n=len(questions))}")
                if score == len(questions):
                    st.balloons()
            st.download_button(t("download_quiz"), export.quiz_markdown(s["title"], questions),
                               file_name=f"{slug(s['title'])}_quiz.md", mime="text/markdown",
                               icon=":material/download:")
        ui.provider_caption(res.provider, res.notes)
        ui.attribution(s["url"])
