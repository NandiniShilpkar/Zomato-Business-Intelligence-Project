"""Generate a first-pass quality profile of the raw CSV files."""
import pandas as pd
from src.ingest import list_csv_files, load_csv
from src.config import REPORTS_DIR

def profile_all() -> pd.DataFrame:
    """Summarize dimensions, duplicate rows, missing cells and headers."""
    rows = []
    for path in list_csv_files():
        df = load_csv(path)
        rows.append({
            "file": path.name,
            "row_count": len(df),
            "column_count": len(df.columns),
            "duplicate_rows": int(df.duplicated().sum()),
            "missing_cells": int(df.isna().sum().sum()),
            "columns": " | ".join(map(str, df.columns)),
        })
    result = pd.DataFrame(rows)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    result.to_csv(REPORTS_DIR / "initial_profile.csv", index=False)
    return result

if __name__ == "__main__":
    print(profile_all().to_string(index=False))
