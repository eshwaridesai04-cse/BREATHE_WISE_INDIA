# AirVision India — Project Description

## Overview

**AirVision India** is an AI-assisted, statistical data analytics platform for Indian city air quality, built with Python and Streamlit. The platform ingests CPCB daily air quality data via CSV upload, persists records in a SQLite database, and delivers interactive visualisations, pollution intelligence and actionable statistical insights across a six-page dashboard.

## Full Platform Description

AirVision India was developed with the assistance of **IBM Bob AI**. The platform processes uploaded air-quality datasets, maintains historical records using **SQLite** and generates meaningful environmental insights using **statistical analysis**.

Air quality in Indian cities is a critical public health concern. AirVision India transforms raw, large-scale CPCB datasets into accessible, evidence-based analytical dashboards — enabling city-level comparisons, seasonal pattern detection, pollutant correlation analysis, and statistical AQI trend projections.

## What This Platform Does

| Capability | Description |
|---|---|
| **Intelligent Data Processing** | Validates, cleans and imports uploaded CSV datasets with duplicate prevention |
| **Smart Pollution Intelligence** | Detects statistically significant AQI spikes using mean + standard deviation thresholding |
| **AI-Assisted Insights** | Automatically generates key findings — most polluted city, season, month and pollutant correlator |
| **Data-Driven Environmental Intelligence** | Pearson and Spearman correlation analysis between pollutants and AQI |
| **Intelligent Historical Data Analysis** | Multi-year AQI trends, year-on-year percentage change, seasonal comparisons |
| **Statistical AQI Projection** | 6-month OLS trend projection with 3-month moving average smoothing |
| **What-If Scenarios** | Hypothetical AQI under 10%, 20%, 30% pollutant reductions using CPCB sub-index breakpoints |
| **Actionable Recommendations** | Pollution reduction actions per dominant pollutant |

## Dashboard Pages

1. **Overview Dashboard** — National KPIs, city ranking, AQI category distribution, monthly and yearly trends
2. **City Explorer** — Per-city pollution profile and multi-city comparison
3. **Seasonal Intelligence** — Four-season AQI analysis with pollutant breakdown
4. **Pollution Detective** — Statistical spike detection with adjustable σ threshold
5. **Insights & Reports** — Automated findings, deep-dives, projections, downloads
6. **Data Quality** — Dataset health, missing values, pollutant completeness, coverage

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | Streamlit ≥ 1.32 |
| Data Processing | Pandas ≥ 2.0 |
| Numerical Computing | NumPy ≥ 1.26 |
| Visualisation | Plotly ≥ 5.20 |
| Database | SQLite3 (Python stdlib) |
| Language | Python 3.10+ |
| Development Assistance | IBM Bob AI |

## Important Disclaimer

> All analysis in AirVision India is **purely statistical**. No machine learning algorithms, trained models or AI inference engines are used. The platform uses statistical aggregations (mean, median, standard deviation, Pearson correlation, OLS linear regression) on uploaded datasets. IBM Bob AI assisted in development — not in runtime analysis.
