import pandas as pd

cities = pd.read_csv("data/processed/cities.csv")
print("MASTER CITY LIST:")
print(cities["City"].sort_values().to_string(index=False))

print("\nTOTAL MASTER CITIES:", cities["City"].nunique())
