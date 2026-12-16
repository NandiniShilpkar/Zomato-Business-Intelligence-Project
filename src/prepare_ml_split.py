
from pathlib import Path
import json

import pandas as pd
from sklearn.model_selection import train_test_split

# --------------------------------------------------
# PHASE 15: REPRODUCIBLE TRAIN / TEST SPLIT
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = ROOT / "data" / "ml" / "baseline_delivery_time.csv"
OUTPUT_DIR = ROOT / "data" / "ml" / "split"
REPORT_DIR = ROOT / "data" / "reports"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)

RANDOM_STATE = 42
TEST_SIZE = 0.20

EXPECTED_ROWS = 13426
FEATURES = ["OrderHour", "OrderMinute"]
TARGET = "DeliveryTimeMinutes"
ID_COLUMN = "OrderID"

# 1. Load and validate source
df = pd.read_csv(INPUT_FILE)

required_columns = [ID_COLUMN] + FEATURES + [TARGET]

if list(df.columns) != required_columns:
    raise ValueError(f"Unexpected columns: {df.columns.tolist()}")

if len(df) != EXPECTED_ROWS:
    raise ValueError(f"Expected {EXPECTED_ROWS} rows, found {len(df)}")

if df[ID_COLUMN].duplicated().any():
    raise ValueError("Duplicate OrderIDs detected.")

if df.isna().any().any():
    raise ValueError("Missing values detected.")

if not df[TARGET].gt(0).all():
    raise ValueError("Non-positive target values detected.")

# 2. Outlier audit: inspect, do not delete or cap
y = df[TARGET]

outlier_summary = {
    "total_records": int(len(df)),
    "minimum_minutes": int(y.min()),
    "median_minutes": float(y.median()),
    "p95_minutes": float(y.quantile(0.95)),
    "p99_minutes": float(y.quantile(0.99)),
    "maximum_minutes": int(y.max()),
    "records_above_120_minutes": int((y > 120).sum()),
    "records_above_180_minutes": int((y > 180).sum()),
    "records_above_240_minutes": int((y > 240).sum()),
    "records_above_300_minutes": int((y > 300).sum()),
}

df.nlargest(25, TARGET).to_csv(
    REPORT_DIR / "delivery_time_extreme_records.csv",
    index=False
)

pd.DataFrame([outlier_summary]).to_csv(
    REPORT_DIR / "delivery_time_outlier_summary.csv",
    index=False
)

# 3. Random 80:20 split
train_df, test_df = train_test_split(
    df,
    test_size=TEST_SIZE,
    random_state=RANDOM_STATE,
    shuffle=True
)

train_df = train_df.sort_values(ID_COLUMN).reset_index(drop=True)
test_df = test_df.sort_values(ID_COLUMN).reset_index(drop=True)

# 4. Confirm no OrderID overlap
overlap = set(train_df[ID_COLUMN]) & set(test_df[ID_COLUMN])

if overlap:
    raise ValueError("OrderID overlap found between train and test.")

if len(train_df) + len(test_df) != len(df):
    raise ValueError("Split row count does not match source.")

# 5. Save split files.
# OrderID is retained for auditing, not as a model feature.
train_path = OUTPUT_DIR / "train.csv"
test_path = OUTPUT_DIR / "test.csv"

train_df.to_csv(train_path, index=False)
test_df.to_csv(test_path, index=False)

# 6. Save split manifest
manifest = pd.concat([
    train_df[[ID_COLUMN]].assign(split="train"),
    test_df[[ID_COLUMN]].assign(split="test")
]).sort_values(ID_COLUMN)

manifest.to_csv(
    OUTPUT_DIR / "split_manifest.csv",
    index=False
)

# 7. Save split summary
summary = {
    "source_rows": int(len(df)),
    "train_rows": int(len(train_df)),
    "test_rows": int(len(test_df)),
    "train_percentage": round(len(train_df) / len(df) * 100, 2),
    "test_percentage": round(len(test_df) / len(df) * 100, 2),
    "random_state": RANDOM_STATE,
    "test_size": TEST_SIZE,
    "predictor_columns": FEATURES,
    "target_column": TARGET,
    "audit_identifier": ID_COLUMN,
    "overlapping_order_ids": len(overlap),
    "outlier_audit": outlier_summary,
}

with open(REPORT_DIR / "ml_split_summary.json", "w") as f:
    json.dump(summary, f, indent=4)

# 8. Final verification
assert len(train_df) == 10740
assert len(test_df) == 2686
assert len(manifest) == EXPECTED_ROWS
assert manifest[ID_COLUMN].is_unique
assert train_df[FEATURES + [TARGET]].notna().all().all()
assert test_df[FEATURES + [TARGET]].notna().all().all()

print("\nPHASE 15 COMPLETED")
print("------------------------------")
print("Source rows:", len(df))
print("Training rows:", len(train_df))
print("Testing rows:", len(test_df))
print("Train/test overlap:", len(overlap))
print("Training file:", train_path)
print("Testing file:", test_path)

print("\nOUTLIER AUDIT")
for key, value in outlier_summary.items():
    print(f"{key}: {value}")

print("\nALL SPLIT VALIDATION CHECKS PASSED")
