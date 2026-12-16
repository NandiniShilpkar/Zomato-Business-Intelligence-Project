from pathlib import Path
import pandas as pd
import json

BASE = Path("data/processed")
REPORTS = Path("data/reports")
REPORTS.mkdir(parents=True, exist_ok=True)

orders = pd.read_csv(BASE / "orders.csv")
items = pd.read_csv(BASE / "order_items.csv")

orders["DeliveryTimeMinutes"] = pd.to_numeric(
    orders["DeliveryTimeMinutes"], errors="coerce"
)

candidate = orders[
    orders["OrderStatus"].isin(["Delivered", "Delivered Late"])
    & (orders["DeliveryTimeMinutes"] > 0)
]

df = items[items["OrderID"].isin(candidate["OrderID"])].copy()

for col in ["Quantity", "UnitPrice", "TotalPrice"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

negative_quantity = df[df["Quantity"] < 0].copy()
missing_total = df[df["TotalPrice"].isna()].copy()

negative_quantity.to_csv(
    REPORTS / "phase21d_negative_quantity_records.csv",
    index=False
)

missing_total.to_csv(
    REPORTS / "phase21d_missing_total_price_records.csv",
    index=False
)

negative_quantity["ExpectedTotal"] = (
    negative_quantity["Quantity"] * negative_quantity["UnitPrice"]
)

missing_total["ExpectedTotal"] = (
    missing_total["Quantity"] * missing_total["UnitPrice"]
)

summary = {
    "negative_quantity_records": len(negative_quantity),
    "negative_quantity_unique_orders": int(
        negative_quantity["OrderID"].nunique()
    ),
    "negative_quantity_values": {
        str(k): int(v)
        for k, v in negative_quantity["Quantity"].value_counts().items()
    },
    "negative_quantity_expected_total_range": {
        "minimum": float(negative_quantity["ExpectedTotal"].min()),
        "maximum": float(negative_quantity["ExpectedTotal"].max())
    },
    "missing_total_price_records": len(missing_total),
    "missing_total_price_unique_orders": int(
        missing_total["OrderID"].nunique()
    ),
    "missing_total_expected_values": (
        missing_total[
            ["OrderItemID", "OrderID", "Quantity", "UnitPrice", "ExpectedTotal"]
        ].to_dict(orient="records")
    ),
    "decision": "Investigate only. No values reconstructed or changed."
}

path = REPORTS / "phase21d_item_anomaly_summary.json"
path.write_text(json.dumps(summary, indent=4), encoding="utf-8")

print("\nPHASE 21D – ITEM ANOMALY INVESTIGATION")
print("=" * 60)
print(json.dumps(summary, indent=4))
print("\nFiles saved:")
print("data/reports/phase21d_negative_quantity_records.csv")
print("data/reports/phase21d_missing_total_price_records.csv")
print(path)
print("\nNo source datasets modified.")
