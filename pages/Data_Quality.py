"""
Data Quality — BREATHE_WISE – AI-Powered Air Quality Analysis and Pollution Intelligence Platform
Dataset health, missing values, and coverage analysis.
"""
import streamlit as st
import pandas as pd
import plotly.express as px
from utils.data_loader import get_session_data, OPTIONAL_POLLUTANTS, REQUIRED_COLUMNS
from utils.data_cleaning import (
    missing_value_report, pollutant_completeness, dataset_dimensions, date_coverage, city_coverage
)

st.set_page_config(page_title="Data Quality | BREATHE_WISE – AI-Powered Air Quality Analysis and Pollution Intelligence Platform", layout="wide")

st.markdown("""
<style>
[data-testid="stSidebar"] { background-color: #0f2240; }
[data-testid="stSidebar"] * { color: #e8edf5 !important; }
.kpi-card { background:#f7f9fc; border-left:4px solid #2ecc71; border-radius:8px; padding:16px 20px; margin-bottom:12px; }
.kpi-value { font-size:2rem; font-weight:700; color:#2ecc71; }
.kpi-label { font-size:0.85rem; color:#57606a; text-transform:uppercase; letter-spacing:.05em; }
.section-header { font-size:1.1rem; font-weight:600; color:#0f2240; border-bottom:2px solid #2ecc71; padding-bottom:6px; margin-bottom:16px; }
.warning-box { background:#fff8f0; border-left:4px solid #f39c12; border-radius:8px; padding:12px 16px; margin-bottom:12px; font-size:0.88rem; }
.limitation-box { background:#fef2f2; border-left:4px solid #e74c3c; border-radius:8px; padding:12px 16px; margin-bottom:8px; font-size:0.88rem; }
</style>
""", unsafe_allow_html=True)

st.markdown("# 🔬 Data Quality")
st.markdown("Comprehensive dataset health check: dimensions, missing values, coverage and limitations. — *BREATHE_WISE Intelligent Data Processing*")

df = get_session_data()
if df is None:
    st.warning("⚠️ No dataset loaded. Please upload a CSV file from the Home page.")
    st.stop()

# ── Dataset Dimensions ────────────────────────────────────────────────────────
st.markdown('<div class="section-header">📐 Dataset Dimensions</div>', unsafe_allow_html=True)
dims = dataset_dimensions(df)
date_cov = date_coverage(df)
city_cov = city_coverage(df)

c1, c2, c3, c4 = st.columns(4)
with c1:
    st.markdown(f'<div class="kpi-card"><div class="kpi-label">Total Rows</div><div class="kpi-value">{dims["rows"]:,}</div></div>', unsafe_allow_html=True)
with c2:
    st.markdown(f'<div class="kpi-card"><div class="kpi-label">Columns</div><div class="kpi-value">{dims["columns"]}</div></div>', unsafe_allow_html=True)
with c3:
    st.markdown(f'<div class="kpi-card"><div class="kpi-label">Cities</div><div class="kpi-value">{city_cov.get("total_cities", "N/A")}</div></div>', unsafe_allow_html=True)
with c4:
    total_days = date_cov.get("total_days", "N/A")
    st.markdown(f'<div class="kpi-card"><div class="kpi-label">Days Covered</div><div class="kpi-value">{total_days}</div></div>', unsafe_allow_html=True)

col_info1, col_info2 = st.columns(2)
with col_info1:
    if date_cov:
        st.info(f"📅 **Date Range:** {date_cov.get('start', 'N/A')} → {date_cov.get('end', 'N/A')}")
        years = date_cov.get("years_covered", [])
        st.markdown(f"**Years in Dataset:** {', '.join(str(y) for y in years)}")
with col_info2:
    if city_cov:
        st.info(f"🏙️ **Cities in Dataset ({city_cov.get('total_cities', 0)}):** {', '.join(city_cov.get('cities', []))}")

# ── Available Columns ─────────────────────────────────────────────────────────
st.markdown('<div class="section-header">📋 Available Columns</div>', unsafe_allow_html=True)
all_expected = REQUIRED_COLUMNS + OPTIONAL_POLLUTANTS + ["AQI_Bucket", "Year", "Month", "Season"]
col_status = []
for col in all_expected:
    col_status.append({
        "Column": col,
        "Present": "✅ Yes" if col in df.columns else "❌ No",
        "Required": "Required" if col in REQUIRED_COLUMNS else "Optional/Derived",
    })
st.dataframe(pd.DataFrame(col_status), use_container_width=True, height=380)

# ── Missing Value Report ──────────────────────────────────────────────────────
st.markdown('<div class="section-header">🔍 Missing Value Analysis</div>', unsafe_allow_html=True)
mv_report = missing_value_report(df)

col_mv1, col_mv2 = st.columns([2, 1])
with col_mv1:
    st.dataframe(mv_report, use_container_width=True, height=400)
with col_mv2:
    significant_missing = mv_report[mv_report["Missing %"] > 0].sort_values("Missing %", ascending=False)
    if not significant_missing.empty:
        fig_mv = px.bar(
            significant_missing.head(15), x="Missing %", y="Column",
            orientation="h",
            title="Missing Data % by Column",
            color="Missing %", color_continuous_scale="Reds",
        )
        fig_mv.update_layout(height=400, yaxis=dict(autorange="reversed"))
        st.plotly_chart(fig_mv, use_container_width=True)
    else:
        st.success("✅ No missing values detected!")

# ── Pollutant Completeness ────────────────────────────────────────────────────
st.markdown('<div class="section-header">🧪 Pollutant Measurement Completeness</div>', unsafe_allow_html=True)
poll_complete = pollutant_completeness(df)
if not poll_complete.empty:
    col_pc1, col_pc2 = st.columns([1, 1])
    with col_pc1:
        st.dataframe(poll_complete, use_container_width=True)
    with col_pc2:
        present_polls = poll_complete[poll_complete["Available"] == "Yes"].copy()
        present_polls["Completeness %"] = pd.to_numeric(present_polls["Completeness %"], errors="coerce")
        if not present_polls.empty:
            fig_pc = px.bar(
                present_polls, x="Completeness %", y="Pollutant",
                orientation="h",
                title="Pollutant Data Completeness",
                color="Completeness %", color_continuous_scale="Greens",
            )
            fig_pc.update_layout(height=360, yaxis=dict(autorange="reversed"))
            st.plotly_chart(fig_pc, use_container_width=True)

# ── Records per City ──────────────────────────────────────────────────────────
st.markdown('<div class="section-header">📊 Records per City</div>', unsafe_allow_html=True)
city_counts = df["City"].value_counts().reset_index()
city_counts.columns = ["City", "Records"]

col_cc1, col_cc2 = st.columns([1, 1])
with col_cc1:
    fig_cc = px.bar(
        city_counts.head(20), x="Records", y="City",
        orientation="h", title="Records per City (Top 20)",
        color="Records", color_continuous_scale="Blues",
    )
    fig_cc.update_layout(height=440, yaxis=dict(autorange="reversed"))
    st.plotly_chart(fig_cc, use_container_width=True)
with col_cc2:
    st.dataframe(city_counts, use_container_width=True, height=440)

# ── Limitations ───────────────────────────────────────────────────────────────
st.markdown('<div class="section-header">⚠️ Dataset Limitations</div>', unsafe_allow_html=True)
limitations = [
    "Missing pollutant measurements are excluded from averages, not replaced with zero — this may affect comparability across cities with different measurement densities.",
    "The dataset may have uneven time coverage across cities. Some cities may have more historical records than others.",
    "AQI values are taken as-is from the source. Measurement errors or station malfunctions in the original data are not corrected.",
    "Seasonal and monthly trends are based on available data only — cities with sparse data in certain months may skew patterns.",
    "The AQI_Bucket column, if absent, is derived using CPCB standard thresholds. Verify if your source uses different breakpoints.",
    "Anomaly detection uses per-city statistics and may miss spikes in cities with highly variable AQI history.",
    "This application does not perform real-time data collection or API-based data retrieval.",
]
for lim in limitations:
    st.markdown(f'<div class="limitation-box">⚠️ {lim}</div>', unsafe_allow_html=True)

# ── Download Quality Report ───────────────────────────────────────────────────
st.markdown("---")
quality_report = mv_report.merge(
    poll_complete[["Pollutant", "Available", "Completeness %"]].rename(columns={"Pollutant": "Column"}),
    on="Column", how="left"
)
st.download_button(
    "⬇️ Download Data Quality Report (CSV)",
    data=mv_report.to_csv(index=False).encode("utf-8"),
    file_name="airvision_data_quality.csv",
    mime="text/csv",
)
