from pathlib import Path

path = Path("src/clean_data.py")
code = path.read_text(encoding="utf-8-sig")

start = code.index("def standardize_city(df):")
end = code.index("\ndef add_exception(", start)

new_function = '''def standardize_city(df, canonical_cities=None):
    """Standardize city aliases and capitalization using master city names."""
    if "City" not in df.columns:
        return df

    if not canonical_cities:
        return df

    def map_city(value):
        if pd.isna(value):
            return value

        key = str(value).strip().casefold()
        key = CITY_MAPPING.get(key, key).casefold()

        return canonical_cities.get(key, str(value).strip())

    df["City"] = df["City"].apply(map_city)
    return df

'''

code = code[:start] + new_function + code[end:]

# Initialize master city lookup.
code = code.replace(
    "data = {}\ncleaning_results = []",
    "data = {}\ncanonical_cities = {}\ncleaning_results = []"
)

# Replace old city standardization call.
code = code.replace(
    "    # Standardize known city aliases.\n    df = standardize_city(df)",
    '''    # Build master city lookup or standardize against it.
    if table == "cities":
        canonical_cities = {
            str(city).strip().casefold(): str(city).strip()
            for city in df["City"].dropna().unique()
        }
    else:
        df = standardize_city(df, canonical_cities)'''
)

path.write_text(code, encoding="utf-8")
print("SUCCESS: City standardization code updated.")
