"""
AirVision India — utils/analytics.py

Core analytics, statistical anomaly detection, and automated insights.
All computations are purely statistical — no machine learning.
"""
from __future__ import annotations
import pandas as pd
import numpy as np
from utils.data_loader import available_pollutants, SEASON_MAP


# ══════════════════════════════════════════════════════════════════════════════
# City-level analytics
# ══════════════════════════════════════════════════════════════════════════════

def city_aqi_ranking(df: pd.DataFrame) -> pd.DataFrame:
    """Return cities ranked by average AQI descending."""
    ranked = (
        df.groupby("City")["AQI"]
        .agg(["mean", "median", "count"])
        .rename(columns={"mean": "Avg AQI", "median": "Median AQI", "count": "Records"})
        .reset_index()
        .sort_values("Avg AQI", ascending=False)
    )
    ranked["Avg AQI"] = ranked["Avg AQI"].round(1)
    ranked["Median AQI"] = ranked["Median AQI"].round(1)
    return ranked


def city_pollutant_profile(df: pd.DataFrame, city: str) -> dict:
    """Return average pollutant values for a single city."""
    city_df = df[df["City"] == city]
    polls = available_pollutants(df)
    profile = {"AQI": round(city_df["AQI"].mean(), 1)}
    for p in polls:
        val = city_df[p].mean()
        profile[p] = round(val, 2) if not pd.isna(val) else None
    return profile


def city_aqi_trend(df: pd.DataFrame, city: str) -> pd.DataFrame:
    """Return monthly average AQI trend for a city."""
    cdf = df[df["City"] == city].copy()
    trend = (
        cdf.groupby(["Year", "Month"])["AQI"]
        .mean()
        .reset_index()
        .sort_values(["Year", "Month"])
    )
    trend["AQI"] = trend["AQI"].round(1)
    trend["YearMonth"] = trend["Year"].astype(str) + "-" + trend["Month"].astype(str).str.zfill(2)
    return trend


def city_monthly_pattern(df: pd.DataFrame, city: str) -> pd.DataFrame:
    """Return average AQI by month (across all years) for a city."""
    cdf = df[df["City"] == city]
    pattern = (
        cdf.groupby("Month")["AQI"]
        .mean()
        .reset_index()
        .sort_values("Month")
    )
    pattern["AQI"] = pattern["AQI"].round(1)
    month_names = {1:"Jan",2:"Feb",3:"Mar",4:"Apr",5:"May",6:"Jun",
                   7:"Jul",8:"Aug",9:"Sep",10:"Oct",11:"Nov",12:"Dec"}
    pattern["MonthName"] = pattern["Month"].map(month_names)
    return pattern


def aqi_category_distribution(df: pd.DataFrame, city: str = None) -> pd.DataFrame:
    """Return AQI bucket distribution for all data or a specific city."""
    subset = df[df["City"] == city] if city else df
    dist = (
        subset["AQI_Bucket"]
        .value_counts()
        .reset_index()
        .rename(columns={"index": "Category", "AQI_Bucket": "Count"})
    )
    dist.columns = ["Category", "Count"]
    return dist


# ══════════════════════════════════════════════════════════════════════════════
# Overall trends
# ══════════════════════════════════════════════════════════════════════════════

def monthly_overall_trend(df: pd.DataFrame, year: int = None) -> pd.DataFrame:
    """Return overall monthly average AQI, optionally filtered by year."""
    subset = df[df["Year"] == year] if year else df
    trend = (
        subset.groupby("Month")["AQI"]
        .mean()
        .reset_index()
        .sort_values("Month")
    )
    trend["AQI"] = trend["AQI"].round(1)
    month_names = {1:"Jan",2:"Feb",3:"Mar",4:"Apr",5:"May",6:"Jun",
                   7:"Jul",8:"Aug",9:"Sep",10:"Oct",11:"Nov",12:"Dec"}
    trend["MonthName"] = trend["Month"].map(month_names)
    return trend


def yearly_overall_trend(df: pd.DataFrame) -> pd.DataFrame:
    """Return yearly average AQI."""
    trend = (
        df.groupby("Year")["AQI"]
        .mean()
        .reset_index()
        .sort_values("Year")
    )
    trend["AQI"] = trend["AQI"].round(1)
    return trend


# ══════════════════════════════════════════════════════════════════════════════
# Seasonal analytics
# ══════════════════════════════════════════════════════════════════════════════

def seasonal_aqi(df: pd.DataFrame) -> pd.DataFrame:
    """Return average AQI per season."""
    if "Season" not in df.columns:
        return pd.DataFrame()
    seasonal = (
        df.groupby("Season")["AQI"]
        .agg(["mean", "count"])
        .rename(columns={"mean": "Avg AQI", "count": "Records"})
        .reset_index()
        .sort_values("Avg AQI", ascending=False)
    )
    seasonal["Avg AQI"] = seasonal["Avg AQI"].round(1)
    return seasonal


def seasonal_pollutants(df: pd.DataFrame) -> pd.DataFrame:
    """Return average pollutant values by season."""
    polls = available_pollutants(df)
    if not polls or "Season" not in df.columns:
        return pd.DataFrame()
    cols = ["Season"] + polls
    available_cols = [c for c in cols if c in df.columns]
    seasonal = df[available_cols].groupby("Season").mean().round(2).reset_index()
    return seasonal


def city_seasonal_aqi(df: pd.DataFrame, cities: list) -> pd.DataFrame:
    """Return average AQI per city per season."""
    if "Season" not in df.columns:
        return pd.DataFrame()
    subset = df[df["City"].isin(cities)] if cities else df
    result = (
        subset.groupby(["City", "Season"])["AQI"]
        .mean()
        .round(1)
        .reset_index()
        .rename(columns={"AQI": "Avg AQI"})
    )
    return result


# ══════════════════════════════════════════════════════════════════════════════
# Correlations
# ══════════════════════════════════════════════════════════════════════════════

def pollutant_aqi_correlation(df: pd.DataFrame) -> pd.DataFrame:
    """Return Pearson correlation of each pollutant with AQI."""
    polls = available_pollutants(df)
    if not polls:
        return pd.DataFrame()
    rows = []
    for p in polls:
        valid = df[["AQI", p]].dropna()
        if len(valid) > 10:
            corr = valid["AQI"].corr(valid[p])
            rows.append({"Pollutant": p, "Correlation with AQI": round(corr, 3)})
    result = pd.DataFrame(rows).sort_values("Correlation with AQI", ascending=False)
    return result


# ══════════════════════════════════════════════════════════════════════════════
# Statistical anomaly / spike detection  (merged from utils/anomaly_detection.py)
# Pure statistical thresholding — no machine learning.
# ══════════════════════════════════════════════════════════════════════════════

def detect_spikes(df: pd.DataFrame, threshold_sigma: float = 2.0,
                  city: str = None, year: int = None) -> pd.DataFrame:
    """
    Detect AQI spikes using per-city mean + threshold_sigma * std.

    A spike is flagged when AQI > city_mean + threshold_sigma * city_std.
    Returns a DataFrame of anomalous records with added context columns.
    """
    subset = df.copy()
    if city:
        subset = subset[subset["City"] == city]
    if year:
        subset = subset[subset["Year"] == year]

    if subset.empty or "AQI" not in subset.columns:
        return pd.DataFrame()

    city_stats = (
        df.groupby("City")["AQI"]
        .agg(mean="mean", std="std")
        .reset_index()
    )
    city_stats["Threshold"] = city_stats["mean"] + threshold_sigma * city_stats["std"].fillna(0)

    merged = subset.merge(city_stats, on="City", how="left")
    merged.rename(columns={"mean": "City_Mean_AQI", "std": "City_Std_AQI"}, inplace=True)

    spikes = merged[merged["AQI"] > merged["Threshold"]].copy()
    if spikes.empty:
        return pd.DataFrame()

    spikes["AQI_Above_Normal"] = (spikes["AQI"] - spikes["City_Mean_AQI"]).round(1)
    spikes["City_Mean_AQI"] = spikes["City_Mean_AQI"].round(1)
    spikes["Threshold"] = spikes["Threshold"].round(1)

    base_cols = ["City", "Date", "AQI", "City_Mean_AQI", "Threshold", "AQI_Above_Normal", "AQI_Bucket"]
    poll_cols = [p for p in available_pollutants(df) if p in spikes.columns]
    extra = ["Year", "Season"]
    display_cols = [c for c in base_cols + poll_cols + extra if c in spikes.columns]

    return spikes[display_cols].sort_values("AQI", ascending=False).reset_index(drop=True)


def spike_context(df: pd.DataFrame, spike_dates: pd.Series, city: str, window: int = 7) -> pd.DataFrame:
    """Return AQI data in a ±window-day range around spike dates for a city."""
    cdf = df[df["City"] == city].copy()
    cdf = cdf.sort_values("Date")

    if spike_dates.empty:
        return pd.DataFrame()

    frames = []
    for spike_date in spike_dates:
        window_df = cdf[
            (cdf["Date"] >= spike_date - pd.Timedelta(days=window)) &
            (cdf["Date"] <= spike_date + pd.Timedelta(days=window))
        ].copy()
        window_df["Spike_Date"] = spike_date
        window_df["Days_From_Spike"] = (window_df["Date"] - spike_date).dt.days
        frames.append(window_df)

    if frames:
        return pd.concat(frames, ignore_index=True)
    return pd.DataFrame()


def spike_summary_stats(spikes: pd.DataFrame) -> dict:
    """Return summary statistics about detected spikes."""
    if spikes.empty:
        return {}
    return {
        "total_spikes": len(spikes),
        "cities_affected": spikes["City"].nunique() if "City" in spikes.columns else 0,
        "max_aqi": round(spikes["AQI"].max(), 1),
        "avg_aqi_spike": round(spikes["AQI"].mean(), 1),
        "top_city": spikes.groupby("City")["AQI"].count().idxmax() if "City" in spikes.columns else "N/A",
    }


# ══════════════════════════════════════════════════════════════════════════════
# Automated insights  (merged from utils/insights.py)
# ══════════════════════════════════════════════════════════════════════════════

def generate_insights(df: pd.DataFrame) -> list[dict]:
    """
    Generate a list of insight dicts: {title, value, detail, category}.
    All values are dynamically computed from df. No hardcoded values.
    """
    insights = []

    # 1. Most and least polluted city
    ranking = city_aqi_ranking(df)
    if not ranking.empty:
        top = ranking.iloc[0]
        bottom = ranking.iloc[-1]
        insights.append({
            "title": "Most Polluted City",
            "value": top["City"],
            "detail": f"Avg AQI: {top['Avg AQI']} based on {top['Records']} observations",
            "category": "City",
        })
        insights.append({
            "title": "Least Polluted City",
            "value": bottom["City"],
            "detail": f"Avg AQI: {bottom['Avg AQI']} based on {bottom['Records']} observations",
            "category": "City",
        })

    # 2. Most/cleanest month
    monthly = monthly_overall_trend(df)
    if not monthly.empty:
        worst_month = monthly.loc[monthly["AQI"].idxmax()]
        best_month = monthly.loc[monthly["AQI"].idxmin()]
        insights.append({
            "title": "Most Polluted Month",
            "value": worst_month["MonthName"],
            "detail": f"Average AQI across all cities: {worst_month['AQI']}",
            "category": "Temporal",
        })
        insights.append({
            "title": "Cleanest Month",
            "value": best_month["MonthName"],
            "detail": f"Average AQI across all cities: {best_month['AQI']}",
            "category": "Temporal",
        })

    # 3. Most/cleanest season
    seasonal = seasonal_aqi(df)
    if not seasonal.empty:
        worst_season = seasonal.iloc[0]
        best_season = seasonal.iloc[-1]
        insights.append({
            "title": "Most Polluted Season",
            "value": worst_season["Season"],
            "detail": f"Average AQI: {worst_season['Avg AQI']}",
            "category": "Seasonal",
        })
        insights.append({
            "title": "Cleanest Season",
            "value": best_season["Season"],
            "detail": f"Average AQI: {best_season['Avg AQI']}",
            "category": "Seasonal",
        })

    # 4. Most frequent AQI category
    if "AQI_Bucket" in df.columns:
        most_common = df["AQI_Bucket"].mode()
        if not most_common.empty:
            cat = most_common.iloc[0]
            cnt = df["AQI_Bucket"].value_counts()[cat]
            pct = round(cnt / len(df) * 100, 1)
            insights.append({
                "title": "Most Common AQI Category",
                "value": cat,
                "detail": f"Occurs in {pct}% of all observations ({cnt} records)",
                "category": "AQI",
            })

    # 5. Strongest pollutant correlation
    corr = pollutant_aqi_correlation(df)
    if not corr.empty:
        top_corr = corr.iloc[0]
        insights.append({
            "title": "Strongest AQI Correlator",
            "value": top_corr["Pollutant"],
            "detail": f"Pearson r = {top_corr['Correlation with AQI']} with AQI (correlation ≠ causation)",
            "category": "Pollutant",
        })

    # 6. Dataset size
    insights.append({
        "title": "Dataset Size",
        "value": f"{len(df):,} records",
        "detail": f"{df['City'].nunique()} cities from {df['Year'].min()} to {df['Year'].max()}",
        "category": "Dataset",
    })

    # 7. Overall average AQI
    overall_avg = round(df["AQI"].mean(), 1)
    insights.append({
        "title": "Overall Average AQI",
        "value": str(overall_avg),
        "detail": "Computed across all cities and years in the dataset",
        "category": "AQI",
    })

    return insights


def insights_to_dataframe(insights: list[dict]) -> pd.DataFrame:
    """Convert insights list to a DataFrame suitable for CSV export."""
    return pd.DataFrame(insights)


# ══════════════════════════════════════════════════════════════════════════════
# Section 1 — Major Pollutant Contribution Analysis
# ══════════════════════════════════════════════════════════════════════════════

def pollutant_contribution_analysis(df: pd.DataFrame) -> dict:
    """
    Identify dominant pollutants and their statistical association with AQI.
    Returns a dict with:
      - avg_concentrations : {pollutant: avg_value}
      - pearson_corr       : DataFrame (Pollutant, Pearson_r)
      - spearman_corr      : DataFrame (Pollutant, Spearman_rho)
      - highest_avg_pollutant : name of pollutant with highest average (normalised)
      - strongest_pearson     : name of pollutant with highest |Pearson r|
      - strongest_spearman    : name of pollutant with highest |Spearman rho|
    """
    polls = available_pollutants(df)
    if not polls:
        return {}

    avg_concentrations = {}
    for p in polls:
        val = df[p].mean()
        if not pd.isna(val):
            avg_concentrations[p] = round(float(val), 3)

    pearson_rows = []
    spearman_rows = []
    for p in polls:
        valid = df[["AQI", p]].dropna()
        if len(valid) >= 10:
            pc = valid["AQI"].corr(valid[p], method="pearson")
            sc = valid["AQI"].corr(valid[p], method="spearman")
            pearson_rows.append({"Pollutant": p, "Pearson_r": round(float(pc), 4)})
            spearman_rows.append({"Pollutant": p, "Spearman_rho": round(float(sc), 4)})

    pearson_df = pd.DataFrame(pearson_rows).sort_values("Pearson_r", ascending=False).reset_index(drop=True)
    spearman_df = pd.DataFrame(spearman_rows).sort_values("Spearman_rho", ascending=False).reset_index(drop=True)

    strongest_pearson = pearson_df.iloc[0]["Pollutant"] if not pearson_df.empty else None
    strongest_spearman = spearman_df.iloc[0]["Pollutant"] if not spearman_df.empty else None

    # Highest average concentration (absolute values to compare same scale not possible,
    # so we report raw averages along with the pollutant name)
    highest_avg_pollutant = max(avg_concentrations, key=avg_concentrations.get) if avg_concentrations else None

    return {
        "avg_concentrations": avg_concentrations,
        "pearson_corr": pearson_df,
        "spearman_corr": spearman_df,
        "highest_avg_pollutant": highest_avg_pollutant,
        "strongest_pearson": strongest_pearson,
        "strongest_spearman": strongest_spearman,
        "polls_available": polls,
    }


# ══════════════════════════════════════════════════════════════════════════════
# Section 2 — City-wise Pollution Comparison
# ══════════════════════════════════════════════════════════════════════════════

def city_pollution_comparison(df: pd.DataFrame) -> pd.DataFrame:
    """
    Return a DataFrame comparing top-N most polluted vs least polluted cities.
    Columns: City, Avg_AQI, Median_AQI, Records, plus avg for each pollutant.
    """
    polls = available_pollutants(df)
    agg_dict = {"AQI": ["mean", "median", "count"]}
    for p in polls:
        agg_dict[p] = "mean"

    grouped = df.groupby("City").agg(agg_dict).reset_index()
    grouped.columns = ["City", "Avg_AQI", "Median_AQI", "Records"] + [f"Avg_{p}" for p in polls]
    grouped["Avg_AQI"] = grouped["Avg_AQI"].round(1)
    grouped["Median_AQI"] = grouped["Median_AQI"].round(1)
    for p in polls:
        grouped[f"Avg_{p}"] = grouped[f"Avg_{p}"].round(2)

    grouped = grouped.sort_values("Avg_AQI", ascending=False).reset_index(drop=True)
    return grouped


def city_comparison_detail(df: pd.DataFrame, city_a: str, city_b: str) -> dict:
    """
    Return detailed AQI comparison between two cities.
    """
    comp = city_pollution_comparison(df)
    row_a = comp[comp["City"] == city_a]
    row_b = comp[comp["City"] == city_b]
    if row_a.empty or row_b.empty:
        return {}

    aqi_a = row_a.iloc[0]["Avg_AQI"]
    aqi_b = row_b.iloc[0]["Avg_AQI"]
    diff = round(abs(aqi_a - aqi_b), 1)
    pct_diff = round(abs(aqi_a - aqi_b) / max(aqi_b, aqi_a, 1) * 100, 1)

    return {
        "city_a": city_a,
        "aqi_a": aqi_a,
        "records_a": int(row_a.iloc[0]["Records"]),
        "city_b": city_b,
        "aqi_b": aqi_b,
        "records_b": int(row_b.iloc[0]["Records"]),
        "aqi_diff": diff,
        "pct_diff": pct_diff,
        "higher_city": city_a if aqi_a > aqi_b else city_b,
    }


# ══════════════════════════════════════════════════════════════════════════════
# Section 3 — Future AQI Trend Estimation (statistical projection)
# ══════════════════════════════════════════════════════════════════════════════

def _linear_trend_slope(values: np.ndarray) -> float:
    """Return OLS slope for a numeric series indexed 0..n-1."""
    n = len(values)
    if n < 2:
        return 0.0
    x = np.arange(n, dtype=float)
    xm = x.mean()
    ym = values.mean()
    denom = ((x - xm) ** 2).sum()
    if denom == 0:
        return 0.0
    return float(((x - xm) * (values - ym)).sum() / denom)


def aqi_trend_forecast(df: pd.DataFrame, city: str = None, n_months: int = 6) -> dict:
    """
    Statistical AQI projection using:
      - 3-month moving average
      - Linear OLS trend
      - Historical monthly % change
    Returns:
      historical   : DataFrame[YearMonth, AQI_Avg, MA3]
      forecast     : DataFrame[YearMonth, Forecast_AQI]
      trend_dir    : 'increasing' | 'decreasing' | 'stable'
      slope        : OLS slope per month
      sufficient   : bool — False when < 6 monthly observations exist
    """
    subset = df[df["City"] == city].copy() if city else df.copy()
    subset = subset.dropna(subset=["AQI"])

    if subset.empty:
        return {"sufficient": False}

    monthly = (
        subset.groupby(["Year", "Month"])["AQI"]
        .mean()
        .reset_index()
        .sort_values(["Year", "Month"])
    )
    monthly["AQI"] = monthly["AQI"].round(1)
    monthly["YearMonth"] = (
        monthly["Year"].astype(str) + "-" + monthly["Month"].astype(str).str.zfill(2)
    )

    if len(monthly) < 6:
        return {"sufficient": False, "historical": monthly}

    # 3-month moving average
    monthly["MA3"] = monthly["AQI"].rolling(3, min_periods=1).mean().round(1)

    # OLS slope on the last 12 months (or all if fewer)
    recent = monthly.tail(12)
    slope = _linear_trend_slope(recent["AQI"].values)

    # Historical seasonal % change (same-month-prior-year)
    monthly_avg_by_month = subset.groupby("Month")["AQI"].mean()

    # Build forecast
    last_row = monthly.iloc[-1]
    last_year = int(last_row["Year"])
    last_month = int(last_row["Month"])

    # Seed for projection: last MA3 value
    seed = float(monthly.iloc[-1]["MA3"])
    forecast_rows = []
    for i in range(1, n_months + 1):
        m = (last_month + i - 1) % 12 + 1
        y = last_year + (last_month + i - 1) // 12
        projected = round(seed + slope * i, 1)
        projected = max(0.0, projected)
        forecast_rows.append({"YearMonth": f"{y}-{str(m).zfill(2)}", "Forecast_AQI": projected})

    forecast_df = pd.DataFrame(forecast_rows)

    if abs(slope) < 0.5:
        trend_dir = "stable"
    elif slope > 0:
        trend_dir = "increasing"
    else:
        trend_dir = "decreasing"

    return {
        "sufficient": True,
        "historical": monthly[["YearMonth", "AQI", "MA3"]],
        "forecast": forecast_df,
        "trend_dir": trend_dir,
        "slope": round(slope, 3),
        "n_historical": len(monthly),
    }


# ══════════════════════════════════════════════════════════════════════════════
# Section 4 — What-If Pollution Reduction Analysis
# ══════════════════════════════════════════════════════════════════════════════

# Indian AQI sub-index breakpoints (CPCB standard)
# bp_lo, bp_hi, I_lo, I_hi per pollutant
_AQI_BREAKPOINTS = {
    "PM2.5": [
        (0.0, 30.0, 0, 50),
        (30.0, 60.0, 51, 100),
        (60.0, 90.0, 101, 200),
        (90.0, 120.0, 201, 300),
        (120.0, 250.0, 301, 400),
        (250.0, 500.0, 401, 500),
    ],
    "PM10": [
        (0, 50, 0, 50),
        (50, 100, 51, 100),
        (100, 250, 101, 200),
        (250, 350, 201, 300),
        (350, 430, 301, 400),
        (430, 600, 401, 500),
    ],
    "NO2": [
        (0, 40, 0, 50),
        (40, 80, 51, 100),
        (80, 180, 101, 200),
        (180, 280, 201, 300),
        (280, 400, 301, 400),
        (400, 800, 401, 500),
    ],
    "SO2": [
        (0, 40, 0, 50),
        (40, 80, 51, 100),
        (80, 380, 101, 200),
        (380, 800, 201, 300),
        (800, 1600, 301, 400),
        (1600, 2000, 401, 500),
    ],
    "CO": [
        (0, 1.0, 0, 50),
        (1.0, 2.0, 51, 100),
        (2.0, 10.0, 101, 200),
        (10.0, 17.0, 201, 300),
        (17.0, 34.0, 301, 400),
        (34.0, 50.0, 401, 500),
    ],
    "O3": [
        (0, 50, 0, 50),
        (50, 100, 51, 100),
        (100, 168, 101, 200),
        (168, 208, 201, 300),
        (208, 748, 301, 400),
        (748, 1000, 401, 500),
    ],
    "NH3": [
        (0, 200, 0, 50),
        (200, 400, 51, 100),
        (400, 800, 101, 200),
        (800, 1200, 201, 300),
        (1200, 1800, 301, 400),
        (1800, 2400, 401, 500),
    ],
}


def _sub_index(pollutant: str, concentration: float) -> float | None:
    """Calculate Indian AQI sub-index for a given pollutant and concentration."""
    bps = _AQI_BREAKPOINTS.get(pollutant)
    if bps is None or pd.isna(concentration) or concentration < 0:
        return None
    for bp_lo, bp_hi, I_lo, I_hi in bps:
        if bp_lo <= concentration <= bp_hi:
            return round(
                (I_hi - I_lo) / (bp_hi - bp_lo) * (concentration - bp_lo) + I_lo, 1
            )
    # Above highest breakpoint
    return 500.0


def whatif_reduction_analysis(df: pd.DataFrame, reductions: list = None) -> dict:
    """
    Compute what-if AQI scenarios when major pollutants are reduced by given %.
    Uses average concentrations across the dataset.
    Returns:
      current_conc     : {pollutant: avg_concentration}
      current_subindex : {pollutant: sub_index}
      current_aqi_calc : estimated AQI from sub-indices (max of available)
      scenarios        : {reduction_pct: {pollutant: {reduced_conc, reduced_subindex}, aqi_estimate}}
      aqi_calculable   : bool
      dominant_pollutant : pollutant with highest sub-index
    """
    if reductions is None:
        reductions = [10, 20, 30]

    polls = available_pollutants(df)
    aqi_polls = [p for p in polls if p in _AQI_BREAKPOINTS]

    current_conc = {}
    for p in polls:
        avg = df[p].mean()
        if not pd.isna(avg):
            current_conc[p] = round(float(avg), 3)

    current_subindex = {}
    for p in aqi_polls:
        if p in current_conc:
            si = _sub_index(p, current_conc[p])
            if si is not None:
                current_subindex[p] = si

    aqi_calculable = len(current_subindex) >= 1
    current_aqi_calc = round(max(current_subindex.values()), 1) if aqi_calculable else None
    dominant_pollutant = (
        max(current_subindex, key=current_subindex.get) if current_subindex else None
    )

    scenarios = {}
    for pct in reductions:
        factor = 1.0 - pct / 100.0
        reduced_subindices = {}
        poll_detail = {}
        for p in polls:
            if p not in current_conc:
                continue
            rc = round(current_conc[p] * factor, 3)
            poll_detail[p] = {"reduced_conc": rc}
            if p in _AQI_BREAKPOINTS:
                si = _sub_index(p, rc)
                if si is not None:
                    reduced_subindices[p] = si
                    poll_detail[p]["reduced_subindex"] = si

        est_aqi = round(max(reduced_subindices.values()), 1) if reduced_subindices else None
        scenarios[pct] = {"poll_detail": poll_detail, "aqi_estimate": est_aqi}

    return {
        "current_conc": current_conc,
        "current_subindex": current_subindex,
        "current_aqi_calc": current_aqi_calc,
        "scenarios": scenarios,
        "aqi_calculable": aqi_calculable,
        "dominant_pollutant": dominant_pollutant,
        "aqi_polls": aqi_polls,
    }


# ══════════════════════════════════════════════════════════════════════════════
# Section 5 — Actionable Recommendations
# ══════════════════════════════════════════════════════════════════════════════

_RECOMMENDATIONS = {
    "PM2.5": {
        "actions": [
            "Enforce strict construction-site dust suppression and water-spraying requirements.",
            "Implement regular road sweeping and water-sprinkling on major roads.",
            "Strengthen industrial emission controls and monitor stack emissions.",
            "Promote use of cleaner cooking fuels in residential areas.",
            "Restrict open burning of agricultural residue and municipal waste.",
        ],
        "reason": "PM2.5 consists of fine particles that penetrate deep into lungs. Major sources include industrial combustion, vehicle exhaust, construction dust, and biomass burning.",
    },
    "PM10": {
        "actions": [
            "Control dust from construction sites with temporary covers and barriers.",
            "Increase green cover and tree plantations along roadsides.",
            "Mechanically sweep roads to reduce re-suspension of coarse dust.",
            "Regulate mining activities and quarrying operations near cities.",
            "Enforce vehicle fitness standards to reduce exhaust particulates.",
        ],
        "reason": "PM10 includes coarser particles from road dust, construction, and industrial operations. Effective dust management reduces PM10 significantly.",
    },
    "NO2": {
        "actions": [
            "Promote public transport and reduce private vehicle dependence.",
            "Implement odd-even vehicle restrictions during high-pollution periods.",
            "Encourage adoption of electric vehicles and CNG-based transport.",
            "Mandate Euro VI / BS-VI emission norms for all commercial vehicles.",
            "Optimise traffic signal timing to reduce vehicle idling.",
        ],
        "reason": "NO2 is primarily emitted by vehicle engines and industrial combustion. Reducing vehicle density and promoting cleaner fuels directly lowers NO2.",
    },
    "SO2": {
        "actions": [
            "Switch industries to low-sulphur fuels or natural gas.",
            "Install flue-gas desulphurisation (FGD) units in power plants and smelters.",
            "Enforce emission limits for thermal power stations.",
            "Replace coal-based boilers in small industries with cleaner alternatives.",
        ],
        "reason": "SO2 is mainly released by burning coal and oil in power generation and industry. Cleaner fuels and scrubbers are the most effective controls.",
    },
    "CO": {
        "actions": [
            "Enforce regular vehicle emission checks and PUC certification.",
            "Promote engine maintenance awareness campaigns for older vehicles.",
            "Improve combustion efficiency in industrial furnaces and boilers.",
            "Phase out old, inefficient two-wheelers and three-wheelers.",
        ],
        "reason": "CO is produced by incomplete combustion in vehicle engines and industrial processes. Improving combustion quality reduces CO at the source.",
    },
    "O3": {
        "actions": [
            "Reduce NOx and VOC precursor emissions since O3 is a secondary pollutant.",
            "Control solvent-based industries and petro-chemical emissions.",
            "Limit vehicle traffic during peak afternoon hours when O3 peaks.",
            "Plant trees and increase urban green cover to absorb O3.",
        ],
        "reason": "Ground-level ozone forms from photochemical reactions involving NOx and VOCs. Targeting precursor emissions is the most effective strategy.",
    },
    "NH3": {
        "actions": [
            "Regulate the use of nitrogen-based fertilisers in nearby agricultural areas.",
            "Cover open dumpsites and improve waste management practices.",
            "Treat animal husbandry and dairy effluents before release.",
        ],
        "reason": "NH3 originates mainly from agricultural activities, livestock, and waste decomposition. Source management reduces ammonia emissions effectively.",
    },
    "NOx": {
        "actions": [
            "Enforce BS-VI / Euro VI vehicle emission standards.",
            "Install selective catalytic reduction (SCR) systems in power plants.",
            "Promote low-NOx burners in industrial combustion systems.",
            "Reduce peak-hour traffic congestion through urban planning.",
        ],
        "reason": "NOx contributes to NO2 pollution and O3 formation. Vehicle exhaust and power generation are the dominant sources.",
    },
}

_DEFAULT_RECOMMENDATIONS = {
    "actions": [
        "Conduct source apportionment studies to identify local pollution contributors.",
        "Establish a real-time air quality monitoring network.",
        "Implement green buffer zones around industrial areas.",
        "Develop emergency pollution response protocols for severe AQI events.",
    ],
    "reason": "Without a clearly dominant pollutant, a comprehensive multi-source approach is recommended.",
}


def generate_recommendations(dominant_pollutant: str, df: pd.DataFrame) -> dict:
    """
    Return targeted recommendations based on the dominant pollutant.
    """
    rec = _RECOMMENDATIONS.get(dominant_pollutant, _DEFAULT_RECOMMENDATIONS)
    avg_aqi = round(df["AQI"].mean(), 1) if "AQI" in df.columns else None
    polls = available_pollutants(df)
    avg_conc = {}
    for p in polls:
        v = df[p].mean()
        if not pd.isna(v):
            avg_conc[p] = round(float(v), 3)

    return {
        "dominant_pollutant": dominant_pollutant,
        "actions": rec["actions"],
        "reason": rec["reason"],
        "avg_aqi": avg_aqi,
        "avg_concentrations": avg_conc,
    }


# ══════════════════════════════════════════════════════════════════════════════
# Section 6 — Final Intelligence Summary
# ══════════════════════════════════════════════════════════════════════════════

def generate_intelligence_summary(df: pd.DataFrame) -> dict:
    """
    Auto-generate a final intelligence summary from the full dataset.
    All values computed dynamically — no hardcoded statistics.
    """
    result = {}

    # Most / least polluted city
    ranking = city_aqi_ranking(df)
    if not ranking.empty:
        result["most_polluted_city"] = ranking.iloc[0]["City"]
        result["most_polluted_city_aqi"] = ranking.iloc[0]["Avg AQI"]
        result["least_polluted_city"] = ranking.iloc[-1]["City"]
        result["least_polluted_city_aqi"] = ranking.iloc[-1]["Avg AQI"]

    # Most / cleanest month
    monthly = monthly_overall_trend(df)
    if not monthly.empty:
        result["most_polluted_month"] = monthly.loc[monthly["AQI"].idxmax(), "MonthName"]
        result["most_polluted_month_aqi"] = monthly.loc[monthly["AQI"].idxmax(), "AQI"]
        result["cleanest_month"] = monthly.loc[monthly["AQI"].idxmin(), "MonthName"]
        result["cleanest_month_aqi"] = monthly.loc[monthly["AQI"].idxmin(), "AQI"]

    # Dominant pollutant (by Pearson correlation)
    corr = pollutant_aqi_correlation(df)
    if not corr.empty:
        result["strongest_correlator"] = corr.iloc[0]["Pollutant"]
        result["strongest_corr_value"] = corr.iloc[0]["Correlation with AQI"]

    # Dominant pollutant by sub-index
    wi = whatif_reduction_analysis(df)
    if wi.get("dominant_pollutant"):
        result["dominant_subindex_pollutant"] = wi["dominant_pollutant"]
        result["dominant_subindex_value"] = wi["current_subindex"].get(wi["dominant_pollutant"])

    # Cities requiring attention (AQI > 200)
    if not ranking.empty:
        needs_attention = ranking[ranking["Avg AQI"] > 200]["City"].tolist()
        result["cities_requiring_attention"] = needs_attention if needs_attention else []

    # Future trend (all cities)
    forecast_all = aqi_trend_forecast(df, city=None, n_months=3)
    result["future_trend_dir"] = forecast_all.get("trend_dir", "insufficient data")
    result["future_trend_slope"] = forecast_all.get("slope", 0)
    if forecast_all.get("sufficient") and not forecast_all["forecast"].empty:
        result["next_3m_forecast"] = forecast_all["forecast"]["Forecast_AQI"].tolist()
        result["next_3m_months"] = forecast_all["forecast"]["YearMonth"].tolist()

    # Recommended strategy
    dominant = result.get("dominant_subindex_pollutant") or result.get("strongest_correlator")
    if dominant:
        rec = _RECOMMENDATIONS.get(dominant, _DEFAULT_RECOMMENDATIONS)
        result["recommended_actions"] = rec["actions"][:3]
        result["recommendation_reason"] = rec["reason"]

    result["total_records"] = len(df)
    result["total_cities"] = df["City"].nunique()
    result["date_range"] = (
        f"{df['Date'].min().strftime('%Y-%m-%d')} to {df['Date'].max().strftime('%Y-%m-%d')}"
        if "Date" in df.columns and not df["Date"].isna().all()
        else "N/A"
    )
    result["overall_avg_aqi"] = round(df["AQI"].mean(), 1) if "AQI" in df.columns else None

    return result
