import pandas as pd

orders = pd.read_csv("data/processed/orders.csv")
items = pd.read_csv("data/processed/order_items.csv")

# FinalAmount mismatches excluding negative FoodCost
o = orders.dropna(subset=[
    "FinalAmount", "FoodCost", "DeliveryFee", "Discount", "GST"
]).copy()

o["Expected"] = o["FoodCost"] + o["DeliveryFee"] - o["Discount"] + o["GST"]

mismatch_o = o[(o["FinalAmount"] - o["Expected"]).abs() >= 0.01]

print("FINAL AMOUNT MISMATCH ANALYSIS")
print("Total mismatches:", len(mismatch_o))
print("With negative FoodCost:", (mismatch_o["FoodCost"] < 0).sum())
print("With non-negative FoodCost:", (mismatch_o["FoodCost"] >= 0).sum())

# TotalPrice mismatches excluding negative Quantity
i = items.dropna(subset=[
    "TotalPrice", "Quantity", "UnitPrice"
]).copy()

i["Expected"] = i["Quantity"] * i["UnitPrice"]

mismatch_i = i[(i["TotalPrice"] - i["Expected"]).abs() >= 0.01]

print("\nTOTAL PRICE MISMATCH ANALYSIS")
print("Total mismatches:", len(mismatch_i))
print("With negative Quantity:", (mismatch_i["Quantity"] < 0).sum())
print("With positive Quantity:", (mismatch_i["Quantity"] > 0).sum())
