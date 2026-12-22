"""Lina's CV as PDF, styled after Saad's CV (Georgia name, Arial body,
ruled section headings, generous spacing, ATS-safe single column).

Usage: python cv/build_pdf.py [output.pdf]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (HRFlowable, ListFlowable, ListItem, Paragraph,
                               SimpleDocTemplate)

ROOT = Path(__file__).resolve().parent
INK = colors.HexColor("#1a1a1a")
MUTED = colors.HexColor("#555555")
RULE = colors.HexColor("#8a8a8a")

FONT_DIR = Path(r"C:\Windows\Fonts")
for name, file in {
    "Arial": "arial.ttf", "Arial-Bold": "arialbd.ttf",
    "Arial-Italic": "ariali.ttf", "Arial-BoldItalic": "arialbi.ttf",
    "Georgia-Bold": "georgiab.ttf",
}.items():
    pdfmetrics.registerFont(TTFont(name, str(FONT_DIR / file)))
pdfmetrics.registerFontFamily("Arial", normal="Arial", bold="Arial-Bold",
                              italic="Arial-Italic", boldItalic="Arial-BoldItalic")

name_style = ParagraphStyle("name", fontName="Georgia-Bold", fontSize=21, leading=24,
                            alignment=TA_CENTER, textColor=INK, spaceAfter=4)
tag_style = ParagraphStyle("tag", fontName="Arial", fontSize=8.6, leading=11,
                           alignment=TA_CENTER, textColor=MUTED, spaceAfter=3)
contact_style = ParagraphStyle("contact", fontName="Arial", fontSize=8.6, leading=11,
                               alignment=TA_CENTER, textColor=INK, spaceAfter=3)
avail_style = ParagraphStyle("avail", fontName="Arial-Italic", fontSize=8.6, leading=11,
                            alignment=TA_CENTER, textColor=INK, spaceAfter=6)
section_style = ParagraphStyle("section", fontName="Arial-Bold", fontSize=9.6, leading=11.5,
                               textColor=INK, spaceBefore=4, spaceAfter=1)
entry_style = ParagraphStyle("entry", fontName="Arial-Bold", fontSize=9.2, leading=12.4,
                             textColor=INK, spaceBefore=2, spaceAfter=1.5)
body_style = ParagraphStyle("body", fontName="Arial", fontSize=9.2, leading=12.0,
                            textColor=INK, spaceAfter=1.5)
plain_style = ParagraphStyle("plain", parent=body_style, textColor=MUTED, spaceAfter=5)
line_style = ParagraphStyle("line", parent=body_style, spaceAfter=1)


def _split_heading(heading: str) -> tuple[str, str]:
    if "|" in heading:
        left, right = heading.split("|", 1)
        return left.strip(), right.strip()
    return heading.strip(), ""


def _entry(entry: dict) -> Paragraph:
    left, right = _split_heading(entry["heading"])
    dates = f'  <font color="#555555" size="8.8">{entry["dates"]}</font>' if entry.get("dates") else ""
    right_html = f" | <i>{right}</i>" if right else ""
    return Paragraph(f"<b>{left}</b>{right_html}{dates}", entry_style)


def _bullets(items: list[str]) -> ListFlowable:
    return ListFlowable(
        [ListItem(Paragraph(i, body_style), leftIndent=11) for i in items],
        bulletType="bullet", start="•", bulletFontName="Arial", bulletFontSize=7.5,
        leftIndent=11, bulletOffsetY=-0.5, spaceAfter=0,
    )


def _label_line(text: str) -> Paragraph:
    if ":" in text:
        label, rest = text.split(":", 1)
        return Paragraph(f"<b>{label} :</b>{rest}", line_style)
    return Paragraph(text, line_style)


def build(out: Path) -> None:
    content = json.loads((ROOT / "cv_content.json").read_text(encoding="utf-8"))
    # Private contact details are kept out of git (see .gitignore).
    local = ROOT / "contact.local.json"
    if local.exists():
        content["contact"] = json.loads(local.read_text(encoding="utf-8"))["contact"]

    doc = SimpleDocTemplate(str(out), pagesize=A4,
                            leftMargin=18 * mm, rightMargin=18 * mm,
                            topMargin=10 * mm, bottomMargin=9 * mm,
                            title="Lina Yeou - CV", author="Lina Yeou")
    story = [
        Paragraph(content["name"], name_style),
        Paragraph(content["tagline"], tag_style),
        Paragraph(content["contact"], contact_style),
        Paragraph(content["availability"], avail_style),
        HRFlowable(width="100%", thickness=0.7, color=RULE, spaceBefore=2, spaceAfter=0),
    ]

    for section in content["sections"]:
        story.append(Paragraph(section["title"], section_style))
        story.append(HRFlowable(width="100%", thickness=0.7, color=RULE,
                                spaceBefore=0, spaceAfter=3))
        if section["type"] == "paragraph":
            story.append(Paragraph(section["text"], body_style))
        elif section["type"] == "bullets":
            story.append(_bullets(section["bullets"]))
        elif section["type"] == "lines":
            for line in section["lines"]:
                story.append(_label_line(line))
        elif section["type"] == "entries":
            for entry in section["entries"]:
                story.append(_entry(entry))
                if entry.get("bullets"):
                    if section["title"].startswith("FORMATION"):
                        for b in entry["bullets"]:
                            story.append(Paragraph(b, plain_style))
                    else:
                        story.append(_bullets(entry["bullets"]))

    doc.build(story)
    print("wrote", out)


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "Lina_Yeou_CV_Master_FR.pdf"
    build(target)
