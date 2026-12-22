"""Fallback PDF build of Lina's CV with reportlab (same content as the DOCX).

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
from reportlab.platypus import (HRFlowable, ListFlowable, ListItem, Paragraph,
                               SimpleDocTemplate, Spacer)

ROOT = Path(__file__).resolve().parent
INK = colors.HexColor("#222222")
MUTED = colors.HexColor("#555555")

name_style = ParagraphStyle("name", fontName="Helvetica-Bold", fontSize=20, leading=23,
                            alignment=TA_CENTER, textColor=INK, spaceAfter=2)
tag_style = ParagraphStyle("tag", fontName="Helvetica", fontSize=8, leading=10,
                           alignment=TA_CENTER, textColor=MUTED, spaceAfter=2)
contact_style = ParagraphStyle("contact", fontName="Helvetica", fontSize=8, leading=10,
                               alignment=TA_CENTER, textColor=INK, spaceAfter=2)
avail_style = ParagraphStyle("avail", fontName="Helvetica-Oblique", fontSize=8, leading=10,
                            alignment=TA_CENTER, textColor=INK, spaceAfter=4)
section_style = ParagraphStyle("section", fontName="Helvetica-Bold", fontSize=10, leading=12,
                               textColor=INK, spaceBefore=7, spaceAfter=1)
entry_style = ParagraphStyle("entry", fontName="Helvetica-Bold", fontSize=8.6, leading=10.4,
                             textColor=INK, spaceBefore=3, spaceAfter=1)
body_style = ParagraphStyle("body", fontName="Helvetica", fontSize=8.4, leading=10.2,
                            textColor=INK, spaceAfter=1.5)
line_style = ParagraphStyle("line", parent=body_style, spaceAfter=1)


def build(out: Path) -> None:
    content = json.loads((ROOT / "cv_content.json").read_text(encoding="utf-8"))
    # Private contact details are kept out of git (see .gitignore).
    local = ROOT / "contact.local.json"
    if local.exists():
        content["contact"] = json.loads(local.read_text(encoding="utf-8"))["contact"]
    doc = SimpleDocTemplate(str(out), pagesize=A4,
                            leftMargin=16 * mm, rightMargin=16 * mm,
                            topMargin=14 * mm, bottomMargin=12 * mm,
                            title="Lina Yeou - CV", author="Lina Yeou")
    story = [
        Paragraph(content["name"], name_style),
        Paragraph(content["tagline"], tag_style),
        Paragraph(content["contact"], contact_style),
        Paragraph(content["availability"], avail_style),
    ]

    for section in content["sections"]:
        story.append(Paragraph(section["title"], section_style))
        story.append(HRFlowable(width="100%", thickness=0.6, color=colors.HexColor("#999999"),
                                spaceBefore=0, spaceAfter=2.5))
        if section["type"] == "paragraph":
            story.append(Paragraph(section["text"], body_style))
        elif section["type"] == "bullets":
            story.append(_bullets(section["bullets"]))
        elif section["type"] == "lines":
            for line in section["lines"]:
                story.append(Paragraph(line, line_style))
        elif section["type"] == "entries":
            for entry in section["entries"]:
                dates = f' · <font color="#555555" size="7.8">{entry["dates"]}</font>' if entry.get("dates") else ""
                story.append(Paragraph(entry["heading"] + dates, entry_style))
                if entry.get("bullets"):
                    story.append(_bullets(entry["bullets"]))

    doc.build(story)
    print("wrote", out)


def _bullets(items: list[str]):
    return ListFlowable(
        [ListItem(Paragraph(i, body_style), leftIndent=10) for i in items],
        bulletType="bullet", start="•", bulletFontSize=7, leftIndent=10, bulletOffsetY=-0.5,
    )


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "Lina_Yeou_CV_Master_FR.pdf"
    build(target)
