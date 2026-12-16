
from pathlib import Path
import pandas as pd

from src.config import PROCESSED_DATA_DIR, PROJECT_ROOT

ANALYTICS_DIR = PROJECT_ROOT / "data" / "analytics"
REPORTS_DIR = PROJECT_ROOT / "data" / "reports"

ANALYTICS_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

FILES = [
    "cities.csv",
    "customers.csv",
    "customer_feedback.csv",
    "delivery_partners.csv",
    "menu.csv",
    "orders.csv",
    "order_items.csv",
    "payments.csv",
    "promotions.csv",
    "restaurants.csv",
    "traffic.csv",
    "weather.csv",
]

audit_results = []


def record_audit(table, column, missing_before, missing_after,
                 action, status):
    audit_results.append({
        "table_name": table,
        "column_name": column,
        "missing_before": missing_before,
        "missing_after": missing_after,
        "action": action,
        "status": status,
    })


def process_table(filename):
    table = Path(filename).stem
    source_path = PROCESSED_DATA_DIR / filename
    output_path = ANALYTICS_DIR / filename

    if not source_path.exists():
        raise FileNotFoundError(f"Missing processed file: {source_path}")

    df = pd.read_csv(
        source_path,
        dtype=str,
        keep_default_na=False,
        encoding="utf-8-sig"
    )

    print(f"\nProcessing {filename} ...")

    # Add missing indicators before any transformations.
    for column in df.columns:
        missing_mask = (
            df[column].isna()
            | df[column].astype("string").str.strip().eq("")
        )

        missing_count = int(missing_mask.sum())

        if missing_count > 0:
            indicator = f"{column}_was_missing"

            if indicator not in df.columns:
                df[indicator] = missing_mask.astype("int8")

            record_audit(
                table,
                column,
                missing_count,
                missing_count,
                "Preserved missing values; added missing indicator",
                "REVIEW"
            )

    # Validated business rule:
    # Blank CouponCode means no coupon because Discount = 0
    # for all 13,281 blank CouponCode orders.
    if table == "orders" and "CouponCode" in df.columns:
        coupon_mask = (
            df["CouponCode"].isna()
            | df["CouponCode"].astype("string").str.strip().eq("")
        )

        if "Discount" not in df.columns:
            raise ValueError("Discount column missing from orders.csv")

        discount = pd.to_numeric(
            df["Discount"], errors="coerce"
        )

        invalid_mask = coupon_mask & (
            discount.isna() | discount.ne(0)
        )

        if invalid_mask.any():
            raise ValueError(
                "CouponCode business rule failed: "
                "blank CouponCode has non-zero or missing Discount."
            )

        count = int(coupon_mask.sum())
        df.loc[coupon_mask, "CouponCode"] = "NO_COUPON"

        record_audit(
            table,
            "CouponCode",
            count,
            0,
            "Replaced blank with NO_COUPON after Discount=0 validation",
            "PASS"
        )

    # Do not blindly impute financial, identity, location,
    # weather, rating, or descriptive fields.
    df.to_csv(output_path, index=False, encoding="utf-8-sig")

    print(f"Saved: {output_path}")
    print(f"Rows: {len(df):,}")


def main():
    print("\nSTARTING ANALYTICAL DATA PREPARATION")
    print("=" * 65)

    for filename in FILES:
        process_table(filename)

    audit_df = pd.DataFrame(audit_results)

    audit_path = REPORTS_DIR / "imputation_audit_report.csv"
    audit_df.to_csv(audit_path, index=False, encoding="utf-8-sig")

    print("\n" + "=" * 65)
    print("ANALYTICAL DATA PREPARATION COMPLETED")
    print(f"Tables processed: {len(FILES)}")
    print(f"Audit report: {audit_path}")
    print(f"Output folder: {ANALYTICS_DIR}")


if __name__ == "__main__":
    main()
