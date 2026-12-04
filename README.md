# 🌬️ AirVision India – AI-Assisted Smart Air Quality Intelligence Platform

**Intelligent Air Quality Monitoring, Statistical Analysis and Pollution Insights for a Smarter, Cleaner Future.**

> *Developed with IBM Bob AI · Powered by Statistical Analysis*

A statistical data analytics dashboard for Indian city air quality, built with Streamlit and SQLite.
All analysis is purely statistical — no machine learning.

> **AI-assisted development | Statistical analytics | SQLite database | Interactive dashboard**

---

## Problem Statement

India's urban air quality crisis requires accessible, data-driven tools to understand pollution patterns.
Raw air quality datasets are large and hard to interpret without proper analytical tooling.
AirVision India was developed with the assistance of **IBM Bob AI**. The platform processes uploaded
air-quality datasets, maintains historical records using **SQLite** and generates meaningful
environmental insights using **statistical analysis**.

---

## Objectives

- Provide historical AQI trend analysis across Indian cities
- Identify seasonal and monthly pollution patterns
- Detect statistical pollution spikes without ML
- Support incremental data import with duplicate prevention
- Deliver automated insights from uploaded datasets

---

## Features

| Feature | Description |
|---|---|
| CSV Upload & Validation | Upload CPCB `city_day.csv`; validates required columns |
| Persistent Storage | SQLite database retains all historical records across sessions |
| Duplicate Prevention | `UNIQUE(City, Date)` constraint + `INSERT OR IGNORE` |
| Overview Dashboard | City AQI rankings, category distribution, monthly/yearly trends |
| City Explorer | Per-city profiles, historical trends, multi-city comparison |
| Seasonal Intelligence | Season-wise AQI patterns with pollutant breakdown |
| Pollution Detective | Statistical spike detection (mean + σ thresholding) |
| Insights & Reports | Auto-generated findings + Pearson correlation analysis |
| Data Quality | Missing values, pollutant completeness, coverage analysis |
| CSV Export | Download spike reports, rankings, correlations, quality reports |

---

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | Streamlit |
| Backend / Analytics | Python 3.10+, Pandas, NumPy |
| Database | SQLite (Python built-in `sqlite3`) |
| Visualisations | Plotly Express & Graph Objects |
| Statistical Methods | Mean, Median, Std Dev, Pearson Correlation, IQR, Z-score thresholding |

---

## Project Architecture

```
AIR_VISION/
│
├── app.py                      ← Streamlit entry point, CSV upload, session management
│
├── data/
│   └── AirVision.db            ← SQLite database (auto-created at runtime; not in git)
│                                 city_day.csv is NOT included — supply it yourself (see below)
│
├── utils/
│   ├── database.py             ← Database layer: init, import, load, status (sqlite3 only here)
│   ├── data_loader.py          ← CSV loading, validation, preprocessing, session helpers
│   ├── data_cleaning.py        ← Missing value reports, completeness, coverage analysis
│   └── analytics.py            ← All analytics: city, seasonal, correlations, spikes, insights
│
├── pages/
│   ├── Overview.py             ← Page 1: Overview Dashboard
│   ├── City_Explorer.py        ← Page 2: City Explorer & Comparison
│   ├── Seasonal_Intelligence.py← Page 3: Seasonal Analysis
│   ├── Pollution_Detective.py  ← Page 4: Statistical Spike Detection
│   ├── Insights_Reports.py     ← Page 5: Auto-insights & Downloads
│   └── Data_Quality.py         ← Page 6: Data Quality Report
│
├── requirements.txt
├── README.md
└── .gitignore
```

---

## Database Workflow

1. **On startup** — `init_db()` runs `CREATE TABLE IF NOT EXISTS`, ensuring the schema exists.
2. **Auto-restore** — If the database already has records, `get_session_data()` loads them into session state automatically. No CSV upload needed after the first run.
3. **On CSV upload** — Records are inserted via `INSERT OR IGNORE`. Existing `(City, Date)` pairs are skipped.
4. **Persistence** — The SQLite file `data/AirVision.db` persists across all application restarts.
5. **Transaction safety** — Inserts use explicit `BEGIN / COMMIT / ROLLBACK` to prevent partial writes.

---

## CSV Processing Workflow

```
Upload CSV
    │
    ├── load_csv()          → pd.read_csv()
    ├── validate_dataframe()→ Check for City, Date, AQI columns
    ├── preprocess()        → Parse dates, coerce numerics, drop invalid dates,
    │                         remove within-file duplicates, derive AQI_Bucket/Season
    ├── import_dataframe()  → INSERT OR IGNORE into SQLite (transaction + rollback)
    └── load_from_db()      → Reload full DB into session (new + existing merged)
```

Upload summary shows: **CSV Rows / Inserted / Duplicates Skipped / Invalid Rows**

---

## How to Run

### Prerequisites

- Python 3.10 or higher
- pip

### Install dependencies

```bash
pip install -r requirements.txt
```

### Run the application

```bash
streamlit run app.py
```

### Supplying the dataset (required on first use)

> ⚠️ **`city_day.csv` is not included in this repository.** You must obtain and supply the dataset yourself.

**How to get it:**
- Download the official **CPCB (Central Pollution Control Board) `city_day.csv`** from [Kaggle — Air Quality Data in India](https://www.kaggle.com/datasets/rohanrao/air-quality-data-in-india) or directly from [data.gov.in](https://data.gov.in/).

**How to load it into the application:**
1. Run the application: `streamlit run app.py`
2. Use the **sidebar file uploader** ("Upload city_day.csv") to select your file
3. The app validates, cleans, and imports the records into `data/AirVision.db`
4. All 6 dashboard pages activate immediately

You do **not** need to place the CSV in the `data/` folder — uploading through the UI is sufficient. If you do place it in `data/`, it will be excluded from git commits by `.gitignore`.

### Subsequent runs

The database persists automatically. You do not need to re-upload the CSV after the first import.
Navigate directly to any page — data is restored automatically from `data/AirVision.db`.

---

## Dataset Requirements

> **The dataset is not bundled with this project.** Obtain `city_day.csv` from the CPCB or Kaggle (see [Supplying the dataset](#supplying-the-dataset-required-on-first-use) above) and import it through the application's upload interface.

Your CSV must contain these columns:

| Column | Required | Description |
|---|---|---|
| `City` | ✅ | City name |
| `Date` | ✅ | Date of observation (YYYY-MM-DD) |
| `AQI` | ✅ | Air Quality Index value |
| `PM2.5`, `PM10` | Optional | Particulate matter |
| `NO`, `NO2`, `NOx`, `NH3` | Optional | Nitrogen compounds |
| `CO`, `SO2`, `O3` | Optional | Other gas pollutants |
| `Benzene`, `Toluene`, `Xylene` | Optional | VOC measurements |
| `AQI_Bucket` | Optional | Auto-derived if absent |

The official CPCB `city_day.csv` dataset is fully supported.

---

## Statistical Methods

| Technique | Used in |
|---|---|
| Mean, Median | City profiles, rankings, seasonal summaries |
| Standard Deviation | Spike detection threshold (mean + N×σ) |
| Pearson Correlation | Pollutant–AQI correlation analysis |
| Percentage change | Trend comparisons |
| Frequency distribution | AQI category breakdown |
| Seasonal grouping | Monsoon, Winter, Summer, Post-Monsoon analysis |

> This project does **not** use machine learning models, Isolation Forest, or any ML library.

---

## Known Limitations

- 100% NULL pollutant columns (`NO`, `NOx`, `NH3`, `Benzene`, `Toluene`, `Xylene`) indicate the source CSV did not include those measurements — the schema supports them and they will fill on the next upload.
- The application does not perform real-time data collection or API-based retrieval.
- Anomaly detection is per-city relative — a spike in a clean city may be flagged at an AQI that is normal for a polluted city.

---

---

## About

AirVision India was developed with the assistance of **IBM Bob AI**. The platform processes uploaded air-quality datasets, maintains historical records using SQLite and generates meaningful environmental insights using statistical analysis.

**Platform identity:** AI-Assisted Development | Statistical Analytics | SQLite Database | Interactive Dashboard

*AirVision India v1.2 — IBM SkillsBuild Data Analytics Workshop · Developed with IBM Bob AI*
