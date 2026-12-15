"""Ibtidaa Tech brand constants, SDG colours and page CSS (same look as the
other Ibtidaa Tech Streamlit apps: AgriSpectra, DocSawal, VoiceRang)."""

from __future__ import annotations

import html
import re

from . import APP_NAME, APP_VERSION, ASSETS, COMPANY

LOGO_PNG = ASSETS / "logo.png"
LOGO_SVG = ASSETS / "logo.svg"
IBTIDAA_LOGO = ASSETS / "ibtidaa-logo-card.png"

BRAND = {
    "primary": "#0F4784",
    "primary_dark": "#0A3361",
    "accent": "#F2A93B",
    "cyan": "#10A6D8",
    "pink": "#E5487B",
    "green": "#3CB371",
    "bg": "#F6F8FC",
    "card": "#FFFFFF",
    "ink": "#14231F",
    "muted": "#5B6B7A",
    "border": "#E3E8F0",
}

# Official UN SDG colours.
SDG = {
    4: {"color": "#C5192D", "en": "Quality Education", "hi": "गुणवत्तापूर्ण शिक्षा", "label": "SDG 4"},
    16: {"color": "#00689D", "en": "Access to information", "hi": "सूचना तक पहुँच", "label": "SDG 16.10"},
    9: {"color": "#FD6925", "en": "Industry, Innovation & Infrastructure", "hi": "उद्योग, नवाचार और बुनियादी ढाँचा",
        "label": "SDG 9"},
}
SDGS = (4, 16, 9)
SDG_URL = "https://sdgs.un.org/goals/goal{n}"


def logo_svg(size: int = 46) -> str:
    svg = re.sub(r"<!--.*?-->", "", LOGO_SVG.read_text(encoding="utf-8"), flags=re.DOTALL)
    svg = re.sub(r">\s+<", "><", svg.strip())
    return svg.replace('width="64" height="64"', f'width="{size}" height="{size}"', 1)


def css() -> str:
    b = BRAND
    return f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Noto+Sans+Devanagari:wght@400;600&display=swap');
.block-container {{ padding-top: 3.2rem; padding-bottom: 1rem; max-width: 1200px; }}
html, body, [class*="css"] {{ font-family: 'Inter', 'Segoe UI', 'Noto Sans Devanagari', sans-serif; }}
.id-header {{
    display:flex; align-items:center; gap:14px; padding:14px 20px; margin-bottom:14px;
    background: linear-gradient(110deg, {b['primary']} 0%, {b['primary_dark']} 70%, #0b2f52 100%);
    border-radius:16px; color:#fff; box-shadow:0 6px 20px rgba(15,71,132,.18);
}}
.id-header .t1 {{ font-size:1.45rem; font-weight:700; letter-spacing:.2px; line-height:1.2; }}
.id-header .t2 {{ font-size:.88rem; opacity:.9; }}
.id-header a.pill, .id-header a.pill:hover {{
    margin-left:auto; background:{b['accent']}; color:#1b1300 !important; font-weight:600; font-size:.78rem;
    padding:5px 12px; border-radius:999px; white-space:nowrap; text-decoration:none !important;
}}
.id-line {{ height:4px; border-radius:4px; margin:-8px 0 16px 0;
    background:linear-gradient(90deg,#FFFFFF,{b['cyan']} 30%,{b['accent']} 55%,{b['pink']} 75%,{b['green']}); }}
.id-card {{ background:{b['card']}; border:1px solid {b['border']}; border-radius:14px; padding:16px 18px;
    box-shadow:0 1px 3px rgba(16,24,40,.05); height:100%; }}
.id-card h4 {{ margin:0 0 6px 0; color:{b['primary']}; font-size:1.02rem; }}
.id-card p {{ margin:0; color:{b['muted']}; font-size:.92rem; }}
.id-sdg-card {{ border-left:6px solid var(--c); }}
.id-hero {{ background: radial-gradient(1200px 300px at 0% 0%, #e8f1fb 0%, {b['bg']} 60%);
    border:1px solid {b['border']}; border-radius:18px; padding:20px 24px; margin-bottom:12px; }}
.id-hero h1 {{ color:{b['primary']}; font-size:1.6rem; line-height:1.25; margin:0 0 8px 0; padding:0; }}
.id-hero p {{ color:{b['ink']}; font-size:.98rem; margin:0; }}
a.id-sdg {{ display:inline-flex; align-items:center; gap:8px; padding:6px 12px 6px 6px; margin:3px 6px 3px 0;
    border-radius:999px; background:#fff; border:1px solid {b['border']}; font-size:.86rem;
    color:{b['ink']} !important; text-decoration:none !important; }}
a.id-sdg b {{ color:#fff; border-radius:999px; padding:2px 9px; font-size:.8rem; }}
.id-meta {{ color:{b['muted']}; font-size:.9rem; margin:-4px 0 8px 0; }}
.id-pill {{ display:inline-block; padding:2px 10px; margin:2px 4px 2px 0; border-radius:999px; font-size:.8rem;
    background:#EAF0F8; color:{b['primary']}; border:1px solid {b['border']}; }}
.id-tool {{ font-family: ui-monospace, Menlo, Consolas, monospace; font-size:.84rem; }}
.id-ok {{ color:#11845c; font-weight:600; }}
.id-bad {{ color:#b42318; font-weight:600; }}
.id-event {{ border-left:4px solid {b['accent']}; padding:6px 12px; margin:6px 0; background:#fff;
    border-radius:0 10px 10px 0; }}
.id-event b {{ color:{b['primary']}; }}
.id-rtl {{ direction:rtl; text-align:right; font-family:'Noto Naskh Arabic','Noto Nastaliq Urdu',serif;
    font-size:1.08rem; line-height:1.9; }}
.id-stats {{ display:flex; flex-wrap:wrap; gap:10px; margin:6px 0 12px 0; }}
.id-stats div {{ background:#fff; border:1px solid {b['border']}; border-radius:12px; padding:8px 14px; min-width:110px; }}
.id-stats span {{ display:block; color:{b['muted']}; font-size:.78rem; }}
.id-stats b {{ color:{b['primary']}; font-size:1.05rem; }}
.id-attr {{ color:{b['muted']}; font-size:.78rem; }}
.id-status {{ font-size:.82rem; line-height:1.55; color:{b['ink']}; }}
.id-status .on {{ color:#11845c; font-weight:600; }}
.id-status .off {{ color:{b['muted']}; }}
.id-footer {{ margin-top:28px; padding:14px 4px 4px 4px; border-top:1px solid {b['border']};
    color:{b['muted']}; font-size:.84rem; text-align:center; }}
.id-footer a {{ color:{b['primary']}; text-decoration:none; }}
div[data-testid="stMetric"] {{ background:#fff; border:1px solid {b['border']}; border-radius:12px; padding:10px 14px; }}
</style>
"""


def header_html(tagline: str, by: str) -> str:
    return f"""<div class="id-header">{logo_svg(46)}
<div><div class="t1">{html.escape(APP_NAME)}</div><div class="t2">{html.escape(tagline)}</div></div>
<a class="pill" href="{COMPANY['website']}" target="_blank">{html.escape(by)}</a></div>
<div class="id-line"></div>"""


def footer_html(year: int, rights: str) -> str:
    c = COMPANY
    return f"""<div class="id-footer">&copy; {year} {html.escape(rights)}<br>
<a href="{c['website']}" target="_blank">ibtidaatech.com</a> &middot;
<a href="mailto:{c['email']}">{c['email']}</a> &middot;
<a href="{c['linkedin']}" target="_blank">LinkedIn</a> &middot;
<a href="{c['youtube']}" target="_blank">YouTube</a> &middot;
<a href="{c['instagram']}" target="_blank">Instagram</a> &middot;
<a href="{c['whatsapp']}" target="_blank">WhatsApp</a> &middot;
{html.escape(APP_NAME)} v{APP_VERSION}</div>"""


def sdg_badges(goals, lang: str = "en") -> str:
    out = []
    for g in goals:
        info = SDG[g]
        out.append(f'<a class="id-sdg" href="{SDG_URL.format(n=g)}" target="_blank">'
                   f'<b style="background:{info["color"]}">{info["label"]}</b>{html.escape(info[lang])}</a>')
    return "".join(out)


def card(title: str, body: str, color: str | None = None) -> str:
    style = f' style="--c:{color}"' if color else ""
    cls = "id-card id-sdg-card" if color else "id-card"
    return f'<div class="{cls}"{style}><h4>{html.escape(title)}</h4><p>{html.escape(body)}</p></div>'
