# MediaMind — Film Success Prediction System

> **End-to-end Apache Spark ML pipeline that predicts box-office success across 760,332 IMDb feature films using pre-release metadata — with zero data leakage, chronological validation, and a live Streamlit intelligence dashboard.**

[![Python 3.11](https://img.shields.io/badge/Python-3.11-blue)](https://python.org)
[![PySpark 4.0](https://img.shields.io/badge/PySpark-4.0.5-orange)](https://spark.apache.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.40-red)](https://streamlit.io)
[![ROC-AUC](https://img.shields.io/badge/ROC--AUC-0.8901-brightgreen)]()
[![Tests](https://img.shields.io/badge/Tests-69%20passing-brightgreen)]()

---

## What It Does

MediaMind answers a hard, production-realistic question:

> *Can you predict whether a film will become a hit **before** it is released — using only pre-production metadata?*

The model uses 36 pre-release features (genre, runtime, release decade, director career history, cast history) and **strictly excludes** all post-release audience metrics (ratings, vote counts) to prevent data leakage.

**Target definition:**
```
Hit = averageRating ≥ 7.0  AND  numVotes ≥ 10,000
```

---

## Results

| Model | ROC-AUC | PR-AUC | Recall | Accuracy |
|-------|---------|--------|--------|----------|
| Logistic Regression | 0.8854 | 0.0951 | 84.5% | 76.4% |
| Random Forest | 0.8788 | 0.0928 | 84.8% | 73.3% |
| **GBT (Champion)** | **0.8901** | **0.1068** | **81.3%** | **80.5%** |

> **PR-AUC 0.1068 = 11.5× lift** over the random baseline (0.0093) for 0.93% class prevalence.
>
> GBT detects 631 of 776 actual hits in the out-of-time test set (2019–2025).

---

## 5-Phase Pipeline

```
Phase 1 ── Data Ingestion
           6 IMDb TSV.GZ datasets → PySpark → Parquet
           760,332 feature films, SHA-256 verified

Phase 2 ── Exploratory Data Analysis
           Distributed PySpark EDA, 11 visualisations
           reports/eda_report.md

Phase 3 ── Feature Engineering
           36 pre-release features, strict leakage prevention
           Chronological split: train 1894–2018 / test 2019–2025
           Class imbalance: weight_1 ≈ 32× (1.56% hit prevalence)

Phase 4 ── Model Training (Apache Spark MLlib)
           LR · Random Forest · GBT
           Time-aware hyperparameter tuning (inner split ≤2015/2016–2018)
           Champion: GBT — saved to models/phase4/best_model/

Phase 5 ── Intelligence Dashboard (Streamlit)
           Live PySpark backend · 9 views · real-time predictor
```

---

## Key Design Decisions

### Zero Data Leakage
`averageRating`, `numVotes`, `success`, and `label` are **never** in the feature vector. All 36 features are pre-release metadata only. Verified across all 69 unit and integration tests.

### Chronological Train/Test Split
The test set (2019–2025) was **never seen** during training or hyperparameter tuning. This simulates real deployment — the model predicts future films from historical patterns.

### PR-AUC as Primary Metric
With only 1.56% hit prevalence, accuracy is misleading (predicting "not a hit" always gives 98.4% accuracy). PR-AUC measures the tradeoff that matters: finding real hits without overwhelming analysts with false positives.

### Class Imbalance Handling
Balanced class weighting applied natively via MLlib's `weightCol`:
```
weight_1 (hits)     ≈ 31.99
weight_0 (non-hits) ≈  0.51
```

---

## Stack

| Component | Version |
|-----------|---------|
| Python | 3.11.18 |
| Apache Spark / PySpark | 4.0.5 |
| Java (OpenJDK) | 21.0.12.1 LTS |
| PyArrow | 17.0.0 |
| Streamlit | 1.40.2 |
| pandas | 2.2.3 |
| scikit-learn | 1.5.2 |

---

## Quick Start

```bash
# 1. Activate environment
source /media/omkar/Storage/MediaMind/env.sh

# 2. Run the dashboard
cd /media/omkar/Storage/MediaMind
streamlit run dashboard/app.py

# 3. Run all tests
python -m pytest tests/ -v

# 4. Retrain models (optional — takes ~6 min)
python -m src.models.trainer
```

---

## Project Structure

```
data/
  raw/              6 IMDb TSV.GZ archives (SHA-256 verified)
  processed/        Parquet feature store + train/test splits
src/
  ingestion/        PySpark data ingestion pipeline
  analysis/         EDA and visualisation modules
  features/         Feature engineering + target definition
  models/           MLlib trainer, model comparison, predictor
dashboard/
  app.py            Streamlit entry point
  views/            9 page views (overview, movies, analytics, predictor...)
  components/       Reusable UI components
  services/         Data + model service layer
models/
  phase4/           Trained GBT, RF, LR models + evaluation_metrics.json
reports/
  eda_report.md
  feature_engineering_report.md
  model_evaluation_report.md
  figures/          11 generated charts (PNG)
tests/              69 passing unit + integration tests
```

---

## Reports

- [`reports/eda_report.md`](reports/eda_report.md) — Exploratory Data Analysis
- [`reports/feature_engineering_report.md`](reports/feature_engineering_report.md) — Feature pipeline documentation
- [`reports/model_evaluation_report.md`](reports/model_evaluation_report.md) — Full model comparison with confusion matrices
- [`models/phase4/evaluation_metrics.json`](models/phase4/evaluation_metrics.json) — Raw evaluation metrics (JSON)

---

## Storage

All project data lives on the Media Storage partition to avoid filling the root partition:kjnnknn

```
/media/omkar/Storage/MediaMind/ this is just my laptop storage 
```
done with thr report 
