"""
Insights & Reports — BREATHE_WISE – AI-Powered Air Quality Analysis and Pollution Intelligence Platform
Professional Pollution Intelligence Dashboard.
Default view: four compact finding cards.
Click any card to expand its full statistical analysis.
All computations are purely statistical — no machine learning.
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from utils.data_loader import get_session_data, available_pollutants
from utils.analytics import (
    generate_insights, insights_to_dataframe,
    pollutant_aqi_correlation, city_aqi_ranking, monthly_overall_trend,
    yearly_overall_trend,
    city_pollution_comparison, city_comparison_detail,
    aqi_trend_forecast,
    whatif_reduction_analysis,
    generate_recommendations, _RECOMMENDATIONS,
)

st.set_page_config(page_title="Insights & Reports | BREATHE_WISE – AI-Powered Air Quality Analysis and Pollution Intelligence Platform", layout="wide")

# ── Page-level styles ──────────────────────────────────────────────────────────
st.markdown("""
<style>
[data-testid="stSidebar"] { background-color: #0f2240; }
[data-testid="stSidebar"] * { color: #e8edf5 !important; }

/* ── Top finding cards ─────────────────────────────────────────────────────── */
.finding-card {
    border-radius: 10px;
    padding: 18px 20px 14px 20px;
    border: 1px solid #e5e7eb;
    margin-bottom: 2px;
    cursor: pointer;
    transition: box-shadow .15s;
    position: relative;
}
.finding-card:hover { box-shadow: 0 4px 14px rgba(0,0,0,.10); }
.fc-red    { background:#fff5f5; border-left: 5px solid #d93025; }
.fc-green  { background:#f0fff4; border-left: 5px solid #1a7f54; }
.fc-orange { background:#fffbf0; border-left: 5px solid #e07d00; }
.fc-teal   { background:#f0faff; border-left: 5px solid #0891b2; }
.fc-label  { font-size:.68rem; font-weight:700; text-transform:uppercase;
             letter-spacing:.08em; color:#57606a; margin-bottom:4px; }
.fc-value  { font-size:1.6rem; font-weight:800; color:#0f2240; line-height:1.1; }
.fc-sub    { font-size:.77rem; color:#57606a; margin-top:5px; }
.fc-hint   { font-size:.68rem; color:#a0aab4; margin-top:8px; }

/* ── Inside expander ───────────────────────────────────────────────────────── */
.section-title {
    font-size:.95rem; font-weight:700; color:#0f2240;
    border-bottom:2px solid #7c5cd8; padding-bottom:5px; margin-bottom:12px;
}
.row-metric {
    background:#f7f9fc; border-radius:8px; padding:12px 15px;
    text-align:center; border:1px solid #e5e7eb;
}
.row-metric-num  { font-size:1.35rem; font-weight:700; color:#0f2240; }
.row-metric-lbl  { font-size:.70rem; color:#57606a; text-transform:uppercase; letter-spacing:.04em; }
.row-metric-chg  { font-size:.74rem; font-weight:600; margin-top:2px; }
.up   { color:#d93025; }
.dn   { color:#1a7f54; }
.flat { color:#57606a; }

.finding-story {
    background:#fafbff; border-radius:8px; padding:14px 17px;
    font-size:.84rem; color:#3c3c3c; line-height:1.6;
    border-left:4px solid #7c5cd8; margin-bottom:12px;
}
.action-card {
    background:#fffde7; border-radius:7px; padding:10px 14px;
    margin-bottom:7px; border-left:3px solid #e07d00;
    font-size:.83rem; color:#3c3c3c;
}
.disclaimer {
    background:#fffbe6; border:1px solid #f0c040; border-radius:6px;
    padding:9px 13px; font-size:.76rem; color:#7a5a00; margin-top:8px;
}
.info-box {
    background:#e8f4fd; border:1px solid #90caf9; border-radius:6px;
    padding:9px 13px; font-size:.79rem; color:#0d47a1; margin-bottom:10px;
}
.compare-high { background:#fff0f0; border-left:4px solid #d93025;
                border-radius:7px; padding:11px 15px; margin-bottom:7px; }
.compare-low  { background:#f0fff4; border-left:4px solid #1a7f54;
                border-radius:7px; padding:11px 15px; margin-bottom:7px; }
</style>
""", unsafe_allow_html=True)

# ── Load data ──────────────────────────────────────────────────────────────────
st.markdown("# 💡 Insights & Reports")
st.caption("Click any finding card below to explore its full statistical analysis. — BREATHE_WISE AI-Powered Insights powered by Data-Driven Environmental Intelligence.")

df = get_session_data()
if df is None:
    st.warning("⚠️ No dataset loaded. Please upload a CSV file from the Home page.")
    st.stop()

polls      = available_pollutants(df)
ranking    = city_aqi_ranking(df)
monthly    = monthly_overall_trend(df)
yearly     = yearly_overall_trend(df)
corr_df    = pollutant_aqi_correlation(df) if polls else pd.DataFrame()
wi         = whatif_reduction_analysis(df) if polls else {}
city_comp  = city_pollution_comparison(df)

_dom_si   = wi.get("dominant_pollutant")
_dom_corr = corr_df.iloc[0]["Pollutant"] if not corr_df.empty else None
dominant  = _dom_si or _dom_corr

# ── Helper functions ───────────────────────────────────────────────────────────
def _city_dom_pollutant(city_name: str):
    """Return (pollutant_name, avg_conc) with highest avg for a city."""
    if city_comp.empty or not polls:
        return None, None
    row = city_comp[city_comp["City"] == city_name]
    if row.empty:
        return None, None
    row = row.iloc[0]
    concs = {p: row.get(f"Avg_{p}", np.nan) for p in polls}
    concs = {k: v for k, v in concs.items() if not pd.isna(v)}
    if not concs:
        return None, None
    top_p = max(concs, key=concs.get)
    return top_p, round(float(concs[top_p]), 2)

def _month_dom_pollutant(month_num: int):
    """Return (pollutant_name, avg_conc) with highest avg for a calendar month."""
    if not polls:
        return None, None
    mdf = df[df["Month"] == month_num]
    if mdf.empty:
        return None, None
    concs = {p: mdf[p].mean() for p in polls if not pd.isna(mdf[p].mean())}
    if not concs:
        return None, None
    top_p = max(concs, key=concs.get)
    return top_p, round(float(concs[top_p]), 2)

def _city_yearly(city_name: str) -> pd.DataFrame:
    """Yearly avg AQI for a city."""
    sub = df[df["City"] == city_name].groupby("Year")["AQI"].mean().round(1).reset_index()
    sub = sub.sort_values("Year").reset_index(drop=True)
    sub["YoY"] = sub["AQI"].pct_change().mul(100).round(1)
    return sub

def _city_pollutant_yearly(city_name: str) -> pd.DataFrame:
    """Yearly avg pollutant concentrations for a city."""
    if not polls:
        return pd.DataFrame()
    sub = df[df["City"] == city_name]
    avail = [p for p in polls if p in sub.columns]
    if not avail:
        return pd.DataFrame()
    return sub.groupby("Year")[avail].mean().round(2).reset_index()

def _scenario_rows(cur_aqi_calc):
    rows = []
    for pct, sc in wi.get("scenarios", {}).items():
        est = sc.get("aqi_estimate")
        if est is None:
            continue
        imp  = round(cur_aqi_calc - est, 1)
        pimp = round(imp / cur_aqi_calc * 100, 1) if cur_aqi_calc else None
        rows.append({
            "Scenario": f"All pollutants −{pct}%",
            "Est. AQI": est,
            "AQI Reduction": imp,
            "% Improvement": f"{pimp}%" if pimp else "N/A",
        })
    return rows

# ── Pre-compute top-level values ───────────────────────────────────────────────
top_city    = ranking.iloc[0]["City"]    if not ranking.empty else "N/A"
top_aqi     = ranking.iloc[0]["Avg AQI"] if not ranking.empty else "—"
top_records = ranking.iloc[0]["Records"] if not ranking.empty else 0
bot_city    = ranking.iloc[-1]["City"]    if not ranking.empty else "N/A"
bot_aqi     = ranking.iloc[-1]["Avg AQI"] if not ranking.empty else "—"
bot_records = ranking.iloc[-1]["Records"] if not ranking.empty else 0

worst_m_row = monthly.loc[monthly["AQI"].idxmax()] if not monthly.empty else None
best_m_row  = monthly.loc[monthly["AQI"].idxmin()]  if not monthly.empty else None
worst_m     = worst_m_row["MonthName"] if worst_m_row is not None else "N/A"
worst_m_aqi = worst_m_row["AQI"]       if worst_m_row is not None else "—"
worst_m_num = int(worst_m_row["Month"]) if worst_m_row is not None else None
best_m      = best_m_row["MonthName"]   if best_m_row is not None else "N/A"
best_m_aqi  = best_m_row["AQI"]         if best_m_row is not None else "—"

aqi_gap     = round(float(top_aqi) - float(bot_aqi), 1) if top_aqi != "—" and bot_aqi != "—" else "—"

# ══════════════════════════════════════════════════════════════════════════════
# TOP SECTION — Four compact finding cards
# ══════════════════════════════════════════════════════════════════════════════
c1, c2, c3, c4 = st.columns(4)
with c1:
    st.markdown(f"""
    <div class="finding-card fc-red">
      <div class="fc-label">Most Polluted City</div>
      <div class="fc-value">{top_city}</div>
      <div class="fc-sub">Avg AQI <strong>{top_aqi}</strong> · {top_records:,} records</div>
      <div class="fc-hint">▼ Click below to explore</div>
    </div>""", unsafe_allow_html=True)
with c2:
    st.markdown(f"""
    <div class="finding-card fc-green">
      <div class="fc-label">Least Polluted City</div>
      <div class="fc-value">{bot_city}</div>
      <div class="fc-sub">Avg AQI <strong>{bot_aqi}</strong> · {bot_records:,} records</div>
      <div class="fc-hint">▼ Click below to explore</div>
    </div>""", unsafe_allow_html=True)
with c3:
    st.markdown(f"""
    <div class="finding-card fc-orange">
      <div class="fc-label">Most Polluted Month</div>
      <div class="fc-value">{worst_m}</div>
      <div class="fc-sub">Avg AQI <strong>{worst_m_aqi}</strong> (all cities, all years)</div>
      <div class="fc-hint">▼ Click below to explore</div>
    </div>""", unsafe_allow_html=True)
with c4:
    st.markdown(f"""
    <div class="finding-card fc-teal">
      <div class="fc-label">Cleanest Month</div>
      <div class="fc-value">{best_m}</div>
      <div class="fc-sub">Avg AQI <strong>{best_m_aqi}</strong> (all cities, all years)</div>
      <div class="fc-hint">▼ Click below to explore</div>
    </div>""", unsafe_allow_html=True)

st.markdown("")   # visual breathing room

# ══════════════════════════════════════════════════════════════════════════════
# EXPANDER 1 — Most Polluted City
# ══════════════════════════════════════════════════════════════════════════════
with st.expander(f"🔴 Deep Dive: Most Polluted City — {top_city}", expanded=False):

    dom_p_top, dom_c_top = _city_dom_pollutant(top_city)
    cur_aqi_calc = wi.get("current_aqi_calc")

    # ── Headline metrics ──────────────────────────────────────────────────────
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Avg AQI", top_aqi)
    m2.metric("Observations", f"{top_records:,}")
    if dom_p_top:
        m3.metric(f"Dominant Pollutant", dom_p_top)
        m4.metric(f"{dom_p_top} Avg (µg/m³)", dom_c_top)

    # ── Story ─────────────────────────────────────────────────────────────────
    story_lines = [
        f"<strong>{top_city}</strong> records the highest average AQI "
        f"(<strong>{top_aqi}</strong>) in the dataset, based on {top_records:,} observations.",
    ]
    if aqi_gap != "—":
        story_lines.append(
            f"Its AQI is <strong>{aqi_gap} points higher</strong> than "
            f"{bot_city} ({bot_aqi}), the least polluted city in the dataset."
        )
    if dom_p_top:
        story_lines.append(
            f"Among all measured pollutants, <strong>{dom_p_top}</strong> shows "
            f"the highest average concentration ({dom_c_top} µg/m³) in {top_city}. "
            f"This is a statistical observation — source-level causation requires "
            f"a formal source apportionment study."
        )
    if not corr_df.empty:
        top_corr_p = corr_df.iloc[0]["Pollutant"]
        top_corr_r = corr_df.iloc[0]["Correlation with AQI"]
        story_lines.append(
            f"Across the full dataset, <strong>{top_corr_p}</strong> has the strongest "
            f"Pearson correlation with AQI (r = {top_corr_r}). "
            f"Statistical association is not causation."
        )
    st.markdown(
        '<div class="finding-story">' + "<br>".join(story_lines) + "</div>",
        unsafe_allow_html=True,
    )

    # ── Pollutant comparison vs all cities ────────────────────────────────────
    if polls and not city_comp.empty:
        st.markdown('<div class="section-title">Pollutant Comparison — All Cities</div>', unsafe_allow_html=True)
        pc_cols = [f"Avg_{p}" for p in polls if f"Avg_{p}" in city_comp.columns]
        if pc_cols:
            top_n = min(12, len(city_comp))
            pc_df = city_comp.head(top_n).melt(
                id_vars="City", value_vars=pc_cols,
                var_name="Pollutant", value_name="Avg Conc (µg/m³)"
            )
            pc_df["Pollutant"] = pc_df["Pollutant"].str.replace("Avg_", "", regex=False)
            fig_pc = px.bar(
                pc_df, x="City", y="Avg Conc (µg/m³)", color="Pollutant",
                barmode="group",
                title=f"Major Pollutant Concentrations — Top {top_n} Polluted Cities",
            )
            fig_pc.update_layout(height=360, xaxis_tickangle=-40)
            st.plotly_chart(fig_pc, use_container_width=True)

    # ── Historical year comparison for this city ───────────────────────────────
    city_yr = _city_yearly(top_city)
    if len(city_yr) >= 2:
        st.markdown(f'<div class="section-title">Historical Year-wise AQI — {top_city}</div>', unsafe_allow_html=True)

        yr_cols = st.columns(len(city_yr))
        for i, (_, row) in enumerate(city_yr.iterrows()):
            yoy = row["YoY"]
            if pd.isna(yoy):
                chg_str, chg_cls = "baseline year", "flat"
            elif yoy > 0:
                chg_str, chg_cls = f"↑ {yoy}% vs prev yr", "up"
            else:
                chg_str, chg_cls = f"↓ {abs(yoy)}% vs prev yr", "dn"
            with yr_cols[i]:
                st.markdown(f"""
                <div class="row-metric">
                  <div class="row-metric-lbl">{int(row['Year'])}</div>
                  <div class="row-metric-num">{row['AQI']}</div>
                  <div class="row-metric-chg {chg_cls}">{chg_str}</div>
                </div>""", unsafe_allow_html=True)

        # Trend chart
        fig_cyt = px.bar(
            city_yr, x="Year", y="AQI",
            title=f"AQI by Year — {top_city}",
            color="AQI", color_continuous_scale="RdYlGn_r",
            text="AQI",
        )
        if len(city_yr) >= 2:
            xi = np.arange(len(city_yr), dtype=float)
            slope = float(np.polyfit(xi, city_yr["AQI"].values, 1)[0])
            tline = np.polyval(np.polyfit(xi, city_yr["AQI"].values, 1), xi)
            fig_cyt.add_trace(go.Scatter(
                x=city_yr["Year"], y=tline.round(1),
                name="Trend", mode="lines",
                line=dict(color="#7c5cd8", dash="dot", width=2),
            ))
        fig_cyt.update_layout(height=300)
        fig_cyt.update_traces(texttemplate="%{text}", textposition="outside",
                               selector=dict(type="bar"))
        st.plotly_chart(fig_cyt, use_container_width=True)

        # Pollutant trend by year
        city_p_yr = _city_pollutant_yearly(top_city)
        if not city_p_yr.empty:
            with st.expander("📋 Pollutant concentrations by year"):
                fig_pyr = px.line(
                    city_p_yr.melt(id_vars="Year", var_name="Pollutant",
                                   value_name="Avg (µg/m³)"),
                    x="Year", y="Avg (µg/m³)", color="Pollutant",
                    title=f"Pollutant Trends by Year — {top_city}", markers=True,
                )
                fig_pyr.update_layout(height=320)
                st.plotly_chart(fig_pyr, use_container_width=True)
    elif len(city_yr) == 1:
        st.info(f"Only 1 year of data available for {top_city}. Upload multi-year data for a historical comparison.")

    # ── Future AQI projection ─────────────────────────────────────────────────
    fc = aqi_trend_forecast(df, city=top_city, n_months=6)
    if fc.get("sufficient"):
        st.markdown(f'<div class="section-title">Future AQI Trend Projection — {top_city}</div>', unsafe_allow_html=True)
        tdir   = fc["trend_dir"]
        ticons = {"increasing": "📈 Increasing", "decreasing": "📉 Decreasing", "stable": "➡️ Stable"}
        tcolors= {"increasing": "#d93025", "decreasing": "#1a7f54", "stable": "#7c5cd8"}

        fp1, fp2 = st.columns(2)
        fp1.metric("Trend Direction", ticons.get(tdir, tdir))
        fp2.metric("OLS Slope (AQI/month)", fc["slope"])

        fig_fc = go.Figure()
        fig_fc.add_trace(go.Scatter(
            x=fc["historical"]["YearMonth"], y=fc["historical"]["AQI"],
            name="Historical", mode="lines+markers",
            line=dict(color="#1a73e8", width=2), marker=dict(size=4),
        ))
        fig_fc.add_trace(go.Scatter(
            x=fc["historical"]["YearMonth"], y=fc["historical"]["MA3"],
            name="3M Moving Avg", mode="lines",
            line=dict(color="#7c5cd8", width=1.5, dash="dot"),
        ))
        fig_fc.add_trace(go.Scatter(
            x=fc["forecast"]["YearMonth"], y=fc["forecast"]["Forecast_AQI"],
            name="Projection (6m)", mode="lines+markers",
            line=dict(color=tcolors.get(tdir, "#e07d00"), width=2, dash="dash"),
            marker=dict(size=6, symbol="diamond"),
        ))
        fig_fc.update_layout(
            height=320, xaxis_title="Month", yaxis_title="Avg AQI",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            xaxis=dict(tickangle=-45),
        )
        st.plotly_chart(fig_fc, use_container_width=True)
        st.markdown(
            '<div class="disclaimer">⚠️ Statistical estimate based on OLS trend + 3-month '
            'moving average. Not a guaranteed prediction.</div>',
            unsafe_allow_html=True,
        )
    else:
        st.info("Insufficient monthly data for a projection (need ≥ 6 months).")

    # ── What-if + Recommendations ─────────────────────────────────────────────
    if wi.get("aqi_calculable") and cur_aqi_calc and dominant:
        st.markdown('<div class="section-title">Reduction Scenarios & Recommendations</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="info-box">Hypothetical scenarios using CPCB sub-index breakpoints '
            'applied to dataset averages. Results are statistical estimates, '
            'not guaranteed outcomes.</div>',
            unsafe_allow_html=True,
        )
        rows = _scenario_rows(cur_aqi_calc)
        if rows:
            sc_df = pd.DataFrame([{"Scenario": "Current (baseline)", "Est. AQI": cur_aqi_calc,
                                   "AQI Reduction": 0, "% Improvement": "—"}] + rows)
            wc1, wc2 = st.columns([3, 2])
            with wc1:
                fig_wi = px.bar(
                    sc_df, x="Scenario", y="Est. AQI",
                    color="Est. AQI", color_continuous_scale="RdYlGn_r",
                    text="Est. AQI",
                    title="Hypothetical AQI under Reduction Scenarios",
                )
                fig_wi.update_layout(height=300)
                fig_wi.update_traces(texttemplate="%{text:.0f}", textposition="outside")
                st.plotly_chart(fig_wi, use_container_width=True)
            with wc2:
                st.dataframe(sc_df, use_container_width=True, height=240)

        rec = generate_recommendations(dominant, df)
        st.markdown(f"**Actions to reduce {dominant}:**")
        for i, action in enumerate(rec["actions"], 1):
            st.markdown(
                f'<div class="action-card"><strong>#{i}</strong> {action}</div>',
                unsafe_allow_html=True,
            )

# ══════════════════════════════════════════════════════════════════════════════
# EXPANDER 2 — Least Polluted City
# ══════════════════════════════════════════════════════════════════════════════
with st.expander(f"🟢 Deep Dive: Least Polluted City — {bot_city}", expanded=False):

    dom_p_bot, dom_c_bot = _city_dom_pollutant(bot_city)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Avg AQI", bot_aqi)
    m2.metric("Observations", f"{bot_records:,}")
    if dom_p_bot:
        m3.metric("Dominant Pollutant", dom_p_bot)
        m4.metric(f"{dom_p_bot} Avg (µg/m³)", dom_c_bot)

    # Story
    story_lines = [
        f"<strong>{bot_city}</strong> has the lowest average AQI "
        f"(<strong>{bot_aqi}</strong>) across all cities in the dataset.",
    ]
    if aqi_gap != "—":
        story_lines.append(
            f"Its AQI is <strong>{aqi_gap} points lower</strong> than "
            f"{top_city} ({top_aqi}), the most polluted city."
        )
    if dom_p_bot:
        story_lines.append(
            f"Even in the cleanest city, <strong>{dom_p_bot}</strong> registers the "
            f"highest average concentration ({dom_c_bot} µg/m³). "
            f"Lower overall concentrations suggest better source control, "
            f"meteorological dispersion, or lower emission density — but "
            f"source apportionment is needed to confirm."
        )
    story_lines.append(
        "To maintain or improve this performance, continued monitoring, "
        "emission enforcement, and urban green-cover expansion are recommended."
    )
    st.markdown(
        '<div class="finding-story">' + "<br>".join(story_lines) + "</div>",
        unsafe_allow_html=True,
    )

    # Historical year comparison
    city_yr_b = _city_yearly(bot_city)
    if len(city_yr_b) >= 2:
        st.markdown(f'<div class="section-title">Historical Year-wise AQI — {bot_city}</div>', unsafe_allow_html=True)
        yr_cols_b = st.columns(len(city_yr_b))
        for i, (_, row) in enumerate(city_yr_b.iterrows()):
            yoy = row["YoY"]
            if pd.isna(yoy):
                chg_str, chg_cls = "baseline year", "flat"
            elif yoy > 0:
                chg_str, chg_cls = f"↑ {yoy}% vs prev yr", "up"
            else:
                chg_str, chg_cls = f"↓ {abs(yoy)}% vs prev yr", "dn"
            with yr_cols_b[i]:
                st.markdown(f"""
                <div class="row-metric">
                  <div class="row-metric-lbl">{int(row['Year'])}</div>
                  <div class="row-metric-num">{row['AQI']}</div>
                  <div class="row-metric-chg {chg_cls}">{chg_str}</div>
                </div>""", unsafe_allow_html=True)

        fig_byt = px.bar(
            city_yr_b, x="Year", y="AQI",
            title=f"AQI by Year — {bot_city}",
            color="AQI", color_continuous_scale="RdYlGn_r", text="AQI",
        )
        if len(city_yr_b) >= 2:
            xi = np.arange(len(city_yr_b), dtype=float)
            tline = np.polyval(np.polyfit(xi, city_yr_b["AQI"].values, 1), xi)
            fig_byt.add_trace(go.Scatter(
                x=city_yr_b["Year"], y=tline.round(1),
                name="Trend", mode="lines",
                line=dict(color="#7c5cd8", dash="dot", width=2),
            ))
        fig_byt.update_layout(height=280)
        fig_byt.update_traces(texttemplate="%{text}", textposition="outside",
                               selector=dict(type="bar"))
        st.plotly_chart(fig_byt, use_container_width=True)
    elif len(city_yr_b) == 1:
        st.info(f"Only 1 year of data for {bot_city}.")

    # Future projection
    fc_b = aqi_trend_forecast(df, city=bot_city, n_months=6)
    if fc_b.get("sufficient"):
        st.markdown(f'<div class="section-title">Future AQI Projection — {bot_city}</div>', unsafe_allow_html=True)
        tdir_b = fc_b["trend_dir"]
        ticons = {"increasing": "📈 Increasing", "decreasing": "📉 Decreasing", "stable": "➡️ Stable"}
        tcolors= {"increasing": "#d93025", "decreasing": "#1a7f54", "stable": "#7c5cd8"}
        fp1b, fp2b = st.columns(2)
        fp1b.metric("Trend Direction", ticons.get(tdir_b, tdir_b))
        fp2b.metric("OLS Slope (AQI/month)", fc_b["slope"])

        fig_fcb = go.Figure()
        fig_fcb.add_trace(go.Scatter(
            x=fc_b["historical"]["YearMonth"], y=fc_b["historical"]["AQI"],
            name="Historical", mode="lines+markers",
            line=dict(color="#1a7f54", width=2), marker=dict(size=4),
        ))
        fig_fcb.add_trace(go.Scatter(
            x=fc_b["historical"]["YearMonth"], y=fc_b["historical"]["MA3"],
            name="3M Moving Avg", mode="lines",
            line=dict(color="#7c5cd8", width=1.5, dash="dot"),
        ))
        fig_fcb.add_trace(go.Scatter(
            x=fc_b["forecast"]["YearMonth"], y=fc_b["forecast"]["Forecast_AQI"],
            name="Projection (6m)", mode="lines+markers",
            line=dict(color=tcolors.get(tdir_b, "#e07d00"), width=2, dash="dash"),
            marker=dict(size=6, symbol="diamond"),
        ))
        fig_fcb.update_layout(
            height=300, xaxis_title="Month", yaxis_title="Avg AQI",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            xaxis=dict(tickangle=-45),
        )
        st.plotly_chart(fig_fcb, use_container_width=True)
        st.markdown(
            '<div class="disclaimer">⚠️ Statistical estimate — not a guaranteed prediction.</div>',
            unsafe_allow_html=True,
        )
    else:
        st.info("Insufficient monthly data for a projection.")

# ══════════════════════════════════════════════════════════════════════════════
# EXPANDER 3 — Most Polluted Month
# ══════════════════════════════════════════════════════════════════════════════
with st.expander(f"📅 Deep Dive: Most Polluted Month — {worst_m}", expanded=False):

    dom_p_wm, dom_c_wm = (_month_dom_pollutant(worst_m_num)
                           if worst_m_num else (None, None))

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Month Avg AQI", worst_m_aqi)
    m2.metric("Cleanest Month", best_m)
    m3.metric("Cleanest Month AQI", best_m_aqi)
    if dom_p_wm:
        m4.metric(f"{dom_p_wm} avg this month", dom_c_wm)

    story_lines = [
        f"<strong>{worst_m}</strong> has the highest average AQI "
        f"(<strong>{worst_m_aqi}</strong>) of any calendar month in the dataset.",
    ]
    if dom_p_wm:
        story_lines.append(
            f"<strong>{dom_p_wm}</strong> records its highest average concentration "
            f"({dom_c_wm} µg/m³) during this month."
        )
    story_lines.append(
        f"Winter months in India typically experience higher particulate levels due to "
        f"temperature inversions, reduced mixing height, agricultural residue burning, "
        f"and lower wind speeds. These are general patterns; the dataset reflects "
        f"observed concentrations without confirming specific causes."
    )
    story_lines.append(
        f"Compared to the cleanest month <strong>{best_m}</strong> (AQI {best_m_aqi}), "
        f"the AQI is <strong>{round(float(worst_m_aqi) - float(best_m_aqi), 1)} points higher</strong>. "
        f"Seasonal interventions — residue management, restricted construction, "
        f"traffic management — could reduce peak-month pollution."
    )
    st.markdown(
        '<div class="finding-story">' + "<br>".join(story_lines) + "</div>",
        unsafe_allow_html=True,
    )

    # Monthly AQI bar chart
    if not monthly.empty:
        st.markdown('<div class="section-title">Monthly AQI Pattern (All Cities, All Years)</div>', unsafe_allow_html=True)
        fig_mon = px.bar(
            monthly, x="MonthName", y="AQI",
            color="AQI", color_continuous_scale="RdYlGn_r",
            text="AQI", title="Average AQI by Calendar Month",
        )
        fig_mon.update_layout(height=300)
        st.plotly_chart(fig_mon, use_container_width=True)

    # Year-wise comparison for the worst month
    if worst_m_num and "Year" in df.columns:
        myr = (
            df[df["Month"] == worst_m_num]
            .groupby("Year")["AQI"].mean().round(1)
            .reset_index().sort_values("Year")
        )
        myr["YoY"] = myr["AQI"].pct_change().mul(100).round(1)
        if len(myr) >= 2:
            st.markdown(f'<div class="section-title">{worst_m} AQI by Year</div>', unsafe_allow_html=True)
            myr_cols = st.columns(len(myr))
            for i, (_, row) in enumerate(myr.iterrows()):
                yoy = row["YoY"]
                if pd.isna(yoy):
                    chg_str, chg_cls = "baseline", "flat"
                elif yoy > 0:
                    chg_str, chg_cls = f"↑ {yoy}%", "up"
                else:
                    chg_str, chg_cls = f"↓ {abs(yoy)}%", "dn"
                with myr_cols[i]:
                    st.markdown(f"""
                    <div class="row-metric">
                      <div class="row-metric-lbl">{int(row['Year'])}</div>
                      <div class="row-metric-num">{row['AQI']}</div>
                      <div class="row-metric-chg {chg_cls}">{chg_str}</div>
                    </div>""", unsafe_allow_html=True)

    # What-if for month
    if wi.get("aqi_calculable") and wi.get("current_aqi_calc") and dominant:
        cur_aqi_calc = wi["current_aqi_calc"]
        rows = _scenario_rows(cur_aqi_calc)
        if rows:
            st.markdown('<div class="section-title">Reduction Scenario (Dataset-wide)</div>', unsafe_allow_html=True)
            sc_df2 = pd.DataFrame(rows)
            st.dataframe(sc_df2, use_container_width=True)
            rec2 = generate_recommendations(dominant, df)
            st.markdown(f"**Practical actions to reduce {dominant} in peak months:**")
            for i, action in enumerate(rec2["actions"][:3], 1):
                st.markdown(
                    f'<div class="action-card"><strong>#{i}</strong> {action}</div>',
                    unsafe_allow_html=True,
                )
            st.markdown(
                '<div class="disclaimer">⚠️ Scenarios use dataset-wide averages — '
                'not month-specific calculations.</div>',
                unsafe_allow_html=True,
            )

# ══════════════════════════════════════════════════════════════════════════════
# EXPANDER 4 — Cleanest Month
# ══════════════════════════════════════════════════════════════════════════════
with st.expander(f"✨ Deep Dive: Cleanest Month — {best_m}", expanded=False):

    best_m_num = int(best_m_row["Month"]) if best_m_row is not None else None
    dom_p_bm, dom_c_bm = (_month_dom_pollutant(best_m_num)
                           if best_m_num else (None, None))

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Month Avg AQI", best_m_aqi)
    m2.metric("Most Polluted Month", worst_m)
    m3.metric("Most Polluted Month AQI", worst_m_aqi)
    if dom_p_bm:
        m4.metric(f"{dom_p_bm} avg this month", dom_c_bm)

    story_lines = [
        f"<strong>{best_m}</strong> has the lowest average AQI "
        f"(<strong>{best_m_aqi}</strong>) of any calendar month in the dataset.",
        f"Monsoon and post-monsoon months typically benefit from rainfall washing "
        f"out particulates (wet deposition), stronger winds dispersing pollutants, "
        f"and reduced biomass burning activity. These are general seasonal patterns; "
        f"the dataset reflects observed concentrations.",
        f"Understanding what drives this monthly improvement provides a template for "
        f"year-round emission controls — particularly wet-season patterns that could "
        f"be replicated through increased road-watering, sprinklers, and green cover.",
    ]
    st.markdown(
        '<div class="finding-story">' + "<br>".join(story_lines) + "</div>",
        unsafe_allow_html=True,
    )

    if not monthly.empty:
        fig_mon2 = px.bar(
            monthly, x="MonthName", y="AQI",
            color="AQI", color_continuous_scale="RdYlGn_r",
            text="AQI", title="Average AQI by Calendar Month",
        )
        fig_mon2.update_layout(height=280)
        st.plotly_chart(fig_mon2, use_container_width=True)

    # Year-wise for cleanest month
    if best_m_num and "Year" in df.columns:
        byr = (
            df[df["Month"] == best_m_num]
            .groupby("Year")["AQI"].mean().round(1)
            .reset_index().sort_values("Year")
        )
        byr["YoY"] = byr["AQI"].pct_change().mul(100).round(1)
        if len(byr) >= 2:
            st.markdown(f'<div class="section-title">{best_m} AQI by Year</div>', unsafe_allow_html=True)
            byr_cols = st.columns(len(byr))
            for i, (_, row) in enumerate(byr.iterrows()):
                yoy = row["YoY"]
                if pd.isna(yoy):
                    chg_str, chg_cls = "baseline", "flat"
                elif yoy > 0:
                    chg_str, chg_cls = f"↑ {yoy}%", "up"
                else:
                    chg_str, chg_cls = f"↓ {abs(yoy)}%", "dn"
                with byr_cols[i]:
                    st.markdown(f"""
                    <div class="row-metric">
                      <div class="row-metric-lbl">{int(row['Year'])}</div>
                      <div class="row-metric-num">{row['AQI']}</div>
                      <div class="row-metric-chg {chg_cls}">{chg_str}</div>
                    </div>""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# SECTION — Historical Year Comparison  (overall, all cities)
# ══════════════════════════════════════════════════════════════════════════════
st.markdown("---")
with st.expander("📆 Historical Year-wise AQI Comparison — All Cities", expanded=False):
    if yearly.empty or len(yearly) < 2:
        st.info("At least 2 years of data are needed for a year-wise comparison.")
    else:
        ys = yearly.sort_values("Year").reset_index(drop=True)
        ys["YoY"] = ys["AQI"].pct_change().mul(100).round(1)
        best_y  = ys.loc[ys["AQI"].idxmin()]
        worst_y = ys.loc[ys["AQI"].idxmax()]

        a1, a2, a3, a4 = st.columns(4)
        a1.metric("Years of Data", len(ys))
        a2.metric("Cleanest Year", f"{int(best_y['Year'])} (AQI {best_y['AQI']})")
        a3.metric("Most Polluted Year", f"{int(worst_y['Year'])} (AQI {worst_y['AQI']})")
        total_chg = round(float(ys.iloc[-1]["AQI"]) - float(ys.iloc[0]["AQI"]), 1)
        total_pct = round(total_chg / max(float(ys.iloc[0]["AQI"]), 1) * 100, 1)
        a4.metric("Overall AQI Change",
                  f"{'+' if total_chg > 0 else ''}{total_chg} ({'+' if total_chg > 0 else ''}{total_pct}%)")

        fig_yr = go.Figure()
        fig_yr.add_trace(go.Bar(
            x=ys["Year"].astype(str), y=ys["AQI"],
            name="Avg AQI", marker_color="#1a73e8", opacity=0.75,
            text=ys["AQI"], texttemplate="%{text}", textposition="outside",
        ))
        xi = np.arange(len(ys), dtype=float)
        tl = np.polyval(np.polyfit(xi, ys["AQI"].values, 1), xi)
        fig_yr.add_trace(go.Scatter(
            x=ys["Year"].astype(str), y=tl.round(1),
            name="Trend", mode="lines",
            line=dict(color="#d93025", dash="dot", width=2),
        ))
        fig_yr.update_layout(
            title="Average AQI by Year — All Cities",
            height=320, xaxis_title="Year", yaxis_title="Avg AQI",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        )
        st.plotly_chart(fig_yr, use_container_width=True)

        with st.expander("📋 Year-on-year % change table"):
            yoy_disp = ys[["Year", "AQI", "YoY"]].copy()
            yoy_disp.columns = ["Year", "Avg AQI", "YoY Change (%)"]
            yoy_disp["Year"] = yoy_disp["Year"].astype(int)
            st.dataframe(yoy_disp, use_container_width=True)

        if polls and "Year" in df.columns:
            with st.expander("📋 Pollutant concentration by year"):
                avail_p = [p for p in polls if p in df.columns][:6]
                if avail_p:
                    yp = df.groupby("Year")[avail_p].mean().round(2).reset_index()
                    fig_yp = px.line(
                        yp.melt(id_vars="Year", var_name="Pollutant", value_name="Avg (µg/m³)"),
                        x="Year", y="Avg (µg/m³)", color="Pollutant",
                        title="Pollutant Avg Concentrations by Year", markers=True,
                    )
                    fig_yp.update_layout(height=320)
                    st.plotly_chart(fig_yp, use_container_width=True)

        trend_msg = ("AQI has "
                     + (f"increased by {total_chg} pts ({total_pct}%), indicating a worsening trend."
                        if total_chg > 0 else
                        f"decreased by {abs(total_chg)} pts ({abs(total_pct)}%), indicating improvement."
                        if total_chg < 0 else "remained stable."))
        st.markdown(
            f'<div class="disclaimer">📈 {trend_msg} Based on dataset averages; '
            f'may reflect coverage differences across years.</div>',
            unsafe_allow_html=True,
        )

# ══════════════════════════════════════════════════════════════════════════════
# SECTION — Pollutant–AQI Correlation
# ══════════════════════════════════════════════════════════════════════════════
with st.expander("📐 Pollutant–AQI Statistical Association", expanded=False):
    if polls and not corr_df.empty:
        cv1, cv2 = st.columns([3, 2])
        with cv1:
            fig_corr = px.bar(
                corr_df, x="Correlation with AQI", y="Pollutant",
                orientation="h",
                title="Pearson Correlation: Pollutants vs AQI",
                color="Correlation with AQI",
                color_continuous_scale="RdBu_r", range_color=[-1, 1],
            )
            fig_corr.update_layout(height=360, yaxis=dict(autorange="reversed"))
            st.plotly_chart(fig_corr, use_container_width=True)
        with cv2:
            st.dataframe(corr_df, use_container_width=True, height=360)
        top_poll = corr_df.iloc[0]["Pollutant"]
        top_r    = corr_df.iloc[0]["Correlation with AQI"]
        st.markdown(
            f'<div class="disclaimer">⚠️ <strong>{top_poll}</strong> has the strongest '
            f'Pearson correlation with AQI (r = {top_r}). Statistical association, '
            f'not causation. Official AQI is determined by the highest sub-index value '
            f'across pollutants.</div>',
            unsafe_allow_html=True,
        )
        with st.expander(f"🔍 Scatter: {top_poll} vs AQI"):
            sc_data = df[["AQI", top_poll, "City"]].dropna().sample(min(2000, len(df)))
            fig_sc = px.scatter(
                sc_data, x=top_poll, y="AQI", color="City",
                opacity=0.5, title=f"{top_poll} vs AQI",
            )
            fig_sc.update_layout(height=400)
            st.plotly_chart(fig_sc, use_container_width=True)
    else:
        st.info("No pollutant columns available for correlation analysis.")

# ══════════════════════════════════════════════════════════════════════════════
# SECTION — Top 10 Most Polluted Days
# ══════════════════════════════════════════════════════════════════════════════
with st.expander("🔴 Top 10 Most Polluted Days", expanded=False):
    top_days = (
        df[["City", "Date", "AQI", "AQI_Bucket"]]
        .dropna(subset=["AQI"])
        .sort_values("AQI", ascending=False)
        .head(10)
    )
    for p in [pp for pp in polls if pp in df.columns][:4]:
        top_days = top_days.copy()
        top_days[p] = df.loc[top_days.index, p]
    st.dataframe(top_days.reset_index(drop=True), use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# SECTION — Pairwise City Comparison  (preserved, improved)
# ══════════════════════════════════════════════════════════════════════════════
st.markdown("---")
st.markdown("### 🏙️ City Comparison")
st.caption("Select any two cities to compare their AQI, pollutant concentrations and historical trends.")

all_cities_sorted = city_comp["City"].tolist() if not city_comp.empty else []

if len(all_cities_sorted) < 2:
    st.info("At least 2 cities are required for comparison.")
else:
    pw1, pw2 = st.columns(2)
    with pw1:
        city_a = st.selectbox("City A", all_cities_sorted, index=0, key="cmp_a")
    with pw2:
        city_b = st.selectbox("City B", all_cities_sorted,
                               index=len(all_cities_sorted) - 1, key="cmp_b")

    if city_a == city_b:
        st.warning("Select two different cities.")
    else:
        detail = city_comparison_detail(df, city_a, city_b)
        if detail:
            d1, d2, d3, d4 = st.columns(4)
            d1.metric(f"{city_a} Avg AQI", detail["aqi_a"])
            d2.metric(f"{city_b} Avg AQI", detail["aqi_b"])
            d3.metric("AQI Difference", detail["aqi_diff"])
            d4.metric("% Difference", f"{detail['pct_diff']}%")

        # Pollutant grouped chart
        if polls and not city_comp.empty:
            row_a = city_comp[city_comp["City"] == city_a]
            row_b = city_comp[city_comp["City"] == city_b]
            if not row_a.empty and not row_b.empty:
                row_a = row_a.iloc[0]
                row_b = row_b.iloc[0]
                cmp_rows = []
                for p in polls:
                    col = f"Avg_{p}"
                    if col in city_comp.columns:
                        cmp_rows.append({
                            "Pollutant": p,
                            city_a: row_a.get(col),
                            city_b: row_b.get(col),
                        })
                if cmp_rows:
                    cmp_melt = pd.DataFrame(cmp_rows).melt(
                        id_vars="Pollutant", var_name="City",
                        value_name="Avg Concentration (µg/m³)"
                    )
                    fig_cmp = px.bar(
                        cmp_melt, x="Pollutant",
                        y="Avg Concentration (µg/m³)",
                        color="City", barmode="group",
                        title=f"Pollutant Concentrations: {city_a} vs {city_b}",
                        color_discrete_map={city_a: "#d93025", city_b: "#1a7f54"},
                    )
                    fig_cmp.update_layout(height=360)
                    st.plotly_chart(fig_cmp, use_container_width=True)

        # Historical AQI comparison
        yr_a = _city_yearly(city_a)
        yr_b = _city_yearly(city_b)
        if not yr_a.empty and not yr_b.empty:
            with st.expander("📅 Historical AQI comparison by year"):
                yr_a_m = yr_a[["Year", "AQI"]].rename(columns={"AQI": city_a})
                yr_b_m = yr_b[["Year", "AQI"]].rename(columns={"AQI": city_b})
                yr_comb = yr_a_m.merge(yr_b_m, on="Year", how="outer").sort_values("Year")
                fig_hist_cmp = px.line(
                    yr_comb.melt(id_vars="Year", var_name="City", value_name="Avg AQI"),
                    x="Year", y="Avg AQI", color="City",
                    markers=True,
                    title=f"Historical AQI: {city_a} vs {city_b}",
                    color_discrete_map={city_a: "#d93025", city_b: "#1a7f54"},
                )
                fig_hist_cmp.update_layout(height=300)
                st.plotly_chart(fig_hist_cmp, use_container_width=True)

        # Data-driven explanation
        if detail:
            higher_city = detail["higher_city"]
            lower_city  = city_b if higher_city == city_a else city_a
            concs_h = {}
            if polls and not city_comp.empty:
                for p in polls:
                    col = f"Avg_{p}"
                    if col in city_comp.columns:
                        v = city_comp.loc[city_comp["City"] == higher_city, col]
                        if not v.empty and not pd.isna(v.values[0]):
                            concs_h[p] = v.values[0]
            dom_in_h = max(concs_h, key=concs_h.get) if concs_h else None

            explanation = (
                f"<strong>{higher_city}</strong> has an average AQI "
                f"<strong>{detail['aqi_diff']} points ({detail['pct_diff']}%) higher</strong> "
                f"than <strong>{lower_city}</strong>. "
            )
            if dom_in_h:
                explanation += (
                    f"The pollutant with the highest average concentration in "
                    f"{higher_city} is <strong>{dom_in_h}</strong> "
                    f"({concs_h[dom_in_h]:.2f} µg/m³). "
                )
                # Cross-city pollutant diff
                concs_l = {}
                for p in polls:
                    col = f"Avg_{p}"
                    if col in city_comp.columns:
                        v = city_comp.loc[city_comp["City"] == lower_city, col]
                        if not v.empty and not pd.isna(v.values[0]):
                            concs_l[p] = v.values[0]
                if dom_in_h in concs_l:
                    diff_c = round(concs_h[dom_in_h] - concs_l[dom_in_h], 2)
                    if diff_c > 0:
                        explanation += (
                            f"{dom_in_h} in {higher_city} is {diff_c} µg/m³ higher "
                            f"than in {lower_city}. "
                        )
            explanation += (
                "Comparison is based on dataset averages. External factors such as "
                "geography, industry mix, and meteorology are not captured here."
            )
            st.markdown(
                f'<div class="disclaimer">📊 {explanation}</div>',
                unsafe_allow_html=True,
            )

# ══════════════════════════════════════════════════════════════════════════════
# SECTION — City AQI Ranking (full table)
# ══════════════════════════════════════════════════════════════════════════════
with st.expander("🏆 Complete City AQI Ranking", expanded=False):
    fig_rank = px.bar(
        city_comp, x="City", y="Avg_AQI",
        title="Average AQI by City (sorted highest → lowest)",
        color="Avg_AQI", color_continuous_scale="RdYlGn_r", text="Avg_AQI",
    )
    fig_rank.update_layout(height=380, xaxis_tickangle=-45)
    fig_rank.update_traces(texttemplate="%{text:.0f}", textposition="outside")
    st.plotly_chart(fig_rank, use_container_width=True)
    st.dataframe(ranking, use_container_width=True, height=380)

# ══════════════════════════════════════════════════════════════════════════════
# SECTION — Download Reports
# ══════════════════════════════════════════════════════════════════════════════
st.markdown("---")
st.markdown("#### 📥 Download Reports")
insights_obj = generate_insights(df)

dl1, dl2, dl3, dl4 = st.columns(4)
with dl1:
    insights_df = insights_to_dataframe(insights_obj)
    st.download_button(
        "⬇️ Insights (CSV)",
        data=insights_df.to_csv(index=False).encode("utf-8"),
        file_name="airvision_insights.csv",
        mime="text/csv",
    )
with dl2:
    st.download_button(
        "⬇️ City Ranking (CSV)",
        data=ranking.to_csv(index=False).encode("utf-8"),
        file_name="airvision_city_ranking.csv",
        mime="text/csv",
    )
with dl3:
    if not corr_df.empty:
        st.download_button(
            "⬇️ Correlations (CSV)",
            data=corr_df.to_csv(index=False).encode("utf-8"),
            file_name="airvision_correlations.csv",
            mime="text/csv",
        )
with dl4:
    if not city_comp.empty:
        st.download_button(
            "⬇️ City Comparison (CSV)",
            data=city_comp.to_csv(index=False).encode("utf-8"),
            file_name="airvision_city_comparison.csv",
            mime="text/csv",
        )

# ══════════════════════════════════════════════════════════════════════════════
# SECTION — About AirVision India
# ══════════════════════════════════════════════════════════════════════════════
st.markdown("---")
with st.expander("ℹ️ About BREATHE_WISE", expanded=False):
    st.markdown("""
    **BREATHE_WISE – AI-Powered Air Quality Analysis and Pollution Intelligence Platform**

    BREATHE_WISE was developed with the assistance of **IBM Bob AI**. The platform processes uploaded
    air-quality datasets, maintains historical records using **SQLite** and generates meaningful
    environmental insights using **statistical analysis**.

    > *BREATHE_WISE – AI-Powered Environmental Intelligence for Understanding and Reducing Air Pollution.*

    **Platform capabilities:**
    - 🤖 **AI-Powered Development** — Built with guidance from IBM Bob AI
    - 🧠 **Intelligent Data Processing** — Automated validation, cleaning and import pipeline
    - 🔍 **Smart Pollution Intelligence** — Statistical spike detection (mean + σ thresholding)
    - 💡 **AI-Powered Insights** — Auto-generated findings from your dataset
    - 📊 **Data-Driven Environmental Intelligence** — Pearson correlation, trend analysis, comparisons
    - 📅 **Intelligent Historical Data Analysis** — Multi-year AQI trends and seasonal patterns

    **Technology:** Python · Streamlit · Pandas · NumPy · Plotly · SQLite

    *All analysis is purely statistical — no machine learning models are used.*
    """)
