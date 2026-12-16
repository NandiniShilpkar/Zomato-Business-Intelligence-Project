import pandas as pd
import numpy as np

orders = pd.read_csv("data/processed/orders.csv")
items = pd.read_csv("data/processed/order_items.csv")

# Validate FinalAmount formula
o = orders.dropna(subset=["FinalAmount", "FoodCost", "DeliveryFee", "Discount", "GST"]).copy()

expected = o["FoodCost"] + o["DeliveryFee"] - o["Discount"] + o["GST"]
difference = (o["FinalAmount"] - expected).abs()

print("FINAL AMOUNT VALIDATION")
print("Records checked:", len(o))
print("Exact matches:", (difference < 0.01).sum())
print("Mismatches:", (difference >= 0.01).sum())
print("Maximum difference:", difference.max())

# Validate TotalPrice formula
i = items.dropna(subset=["TotalPrice", "Quantity", "UnitPrice"]).copy()

expected_items = i["Quantity"] * i["UnitPrice"]
difference_items = (i["TotalPrice"] - expected_items).abs()

print("\nTOTAL PRICE VALIDATION")
print("Records checked:", len(i))
print("Exact matches:", (difference_items < 0.01).sum())
print("Mismatches:", (difference_items >= 0.01).sum())
print("Maximum difference:", difference_items.max())
