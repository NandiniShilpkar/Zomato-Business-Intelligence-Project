from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import URL
from dotenv import load_dotenv
from pathlib import Path
import os
import json

load_dotenv(override=True)

required = ["PGUSER", "PGPASSWORD", "PGHOST", "PGPORT", "PGDATABASE"]
missing = [key for key in required if not os.getenv(key)]

if missing:
    raise ValueError(f"Missing .env settings: {missing}")

url = URL.create(
    drivername="postgresql+psycopg",
    username=os.getenv("PGUSER"),
    password=os.getenv("PGPASSWORD"),
    host=os.getenv("PGHOST"),
    port=int(os.getenv("PGPORT")),
    database=os.getenv("PGDATABASE")
)

engine = create_engine(url)
inspector = inspect(engine)

schema = "analytics"

with engine.connect() as conn:
    database = conn.execute(
        text("SELECT current_database()")
    ).scalar()

    tables = inspector.get_table_names(schema=schema)
    views = inspector.get_view_names(schema=schema)

    result = {
        "database": database,
        "schema": schema,
        "tables": {},
        "views": {}
    }

    for table in tables:
        result["tables"][table] = [
            {
                "name": c["name"],
                "type": str(c["type"]),
                "nullable": c["nullable"]
            }
            for c in inspector.get_columns(table, schema=schema)
        ]

    for view in views:
        result["views"][view] = [
            {
                "name": c["name"],
                "type": str(c["type"])
            }
            for c in inspector.get_columns(view, schema=schema)
        ]

Path("data/reports").mkdir(parents=True, exist_ok=True)

output = Path("data/reports/phase23a_schema_inventory.json")
output.write_text(json.dumps(result, indent=4), encoding="utf-8")

print("\nPHASE 23A – SCHEMA INSPECTION")
print("=" * 55)
print("Database:", database)
print("Tables:", len(tables))
print("Views:", len(views))

for name, columns in result["tables"].items():
    print(f"\nTABLE: {name}")
    for c in columns:
        print(f"  {c['name']} | {c['type']}")

for name, columns in result["views"].items():
    print(f"\nVIEW: {name}")
    for c in columns:
        print(f"  {c['name']} | {c['type']}")

print("\nSaved:", output)
engine.dispose()
