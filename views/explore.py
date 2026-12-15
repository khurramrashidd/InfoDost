"""Explore: search Wikipedia and read an article (summary, sections, related,
languages, map, translate)."""

import html
from urllib.parse import quote

import pandas as pd
import streamlit as st

from infodost import ai, ui, wiki
from infodost import languages as L
from infodost.text import first_sentences, reading_minutes, slug, trim, useful_sections

t = ui.t
QUICK = {
    "en": ["Taj Mahal", "Chandrayaan-3", "Photosynthesis", "A. P. J. Abdul Kalam", "Monsoon of South Asia"],
    "hi": ["ताजमहल", "चंद्रयान-3", "प्रकाश संश्लेषण", "भारतीय मानसून", "ए॰ पी॰ जे॰ अब्दुल कलाम"],
}

ui.hero("explore_title", "explore_text")

lang = ui.wiki_lang()
with st.form("search_form", border=False):
    c1, c2 = st.columns([5, 1], vertical_alignment="bottom")
    query = c1.text_input(t("search_label"), placeholder=t("search_ph"), max_chars=200)
    go = c2.form_submit_button(t("search_btn"), type="primary", icon=":material/search:", width="stretch")

picks = QUICK.get(lang)
if picks:
    choice = st.pills(t("quick_picks"), picks, key=f"quick_{lang}", label_visibility="collapsed")
    if choice and st.session_state.get("last_pick") != (lang, choice):
        st.session_state["last_pick"] = (lang, choice)
        ui.open_article(choice, lang, switch=False)

if go and query.strip():
    found = ui.fetch(wiki.search, query, lang, 8)
    if found is not None:
        hits = found["results"]
        exact = next((h for h in hits if h["title"].lower() == query.strip().lower()), None)
        if exact:
            ui.open_article(exact["title"], lang, switch=False)
        else:
            st.session_state.pop("article", None)
        st.session_state["search"] = found

search = st.session_state.get("search")
if search and not ui.current():
    st.caption(t("results_for", n=search["total"], q=search["query"], lang=L.name(search["lang"])))
    if search.get("suggestion"):
        st.caption(t("did_you_mean", s=search["suggestion"]))
    if not search["results"]:
        st.info(t("no_results"))
    for i, hit in enumerate(search["results"]):
        with st.container(border=True):
            c1, c2 = st.columns([6, 1], vertical_alignment="center")
            c1.markdown(f"**{ui.md_safe(hit['title'])}**  \n{ui.md_safe(trim(hit['snippet'], 220))}")
            if c2.button(t("open"), key=f"open_{i}", width="stretch"):
                ui.open_article(hit["title"], search["lang"], switch=False)
                st.rerun()

art = ui.current()
if not art:
    st.stop()

s = ui.fetch(wiki.summary, art["title"], art["lang"])
if not s:
    st.stop()
alang = s["lang"]

if s.get("disambiguation"):
    st.subheader(s["title"])
    st.write(t("disambig", t=s["title"]))
    cols = st.columns(3)
    for i, opt in enumerate(s.get("options", [])[:24]):
        if cols[i % 3].button(opt, key=f"dis_{i}", width="stretch"):
            ui.open_article(opt, alang, switch=False)
            st.rerun()
    st.stop()

full = ui.fetch(wiki.full_text, s["title"], alang, quiet=True)
langs = ui.fetch(wiki.languages, s["title"], alang, quiet=True)

# ------------------------------------------------------------------ heading
if s.get("image"):
    left, right = st.columns([3, 2], gap="large")
else:
    left, right = st.container(), None
with left:
    title_html = html.escape(s["title"])
    st.markdown(f"<h2 style='margin:0' dir='auto'>{title_html}</h2>", unsafe_allow_html=True)
    if s.get("description"):
        st.markdown(f"<div class='id-meta' dir='auto'>{html.escape(s['description'])}</div>",
                    unsafe_allow_html=True)
    stats = [
        (t("m_intro"), f"{s['intro_words']} {t('words')}"),
        (t("m_read"), t("min_read", n=full["reading_minutes"] if full else reading_minutes(s["intro_words"]))),
        (t("m_sections"), str(len(useful_sections(full["sections"])) - 1) if full else "-"),
        (t("m_languages"), str(langs["count"]) if langs else "-"),
    ]
    st.markdown('<div class="id-stats">' + "".join(
        f"<div><span>{html.escape(k)}</span><b>{html.escape(v)}</b></div>" for k, v in stats) + "</div>",
        unsafe_allow_html=True)
if right is not None:
    with right:
        st.image(s["image"], width="stretch")

b1, b2, b3, b4 = st.columns(4)
with b1:
    ui.read_aloud(s["extract"], alang, key=f"tts_{slug(s['title'])}_{alang}")
with b2:
    ui.add_button(s, key="add_main")
with b3:
    if st.button(t("explain_this"), icon=":material/school:", width="stretch"):
        st.switch_page(ui.PAGES["learn"])
with b4:
    md = (f"# {s['title']}\n\n{s.get('description', '')}\n\n{s['extract']}\n\n"
          f"Source: {s['url']} ({t('attribution')})\n")
    st.download_button(t("download_md"), md, file_name=f"{slug(s['title'])}.md", mime="text/markdown",
                       icon=":material/download:", width="stretch")

tabs = st.tabs([t("tab_summary"), t("tab_sections"), t("tab_related"), t("tab_languages"), t("tab_map"),
                t("tab_translate")])

# ------------------------------------------------------------------ summary
with tabs[0]:
    ui.show_text(s["extract"], alang)
    if s.get("categories"):
        st.markdown(f"**{t('categories')}**")
        st.markdown("".join(f"<span class='id-pill'>{html.escape(c)}</span>" for c in s["categories"][:14]),
                    unsafe_allow_html=True)
    ui.attribution(s["url"])

# ----------------------------------------------------------------- sections
with tabs[1]:
    secs = useful_sections(full["sections"])[1:] if full else []
    if not secs:
        st.info(t("sections_none"))
    for sec in secs[:60]:
        indent = "— " * (sec["level"] - 1)
        with st.expander(f"{indent}{sec['title']}  ·  {sec['words']} {t('words')}"):
            ui.show_text(trim(sec["text"], 6000), alang)
    if secs:
        ui.attribution(s["url"])

# ------------------------------------------------------------------ related
with tabs[2]:
    rel = ui.fetch(wiki.related, s["title"], alang, 8, quiet=True)
    st.markdown(f"**{t('related_title')}**")
    for i, r in enumerate((rel or {}).get("related", [])):
        c1, c2 = st.columns([6, 1], vertical_alignment="center")
        c1.markdown(f"**{ui.md_safe(r['title'])}**  \n{ui.md_safe(trim(r['snippet'], 160))}")
        if c2.button(t("open"), key=f"rel_{i}", width="stretch"):
            ui.open_article(r["title"], alang, switch=False)
            st.rerun()
    lk = ui.fetch(wiki.links, s["title"], alang, 40, quiet=True)
    if lk and lk["links"]:
        st.markdown(f"**{t('links_title')}**")
        choice = st.pills(t("links_title"), lk["links"], key=f"links_{slug(s['title'])}",
                          label_visibility="collapsed")
        if choice:
            ui.open_article(choice, alang, switch=False)
            st.rerun()

# ---------------------------------------------------------------- languages
with tabs[3]:
    if not langs or not langs["count"]:
        st.info(t("languages_title", n=0))
    else:
        st.write(t("languages_title", n=langs["count"]))
        mine = [x for x in langs["languages"] if x["in_app"]]
        if mine:
            st.markdown(f"**{t('in_app_langs')}**")
            for x in mine:
                c1, c2 = st.columns([6, 1], vertical_alignment="center")
                url = quote(x["url"], safe=":/%#?=&")
                c1.markdown(f"{html.escape(L.get(x['lang']).label)}: <a href=\"{html.escape(url)}\" target=\"_blank\" "
                            f"dir=\"auto\">{html.escape(x['title'])}</a>", unsafe_allow_html=True)
                if c2.button(t("read_here"), key=f"lang_{x['lang']}", width="stretch"):
                    ui.set_wiki_lang(x["lang"])
                    ui.open_article(x["title"], x["lang"], switch=False)
                    st.rerun()
        with st.expander(f"{t('all_langs')} ({langs['count']})"):
            st.dataframe(pd.DataFrame([{"Language": x["name"], "Code": x["lang"], "Title": x["title"],
                                        "Link": x["url"]} for x in langs["languages"]]),
                         column_config={"Link": st.column_config.LinkColumn()}, hide_index=True, width="stretch")

# ---------------------------------------------------------------------- map
with tabs[4]:
    if s.get("coordinates"):
        lat, lon = s["coordinates"]["lat"], s["coordinates"]["lon"]
        st.map(pd.DataFrame([{"lat": lat, "lon": lon}]), zoom=11, size=500, color="#F2A93B")
        st.caption(t("map_caption", lat=round(lat, 4), lon=round(lon, 4)))
    else:
        st.info(t("map_none"))

# ---------------------------------------------------------------- translate
with tabs[5]:
    options = [c for c in L.CODES if c != alang]
    if st.session_state.get("tr_target") not in options:
        st.session_state["tr_target"] = "hi" if alang != "hi" else "en"
    labels = ui.lang_labels()
    target = st.selectbox(t("translate_to"), options, key="tr_target", format_func=labels.get)
    tl = L.name(target)

    st.markdown(f"**{t('translate_wiki', lang=tl)}**")
    other = next((x for x in (langs or {}).get("languages", []) if x["lang"] == target), None)
    if other:
        o = ui.fetch(wiki.summary, other["title"], target, quiet=True)
        if o:
            st.markdown(f"<b dir='auto'>{html.escape(o['title'])}</b>", unsafe_allow_html=True)
            ui.show_text(trim(o["extract"], 2500), target)
            c1, c2 = st.columns(2)
            with c1:
                ui.read_aloud(o["extract"], target, key=f"tts_tr_{target}")
            with c2:
                if st.button(t("read_here"), key="tr_open", width="stretch"):
                    ui.set_wiki_lang(target)
                    ui.open_article(o["title"], target, switch=False)
                    st.rerun()
    else:
        st.caption(t("no_wiki_version", lang=tl))

    st.markdown(f"**{t('translate_ai')}**")
    key = ("tr", s["title"], alang, target)
    if st.button(t("translate_btn"), icon=":material/translate:", key="tr_btn") and ui.use("ai"):
        with st.spinner(t("working")):
            res = ai.translate(first_sentences(s["extract"], 12), alang, target, ui.allow_cloud_text)
        st.session_state["translation"] = {"key": key, "res": res}
    saved = st.session_state.get("translation")
    if saved and saved["key"] == key:
        res = saved["res"]
        if res is None:
            st.warning(t("translate_failed"))
        else:
            ui.show_text(res.content, target)
            ui.read_aloud(res.content, target, key=f"tts_ai_{target}")
            ui.provider_caption(res.provider, res.notes)
