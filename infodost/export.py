"""Reading list and quiz exports: Markdown and PDF.

The PDF uses bundled Noto fonts with HarfBuzz text shaping (fpdf2 +
uharfbuzz), so Hindi, Marathi, Bengali, Tamil, Telugu, Gujarati, Kannada,
Malayalam, Punjabi and Urdu print correctly, not as broken letters."""

from __future__ import annotations

from datetime import datetime

from fpdf import FPDF

from . import APP_NAME, APP_URL, COMPANY, FONTS
from . import languages as L
from .text import trim

ATTRIBUTION = "Article text from Wikipedia (https://www.wikipedia.org), CC BY-SA 4.0."
FONT_FILES = {
    "Latin": "NotoSans-Regular.ttf",
    "Devanagari": "NotoSansDevanagari-Regular.ttf",
    "Bengali": "NotoSansBengali-Regular.ttf",
    "Tamil": "NotoSansTamil-Regular.ttf",
    "Telugu": "NotoSansTelugu-Regular.ttf",
    "Gujarati": "NotoSansGujarati-Regular.ttf",
    "Kannada": "NotoSansKannada-Regular.ttf",
    "Malayalam": "NotoSansMalayalam-Regular.ttf",
    "Gurmukhi": "NotoSansGurmukhi-Regular.ttf",
    "Arabic": "NotoNaskhArabic-Regular.ttf",
}
NAVY = (15, 71, 132)
MUTED = (91, 107, 122)
AMBER = (242, 169, 59)


# ------------------------------------------------------------------ markdown
def reading_list_markdown(items: list[dict], now: datetime | None = None) -> str:
    now = now or datetime.now()
    out = ["# My InfoDost reading list", "",
           f"_{len(items)} articles · saved {now:%d %b %Y} · {APP_URL}_", ""]
    for i, it in enumerate(items, 1):
        lang = L.get(it.get("lang"))
        out.append(f"## {i}. {it['title']}")
        meta = [lang.name]
        if it.get("description"):
            meta.insert(0, it["description"])
        out.append(f"_{' · '.join(meta)}_  ")
        out.append(f"{it['url']}")
        out.append("")
        if it.get("extract"):
            out.append(trim(it["extract"], 900))
            out.append("")
        if it.get("note"):
            out.append(f"> **My note:** {it['note']}")
            out.append("")
    out += ["---", ATTRIBUTION, f"Made with {APP_NAME} by {COMPANY['name']} · {COMPANY['website']}", ""]
    return "\n".join(out)


def quiz_markdown(title: str, questions: list[dict]) -> str:
    out = [f"# Quiz: {title}", ""]
    for i, q in enumerate(questions, 1):
        out.append(f"**{i}. {q['question']}**")
        out += [f"- {chr(65 + j)}. {o}" for j, o in enumerate(q["options"])]
        out.append("")
    out += ["---", "## Answers", ""]
    for i, q in enumerate(questions, 1):
        line = f"{i}. {chr(65 + q['answer'])}. {q['options'][q['answer']]}"
        if q.get("explanation"):
            line += f" — {q['explanation']}"
        out.append(line)
    out += ["", ATTRIBUTION, f"Made with {APP_NAME} by {COMPANY['name']}", ""]
    return "\n".join(out)


# ----------------------------------------------------------------------- pdf
class _PDF(FPDF):
    def __init__(self):
        super().__init__(format="A4")
        self.set_margins(18, 18, 18)
        self.set_auto_page_break(True, margin=18)
        for key, file in FONT_FILES.items():
            self.add_font(key, "", str(FONTS / file))
        self.add_font("Latin", "B", str(FONTS / "NotoSans-Bold.ttf"))
        self.set_text_shaping(True)
        self.set_fallback_fonts([k for k in FONT_FILES if k != "Latin"], exact_match=False)

    def footer(self):
        self.set_y(-12)
        self.set_font("Latin", size=8)
        self.set_text_color(*MUTED)
        self.cell(0, 6, f"{APP_NAME} by {COMPANY['name']} · {COMPANY['website']}   ·   page {self.page_no()}",
                  align="C")


def _font_for(lang_code: str) -> str:
    script = L.get(lang_code).script
    return script if script in FONT_FILES else "Latin"


def reading_list_pdf(items: list[dict], now: datetime | None = None) -> bytes:
    now = now or datetime.now()
    pdf = _PDF()
    pdf.add_page()
    pdf.set_fill_color(*NAVY)
    pdf.rect(0, 0, 210, 30, style="F")
    pdf.set_fill_color(*AMBER)
    pdf.rect(0, 30, 210, 1.6, style="F")
    pdf.set_xy(18, 9)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Latin", "B", 18)
    pdf.cell(0, 8, "My InfoDost reading list")
    pdf.set_xy(18, 18)
    pdf.set_font("Latin", size=9.5)
    pdf.cell(0, 6, f"{len(items)} articles · {now:%d %b %Y} · {APP_URL}")
    pdf.set_y(38)
    width = pdf.epw
    for i, it in enumerate(items, 1):
        code = L.valid(it.get("lang"))
        rtl = L.get(code).rtl
        align = "R" if rtl else "L"
        if pdf.get_y() > 250:
            pdf.add_page()
        pdf.set_text_color(*NAVY)
        pdf.set_font(_font_for(code), size=14)
        pdf.multi_cell(width, 7.5, f"{i}. {it['title']}", align=align, new_x="LMARGIN", new_y="NEXT")
        pdf.set_text_color(*MUTED)
        pdf.set_font(_font_for(code), size=9.5)
        meta = " · ".join(x for x in (it.get("description", ""), L.get(code).name) if x)
        pdf.multi_cell(width, 5.2, meta, align=align, new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Latin", size=8.5)
        pdf.set_text_color(16, 120, 180)
        pdf.multi_cell(width, 5, it["url"], link=it["url"], new_x="LMARGIN", new_y="NEXT")
        if it.get("extract"):
            pdf.ln(1)
            pdf.set_text_color(20, 35, 31)
            pdf.set_font(_font_for(code), size=10.5)
            pdf.multi_cell(width, 5.8, trim(it["extract"], 900), align=align, new_x="LMARGIN", new_y="NEXT")
        if it.get("note"):
            pdf.ln(1)
            pdf.set_text_color(122, 80, 0)
            pdf.set_font(_font_for(L.guess(it["note"])), size=10)
            pdf.multi_cell(width, 5.6, f"My note: {it['note']}", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(3)
        pdf.set_draw_color(227, 232, 240)
        pdf.line(18, pdf.get_y(), 192, pdf.get_y())
        pdf.ln(4)
    pdf.set_text_color(*MUTED)
    pdf.set_font("Latin", size=8.5)
    pdf.multi_cell(width, 5, ATTRIBUTION, new_x="LMARGIN", new_y="NEXT")
    return bytes(pdf.output())
