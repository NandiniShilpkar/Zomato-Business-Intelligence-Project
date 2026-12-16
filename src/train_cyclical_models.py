
from pathlib import Path
import json

import joblib
import numpy as np
import pandas as pd

from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    median_absolute_error,
    r2_score
)

# ============================================================
# PHASE 19: CYCLICAL FEATURE ENGINEERING EXPERIMENT
# ============================================================

ROOT = Path(__file__).resolve().parents[1]

SPLIT_DIR = ROOT / "data" / "ml" / "split"
MODEL_DIR = ROOT / "models" / "cyclical"
REPORT_DIR = ROOT / "data" / "reports"

MODEL_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)

TARGET = "DeliveryTimeMinutes"
ID_COLUMN = "OrderID"
RAW_FEATURES = ["OrderHour", "OrderMinute"]
RANDOM_STATE = 42

# 1. Load the existing training set.
train = pd.read_csv(SPLIT_DIR / "train.csv")
test = pd.read_csv(SPLIT_DIR / "test.csv")

assert len(train) == 10740
assert len(test) == 2686
assert not (set(train[ID_COLUMN]) & set(test[ID_COLUMN]))

# 2. Recreate the same fit/validation split as Phase 18.
fit_df, validation_df = train_test_split(
    train,
    test_size=0.20,
    random_state=RANDOM_STATE,
    shuffle=True
)

# 3. Cyclical feature engineering.
def create_cyclical_features(data):
    result = pd.DataFrame(index=data.index)

    total_minutes = (
        data["OrderHour"] * 60 + data["OrderMinute"]
    )

    angle = 2 * np.pi * total_minutes / 1440

    result["TimeOfDay_Sin"] = np.sin(angle)
    result["TimeOfDay_Cos"] = np.cos(angle)

    return result


X_fit_raw = fit_df[RAW_FEATURES]
X_val_raw = validation_df[RAW_FEATURES]

X_fit_cyc = create_cyclical_features(fit_df)
X_val_cyc = create_cyclical_features(validation_df)

y_fit = fit_df[TARGET]
y_val = validation_df[TARGET]

# 4. Define models.
models = {
    "Dummy_Median": {
        "model": DummyRegressor(strategy="median"),
        "feature_type": "benchmark",
        "X_fit": X_fit_raw,
        "X_val": X_val_raw
    },

    "Linear_Regression_Raw": {
        "model": LinearRegression(),
        "feature_type": "raw",
        "X_fit": X_fit_raw,
        "X_val": X_val_raw
    },

    "Random_Forest_Raw": {
        "model": RandomForestRegressor(
            n_estimators=300,
            min_samples_leaf=5,
            random_state=RANDOM_STATE,
            n_jobs=-1
        ),
        "feature_type": "raw",
        "X_fit": X_fit_raw,
        "X_val": X_val_raw
    },

    "Ridge_Cyclical": {
        "model": Ridge(alpha=1.0),
        "feature_type": "cyclical",
        "X_fit": X_fit_cyc,
        "X_val": X_val_cyc
    },

    "Random_Forest_Cyclical": {
        "model": RandomForestRegressor(
            n_estimators=300,
            min_samples_leaf=5,
            random_state=RANDOM_STATE,
            n_jobs=-1
        ),
        "feature_type": "cyclical",
        "X_fit": X_fit_cyc,
        "X_val": X_val_cyc
    }
}

# 5. Train and evaluate on validation data only.
results = []
trained_models = {}

for name, config in models.items():
    model = config["model"]
    model.fit(config["X_fit"], y_fit)

    predictions = model.predict(config["X_val"])

    metrics = {
        "model": name,
        "feature_type": config["feature_type"],
        "validation_MAE": mean_absolute_error(
            y_val, predictions
        ),
        "validation_RMSE": np.sqrt(
            mean_squared_error(y_val, predictions)
        ),
        "validation_MedianAE": median_absolute_error(
            y_val, predictions
        ),
        "validation_R2": r2_score(y_val, predictions)
    }

    results.append(metrics)
    trained_models[name] = model

    print(f"\n{name}")
    for key, value in metrics.items():
        if key not in ("model", "feature_type"):
            print(f"{key}: {value:.4f}")

# 6. Save comparison.
comparison = pd.DataFrame(results).sort_values(
    "validation_MAE"
)

comparison.to_csv(
    REPORT_DIR / "cyclical_model_comparison.csv",
    index=False
)

# 7. Save all trained validation models.
for name, model in trained_models.items():
    joblib.dump(
        model,
        MODEL_DIR / f"{name}.joblib"
    )

# 8. Select best actual ML model, excluding Dummy benchmark.
ml_results = comparison[
    comparison["model"] != "Dummy_Median"
]

best_ml_name = ml_results.iloc[0]["model"]

joblib.dump(
    trained_models[best_ml_name],
    MODEL_DIR / "best_cyclical_experiment_model.joblib"
)

# 9. Save experiment metadata.
metadata = {
    "experiment": "Cyclical time-of-day feature engineering",
    "raw_features": RAW_FEATURES,
    "engineered_features": [
        "TimeOfDay_Sin",
        "TimeOfDay_Cos"
    ],
    "target": TARGET,
    "fit_rows": int(len(fit_df)),
    "validation_rows": int(len(validation_df)),
    "reserved_test_rows": int(len(test)),
    "random_state": RANDOM_STATE,
    "best_ml_model_by_validation_MAE": best_ml_name,
    "dummy_is_benchmark_only": True,
    "test_evaluated": False
}

with open(
    REPORT_DIR / "cyclical_experiment_metadata.json", "w"
) as file:
    json.dump(metadata, file, indent=4)

# 10. Final output.
print("\n" + "=" * 60)
print("PHASE 19 COMPLETED")
print("=" * 60)

print("Fit rows:", len(fit_df))
print("Validation rows:", len(validation_df))
print("Reserved test rows:", len(test))

print("\nVALIDATION MODEL COMPARISON")
print(comparison.to_string(index=False))

print("\nBest actual ML model:", best_ml_name)
print("\nModels saved in:", MODEL_DIR)
print("Comparison saved in:", REPORT_DIR)

print("\nTest set has NOT been evaluated.")
