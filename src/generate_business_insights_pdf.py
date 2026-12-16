
from pathlib import Path
import re

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, KeepTogether
)

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "reports" / "phase24b_eda" / "phase24b_eda_business_findings.md"
OUTPUT = ROOT / "reports" / "phase24b_eda" / "Zomato_Business_Insights_Report.pdf"

if not SOURCE.exists():
    raise FileNotFoundError(f"Source report not found: {SOURCE}")

text = SOURCE.read_text(encoding="utf-8")
lines = text.splitlines()

styles = getSampleStyleSheet()

styles.add(ParagraphStyle(
    name="ReportTitle", parent=styles["Title"],
    fontName="Helvetica-Bold", fontSize=19,
    leading=24, alignment=TA_CENTER,
    textColor=colors.HexColor("#17365D"),
    spaceAfter=14
))
styles.add(ParagraphStyle(
    name="SectionHeading", parent=styles["Heading2"],
    fontSize=13, leading=17,
    textColor=colors.HexColor("#176B87"),
    spaceBefore=12, spaceAfter=7
))
styles.add(ParagraphStyle(
    name="BodyCustom", parent=styles["BodyText"],
    fontSize=9, leading=13, spaceAfter=6
))
styles.add(ParagraphStyle(
    name="SmallCustom", parent=styles["BodyText"],
    fontSize=7, leading=9
))

def clean_markdown(value):
    import html
    value = html.escape(value, quote=False)
    value = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", value)
    value = re.sub(r"\*(.+?)\*", r"<i>\1</i>", value)
    value = re.sub(
        r"`(.+?)`",
        r"<font name='Courier'>\1</font>",
        value
    )
    return value

story = []
story.append(Spacer(1, 10))
table_rows = []

def flush_table():
    global table_rows
    if not table_rows:
        return

    converted = []
    for row in table_rows:
        converted.append([
            Paragraph(clean_markdown(cell), styles["SmallCustom"])
            for cell in row
        ])

    col_count = max(len(row) for row in converted)
    available_width = A4[0] - 36 * mm
    widths = [available_width / col_count] * col_count

    table = Table(converted, colWidths=widths, repeatRows=1, hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#B7C9D6")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#F1F5F8")]),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(Spacer(1, 5))
    story.append(table)
    story.append(Spacer(1, 8))
    table_rows = []

i = 0
while i < len(lines):
    line = lines[i].strip()

    if not line or line == "---":
        flush_table()
        i += 1
        continue

    if line.startswith("|"):
        cells = [c.strip() for c in line.strip("|").split("|")]
        if all(re.fullmatch(r"[-: ]+", c or " ") for c in cells):
            i += 1
            continue
        table_rows.append(cells)
        i += 1
        continue

    flush_table()

    if line.startswith("# "):
        story.append(Paragraph(clean_markdown(line[2:]), styles["ReportTitle"]))
    elif line.startswith("## "):
        story.append(Paragraph(clean_markdown(line[3:]), styles["SectionHeading"]))
    elif line.startswith("### "):
        story.append(Paragraph(clean_markdown(line[4:]), styles["Heading3"]))
    elif line.startswith("- ") or line.startswith("* "):
        story.append(Paragraph(
            "&#8226; " + clean_markdown(line[2:]),
            styles["BodyCustom"]
        ))
    elif re.match(r"^\d+\.\s", line):
        story.append(Paragraph(clean_markdown(line), styles["BodyCustom"]))
    else:
        story.append(Paragraph(clean_markdown(line), styles["BodyCustom"]))

    i += 1

flush_table()

def add_page_number(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#666666"))
    canvas.drawString(18 * mm, 12 * mm, "Zomato Business Intelligence Project")
    canvas.drawRightString(A4[0] - 18 * mm, 12 * mm, f"Page {doc.page}")
    canvas.restoreState()

doc = SimpleDocTemplate(
    str(OUTPUT),
    pagesize=A4,
    rightMargin=18 * mm,
    leftMargin=18 * mm,
    topMargin=18 * mm,
    bottomMargin=20 * mm,
    title="Zomato Business Insights Report",
    author="Zomato BI Project"
)

doc.build(story, onFirstPage=add_page_number, onLaterPages=add_page_number)

assert OUTPUT.exists() and OUTPUT.stat().st_size > 1000

print("\nBUSINESS INSIGHTS PDF GENERATION SUCCESSFUL")
print("=" * 45)
print("PDF:", OUTPUT)
print("File size:", round(OUTPUT.stat().st_size / 1024, 2), "KB")
print("Validation: PASS")
