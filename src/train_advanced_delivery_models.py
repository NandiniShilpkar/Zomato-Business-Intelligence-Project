from pathlib import Path
import json
import warnings

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from sklearn.base import clone
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import (
    RandomForestRegressor,
    GradientBoostingRegressor
)
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.model_selection import (
    KFold,
    cross_validate,
    GridSearchCV
)
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)
from sklearn.inspection import permutation_importance

warnings.filterwarnings("ignore", category=FutureWarning)

# ============================================================
# PHASE 25: ADVANCED DELIVERY TIME REGRESSION
# ============================================================

ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = ROOT / "data" / "ml" / "split"
MODEL_DIR = ROOT / "models" / "phase25_delivery"
REPORT_DIR = ROOT / "data" / "reports" / "phase25_delivery"
PLOT_DIR = REPORT_DIR / "plots"

for directory in [MODEL_DIR, REPORT_DIR, PLOT_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

FEATURES = ["OrderHour", "OrderMinute"]
TARGET = "DeliveryTimeMinutes"
ID_COLUMN = "OrderID"
RANDOM_STATE = 42

# ------------------------------------------------------------
# 1. LOAD AND VALIDATE DATA
# ------------------------------------------------------------

train = pd.read_csv(DATA_DIR / "train.csv")
test = pd.read_csv(DATA_DIR / "test.csv")

required = [ID_COLUMN] + FEATURES + [TARGET]

for name, df in [("train", train), ("test", test)]:
    if list(df.columns) != required:
        raise ValueError(f"Unexpected columns in {name}: {df.columns.tolist()}")

    if df.isna().any().any():
        raise ValueError(f"Missing values detected in {name}")

    if df[ID_COLUMN].duplicated().any():
        raise ValueError(f"Duplicate OrderIDs detected in {name}")

    if not df[TARGET].gt(0).all():
        raise ValueError(f"Non-positive target values in {name}")

if set(train[ID_COLUMN]) & set(test[ID_COLUMN]):
    raise ValueError("Train/test OrderID overlap detected")

X_train = train[FEATURES].copy()
y_train = train[TARGET].copy()

X_test = test[FEATURES].copy()
y_test = test[TARGET].copy()

print("=" * 70)
print("PHASE 25 - ADVANCED DELIVERY REGRESSION")
print("=" * 70)
print("Training rows:", len(train))
print("Test rows:", len(test))
print("Features:", FEATURES)
print("Target:", TARGET)

# ------------------------------------------------------------
# 2. DEFINE FOUR REQUIRED REGRESSION MODELS
# ------------------------------------------------------------

models = {
    "Linear_Regression": LinearRegression(),

    "Decision_Tree": DecisionTreeRegressor(
        random_state=RANDOM_STATE
    ),

    "Random_Forest": RandomForestRegressor(
        n_estimators=200,
        min_samples_leaf=5,
        random_state=RANDOM_STATE,
        n_jobs=-1
    ),

    "Gradient_Boosting": GradientBoostingRegressor(
        random_state=RANDOM_STATE
    )
}

# ------------------------------------------------------------
# 3. FIVE-FOLD CROSS-VALIDATION
# ------------------------------------------------------------

cv = KFold(
    n_splits=5,
    shuffle=True,
    random_state=RANDOM_STATE
)

scoring = {
    "mae": "neg_mean_absolute_error",
    "mse": "neg_mean_squared_error",
    "r2": "r2"
}

cv_results = []

print("\nRUNNING FIVE-FOLD CROSS-VALIDATION")

for name, model in models.items():

    scores = cross_validate(
        model,
        X_train,
        y_train,
        cv=cv,
        scoring=scoring,
        n_jobs=-1,
        return_train_score=False
    )

    mean_mae = -scores["test_mae"].mean()
    mean_mse = -scores["test_mse"].mean()
    mean_rmse = np.sqrt(mean_mse)
    mean_r2 = scores["test_r2"].mean()

    cv_results.append({
        "model": name,
        "cv_MAE": mean_mae,
        "cv_MSE": mean_mse,
        "cv_RMSE": mean_rmse,
        "cv_R2": mean_r2
    })

    print(
        f"{name}: MAE={mean_mae:.4f}, "
        f"RMSE={mean_rmse:.4f}, R2={mean_r2:.4f}"
    )

cv_df = pd.DataFrame(cv_results).sort_values("cv_MAE")

cv_df.to_csv(
    REPORT_DIR / "cross_validation_results.csv",
    index=False
)

# ------------------------------------------------------------
# 4. SELECT TOP TWO USING CV MAE
# ------------------------------------------------------------

top_two = cv_df.head(2)["model"].tolist()

print("\nTOP TWO MODELS SELECTED USING TRAINING CV:")
for name in top_two:
    print("-", name)

# ------------------------------------------------------------
# 5. HYPERPARAMETER TUNING OF TOP TWO
# ------------------------------------------------------------

parameter_grids = {
    "Linear_Regression": {
        "fit_intercept": [True, False]
    },

    "Decision_Tree": {
        "max_depth": [3, 5, 10, None],
        "min_samples_leaf": [5, 10, 20]
    },

    "Random_Forest": {
        "n_estimators": [150, 250],
        "max_depth": [None, 10, 20],
        "min_samples_leaf": [3, 5, 10]
    },

    "Gradient_Boosting": {
        "n_estimators": [100, 200],
        "learning_rate": [0.03, 0.05, 0.1],
        "max_depth": [2, 3],
        "min_samples_leaf": [5, 10]
    }
}

tuned_models = []
tuning_rows = []

print("\nHYPERPARAMETER TUNING")

for name in top_two:

    print(f"\nTuning {name}...")

    search = GridSearchCV(
        estimator=clone(models[name]),
        param_grid=parameter_grids[name],
        scoring="neg_mean_absolute_error",
        cv=cv,
        n_jobs=-1,
        refit=True,
        verbose=0
    )

    search.fit(X_train, y_train)

    tuned_models.append({
        "name": name,
        "model": search.best_estimator_,
        "cv_MAE": -search.best_score_,
        "best_params": search.best_params_
    })

    tuning_rows.append({
        "model": name,
        "best_cv_MAE": -search.best_score_,
        "best_parameters": json.dumps(search.best_params_)
    })

    print("Best CV MAE:", round(-search.best_score_, 4))
    print("Best parameters:", search.best_params_)

pd.DataFrame(tuning_rows).to_csv(
    REPORT_DIR / "hyperparameter_tuning_results.csv",
    index=False
)

# ------------------------------------------------------------
# 6. SELECT FINAL MODEL USING TRAINING CV ONLY
# ------------------------------------------------------------

best_result = min(tuned_models, key=lambda item: item["cv_MAE"])

best_name = best_result["name"]
best_model = best_result["model"]

# ------------------------------------------------------------
# 7. TRAIN FINAL FOUR-MODEL COMPARISON
# ------------------------------------------------------------

final_models = {
    name: clone(model)
    for name, model in models.items()
}

final_models[best_name] = clone(best_model)

# Add a median benchmark for context.
final_models["Dummy_Median_Benchmark"] = DummyRegressor(
    strategy="median"
)

test_predictions = {}
test_rows = []

print("\nFITTING MODELS ON FULL TRAINING DATA")

for name, model in final_models.items():

    model.fit(X_train, y_train)
    predictions = model.predict(X_test)

    test_predictions[name] = predictions

    mse = mean_squared_error(y_test, predictions)

    test_rows.append({
        "model": name,
        "test_MAE": mean_absolute_error(y_test, predictions),
        "test_MSE": mse,
        "test_RMSE": np.sqrt(mse),
        "test_R2": r2_score(y_test, predictions)
    })

    joblib.dump(
        model,
        MODEL_DIR / f"{name}.joblib"
    )

    print(
        f"{name}: "
        f"MAE={test_rows[-1]['test_MAE']:.4f}, "
        f"RMSE={test_rows[-1]['test_RMSE']:.4f}, "
        f"R2={test_rows[-1]['test_R2']:.4f}"
    )

test_comparison = pd.DataFrame(test_rows).sort_values("test_MAE")

test_comparison.to_csv(
    REPORT_DIR / "test_model_comparison.csv",
    index=False
)

# ------------------------------------------------------------
# 8. SAVE FINAL MODEL
# ------------------------------------------------------------

joblib.dump(
    best_model,
    MODEL_DIR / "selected_tuned_model.joblib"
)

# ------------------------------------------------------------
# 9. SAVE TEST PREDICTIONS
# ------------------------------------------------------------

prediction_df = test[[ID_COLUMN, TARGET]].copy()

prediction_df["Predicted_DeliveryTime"] = test_predictions[best_name]
prediction_df["Residual"] = (
    prediction_df[TARGET] -
    prediction_df["Predicted_DeliveryTime"]
)

prediction_df.to_csv(
    REPORT_DIR / "final_test_predictions.csv",
    index=False
)

# ------------------------------------------------------------
# 10. PERMUTATION FEATURE IMPORTANCE
# ------------------------------------------------------------

importance = permutation_importance(
    best_model,
    X_test,
    y_test,
    scoring="neg_mean_absolute_error",
    n_repeats=10,
    random_state=RANDOM_STATE,
    n_jobs=-1
)

importance_df = pd.DataFrame({
    "feature": FEATURES,
    "importance_mean": importance.importances_mean,
    "importance_std": importance.importances_std
}).sort_values("importance_mean", ascending=False)

importance_df.to_csv(
    REPORT_DIR / "feature_importance.csv",
    index=False
)

plt.figure(figsize=(8, 5))
plt.barh(
    importance_df["feature"],
    importance_df["importance_mean"]
)
plt.xlabel("Permutation importance (MAE scoring)")
plt.title("Delivery Model - Feature Importance")
plt.tight_layout()
plt.savefig(PLOT_DIR / "feature_importance.png", dpi=150)
plt.close()

# ------------------------------------------------------------
# 11. PREDICTED VS ACTUAL PLOT
# ------------------------------------------------------------

best_predictions = test_predictions[best_name]

plt.figure(figsize=(8, 6))
plt.scatter(y_test, best_predictions, alpha=0.45)

minimum = min(y_test.min(), best_predictions.min())
maximum = max(y_test.max(), best_predictions.max())

plt.plot(
    [minimum, maximum],
    [minimum, maximum],
    linestyle="--"
)

plt.xlabel("Actual Delivery Time (minutes)")
plt.ylabel("Predicted Delivery Time (minutes)")
plt.title(f"Predicted vs Actual - {best_name}")
plt.tight_layout()
plt.savefig(PLOT_DIR / "predicted_vs_actual.png", dpi=150)
plt.close()

# ------------------------------------------------------------
# 12. RESIDUAL PLOT
# ------------------------------------------------------------

residuals = y_test.to_numpy() - best_predictions

plt.figure(figsize=(8, 6))
plt.scatter(best_predictions, residuals, alpha=0.45)
plt.axhline(0, linestyle="--")
plt.xlabel("Predicted Delivery Time (minutes)")
plt.ylabel("Residual (minutes)")
plt.title(f"Residual Analysis - {best_name}")
plt.tight_layout()
plt.savefig(PLOT_DIR / "residual_plot.png", dpi=150)
plt.close()

# ------------------------------------------------------------
# 13. SAVE EXPERIMENT METADATA
# ------------------------------------------------------------

metadata = {
    "phase": "25 - Advanced Delivery Regression",
    "features": FEATURES,
    "target": TARGET,
    "training_rows": int(len(train)),
    "test_rows": int(len(test)),
    "cross_validation": "5-fold KFold",
    "selection_metric": "Mean CV MAE",
    "tuned_models": top_two,
    "selected_model": best_name,
    "selected_model_parameters": best_result["best_params"],
    "test_set_note": (
        "This holdout was evaluated in an earlier experiment. "
        "It was not used for Phase 25 model selection or tuning. "
        "Results are a repeated holdout comparison, not an untouched "
        "independent final evaluation."
    ),
    "prediction_scope": (
        "Delivery duration conditional on eventual delivery; "
        "not a delivery success or cancellation prediction."
    )
}

with open(REPORT_DIR / "experiment_metadata.json", "w") as file:
    json.dump(metadata, file, indent=4)

print("\n" + "=" * 70)
print("PHASE 25 COMPLETED")
print("=" * 70)
print("\nCROSS-VALIDATION RESULTS:")
print(cv_df.to_string(index=False))

print("\nFINAL TEST COMPARISON:")
print(test_comparison.to_string(index=False))

print("\nSelected tuned model:", best_name)
print("Models:", MODEL_DIR)
print("Reports:", REPORT_DIR)
print("Plots:", PLOT_DIR)
print("\nTest set was not used for tuning.")
