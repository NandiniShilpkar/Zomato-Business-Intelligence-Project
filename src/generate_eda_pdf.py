
from pathlib import Path
import re
import html

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak,
    Image, Table, TableStyle, KeepTogether
)

ROOT = Path(__file__).resolve().parents[1]

SOURCE = ROOT / "reports" / "phase24b_eda" / "phase24b_eda_business_findings.md"
CHART_DIR = ROOT / "reports" / "phase24a_eda" / "charts"
OUTPUT_DIR = ROOT / "reports" / "phase24b_eda"
OUTPUT = OUTPUT_DIR / "Zomato_EDA_Report.pdf"

if not SOURCE.exists():
    raise FileNotFoundError(f"EDA findings file not found: {SOURCE}")

if not CHART_DIR.exists():
    raise FileNotFoundError(f"Chart directory not found: {CHART_DIR}")

charts = sorted(CHART_DIR.glob("*.png"))

if not charts:
    raise RuntimeError("No PNG charts found. PDF was not generated.")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

styles = getSampleStyleSheet()

styles.add(ParagraphStyle(
    name="CoverTitle",
    parent=styles["Title"],
    fontName="Helvetica-Bold",
    fontSize=23,
    leading=29,
    alignment=TA_CENTER,
    textColor=colors.HexColor("#17365D"),
    spaceAfter=18
))

styles.add(ParagraphStyle(
    name="CoverSubtitle",
    parent=styles["Normal"],
    fontSize=13,
    leading=19,
    alignment=TA_CENTER,
    textColor=colors.HexColor("#526477")
))

styles.add(ParagraphStyle(
    name="SectionHeading",
    parent=styles["Heading1"],
    fontSize=16,
    leading=20,
    textColor=colors.HexColor("#17365D"),
    spaceBefore=13,
    spaceAfter=8
))

styles.add(ParagraphStyle(
    name="SubHeading",
    parent=styles["Heading2"],
    fontSize=12,
    leading=16,
    textColor=colors.HexColor("#24527A"),
    spaceBefore=9,
    spaceAfter=5
))

styles.add(ParagraphStyle(
    name="BodyCustom",
    parent=styles["BodyText"],
    fontSize=9,
    leading=13,
    alignment=TA_LEFT,
    spaceAfter=6
))

styles.add(ParagraphStyle(
    name="SmallCustom",
    parent=styles["BodyText"],
    fontSize=8,
    leading=11
))

styles.add(ParagraphStyle(
    name="ChartCaption",
    parent=styles["BodyText"],
    fontSize=9,
    leading=12,
    alignment=TA_CENTER,
    textColor=colors.HexColor("#526477"),
    spaceAfter=8
))


def page_decoration(canvas,doc):
    canvas.saveState()
    width, height = A4

    if doc.page > 1:
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#526477"))
        canvas.drawString(18 * mm, height - 12 * mm,
                          "Zomato Business Intelligence | EDA Report")
        canvas.setStrokeColor(colors.HexColor("#D9E2F3"))
        canvas.line(18 * mm, height - 15 * mm,
                    width - 18 * mm, height - 15 * mm)

        canvas.drawRightString(
            width - 18 * mm, 10 * mm, f"Page {doc.page}"
        )

    canvas.restoreState()


def inline_markup(text):
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"\*(.+?)\*", r"<i>\1</i>", text)
    text = re.sub(r"`(.+?)`", r"<font name='Courier'>\1</font>", text)
    return text


def is_table_row(line):
    return line.strip().startswith("|") and line.strip().endswith("|")


def parse_table(lines):
    rows = []

    for line in lines:
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]

        if all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells):
            continue

        rows.append([
            Paragraph(inline_markup(cell), styles["SmallCustom"])
            for cell in cells
        ])

    if not rows:
        return None

    col_count = max(len(row) for row in rows)
    for row in rows:
        row.extend([""] * (col_count - len(row)))

    available_width = A4[0] - 36 * mm
    col_widths = [available_width / col_count] * col_count

    table = Table(rows, colWidths=col_widths, repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#D9E2F3")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#F3F6FA")]),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))

    return table


story = []

# Cover page
story.append(Spacer(1, 45 * mm))
story.append(Paragraph(
    "ZOMATO BUSINESS INTELLIGENCE",
    styles["CoverTitle"]
))
story.append(Paragraph(
    "&amp; DELIVERY TIME PREDICTION PLATFORM",
    styles["CoverTitle"]
))
story.append(Spacer(1, 12 * mm))
story.append(Paragraph(
    "Exploratory Data Analysis (EDA) Report",
    styles["CoverSubtitle"]
))
story.append(Spacer(1, 8 * mm))
story.append(Paragraph(
    "Phase 24B — Business Findings and Visual Analysis",
    styles["CoverSubtitle"]
))
story.append(Spacer(1, 25 * mm))
story.append(Paragraph(
    "Prepared as part of the Business Intelligence and "
    "Machine Learning Capstone Project",
    styles["CoverSubtitle"]
))
story.append(Spacer(1, 12 * mm))
story.append(Paragraph(
    "Classification: Internal Training Use",
    styles["CoverSubtitle"]
))
story.append(PageBreak())

# Read and convert the existing Markdown report
lines = SOURCE.read_text(encoding="utf-8").splitlines()

i = 0
while i < len(lines):
    line = lines[i].strip()

    if not line or line == "---":
        story.append(Spacer(1, 3))
        i += 1
        continue

    # Markdown table
    if is_table_row(line):
        table_lines = []

        while i < len(lines) and is_table_row(lines[i].strip()):
            table_lines.append(lines[i].strip())
            i += 1

        table = parse_table(table_lines)
        if table:
            story.append(Spacer(1, 4))
            story.append(table)
            story.append(Spacer(1, 8))
        continue

    # Headings
    if line.startswith("# "):
        story.append(Paragraph(
            inline_markup(line[2:]), styles["SectionHeading"]
        ))
    elif line.startswith("## "):
        story.append(Paragraph(
            inline_markup(line[3:]), styles["SectionHeading"]
        ))
    elif line.startswith("### "):
        story.append(Paragraph(
            inline_markup(line[4:]), styles["SubHeading"]
        ))

    # Bullet points
    elif line.startswith("- ") or line.startswith("* "):
        story.append(Paragraph(
            "&#8226;&nbsp; " + inline_markup(line[2:]),
            styles["BodyCustom"]
        ))

    # Numbered points
    elif re.match(r"^\d+\.\s+", line):
        text = re.sub(r"^\d+\.\s+", "", line)
        story.append(Paragraph(
            "&#8226;&nbsp; " + inline_markup(text),
            styles["BodyCustom"]
        ))

    else:
        story.append(Paragraph(
            inline_markup(line), styles["BodyCustom"]
        ))

    i += 1

# Appendix containing all available EDA charts
story.append(PageBreak())
story.append(Paragraph(
    "Appendix — EDA Chart Gallery",
    styles["SectionHeading"]
))
story.append(Paragraph(
    f"This appendix contains {len(charts)} existing chart images "
    "generated during the project's EDA phase.",
    styles["BodyCustom"]
))
story.append(Spacer(1, 8))

for number, chart_path in enumerate(charts, start=1):
    chart = Image(str(chart_path))
    chart_width = A4[0] - 40 * mm
    chart_height = A4[1] - 65 * mm

    scale = min(
        chart_width / chart.imageWidth,
        chart_height / chart.imageHeight
    )

    chart.drawWidth = chart.imageWidth * scale
    chart.drawHeight = chart.imageHeight * scale

    story.append(KeepTogether([
        Paragraph(
            f"Chart {number}: {inline_markup(chart_path.stem)}",
            styles["ChartCaption"]
        ),
        chart,
        Spacer(1, 8)
    ]))

doc = SimpleDocTemplate(
    str(OUTPUT),
    pagesize=A4,
    rightMargin=18 * mm,
    leftMargin=18 * mm,
    topMargin=21 * mm,
    bottomMargin=18 * mm,
    title="Zomato EDA Report",
    author="Zomato BI Project"
)

doc.build(
    story,
    onFirstPage=page_decoration,
    onLaterPages=page_decoration
)

if not OUTPUT.exists() or OUTPUT.stat().st_size < 10000:
    raise RuntimeError("PDF validation failed.")

print("\nEDA PDF GENERATION SUCCESSFUL")
print("=" * 45)
print("Charts included:", len(charts))
print("PDF:", OUTPUT)
print("File size:", round(OUTPUT.stat().st_size / 1024, 2), "KB")
print("Validation: PASS")
