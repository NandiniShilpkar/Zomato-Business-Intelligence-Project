import pandas as pd
from pathlib import Path

base = Path("data/processed")

cities = pd.read_csv(base / "cities.csv", dtype=str)
valid_cities = set(cities["City"].dropna().str.strip().str.casefold())

print("\n1. CITY VALUES NOT MATCHING THE MASTER CITY LIST")

for table in ["customers", "restaurants", "delivery_partners", "weather"]:
    df = pd.read_csv(base / f"{table}.csv", dtype=str)
    if "City" not in df.columns:
        continue

    values = df["City"].fillna("").str.strip()
    unmatched = df[
        values.ne("") &
        ~values.str.casefold().isin(valid_cities)
    ]

    print(f"\n{table}: {len(unmatched)} unmatched rows")
    print(
        unmatched["City"].value_counts().head(30).to_string()
        if not unmatched.empty else "No unmatched cities"
    )

print("\n2. FOREIGN KEY EXCEPTION BREAKDOWN")
exceptions = pd.read_csv("data/reports/data_exceptions_report.csv")

for table in exceptions["table_name"].unique():
    subset = exceptions[exceptions["table_name"] == table]
    print(f"\n{table}")
    print(subset["column_name"].value_counts().to_string())
    print("Problem values:")
    print(subset["problem_value"].value_counts().head(20).to_string())

print("\n3. CITY MASTER VALUES")
print(sorted(cities["City"].dropna().unique().tolist()))
