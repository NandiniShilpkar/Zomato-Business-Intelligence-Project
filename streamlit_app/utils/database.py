from functools import lru_cache
import os

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import URL, create_engine, text

from src.config import PROJECT_ROOT

load_dotenv(PROJECT_ROOT / ".env")


@lru_cache(maxsize=1)
def get_engine():
    required = ["PGHOST", "PGDATABASE", "PGUSER", "PGPASSWORD"]
    missing = [key for key in required if not os.getenv(key)]

    if missing:
        raise RuntimeError(
            f"Missing database settings in .env: {', '.join(missing)}"
        )

    db_url = URL.create(
        drivername="postgresql+psycopg",
        username=os.getenv("PGUSER"),
        password=os.getenv("PGPASSWORD"),
        host=os.getenv("PGHOST"),
        port=int(os.getenv("PGPORT", "5432")),
        database=os.getenv("PGDATABASE"),
    )

    return create_engine(db_url, pool_pre_ping=True)


def test_connection():
    with get_engine().connect() as connection:
        result = connection.execute(
            text("SELECT current_database(), current_schema()")
        ).one()

    return {
        "database": result[0],
        "schema": result[1],
        "status": "Connected successfully",
    }


def run_query(query, params=None):
    with get_engine().connect() as connection:
        return pd.read_sql_query(
            text(query),
            connection,
            params=params or {}
        )
