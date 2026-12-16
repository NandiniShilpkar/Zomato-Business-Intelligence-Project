import pandas as pd

orders = pd.read_csv("data/processed/orders.csv")
items = pd.read_csv("data/processed/order_items.csv")

# FinalAmount eligibility
o = orders[orders["FinalAmount"].isna()].copy()

valid_o = (
    o["FoodCost"].notna()
    & o["DeliveryFee"].notna()
    & o["Discount"].notna()
    & o["GST"].notna()
    & (o["FoodCost"] >= 0)
)

print("FINAL AMOUNT")
print("Missing:", len(o))
print("Eligible for formula reconstruction:", valid_o.sum())
print("Not eligible:", (~valid_o).sum())

# TotalPrice eligibility
i = items[items["TotalPrice"].isna()].copy()

valid_i = (
    i["Quantity"].notna()
    & i["UnitPrice"].notna()
    & (i["Quantity"] > 0)
    & (i["UnitPrice"] >= 0)
)

print("\nTOTAL PRICE")
print("Missing:", len(i))
print("Eligible for formula reconstruction:", valid_i.sum())
print("Not eligible:", (~valid_i).sum())
