from pathlib import Path
import pandas as pd
import json

folder = Path("data/analytics/phase23a_sql_results")
manifest_path = folder / "query_manifest.json"

if not manifest_path.exists():
    raise FileNotFoundError("Query manifest not found. Run Phase 23B first.")

manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

results = []

for item in manifest:
    path = Path(item["output_file"])

    if not path.exists():
        results.append({
            "query": item["query"],
            "status": "MISSING_FILE",
            "rows": None,
            "columns": None,
            "missing_cells": None,
            "duplicate_rows": None
        })
        continue

    df = pd.read_csv(path)

    results.append({
        "query": item["query"],
        "status": "PASS" if len(df) > 0 else "EMPTY_RESULT",
        "rows": len(df),
        "columns": len(df.columns),
        "missing_cells": int(df.isna().sum().sum()),
        "duplicate_rows": int(df.duplicated().sum())
    })

report = pd.DataFrame(results)

output = Path("data/reports/phase23c_sql_results_validation.csv")
output.parent.mkdir(parents=True, exist_ok=True)
report.to_csv(output, index=False)

print("\nPHASE 23C – SQL RESULTS VALIDATION")
print("=" * 60)
print(report.to_string(index=False))

print("\nTOTAL QUERY FILES:", len(report))
print("PASS:", int((report["status"] == "PASS").sum()))
print("EMPTY:", int((report["status"] == "EMPTY_RESULT").sum()))
print("MISSING:", int((report["status"] == "MISSING_FILE").sum()))
print("TOTAL RESULT ROWS:", int(report["rows"].fillna(0).sum()))
print("\nREPORT:", output)
