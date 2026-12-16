import pandas as pd

for table, columns in {
    "orders": ["FinalAmount"],
    "order_items": ["TotalPrice"],
}.items():

    df = pd.read_csv(f"data/processed/{table}.csv")

    print(f"\n{table.upper()}")
    for col in columns:
        values = pd.to_numeric(df[col], errors="coerce")
        print(f"{col}:")
        print("  Missing:", values.isna().sum())
        print("  Numeric:", values.notna().sum())
        print("  Negative:", (values < 0).sum())

print("\nRECONSTRUCTION REPORT")
r = pd.read_csv("data/reports/financial_reconstruction_report.csv")
print(r.groupby(["table_name", "column_name"]).size())
print("Total:", len(r))
