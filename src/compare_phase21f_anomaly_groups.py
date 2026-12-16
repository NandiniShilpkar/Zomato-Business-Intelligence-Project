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
].copy()

items["Quantity"] = pd.to_numeric(items["Quantity"], errors="coerce")

negative_orders = set(
    items.loc[items["Quantity"] < 0, "OrderID"].unique()
)

candidate["item_anomaly_group"] = candidate["OrderID"].isin(
    negative_orders
).map({
    True: "Negative quantity present",
    False: "No negative quantity"
})

results = []

for group, data in candidate.groupby("item_anomaly_group"):
    target = data["DeliveryTimeMinutes"]

    results.append({
        "group": group,
        "orders": len(data),
        "delivered": int((data["OrderStatus"] == "Delivered").sum()),
        "delivered_late": int(
            (data["OrderStatus"] == "Delivered Late").sum()
        ),
        "mean_delivery_minutes": round(float(target.mean()), 3),
        "median_delivery_minutes": round(float(target.median()), 3),
        "p90_delivery_minutes": round(float(target.quantile(0.90)), 3),
        "p95_delivery_minutes": round(float(target.quantile(0.95)), 3),
        "maximum_delivery_minutes": int(target.max())
    })

comparison = pd.DataFrame(results)

comparison.to_csv(
    REPORTS / "phase21f_anomaly_group_comparison.csv",
    index=False
)

summary = {
    "candidate_orders": len(candidate),
    "anomaly_orders": len(negative_orders.intersection(
        set(candidate["OrderID"])
    )),
    "comparison": results,
    "decision": (
        "Descriptive comparison only. No orders removed, "
        "no target values modified, no features approved."
    )
}

(REPORTS / "phase21f_anomaly_group_comparison.json").write_text(
    json.dumps(summary, indent=4),
    encoding="utf-8"
)

print("\nPHASE 21F – ANOMALY GROUP COMPARISON")
print("=" * 65)
print(comparison.to_string(index=False))
print("\nReports saved:")
print("data/reports/phase21f_anomaly_group_comparison.csv")
print("data/reports/phase21f_anomaly_group_comparison.json")
print("\nNo source datasets modified.")
