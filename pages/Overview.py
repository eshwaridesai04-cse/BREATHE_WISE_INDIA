"""
Overview Dashboard — BREATHE_WISE – AI-Powered Air Quality Analysis and Pollution Intelligence Platform
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from utils.data_loader import get_session_data
from utils.analytics import (
    city_aqi_ranking, aqi_category_distribution, monthly_overall_trend, yearly_overall_trend
)

st.set_page_config(page_title="Overview Dashboard | BREATHE_WISE – AI-Powered Air Quality Analysis and Pollution Intelligence Platform", layout="wide")

st.markdown("""
<style>
[data-testid="stSidebar"] { background-color: #0f2240; }
[data-testid="stSidebar"] * { color: #e8edf5 !important; }
.kpi-card { background:#f7f9fc; border-left:4px solid #1a73e8; border-radius:8px; padding:16px 20px; margin-bottom:12px; }
.kpi-value { font-size:2rem; font-weight:700; color:#1a73e8; }
.kpi-label { font-size:0.85rem; color:#57606a; text-transform:uppercase; letter-spacing:.05em; }
.section-header { font-size:1.1rem; font-weight:600; color:#0f2240; border-bottom:2px solid #1a73e8; padding-bottom:6px; margin-bottom:16px; }
</style>
""", unsafe_allow_html=True)

st.markdown("# 📊 Overview Dashboard")
st.markdown("High-level air quality summary across all cities and time periods. — *BREATHE_WISE Data-Driven Environmental Intelligence*")

df = get_session_data()
if df is None:
    st.warning("⚠️ No dataset loaded. Please upload a CSV file from the Home page.")
    st.stop()

# ── Filters ───────────────────────────────────────────────────────────────────
st.markdown('<div class="section-header">🔧 Filters</div>', unsafe_allow_html=True)
col_f1, col_f2 = st.columns(2)
years = sorted(df["Year"].dropna().unique().astype(int).tolist())
cities = sorted(df["City"].dropna().unique().tolist())

with col_f1:
    sel_years = st.multiselect("Filter by Year", options=years, default=years, key="ov_years")
with col_f2:
    sel_cities = st.multiselect("Filter by City", options=cities, default=cities, key="ov_cities")

filtered = df.copy()
if sel_years:
    filtered = filtered[filtered["Year"].isin(sel_years)]
if sel_cities:
    filtered = filtered[filtered["City"].isin(sel_cities)]

if filtered.empty:
    st.error("No data matches the selected filters.")
    st.stop()

# ── KPI Row ───────────────────────────────────────────────────────────────────
st.markdown('<div class="section-header">🏷️ Key Metrics</div>', unsafe_allow_html=True)
avg_aqi = round(filtered["AQI"].mean(), 1)
total_obs = len(filtered)
total_cities = filtered["City"].nunique()
ranking = city_aqi_ranking(filtered)
worst_city = ranking.iloc[0]["City"] if not ranking.empty else "N/A"
worst_aqi = ranking.iloc[0]["Avg AQI"] if not ranking.empty else "N/A"

c1, c2, c3, c4 = st.columns(4)
with c1:
    st.markdown(f'<div class="kpi-card"><div class="kpi-label">Average AQI</div><div class="kpi-value">{avg_aqi}</div></div>', unsafe_allow_html=True)
with c2:
    st.markdown(f'<div class="kpi-card"><div class="kpi-label">Total Observations</div><div class="kpi-value">{total_obs:,}</div></div>', unsafe_allow_html=True)
with c3:
    st.markdown(f'<div class="kpi-card"><div class="kpi-label">Cities Analysed</div><div class="kpi-value">{total_cities}</div></div>', unsafe_allow_html=True)
with c4:
    st.markdown(f'<div class="kpi-card"><div class="kpi-label">Highest AQI City</div><div class="kpi-value" style="font-size:1.3rem">{worst_city}</div><div class="kpi-label">Avg {worst_aqi}</div></div>', unsafe_allow_html=True)

# ── City Ranking ──────────────────────────────────────────────────────────────
st.markdown('<div class="section-header">🏙️ City-wise Average AQI Ranking</div>', unsafe_allow_html=True)
col_r1, col_r2 = st.columns([2, 1])

with col_r1:
    fig_rank = px.bar(
        ranking.head(20), x="Avg AQI", y="City",
        orientation="h", color="Avg AQI",
        color_continuous_scale="RdYlGn_r",
        title="Top 20 Cities by Average AQI",
        labels={"Avg AQI": "Average AQI", "City": ""},
    )
    fig_rank.update_layout(height=500, margin=dict(l=0, r=10, t=40, b=20), yaxis=dict(autorange="reversed"))
    st.plotly_chart(fig_rank, use_container_width=True)

with col_r2:
    st.dataframe(ranking[["City", "Avg AQI", "Records"]].head(15), use_container_width=True, height=480)

# ── AQI Category Distribution ─────────────────────────────────────────────────
st.markdown('<div class="section-header">🎯 AQI Category Distribution</div>', unsafe_allow_html=True)
col_d1, col_d2 = st.columns(2)

CATEGORY_COLORS = {
    "Good": "#2ecc71", "Satisfactory": "#a8d5a2", "Moderate": "#f39c12",
    "Poor": "#e67e22", "Very Poor": "#e74c3c", "Severe": "#8e1a1a", "Unknown": "#bdc3c7"
}

dist = aqi_category_distribution(filtered)

with col_d1:
    if not dist.empty:
        fig_pie = px.pie(
            dist, values="Count", names="Category",
            title="AQI Category Share",
            color="Category", color_discrete_map=CATEGORY_COLORS,
        )
        fig_pie.update_layout(height=380)
        st.plotly_chart(fig_pie, use_container_width=True)

with col_d2:
    if not dist.empty:
        fig_bar_cat = px.bar(
            dist, x="Category", y="Count",
            title="AQI Category Count",
            color="Category", color_discrete_map=CATEGORY_COLORS,
        )
        fig_bar_cat.update_layout(height=380, showlegend=False)
        st.plotly_chart(fig_bar_cat, use_container_width=True)

# ── Monthly Pollution Trend ───────────────────────────────────────────────────
st.markdown('<div class="section-header">📅 Monthly Average AQI Trend</div>', unsafe_allow_html=True)
monthly = monthly_overall_trend(filtered)
if not monthly.empty:
    fig_monthly = px.line(
        monthly, x="MonthName", y="AQI",
        markers=True, title="Monthly Average AQI (All Years & Selected Cities)",
        labels={"MonthName": "Month", "AQI": "Average AQI"},
    )
    fig_monthly.update_traces(line_color="#1a73e8", marker_color="#e74c3c")
    fig_monthly.update_layout(height=360)
    st.plotly_chart(fig_monthly, use_container_width=True)

# ── Yearly Trend ──────────────────────────────────────────────────────────────
st.markdown('<div class="section-header">📈 Yearly Average AQI Trend</div>', unsafe_allow_html=True)
yearly = yearly_overall_trend(filtered)
if not yearly.empty:
    fig_yearly = px.line(
        yearly, x="Year", y="AQI",
        markers=True, title="Yearly Average AQI Trend",
        labels={"Year": "Year", "AQI": "Average AQI"},
    )
    fig_yearly.update_traces(line_color="#7c5cd8", marker_color="#e74c3c")
    fig_yearly.update_layout(height=320)
    st.plotly_chart(fig_yearly, use_container_width=True)
