from functools import lru_cache
import os

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from sqlalchemy import URL, create_engine, text

from src.config import PROJECT_ROOT

load_dotenv(PROJECT_ROOT / ".env")


def get_database_url():
    # Streamlit Cloud: use Neon URL from Secrets
    database_url = None

    try:
        database_url = st.secrets.get("DATABASE_URL")
    except Exception:
        pass

    # Environment variable fallback
    database_url = database_url or os.getenv("DATABASE_URL")

    if database_url:
        if database_url.startswith("postgres://"):
            database_url = database_url.replace(
                "postgres://", "postgresql+psycopg://", 1
            )
        elif database_url.startswith("postgresql://"):
            database_url = database_url.replace(
                "postgresql://", "postgresql+psycopg://", 1
            )

        return database_url

    # Local PostgreSQL: use .env
    required = ["PGHOST", "PGDATABASE", "PGUSER", "PGPASSWORD"]
    missing = [key for key in required if not os.getenv(key)]

    if missing:
        raise RuntimeError(
            f"Missing database settings: {', '.join(missing)}. "
            "Configure DATABASE_URL in Streamlit Secrets."
        )

    return URL.create(
        drivername="postgresql+psycopg",
        username=os.getenv("PGUSER"),
        password=os.getenv("PGPASSWORD"),
        host=os.getenv("PGHOST"),
        port=int(os.getenv("PGPORT", "5432")),
        database=os.getenv("PGDATABASE"),
    )


@lru_cache(maxsize=1)
def get_engine():
    return create_engine(
        get_database_url(),
        pool_pre_ping=True,
    )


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

