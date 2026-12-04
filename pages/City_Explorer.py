"""
City Explorer — BREATHE_WISE – AI-Powered Air Quality Analysis and Pollution Intelligence Platform
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from utils.data_loader import get_session_data, available_pollutants
from utils.analytics import (
    city_pollutant_profile, city_aqi_trend, city_monthly_pattern, aqi_category_distribution
)

st.set_page_config(page_title="City Explorer | BREATHE_WISE – AI-Powered Air Quality Analysis and Pollution Intelligence Platform", layout="wide")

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

st.markdown("# 🏙️ City Explorer")
st.markdown("Deep-dive into individual city air quality profiles and compare multiple cities. — *BREATHE_WISE AI-Powered Insights*")

df = get_session_data()
if df is None:
    st.warning("⚠️ No dataset loaded. Please upload a CSV file from the Home page.")
    st.stop()

cities = sorted(df["City"].dropna().unique().tolist())
polls = available_pollutants(df)

# ── City Selection ────────────────────────────────────────────────────────────
st.markdown('<div class="section-header">🔍 Select Cities</div>', unsafe_allow_html=True)
col_s1, col_s2 = st.columns([1, 2])
with col_s1:
    primary_city = st.selectbox("Primary City", options=cities, index=0)
with col_s2:
    compare_cities = st.multiselect(
        "Compare with (optional)", options=[c for c in cities if c != primary_city], default=[]
    )

all_selected = [primary_city] + compare_cities

# ── Primary City Profile ──────────────────────────────────────────────────────
st.markdown(f'<div class="section-header">📋 {primary_city} — Pollution Profile</div>', unsafe_allow_html=True)
profile = city_pollutant_profile(df, primary_city)

kpi_cols = st.columns(min(len(profile), 6))
for i, (key, val) in enumerate(profile.items()):
    if i >= 6:
        break
    with kpi_cols[i]:
        display_val = str(val) if val is not None else "N/A"
        st.markdown(
            f'<div class="kpi-card"><div class="kpi-label">{key}</div>'
            f'<div class="kpi-value">{display_val}</div></div>',
            unsafe_allow_html=True
        )

# ── Historical AQI Trend ──────────────────────────────────────────────────────
st.markdown('<div class="section-header">📈 Historical AQI Trend</div>', unsafe_allow_html=True)
trend_df = city_aqi_trend(df, primary_city)
if not trend_df.empty:
    fig_trend = px.line(
        trend_df, x="YearMonth", y="AQI",
        title=f"{primary_city} — Monthly Average AQI Over Time",
        labels={"YearMonth": "Year-Month", "AQI": "Average AQI"},
    )
    fig_trend.update_traces(line_color="#1a73e8")
    fig_trend.update_layout(height=360, xaxis_tickangle=-45)
    st.plotly_chart(fig_trend, use_container_width=True)

# ── Monthly Pattern ───────────────────────────────────────────────────────────
st.markdown('<div class="section-header">📅 Monthly Pollution Pattern</div>', unsafe_allow_html=True)
col_m1, col_m2 = st.columns(2)
with col_m1:
    pattern_df = city_monthly_pattern(df, primary_city)
    if not pattern_df.empty:
        fig_monthly = px.bar(
            pattern_df, x="MonthName", y="AQI",
            title=f"{primary_city} — Average AQI by Month",
            color="AQI", color_continuous_scale="RdYlGn_r",
        )
        fig_monthly.update_layout(height=360, showlegend=False)
        st.plotly_chart(fig_monthly, use_container_width=True)

with col_m2:
    dist_df = aqi_category_distribution(df, primary_city)
    if not dist_df.empty:
        CATEGORY_COLORS = {
            "Good": "#2ecc71", "Satisfactory": "#a8d5a2", "Moderate": "#f39c12",
            "Poor": "#e67e22", "Very Poor": "#e74c3c", "Severe": "#8e1a1a", "Unknown": "#bdc3c7"
        }
        fig_dist = px.pie(
            dist_df, values="Count", names="Category",
            title=f"{primary_city} — AQI Category Distribution",
            color="Category", color_discrete_map=CATEGORY_COLORS,
        )
        fig_dist.update_layout(height=360)
        st.plotly_chart(fig_dist, use_container_width=True)

# ── Pollutant Averages Bar ────────────────────────────────────────────────────
if polls:
    st.markdown('<div class="section-header">🧪 Average Pollutant Levels</div>', unsafe_allow_html=True)
    city_data = df[df["City"] == primary_city][polls].mean().dropna().reset_index()
    city_data.columns = ["Pollutant", "Average Value"]
    if not city_data.empty:
        fig_poll = px.bar(
            city_data, x="Pollutant", y="Average Value",
            title=f"{primary_city} — Average Pollutant Concentrations",
            color="Average Value", color_continuous_scale="Blues",
        )
        fig_poll.update_layout(height=360)
        st.plotly_chart(fig_poll, use_container_width=True)

# ── City Comparison ───────────────────────────────────────────────────────────
if compare_cities:
    st.markdown('<div class="section-header">⚖️ City Comparison</div>', unsafe_allow_html=True)

    comp_frames = []
    for city in all_selected:
        cp = city_monthly_pattern(df, city)
        cp["City"] = city
        comp_frames.append(cp)
    comp_df = pd.concat(comp_frames, ignore_index=True)

    fig_comp = px.line(
        comp_df, x="MonthName", y="AQI", color="City",
        markers=True,
        title="Monthly AQI Comparison — Selected Cities",
        labels={"MonthName": "Month", "AQI": "Average AQI"},
    )
    fig_comp.update_layout(height=400)
    st.plotly_chart(fig_comp, use_container_width=True)

    comp_avg = []
    for city in all_selected:
        avg = round(df[df["City"] == city]["AQI"].mean(), 1)
        comp_avg.append({"City": city, "Avg AQI": avg})
    comp_avg_df = pd.DataFrame(comp_avg).sort_values("Avg AQI", ascending=False)

    fig_avg_comp = px.bar(
        comp_avg_df, x="City", y="Avg AQI",
        title="Average AQI Comparison",
        color="Avg AQI", color_continuous_scale="RdYlGn_r",
    )
    fig_avg_comp.update_layout(height=360)
    st.plotly_chart(fig_avg_comp, use_container_width=True)

    if polls:
        st.markdown("**Pollutant Average Comparison Table**")
        rows = []
        for city in all_selected:
            row = {"City": city}
            for p in polls:
                val = df[df["City"] == city][p].mean()
                row[p] = round(val, 2) if not pd.isna(val) else None
            rows.append(row)
        st.dataframe(pd.DataFrame(rows).set_index("City"), use_container_width=True)
