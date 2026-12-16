
import pandas as pd

from sklearn.model_selection import StratifiedGroupKFold
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
)

from src.config import PROJECT_ROOT

path = PROJECT_ROOT / "data" / "processed" / "churn_snapshot_dataset.csv"
df = pd.read_csv(path)

y = df["churn_label"].astype(int)
groups = df["customer_id"]

splitter = StratifiedGroupKFold(
    n_splits=5,
    shuffle=True,
    random_state=42,
)

train_idx, test_idx = next(splitter.split(df, y, groups))

y_test = y.iloc[test_idx]

# Baseline: predict every customer as churn
predictions = [1] * len(y_test)

print("=== MAJORITY CLASS BASELINE ===")
print("Test observations:", len(y_test))
print("Actual churn rate:", round(y_test.mean(), 4))
print("Accuracy:", round(accuracy_score(y_test, predictions), 4))
print("Precision:", round(precision_score(y_test, predictions), 4))
print("Recall:", round(recall_score(y_test, predictions), 4))
print("F1:", round(f1_score(y_test, predictions), 4))
