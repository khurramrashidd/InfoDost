"""About: what InfoDost is, how it works, the SDGs it serves, and Ibtidaa Tech."""

import html

import streamlit as st

from infodost import APP_VERSION, AUTHOR, COMPANY, PREVIOUS_APP_URL, PREVIOUS_REPO_URL, REPO_URL, branding, ui

t = ui.t
ui.hero("about_title", "about_text")

st.markdown(f"### {t('how_title')}")
st.graphviz_chart("""
digraph G {
  rankdir=LR; bgcolor="transparent";
  node [shape=box, style="rounded,filled", fontname="Helvetica", fontsize=11, color="#E3E8F0", fillcolor="#FFFFFF"];
  edge [color="#5B6B7A", fontname="Helvetica", fontsize=9];
  you [label="You\\n(web app)", fillcolor="#EAF0F8"];
  ai [label="Claude Desktop, VS Code,\\nCursor, Claude Code", fillcolor="#EAF0F8"];
  agent [label="InfoDost agent\\n(plans tool calls)"];
  mcp [label="InfoDost MCP server\\n10 tools, 1 resource, 3 prompts", fillcolor="#0F4784", fontcolor="white"];
  wiki [label="Wikipedia\\n13 languages", fillcolor="#F2A93B"];
  llm [label="Free AI chain\\nPollinations > Cloudflare >\\nGroq > Gemini > rules"];
  you -> agent; agent -> mcp [label="MCP session"]; ai -> mcp [label="stdio / HTTP"];
  mcp -> wiki; agent -> llm [label="plan + answer"];
}
""", width="stretch")

st.markdown(f"### {t('sdg_title')}")
st.markdown(branding.sdg_badges(branding.SDGS, ui.lang()), unsafe_allow_html=True)
cols = st.columns(3)
for col, goal, key in zip(cols, branding.SDGS, ("sdg4", "sdg16", "sdg9")):
    info = branding.SDG[goal]
    with col:
        st.markdown(branding.card(f"{info['label']} · {info[ui.lang()]}", t(key), info["color"]),
                    unsafe_allow_html=True)

st.markdown(f"### {t('company')}")
c1, c2 = st.columns([1, 3], vertical_alignment="center")
with c1:
    if branding.IBTIDAA_LOGO.exists():
        st.image(str(branding.IBTIDAA_LOGO), width="stretch")
with c2:
    st.write(t("company_text"))
    links = " · ".join(f'<a href="{html.escape(u)}" target="_blank">{n}</a>' for n, u in (
        ("ibtidaatech.com", COMPANY["website"]), ("LinkedIn", COMPANY["linkedin"]), ("YouTube", COMPANY["youtube"]),
        ("Instagram", COMPANY["instagram"]), ("WhatsApp", COMPANY["whatsapp"])))
    st.markdown(links, unsafe_allow_html=True)
    st.caption(f"Built by {AUTHOR['name']} · {AUTHOR['github']}")

c1, c2 = st.columns(2)
with c1:
    st.markdown(f"### {t('previous')}")
    st.write(t("previous_text"))
    st.markdown(f"[{PREVIOUS_APP_URL}]({PREVIOUS_APP_URL}) · [GitHub]({PREVIOUS_REPO_URL})")
with c2:
    st.markdown(f"### {t('privacy')}")
    st.write(t("privacy_text"))

st.caption(f"InfoDost v{APP_VERSION} · [Source code]({REPO_URL}) · "
           "Wikipedia text is CC BY-SA 4.0 · Noto fonts under the SIL Open Font License")
