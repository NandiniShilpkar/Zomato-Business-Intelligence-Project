from pathlib import Path
import json
import re
import pandas as pd

BASE = Path("data/processed")
REPORTS = Path("data/reports")
REPORTS.mkdir(parents=True, exist_ok=True)

def load_csv(name):
    path = BASE / name
    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path}")
    return pd.read_csv(path)

def date_format_counts(series):
    values = series.dropna().astype(str).str.strip()

    def classify(value):
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
            return "ISO_YYYY_MM_DD"
        if re.fullmatch(r"\d{4}\.\d{2}\.\d{2}", value):
            return "DOT_YYYY_MM_DD"
        if re.fullmatch(r"\d{2}/\d{2}/\d{4}", value):
            return "SLASH_DD_OR_MM_AMBIGUOUS"
        if re.fullmatch(r"\d{2}-\d{2}-\d{4}", value):
            return "DASH_DD_OR_MM_AMBIGUOUS"
        return "OTHER_FORMAT"

    return values.map(classify).value_counts().to_dict()

orders = load_csv("orders.csv")
items = load_csv("order_items.csv")
menu = load_csv("menu.csv")
promotions = load_csv("promotions.csv")

orders["DeliveryTimeMinutes"] = pd.to_numeric(
    orders["DeliveryTimeMinutes"], errors="coerce"
)

candidate = orders[
    orders["OrderStatus"].isin(["Delivered", "Delivered Late"])
    & (orders["DeliveryTimeMinutes"] > 0)
].copy()

candidate_ids = set(candidate["OrderID"])
candidate_items = items[items["OrderID"].isin(candidate_ids)].copy()

# Order item to menu linkage
item_menu = candidate_items.merge(
    menu,
    on="FoodItemID",
    how="left",
    indicator=True,
    suffixes=("_order_item", "_menu")
)

matched_items = item_menu[item_menu["_merge"] == "both"]
unmatched_items = item_menu[item_menu["_merge"] != "both"]

# Order-level item coverage
orders_with_items = candidate_items["OrderID"].nunique()
orders_without_items = len(candidate_ids - set(candidate_items["OrderID"]))

item_counts = candidate_items.groupby("OrderID").size()

# Menu feature availability
menu_feature_coverage = {}
for column in ["FoodName", "Category", "Price", "PreparationTime", "Availability"]:
    if column in matched_items.columns:
        menu_feature_coverage[column] = int(
            matched_items[column].notna().sum()
        )

# Price comparison: order-time UnitPrice vs current menu Price.
price_comparison = None
if "UnitPrice" in matched_items.columns and "Price" in matched_items.columns:
    unit_price = pd.to_numeric(matched_items["UnitPrice"], errors="coerce")
    menu_price = pd.to_numeric(matched_items["Price"], errors="coerce")
    valid = unit_price.notna() & menu_price.notna()

    price_comparison = {
        "rows_with_both_prices": int(valid.sum()),
        "equal_prices": int((unit_price[valid] == menu_price[valid]).sum()),
        "different_prices": int((unit_price[valid] != menu_price[valid]).sum()),
        "comparison_note": (
            "Difference does not establish an error; menu price may be a "
            "current snapshot while UnitPrice may reflect order-time price."
        )
    }

# Coupon code linkage to promotions
candidate_coupon_orders = candidate[
    candidate["CouponCode"].notna()
    & candidate["CouponCode"].astype(str).str.strip().ne("")
]

promotion_codes = set(
    promotions["CouponCode"].dropna().astype(str).str.strip()
)
order_codes = candidate_coupon_orders["CouponCode"].astype(str).str.strip()

matched_coupon_orders = int(order_codes.isin(promotion_codes).sum())
unmatched_coupon_orders = int((~order_codes.isin(promotion_codes)).sum())

promotion_date_audit = {}
for column in ["StartDate", "EndDate"]:
    if column in promotions.columns:
        promotion_date_audit[column] = date_format_counts(promotions[column])

report = {
    "audit": "Phase 21B candidate source audit",
    "source_folder": str(BASE),
    "candidate_definition": (
        "OrderStatus in Delivered/Delivered Late and DeliveryTimeMinutes > 0"
    ),
    "candidate_orders": int(len(candidate)),
    "order_item_audit": {
        "candidate_orders_with_items": int(orders_with_items),
        "candidate_orders_without_items": int(orders_without_items),
        "candidate_order_item_rows": int(len(candidate_items)),
        "unique_candidate_orders_in_items": int(candidate_items["OrderID"].nunique()),
        "orders_with_multiple_item_rows": int((item_counts > 1).sum()),
        "orders_with_one_item_row": int((item_counts == 1).sum()),
        "item_rows_with_menu_match": int(len(matched_items)),
        "item_rows_without_menu_match": int(len(unmatched_items)),
        "menu_feature_non_null_counts": menu_feature_coverage,
        "unit_price_vs_current_menu_price": price_comparison
    },
    "promotion_audit": {
        "candidate_orders_with_coupon_code": int(len(candidate_coupon_orders)),
        "candidate_coupon_orders_matching_promotion_code": matched_coupon_orders,
        "candidate_coupon_orders_not_matching_promotion_code": unmatched_coupon_orders,
        "promotion_rows": int(len(promotions)),
        "promotion_unique_coupon_codes": int(
            promotions["CouponCode"].nunique()
        ),
        "promotion_date_format_counts": promotion_date_audit
    },
    "eligibility_decision": (
        "No new feature approved by this audit. Historical availability, "
        "effective dates, and prediction-time accessibility still require evidence."
    )
}

json_path = REPORTS / "phase21b_candidate_source_audit.json"
csv_path = REPORTS / "phase21b_candidate_source_audit.csv"

json_path.write_text(json.dumps(report, indent=4, default=str), encoding="utf-8")

rows = []
def flatten(obj, prefix=""):
    for key, value in obj.items():
        name = f"{prefix}.{key}" if prefix else key
        if isinstance(value, dict):
            flatten(value, name)
        else:
            rows.append({"metric": name, "value": str(value)})

flatten(report)
pd.DataFrame(rows).to_csv(csv_path, index=False)

print("\nPHASE 21B CANDIDATE SOURCE AUDIT")
print("=" * 65)
print(json.dumps(report, indent=4, default=str))
print("\nReports saved:")
print(json_path)
print(csv_path)
print("\nNo source or dataset files were modified.")
