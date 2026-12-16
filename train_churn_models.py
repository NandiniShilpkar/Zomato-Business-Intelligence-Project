
from pathlib import Path
import warnings

import joblib
import numpy as np
import pandas as pd

from sklearn.model_selection import StratifiedGroupKFold, cross_validate
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.utils.class_weight import compute_sample_weight
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
    classification_report,
)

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


def main():
    data_path = PROJECT_ROOT / "data" / "processed" / "churn_snapshot_dataset.csv"
    model_dir = PROJECT_ROOT / "models" / "churn"
    report_dir = PROJECT_ROOT / "data" / "reports" / "churn"

    model_dir.mkdir(parents=True, exist_ok=True)
    report_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(data_path)

    X = df[FEATURES].copy()
    y = df[TARGET].astype(int)
    groups = df[GROUP]

    if X.isna().any().any():
        raise ValueError("Missing feature values detected.")

    if set(y.unique()) != {0, 1}:
        raise ValueError("Both churn classes must be present.")

    print("Dataset:", df.shape)
    print("Unique customers:", groups.nunique())
    print("\nClass distribution:")
    print(y.value_counts())

    splitter = StratifiedGroupKFold(
        n_splits=5,
        shuffle=True,
        random_state=42,
    )

    train_idx, test_idx = next(splitter.split(X, y, groups))

    X_train, X_test = X.iloc[train_idx], X.iloc[test_idx]
    y_train, y_test = y.iloc[train_idx], y.iloc[test_idx]
    groups_train = groups.iloc[train_idx]

    train_customers = set(groups.iloc[train_idx])
    test_customers = set(groups.iloc[test_idx])

    assert train_customers.isdisjoint(test_customers)

    print("\nTrain observations:", len(train_idx))
    print("Test observations:", len(test_idx))
    print("Train customers:", len(train_customers))
    print("Test customers:", len(test_customers))
    print("Customer overlap:", len(train_customers & test_customers))

    if y_train.nunique() < 2 or y_test.nunique() < 2:
        raise ValueError("Train or test split contains only one class.")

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

    sample_weights = compute_sample_weight(
        class_weight="balanced",
        y=y_train,
    )

    results = []
    fitted_models = {}

    for name, model in models.items():
        print(f"\nTraining: {name}")

        if name == "Gradient Boosting":
            model.fit(X_train, y_train, sample_weight=sample_weights)
        else:
            model.fit(X_train, y_train)

        predictions = model.predict(X_test)
        probabilities = model.predict_proba(X_test)[:, 1]

        metrics = {
            "model": name,
            "accuracy": accuracy_score(y_test, predictions),
            "precision": precision_score(
                y_test, predictions, zero_division=0
            ),
            "recall": recall_score(
                y_test, predictions, zero_division=0
            ),
            "f1": f1_score(
                y_test, predictions, zero_division=0
            ),
            "roc_auc": roc_auc_score(y_test, probabilities),
        }

        results.append(metrics)
        fitted_models[name] = model

        filename = name.lower().replace(" ", "_") + ".joblib"
        joblib.dump(model, model_dir / filename)

        print(pd.Series(metrics).to_string())
        print("Confusion matrix:")
        print(confusion_matrix(y_test, predictions))
        print(classification_report(
            y_test,
            predictions,
            zero_division=0,
        ))

    results_df = pd.DataFrame(results).sort_values(
        "f1", ascending=False
    )

    results_df.to_csv(
        report_dir / "churn_model_comparison.csv",
        index=False,
    )

    best_name = results_df.iloc[0]["model"]
    best_model = fitted_models[best_name]

    joblib.dump(
        best_model,
        model_dir / "selected_churn_model.joblib",
    )

    # Feature importance from the selected model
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
        report_dir / "churn_feature_importance.csv",
        index=False,
    )

    # Five-fold customer-grouped cross-validation for selected model
    cv = StratifiedGroupKFold(
        n_splits=5,
        shuffle=True,
        random_state=42,
    )

    print("\nRunning 5-fold grouped cross-validation...")

    cv_results = cross_validate(
        models[best_name],
        X,
        y,
        groups=groups,
        cv=cv,
        scoring=["f1", "precision", "recall", "roc_auc"],
        n_jobs=1,
        error_score="raise",
    )

    cv_summary = pd.DataFrame({
        "metric": ["F1", "Precision", "Recall", "ROC-AUC"],
        "mean": [
            cv_results["test_f1"].mean(),
            cv_results["test_precision"].mean(),
            cv_results["test_recall"].mean(),
            cv_results["test_roc_auc"].mean(),
        ],
        "std": [
            cv_results["test_f1"].std(),
            cv_results["test_precision"].std(),
            cv_results["test_recall"].std(),
            cv_results["test_roc_auc"].std(),
        ],
    })

    cv_summary.to_csv(
        report_dir / "churn_grouped_cv_summary.csv",
        index=False,
    )

    print("\n=== MODEL COMPARISON ===")
    print(results_df.to_string(index=False))

    print("\n=== SELECTED MODEL ===")
    print(best_name)

    print("\n=== FEATURE IMPORTANCE ===")
    print(importance_df.to_string(index=False))

    print("\n=== GROUPED CROSS-VALIDATION ===")
    print(cv_summary.to_string(index=False))

    print("\nModels saved:", model_dir)
    print("Reports saved:", report_dir)


if __name__ == "__main__":
    main()

