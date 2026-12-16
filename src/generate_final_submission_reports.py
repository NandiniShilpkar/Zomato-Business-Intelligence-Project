
from pathlib import Path
import csv
import re

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table,
    TableStyle, PageBreak, KeepTogether
)

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

ROOT = Path(__file__).resolve().parents[1]
REPORT_DIR = ROOT / "reports" / "phase24b_eda"
CSV_FILE = REPORT_DIR / "phase24b_business_findings.csv"

INSIGHTS_PDF = REPORT_DIR / "Zomato_Business_Insights.pdf"
PRESENTATION_DIR = ROOT / "reports" / "final"
PRESENTATION = PRESENTATION_DIR / "Zomato_Final_Project_Presentation.pptx"

if not CSV_FILE.exists():
    raise FileNotFoundError(f"Findings CSV not found: {CSV_FILE}")

with CSV_FILE.open("r", encoding="utf-8-sig", newline="") as f:
    findings = list(csv.DictReader(f))

if not findings:
    raise ValueError("The findings CSV contains no records.")

PRESENTATION_DIR.mkdir(parents=True, exist_ok=True)

# ---------------- BUSINESS INSIGHTS PDF ----------------

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(
    name="ReportCover", parent=styles["Title"],
    fontSize=23, leading=29, alignment=TA_CENTER,
    textColor=colors.HexColor("#9E2424"), spaceAfter=20
))
styles.add(ParagraphStyle(
    name="SectionCustom", parent=styles["Heading2"],
    fontSize=14, leading=18,
    textColor=colors.HexColor("#9E2424"),
    spaceBefore=15, spaceAfter=8
))
styles.add(ParagraphStyle(
    name="BodyCustom", parent=styles["BodyText"],
    fontSize=9, leading=13, spaceAfter=6
))
styles.add(ParagraphStyle(
    name="SmallCustom", parent=styles["BodyText"],
    fontSize=7, leading=9
))

def safe(value):
    value = str(value or "")
    return (value.replace("&", "&amp;")
                 .replace("<", "&lt;")
                 .replace(">", "&gt;"))

story = [
    Spacer(1, 1.2 * inch),
    Paragraph("ZOMATO", styles["ReportCover"]),
    Paragraph("BUSINESS INTELLIGENCE PROJECT", styles["Title"]),
    Spacer(1, 18),
    Paragraph("Business Insights Report", styles["Heading1"]),
    Spacer(1, 18),
    Paragraph(
        "Operational performance, recorded order amounts, "
        "delivery, customer feedback and analytical findings.",
        styles["BodyCustom"]
    ),
    Spacer(1, 1.5 * inch),
    Paragraph(
        "Prepared from the project's SQL business findings.",
        styles["BodyCustom"]
    ),
    PageBreak()
]

story.append(Paragraph("Executive Overview", styles["Heading1"]))
story.append(Paragraph(
    f"This report organizes {len(findings)} recorded findings "
    "from the project's SQL analysis into business sections. "
    "Interpretations are reproduced from the findings file.",
    styles["BodyCustom"]
))
story.append(Spacer(1, 8))

sections = {}
for item in findings:
    section = item.get("section", "Other").strip() or "Other"
    sections.setdefault(section, []).append(item)

for section, items in sections.items():
    story.append(Paragraph(safe(section), styles["SectionCustom"]))
    rows = [["Metric", "Value", "Interpretation"]]
    for item in items:
        rows.append([
            Paragraph(safe(item.get("metric")), styles["SmallCustom"]),
            Paragraph(safe(item.get("value")), styles["SmallCustom"]),
            Paragraph(safe(item.get("interpretation")), styles["SmallCustom"])
        ])

    table = Table(rows, colWidths=[1.35*inch, 0.8*inch, 4.7*inch], repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#8B1E1E")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#CCCCCC")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#F5F5F5")]),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(table)
    story.append(Spacer(1, 10))

story.append(Paragraph("Interpretation and Data Limitations", styles["SectionCustom"]))
caveats = [
    "Recorded order amount is not independently verified revenue.",
    "Weather and traffic findings are descriptive and do not establish causation.",
    "The dataset's original publisher and data-generation methodology have not been independently verified.",
    "Delivery-time model performance was weak; the available predictors did not provide useful explanatory power.",
    "Churn classification metrics must be interpreted against the imbalanced-class baseline; the model did not demonstrate meaningful predictive lift."
]
for note in caveats:
    story.append(Paragraph("• " + safe(note), styles["BodyCustom"]))

def pdf_footer(canvas, document):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.grey)
    canvas.drawString(0.55*inch, 0.35*inch, "Zomato BI | Business Insights")
    canvas.drawRightString(A4[0]-0.55*inch, 0.35*inch, f"Page {document.page}")
    canvas.restoreState()

SimpleDocTemplate(
    str(INSIGHTS_PDF), pagesize=A4,
    rightMargin=0.55*inch, leftMargin=0.55*inch,
    topMargin=0.6*inch, bottomMargin=0.6*inch
).build(story, onFirstPage=pdf_footer, onLaterPages=pdf_footer)

# ---------------- FINAL POWERPOINT ----------------

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

RED = RGBColor(150, 30, 35)
DARK = RGBColor(35, 39, 47)
GREY = RGBColor(100, 105, 112)
LIGHT = RGBColor(246, 247, 249)
WHITE = RGBColor(255, 255, 255)

def add_background(slide, color=WHITE):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    slide.shapes._spTree.remove(shape._element)
    slide.shapes._spTree.insert(2, shape._element)

def add_footer(slide, number):
    box = slide.shapes.add_textbox(
        Inches(0.55), Inches(7.12), Inches(12.2), Inches(0.2)
    )
    p = box.text_frame.paragraphs[0]
    p.text = f"ZOMATO BUSINESS INTELLIGENCE PROJECT                                      {number}"
    p.font.size = Pt(8)
    p.font.color.rgb = GREY

def add_title(slide, title, subtitle=None):
    box = slide.shapes.add_textbox(
        Inches(0.65), Inches(0.35), Inches(12), Inches(0.65)
    )
    p = box.text_frame.paragraphs[0]
    p.text = title
    p.font.size = Pt(27)
    p.font.bold = True
    p.font.color.rgb = RED
    if subtitle:
        sub = slide.shapes.add_textbox(
            Inches(0.68), Inches(1.05), Inches(11.8), Inches(0.35)
        )
        sp = sub.text_frame.paragraphs[0]
        sp.text = subtitle
        sp.font.size = Pt(11)
        sp.font.color.rgb = GREY

def add_bullet_list(slide, lines, top=1.55, font_size=19):
    box = slide.shapes.add_textbox(
        Inches(0.9), Inches(top), Inches(11.5), Inches(5.1)
    )
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.12)
    tf.margin_right = Inches(0.12)
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = str(line)
        p.level = 0
        p.font.size = Pt(font_size)
        p.font.color.rgb = DARK
        p.space_after = Pt(16)

def add_slide(title, lines, subtitle=None, font_size=19):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_title(slide, title, subtitle)
    add_bullet_list(slide, lines, font_size=font_size)
    add_footer(slide, len(prs.slides))
    return slide

# 1 Cover
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide, DARK)
box = slide.shapes.add_textbox(Inches(1), Inches(1.65), Inches(11.3), Inches(1.2))
p = box.text_frame.paragraphs[0]
p.text = "ZOMATO"
p.font.size = Pt(44)
p.font.bold = True
p.font.color.rgb = WHITE
p.alignment = PP_ALIGN.CENTER

box = slide.shapes.add_textbox(Inches(1), Inches(3.0), Inches(11.3), Inches(1.0))
p = box.text_frame.paragraphs[0]
p.text = "BUSINESS INTELLIGENCE & ANALYTICS"
p.font.size = Pt(25)
p.font.bold = True
p.font.color.rgb = RGBColor(235, 185, 185)
p.alignment = PP_ALIGN.CENTER

box = slide.shapes.add_textbox(Inches(1.5), Inches(4.25), Inches(10.3), Inches(0.7))
p = box.text_frame.paragraphs[0]
p.text = "Operational Analysis | Delivery Prediction | Customer Churn"
p.font.size = Pt(16)
p.font.color.rgb = WHITE
p.alignment = PP_ALIGN.CENTER
add_footer(slide, 1)

# 2 Project overview
add_slide("Project Overview", [
    "End-to-end business intelligence and machine learning capstone.",
    "12 operational datasets covering customers, orders, restaurants, delivery, payments and related dimensions.",
    "Python, SQL, exploratory analysis, machine learning, Power BI and Streamlit.",
    "Objective: convert operational data into measurable business findings."
])

# 3 Data and analysis
add_slide("Data Engineering & Analysis", [
    "Inspected and profiled the supplied CSV datasets.",
    "Validated primary-key and foreign-key relationships.",
    "Prepared staging and analytics database schemas.",
    "Executed 24 SQL business questions and generated 40 EDA charts.",
    "Findings and source references are retained in the project reports."
])

# 4 KPI snapshot
ops = [x for x in findings if x.get("section", "").lower() == "operations"]
amounts = [x for x in findings if x.get("section", "").lower() == "amounts"]
kpi_lines = []
for wanted in ["Total orders", "Delivered share (%)", "Cancelled share (%)"]:
    match = next((x for x in ops if x.get("metric") == wanted), None)
    if match:
        kpi_lines.append(f"{match['metric']}: {match['value']}")
for wanted in ["Total recorded order amount"]:
    match = next((x for x in amounts if x.get("metric") == wanted), None)
    if match:
        kpi_lines.append(f"{match['metric']}: {match['value']}")
if not kpi_lines:
    kpi_lines = ["Refer to the Business Insights PDF for the complete KPI tables."]
add_slide("Operational KPI Snapshot", kpi_lines, font_size=21)

# 5-9 Findings grouped by CSV section
preferred = ["Operations", "Amounts", "Delivery", "Customers", "Restaurants",
             "Payments", "Feedback", "Geography"]
used = set()
slide_number = 5

for section in preferred:
    items = sections.get(section, [])
    if not items or slide_number > 9:
        continue
    lines = [
        f"{x.get('metric', '')}: {x.get('value', '')} — {x.get('interpretation', '')}"
        for x in items[:5]
    ]
    add_slide(f"{section} Insights", lines, font_size=15)
    used.add(section)
    slide_number += 1

# Fill remaining section slots with other available categories
for section, items in sections.items():
    if section in used or slide_number > 9:
        continue
    lines = [
        f"{x.get('metric', '')}: {x.get('value', '')} — {x.get('interpretation', '')}"
        for x in items[:5]
    ]
    add_slide(f"{section} Insights", lines, font_size=15)
    slide_number += 1

# Model findings
add_slide("Delivery Time Prediction", [
    "Compared Linear Regression, Decision Tree, Random Forest and Gradient Boosting.",
    "Linear Regression had the strongest overall test RMSE/R² among the tested models.",
    "Test R² was approximately zero, indicating very limited explanatory predictive power.",
    "The simple median baseline achieved lower MAE than the selected regression model.",
    "The model is not presented as meeting the PRD performance target."
], font_size=16)

add_slide("Customer Churn Classification", [
    "Defined churn as no order activity in the following 60 days.",
    "Used a historical 90-day observation window and customer-grouped evaluation.",
    "Compared Logistic Regression, Decision Tree, Random Forest and Gradient Boosting.",
    "The dataset was highly imbalanced, with approximately 89.85% churn observations.",
    "ROC-AUC was close to random and the all-churn baseline outperformed the selected model on F1.",
    "The classifier is not claimed as a successful predictive solution."
], font_size=15)

# Governance and limitations
add_slide("Data Governance & Limitations", [
    "Original dataset publisher and generation methodology are not independently verified.",
    "Ambiguous order dates were not guessed or silently corrected.",
    "Recorded order amount is not independently verified revenue.",
    "Weather and traffic relationships are descriptive, not causal.",
    "Model limitations and class imbalance are disclosed rather than hidden."
], font_size=16)

# Conclusion
add_slide("Conclusion & Next Steps", [
    "The project delivers a multi-table analytics workflow, SQL findings, EDA and dashboards.",
    "Power BI and Streamlit provide complementary dashboard interfaces.",
    "The strongest contribution is the documented operational analysis and data-quality process.",
    "Future work requires verified source data, stronger time-aware features and improved model signal.",
    "All model results should be interpreted with the stated limitations."
], font_size=16)

prs.save(str(PRESENTATION))

print("\nFINAL REPORT GENERATION: SUCCESS")
print(f"Business Insights PDF: {INSIGHTS_PDF}")
print(f"PDF size: {INSIGHTS_PDF.stat().st_size:,} bytes")
print(f"Presentation: {PRESENTATION}")
print(f"Slides: {len(prs.slides)}")
print(f"Findings included in PDF: {len(findings)}")
