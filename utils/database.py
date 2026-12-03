"""
AirVision India — utils/database.py

Pure SQLite layer. No Streamlit imports. No presentation logic.

This is the single source of truth for all database operations.
Frontend code must access data only through the functions defined here.

Database file : data/AirVision.db  (relative to project root)
Table         : air_quality_records
Unique key    : (City, Date) — prevents duplicate imports
"""
from __future__ import annotations
import sqlite3
import pandas as pd
from pathlib import Path

# ── Database path ──────────────────────────────────────────────────────────────
# This file lives in utils/ — one level below the project root.
DB_PATH = Path(__file__).parent.parent / "data" / "AirVision.db"

# All columns that may be stored. City + Date form the unique key.
_POLLUTANT_COLS = [
    "PM2_5", "PM10", "NO", "NO2", "NOx", "NH3",
    "CO", "SO2", "O3", "Benzene", "Toluene", "Xylene",
]

# Map DataFrame column names → DB column names (dots are invalid in SQL identifiers)
_COL_MAP = {"PM2.5": "PM2_5"}
_COL_MAP_REV = {"PM2_5": "PM2.5"}

# Connection timeout — how long to wait (seconds) when the DB is locked
_TIMEOUT = 30


def _get_connection() -> sqlite3.Connection:
    """
    Open (or create) the SQLite database and return a connection.

    - timeout=30  : wait up to 30 s for a write lock before raising OperationalError
    - busy_timeout: same wait expressed as a SQLite PRAGMA (ms) for sub-second retries
    - check_same_thread=False: safe for Streamlit's threading model (each call gets
      its own short-lived connection that is closed before returning)
    - No journal_mode PRAGMA: changing journal mode requires an exclusive lock and
      will raise "database is locked" if any other connection is open.
      The database keeps whatever journal mode was set at creation time (WAL).
    """
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH), timeout=_TIMEOUT, check_same_thread=False)
    conn.execute(f"PRAGMA busy_timeout={_TIMEOUT * 1000};")
    return conn


def init_db() -> None:
    """
    Create the air_quality_records table if it does not already exist.

    Safe to call multiple times — CREATE TABLE IF NOT EXISTS is a no-op when
    the table already exists. Does not modify or delete any existing records.
    """
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = _get_connection()
    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS air_quality_records (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                City      TEXT    NOT NULL,
                Date      TEXT    NOT NULL,
                AQI       REAL,
                AQI_Bucket TEXT,
                PM2_5     REAL,
                PM10      REAL,
                NO        REAL,
                NO2       REAL,
                NOx       REAL,
                NH3       REAL,
                CO        REAL,
                SO2       REAL,
                O3        REAL,
                Benzene   REAL,
                Toluene   REAL,
                Xylene    REAL,
                UNIQUE (City, Date)
            )
        """)
        conn.commit()
    finally:
        conn.close()


def import_dataframe(df: pd.DataFrame, invalid_rows: int = 0) -> dict:
    """
    Insert rows from a preprocessed DataFrame into the database.

    Uses INSERT OR IGNORE so existing (City, Date) pairs are silently skipped.
    Uses an explicit transaction with rollback on failure.
    Parameterized SQL throughout — no string interpolation of values.

    Parameters
    ----------
    df           : preprocessed DataFrame (output of data_loader.preprocess)
    invalid_rows : count of rows already dropped by preprocessing (bad dates etc.)

    Returns a dict with keys:
        total_input  — rows received (after preprocessing)
        inserted     — new rows written to DB
        skipped      — duplicate (City, Date) pairs ignored
        invalid      — rows dropped before this call (from preprocessing)
        errors       — 1 if a database error occurred, else 0
        detail       — error message string (only present on errors=1)
    """
    # Rename PM2.5 → PM2_5 for SQL compatibility
    db_df = df.rename(columns=_COL_MAP).copy()

    # Ensure Date is a string in ISO format for SQLite TEXT storage
    db_df["Date"] = pd.to_datetime(db_df["Date"]).dt.strftime("%Y-%m-%d")

    # Build column list from what is actually available
    base_cols = ["City", "Date", "AQI", "AQI_Bucket"]
    poll_db_cols = [c for c in _POLLUTANT_COLS if c in db_df.columns]
    all_cols = [c for c in base_cols + poll_db_cols if c in db_df.columns]

    placeholders = ", ".join(["?"] * len(all_cols))
    col_names = ", ".join(all_cols)
    sql = (
        f"INSERT OR IGNORE INTO air_quality_records ({col_names}) "
        f"VALUES ({placeholders})"
    )

    # Convert to list of tuples, replacing NaN/NaT with None for SQLite
    def _clean_val(v):
        try:
            if pd.isna(v):
                return None
        except (TypeError, ValueError):
            pass
        return v

    rows = [
        tuple(_clean_val(v) for v in row)
        for row in db_df[all_cols].itertuples(index=False, name=None)
    ]

    # Open a single connection for the entire insert + count operation
    conn = _get_connection()
    try:
        rows_before = conn.execute("SELECT COUNT(*) FROM air_quality_records").fetchone()[0]
        conn.execute("BEGIN")
        conn.executemany(sql, rows)
        conn.commit()
        rows_after = conn.execute("SELECT COUNT(*) FROM air_quality_records").fetchone()[0]
    except sqlite3.Error as e:
        try:
            conn.rollback()
        except Exception:
            pass
        conn.close()
        return {
            "total_input": len(df),
            "inserted": 0,
            "skipped": len(df),
            "invalid": invalid_rows,
            "errors": 1,
            "detail": str(e),
        }
    finally:
        conn.close()

    inserted = rows_after - rows_before
    skipped = max(len(df) - inserted, 0)

    return {
        "total_input": len(df),
        "inserted": inserted,
        "skipped": skipped,
        "invalid": invalid_rows,
        "errors": 0,
    }


def load_all() -> pd.DataFrame:
    """
    Load all records from the database as a DataFrame.
    Returns an empty DataFrame if the table does not exist or has no rows.
    Renames DB columns (PM2_5) back to DataFrame names (PM2.5).
    """
    conn = _get_connection()
    try:
        df = pd.read_sql_query(
            "SELECT * FROM air_quality_records ORDER BY City, Date",
            conn,
        )
    except sqlite3.Error:
        return pd.DataFrame()
    finally:
        conn.close()

    if df.empty:
        return df

    df = df.drop(columns=["id"], errors="ignore")
    df = df.rename(columns=_COL_MAP_REV)
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

    return df


def db_status() -> dict:
    """
    Return a summary of what is stored in the database.
    Keys: exists, total_records, cities, date_min, date_max, db_path.
    """
    if not DB_PATH.exists():
        return {
            "exists": False, "total_records": 0, "cities": 0,
            "date_min": "N/A", "date_max": "N/A", "db_path": str(DB_PATH),
        }
    conn = _get_connection()
    try:
        row = conn.execute(
            "SELECT COUNT(*), COUNT(DISTINCT City), MIN(Date), MAX(Date) "
            "FROM air_quality_records"
        ).fetchone()
        return {
            "exists": True,
            "total_records": row[0] or 0,
            "cities": row[1] or 0,
            "date_min": row[2] or "N/A",
            "date_max": row[3] or "N/A",
            "db_path": str(DB_PATH),
        }
    except sqlite3.Error as e:
        return {
            "exists": True, "total_records": 0, "cities": 0,
            "date_min": "N/A", "date_max": "N/A",
            "db_path": str(DB_PATH), "error": str(e),
        }
    finally:
        conn.close()


def _total_records() -> int:
    """Return the current row count (helper, kept for compatibility)."""
    conn = _get_connection()
    try:
        return conn.execute("SELECT COUNT(*) FROM air_quality_records").fetchone()[0]
    except sqlite3.Error:
        return 0
    finally:
        conn.close()


def db_exists_and_has_data() -> bool:
    """Quick check: does the DB file exist and contain at least one row?"""
    if not DB_PATH.exists():
        return False
    try:
        return _total_records() > 0
    except sqlite3.Error:
        return False
