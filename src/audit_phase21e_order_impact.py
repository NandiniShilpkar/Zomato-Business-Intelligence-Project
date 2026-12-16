from pathlib import Path
import pandas as pd
import json

BASE = Path("data/processed")
REPORTS = Path("data/reports")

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
df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce")

grouped = df.groupby("OrderID")["Quantity"].agg(
    total_rows="count",
    negative_rows=lambda x: (x < 0).sum(),
    positive_rows=lambda x: (x > 0).sum(),
    net_quantity="sum"
)

negative_orders = grouped[grouped["negative_rows"] > 0]
mixed_orders = grouped[
    (grouped["negative_rows"] > 0)
    & (grouped["positive_rows"] > 0)
]

negative_only_orders = grouped[
    (grouped["negative_rows"] > 0)
    & (grouped["positive_rows"] == 0)
]

summary = {
    "candidate_orders": int(len(candidate)),
    "orders_with_negative_quantity": int(len(negative_orders)),
    "orders_with_mixed_positive_negative_items": int(len(mixed_orders)),
    "orders_with_only_negative_quantity_rows": int(len(negative_only_orders)),
    "negative_quantity_order_rows": int(negative_orders["total_rows"].sum()),
    "negative_quantity_item_rows": int(
        (df["Quantity"] < 0).sum()
    ),
    "net_quantity_zero_orders": int(
        (negative_orders["net_quantity"] == 0).sum()
    ),
    "net_quantity_negative_orders": int(
        (negative_orders["net_quantity"] < 0).sum()
    )
}

REPORTS.mkdir(parents=True, exist_ok=True)

negative_orders.reset_index().to_csv(
    REPORTS / "phase21e_negative_quantity_order_summary.csv",
    index=False
)

(REPORTS / "phase21e_order_impact_summary.json").write_text(
    json.dumps(summary, indent=4),
    encoding="utf-8"
)

print("\nPHASE 21E – ORDER-LEVEL IMPACT")
print("=" * 60)
print(json.dumps(summary, indent=4))
print("\nNo source datasets modified.")
