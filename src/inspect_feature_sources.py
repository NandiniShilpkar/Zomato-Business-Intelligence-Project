from pathlib import Path
import pandas as pd

folders = {
    "raw": Path("data/raw"),
    "processed": Path("data/processed"),
    "analytics": Path("data/analytics"),
}

for folder_name, folder in folders.items():
    print("\n" + "=" * 75)
    print(f"{folder_name.upper()} DATA")
    print("=" * 75)

    if not folder.exists():
        print("Folder not found.")
        continue

    for file in sorted(folder.glob("*.csv")):
        try:
            df = pd.read_csv(file, nrows=5)
            print(f"\nFILE: {file.name}")
            print("Columns:", list(df.columns))
            print("Sample:")
            print(df.head(2).to_string(index=False))
        except Exception as exc:
            print(f"\nFILE: {file.name} | ERROR: {exc}")
