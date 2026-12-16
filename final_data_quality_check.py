import pandas as pd

checks = {
    "orders": ["FoodCost", "DeliveryFee", "Discount", "GST"],
    "order_items": ["Quantity", "UnitPrice"],
}

for table, columns in checks.items():
    df = pd.read_csv(f"data/processed/{table}.csv")

    print(f"\n{table.upper()}")
    for col in columns:
        values = pd.to_numeric(df[col], errors="coerce")
        print(
            f"{col}: negative={int((values < 0).sum())}, "
            f"missing={int(values.isna().sum())}"
        )

print("\nEXCEPTION REPORT")
e = pd.read_csv("data/reports/data_exceptions_report.csv")
print(e["issue"].value_counts().to_string())

print("\nMISSING VALUES REPORT")
m = pd.read_csv("data/reports/missing_values_report.csv")
print(m.to_string(index=False))
