from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
from docx import Document
import re

archive = (
    Path.home() / "Downloads" /
    "Zomato_Business_Intelligence_Project_Starter.zip"
)

output = Path("data/reports/phase22c_prd_inspection.txt")
output.parent.mkdir(parents=True, exist_ok=True)

print("\nPHASE 22C – ORIGINAL PRD INSPECTION")
print("=" * 75)

with ZipFile(archive) as z:
    matches = [
        name for name in z.namelist()
        if name.lower().endswith("zomato_bi_project_prd.docx")
    ]

    if not matches:
        raise FileNotFoundError("PRD DOCX not found inside ZIP.")

    document_bytes = z.read(matches[0])

doc = Document(BytesIO(document_bytes))

lines = []

for paragraph in doc.paragraphs:
    text = paragraph.text.strip()
    if text:
        lines.append(text)

for table_number, table in enumerate(doc.tables, start=1):
    lines.append(f"\n[TABLE {table_number}]")
    for row in table.rows:
        lines.append(" | ".join(
            cell.text.replace("\n", " ").strip()
            for cell in row.cells
        ))

content = "\n".join(lines)
output.write_text(content, encoding="utf-8")

print("PRD:", matches[0])
print("Paragraphs:", len(doc.paragraphs))
print("Tables:", len(doc.tables))
print("Text characters:", len(content))

print("\nSOURCE / PROVENANCE / DATA GENERATION REFERENCES")
pattern = re.compile(
    r"source|dataset|data collection|generated|synthetic|"
    r"faker|kaggle|citation|reference|license|author|"
    r"provided|download|historical|snapshot|timestamp",
    re.IGNORECASE
)

for number, line in enumerate(lines, start=1):
    if pattern.search(line):
        print(f"\nLine {number}: {line[:1000]}")

print("\nCOMPLETE PRD TEXT")
print("=" * 75)
print(content[:30000])

print("\nSAVED:", output)
print("Original ZIP and datasets were not modified.")
