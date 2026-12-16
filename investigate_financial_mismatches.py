import pandas as pd

orders = pd.read_csv("data/processed/orders.csv")
items = pd.read_csv("data/processed/order_items.csv")

# FinalAmount mismatches
o = orders.dropna(subset=[
    "FinalAmount", "FoodCost", "DeliveryFee", "Discount", "GST"
]).copy()

o["Expected"] = (
    o["FoodCost"] + o["DeliveryFee"] - o["Discount"] + o["GST"]
)
o["Difference"] = o["FinalAmount"] - o["Expected"]

print("\nFINAL AMOUNT MISMATCHES")
print(o.loc[o["Difference"].abs() >= 0.01, [
    "OrderID", "FoodCost", "DeliveryFee",
    "Discount", "GST", "FinalAmount",
    "Expected", "Difference"
]].head(15).to_string(index=False))

# TotalPrice mismatches
i = items.dropna(subset=[
    "TotalPrice", "Quantity", "UnitPrice"
]).copy()

i["Expected"] = i["Quantity"] * i["UnitPrice"]
i["Difference"] = i["TotalPrice"] - i["Expected"]

print("\nTOTAL PRICE MISMATCHES")
print(i.loc[i["Difference"].abs() >= 0.01, [
    "OrderID", "FoodItemID", "Quantity",
    "UnitPrice", "TotalPrice",
    "Expected", "Difference"
]].head(15).to_string(index=False))
