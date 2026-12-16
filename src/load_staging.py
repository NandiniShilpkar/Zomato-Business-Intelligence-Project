import sys
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

from src.config import RAW_DATA_DIR, REPORTS_DIR

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env", override=True)
required = ["PGHOST", "PGPORT", "PGDATABASE", "PGUSER", "PGPASSWORD"]
missing = [key for key in required if not __import__("os").getenv(key)]

if missing:
    raise ValueError(f"Missing environment variables in .env: {missing}")

import os

db_url = URL.create(
    drivername="postgresql+psycopg",
    username=os.getenv("PGUSER"),
    password=os.getenv("PGPASSWORD"),
    host=os.getenv("PGHOST"),
    port=int(os.getenv("PGPORT")),
    database=os.getenv("PGDATABASE"),
)

engine = create_engine(db_url, pool_pre_ping=True)

FILES = [
    "cities.csv",
    "customers.csv",
    "customer_feedback.csv",
    "delivery_partners.csv",
    "menu.csv",
    "orders.csv",
    "order_items.csv",
    "payments.csv",
    "promotions.csv",
    "restaurants.csv",
    "traffic.csv",
    "weather.csv",
]

def main():
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    results = []

    with engine.begin() as conn:
        conn.execute(text("CREATE SCHEMA IF NOT EXISTS staging"))

    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
        print("PostgreSQL connection successful!")

    for filename in FILES:
        file_path = RAW_DATA_DIR / filename

        if not file_path.exists():
            raise FileNotFoundError(f"Missing CSV file: {file_path}")

        table_name = file_path.stem
        print(f"\nImporting {filename} ...")

        df = pd.read_csv(
            file_path,
            dtype=str,
            keep_default_na=False,
            encoding="utf-8-sig"
        )

        # Raw staging preserves duplicates and blank values.
        df.to_sql(
            name=table_name,
            con=engine,
            schema="staging",
            if_exists="replace",
            index=False,
            chunksize=2000,
            method=None
        )

        with engine.connect() as conn:
            db_count = conn.execute(
                text(f'SELECT COUNT(*) FROM staging."{table_name}"')
            ).scalar_one()

        results.append({
            "table_name": table_name,
            "source_rows": len(df),
            "imported_rows": db_count,
            "columns": len(df.columns),
            "status": "PASS" if len(df) == db_count else "CHECK"
        })

        print(f"Imported: {db_count:,} rows | Columns: {len(df.columns)}")

    report = pd.DataFrame(results)
    report_path = REPORTS_DIR / "staging_import_report.csv"
    report.to_csv(report_path, index=False)

    print("\n" + "=" * 55)
    print("STAGING IMPORT SUMMARY")
    print("=" * 55)
    print(report.to_string(index=False))
    print(f"\nTotal imported rows: {report['imported_rows'].sum():,}")
    print(f"Report saved: {report_path}")

    if not (report["status"] == "PASS").all():
        sys.exit("Some row counts do not match. Please investigate.")

    print("\nSUCCESS: All 12 CSV files imported into staging.")

if __name__ == "__main__":
    try:
        main()
    finally:
        engine.dispose()
