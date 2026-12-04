# BreatheWise India — Project Description

## Overview

**BreatheWise India** is the public-health and citizen-engagement presentation identity for the AirVision India air quality analytics platform. It is built with Python and Streamlit, and transforms CPCB daily air quality data into accessible, understandable insights about the air that millions of Indians breathe every day.

This identity is suited for: **hackathons, public health conferences, civic-tech competitions, environmental NGO presentations, and social-impact project showcases**.

## Full Platform Description

BreatheWise India was developed with the assistance of **IBM Bob AI**. The platform processes uploaded air-quality datasets, maintains historical records using **SQLite** and generates meaningful environmental insights using **statistical analysis**.

Air quality directly affects respiratory health, cardiovascular function and quality of life. BreatheWise India empowers users — citizens, policymakers, researchers and educators — to understand city-wise pollution levels, identify the worst months and seasons, track multi-year changes, and explore what targeted pollutant reductions would mean for the AQI they breathe.

## What This Platform Does

| Capability | Description |
|---|---|
| **Know Your Air** | City-level AQI summary, AQI category breakdown (Good → Severe) |
| **Seasonal Patterns** | Discover which season and month produce the worst air quality |
| **Pollution Spikes** | Identify statistically abnormal pollution days per city |
| **City Comparisons** | Compare any two Indian cities on AQI and pollutant levels |
| **Historical Trends** | Track year-on-year improvement or deterioration in air quality |
| **Future Projections** | Statistical 6-month AQI trend estimate (OLS + moving average) |
| **What-If Scenarios** | See how AQI changes if specific pollutants were reduced by 10–30% |
| **Actionable Recommendations** | Practical pollution-reduction actions per dominant pollutant |

## Dashboard Sections

1. **Overview** — National air quality picture at a glance
2. **City Explorer** — Deep-dive into any city's air quality profile
3. **Seasonal Intelligence** — How Indian seasons shape pollution patterns
4. **Pollution Detective** — Find the worst pollution spikes in the data
5. **Insights & Reports** — Key findings, comparisons, projections and downloads
6. **Data Quality** — Understand your dataset's coverage and completeness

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

> All analysis in BreatheWise India is **purely statistical**. No machine learning algorithms, trained models or AI inference engines are used. The platform uses statistical aggregations (mean, standard deviation, OLS regression, Pearson correlation) on user-uploaded datasets. IBM Bob AI assisted in development — not in runtime analysis.

## Impact Statement

> Every breath counts. BreatheWise India does not just display data — it contextualises it, identifies patterns, and provides evidence for the conversations and decisions that lead to cleaner air.
