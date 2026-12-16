import pandas as pd

orders = pd.read_csv("data/processed/orders.csv")
items = pd.read_csv("data/processed/order_items.csv")
payments = pd.read_csv("data/processed/payments.csv")

# 1. Negative financial values in orders
print("\n1. NEGATIVE ORDER VALUES")
for col in ["FoodCost", "DeliveryFee", "Discount", "GST", "FinalAmount"]:
    if col in orders.columns:
        print(f"{col}: {(orders[col] < 0).sum()}")

# 2. Order status distribution for negative FoodCost
negative_orders = orders[orders["FoodCost"] < 0]

print("\n2. NEGATIVE FOODCOST BY ORDER STATUS")
print(negative_orders["OrderStatus"].value_counts(dropna=False).to_string())

print("\nSAMPLE NEGATIVE ORDERS")
print(negative_orders[
    ["OrderID", "FoodCost", "DeliveryFee", "Discount",
     "GST", "FinalAmount", "OrderStatus"]
].head(20).to_string(index=False))

# 3. Negative quantities and prices
print("\n3. NEGATIVE ORDER ITEM VALUES")
for col in ["Quantity", "UnitPrice", "TotalPrice"]:
    print(f"{col}: {(items[col] < 0).sum()}")

negative_items = items[items["Quantity"] < 0]

print("\n4. NEGATIVE QUANTITY BY ORDER")
print(negative_items.head(20).to_string(index=False))

# 5. Payment status of negative FoodCost orders
print("\n5. PAYMENT STATUS FOR NEGATIVE FOODCOST ORDERS")
merged = negative_orders[["OrderID"]].merge(
    payments[["OrderID", "PaymentStatus"]],
    on="OrderID",
    how="left"
)
print(merged["PaymentStatus"].value_counts(dropna=False).to_string())

# 6. Check overlap between negative order and item records
negative_order_ids = set(negative_orders["OrderID"])
negative_item_order_ids = set(negative_items["OrderID"])

print("\n6. OVERLAP")
print("Negative FoodCost orders:", len(negative_order_ids))
print("Negative Quantity orders:", len(negative_item_order_ids))
print("Orders appearing in both:", len(negative_order_ids & negative_item_order_ids))
