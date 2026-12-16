
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

DATA_FILE = ROOT / "data" / "ml" / "baseline_delivery_time.csv"
EXTREME_FILE = ROOT / "data" / "reports" / "delivery_time_extreme_records.csv"
REPORT_DIR = ROOT / "data" / "reports"

df = pd.read_csv(DATA_FILE)
extreme = pd.read_csv(EXTREME_FILE)

print("\nPHASE 16: EXTREME DELIVERY-TIME INVESTIGATION")
print("=" * 55)

# 1. Exact distribution above 120 minutes
high = df[df["DeliveryTimeMinutes"] > 120].copy()

print("\n1. DELIVERY TIMES ABOVE 120 MINUTES")
print("Records:", len(high))
print("\nExact target value frequencies:")
print(high["DeliveryTimeMinutes"].value_counts().sort_index().to_string())

# 2. Check the apparent gap between 120 and 180
print("\n2. DELIVERY-TIME RANGE COUNTS")
bins = [0, 60, 90, 120, 150, 180, 210, 240, 300, 400]
labels = [
    "1-60", "61-90", "91-120", "121-150",
    "151-180", "181-210", "211-240",
    "241-300", "301-400"
]

df["duration_band"] = pd.cut(
    df["DeliveryTimeMinutes"],
    bins=bins,
    labels=labels,
    include_lowest=True
)

print(df["duration_band"].value_counts(sort=False).to_string())

# 3. Inspect the 25 highest records
print("\n3. TOP 25 EXTREME RECORDS")
print(
    extreme.sort_values(
        "DeliveryTimeMinutes", ascending=False
    ).to_string(index=False)
)

# 4. Compare target distribution across train and test
train = pd.read_csv(ROOT / "data" / "ml" / "split" / "train.csv")
test = pd.read_csv(ROOT / "data" / "ml" / "split" / "test.csv")

comparison = pd.DataFrame({
    "train": train["DeliveryTimeMinutes"].describe(
        percentiles=[0.50, 0.90, 0.95, 0.99]
    ),
    "test": test["DeliveryTimeMinutes"].describe(
        percentiles=[0.50, 0.90, 0.95, 0.99]
    )
})

print("\n4. TRAIN VS TEST TARGET DISTRIBUTION")
print(comparison.round(2).to_string())

# 5. Save detailed audit
high.sort_values(
    "DeliveryTimeMinutes", ascending=False
).to_csv(
    REPORT_DIR / "delivery_times_above_120_audit.csv",
    index=False
)

df["duration_band"].value_counts(sort=False).rename_axis(
    "duration_band"
).reset_index(name="record_count").to_csv(
    REPORT_DIR / "delivery_time_distribution_bands.csv",
    index=False
)

comparison.to_csv(
    REPORT_DIR / "train_test_target_comparison.csv"
)

print("\n5. REPORTS SAVED")
print("delivery_times_above_120_audit.csv")
print("delivery_time_distribution_bands.csv")
print("train_test_target_comparison.csv")

print("\nINVESTIGATION COMPLETED")
