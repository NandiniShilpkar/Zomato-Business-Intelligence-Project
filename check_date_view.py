from streamlit_app.utils.database import run_query

query = """
SELECT column_name, data_type
FROM information_schema.columns
WHERE table_schema = 'analytics'
  AND table_name = 'v_orders_date_audit'
ORDER BY ordinal_position;
"""

df = run_query(query)
print(df.to_string(index=False))