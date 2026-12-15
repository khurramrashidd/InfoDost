"""Reading list: articles saved in this browser tab, with notes and PDF /
Markdown export."""

import html

import streamlit as st

from infodost import export, ui
from infodost import languages as L
from infodost.text import first_sentences

t = ui.t
ui.hero("list_title", "list_text")
items = ui.reading_list()

if not items:
    st.info(t("list_empty"))
    st.stop()

c1, c2, c3 = st.columns(3)
with c1:
    st.download_button(t("download_pdf"), export.reading_list_pdf(items), file_name="InfoDost_reading_list.pdf",
                       mime="application/pdf", type="primary", icon=":material/picture_as_pdf:", width="stretch")
with c2:
    st.download_button(t("download_list_md"), export.reading_list_markdown(items),
                       file_name="InfoDost_reading_list.md", mime="text/markdown", icon=":material/download:",
                       width="stretch")
with c3:
    if st.button(t("clear_list"), icon=":material/delete:", width="stretch"):
        items.clear()
        st.rerun()

st.caption(t("saved_n", n=len(items)))
for i, it in enumerate(list(items)):
    with st.container(border=True):
        cols = st.columns([1, 5]) if it.get("image") else [None, st.container()]
        if it.get("image"):
            cols[0].image(it["image"], width="stretch")
        with cols[1]:
            st.markdown(f"<b dir='auto'>{html.escape(it['title'])}</b> "
                        f"<span class='id-pill'>{html.escape(L.get(it['lang']).label)}</span>",
                        unsafe_allow_html=True)
            if it.get("description"):
                st.caption(it["description"])
            ui.show_text(first_sentences(it.get("extract", ""), 2), it["lang"])
            note_key = f"note_{i}_{it['lang']}_{it['title']}"
            if note_key not in st.session_state:
                st.session_state[note_key] = it.get("note", "")
            it["note"] = st.text_input(t("note"), key=note_key, max_chars=300)
            b1, b2, b3 = st.columns(3)
            with b1:
                if st.button(t("open_explore"), key=f"li_open_{i}", width="stretch"):
                    ui.open_article(it["title"], it["lang"])
            with b2:
                st.link_button(t("open_wiki"), it["url"], width="stretch")
            with b3:
                if st.button(t("remove"), key=f"li_rm_{i}", width="stretch"):
                    items.pop(i)
                    st.rerun()
st.caption(t("attribution"))
