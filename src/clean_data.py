
from pathlib import Path
import pandas as pd

from src.config import RAW_DATA_DIR, PROCESSED_DATA_DIR, REPORTS_DIR

# --------------------------------------------------
# PROJECT CONFIGURATION
# --------------------------------------------------

PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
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

# City aliases identified during the data audit
CITY_MAPPING = {
    "madras": "Chennai",
    "new delhi": "Delhi",
    "baroda": "Vadodara",
    "bangalore": "Bengaluru",
    "bombay": "Mumbai",
    "calcutta": "Kolkata",
}

# Primary key candidates
PRIMARY_KEYS = {
    "cities": ["CityID"],
    "customers": ["CustomerID"],
    "customer_feedback": ["FeedbackID"],
    "delivery_partners": ["DeliveryPartnerID"],
    "menu": ["FoodItemID"],
    "orders": ["OrderID"],
    "order_items": ["OrderItemID"],
    "payments": ["PaymentID"],
    "promotions": ["PromotionID"],
    "restaurants": ["RestaurantID"],
    "traffic": ["TrafficID"],
    "weather": ["WeatherID"],
}

# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def clean_text_values(df):
    """Trim whitespace and convert blank strings to proper missing values."""
    for col in df.columns:
        df[col] = df[col].astype("string").str.strip()
        df[col] = df[col].mask(df[col].eq(""), pd.NA)

    return df

def standardize_city(df, canonical_cities=None):
    """Standardize city aliases and capitalization using master city names."""
    if "City" not in df.columns:
        return df

    if not canonical_cities:
        return df

    def map_city(value):
        if pd.isna(value):
            return value

        key = str(value).strip().casefold()
        key = CITY_MAPPING.get(key, key).casefold()

        return canonical_cities.get(key, str(value).strip())

    df["City"] = df["City"].apply(map_city)
    return df


def add_exception(exceptions, table, row_number, issue, column, value):
    exceptions.append({
        "table_name": table,
        "source_row_number": row_number,
        "issue": issue,
        "column_name": column,
        "problem_value": str(value) if pd.notna(value) else "",
    })

def numeric_series(df, column):
    """Return a numeric representation without changing the original column."""
    return pd.to_numeric(df[column], errors="coerce")


def apply_financial_rules(df, table, exceptions, reconstruction_results):
    """
    Reconstruct eligible missing financial values.
    Preserve suspicious negative values and existing mismatches.
    """
    if table == "orders":
        required = ["FoodCost", "DeliveryFee", "Discount", "GST", "FinalAmount"]

        if not all(col in df.columns for col in required):
            return df

        food = numeric_series(df, "FoodCost")
        fee = numeric_series(df, "DeliveryFee")
        discount = numeric_series(df, "Discount")
        gst = numeric_series(df, "GST")
        actual = numeric_series(df, "FinalAmount")

        # Flag negative FoodCost without modifying it.
        for index in df.index[food < 0]:
            add_exception(
                exceptions, table, index + 2,
                "NEGATIVE_FOOD_COST", "FoodCost", df.at[index, "FoodCost"]
            )

        # Validate existing values against the business formula.
        expected = food + fee - discount + gst
        mismatch = (
            actual.notna()
            & expected.notna()
            & (food >= 0)
            & ((actual - expected).abs() >= 0.01)
        )

        for index in df.index[mismatch]:
            add_exception(
                exceptions, table, index + 2,
                "FINAL_AMOUNT_FORMULA_MISMATCH",
                "FinalAmount",
                df.at[index, "FinalAmount"]
            )

        # Reconstruct only missing values with valid non-negative FoodCost.
        eligible = (
            actual.isna()
            & food.notna()
            & fee.notna()
            & discount.notna()
            & gst.notna()
            & (food >= 0)
        )

        for index in df.index[eligible]:
            reconstructed = round(float(expected.loc[index]), 2)
            df.at[index, "FinalAmount"] = str(reconstructed)

            reconstruction_results.append({
                "table_name": table,
                "source_row_number": index + 2,
                "column_name": "FinalAmount",
                "reconstructed_value": reconstructed,
                "formula": "FoodCost + DeliveryFee - Discount + GST",
            })

        # Record missing values that cannot be reconstructed.
        ineligible = actual.isna() & ~eligible

        for index in df.index[ineligible]:
            add_exception(
                exceptions, table, index + 2,
                "FINAL_AMOUNT_NOT_RECONSTRUCTABLE",
                "FinalAmount", ""
            )

    elif table == "order_items":
        required = ["Quantity", "UnitPrice", "TotalPrice"]

        if not all(col in df.columns for col in required):
            return df

        quantity = numeric_series(df, "Quantity")
        price = numeric_series(df, "UnitPrice")
        actual = numeric_series(df, "TotalPrice")

        # Flag negative quantities without modifying them.
        for index in df.index[quantity < 0]:
            add_exception(
                exceptions, table, index + 2,
                "NEGATIVE_QUANTITY", "Quantity", df.at[index, "Quantity"]
            )

        # Validate existing TotalPrice values for positive quantities.
        expected = quantity * price
        mismatch = (
            actual.notna()
            & expected.notna()
            & (quantity > 0)
            & (price >= 0)
            & ((actual - expected).abs() >= 0.01)
        )

        for index in df.index[mismatch]:
            add_exception(
                exceptions, table, index + 2,
                "TOTAL_PRICE_FORMULA_MISMATCH",
                "TotalPrice", df.at[index, "TotalPrice"]
            )

        # Reconstruct only missing values with positive quantities.
        eligible = (
            actual.isna()
            & quantity.notna()
            & price.notna()
            & (quantity > 0)
            & (price >= 0)
        )

        for index in df.index[eligible]:
            reconstructed = round(float(expected.loc[index]), 2)
            df.at[index, "TotalPrice"] = str(reconstructed)

            reconstruction_results.append({
                "table_name": table,
                "source_row_number": index + 2,
                "column_name": "TotalPrice",
                "reconstructed_value": reconstructed,
                "formula": "Quantity * UnitPrice",
            })

        # Record missing values that cannot be reconstructed.
        ineligible = actual.isna() & ~eligible

        for index in df.index[ineligible]:
            add_exception(
                exceptions, table, index + 2,
                "TOTAL_PRICE_NOT_RECONSTRUCTABLE",
                "TotalPrice", ""
            )

    return df


# --------------------------------------------------
# LOAD AND CLEAN RAW FILES
# --------------------------------------------------

data = {}
canonical_cities = {}
cleaning_results = []
missing_results = []
exceptions = []
duplicate_key_results = []
reconstruction_results = []

print("\nSTARTING ZOMATO DATA CLEANING")
print("=" * 65)

for filename in FILES:
    table = Path(filename).stem
    source_path = RAW_DATA_DIR / filename

    if not source_path.exists():
        raise FileNotFoundError(f"Missing raw file: {source_path}")

    print(f"\nProcessing {filename} ...")

    # Always read original raw data; never overwrite it.
    df = pd.read_csv(
        source_path,
        dtype=str,
        keep_default_na=False,
        encoding="utf-8-sig"
    )

    rows_before = len(df)

    # Trim whitespace and standardize blanks.
    df = clean_text_values(df)
    # Build master city lookup or standardize against it.
    if table == "cities":
        canonical_cities = {
            str(city).strip().casefold(): str(city).strip()
            for city in df["City"].dropna().unique()
        }
    else:
        df = standardize_city(df, canonical_cities)
    

    # Remove exact duplicate rows only.
    duplicate_count = int(df.duplicated().sum())
    df = df.drop_duplicates().copy()

    # Apply validated financial reconstruction and exception rules.
    df = apply_financial_rules(
        df,
        table,
        exceptions,
        reconstruction_results
    )

    # Record missing values after cleaning.
    missing_count = int(df.isna().sum().sum())
    print(f"DEBUG: {table} missing cells = {missing_count}")

    for column in df.columns:
        count = int(df[column].isna().sum())
        if count > 0:
            missing_results.append({
                "table_name": table,
                "column_name": column,
                "missing_count": count,
            })

    # Check duplicate primary keys after exact duplicate removal.
    pk_columns = PRIMARY_KEYS[table]

    if all(col in df.columns for col in pk_columns):
        duplicate_mask = df.duplicated(subset=pk_columns, keep=False)

        duplicate_key_results.append({
            "table_name": table,
            "primary_key": ", ".join(pk_columns),
            "duplicate_key_rows": int(duplicate_mask.sum()),
            "status": "PASS" if not duplicate_mask.any() else "REVIEW",
        })

        for index, row in df.loc[duplicate_mask].iterrows():
            key_value = " | ".join(
                str(row[col]) for col in pk_columns
            )
            add_exception(
                exceptions,
                table,
                index + 2,
                "DUPLICATE_PRIMARY_KEY",
                ", ".join(pk_columns),
                key_value
            )

    # Save cleaned dataset in processed folder.
    output_path = PROCESSED_DATA_DIR / filename
    df.to_csv(output_path, index=False, encoding="utf-8-sig")

    data[table] = df

    cleaning_results.append({
        "table_name": table,
        "rows_before": rows_before,
        "exact_duplicates_removed": duplicate_count,
        "rows_after": len(df),
        "missing_cells_after_cleaning": missing_count,
        "status": "PASS",
    })

    print(
        f"Rows: {rows_before:,} -> {len(df):,} | "
        f"Duplicates removed: {duplicate_count:,}"
    )


# --------------------------------------------------
# FOREIGN KEY / RELATIONSHIP VALIDATION
# --------------------------------------------------

print("\nVALIDATING DATA RELATIONSHIPS")
print("=" * 65)


def check_relationship(child_table, child_column,
                       parent_table, parent_column):

    child = data[child_table]
    parent = data[parent_table]

    valid_values = set(
        parent[parent_column].dropna().astype(str).str.strip()
    )

    for index, value in child[child_column].items():
        if pd.isna(value):
            continue

        if str(value).strip() not in valid_values:
            add_exception(
                exceptions,
                child_table,
                index + 2,
                "UNMATCHED_FOREIGN_KEY",
                child_column,
                value
            )


relationships = [
    ("customers", "City", "cities", "City"),
    ("restaurants", "City", "cities", "City"),
    ("delivery_partners", "City", "cities", "City"),
    ("weather", "City", "cities", "City"),
    ("traffic", "City", "cities", "City"),

    ("orders", "CustomerID", "customers", "CustomerID"),
    ("orders", "RestaurantID", "restaurants", "RestaurantID"),
    ("orders", "DeliveryPartnerID", "delivery_partners", "DeliveryPartnerID"),

    ("menu", "RestaurantID", "restaurants", "RestaurantID"),

    ("order_items", "OrderID", "orders", "OrderID"),
    ("order_items", "FoodItemID", "menu", "FoodItemID"),

    ("payments", "OrderID", "orders", "OrderID"),
    ("customer_feedback", "OrderID", "orders", "OrderID"),
]

for child_table, child_col, parent_table, parent_col in relationships:
    check_relationship(
        child_table, child_col, parent_table, parent_col
    )


# --------------------------------------------------
# SAVE AUDIT REPORTS
# --------------------------------------------------

cleaning_report = pd.DataFrame(cleaning_results)
reconstruction_report = pd.DataFrame(reconstruction_results)
missing_report = pd.DataFrame(missing_results)
exception_report = pd.DataFrame(exceptions)
duplicate_key_report = pd.DataFrame(duplicate_key_results)

cleaning_report.to_csv(
    REPORTS_DIR / "cleaning_report.csv", index=False
)

reconstruction_report.to_csv(
    REPORTS_DIR / "financial_reconstruction_report.csv",
    index=False
)

missing_report.to_csv(
    REPORTS_DIR / "missing_values_report.csv", index=False
)

exception_report.to_csv(
    REPORTS_DIR / "data_exceptions_report.csv", index=False
)

duplicate_key_report.to_csv(
    REPORTS_DIR / "duplicate_primary_key_report.csv", index=False
)


# --------------------------------------------------
# FINAL SUMMARY
# --------------------------------------------------

print("\n" + "=" * 65)
print("ZOMATO DATA CLEANING SUMMARY")
print("=" * 65)

print(cleaning_report.to_string(index=False))

print("\nTotal source rows:",
      f"{cleaning_report['rows_before'].sum():,}")

print("Exact duplicates removed:",
      f"{cleaning_report['exact_duplicates_removed'].sum():,}")

print("Processed rows:",
      f"{cleaning_report['rows_after'].sum():,}")

print("Missing values report rows:", len(missing_report))
print("Relationship / data exceptions:", len(exception_report))

print(
    "Financial values reconstructed:",
    len(reconstruction_report)
)

print(
    "Financial reconstruction report:",
    REPORTS_DIR / "financial_reconstruction_report.csv"
)

print("\nREPORTS SAVED:")
print(REPORTS_DIR / "cleaning_report.csv")
print(REPORTS_DIR / "missing_values_report.csv")
print(REPORTS_DIR / "data_exceptions_report.csv")
print(REPORTS_DIR / "duplicate_primary_key_report.csv")

print("\nCLEANED FILES SAVED TO:")
print(PROCESSED_DATA_DIR)

print("\nSUCCESS: Cleaning pipeline completed.")
