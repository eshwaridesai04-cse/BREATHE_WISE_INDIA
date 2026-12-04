"""
Pollution Detective — BREATHE_WISE – AI-Powered Air Quality Analysis and Pollution Intelligence Platform
Signature feature: Statistical anomaly detection without ML.
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from utils.data_loader import get_session_data, available_pollutants
from utils.analytics import detect_spikes, spike_summary_stats, spike_context

st.set_page_config(page_title="Pollution Detective | BREATHE_WISE – AI-Powered Air Quality Analysis and Pollution Intelligence Platform", layout="wide")

st.markdown("""
<style>
[data-testid="stSidebar"] { background-color: #0f2240; }
[data-testid="stSidebar"] * { color: #e8edf5 !important; }
.kpi-card { background:#f7f9fc; border-left:4px solid #e74c3c; border-radius:8px; padding:16px 20px; margin-bottom:12px; }
.kpi-value { font-size:2rem; font-weight:700; color:#e74c3c; }
.kpi-label { font-size:0.85rem; color:#57606a; text-transform:uppercase; letter-spacing:.05em; }
.section-header { font-size:1.1rem; font-weight:600; color:#0f2240; border-bottom:2px solid #e74c3c; padding-bottom:6px; margin-bottom:16px; }
.methodology-box { background:#fff8f0; border-left:4px solid #f39c12; border-radius:8px; padding:14px 18px; margin-bottom:16px; font-size:0.88rem; }
</style>
""", unsafe_allow_html=True)

st.markdown("# 🔍 Pollution Detective")
st.markdown("Detect unusual pollution spikes using statistical anomaly detection — *BREATHE_WISE Smart Pollution Intelligence*, no machine learning required.")

df = get_session_data()
if df is None:
    st.warning("⚠️ No dataset loaded. Please upload a CSV file from the Home page.")
    st.stop()

# ── Methodology Note ──────────────────────────────────────────────────────────
st.markdown("""
<div class="methodology-box">
<strong>⚗️ Detection Methodology:</strong> A pollution spike is flagged when a city's AQI exceeds its own 
<em>historical mean + (threshold × standard deviation)</em>. This is a per-city relative comparison, 
so a spike in a generally clean city may be flagged even at an AQI that is normal for a highly polluted city.
<br><br>
<strong>⚠️ Important:</strong> Correlation between pollutants and spikes does not imply causation. 
Multiple environmental, meteorological and anthropogenic factors influence air quality.
</div>
""", unsafe_allow_html=True)

# ── Controls ──────────────────────────────────────────────────────────────────
st.markdown('<div class="section-header">⚙️ Detection Settings</div>', unsafe_allow_html=True)
col_c1, col_c2, col_c3 = st.columns(3)

cities = sorted(df["City"].dropna().unique().tolist())
years = sorted(df["Year"].dropna().unique().astype(int).tolist())

with col_c1:
    sigma = st.slider(
        "Threshold (σ — standard deviations above mean)",
        min_value=1.0, max_value=4.0, value=2.0, step=0.5,
        help="Higher values = fewer but more extreme spikes detected."
    )
with col_c2:
    city_filter = st.selectbox("Filter by City", options=["All Cities"] + cities)
with col_c3:
    year_filter = st.selectbox("Filter by Year", options=["All Years"] + [str(y) for y in years])

city_sel = None if city_filter == "All Cities" else city_filter
year_sel = None if year_filter == "All Years" else int(year_filter)

# ── Run Detection ─────────────────────────────────────────────────────────────
spikes = detect_spikes(df, threshold_sigma=sigma, city=city_sel, year=year_sel)
stats = spike_summary_stats(spikes)

# ── Summary KPIs ─────────────────────────────────────────────────────────────
st.markdown('<div class="section-header">📊 Spike Detection Summary</div>', unsafe_allow_html=True)
c1, c2, c3, c4 = st.columns(4)
with c1:
    st.markdown(f'<div class="kpi-card"><div class="kpi-label">Total Spikes Detected</div><div class="kpi-value">{stats.get("total_spikes", 0)}</div></div>', unsafe_allow_html=True)
with c2:
    st.markdown(f'<div class="kpi-card"><div class="kpi-label">Cities Affected</div><div class="kpi-value">{stats.get("cities_affected", 0)}</div></div>', unsafe_allow_html=True)
with c3:
    st.markdown(f'<div class="kpi-card"><div class="kpi-label">Maximum AQI Spike</div><div class="kpi-value">{stats.get("max_aqi", "N/A")}</div></div>', unsafe_allow_html=True)
with c4:
    st.markdown(f'<div class="kpi-card"><div class="kpi-label">Avg Spike AQI</div><div class="kpi-value">{stats.get("avg_aqi_spike", "N/A")}</div></div>', unsafe_allow_html=True)

if spikes.empty:
    st.success(f"✅ No pollution spikes detected with threshold = mean + {sigma}σ. Try lowering the threshold.")
    st.stop()

# ── Spike Map (City Distribution) ─────────────────────────────────────────────
st.markdown('<div class="section-header">🏙️ Spike Distribution by City</div>', unsafe_allow_html=True)
city_spike_counts = spikes.groupby("City").size().reset_index(name="Spike Count").sort_values("Spike Count", ascending=False)

col_map1, col_map2 = st.columns(2)
with col_map1:
    fig_city = px.bar(
        city_spike_counts.head(20), x="Spike Count", y="City",
        orientation="h", title="Spikes per City (Top 20)",
        color="Spike Count", color_continuous_scale="Reds",
    )
    fig_city.update_layout(height=420, yaxis=dict(autorange="reversed"))
    st.plotly_chart(fig_city, use_container_width=True)

with col_map2:
    fig_hist = px.histogram(
        spikes, x="AQI", nbins=30,
        title="Distribution of Spike AQI Values",
        color_discrete_sequence=["#e74c3c"],
    )
    fig_hist.update_layout(height=420)
    st.plotly_chart(fig_hist, use_container_width=True)

# ── Temporal Distribution ─────────────────────────────────────────────────────
st.markdown('<div class="section-header">📅 Temporal Distribution of Spikes</div>', unsafe_allow_html=True)
if "Month" in spikes.columns:
    month_spike = spikes.groupby("Month").size().reset_index(name="Spike Count")
    month_names = {1:"Jan",2:"Feb",3:"Mar",4:"Apr",5:"May",6:"Jun",7:"Jul",8:"Aug",9:"Sep",10:"Oct",11:"Nov",12:"Dec"}
    month_spike["MonthName"] = month_spike["Month"].map(month_names)
    fig_month = px.bar(
        month_spike, x="MonthName", y="Spike Count",
        title="Monthly Distribution of Pollution Spikes",
        color="Spike Count", color_continuous_scale="Reds",
    )
    fig_month.update_layout(height=360)
    st.plotly_chart(fig_month, use_container_width=True)

# ── Detailed Spike Table ──────────────────────────────────────────────────────
st.markdown('<div class="section-header">📋 Detected Spike Records</div>', unsafe_allow_html=True)

display_cols = [c for c in ["City", "Date", "AQI", "City_Mean_AQI", "AQI_Above_Normal", "AQI_Bucket"] if c in spikes.columns]
polls = available_pollutants(df)
poll_cols_present = [p for p in polls if p in spikes.columns]
display_cols += poll_cols_present

n_show = st.slider("Records to display", min_value=10, max_value=min(500, len(spikes)), value=min(50, len(spikes)))
st.dataframe(spikes[display_cols].head(n_show), use_container_width=True)

# ── CSV Export ────────────────────────────────────────────────────────────────
csv_data = spikes[display_cols].to_csv(index=False).encode("utf-8")
st.download_button(
    label="⬇️ Download Spike Report (CSV)",
    data=csv_data,
    file_name="airvision_pollution_spikes.csv",
    mime="text/csv",
)

# ── Spike Context (single city only) ─────────────────────────────────────────
if city_sel:
    st.markdown(f'<div class="section-header">🔬 Spike Context: {city_sel}</div>', unsafe_allow_html=True)
    st.markdown("*AQI levels in the ±7-day window around detected spike dates.*")
    spike_dates = spikes["Date"].dropna().unique()
    if len(spike_dates) > 0:
        ctx = spike_context(df, pd.Series(spike_dates[:5]), city_sel, window=7)
        if not ctx.empty:
            fig_ctx = px.line(
                ctx.sort_values("Date"), x="Date", y="AQI",
                title=f"AQI Context Around Top 5 Spikes — {city_sel}",
                color="Spike_Date", labels={"Spike_Date": "Spike Date"},
            )
            fig_ctx.update_layout(height=400)
            st.plotly_chart(fig_ctx, use_container_width=True)
            st.caption("⚠️ Elevated pollutant levels around spikes are observations, not explanations. Correlation ≠ causation.")
