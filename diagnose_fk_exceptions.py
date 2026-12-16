import pandas as pd

e = pd.read_csv("data/reports/data_exceptions_report.csv")

fk = e[e["issue"] == "UNMATCHED_FOREIGN_KEY"]

print("\nFOREIGN KEY EXCEPTIONS BY TABLE AND COLUMN")
print(
    fk.groupby(["table_name", "column_name"])
    .size()
    .sort_values(ascending=False)
    .to_string()
)

print("\nSAMPLE FOREIGN KEY EXCEPTIONS")
print(
    fk.groupby(["table_name", "column_name"], group_keys=False)
    .head(3)
    [["table_name", "column_name", "problem_value"]]
    .to_string(index=False)
)

print("\nTOTAL FK EXCEPTIONS:", len(fk))
