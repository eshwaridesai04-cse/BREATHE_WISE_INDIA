# AeroScope India — Project Description

## Overview

**AeroScope India** is the technical/academic presentation identity for the AirVision India air quality analytics platform. It is built with Python and Streamlit, and uses CPCB daily air quality data to deliver precision atmospheric analytics, pollutant correlation studies and environmental trend intelligence across Indian cities.

This identity is suited for: **academic conferences, engineering college project reviews, technical reports, and research poster presentations**.

## Full Platform Description

AeroScope India was developed with the assistance of **IBM Bob AI**. The platform processes uploaded air-quality datasets, maintains historical records using **SQLite** and generates meaningful environmental insights using **statistical analysis**.

The platform positions itself as an atmospheric intelligence tool — going beyond simple charting to provide pollutant–AQI association analysis (Pearson and Spearman), per-city spike detection using statistical thresholding, CPCB sub-index-based what-if scenarios, and OLS-driven trend projections.

## What This Platform Does

| Capability | Description |
|---|---|
| **Atmospheric Data Ingestion** | Validates, cleans and imports CPCB CSV datasets with cross-upload duplicate prevention |
| **Pollutant Concentration Analytics** | City-level and cross-city average, median and distribution for 12 pollutant parameters |
| **Spike Detection Engine** | Per-city relative anomaly detection: AQI > city_mean + σ × threshold |
| **Correlation Analysis** | Pearson and Spearman correlation between individual pollutants and AQI index |
| **Seasonal Pattern Analysis** | Four-season Indian calendar split with pollutant and AQI breakdown |
| **Trend Projection** | OLS slope + 3-month moving average → 6-month AQI projection |
| **What-If Modelling** | CPCB sub-index formula applied to hypothetical concentration reductions |
| **Automated Intelligence Reports** | City, season, month and pollutant findings auto-generated from dataset |

## Dashboard Modules

1. **Overview** — National summary: KPIs, city ranking, AQI category distribution, temporal trends
2. **City Explorer** — Single-city profile + multi-city pollutant comparison
3. **Seasonal Intelligence** — Season-wise AQI and pollutant analysis with calendar bands
4. **Pollution Detective** — Statistical spike detection with adjustable σ sensitivity
5. **Insights & Reports** — Deep-dive expanders, pairwise city comparison, projection charts, CSV downloads
6. **Data Quality** — Completeness, missing values, pollutant availability, limitations

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | Streamlit ≥ 1.32 |
| Data Processing | Pandas ≥ 2.0 |
| Numerical Computing | NumPy ≥ 1.26 |
| Visualisation | Plotly Express + Graph Objects ≥ 5.20 |
| Database | SQLite3 (Python stdlib) |
| Language | Python 3.10+ |
| Development Assistance | IBM Bob AI |

## Important Disclaimer

> All analysis in AeroScope India is **purely statistical**. No machine learning algorithms, trained models or AI inference engines are used. The platform uses statistical aggregations (mean, standard deviation, OLS regression, Pearson/Spearman correlation) on user-uploaded datasets. IBM Bob AI assisted in development — not in runtime analysis.
