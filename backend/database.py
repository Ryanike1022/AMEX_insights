"""
database.py — DuckDB connection manager
Loads the CSV once at startup and exposes get_db() for all routers to use.
"""

import os
import logging
import duckdb
from dotenv import load_dotenv

load_dotenv()

log = logging.getLogger(__name__)

# ── Config ────────────────────────────────────────────────────────────────────
# Set DATA_PATH in your .env file, or it defaults to data/ folder
DATA_PATH = os.getenv("DATA_PATH", "data/amex_dec2025_dashboard_data_v3.csv")

# ── Single shared connection ──────────────────────────────────────────────────
# DuckDB in-memory — fast, no setup needed
# One connection shared across all routers (thread-safe for reads)
_db: duckdb.DuckDBPyConnection | None = None


def init_db() -> None:
    """
    Load the CSV into DuckDB.
    Call this once on FastAPI startup in main.py.
    """
    global _db

    if not os.path.exists(DATA_PATH):
        raise FileNotFoundError(
            f"CSV not found at '{DATA_PATH}'. "
            f"Make sure the file is in the data/ folder and DATA_PATH is set correctly in .env"
        )

    log.info("Loading portfolio data from %s ...", DATA_PATH)

    _db = duckdb.connect(database=":memory:")

    _db.execute(f"""
        CREATE TABLE portfolio AS
        SELECT * FROM read_csv_auto('{DATA_PATH}', header=True)
    """)

    # Quick sanity check
    row_count = _db.execute("SELECT COUNT(*) FROM portfolio").fetchone()[0]
    columns   = [col[0] for col in _db.execute("DESCRIBE portfolio").fetchall()]

    log.info("DuckDB ready — %d rows loaded", row_count)
    log.info("Columns: %s", columns)


def get_db() -> duckdb.DuckDBPyConnection:
    """
    Return the shared DuckDB connection.
    All routers call this to run queries.
    Raises a clear error if init_db() was never called.
    """
    if _db is None:
        raise RuntimeError(
            "Database not initialised. "
            "Make sure init_db() is called in the FastAPI startup event."
        )
    return _db


def close_db() -> None:
    """
    Close the DuckDB connection.
    Call this on FastAPI shutdown in main.py.
    """
    global _db
    if _db is not None:
        _db.close()
        _db = None
        log.info("DuckDB connection closed.")