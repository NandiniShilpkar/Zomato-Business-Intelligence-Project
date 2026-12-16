from pathlib import Path
from zipfile import ZipFile, BadZipFile
import hashlib
import re

downloads = Path.home() / "Downloads"

archives = [
    downloads / "Zomato_Business_Intelligence_Project_Starter.zip",
    downloads / "Zomato_Business_Intelligence_Project_Starter (1).zip"
]

print("\nPHASE 22B – STARTER ARCHIVE INVESTIGATION")
print("=" * 75)

expected_csvs = {
    "cities.csv", "customers.csv", "customer_feedback.csv",
    "delivery_partners.csv", "menu.csv", "orders.csv",
    "order_items.csv", "payments.csv", "promotions.csv",
    "restaurants.csv", "traffic.csv", "weather.csv"
}

archive_hashes = []

for archive in archives:
    print(f"\nARCHIVE: {archive.name}")

    if not archive.exists():
        print("NOT FOUND")
        continue

    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    archive_hashes.append((archive.name, digest))

    print("Size:", archive.stat().st_size)
    print("SHA256:", digest)

    try:
        with ZipFile(archive) as z:
            entries = z.infolist()
            names = [x.filename for x in entries]

            print("Entries:", len(entries))

            csv_names = {
                Path(n).name for n in names
                if n.lower().endswith(".csv")
            }

            print("Expected raw CSVs found:",
                  len(expected_csvs.intersection(csv_names)), "/ 12")

            print("\nARCHIVE FILE LIST")
            for item in entries:
                print(f"{item.file_size:>12} bytes  {item.filename}")

            print("\nDOCUMENTATION CONTENT")
            docs = [
                x for x in entries
                if not x.is_dir()
                and Path(x.filename).name.lower().startswith(
                    ("readme", "license", "citation", "metadata", "dataset")
                )
                and Path(x.filename).suffix.lower() in (
                    ".md", ".txt", ".json", ".yaml", ".yml", ".csv"
                )
            ]

            if not docs:
                print("No obvious README/license/citation/metadata file.")

            for item in docs:
                print(f"\n--- {item.filename} ---")
                if item.file_size > 500_000:
                    print("Skipped: documentation file is unusually large.")
                    continue

                content = z.read(item).decode("utf-8", errors="replace")
                print(content[:12000])

    except BadZipFile:
        print("ERROR: Invalid ZIP archive.")

print("\nARCHIVE COMPARISON")
if len(archive_hashes) == 2:
    print("Identical SHA256:", archive_hashes[0][1] == archive_hashes[1][1])

# -------------------------------------------------------
# Inspect exact project documentation/source references
# -------------------------------------------------------

print("\nPROJECT SOURCE REFERENCES")
print("=" * 75)

root = Path(".")
excluded = {
    ".venv", "venv", "__pycache__", "node_modules",
    "models", ".git"
}

patterns = re.compile(
    r"kaggle\.com|dataset source|data source|downloaded from|"
    r"provided by|original dataset|zomato dataset",
    re.IGNORECASE
)

for folder in ["documentation", "src", "."]:
    base = root / folder if folder != "." else root
    if not base.exists():
        continue

    for path in base.rglob("*"):
        if not path.is_file():
            continue

        relative = path.relative_to(root)

        if any(part in excluded for part in relative.parts):
            continue

        if "data" in relative.parts:
            continue

        if path.suffix.lower() not in {
            ".md", ".txt", ".py", ".sql", ".json"
        }:
            continue

        try:
            lines = path.read_text(
                encoding="utf-8", errors="ignore"
            ).splitlines()

            for number, line in enumerate(lines, 1):
                if patterns.search(line):
                    print(f"\n{relative}:{number}")
                    print(line.strip()[:500])

        except Exception:
            pass

print("\nINVESTIGATION COMPLETE")
print("No archive files extracted or modified.")
print("No datasets or models modified.")
