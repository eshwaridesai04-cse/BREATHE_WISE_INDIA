"""
Data quality analysis utilities for AirVision India.
"""
import pandas as pd
import numpy as np
from utils.data_loader import OPTIONAL_POLLUTANTS, REQUIRED_COLUMNS, AQI_BUCKET_COL


def missing_value_report(df: pd.DataFrame) -> pd.DataFrame:
    """Return a dataframe summarising missing values per column."""
    total = len(df)
    report = []
    for col in df.columns:
        missing = df[col].isna().sum()
        pct = round(missing / total * 100, 2) if total > 0 else 0
        report.append({
            "Column": col,
            "Non-Null Count": total - missing,
            "Missing Count": missing,
            "Missing %": pct,
            "Data Type": str(df[col].dtype),
        })
    return pd.DataFrame(report)


def duplicate_report(df: pd.DataFrame) -> dict:
    """Return duplicate row count before deduplication."""
    dupes = df.duplicated().sum()
    return {"duplicate_rows": int(dupes)}


def pollutant_completeness(df: pd.DataFrame) -> pd.DataFrame:
    """Return completeness stats for each optional pollutant."""
    total = len(df)
    rows = []
    for col in OPTIONAL_POLLUTANTS:
        present = col in df.columns
        if present:
            filled = df[col].notna().sum()
            pct = round(filled / total * 100, 2) if total > 0 else 0
        else:
            filled = 0
            pct = 0
        rows.append({
            "Pollutant": col,
            "Available": "Yes" if present else "No",
            "Filled Records": filled if present else "N/A",
            "Completeness %": pct if present else "N/A",
        })
    return pd.DataFrame(rows)


def dataset_dimensions(df: pd.DataFrame) -> dict:
    """Return basic dimension info."""
    return {
        "rows": len(df),
        "columns": len(df.columns),
        "column_names": list(df.columns),
    }


def date_coverage(df: pd.DataFrame) -> dict:
    """Return date range and year/month coverage."""
    if "Date" not in df.columns:
        return {}
    dates = df["Date"].dropna()
    if dates.empty:
        return {}
    return {
        "start": dates.min().strftime("%Y-%m-%d"),
        "end": dates.max().strftime("%Y-%m-%d"),
        "total_days": (dates.max() - dates.min()).days,
        "years_covered": sorted(df["Year"].dropna().unique().astype(int).tolist()) if "Year" in df.columns else [],
    }


def city_coverage(df: pd.DataFrame) -> dict:
    """Return city coverage info."""
    if "City" not in df.columns:
        return {}
    cities = df["City"].dropna().unique().tolist()
    return {
        "total_cities": len(cities),
        "cities": sorted(cities),
    }
