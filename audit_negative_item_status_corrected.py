import pandas as pd

orders = pd.read_csv("data/processed/orders.csv")
items = pd.read_csv("data/processed/order_items.csv")
payments = pd.read_csv("data/processed/payments.csv")

# Keep exactly one row per order in the order lookup
order_lookup = orders[
    ["OrderID", "OrderStatus", "FoodCost"]
].drop_duplicates("OrderID")

# Aggregate payment statuses before joining
payment_lookup = (
    payments.groupby("OrderID")["PaymentStatus"]
    .agg(lambda x: " | ".join(sorted(set(x.dropna().astype(str))))
         if x.notna().any() else "Missing")
    .reset_index()
)

# Start with original negative item rows
negative_items = items[items["Quantity"] < 0].copy()

result = negative_items.merge(
    order_lookup, on="OrderID", how="left", validate="many_to_one"
)

result = result.merge(
    payment_lookup, on="OrderID", how="left", validate="many_to_one"
)

print("ORIGINAL NEGATIVE ITEM ROWS:", len(negative_items))
print("AUDIT ROWS AFTER SAFE JOINS:", len(result))

print("\nNEGATIVE QUANTITY BY ORDER STATUS")
print(result["OrderStatus"].value_counts(dropna=False).to_string())

print("\nNEGATIVE QUANTITY BY PAYMENT STATUS")
print(result["PaymentStatus"].value_counts(dropna=False).to_string())

print("\nORDER STATUS + PAYMENT STATUS")
print(
    result.groupby(
        ["OrderStatus", "PaymentStatus"],
        dropna=False
    ).size().to_string()
)

print("\nNEGATIVE QUANTITY WITH POSITIVE FOOD COST")
print(((result["Quantity"] < 0) & (result["FoodCost"] > 0)).sum())

print("\nORDERS WITH MULTIPLE PAYMENT RECORDS")
print(payments.groupby("OrderID").size().gt(1).sum())
