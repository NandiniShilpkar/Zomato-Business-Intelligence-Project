
"""Validate candidate primary and foreign keys in raw Zomato datasets."""

import pandas as pd
from pathlib import Path

RAW = Path("data/raw")
REPORT = Path("data/reports")

PRIMARY_KEYS = {
    "cities.csv": "CityID",
    "customers.csv": "CustomerID",
    "restaurants.csv": "RestaurantID",
    "menu.csv": "FoodItemID",
    "delivery_partners.csv": "DeliveryPartnerID",
    "orders.csv": "OrderID",
    "order_items.csv": "OrderItemID",
    "payments.csv": "PaymentID",
    "customer_feedback.csv": "FeedbackID",
    "promotions.csv": "PromotionID",
    "weather.csv": "WeatherID",
    "traffic.csv": "TrafficID",
}

FOREIGN_KEYS = [
    ("customers.csv", "City", "cities.csv", "City"),
    ("restaurants.csv", "City", "cities.csv", "City"),
    ("delivery_partners.csv", "City", "cities.csv", "City"),
    ("menu.csv", "RestaurantID", "restaurants.csv", "RestaurantID"),
    ("orders.csv", "CustomerID", "customers.csv", "CustomerID"),
    ("orders.csv", "RestaurantID", "restaurants.csv", "RestaurantID"),
    ("orders.csv", "DeliveryPartnerID", "delivery_partners.csv", "DeliveryPartnerID"),
    ("orders.csv", "CouponCode", "promotions.csv", "CouponCode"),
    ("order_items.csv", "OrderID", "orders.csv", "OrderID"),
    ("order_items.csv", "FoodItemID", "menu.csv", "FoodItemID"),
    ("payments.csv", "OrderID", "orders.csv", "OrderID"),
    ("customer_feedback.csv", "OrderID", "orders.csv", "OrderID"),
    ("weather.csv", "City", "cities.csv", "City"),
    ("traffic.csv", "City", "cities.csv", "City"),
]


def read_table(filename):
    """Read raw CSV values as strings to avoid ID type mismatches."""
    path = RAW / filename
    if not path.exists():
        raise FileNotFoundError(f"Missing dataset: {path}")
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def normalize_key(series):
    """Normalize whitespace and case for comparison only."""
    return series.astype(str).str.strip().str.casefold()


def audit_primary_keys():
    results = []

    for filename, key in PRIMARY_KEYS.items():
        df = read_table(filename)

        if key not in df.columns:
            results.append({
                "table": filename,
                "key": key,
                "rows": len(df),
                "null_keys": None,
                "duplicate_key_rows": None,
                "status": "COLUMN MISSING",
            })
            continue

        values = df[key].astype(str).str.strip()
        blank_count = int(values.eq("").sum())
        duplicate_count = int(
            values[values.ne("")].duplicated(keep=False).sum()
        )

        results.append({
            "table": filename,
            "key": key,
            "rows": len(df),
            "null_keys": blank_count,
            "duplicate_key_rows": duplicate_count,
            "status": (
                "REVIEW"
                if blank_count or duplicate_count
                else "PASS"
            ),
        })

    return pd.DataFrame(results)


def audit_foreign_keys():
    results = []

    for child_file, child_col, parent_file, parent_col in FOREIGN_KEYS:
        child = read_table(child_file)
        parent = read_table(parent_file)

        if child_col not in child.columns or parent_col not in parent.columns:
            results.append({
                "child_table": child_file,
                "child_column": child_col,
                "parent_table": parent_file,
                "parent_column": parent_col,
                "blank_values": None,
                "orphan_values": None,
                "status": "COLUMN MISSING",
            })
            continue

        child_values = normalize_key(child[child_col])
        parent_values = set(normalize_key(parent[parent_col]))
        nonblank = child_values[child_values.ne("")]
        orphan_count = int((~nonblank.isin(parent_values)).sum())

        results.append({
            "child_table": child_file,
            "child_column": child_col,
            "parent_table": parent_file,
            "parent_column": parent_col,
            "blank_values": int(child_values.eq("").sum()),
            "orphan_values": orphan_count,
            "status": "REVIEW" if orphan_count else "PASS",
        })

    return pd.DataFrame(results)


if __name__ == "__main__":
    REPORT.mkdir(parents=True, exist_ok=True)

    pk_report = audit_primary_keys()
    fk_report = audit_foreign_keys()

    pk_report.to_csv(REPORT / "primary_key_audit.csv", index=False)
    fk_report.to_csv(REPORT / "foreign_key_audit.csv", index=False)

    print("\nPRIMARY KEY AUDIT")
    print(pk_report.to_string(index=False))

    print("\nFOREIGN KEY AUDIT")
    print(fk_report.to_string(index=False))

    print("\nReports saved in data/reports/")
