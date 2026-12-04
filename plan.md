# AirVision India – Project Planning Document

**AirVision India – AI-Assisted Smart Air Quality Intelligence Platform**
*Developed with IBM Bob AI · Powered by Statistical Analysis*

> This document was produced by inspecting the actual, working project codebase.
> Every feature, function name, and architectural detail is grounded in real source files.
> Planned but not-yet-implemented items are explicitly labelled **[PLANNED]**.

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Problem Statement](#2-problem-statement)
3. [Objectives](#3-objectives)
4. [Technology Stack](#4-technology-stack)
5. [Project Architecture](#5-project-architecture)
6. [Complete Project Workflow](#6-complete-project-workflow)
7. [Phase-wise Development Plan](#7-phase-wise-development-plan)
8. [Timeline and Milestones](#8-timeline-and-milestones)
9. [Statistical Methods](#9-statistical-methods)
10. [Database Design](#10-database-design)
11. [Dashboard Modules](#11-dashboard-modules)
12. [Testing and Verification](#12-testing-and-verification)
13. [Deployment Plan](#13-deployment-plan)
14. [Screenshot Checklist](#14-screenshot-checklist)
15. [Current Project Status](#15-current-project-status)
16. [Future Scope](#16-future-scope)
17. [Final Deliverables](#17-final-deliverables)

---

## 1. Project Overview

| Field | Detail |
|---|---|
| **Project Name** | AirVision India – AI-Assisted Smart Air Quality Intelligence Platform |
| **Domain** | Environmental Data Analytics |
| **Platform** | Web Application (Streamlit) |
| **Language** | Python 3.10+ |
| **Database** | SQLite (`data/AirVision.db`) |
| **Data Source** | CPCB `city_day.csv` (uploaded via UI) |
| **Development Assistance** | IBM Bob AI |
| **Analysis Type** | 100% Statistical — no machine learning |
| **Version** | v1.2 |
| **Context** | IBM SkillsBuild Data Analytics Workshop / Engineering College Project |

AirVision India is a fully functional, multi-page Streamlit data analytics dashboard for Indian city air quality. It accepts user-uploaded CPCB datasets, persists records in a SQLite database, and provides interactive visualisations, statistical insights, and pollution intelligence across six dedicated dashboard pages.

---

## 2. Problem Statement

India's urban air quality crisis is among the most severe in the world. Major cities regularly record AQI values in the "Very Poor" and "Severe" categories, posing significant public health risks. Despite the availability of official CPCB monitoring data, there is a lack of accessible, interactive analytical tools that allow non-experts to explore pollution patterns, identify seasonal trends, detect abnormal pollution events, and compare city-level performance over time.

**Key challenges addressed by this project:**
- Raw air quality CSV datasets are large and difficult to interpret without tooling
- Existing tools rarely combine persistent historical storage with interactive exploration
- City-to-city and season-to-season comparisons require custom aggregation that the average analyst cannot do without programming
- Statistical pollution spike detection requires domain knowledge that is not surfaced in standard dashboards

---

## 3. Objectives

| # | Objective | Status |
|---|---|---|
| 1 | Provide historical AQI trend analysis across Indian cities | ✅ Implemented |
| 2 | Identify seasonal and monthly pollution patterns | ✅ Implemented |
| 3 | Detect statistical pollution spikes without ML | ✅ Implemented |
| 4 | Support incremental data import with duplicate prevention | ✅ Implemented |
| 5 | Deliver automated insights from uploaded datasets | ✅ Implemented |
| 6 | Provide city-to-city comparison with pollutant breakdown | ✅ Implemented |
| 7 | Offer statistical AQI trend projection (not ML prediction) | ✅ Implemented |
| 8 | Provide what-if pollution reduction scenario analysis | ✅ Implemented |
| 9 | Expose downloadable CSV reports for all analytical outputs | ✅ Implemented |
| 10 | Maintain data quality visibility and coverage reporting | ✅ Implemented |

---

## 4. Technology Stack

| Component | Technology | Version Constraint | Source File |
|---|---|---|---|
| Frontend Framework | Streamlit | `>=1.32.0` | `requirements.txt` |
| Data Processing | Pandas | `>=2.0.0` | `requirements.txt` |
| Numerical Computing | NumPy | `>=1.26.0` | `requirements.txt` |
| Visualisation | Plotly Express + Graph Objects | `>=5.20.0` | `requirements.txt` |
| Database | SQLite3 (Python built-in) | stdlib | `utils/database.py` |
| Language | Python | 3.10+ | Architecture |
| Version Control | Git | — | `.gitignore` |

**No machine learning libraries** (scikit-learn, TensorFlow, PyTorch, etc.) are present in the project. All analytics are achieved with Pandas, NumPy, and pure Python arithmetic.

---

## 5. Project Architecture

### 5.1 Folder Structure (Actual)

```
AIR_VISION/
│
├── app.py                       ← Streamlit entry point, CSV upload, session management
│
├── data/
│   └── AirVision.db             ← SQLite database (auto-created; excluded from git)
│
├── utils/
│   ├── database.py              ← Pure SQLite layer: init_db, import_dataframe,
│   │                              load_all, db_status, db_exists_and_has_data
│   ├── data_loader.py           ← CSV loading, validation, preprocess, session helpers
│   ├── data_cleaning.py         ← Missing-value report, completeness, coverage, dimensions
│   └── analytics.py             ← All analytics: city, seasonal, correlations,
│                                  spikes, insights, forecast, what-if, recommendations
│
├── pages/
│   ├── Overview.py              ← Page 1: Overview Dashboard
│   ├── City_Explorer.py         ← Page 2: City Explorer & Comparison
│   ├── Seasonal_Intelligence.py ← Page 3: Seasonal Analysis
│   ├── Pollution_Detective.py   ← Page 4: Statistical Spike Detection
│   ├── Insights_Reports.py      ← Page 5: Auto-insights, City Comparison, Downloads
│   └── Data_Quality.py          ← Page 6: Data Quality Report
│
├── requirements.txt
├── README.md
├── plan.md                      ← This document
└── .gitignore
```

### 5.2 Mermaid Architecture Diagram

```mermaid
graph TD
    A[User Browser] -->|HTTP| B[Streamlit app.py]
    B --> C[Sidebar: CSV Upload]
    B --> D[utils/data_loader.py]
    D -->|load_csv| E[pd.read_csv]
    D -->|validate_dataframe| F{Required columns?}
    F -->|No| G[st.error - upload rejected]
    F -->|Yes| H[preprocess - dates, numerics, season, AQI_Bucket]
    H --> I[utils/database.py import_dataframe]
    I -->|INSERT OR IGNORE| J[(SQLite: data/AirVision.db)]
    J -->|load_all + preprocess| K[session_state df]
    K --> L[pages/Overview.py]
    K --> M[pages/City_Explorer.py]
    K --> N[pages/Seasonal_Intelligence.py]
    K --> O[pages/Pollution_Detective.py]
    K --> P[pages/Insights_Reports.py]
    K --> Q[pages/Data_Quality.py]
    P -->|analytics.py| R[Statistical Outputs]
    R --> S[Plotly Charts]
    R --> T[CSV Downloads]
```

---

## 6. Complete Project Workflow

### 6.1 Data Processing Flowchart

```mermaid
flowchart LR
    A([Upload CSV]) --> B[load_csv]
    B --> C[validate_dataframe\nCheck City, Date, AQI]
    C --> D[preprocess\nParse dates\nCoerce numerics\nDerive Year Month Season AQI_Bucket\nDrop invalid dates\nDrop within-file duplicates]
    D --> E[import_dataframe\nINSERT OR IGNORE\nTransaction + Rollback]
    E --> F[(SQLite AirVision.db)]
    F --> G[load_from_db\nload_all + preprocess]
    G --> H[session_state df]
    H --> I[Statistical Analytics\nutils/analytics.py]
    I --> J[Interactive Dashboard\n6 Pages]
    J --> K[Insights + Downloads]
```

### 6.2 Session Restoration on Page Navigation

When a user navigates directly to any page (without visiting Home first), `get_session_data()` in `data_loader.py` automatically calls `_try_autoload_from_db()`, which loads all records from SQLite into session state. This means no re-upload is needed after the first import.

### 6.3 CSV Upload Summary Output

After every CSV upload, the application displays:

| Metric | Source |
|---|---|
| CSV Rows | Total rows in uploaded file |
| Inserted | Rows successfully written to DB |
| Duplicates Skipped | Rows with existing (City, Date) in DB |
| Invalid Rows | Rows dropped due to unparseable dates |

---

## 7. Phase-wise Development Plan

### Phase 1 – Project Ideation and Problem Identification ✅

**Problem:** India's urban air quality crisis requires accessible, data-driven tools to understand pollution patterns. CPCB publishes daily AQI measurements for major cities, but interpreting this raw data requires analytical tooling that most citizens and policymakers do not have.

**Research Questions:**
1. Which Indian cities consistently record the highest average AQI?
2. Which months and seasons see the worst pollution?
3. Which pollutants correlate most strongly with elevated AQI?
4. Can statistical thresholding identify genuine pollution spikes without ML?
5. What would hypothetical pollutant reductions mean for the AQI index?

**Expected Outcomes:**
- Interactive, evidence-based pollution dashboard
- City-wise, seasonal, and temporal AQI insights
- Actionable pollution reduction recommendations grounded in data

---

### Phase 2 – Dataset Collection and Understanding ✅

**Dataset:** CPCB `city_day.csv` — available from Kaggle (Air Quality Data in India) and data.gov.in

**CSV Structure:**

| Column | Type | Required | Notes |
|---|---|---|---|
| `City` | TEXT | ✅ Required | Indian city name |
| `Date` | DATE | ✅ Required | YYYY-MM-DD format |
| `AQI` | REAL | ✅ Required | Air Quality Index |
| `AQI_Bucket` | TEXT | Optional | Auto-derived if absent |
| `PM2.5` | REAL | Optional | Fine particulate matter |
| `PM10` | REAL | Optional | Coarse particulate matter |
| `NO` | REAL | Optional | Nitric oxide |
| `NO2` | REAL | Optional | Nitrogen dioxide |
| `NOx` | REAL | Optional | Nitrogen oxides |
| `NH3` | REAL | Optional | Ammonia |
| `CO` | REAL | Optional | Carbon monoxide |
| `SO2` | REAL | Optional | Sulphur dioxide |
| `O3` | REAL | Optional | Ozone |
| `Benzene` | REAL | Optional | Volatile organic compound |
| `Toluene` | REAL | Optional | Volatile organic compound |
| `Xylene` | REAL | Optional | Volatile organic compound |

**Defined in:** `utils/data_loader.py` — `REQUIRED_COLUMNS`, `OPTIONAL_POLLUTANTS`

**AQI Categories (CPCB standard):**

| Range | Category |
|---|---|
| 0 – 50 | Good |
| 51 – 100 | Satisfactory |
| 101 – 200 | Moderate |
| 201 – 300 | Poor |
| 301 – 400 | Very Poor |
| > 400 | Severe |

**Implemented in:** `utils/data_loader.py` — `aqi_to_bucket()`

---

### Phase 3 – Data Processing and Cleaning ✅

**Functions implemented in `utils/data_loader.py` and `utils/data_cleaning.py`:**

| Step | Function | Action |
|---|---|---|
| Load CSV | `load_csv(uploaded_file)` | `pd.read_csv()` with error handling |
| Validate | `validate_dataframe(df)` | Checks for City, Date, AQI columns |
| Parse dates | Inside `preprocess()` | `pd.to_datetime(errors='coerce')` → drops NaT rows |
| Coerce numerics | Inside `preprocess()` | `pd.to_numeric(errors='coerce')` for AQI and all pollutants |
| Derive columns | Inside `preprocess()` | Year, Month, MonthName, Season derived from Date |
| Season mapping | `SEASON_MAP` dict | Dec–Feb = Winter; Mar–May = Summer; Jun–Sep = Monsoon; Oct–Nov = Post-Monsoon |
| Intra-file deduplication | Inside `preprocess()` | `df.drop_duplicates()` |
| AQI_Bucket derivation | Inside `preprocess()` | `aqi_to_bucket()` applied if column absent |
| Missing value report | `missing_value_report(df)` | Per-column null count and percentage |
| Pollutant completeness | `pollutant_completeness(df)` | Per-pollutant available/filled/% |
| Duplicate check | `duplicate_report(df)` | Pre-dedup duplicate row count |
| Dimensions | `dataset_dimensions(df)` | Row, column, column name summary |
| Date coverage | `date_coverage(df)` | Date range, total days, years list |
| City coverage | `city_coverage(df)` | Total cities, city list |

---

### Phase 4 – Database Design and Integration ✅

**Database file:** `data/AirVision.db` (SQLite, auto-created on first run)

**Table schema (from `utils/database.py` → `init_db()`):**

```sql
CREATE TABLE IF NOT EXISTS air_quality_records (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    City       TEXT    NOT NULL,
    Date       TEXT    NOT NULL,
    AQI        REAL,
    AQI_Bucket TEXT,
    PM2_5      REAL,
    PM10       REAL,
    NO         REAL,
    NO2        REAL,
    NOx        REAL,
    NH3        REAL,
    CO         REAL,
    SO2        REAL,
    O3         REAL,
    Benzene    REAL,
    Toluene    REAL,
    Xylene     REAL,
    UNIQUE (City, Date)
);
```

> Note: `PM2.5` is stored as `PM2_5` to avoid dot notation in SQL identifiers. The column mapping is reversed on load (`_COL_MAP_REV`).

**Key database operations:**

| Function | SQL | Purpose |
|---|---|---|
| `init_db()` | `CREATE TABLE IF NOT EXISTS …` | Schema initialisation (safe to call repeatedly) |
| `import_dataframe(df)` | `INSERT OR IGNORE INTO … VALUES (?)` | Parameterised bulk insert with duplicate skip |
| `load_all()` | `SELECT * FROM air_quality_records ORDER BY City, Date` | Full database read |
| `db_status()` | `SELECT COUNT(*), COUNT(DISTINCT City), MIN(Date), MAX(Date)` | Summary statistics |
| `db_exists_and_has_data()` | `SELECT COUNT(*)` | Quick boolean check for auto-restore |

**Transaction safety:** All inserts use explicit `BEGIN / COMMIT / ROLLBACK` to prevent partial writes.

**Connection settings:** `timeout=30`, `check_same_thread=False`, `PRAGMA busy_timeout=30000`

**Git exclusion:** `data/*.db`, `data/*.db-shm`, `data/*.db-wal` are excluded via `.gitignore`

---

### Phase 5 – Statistical Data Analytics ✅

> **Important distinction:** All techniques listed here are purely statistical. No machine learning algorithms, trained models, or probabilistic classifiers are used anywhere in this project.

**All analytics implemented in `utils/analytics.py`:**

#### 5a. Descriptive Statistics

| Technique | Function | Applied to |
|---|---|---|
| Mean | `city_aqi_ranking()`, `city_pollutant_profile()`, `monthly_overall_trend()`, `yearly_overall_trend()` | City AQI averages, pollutant averages, trend series |
| Median | `city_aqi_ranking()`, `city_pollution_comparison()` | City AQI median alongside mean |
| Standard Deviation | `detect_spikes()` | Per-city spike threshold = mean + σ × multiplier |
| Count | Throughout all groupby calls | Record counting per city/season/month/year |
| Percentage Change | Inside `_city_yearly()`, `yearly_overall_trend()` | Year-on-year AQI change |

#### 5b. Correlation Analysis

| Technique | Function | Applied to |
|---|---|---|
| Pearson Correlation | `pollutant_aqi_correlation()` | Each pollutant vs AQI (requires ≥10 valid pairs) |
| Pearson + Spearman | `pollutant_contribution_analysis()` | Full dual-method pollutant–AQI association |

#### 5c. Seasonal and Temporal Analysis

| Technique | Function | Applied to |
|---|---|---|
| Seasonal grouping | `seasonal_aqi()`, `seasonal_pollutants()`, `city_seasonal_aqi()` | 4-season Indian calendar split |
| Monthly grouping | `monthly_overall_trend()`, `city_monthly_pattern()` | 12-month AQI pattern |
| Yearly grouping | `yearly_overall_trend()` | Year-on-year AQI trend |
| Year-Month trend | `city_aqi_trend()` | Historical monthly AQI per city |

#### 5d. Statistical Spike Detection

| Technique | Function | Detail |
|---|---|---|
| Mean + N×σ thresholding | `detect_spikes(threshold_sigma=2.0)` | Per-city relative: spike flagged if AQI > city_mean + σ×threshold |
| Spike context window | `spike_context(window=7)` | ±7-day AQI window around each detected spike |
| Spike summary stats | `spike_summary_stats()` | Total spikes, cities affected, max AQI, avg spike AQI |

**Note:** IQR-based outlier detection is **not implemented**. The project uses mean + standard deviation thresholding exclusively.

#### 5e. Statistical Trend Projection

| Technique | Function | Detail |
|---|---|---|
| OLS Linear Regression | `_linear_trend_slope()`, `aqi_trend_forecast()` | Slope estimated on last 12 monthly observations |
| 3-Month Moving Average | `aqi_trend_forecast()` | `rolling(3, min_periods=1).mean()` as smoothing baseline |
| Trend Classification | Inside `aqi_trend_forecast()` | slope > 0.5 = increasing; slope < -0.5 = decreasing; else stable |

> **This is a statistical estimate — not a machine learning prediction.** The projection extends the OLS trend line using the MA3 seed value.

#### 5f. What-If Reduction Scenarios

| Technique | Function | Detail |
|---|---|---|
| CPCB Sub-index calculation | `_sub_index()` | Official Indian AQI breakpoints for PM2.5, PM10, NO2, SO2, CO, O3, NH3 |
| Scenario AQI estimation | `whatif_reduction_analysis()` | Hypothetical AQI if all pollutants reduced by 10%, 20%, 30% |
| Dominant pollutant identification | Inside `whatif_reduction_analysis()` | Pollutant with highest sub-index = dominant |

#### 5g. City Comparison

| Technique | Function | Detail |
|---|---|---|
| Pairwise AQI comparison | `city_comparison_detail()` | Absolute diff + % diff between any two cities |
| Multi-city pollutant matrix | `city_pollution_comparison()` | Avg AQI + avg of each pollutant per city, sorted by AQI |

---

### Phase 6 – Dashboard Development ✅

Six Streamlit pages, each using `get_session_data()` with automatic DB auto-restore.

#### Page 1: Overview Dashboard (`pages/Overview.py`)

**Purpose:** High-level summary across all cities and time periods.

**Filters:** Multi-select Year, Multi-select City

**KPI Cards:** Average AQI, Total Observations, Cities Analysed, Highest AQI City

**Charts:**
- Horizontal bar: Top 20 cities by average AQI (colour-scaled RdYlGn_r)
- Pie chart: AQI category share
- Bar chart: AQI category count
- Line chart: Monthly average AQI trend (all years, selected cities)
- Line chart: Yearly average AQI trend

**Analytics:** `city_aqi_ranking()`, `aqi_category_distribution()`, `monthly_overall_trend()`, `yearly_overall_trend()`

---

#### Page 2: City Explorer (`pages/City_Explorer.py`)

**Purpose:** Per-city deep-dive and optional multi-city comparison.

**Primary city selection:** Selectbox
**Comparison cities:** Multi-select (optional)

**Sections:**
- Pollution profile KPI cards (AQI + pollutant averages)
- Historical AQI trend (line chart, monthly resolution, `city_aqi_trend()`)
- Monthly pollution pattern (bar chart, `city_monthly_pattern()`)
- AQI category distribution pie (`aqi_category_distribution()`)
- Average pollutant levels bar chart
- City comparison: multi-city monthly AQI line chart
- City comparison: average AQI bar chart
- Pollutant average comparison table

---

#### Page 3: Seasonal Intelligence (`pages/Seasonal_Intelligence.py`)

**Purpose:** Seasonal AQI patterns across India's four seasons.

**Season definitions displayed:** Winter (Dec–Feb), Summer (Mar–May), Monsoon (Jun–Sep), Post-Monsoon (Oct–Nov)

**Sections:**
- Seasonal KPI cards (average AQI per season)
- Best/worst season info banner (`st.info`)
- Seasonal AQI bar + pie charts
- Monthly AQI bar chart with season-band overlays (vrect)
- Seasonal pollutant comparison bar chart (per-pollutant selectbox)
- Seasonal pollutant summary table
- City-wise seasonal comparison grouped bar chart

**Analytics:** `seasonal_aqi()`, `seasonal_pollutants()`, `city_seasonal_aqi()`, `monthly_overall_trend()`

---

#### Page 4: Pollution Detective (`pages/Pollution_Detective.py`)

**Purpose:** Statistical spike detection using mean + σ thresholding.

**Controls:** σ slider (1.0–4.0, default 2.0), city filter, year filter

**Methodology box:** Visible explanation of per-city relative thresholding with causation disclaimer

**Sections:**
- KPI summary: total spikes, cities affected, max AQI spike, avg spike AQI
- City spike distribution bar chart (top 20)
- Histogram of spike AQI values
- Monthly spike distribution bar chart
- Detailed spike records table (adjustable row count slider)
- CSV download: spike report
- Single-city spike context (±7-day window, top 5 spikes) — only when city is selected

**Analytics:** `detect_spikes()`, `spike_summary_stats()`, `spike_context()`

---

#### Page 5: Insights & Reports (`pages/Insights_Reports.py`)

**Purpose:** Automated findings, deep-dive expanders, city comparison, downloads, About section.

**Top section:** Four compact finding cards (Most Polluted City, Least Polluted City, Most Polluted Month, Cleanest Month)

**Expanders (4 deep-dive sections):**
1. Most Polluted City — headline metrics, story narrative, pollutant comparison chart, historical year chart, OLS trend line, 6-month projection, what-if scenarios, recommendations
2. Least Polluted City — equivalent analysis
3. Most Polluted Month — story, monthly bar chart, year-wise breakdown, what-if scenarios
4. Cleanest Month — story, monthly bar chart, year-wise breakdown

**Additional sections:**
- Historical Year-wise AQI Comparison (all cities) — bar + OLS trend, YoY table, pollutant-by-year chart
- Pollutant–AQI Statistical Association — Pearson correlation bar + scatter
- Top 10 Most Polluted Days — sortable table with pollutant columns
- Pairwise City Comparison — selectbox A/B, AQI diff metrics, pollutant grouped bar, historical line chart
- Complete City AQI Ranking — full bar chart + dataframe
- Download Reports — CSV buttons for Insights, City Ranking, Correlations, City Comparison
- About AirVision India expander — IBM Bob AI credit, platform capabilities, technology

**Analytics used:** `generate_insights()`, `city_aqi_ranking()`, `monthly_overall_trend()`, `yearly_overall_trend()`, `pollutant_aqi_correlation()`, `whatif_reduction_analysis()`, `city_pollution_comparison()`, `city_comparison_detail()`, `aqi_trend_forecast()`, `generate_recommendations()`

---

#### Page 6: Data Quality (`pages/Data_Quality.py`)

**Purpose:** Dataset health check, missing values, coverage, limitations.

**KPI Cards:** Total Rows, Columns, Cities, Days Covered

**Sections:**
- Date range info and years list
- Cities in dataset info banner
- Available columns table (required vs optional/derived, present/absent)
- Missing value analysis — table + horizontal bar chart (Missing % by column)
- Pollutant completeness — table + horizontal bar chart
- Records per city — bar chart + table
- Dataset limitations — 7 documented limitation cards
- Download Data Quality Report (CSV)

**Analytics:** `missing_value_report()`, `pollutant_completeness()`, `dataset_dimensions()`, `date_coverage()`, `city_coverage()`

---

### Phase 7 – Pollution Intelligence and Insights ✅

All the following insights are dynamically computed at runtime from the uploaded dataset. No hardcoded values exist.

| Insight | Implementation | Function |
|---|---|---|
| Most Polluted City | Auto-generated finding card + deep-dive expander | `city_aqi_ranking()` → `iloc[0]` |
| Least Polluted City | Auto-generated finding card + deep-dive expander | `city_aqi_ranking()` → `iloc[-1]` |
| Most Polluted Month | Auto-generated finding card + deep-dive expander | `monthly_overall_trend()` → `idxmax()` |
| Cleanest Month | Auto-generated finding card + deep-dive expander | `monthly_overall_trend()` → `idxmin()` |
| Most Polluted Season | Seasonal Intelligence KPI + info banner | `seasonal_aqi()` → `iloc[0]` |
| Cleanest Season | Seasonal Intelligence KPI + info banner | `seasonal_aqi()` → `iloc[-1]` |
| Strongest AQI correlator | Auto-generated insight + correlation section | `pollutant_aqi_correlation()` → `iloc[0]` |
| City-to-city AQI gap | Insights & Reports pairwise section | `city_comparison_detail()` |
| Year-on-year AQI change | Historical comparison expander | `pct_change().mul(100)` |
| 6-month AQI projection | Deep-dive expanders (most/least polluted city) | `aqi_trend_forecast()` with OLS + MA3 |
| Pollution reduction scenarios | Deep-dive expanders + month expander | `whatif_reduction_analysis()` with CPCB breakpoints |
| Actionable recommendations | Per-dominant-pollutant action lists | `generate_recommendations()` with `_RECOMMENDATIONS` dict |

---

### Phase 8 – Testing and Verification ✅ / 🔄 Ongoing

| Test | Method | Status |
|---|---|---|
| CSV upload with valid file | Manual — CPCB `city_day.csv` | ✅ Verified |
| Required column validation | `validate_dataframe()` raises missing column list | ✅ Implemented |
| Invalid date row rejection | `preprocess()` drops NaT rows, counts invalid | ✅ Implemented |
| Duplicate row handling (intra-file) | `drop_duplicates()` in preprocess | ✅ Implemented |
| Duplicate prevention (DB-level) | `UNIQUE(City, Date)` + `INSERT OR IGNORE` | ✅ Implemented |
| Re-upload same CSV | Skipped count matches previously inserted count | ✅ Verified |
| SQLite schema creation | `init_db()` idempotent — `CREATE TABLE IF NOT EXISTS` | ✅ Implemented |
| Transaction rollback on DB error | `BEGIN / except sqlite3.Error / ROLLBACK` | ✅ Implemented |
| Auto-restore on page load | `get_session_data()` → `_try_autoload_from_db()` | ✅ Implemented |
| Statistical output verification | Manually checked mean/median/σ calculations | 🔄 Ongoing |
| Edge case: empty city filter | `filtered.empty` guard with `st.error + st.stop()` | ✅ Implemented |
| Edge case: missing AQI_Bucket | `aqi_to_bucket()` auto-derivation | ✅ Implemented |
| Edge case: no pollutant columns | `available_pollutants()` returns `[]`; charts skipped | ✅ Implemented |
| Multi-year data upload | Accumulation test with separate annual CSV files | 🔄 Pending formal test |
| Cross-browser UI consistency | Streamlit default rendering | 🔄 Pending formal test |

---

### Phase 9 – GitHub and Deployment 🔄

| Task | Status | Notes |
|---|---|---|
| `.gitignore` configured | ✅ Done | Excludes `data/*.db`, `*.csv`, `__pycache__/`, `.venv/` |
| `requirements.txt` created | ✅ Done | 4 libraries with version constraints |
| `README.md` written | ✅ Done | Full instructions including dataset sourcing |
| Git repository initialised | ✅ Done (branch: `main`) | Reflected in git status |
| Streamlit Cloud deployment | 🔄 Pending | Requires public GitHub repo |
| `data/` directory committed | 🔄 Pending | Need empty `.gitkeep` for `data/` folder |
| Environment: `python-version` file | 🔄 Planned | Recommend `.python-version` = `3.10` |
| Streamlit `config.toml` | 🔄 Planned | Optional: set default theme in `.streamlit/config.toml` |

**Local run command:**
```bash
pip install -r requirements.txt
streamlit run app.py
```

**Streamlit Cloud consideration:** The SQLite database is stored locally at `data/AirVision.db`. On Streamlit Cloud, this file is ephemeral (lost on restart). Users would need to re-upload the CSV after each deployment restart. A cloud-persistent alternative (e.g. Supabase, PlanetScale) is in future scope.

---

### Phase 10 – Final Documentation and Presentation 🔄

| Deliverable | Status |
|---|---|
| `README.md` | ✅ Complete |
| `plan.md` (this document) | ✅ Complete |
| Application screenshots | 🔄 Pending capture (checklist in Section 14) |
| Architecture diagram (Mermaid in plan.md) | ✅ Complete |
| Database workflow diagram (Mermaid in plan.md) | ✅ Complete |
| Statistical methods documentation | ✅ Complete (Section 9) |
| Project presentation slides | 🔄 Planned |
| Demonstration workflow script | 🔄 Planned |

---

## 8. Timeline and Milestones

| Phase | Activities | Deliverables | Technologies | Status | Dependency |
|---|---|---|---|---|---|
| 1 – Ideation | Problem definition, research questions, expected outcomes | Problem statement document | — | ✅ Completed | None |
| 2 – Dataset | CPCB CSV structure analysis, column inventory, AQI category mapping | Dataset specification | Python, Pandas | ✅ Completed | Phase 1 |
| 3 – Processing | CSV loader, validator, preprocessor, cleaning utilities | `utils/data_loader.py`, `utils/data_cleaning.py` | Pandas, NumPy | ✅ Completed | Phase 2 |
| 4 – Database | SQLite schema design, INSERT OR IGNORE, transaction safety, auto-restore | `utils/database.py`, `data/AirVision.db` | SQLite3 | ✅ Completed | Phase 3 |
| 5 – Analytics | Statistical functions: ranking, correlation, spikes, seasonal, forecast, what-if | `utils/analytics.py` | Pandas, NumPy | ✅ Completed | Phase 4 |
| 6 – Dashboard | 6 Streamlit pages with charts, filters, KPIs, downloads | `pages/*.py` | Streamlit, Plotly | ✅ Completed | Phase 5 |
| 7 – Insights | Automated insight generation, recommendations, city comparison | Insights & Reports page | Pandas, NumPy | ✅ Completed | Phases 5–6 |
| 8 – Testing | Upload tests, DB verification, duplicate tests, edge cases | Test checklist | Manual | 🔄 In Progress | Phase 6 |
| 9 – Deployment | GitHub prep, requirements verification, Streamlit Cloud | Public repository | Git, Streamlit | 🔄 In Progress | Phase 8 |
| 10 – Presentation | Screenshots, slides, demonstration workflow | Presentation package | — | 🔄 Pending | Phase 9 |

---

## 9. Statistical Methods

### Summary Table

| Method | Implementation | Library | Page Used On |
|---|---|---|---|
| Arithmetic Mean | `df["AQI"].mean()` | Pandas | All pages |
| Median | `.agg(["mean", "median"])` | Pandas | Overview, Insights |
| Standard Deviation | `.agg(std=std)` in `detect_spikes()` | Pandas | Pollution Detective |
| Spike Thresholding | `mean + σ × threshold_sigma` | Pure Python | Pollution Detective |
| Pearson Correlation | `Series.corr(method="pearson")` | Pandas | Insights |
| Spearman Correlation | `Series.corr(method="spearman")` | Pandas | Insights (pollutant contribution) |
| Percentage Change | `pct_change().mul(100)` | Pandas | Insights, City Explorer |
| OLS Trend Slope | `np.polyfit` / manual formula | NumPy | Insights (city forecasts) |
| 3-Month Moving Average | `rolling(3, min_periods=1).mean()` | Pandas | Insights (forecast) |
| Frequency Distribution | `value_counts()` | Pandas | Overview, Insights |
| CPCB Sub-index Formula | `(I_hi - I_lo)/(bp_hi - bp_lo) * (C - bp_lo) + I_lo` | Pure Python | Insights (what-if) |
| Seasonal Groupby | `groupby("Season")["AQI"].agg(...)` | Pandas | Seasonal Intelligence |
| Monthly Groupby | `groupby("Month")["AQI"].mean()` | Pandas | All pages with trends |

> **IQR (Interquartile Range) outlier detection is NOT implemented.** Spike detection uses mean + σ thresholding only.
> **No machine learning is used.** The OLS projection and what-if scenarios are statistical estimates.

---

## 10. Database Design

### Schema Detail

```
Table: air_quality_records
├── id          INTEGER  PRIMARY KEY AUTOINCREMENT
├── City        TEXT     NOT NULL
├── Date        TEXT     NOT NULL         (ISO format: YYYY-MM-DD)
├── AQI         REAL                       (can be NULL)
├── AQI_Bucket  TEXT
├── PM2_5       REAL                       (stored as PM2_5; loaded as PM2.5)
├── PM10        REAL
├── NO          REAL
├── NO2         REAL
├── NOx         REAL
├── NH3         REAL
├── CO          REAL
├── SO2         REAL
├── O3          REAL
├── Benzene     REAL
├── Toluene     REAL
├── Xylene      REAL
└── UNIQUE (City, Date)
```

### Database Lifecycle

```
1. app.py startup        → init_db()           → CREATE TABLE IF NOT EXISTS
2. Session empty         → db_exists_and_has_data() → True → load_all() → preprocess() → session_state
3. CSV uploaded          → preprocess() → import_dataframe() → INSERT OR IGNORE → load_from_db()
4. Any page navigated    → get_session_data() → auto-restore if session empty
5. Summary queried       → db_status()         → COUNT / DISTINCT / MIN / MAX
```

### Key Design Decisions

| Decision | Reason |
|---|---|
| `UNIQUE (City, Date)` constraint | Prevents duplicate records; allows safe incremental uploads |
| `INSERT OR IGNORE` | Silently skips duplicates without raising errors |
| `BEGIN / COMMIT / ROLLBACK` | Ensures atomicity — either all rows insert or none do |
| `PM2.5` → `PM2_5` column rename | Dot notation is invalid in SQL identifiers |
| `check_same_thread=False` | Required for Streamlit's threading model |
| `timeout=30` + `busy_timeout=30000ms` | Prevents lock errors on concurrent access |

---

## 11. Dashboard Modules

| Page | File | Purpose | Key Charts | Download |
|---|---|---|---|---|
| Overview | `pages/Overview.py` | National summary with KPIs | City ranking bar, AQI category pie/bar, monthly line, yearly line | No |
| City Explorer | `pages/City_Explorer.py` | Per-city profile + multi-city comparison | Historical trend line, monthly bar, AQI category pie, pollutant bar, comparison line | No |
| Seasonal Intelligence | `pages/Seasonal_Intelligence.py` | Season-wise AQI patterns | Season KPI cards, season bar/pie, monthly bar with season bands, pollutant by season | No |
| Pollution Detective | `pages/Pollution_Detective.py` | Statistical spike detection | City spike bar, AQI histogram, monthly spike bar, context line chart | ✅ Spike CSV |
| Insights & Reports | `pages/Insights_Reports.py` | Auto-insights, city comparison, projections | Finding cards, year bar + OLS trend, Pearson correlation bar, scatter, what-if bar | ✅ Insights, Ranking, Correlations, City Comparison CSVs |
| Data Quality | `pages/Data_Quality.py` | Dataset health check | Missing value bar, pollutant completeness bar, records per city bar | ✅ Quality Report CSV |

---

## 12. Testing and Verification

### Testing Protocol

#### CSV Upload Tests
- [ ] Upload valid CPCB `city_day.csv` → all 6 pages activate
- [ ] Upload CSV missing `City` column → `st.error` with column list displayed
- [ ] Upload CSV missing `Date` column → error caught
- [ ] Upload CSV with unparseable dates → invalid row count shown in summary
- [ ] Upload same CSV twice → inserted = 0, skipped = all rows
- [ ] Upload partial CSV (subset of cities) → new cities merged with existing DB records

#### Database Verification Tests
- [ ] Check `data/AirVision.db` created after first upload
- [ ] Query `SELECT COUNT(*) FROM air_quality_records` matches app's displayed count
- [ ] Query `SELECT COUNT(DISTINCT City) FROM air_quality_records` matches app's city count
- [ ] Check `UNIQUE(City, Date)` constraint by attempting manual duplicate insert in SQLite browser
- [ ] Restart app without re-uploading → data auto-restored from DB

#### Statistical Output Verification
- [ ] Cross-check city average AQI in app against manual `df[df["City"]=="X"]["AQI"].mean()`
- [ ] Verify spike detection: manually compute mean + 2σ for one city and confirm spikes match
- [ ] Verify Pearson correlation output against `np.corrcoef` or Excel CORR
- [ ] Verify seasonal classification: confirm December records appear in "Winter"

#### Dashboard Functionality Tests
- [ ] All 6 pages load without error when data is present
- [ ] All pages show `st.warning` and stop cleanly when no data is loaded
- [ ] Year and city filter combinations on Overview produce correct subsets
- [ ] City comparison on Insights page with same city selected shows `st.warning`
- [ ] σ slider on Pollution Detective updates spike count in real time
- [ ] All CSV download buttons produce non-empty, correctly formatted files

---

## 13. Deployment Plan

### Local Deployment

```bash
# Clone repository
git clone <repo-url>
cd AIR_VISION

# Install dependencies
pip install -r requirements.txt

# Run application
streamlit run app.py
# → Opens at http://localhost:8501
```

### Streamlit Cloud Deployment

| Step | Action | Status |
|---|---|---|
| 1 | Push repository to GitHub (public) | 🔄 Pending |
| 2 | Sign in to share.streamlit.io | 🔄 Pending |
| 3 | Connect GitHub repository | 🔄 Pending |
| 4 | Set Main file path: `app.py` | 🔄 Pending |
| 5 | Set Python version: 3.10 | 🔄 Pending |
| 6 | Deploy | 🔄 Pending |

**Important limitation:** Streamlit Cloud uses an ephemeral filesystem. The SQLite database (`data/AirVision.db`) will not persist across app restarts. Users must re-upload the CSV after each cold restart.

**Mitigation options (future scope):**
- Use Streamlit's `st.cache_resource` to hold the connection
- Replace SQLite with a hosted PostgreSQL instance (e.g. Supabase free tier)
- Provide the `city_day.csv` as a default bundled file (licensing permitting)

### `.gitignore` Coverage (Already Configured)

| Excluded Pattern | Reason |
|---|---|
| `data/*.db` | SQLite DB is runtime-generated; too large for git |
| `data/*.csv` | Dataset not to be redistributed |
| `__pycache__/` | Python bytecode |
| `.venv/`, `venv/` | Virtual environment |
| `.streamlit/secrets.toml` | API keys / credentials |

---

## 14. Screenshot Checklist

> **Status: None of the screenshots below have been captured yet.**
> This is a checklist for the final presentation package.
> Capture each screenshot while the application is running with real data loaded.

| # | Screenshot | Suggested Filename | Phase | Priority |
|---|---|---|---|---|
| 1 | Application home page (data loaded state) | `01_home_data_loaded.png` | Phase 6 | ⭐ High |
| 2 | Application home page (empty / upload prompt) | `02_home_upload_prompt.png` | Phase 6 | ⭐ High |
| 3 | CSV upload sidebar with file selected | `03_csv_upload_sidebar.png` | Phase 3 | ⭐ High |
| 4 | Upload summary (rows inserted / skipped) | `04_upload_summary.png` | Phase 3 | ⭐ High |
| 5 | Duplicate upload result (all rows skipped) | `05_duplicate_upload_result.png` | Phase 3 | Medium |
| 6 | SQLite DB in SQLiteStudio or DB Browser — table view | `06_sqlite_table_view.png` | Phase 4 | ⭐ High |
| 7 | SQL SELECT query result in SQLite browser | `07_sqlite_select_query.png` | Phase 4 | Medium |
| 8 | Overview Dashboard — KPI row + city ranking | `08_overview_kpi_ranking.png` | Phase 6 | ⭐ High |
| 9 | Overview Dashboard — AQI category charts | `09_overview_category_charts.png` | Phase 6 | Medium |
| 10 | Overview Dashboard — monthly + yearly trend | `10_overview_trends.png` | Phase 6 | Medium |
| 11 | City Explorer — primary city pollution profile | `11_city_explorer_profile.png` | Phase 6 | ⭐ High |
| 12 | City Explorer — multi-city comparison chart | `12_city_comparison_chart.png` | Phase 6 | Medium |
| 13 | Seasonal Intelligence — season KPI cards + bar | `13_seasonal_kpi_bar.png` | Phase 6 | ⭐ High |
| 14 | Seasonal Intelligence — monthly with season bands | `14_seasonal_bands.png` | Phase 6 | Medium |
| 15 | Pollution Detective — spike detection KPIs | `15_spike_detection_kpi.png` | Phase 5 | ⭐ High |
| 16 | Pollution Detective — spike table with records | `16_spike_table.png` | Phase 5 | ⭐ High |
| 17 | Insights & Reports — four finding cards | `17_insights_finding_cards.png` | Phase 7 | ⭐ High |
| 18 | Insights — most polluted city deep-dive expander | `18_insights_city_deepdive.png` | Phase 7 | ⭐ High |
| 19 | Insights — OLS projection chart | `19_insights_ols_projection.png` | Phase 5 | Medium |
| 20 | Insights — Pearson correlation bar chart | `20_insights_pearson_corr.png` | Phase 5 | ⭐ High |
| 21 | Insights — what-if reduction scenarios | `21_insights_whatif.png` | Phase 7 | Medium |
| 22 | Insights — pairwise city comparison | `22_insights_city_pairwise.png` | Phase 7 | Medium |
| 23 | Data Quality — missing value bar chart | `23_data_quality_missing.png` | Phase 3 | Medium |
| 24 | Data Quality — pollutant completeness | `24_data_quality_completeness.png` | Phase 3 | Medium |
| 25 | Full working application — sidebar navigation | `25_full_app_sidebar.png` | Phase 6 | ⭐ High |

**Suggested screenshot folder:** `screenshots/` (add to `.gitignore` if images are large)

---

## 15. Current Project Status

### Overall Status: **Working Prototype — Feature Complete**

| Module | Status | Notes |
|---|---|---|
| CSV Upload Pipeline | ✅ Complete | Validation, preprocessing, DB import |
| SQLite Database | ✅ Complete | Schema, INSERT OR IGNORE, transaction safety |
| Auto-restore on Navigation | ✅ Complete | `get_session_data()` auto-loads from DB |
| Overview Dashboard | ✅ Complete | Filters, KPIs, 4 chart types |
| City Explorer | ✅ Complete | Per-city + multi-city comparison |
| Seasonal Intelligence | ✅ Complete | 4-season analysis with bands |
| Pollution Detective | ✅ Complete | σ-based spike detection + context |
| Insights & Reports | ✅ Complete | 4 finding cards + 5 deep-dive sections |
| Data Quality | ✅ Complete | Missing values, completeness, coverage |
| Statistical Projections | ✅ Complete | OLS + MA3 6-month projection |
| What-If Scenarios | ✅ Complete | CPCB sub-index breakpoints 10/20/30% |
| Actionable Recommendations | ✅ Complete | Per-pollutant action lists |
| CSV Downloads | ✅ Complete | Spikes, Insights, Rankings, Correlations, Quality |
| README | ✅ Complete | Full instructions, architecture, limitations |
| Branding | ✅ Complete | IBM Bob AI credit, AI-focused captions |
| GitHub Repo | 🔄 In Progress | Branch: main; .gitignore configured |
| Streamlit Cloud Deployment | 🔄 Pending | Public repo needed |
| Screenshots | 🔄 Pending | Checklist provided in Section 14 |
| Final Presentation | 🔄 Pending | Slides + demo script |

---

## 16. Future Scope

The following items are **not implemented** in the current version and represent genuine future enhancements:

| # | Feature | Complexity | Rationale |
|---|---|---|---|
| 1 | Real-time AQI API integration (OpenWeatherMap / CPCB API) | High | Eliminate manual CSV upload |
| 2 | Persistent cloud database (Supabase / PostgreSQL) | Medium | Solve Streamlit Cloud ephemeral storage |
| 3 | City-level geographic map visualisation (Folium / Plotly mapbox) | Medium | Spatial pollution distribution |
| 4 | Multi-year automated CSV ingestion (folder watch) | Medium | Batch data management |
| 5 | AQI health advisory panel (threshold-based alerts) | Low | Public health communication |
| 6 | PDF report generation (auto-generated PDF from insights) | Medium | Presentation-ready outputs |
| 7 | IQR-based outlier detection (alternative to σ thresholding) | Low | Additional anomaly detection option |
| 8 | ARIMA or Holt-Winters seasonal forecasting | High | ML/statistical upgrade to OLS projection |
| 9 | Pollutant-source contribution pie (Positive Matrix Factorisation) | Very High | Academic extension |
| 10 | Multi-language support (Hindi dashboard labels) | Low | Accessibility |

---

## 17. Final Deliverables

| # | Deliverable | File / Location | Status |
|---|---|---|---|
| 1 | Main application | `app.py` | ✅ Complete |
| 2 | Database layer | `utils/database.py` | ✅ Complete |
| 3 | Data processing utilities | `utils/data_loader.py`, `utils/data_cleaning.py` | ✅ Complete |
| 4 | Analytics engine | `utils/analytics.py` | ✅ Complete |
| 5 | Dashboard pages (×6) | `pages/*.py` | ✅ Complete |
| 6 | Python dependencies | `requirements.txt` | ✅ Complete |
| 7 | Project documentation | `README.md` | ✅ Complete |
| 8 | Project planning document | `plan.md` (this file) | ✅ Complete |
| 9 | Git repository | Branch: `main` | ✅ Initialized |
| 10 | SQLite database (runtime) | `data/AirVision.db` | ✅ Auto-generated |
| 11 | Screenshot package | `screenshots/*.png` | 🔄 Pending |
| 12 | Final presentation slides | `presentation/` | 🔄 Planned |

---

## Appendix – Key Source File Index

| File | Responsibility | Key Symbols |
|---|---|---|
| `app.py` | Entry point, CSV upload, session management, landing page | `init_db()`, `import_dataframe()`, `get_session_data()`, `data_summary()` |
| `utils/database.py` | SQLite layer exclusively | `init_db()`, `import_dataframe()`, `load_all()`, `db_status()`, `db_exists_and_has_data()` |
| `utils/data_loader.py` | CSV I/O, validation, preprocessing, session | `load_csv()`, `validate_dataframe()`, `preprocess()`, `aqi_to_bucket()`, `get_session_data()`, `load_from_db()` |
| `utils/data_cleaning.py` | Data quality reporting | `missing_value_report()`, `pollutant_completeness()`, `dataset_dimensions()`, `date_coverage()`, `city_coverage()` |
| `utils/analytics.py` | All statistical computations | `city_aqi_ranking()`, `detect_spikes()`, `pollutant_aqi_correlation()`, `seasonal_aqi()`, `aqi_trend_forecast()`, `whatif_reduction_analysis()`, `generate_recommendations()` |
| `pages/Overview.py` | Page 1 | Filters, KPI cards, 4 chart types |
| `pages/City_Explorer.py` | Page 2 | Per-city + comparison |
| `pages/Seasonal_Intelligence.py` | Page 3 | Season definitions, season bands |
| `pages/Pollution_Detective.py` | Page 4 | σ slider, spike table, context chart |
| `pages/Insights_Reports.py` | Page 5 | Finding cards, deep dives, downloads, About |
| `pages/Data_Quality.py` | Page 6 | Completeness, coverage, limitations |

---

*AirVision India v1.2 — IBM SkillsBuild Data Analytics Workshop*
*Developed with the assistance of IBM Bob AI*
*AI-assisted development | Statistical analytics | SQLite database | Interactive dashboard*
*Document generated by inspecting actual project source code — no features have been invented or assumed.*
