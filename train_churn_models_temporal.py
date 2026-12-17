
from pathlib import Path
import json
import warnings

import joblib
import numpy as np
import pandas as pd

from sklearn.base import clone
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    average_precision_score,
    confusion_matrix,
    classification_report,
    precision_recall_curve,
)
from sklearn.dummy import DummyClassifier

from src.config import PROJECT_ROOT

warnings.filterwarnings("ignore")

FEATURES = [
    "order_count_90d",
    "days_since_last_order",
    "previous_30_day_orders",
    "previous_60_day_orders",
    "active_order_days_90d",
    "unique_restaurants_90d",
]

TARGET = "churn_label"
GROUP = "customer_id"

DATA_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "churn_snapshot_dataset_corrected.csv"
)

OUTPUT_DIR = PROJECT_ROOT / "models" / "churn_temporal_v2"
REPORT_DIR = PROJECT_ROOT / "data" / "reports" / "churn_temporal_v2"


def evaluate_model(model, X, y, threshold=0.5):
    probabilities = model.predict_proba(X)[:, 1]
    predictions = (probabilities >= threshold).astype(int)

    return {
        "accuracy": accuracy_score(y, predictions),
        "balanced_accuracy": balanced_accuracy_score(y, predictions),
        "precision": precision_score(y, predictions, zero_division=0),
        "recall": recall_score(y, predictions, zero_division=0),
        "f1": f1_score(y, predictions, zero_division=0),
        "roc_auc": roc_auc_score(y, probabilities),
        "pr_auc": average_precision_score(y, probabilities),
    }


def select_threshold(y, probabilities):
    precision, recall, thresholds = precision_recall_curve(
        y, probabilities
    )

    if len(thresholds) == 0:
        return 0.5

    f1_values = (
        2 * precision[:-1] * recall[:-1]
        / (precision[:-1] + recall[:-1] + 1e-12)
    )

    best_index = int(np.argmax(f1_values))
    return float(thresholds[best_index])


def main():
    if not DATA_FILE.exists():
        raise FileNotFoundError(f"Dataset not found: {DATA_FILE}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(DATA_FILE)
    df["snapshot_date"] = pd.to_datetime(
        df["snapshot_date"], errors="raise"
    )

    required = FEATURES + [TARGET, GROUP, "snapshot_date"]
    missing = [column for column in required if column not in df.columns]

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    if df[required].isna().any().any():
        raise ValueError("Missing values detected in required columns.")

    if set(df[TARGET].unique()) != {0, 1}:
        raise ValueError("Both target classes must be present.")

    splits = {
        "train": ("2023-04-01", "2023-12-01"),
        "validation": ("2024-03-01", "2024-06-01"),
        "test": ("2024-09-01", "2024-11-01"),
    }

    datasets = {}

    for name, (start, end) in splits.items():
        part = df[df["snapshot_date"].between(start, end)].copy()

        if part.empty:
            raise ValueError(f"{name} split is empty.")

        if part[TARGET].nunique() < 2:
            raise ValueError(f"{name} split does not contain both classes.")

        datasets[name] = part

        print(f"\n{name.upper()}")
        print("Rows:", len(part))
        print("Customers:", part[GROUP].nunique())
        print("Churn rate:", round(part[TARGET].mean() * 100, 2), "%")

    # Confirm customer overlap is documented, not accidental leakage.
    print("\nCUSTOMER OVERLAP")
    for first, second in [
        ("train", "validation"),
        ("train", "test"),
        ("validation", "test"),
    ]:
        overlap = (
            set(datasets[first][GROUP])
            & set(datasets[second][GROUP])
        )
        print(f"{first} vs {second}: {len(overlap)}")

    X_train = datasets["train"][FEATURES]
    y_train = datasets["train"][TARGET].astype(int)

    X_val = datasets["validation"][FEATURES]
    y_val = datasets["validation"][TARGET].astype(int)

    X_test = datasets["test"][FEATURES]
    y_test = datasets["test"][TARGET].astype(int)

    models = {
        "Logistic Regression": Pipeline([
            ("scaler", StandardScaler()),
            ("model", LogisticRegression(
                class_weight="balanced",
                max_iter=2000,
                random_state=42,
            )),
        ]),
        "Decision Tree": DecisionTreeClassifier(
            class_weight="balanced",
            max_depth=6,
            min_samples_leaf=20,
            random_state=42,
        ),
        "Random Forest": RandomForestClassifier(
            n_estimators=200,
            max_depth=10,
            min_samples_leaf=10,
            class_weight="balanced",
            n_jobs=-1,
            random_state=42,
        ),
        "Gradient Boosting": GradientBoostingClassifier(
            n_estimators=100,
            learning_rate=0.05,
            max_depth=2,
            min_samples_leaf=10,
            random_state=42,
        ),
    }

    comparison = []
    fitted = {}

    print("\n=== MODEL TRAINING AND VALIDATION ===")

    for name, model in models.items():
        print(f"\nTraining: {name}")

        fitted_model = clone(model)
        fitted_model.fit(X_train, y_train)

        metrics = evaluate_model(fitted_model, X_val, y_val)

        comparison.append({
            "model": name,
            **metrics,
        })

        fitted[name] = fitted_model

        print(pd.Series(metrics).to_string())

    comparison_df = pd.DataFrame(comparison).sort_values(
        ["roc_auc", "pr_auc"],
        ascending=False,
    )

    comparison_df.to_csv(
        REPORT_DIR / "validation_model_comparison.csv",
        index=False,
    )

    best_name = comparison_df.iloc[0]["model"]
    best_model = fitted[best_name]

    print("\nSelected model:", best_name)

    # Select classification threshold using validation only.
    val_probabilities = best_model.predict_proba(X_val)[:, 1]
    threshold = select_threshold(y_val, val_probabilities)

    print("Validation-selected threshold:", threshold)

    # Final evaluation: test is used only after model and threshold selection.
    test_metrics = evaluate_model(
        best_model,
        X_test,
        y_test,
        threshold,
    )

    test_probabilities = best_model.predict_proba(X_test)[:, 1]
    test_predictions = (test_probabilities >= threshold).astype(int)

    print("\n=== FINAL TEST RESULTS ===")
    print(pd.Series(test_metrics).to_string())

    print("\nConfusion matrix:")
    print(confusion_matrix(y_test, test_predictions))

    print("\nClassification report:")
    print(classification_report(
        y_test,
        test_predictions,
        zero_division=0,
    ))

    pd.DataFrame([test_metrics]).to_csv(
        REPORT_DIR / "final_test_metrics.csv",
        index=False,
    )

    pd.DataFrame({
        "actual": y_test.to_numpy(),
        "probability": test_probabilities,
        "prediction": test_predictions,
    }).to_csv(
        REPORT_DIR / "final_test_predictions.csv",
        index=False,
    )

    # Majority-class baseline.
    dummy = DummyClassifier(strategy="most_frequent")
    dummy.fit(X_train, y_train)
    dummy_predictions = dummy.predict(X_test)

    baseline = {
        "accuracy": accuracy_score(y_test, dummy_predictions),
        "balanced_accuracy": balanced_accuracy_score(
            y_test, dummy_predictions
        ),
        "precision": precision_score(
            y_test, dummy_predictions, zero_division=0
        ),
        "recall": recall_score(
            y_test, dummy_predictions, zero_division=0
        ),
        "f1": f1_score(
            y_test, dummy_predictions, zero_division=0
        ),
    }

    pd.DataFrame([baseline]).to_csv(
        REPORT_DIR / "majority_baseline.csv",
        index=False,
    )

    # Feature importance / coefficient magnitude.
    if best_name == "Logistic Regression":
        importance = np.abs(
            best_model.named_steps["model"].coef_[0]
        )
    else:
        importance = best_model.feature_importances_

    importance_df = pd.DataFrame({
        "feature": FEATURES,
        "importance": importance,
    }).sort_values("importance", ascending=False)

    importance_df.to_csv(
        REPORT_DIR / "feature_importance.csv",
        index=False,
    )

    # Save only in the new versioned directory.
    joblib.dump(
        best_model,
        OUTPUT_DIR / "selected_churn_model.joblib",
    )

    with open(OUTPUT_DIR / "model_metadata.json", "w") as file:
        json.dump({
            "model": best_name,
            "features": FEATURES,
            "target": TARGET,
            "threshold": threshold,
            "selection_metric": "validation ROC-AUC",
            "dataset": DATA_FILE.name,
            "train_period": splits["train"],
            "validation_period": splits["validation"],
            "test_period": splits["test"],
            "evaluation_type": (
                "Temporal future-snapshot evaluation; "
                "customers may overlap across periods."
            ),
        }, file, indent=4)

    print("\n=== FEATURE IMPORTANCE ===")
    print(importance_df.to_string(index=False))

    print("\n=== MAJORITY BASELINE ===")
    print(pd.Series(baseline).to_string())

    print("\nModel saved:", OUTPUT_DIR)
    print("Reports saved:", REPORT_DIR)
    print("\nOriginal models and training script were not modified.")


if __name__ == "__main__":
    main()
