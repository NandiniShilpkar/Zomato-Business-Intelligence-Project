
from pathlib import Path
import json

import joblib
import numpy as np
import pandas as pd

from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score,
    median_absolute_error
)

ROOT = Path(__file__).resolve().parents[1]

SPLIT_DIR = ROOT / "data" / "ml" / "split"
MODEL_DIR = ROOT / "models" / "baseline"
REPORT_DIR = ROOT / "data" / "reports"

MODEL_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)

FEATURES = ["OrderHour", "OrderMinute"]
TARGET = "DeliveryTimeMinutes"
ID_COLUMN = "OrderID"

RANDOM_STATE = 42

# 1. Load the existing training and test sets.
train = pd.read_csv(SPLIT_DIR / "train.csv")
test = pd.read_csv(SPLIT_DIR / "test.csv")

assert len(train) == 10740
assert len(test) == 2686
assert not (set(train[ID_COLUMN]) & set(test[ID_COLUMN]))

# 2. Create validation data from training data only.
fit_df, validation_df = train_test_split(
    train,
    test_size=0.20,
    random_state=RANDOM_STATE,
    shuffle=True
)

X_fit = fit_df[FEATURES]
y_fit = fit_df[TARGET]

X_val = validation_df[FEATURES]
y_val = validation_df[TARGET]

# Test data remains untouched.
X_test = test[FEATURES]
y_test = test[TARGET]

# 3. Define baseline models.
models = {
    "Dummy_Median": DummyRegressor(strategy="median"),

    "Linear_Regression": LinearRegression(),

    "Random_Forest": RandomForestRegressor(
        n_estimators=300,
        max_depth=None,
        min_samples_leaf=5,
        random_state=RANDOM_STATE,
        n_jobs=-1
    )
}

# 4. Train and evaluate on validation data.
results = []
trained_models = {}

for name, model in models.items():
    model.fit(X_fit, y_fit)

    predictions = model.predict(X_val)

    metrics = {
        "model": name,
        "validation_MAE": mean_absolute_error(
            y_val, predictions
        ),
        "validation_RMSE": np.sqrt(
            mean_squared_error(y_val, predictions)
        ),
        "validation_R2": r2_score(
            y_val, predictions
        ),
        "validation_MedianAE": median_absolute_error(
            y_val, predictions
        )
    }

    results.append(metrics)
    trained_models[name] = model

    print(f"\n{name}")
    for key, value in metrics.items():
        if key != "model":
            print(f"{key}: {value:.4f}")

# 5. Save validation comparison.
comparison = pd.DataFrame(results).sort_values(
    "validation_MAE"
)

comparison.to_csv(
    REPORT_DIR / "baseline_validation_comparison.csv",
    index=False
)

# 6. Select by validation MAE only.
selected_name = comparison.iloc[0]["model"]
selected_model = trained_models[selected_name]

joblib.dump(
    selected_model,
    MODEL_DIR / "selected_validation_model.joblib"
)

# 7. Save validation decision metadata.
metadata = {
    "selected_model": selected_name,
    "selection_metric": "validation_MAE",
    "features": FEATURES,
    "target": TARGET,
    "training_rows": int(len(fit_df)),
    "validation_rows": int(len(validation_df)),
    "test_rows_reserved": int(len(test)),
    "random_state": RANDOM_STATE,
    "test_evaluated": False,
    "outlier_policy": "Retain all source-present records; no capping or deletion."
}

with open(
    REPORT_DIR / "baseline_model_selection.json", "w"
) as f:
    json.dump(metadata, f, indent=4)

print("\n" + "=" * 50)
print("PHASE 18 COMPLETED")
print("=" * 50)
print("Fit rows:", len(fit_df))
print("Validation rows:", len(validation_df))
print("Reserved test rows:", len(test))
print("Selected model:", selected_name)
print("\nVALIDATION COMPARISON:")
print(comparison.to_string(index=False))
print("\nTest set has NOT been evaluated.")
print("Model saved:", MODEL_DIR / "selected_validation_model.joblib")
