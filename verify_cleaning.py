import pandas as pd
from pathlib import Path

print("\n1. PANDAS VERSION")
print(pd.__version__)

print("\n2. RAW CUSTOMERS CITY SAMPLE")
raw = pd.read_csv("data/raw/customers.csv", dtype=str, keep_default_na=False)
print(raw["City"].head(15).tolist())

print("\n3. PROCESSED CUSTOMERS CITY SAMPLE")
processed = pd.read_csv("data/processed/customers.csv", dtype=str, keep_default_na=False)
print(processed["City"].head(15).tolist())

print("\n4. PROCESSED CUSTOMERS DATA TYPES")
print(processed.dtypes.to_string())

print("\n5. MISSING VALUE DETECTION")
for file in ["customers.csv", "orders.csv", "customer_feedback.csv"]:
    df = pd.read_csv(Path("data/processed") / file, dtype=str, keep_default_na=False)
    print(f"\n{file}")
    print("Empty strings:", int((df == "").sum().sum()))
    print("Whitespace-only strings:", int(df.apply(
        lambda col: col.map(lambda x: isinstance(x, str) and x.strip() == "")
    ).sum().sum()))
    print("Pandas NA values:", int(df.isna().sum().sum()))

print("\n6. MISSING REPORT CONTENT")
print(repr(Path("data/reports/missing_values_report.csv").read_text(encoding="utf-8-sig")))
