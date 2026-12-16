from pathlib import Path
import pandas as pd
import json

BASE = Path("data/processed")
REPORTS = Path("data/reports")
REPORTS.mkdir(parents=True, exist_ok=True)

orders = pd.read_csv(BASE / "orders.csv")
items = pd.read_csv(BASE / "order_items.csv")
menu = pd.read_csv(BASE / "menu.csv")

orders["DeliveryTimeMinutes"] = pd.to_numeric(
    orders["DeliveryTimeMinutes"], errors="coerce"
)

candidate = orders[
    orders["OrderStatus"].isin(["Delivered", "Delivered Late"])
    & (orders["DeliveryTimeMinutes"] > 0)
].copy()

candidate_ids = set(candidate["OrderID"])

df = items[items["OrderID"].isin(candidate_ids)].merge(
    menu,
    on="FoodItemID",
    how="left",
    suffixes=("_item", "_menu"),
    validate="many_to_one"
)

for col in ["Quantity", "UnitPrice", "TotalPrice", "PreparationTime", "Price"]:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

quantity = df["Quantity"]
unit_price = df["UnitPrice"]
total_price = df["TotalPrice"]
prep = df["PreparationTime"]

summary = {
    "candidate_orders": int(len(candidate)),
    "candidate_item_rows": int(len(df)),
    "quantity": {
        "missing": int(quantity.isna().sum()),
        "zero": int((quantity == 0).sum()),
        "negative": int((quantity < 0).sum()),
        "positive": int((quantity > 0).sum())
    },
    "unit_price": {
        "missing": int(unit_price.isna().sum()),
        "zero": int((unit_price == 0).sum()),
        "negative": int((unit_price < 0).sum()),
        "positive": int((unit_price > 0).sum())
    },
    "total_price": {
        "missing": int(total_price.isna().sum()),
        "zero": int((total_price == 0).sum()),
        "negative": int((total_price < 0).sum()),
        "positive": int((total_price > 0).sum())
    },
    "preparation_time": {
        "missing": int(prep.isna().sum()),
        "zero": int((prep == 0).sum()),
        "negative": int((prep < 0).sum()),
        "positive": int((prep > 0).sum()),
        "minimum": float(prep.min()) if prep.notna().any() else None,
        "median": float(prep.median()) if prep.notna().any() else None,
        "maximum": float(prep.max()) if prep.notna().any() else None
    },
    "orders_with_multiple_items": int(
        (df.groupby("OrderID").size() > 1).sum()
    ),
    "decision": "Audit only. No new ML feature approved."
}

path = REPORTS / "phase21c_order_item_integrity.json"
path.write_text(json.dumps(summary, indent=4), encoding="utf-8")

print("\nPHASE 21C – ORDER ITEM INTEGRITY")
print("=" * 60)
print(json.dumps(summary, indent=4))
print(f"\nReport saved: {path}")
print("No source datasets modified.")
