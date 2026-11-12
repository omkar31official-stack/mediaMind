# MediaMind – Phase 5: Premium Film Intelligence Platform Report

- **Generated At**: 2026-11-12 20:10:00
- **Application Engine**: Streamlit 1.40.2 / Python 3.11.18 / Apache Spark 4.0.5 / OpenJDK 21 LTS
- **Design Philosophy**: Haulix by Phenomenon Studio (Restrained Dark SaaS Aesthetic)
- **Project Root**: `/media/omkar/Storage/MediaMind`
- **Application Entrypoint**: `dashboard/app.py`
- **Port**: `8501`

---

## 1. Visual Design System Implementation

The MediaMind platform strictly adheres to the visual hierarchy, layout discipline, and restrained palette specified by the **Haulix by Phenomenon Studio** design reference:

### A. Color Palette Matrix:
- **Main Canvas (`#040404`)**: Deepest dark background minimizing visual fatigue and focusing attention on data blocks.
- **Secondary Surface (`#171717`)**: Applied to persistent sidebar navigation and top header borders.
- **Card Surfaces (`#202020`)**: Standard elevated card containers with subtle `#2D2D2D` hairline borders.
- **Primary Typography (`#F4F4F4`)**: High-contrast, clean sans-serif (Inter family) for titles and primary metrics.
- **Secondary Typography (`#9E9F9F`)**: Subdued grey for metadata, labels, and secondary context.
- **Muted Accents (`#5C5C5B`)**: Used for table headers, minor dividers, and axis captions.
- **Lime Accent (`#CEDE62`)**: Sparing use for key statistics, positive indicators, prediction highlights, and active states.
- **Olive Accent (`#8A852B`)**: Applied for secondary categorical emphasis and production volume chart elements.
- **Subtle Brown Accent (`#523A19`)**: Used for tertiary decade indicators and era tags.

### B. Prohibited Anti-Patterns Avoided:
- Zero blue/purple gradient glow backgrounds.
- Zero blurry glassmorphism effects.
- Zero decorative floating blobs.
- Zero generic AI illustrations or marketing hero banners.
- Emojis strictly eliminated from primary navigation icons, replaced by clean typographic tags.

---

## 2. Platform Architecture & Navigation Sections

The application is structured into 9 modular views orchestrated via `dashboard/app.py`:

```
dashboard/
├── app.py                     # Entrypoint & page router
├── components/
│   ├── cards.py               # KPI, movie, and talent card components
│   ├── header.py              # Haulix-style top header with live engine status
│   └── sidebar.py             # Persistent left navigation & engine telemetry
├── pages/
│   ├── overview.py            # Command center with KPIs & macro distributions
│   ├── movies.py              # Searchable catalogue with cast inspection drawer
│   ├── people.py              # 467k+ industry professionals intelligence
│   ├── actors.py              # Dedicated performers view (actors & actresses)
│   ├── directors.py           # Filmmakers & screenwriters career track records
│   ├── analytics.py           # In-depth Plotly analytics matching Haulix aesthetic
│   ├── predictor.py           # Pre-release inference engine (Champion GBT model)
│   ├── model_performance.py   # Phase 4 evaluation benchmarks, ROC/PR curves
│   └── about.py               # System architecture & reproducibility documentation
├── services/
│   ├── data_service.py        # Fast PyArrow pushdown query service
│   └── model_service.py       # Spark MLlib GBT deserialization & inference service
└── styles/
    └── theme.py               # Global CSS injection & dark Plotly layout engine
```

### Detailed Section Breakdown:
1. **Overview Dashboard**:
   - Executive command center displaying exact pipeline figures:
     - 760,332 Integrated Feature Films
     - 351,468 Rated Titles (46.2%)
     - 408,864 Unrated Titles (53.8%)
     - 351,435 ML Dataset Records
     - 4,968 Hit Labels (1.41%)
     - GBT Champion (ROC-AUC 0.8901, PR-AUC 0.1068, Accuracy 80.45%)
   - Interactive timeline of production volume (1910–2025).
   - Horizontal bar chart of top genres.
   - Audience engagement power-law table.
2. **Explore Movies**:
   - Multi-filter search interface (Title, Year Range, Genres, Min Rating, Min Votes).
   - 4-way sorting (Popularity, Rating, Year, Title).
   - Fast pagination (12 titles per page, streaming Arrow pushdown queries in < 50ms).
   - Interactive deep inspection drawer: reveals complete principal cast, character names, and crew credits for any selected film.
3. **People & Cast Intelligence**:
   - Talent discovery engine querying 467,465 industry professionals with $\ge 2$ feature film credits.
   - Categorical filtering across actors, actresses, directors, and writers.
   - Career span, average rating, total votes, and filmography chips.
4. **Actors & Actresses**:
   - Dedicated performers view with category switcher (`actor` vs `actress`).
   - Official IMDb credit categories strictly respected (no subjective lead/supporting guessing).
5. **Directors & Writers**:
   - Filmmaker intelligence view comparing directors and credited screenwriters.
   - Track records of critical and audience reception.
6. **Film Industry Analytics**:
   - Plotly dark-themed macro charts:
     - 115-year production volume evolution.
     - Critical rating vs production volume across 20+ genres.
     - Rating distribution normal bell curve (mean 6.15, median 6.20).
     - Average runtime evolution across 12 decades (1910s: 59.3m $\rightarrow$ 2020s: 90.7m).
     - High-engagement scatter plot (Top 100 most voted titles).
7. **Success Predictor (Pre-Release Inference)**:
   - Interactive pre-release greenlight tool powered by the Phase 4 Champion GBT Model (`models/phase4/best_model/`).
   - Constructs the exact 36-dimensional pre-release feature vector.
   - Outputs hit probability score, confidence tier, and signal profile.
   - Displays clear risk warnings: predicts consensus audience reception, not box office revenue.
8. **Model Performance**:
   - Direct Phase 4 benchmark comparing Logistic Regression, Random Forest, and GBT.
   - Side-by-side ROC and Precision-Recall curves.
   - Full confusion matrix breakdown across the 83,247 out-of-time test films.
   - Comprehensive explanation of the class imbalance (~1.4% hits) and precision/recall trade-off.
9. **About MediaMind**:
   - Full platform documentation, data lineage, strict data leakage prevention guarantees, and CLI execution steps.

---

## 3. Data Engineering & Curated Parquet Pipelines

To guarantee instantaneous Streamlit page loads without consuming gigabytes of driver RAM, curated Parquet tables were pre-built via PySpark:

| Curated Dataset | Path | Record Count | Disk Size | Query Latency |
|---|---|---|---|---|
| **Curated Movies** | `data/processed/movies_curated.parquet` | 760,332 films | 49.47 MB | ~39 ms |
| **Curated Cast** | `data/processed/movie_cast_curated.parquet` | 4,548,845 cast records | 95.36 MB | ~45 ms |
| **Curated People** | `data/processed/people_curated.parquet` | 467,465 professionals | 34.84 MB | ~190 ms |

All queries use `pyarrow.dataset` with native pushdown expressions (`pc.field(...)`), loading only the filtered subset into Python memory.

---

## 4. Machine Learning Model Integration

- **Model Loaded**: `GBTClassificationModel` from [`models/phase4/best_model/`](file:///media/omkar/Storage/MediaMind/models/phase4/best_model/).
- **Model Deserialization**: Cached via Streamlit `@st.cache_resource` for zero re-load overhead.
- **Vector Assembly**: Strict 36-feature vector schema:
  - Base numerical: `startYear`, `runtimeMinutes_imputed`, `isAdult`, `runtime_missing`, `has_director`, `director_count`, `has_writer`, `writer_count`
  - 28 Genre binaries: `genre_Action` through `genre_Unknown`
- **Validation**:
  - Training median runtime (90.0 min) imputed automatically when runtime is unspecified.
  - Zero target leakage: post-release ratings or votes are never accepted as inputs.

---

## 5. Automated Test Suite Execution

All 6 test suites across all project phases passed with 100% success rate:

| Test Suite | Focus Area | Tests Run | Passed | Failed | Status |
|---|---|---|---|---|---|
| [`tests/test_environment.py`](file:///media/omkar/Storage/MediaMind/tests/test_environment.py) | Phase 0: System, JDK 21, Dependencies | 15 | 15 | 0 | **PASSED** |
| [`tests/test_ingestion.py`](file:///media/omkar/Storage/MediaMind/tests/test_ingestion.py) | Phase 1: Ingestion, schema, joins | 7 | 7 | 0 | **PASSED** |
| [`tests/test_analysis.py`](file:///media/omkar/Storage/MediaMind/tests/test_analysis.py) | Phase 2: EDA & visualizations | 8 | 8 | 0 | **PASSED** |
| [`tests/test_features.py`](file:///media/omkar/Storage/MediaMind/tests/test_features.py) | Phase 3: Pre-release feature preparation | 10 | 10 | 0 | **PASSED** |
| [`tests/test_models.py`](file:///media/omkar/Storage/MediaMind/tests/test_models.py) | Phase 4: MLlib model training, tuning & evaluation | 9 | 9 | 0 | **PASSED** |
| [`tests/test_dashboard.py`](file:///media/omkar/Storage/MediaMind/tests/test_dashboard.py) | Phase 5: Dashboard services, pushdown queries, inference | 10 | 10 | 0 | **PASSED** |
| **Total Project Test Suite** | **All Modules** | **59** | **59** | **0** | **100% PASS** |

---

## 6. Storage & Resource Audit

All generated files and temporary caches are strictly preserved on the Media Storage partition:

```
Storage Partition Free : 10.72 GB / 80.48 GB
data/raw               : 6 files, 1,857.22 MB (raw IMDb archives untouched)
data/processed         : 55 files, 861.92 MB (includes curated Parquet tables)
models/phase4          : 55 files, 3.26 MB (all models, test predictions, metrics JSON)
reports/               : 16 files, 2.27 MB (all reports & documentation)
reports/figures/       : 11 files, 2.21 MB (all figures & charts)
logs/                  : 8 files, 40 KB
temp/                  : 43 files, 8.92 MB (internal scratch only)
```

---

## 7. How to Launch the Application

To start the MediaMind film intelligence platform:

```bash
cd /media/omkar/Storage/MediaMind
source .venv/bin/activate
streamlit run dashboard/app.py --server.port 8501
```

Once running, access the dashboard in any modern web browser at:
`http://localhost:8501`

