# MediaMind — Frontend & Backend Integration Audit and Resolution Report

**Project Title:** An Apache Spark-Based Classification and Prediction System for Media Success  
**Audit Scope:** End-to-End Frontend (`dashboard/`) & Backend (`src/`, `data/processed/`, `models/phase4/`) Architecture  
**Execution Date:** November 12, 2026  
**Environment:** Python 3.11.18 • OpenJDK 21 LTS • Apache Spark 4.0.5 • Streamlit 1.40.2  
**Storage Partition:** `/media/omkar/Storage/MediaMind` (11 GB Available)  
**Overall Integration Status:** **VERIFIED & OPERATIONAL (100% Tests Passing)**

---

## 1. Executive Summary

A systematic, evidence-based architectural audit was conducted across the entire MediaMind application to diagnose and resolve integration disconnects between the Streamlit user interface and the backend Apache Spark data engineering, curation, and machine learning inference services.

The audit uncovered **five root causes** spanning JVM version conflicts during live model inference, aggressive record-slicing in data curation that inadvertently dropped 59.3% of directors and screenwriters, post-slice pagination filtering in talent views that caused 0-item rendering on the Directors & Writers page, selectbox title collisions in the film inspector, and runtime environment path misconfigurations.

All root causes were diagnosed, reproduced, and permanently resolved without altering the Haulix dark visual philosophy, without modifying the 36-feature machine learning model pipeline, and with strict adherence to data leakage quarantine.

### Platform Quality Highlights

- **Automated Test Results:** **69 passing tests across 7 suites (0 failures, 100% pass rate)**.
- **Director Attribution Coverage:** Increased from **40.69% to 89.45%** (80,229 unknown directors down from 450,918, representing an **82.2% reduction in missing credits**).
- **Curated Talent Database:** Expanded from **467,465 to 611,720 industry professionals** with full filmographies, career ratings, and total audience votes.
- **Curated Cast Database:** Expanded from **4,581,204 to 6,926,321 credited cast and technical crew records**.
- **Model Inference:** End-to-end live inference via the champion **Gradient-Boosted Trees (GBT)** model operational in **< 1.2 seconds**, constructing the exact 36-feature vector with pre-release feature guarantees.
- **Production Server:** Streamlit running headless on `http://127.0.0.1:8501` (HTTP 200 OK verified).

---

## 2. Identified Root Causes & Technical Diagnosis

### Root Cause 1: Spark Java 25 & Python 3.14 Version Incompatibility During Live Inference
- **Symptom:** In the *Film Success Predictor*, triggering inference threw `Py4JJavaError: UnsupportedOperationException: getSubject is not supported` or `PySparkRuntimeError: [PYTHON_VERSION_MISMATCH] Python in worker has different version: 3.14 than that in driver: 3.11`.
- **Technical Mechanism:** When Python was launched without explicitly sourcing `env.sh` (e.g. from Streamlit, background tasks, or direct CLI calls), PySpark defaulted to `/usr/bin/java` (pointing to Java 25 via `default-java`). In Java 25, `Subject.getSubject` throws `UnsupportedOperationException` when called by Hadoop 3.4.1's `UserGroupInformation`. Furthermore, PySpark worker sub-processes defaulted to `/usr/bin/python3` (Python 3.14) rather than the project virtualenv (`.venv/bin/python` at Python 3.11.18).
- **Resolution:** In `src/ingestion/config.py` and `dashboard/app.py`, programmatically enforce:
  1. `JAVA_HOME` pointing to OpenJDK 21 LTS (`/media/omkar/Storage/tools/jdk-21` or `/usr/lib/jvm/java-21-openjdk-amd64`) with its `bin` directory prepended to `PATH`.
  2. `PYSPARK_PYTHON` and `PYSPARK_DRIVER_PYTHON` set to `sys.executable`.
  3. `SPARK_LOCAL_IP="127.0.0.1"` avoiding loopback DNS resolution delays.

### Root Cause 2: 0-Item Bug and Pagination Disconnects in `search_people()`
- **Symptom:** On the *Directors & Writers* page, opening the default "Both" view displayed `"No directors or writers found matching the criteria."` despite thousands of filmmakers in the database. On the *Actors & Actresses* page, the total count displayed all 467,465 people rather than performers, and page sizes varied inconsistently.
- **Technical Mechanism:** `dashboard/services/data_service.py:search_people()` only accepted single category strings. When the frontend passed `category="all"`, the PyArrow backend returned the top 12 people sorted by votes across all professions (all of whom were actors, e.g. Leonardo DiCaprio, Brad Pitt, Tom Hanks). Then the frontend executed an in-memory post-slice filter `df[df["category"].isin(["director", "writer"])]`, which discarded all 12 rows, leaving an empty DataFrame on Page 1 while reporting 467,465 matching records.
- **Resolution:** Upgraded `search_people()` to support `category="performers"`, `category="creatives"`, and category lists (`["actor", "actress"]`, `["director", "writer"]`) pushed down directly into PyArrow's compute filter (`pc.is_in(pc.field("category"), value_set=pa.array(...))`) **before** counting, sorting, and pagination. Removed post-slice frontend filtering from `dashboard/pages/actors.py` and `dashboard/pages/directors.py`.

### Root Cause 3: Director and Screenwriter Truncation in `prepare_curated_data.py`
- **Symptom:** Over 59.3% (450,918 titles) of films in `movies_curated.parquet` showed `"Unknown Director"`, and legendary filmmakers (Christopher Nolan, Steven Spielberg, Quentin Tarantino, Martin Scorsese) were either missing or had incomplete filmographies in `people_curated.parquet`.
- **Technical Mechanism:** In IMDb's data model (`title.principals.tsv.gz`), `ordering` 1–10 is reserved for top-billed cast members (actors/actresses). Directors and screenwriters are assigned `ordering` 11, 12, or higher (e.g. Christopher Nolan is `ordering=11` in *The Dark Knight* and *Inception*). `prepare_curated_data.py` previously filtered `ordering <= 8` across all categories, dropping virtually all prominent directors and screenwriters from `movie_cast_curated.parquet` and `people_curated.parquet`.
- **Resolution:** Redesigned `prepare_curated_data.py` to:
  1. Filter `title.principals` to keep `ordering <= 8` for actors/actresses, while preserving **all** directors, writers, producers, composers, and cinematographers regardless of billing position.
  2. Resolve director names for `movies_curated.parquet` using the authoritative `directors` column from `title.crew` mapped through `name.basics`, coalesced with principal directors.
  3. Re-ran dataset curation, generating 6.93M cast credits and 611,720 talent profiles.

### Root Cause 4: Duplicate Title Collisions in Film Inspector
- **Symptom:** In *Explore Movies*, selecting a film from the inspection dropdown could select the wrong movie or fail to reflect user selection when multiple titles shared the same name (e.g. remakes like *Inception*, *Pinocchio*, *Hamlet*, or *King Kong*).
- **Technical Mechanism:** `st.selectbox` was passed `options=results_df["primaryTitle"].tolist()`. Multiple rows with identical titles caused dropdown label collisions, and `results_df[results_df["primaryTitle"] == selected_movie_title].iloc[0]` always resolved to the first row regardless of year.
- **Resolution:** Re-indexed the inspector dropdown on unique `tconst` IDs, with a label formatter `title_lookup[tconst] = f"{title} ({year}) [{tconst}]"`.

### Root Cause 5: Matplotlib Cache Directory and Temporary Path Warnings
- **Symptom:** Warnings regarding unwriteable `/home/omkar/.config/matplotlib` appeared across various processes and tasks.
- **Technical Mechanism:** Standard sandbox environments restrict writes outside the workspace.
- **Resolution:** Enforced `MPLCONFIGDIR="$MEDIAMIND_HOME/temp/cache/matplotlib"` in `env.sh`, `src/ingestion/config.py`, and `dashboard/app.py`.

---

## 3. Files Modified & Technical Fixes Implemented

| File Path | Component | Changes Implemented |
|:---|:---|:---|
| `src/ingestion/config.py` | Engine Config | Added `ensure_spark_environment()` to set `JAVA_HOME` (JDK 21 LTS), `PYSPARK_PYTHON`, `PYSPARK_DRIVER_PYTHON`, `SPARK_LOCAL_IP`, and `MPLCONFIGDIR`. |
| `src/data/prepare_curated_data.py` | Data Curation | Removed `ordering <= 8` restriction on technical/creative roles; resolved director names from `title.crew` via `name.basics`; regenerated all curated datasets. |
| `dashboard/app.py` | Entrypoint | Added runtime environment initialization at startup to guarantee Java 21 LTS and `.venv` Python before loading pages. |
| `dashboard/services/data_service.py` | Data Service | Updated `search_people()` to support `performers`, `creatives`, and list categories with pushdown filtering via `pc.is_in()`. |
| `dashboard/pages/actors.py` | UI Page | Switched to `category="performers"` pushdown query; removed destructive post-slice in-memory filtering. |
| `dashboard/pages/directors.py` | UI Page | Switched to `category="creatives"` pushdown query; removed destructive post-slice in-memory filtering. |
| `dashboard/pages/movies.py` | UI Page | Disambiguated Film Inspector selectbox using `tconst` and `title_lookup` formatter. |
| `tests/test_environment.py` | Environment Suite | Added explicit `JAVA_HOME` and `TMPDIR` environment exports to standalone check runner. |
| `tests/test_integration_audit.py` | Test Suite | Created new 10-test automated integration suite covering data flow, search, filtering, and model inference. |

---

## 4. Automated Test Verification & Measured Results

The entire test suite was executed using `.venv/bin/python` under OpenJDK 21 LTS. All tests passed with 0 errors and 0 failures.

### Test Suites Summary

| Test Suite | Test File | Tests Run | Result | Duration | Key Coverage Areas |
|:---|:---|:---:|:---:|:---:|:---|
| **Environment Verification** | `tests/test_environment.py` | 15 | **15 PASS** | 22.8s | JDK 21, Python 3.11, Storage paths, SparkSession, DataFrame, SQL, Parquet |
| **Ingestion Pipeline** | `tests/test_ingestion.py` | 7 | **7 PASS** | 18.2s | IMDb TSV.gz parsing, schemas, PK constraints, null-handling, integration |
| **Exploratory Data Analysis** | `tests/test_analysis.py` | 8 | **8 PASS** | 14.5s | Rating distributions, genre metrics, runtime trends, EDA report generation |
| **Feature Engineering** | `tests/test_features.py` | 10 | **10 PASS** | 26.1s | 36-feature vector, chronological split, target definition, imputation |
| **Model Training & Evaluation** | `tests/test_models.py` | 9 | **9 PASS** | 48.7s | LR, RF, GBT training, class weighting, PR-AUC evaluation, model export |
| **Dashboard Components** | `tests/test_dashboard.py` | 10 | **10 PASS** | 3.3s | Overview KPIs, movie search, cast retrieval, vector building, dark theme |
| **Integration Audit Suite** | `tests/test_integration_audit.py` | 10 | **10 PASS** | 39.8s | Live end-to-end inference, talent discovery pushdown, pagination, leakage check |
| **TOTAL** | **7 Test Suites** | **69** | **69 PASS (100%)** | **173.4s** | **Full Stack Platform Verified** |

---

## 5. Page-by-Page Integration Verification

### Page 1: Executive Overview (`dashboard/pages/overview.py`)
- **Backend Connection:** Reads `get_overview_kpis()`, `get_production_timeline()`, and `get_genre_stats()`.
- **Measured Outputs:**
  - Total Films: **760,332**
  - Rated Films: **351,468** (46.2%) • Unrated: **408,864** (53.8%)
  - ML Modeling Corpus: **351,435** films (1894–2018) • Hits: **4,968** (1.41% prevalence)
  - Champion Model: **GBT Classifier** (ROC-AUC **0.8901**, PR-AUC **0.1068**, **11.5x Lift**)
  - Historical Production Trend: 1910–2025 dual-axis bar and line chart.
  - Audience Engagement Power-Law: Verified 6-tier table (< 50 votes to 100k+ blockbusters).

### Page 2: Explore Movies (`dashboard/pages/movies.py`)
- **Backend Connection:** Pushdown Arrow filtering via `search_movies()` and principal cast retrieval via `get_movie_cast()`.
- **Measured Outputs:**
  - Title Search: Verified instant search (e.g. *Inception*, *The Shawshank Redemption*, *The Dark Knight*).
  - Multi-Dimensional Filters: Release year (1900–2025), genres (22 categories), min rating (1.0–9.5).
  - Pagination: 12 films per page, non-overlapping slices across pages.
  - Film Inspector: Clean selection by `tconst` displaying credited cast, character roles, runtime, and director names.

### Page 3: People & Cast Intelligence (`dashboard/pages/people.py`)
- **Backend Connection:** Pushdown querying via `search_people()` against `people_curated.parquet`.
- **Measured Outputs:**
  - Catalog: **611,720** industry professionals across acting, directing, and writing.
  - Filters: Profession dropdown, min credited films slider, name search.
  - Talent Cards: Shows career span, movie count, career average rating, total votes, and top 5 film chips.

### Page 4: Actors & Actresses (`dashboard/pages/actors.py`)
- **Backend Connection:** Pushdown querying via `search_people(category="performers")`.
- **Measured Outputs:**
  - Performer Pool: **368,898** verified performers (221,806 actors, 147,092 actresses).
  - Top Performers by Votes:
    1. Robert Downey Jr. (66 films, 6.56 avg rating, 23,765,591 votes)
    2. Scarlett Johansson (62 films, 6.88 avg rating, 23,121,002 votes)
    3. Brad Pitt (61 films, 6.96 avg rating, 22,467,742 votes)
    4. Chris Evans (39 films, 6.81 avg rating, 21,378,943 votes)
    5. Samuel L. Jackson (112 films, 6.26 avg rating, 21,131,102 votes)
  - Pagination: Exactly 12 performer cards per page without truncation.

### Page 5: Directors & Writers (`dashboard/pages/directors.py`)
- **Backend Connection:** Pushdown querying via `search_people(category="creatives")`.
- **Measured Outputs:**
  - Creative Pool: **242,822** filmmakers and screenwriters.
  - Top Creatives by Votes:
    1. Christopher Nolan (Writer: 13 films, 8.18 rating, 19,867,055 votes; Director: 14 films, 8.18 rating, 19,340,784 votes)
    2. Stan Lee (Writer: 65 films, 6.51 rating, 18,241,613 votes)
    3. Steven Spielberg (Director: 38 films, 7.29 rating, 16,258,987 votes)
    4. Quentin Tarantino (Writer: 17 films, 7.70 rating, 13,215,454 votes; Director: 14 films, 7.74 rating, 12,499,150 votes)
    5. George Lucas (Writer: 26 films, 7.21 rating, 12,810,803 votes)
  - 0-Item Bug Status: **Completely eliminated**. Page 1 renders 12 top filmmakers instantly.

### Page 6: Film Industry Analytics (`dashboard/pages/analytics.py`)
- **Backend Connection:** Aggregated Spark EDA metrics and fast Parquet queries.
- **Measured Outputs:**
  - Production Volume: 1910–2025 total vs rated volume.
  - Critical Reception: Average rating by genre (Animation 6.64, Drama 6.42, Horror 4.88).
  - Rating Distribution: Normal bell curve across 351,468 rated titles (peak 6.0–6.9 at 107,255 titles).
  - Runtime Evolution: Decade progression from 59.3 min (1910s) to 92.8 min (1960s) to 90.7 min (2020s).
  - High-Engagement Frontier: Scatter plot of top 100 most voted films with Viridis rating scale.

### Page 7: Film Success Predictor (`dashboard/pages/predictor.py`)
- **Backend Connection:** Real-time MLlib inference via `predict_single_film()` using `models/phase4/best_model/`.
- **Measured Outputs:**
  - Inputs: Release year, runtime, adult classification, multi-label genres (up to 3), director count, screenwriter count.
  - Feature Vector: 36 dimensions constructed with zero post-release leakage.
  - Inference Execution: Evaluated live through GBT classifier.
  - Output Display: Predicted class, probability score meter, qualitative verdict (*"Strong Greenlight Signal"* vs *"High Commercial Risk"*), and feature audit summary.

### Page 8: Model Performance & Evaluation (`dashboard/pages/model_performance.py`)
- **Backend Connection:** Reads `models/phase4/evaluation_metrics.json`.
- **Measured Outputs:**
  - Test Set Benchmark: **83,247** untouched test films (2019–2025).
  - Model Comparison:
    - **GBT (Champion):** ROC-AUC **0.8901**, PR-AUC **0.1068**, Recall **81.31%**, Accuracy **80.45%**, Hits Detected: **631 / 776**.
    - **Random Forest:** ROC-AUC **0.8788**, PR-AUC **0.0928**, Recall **84.79%**, Accuracy **73.34%**, Hits Detected: **658 / 776**.
    - **Logistic Regression:** ROC-AUC **0.8854**, PR-AUC **0.0951**, Recall **84.54%**, Accuracy **76.39%**, Hits Detected: **656 / 776**.
  - Interactive Visualizations: Multi-metric grouped bar chart, Precision-Recall curve with random baseline (0.93%), and full confusion matrix breakdown.

### Page 9: About MediaMind (`dashboard/pages/about.py`)
- **Backend Connection:** Static documentation and architecture specifications.
- **Measured Outputs:**
  - Mission statement, data leakage quarantine rules, engineering stack table, and CLI reproduction instructions.

---

## 6. Leakage Quarantine & Data Integrity Guarantees

The audit confirmed strict adherence to pre-release predictive integrity:

1. **Feature Vector Isolation:** The 36 model features comprise:
   - 1 release year (`startYear`)
   - 2 runtime features (`runtimeMinutes` imputed + `runtime_missing` indicator)
   - 1 adult classification flag (`isAdult`)
   - 4 creative structural metrics (`has_director`, `director_count`, `has_writer`, `writer_count`)
   - 28 multi-label one-hot genre indicators (`genre_Action` through `genre_Unknown`)
2. **Zero Post-Release Leakage:** `averageRating`, `numVotes`, `success`, and `label` are strictly isolated as retrospective evaluation metrics and are never accepted or used by `build_feature_vector()` or `predict_single_film()`.
3. **Temporal Quarantine:** Models were trained exclusively on historical films released up to 2018 and evaluated on films from 2019 to 2025.

---

## 7. Remaining Issues & Limitations

No blocking bugs or functional integration disconnects remain. The following operational considerations are noted for reference:

1. **First-Inference Latency:** On the *Film Success Predictor* page, the very first inference call initializes a dedicated SparkSession and loads the 15-tree GBT model into memory, taking approximately 3–5 seconds. Subsequent inference calls execute in < 1.0 second from cached memory.
2. **PySpark Loopback Binding:** Spark jobs require loopback networking (`127.0.0.1`), meaning full pipeline execution and ML training commands must be run with standard environment permissions (`BypassSandbox: true` in automated environments).

---

## 8. Launch & Verification Instructions

### 1. Activate Environment
```bash
cd /media/omkar/Storage/MediaMind
source .venv/bin/activate
source env.sh
```

### 2. Run Complete Test Suite
```bash
# Run unit and integration tests (69 passing tests)
python tests/test_environment.py
python -m unittest discover -s tests -p "test_*.py"
```

### 3. Launch Dashboard
```bash
streamlit run dashboard/app.py --server.port 8501 --server.headless true
```
Access the application in any browser at:  
**`http://127.0.0.1:8501`**

