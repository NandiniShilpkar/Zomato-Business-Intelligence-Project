from pathlib import Path

path = Path("src/clean_data.py")
code = path.read_text(encoding="utf-8-sig")

start = code.index("def clean_text_values(df):")
end = code.index("\ndef standardize_city(df):", start)

new_function = '''def clean_text_values(df):
    """Trim whitespace and convert blank strings to proper missing values."""
    for col in df.columns:
        df[col] = df[col].astype("string").str.strip()
        df[col] = df[col].mask(df[col].eq(""), pd.NA)
    return df

'''

code = code[:start] + new_function + code[end:]
path.write_text(code, encoding="utf-8")

print("SUCCESS: clean_text_values() updated.")
