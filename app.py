"""InfoDost - your friendly guide to Wikipedia in 13 languages. By Ibtidaa Tech.

Entry point for Streamlit:  streamlit run app.py
MCP server (Claude Desktop, VS Code ...):  python mcp_server.py
"""

from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent

st.set_page_config(
    page_title="InfoDost · Ibtidaa Tech",
    page_icon=str(ROOT / "assets" / "logo.png"),
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "About": "InfoDost by Ibtidaa Tech, From Beginning to Impact. https://ibtidaatech.com",
        "Report a bug": "mailto:ibtidaatech@gmail.com",
    },
)

from infodost import branding, ui  # noqa: E402  (after set_page_config)

if branding.LOGO_PNG.exists():
    st.logo(str(branding.LOGO_PNG), link="https://ibtidaatech.com", size="large")

ui.keep_widget_state()
ui.inject_css()
t = ui.t
pages = [
    st.Page(ui.PAGES["explore"], title=t("nav_explore"), icon=":material/travel_explore:", url_path="explore",
            default=True),
    st.Page(ui.PAGES["agent"], title=t("nav_agent"), icon=":material/forum:", url_path="agent"),
    st.Page(ui.PAGES["learn"], title=t("nav_learn"), icon=":material/school:", url_path="learn"),
    st.Page(ui.PAGES["compare"], title=t("nav_compare"), icon=":material/compare_arrows:", url_path="compare"),
    st.Page(ui.PAGES["discover"], title=t("nav_discover"), icon=":material/today:", url_path="discover"),
    st.Page(ui.PAGES["list"], title=t("nav_list"), icon=":material/bookmarks:", url_path="reading-list"),
    st.Page(ui.PAGES["mcp"], title=t("nav_mcp"), icon=":material/hub:", url_path="mcp"),
    st.Page(ui.PAGES["about"], title=t("nav_about"), icon=":material/info:", url_path="about"),
]
nav = st.navigation(pages, position="sidebar")

ui.sidebar()
ui.header()
nav.run()
ui.footer()
