
from pathlib import Path
import re

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak,
    Image, Table, TableStyle, KeepTogether
)

ROOT = Path(__file__).resolve().parents[1]
REPORT_DIR = ROOT / "reports" / "phase24b_eda"
CHART_DIR = ROOT / "reports" / "phase24a_eda" / "charts"

SOURCE = REPORT_DIR / "phase24b_eda_business_findings.md"
OUTPUT = REPORT_DIR / "Zomato_EDA_Report.pdf"

if not SOURCE.exists():
    raise FileNotFoundError(f"Missing report: {SOURCE}")

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(
    name="CoverTitle", parent=styles["Title"],
    fontSize=23, leading=30, alignment=TA_CENTER,
    textColor=colors.HexColor("#B22222"), spaceAfter=18
))
styles.add(ParagraphStyle(
    name="Section", parent=styles["Heading2"],
    fontSize=13, leading=17, textColor=colors.HexColor("#8B1A1A"),
    spaceBefore=12, spaceAfter=7
))
styles.add(ParagraphStyle(
    name="BodyCustom", parent=styles["BodyText"],
    fontSize=8.5, leading=12, spaceAfter=6
))
styles.add(ParagraphStyle(
    name="SmallCustom", parent=styles["BodyText"],
    fontSize=7, leading=9
))

def clean_text(value):
    value = value.replace("&", "&amp;")
    value = value.replace("<", "&lt;").replace(">", "&gt;")
    value = re.sub(r"\*\*(.*?)\*\*", r"<b>\1</b>", value)
    value = re.sub(r"`(.*?)`", r"<font name='Courier'>\1</font>", value)
    return value

doc = SimpleDocTemplate(
    str(OUTPUT), pagesize=A4,
    rightMargin=0.55 * inch, leftMargin=0.55 * inch,
    topMargin=0.6 * inch, bottomMargin=0.6 * inch
)

story = [
    Spacer(1, 1.3 * inch),
    Paragraph("ZOMATO", styles["CoverTitle"]),
    Paragraph("BUSINESS INTELLIGENCE PROJECT", styles["Heading1"]),
    Spacer(1, 12),
    Paragraph("Exploratory Data Analysis Report", styles["Title"]),
    Spacer(1, 18),
    Paragraph(
        "Data Analysis | Business Findings | Visual Analytics",
        styles["BodyCustom"]
    ),
    Spacer(1, 1.5 * inch),
    Paragraph("Prepared as part of the Zomato BI & Machine Learning Capstone",
              styles["BodyCustom"]),
    PageBreak()
]

markdown = SOURCE.read_text(encoding="utf-8")
for line in markdown.splitlines():
    line = line.strip()
    if not line:
        story.append(Spacer(1, 4))
    elif line.startswith("# "):
        story.append(Paragraph(clean_text(line[2:]), styles["Heading1"]))
    elif line.startswith("## "):
        story.append(Paragraph(clean_text(line[3:]), styles["Section"]))
    elif line.startswith("### "):
        story.append(Paragraph(clean_text(line[4:]), styles["Heading3"]))
    elif line.startswith(("- ", "* ")):
        story.append(Paragraph(
            "&#8226; " + clean_text(line[2:]), styles["BodyCustom"]
        ))
    elif re.match(r"^\d+\.\s", line):
        story.append(Paragraph(clean_text(line), styles["BodyCustom"]))
    elif line.startswith("|"):
        continue
    elif line.startswith("---"):
        story.append(Spacer(1, 8))
    else:
        story.append(Paragraph(clean_text(line), styles["BodyCustom"]))

charts = sorted(CHART_DIR.glob("*.png"))
if charts:
    story.append(PageBreak())
    story.append(Paragraph("EDA VISUALIZATION GALLERY", styles["Heading1"]))
    story.append(Paragraph(
        f"Total chart images included: {len(charts)}",
        styles["BodyCustom"]
    ))
    for chart in charts:
        img = Image(str(chart))
        img._restrictSize(6.8 * inch, 4.2 * inch)
        block = [
            Paragraph(clean_text(chart.stem.replace("_", " ")),
                      styles["Section"]),
            img,
            Spacer(1, 12)
        ]
        story.append(KeepTogether(block))

def footer(canvas, document):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.grey)
    canvas.drawString(0.55 * inch, 0.35 * inch, "Zomato BI Project | EDA Report")
    canvas.drawRightString(
        A4[0] - 0.55 * inch, 0.35 * inch,
        f"Page {document.page}"
    )
    canvas.restoreState()

doc.build(story, onFirstPage=footer, onLaterPages=footer)

print("PDF GENERATION: SUCCESS")
print(f"PDF: {OUTPUT}")
print(f"Charts included: {len(charts)}")
print(f"PDF size: {OUTPUT.stat().st_size:,} bytes")
