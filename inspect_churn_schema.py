
from streamlit_app.utils.database import run_query

query = """
SELECT
    table_name,
    column_name,
    data_type
FROM information_schema.columns
WHERE table_schema = 'analytics'
  AND table_name IN ('customers', 'orders')
ORDER BY table_name, ordinal_position;
"""

df = run_query(query)

print("\n=== CUSTOMERS AND ORDERS SCHEMA ===")
print(df.to_string(index=False))
