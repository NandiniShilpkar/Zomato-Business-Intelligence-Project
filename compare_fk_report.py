import pandas as pd

exceptions = pd.read_csv("data/reports/data_exceptions_report.csv")

for table in ["customers", "restaurants", "delivery_partners"]:
    subset = exceptions[
        (exceptions["table_name"] == table) &
        (exceptions["column_name"] == "City")
    ]

    processed = pd.read_csv(
        f"data/processed/{table}.csv",
        dtype=str,
        keep_default_na=False
    )

    print(f"\n{'='*55}")
    print(table.upper(), "- EXCEPTION COMPARISON")

    for _, row in subset.head(5).iterrows():
        source_row = int(row["source_row_number"])
        actual_value = processed.iloc[source_row - 2]["City"]

        print(
            f"Source row: {source_row} | "
            f"Report value: {row['problem_value']} | "
            f"Processed value: {actual_value}"
        )

print("\nTOTAL EXCEPTION COUNTS")
print(exceptions.groupby(["table_name", "issue"]).size().to_string())
