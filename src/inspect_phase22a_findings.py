from pathlib import Path
import pandas as pd
import subprocess

reports = Path("data/reports")

source_file = reports / "phase22a_source_code_evidence.csv"
json_file = reports / "phase22a_source_provenance_audit.json"

source = pd.read_csv(source_file)

print("\nPHASE 22A – DEDUPLICATED EVIDENCE REVIEW")
print("=" * 75)

if not source.empty:
    source = source.drop_duplicates(
        subset=["file", "line", "category", "text"]
    )

    source.to_csv(
        reports / "phase22a_source_code_evidence_deduplicated.csv",
        index=False
    )

    print("\nUNIQUE EVIDENCE COUNT:", len(source))

    print("\nMATCHES BY CATEGORY")
    print(source.groupby("category").size().to_string())

    print("\nMATCHES BY FILE")
    print(source.groupby("file").size().sort_values(
        ascending=False
    ).to_string())

    print("\nALL UNIQUE MATCHING LINES")
    for _, row in source.iterrows():
        print(
            f"\n[{row['category']}] "
            f"{row['file']}:{row['line']}"
        )
        print(str(row["text"])[:300])

else:
    print("No source-code matches found.")

print("\nGIT DIAGNOSTICS")
print("=" * 75)

print(".git exists:", Path(".git").exists())

try:
    result = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        capture_output=True,
        text=True
    )
    print("Git return code:", result.returncode)
    print("Git root:", result.stdout.strip() or "Not detected")
    print("Git error:", result.stderr.strip() or "None")
except Exception as exc:
    print("Git diagnostic error:", exc)

print("\nOUTPUT")
print("data/reports/phase22a_source_code_evidence_deduplicated.csv")
print("\nNo source datasets or models modified.")
