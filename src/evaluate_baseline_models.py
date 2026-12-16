
from pathlib import Path
import json

import joblib
import numpy as np
import pandas as pd

from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    median_absolute_error,
    r2_score
)

ROOT = Path(__file__).resolve().parents[1]

SPLIT_DIR = ROOT / "data" / "ml" / "split"
MODEL_DIR = ROOT / "models" / "final_evaluation"
REPORT_DIR = ROOT / "data" / "reports"

MODEL_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)

FEATURES = ["OrderHour", "OrderMinute"]
TARGET = "DeliveryTimeMinutes"
ID_COLUMN = "OrderID"
RANDOM_STATE = 42

# 1. Load fixed train/test sets.
train = pd.read_csv(SPLIT_DIR / "train.csv")
test = pd.read_csv(SPLIT_DIR / "test.csv")

assert len(train) == 10740
assert len(test) == 2686
assert not (set(train[ID_COLUMN]) & set(test[ID_COLUMN]))

# 2. Create cyclical features.
def create_cyclical_features(data):
    total_minutes = (
        data["OrderHour"] * 60 + data["OrderMinute"]
    )
    angle = 2 * np.pi * total_minutes / 1440

    return pd.DataFrame({
        "TimeOfDay_Sin": np.sin(angle),
        "TimeOfDay_Cos": np.cos(angle)
    }, index=data.index)

X_train_raw = train[FEATURES]
X_test_raw = test[FEATURES]

X_train_cyc = create_cyclical_features(train)
X_test_cyc = create_cyclical_features(test)

y_train = train[TARGET]
y_test = test[TARGET]

# 3. Refit all preselected candidates on full training data.
models = {
    "Dummy_Median": (
        DummyRegressor(strategy="median"),
        X_train_raw,
        X_test_raw
    ),
    "Linear_Regression_Raw": (
        LinearRegression(),
        X_train_raw,
        X_test_raw
    ),
    "Ridge_Cyclical": (
        Ridge(alpha=1.0),
        X_train_cyc,
        X_test_cyc
    ),
    "Random_Forest_Raw": (
        RandomForestRegressor(
            n_estimators=300,
            min_samples_leaf=5,
            random_state=RANDOM_STATE,
            n_jobs=-1
        ),
        X_train_raw,
        X_test_raw
    ),
    "Random_Forest_Cyclical": (
        RandomForestRegressor(
            n_estimators=300,
            min_samples_leaf=5,
            random_state=RANDOM_STATE,
            n_jobs=-1
        ),
        X_train_cyc,
        X_test_cyc
    )
}

results = []
predictions_by_model = {}

for name, (model, X_fit, X_holdout) in models.items():
    model.fit(X_fit, y_train)
    predictions = model.predict(X_holdout)

    predictions_by_model[name] = predictions

    metrics = {
        "model": name,
        "test_MAE": mean_absolute_error(
            y_test, predictions
        ),
        "test_RMSE": np.sqrt(
            mean_squared_error(y_test, predictions)
        ),
        "test_MedianAE": median_absolute_error(
            y_test, predictions
        ),
        "test_R2": r2_score(y_test, predictions)
    }

    results.append(metrics)

    joblib.dump(
        model,
        MODEL_DIR / f"{name}.joblib"
    )

# 4. Save comparison.
comparison = pd.DataFrame(results).sort_values(
    "test_MAE"
)

comparison.to_csv(
    REPORT_DIR / "final_test_model_comparison.csv",
    index=False
)

# 5. Save predictions for error analysis.
prediction_output = test[
    [ID_COLUMN, TARGET]
].copy()

for name, values in predictions_by_model.items():
    prediction_output[f"pred_{name}"] = values

prediction_output.to_csv(
    REPORT_DIR / "final_test_predictions.csv",
    index=False
)

# 6. Save final evaluation metadata.
metadata = {
    "evaluation": "Final holdout test",
    "training_rows": int(len(train)),
    "test_rows": int(len(test)),
    "test_used_for_tuning": False,
    "feature_columns": FEATURES,
    "target_column": TARGET,
    "random_state": RANDOM_STATE,
    "models_evaluated": list(models.keys()),
    "best_test_model_by_MAE": comparison.iloc[0]["model"],
    "interpretation_warning": (
        "Test results are for final evaluation, not further tuning."
    )
}

with open(
    REPORT_DIR / "final_test_evaluation_metadata.json", "w"
) as file:
    json.dump(metadata, file, indent=4)

print("\n" + "=" * 60)
print("PHASE 20: FINAL TEST EVALUATION COMPLETED")
print("=" * 60)

print("\nTRAIN ROWS:", len(train))
print("TEST ROWS:", len(test))

print("\nFINAL TEST COMPARISON")
print(comparison.to_string(index=False))

print("\nBest test MAE:", comparison.iloc[0]["model"])
print("\nReports saved in:", REPORT_DIR)
print("Models saved in:", MODEL_DIR)

print("\nDo not tune models using these test results.")
