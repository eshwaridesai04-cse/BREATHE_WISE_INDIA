"""
Data loading and validation utilities for AirVision India.
"""
from __future__ import annotations
import pandas as pd
import numpy as np
import streamlit as st

REQUIRED_COLUMNS = ["City", "Date", "AQI"]
OPTIONAL_POLLUTANTS = ["PM2.5", "PM10", "NO", "NO2", "NOx", "NH3", "CO", "SO2", "O3", "Benzene", "Toluene", "Xylene"]
AQI_BUCKET_COL = "AQI_Bucket"

SEASON_MAP = {
    12: "Winter", 1: "Winter", 2: "Winter",
    3: "Summer", 4: "Summer", 5: "Summer",
    6: "Monsoon", 7: "Monsoon", 8: "Monsoon", 9: "Monsoon",
    10: "Post-Monsoon", 11: "Post-Monsoon"
}

MONTH_NAMES = {
    1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr", 5: "May", 6: "Jun",
    7: "Jul", 8: "Aug", 9: "Sep", 10: "Oct", 11: "Nov", 12: "Dec"
}


def load_csv(uploaded_file) -> pd.DataFrame:
    """Load a CSV file uploaded via Streamlit uploader."""
    try:
        df = pd.read_csv(uploaded_file)
        return df
    except Exception as e:
        st.error(f"Failed to read CSV: {e}")
        return None


def validate_dataframe(df: pd.DataFrame) -> tuple[bool, list]:
    """Validate that required columns exist. Returns (valid, missing_cols)."""
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    return len(missing) == 0, missing


def preprocess(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean and enrich the dataframe with derived columns.

    Returns (cleaned_df, removed_dupes, invalid_rows) where:
      - removed_dupes : exact-duplicate rows dropped within the file
      - invalid_rows  : rows dropped because Date could not be parsed
    """
    df = df.copy()
    total_in = len(df)

    # Parse dates — coerce unparseable values to NaT, then drop them
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    invalid_dates = df["Date"].isna().sum()
    df = df.dropna(subset=["Date"])

    # Extract time components
    df["Year"] = df["Date"].dt.year
    df["Month"] = df["Date"].dt.month
    df["MonthName"] = df["Month"].map(MONTH_NAMES)
    df["Season"] = df["Month"].map(SEASON_MAP)

    # Ensure AQI is numeric (coerce non-numeric to NaN; keep the row)
    df["AQI"] = pd.to_numeric(df["AQI"], errors="coerce")

    # Convert optional pollutant columns
    for col in OPTIONAL_POLLUTANTS:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # Remove exact-duplicate rows within the file
    before = len(df)
    df = df.drop_duplicates()
    after = len(df)
    removed_dupes = before - after

    # AQI_Bucket: derive if missing
    if AQI_BUCKET_COL not in df.columns:
        df[AQI_BUCKET_COL] = df["AQI"].apply(aqi_to_bucket)
    else:
        df[AQI_BUCKET_COL] = df[AQI_BUCKET_COL].fillna(df["AQI"].apply(aqi_to_bucket))

    return df, removed_dupes, int(invalid_dates)


def aqi_to_bucket(aqi):
    """Map AQI value to category string."""
    if pd.isna(aqi):
        return "Unknown"
    aqi = float(aqi)
    if aqi <= 50:
        return "Good"
    elif aqi <= 100:
        return "Satisfactory"
    elif aqi <= 200:
        return "Moderate"
    elif aqi <= 300:
        return "Poor"
    elif aqi <= 400:
        return "Very Poor"
    else:
        return "Severe"


def available_pollutants(df: pd.DataFrame) -> list:
    """Return list of pollutant columns actually present in df."""
    return [c for c in OPTIONAL_POLLUTANTS if c in df.columns]


def get_session_data() -> pd.DataFrame | None:
    """
    Retrieve preprocessed dataframe from Streamlit session state.
    If the session is empty, automatically restores data from the SQLite database
    so that navigating directly to any page works without visiting the Home page first.
    """
    if "df" not in st.session_state:
        _try_autoload_from_db()
    return st.session_state.get("df", None)


def _try_autoload_from_db() -> None:
    """
    Silently load the full DB into session state if the DB has records.
    Called automatically by get_session_data() when the session is empty.
    No-op if the database is empty or missing.
    """
    from utils.database import db_exists_and_has_data
    if not db_exists_and_has_data():
        return
    df = load_from_db()
    if df is not None:
        st.session_state["df"] = df
        st.session_state["summary"] = data_summary(df)
        st.session_state["removed_dupes"] = 0
        st.session_state["db_autoloaded"] = True


def load_from_db() -> pd.DataFrame | None:
    """
    Load all records from SQLite, run through preprocess(), and return
    the enriched DataFrame (with Year, Month, Season, AQI_Bucket).
    Returns None if the database is empty or missing.
    """
    from utils.database import load_all, db_exists_and_has_data
    if not db_exists_and_has_data():
        return None
    raw = load_all()
    if raw.empty:
        return None
    df, _, _ = preprocess(raw)
    return df


def data_summary(df: pd.DataFrame) -> dict:
    """Return a quick summary dict for the loaded dataset."""
    return {
        "rows": len(df),
        "cities": df["City"].nunique(),
        "date_min": df["Date"].min().strftime("%Y-%m-%d") if not df["Date"].isna().all() else "N/A",
        "date_max": df["Date"].max().strftime("%Y-%m-%d") if not df["Date"].isna().all() else "N/A",
        "years": sorted(df["Year"].dropna().unique().astype(int).tolist()),
        "city_list": sorted(df["City"].dropna().unique().tolist()),
        "pollutants": available_pollutants(df),
    }
