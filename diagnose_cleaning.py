import pandas as pd
from pathlib import Path

print("\n1. MISSING VALUES BY TABLE AND COLUMN")

for file in sorted(Path("data/processed").glob("*.csv")):
    if file.name == "city_mapping.csv":
        continue

    df = pd.read_csv(file, keep_default_na=True)
    missing = df.isna().sum()
    missing = missing[missing > 0]

    if not missing.empty:
        print(f"\n{file.name}")
        print(missing.to_string())

print("\n2. EXCEPTION REPORT COLUMNS")
exceptions = pd.read_csv("data/reports/data_exceptions_report.csv")
print(exceptions.columns.tolist())

print("\n3. EXCEPTION COUNTS BY REFERENCE COLUMN")
for col in ["column", "foreign_key", "issue", "details"]:
    if col in exceptions.columns:
        print(f"\nGrouped by {col}:")
        print(exceptions[col].value_counts(dropna=False).head(20).to_string())

print("\n4. FIRST 15 EXCEPTION ROWS")
print(exceptions.head(15).to_string(index=False))
