import pandas as pd

orders = pd.read_csv("data/processed/orders.csv")
items = pd.read_csv("data/processed/order_items.csv")
payments = pd.read_csv("data/processed/payments.csv")

negative_items = items[items["Quantity"] < 0]

# Join order status
result = negative_items.merge(
    orders[["OrderID", "OrderStatus", "FoodCost"]],
    on="OrderID",
    how="left"
)

# Join payment status
result = result.merge(
    payments[["OrderID", "PaymentStatus"]],
    on="OrderID",
    how="left"
)

print("\nNEGATIVE QUANTITY BY ORDER STATUS")
print(result["OrderStatus"].value_counts(dropna=False).to_string())

print("\nNEGATIVE QUANTITY BY PAYMENT STATUS")
print(result["PaymentStatus"].value_counts(dropna=False).to_string())

print("\nNEGATIVE QUANTITY WITH STATUS DETAILS")
print(
    result.groupby(
        ["OrderStatus", "PaymentStatus"],
        dropna=False
    ).size().to_string()
)

print("\nNEGATIVE QUANTITY WITH POSITIVE FOOD COST")
print(((result["Quantity"] < 0) & (result["FoodCost"] > 0)).sum())
