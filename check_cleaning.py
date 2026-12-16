from pathlib import Path
import pandas as pd

reports = Path("data/reports")

print("\n1. REPORT FILE SIZES")
for name in [
    "missing_values_report.csv",
    "data_exceptions_report.csv",
    "duplicate_primary_key_report.csv",
    "cleaning_report.csv"
]:
    path = reports / name
    print(f"{name}: {path.stat().st_size if path.exists() else 'NOT FOUND'} bytes")

print("\n2. EXCEPTIONS BY TABLE AND TYPE")
path = reports / "data_exceptions_report.csv"
if path.exists() and path.stat().st_size > 0:
    exceptions = pd.read_csv(path)
    if not exceptions.empty:
        print(exceptions.groupby(["table_name", "issue"]).size().to_string())
    else:
        print("No exception rows")
else:
    print("Exception report is empty or missing")

print("\n3. DUPLICATE PRIMARY KEY REPORT")
path = reports / "duplicate_primary_key_report.csv"
if path.exists() and path.stat().st_size > 0:
    print(pd.read_csv(path).to_string(index=False))
else:
    print("Duplicate report is empty or missing")

print("\n4. ACTUAL MISSING CELLS IN PROCESSED FILES")
for file in sorted(Path("data/processed").glob("*.csv")):
    df = pd.read_csv(file, keep_default_na=True)
    print(f"{file.name}: {int(df.isna().sum().sum())} missing cells")
