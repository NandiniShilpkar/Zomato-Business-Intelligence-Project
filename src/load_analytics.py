
from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from dotenv import load_dotenv
import os

from src.config import PROJECT_ROOT

load_dotenv(PROJECT_ROOT / ".env")

ANALYTICS_DIR = PROJECT_ROOT / "data" / "analytics"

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


def create_db_engine():
    required = ["PGHOST", "PGPORT", "PGDATABASE", "PGUSER", "PGPASSWORD"]
    missing = [key for key in required if not os.getenv(key)]

    if missing:
        raise RuntimeError(f"Missing environment variables: {missing}")

    url = URL.create(
        "postgresql+psycopg",
        username=os.getenv("PGUSER"),
        password=os.getenv("PGPASSWORD"),
        host=os.getenv("PGHOST"),
        port=int(os.getenv("PGPORT")),
        database=os.getenv("PGDATABASE"),
    )

    return create_engine(url, pool_pre_ping=True)


def main():
    engine = create_db_engine()

    print("\nLOADING ANALYTICAL DATA INTO POSTGRESQL")
    print("=" * 65)

    with engine.begin() as connection:
        connection.execute(
            text("CREATE SCHEMA IF NOT EXISTS analytics AUTHORIZATION postgres")
        )

    results = []

    for filename in FILES:
        table = Path(filename).stem
        csv_path = ANALYTICS_DIR / filename

        if not csv_path.exists():
            raise FileNotFoundError(csv_path)

        df = pd.read_csv(
            csv_path,
            keep_default_na=True,
            encoding="utf-8-sig"
        )

        # Explicitly create only this table; do not overwrite an existing one.
        with engine.begin() as connection:
            exists = connection.execute(
                text("""
                    SELECT EXISTS (
                        SELECT 1
                        FROM information_schema.tables
                        WHERE table_schema = 'analytics'
                          AND table_name = :table_name
                    )
                """),
                {"table_name": table}
            ).scalar()

        if exists:
            raise RuntimeError(
                f"analytics.{table} already exists. "
                "Stopping to prevent accidental overwrite."
            )

        df.to_sql(
            name=table,
            con=engine,
            schema="analytics",
            if_exists="fail",
            index=False,
            chunksize=2000,
            method="multi"
        )

        with engine.connect() as connection:
            db_count = connection.execute(
                text(f'SELECT COUNT(*) FROM analytics."{table}"')
            ).scalar_one()

        if db_count != len(df):
            raise RuntimeError(
                f"Row count mismatch in {table}: "
                f"CSV={len(df)}, PostgreSQL={db_count}"
            )

        results.append({
            "table_name": table,
            "csv_rows": len(df),
            "database_rows": db_count,
            "status": "PASS"
        })

        print(f"{table}: {db_count:,} rows | PASS")

    report = pd.DataFrame(results)
    report_path = PROJECT_ROOT / "data" / "reports" / "analytics_load_report.csv"
    report.to_csv(report_path, index=False)

    print("\nALL TABLES LOADED SUCCESSFULLY")
    print(f"Tables loaded: {len(results)}")
    print(f"Report: {report_path}")

    engine.dispose()


if __name__ == "__main__":
    main()
