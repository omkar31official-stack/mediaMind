# MediaMind – Phase 3: Feature Engineering and ML Dataset Preparation Report

- **Generated At**: 2026-11-09 18:02:05
- **Source Dataset**: `data/processed/movies_integrated.parquet`
- **Total Initial Records**: 760,332 feature films
- **Pipeline Execution Time**: 52.24 seconds
- **Project Root**: `/media/omkar/Storage/MediaMind`

> [!IMPORTANT]
> **PRE-RELEASE PREDICTION GUARANTEE & LEAKAGE PREVENTION**:
> All input features assembled into the final MLlib `features` vector represent information
> knowable **strictly before** a movie's release.
> Post-release metrics (`averageRating`, `numVotes`) and ground-truth target columns (`success`, `label`)
> are strictly quarantined from the feature matrix.

---

## 1. Target Variable Definition & Threshold Comparison

### Definition
A movie is defined as a retrospective audience success if it achieves:
$$\text{averageRating} \ge 7.0 \quad \text{AND} \quad \text{numVotes} \ge 10,000$$

- `success = 1` / `label = 1.0`: High-quality, widely seen feature film.
- `success = 0` / `label = 0.0`: Lower-rated or niche-audience film.

### Threshold Evaluation on Rated Movies (351,468 records):
| Candidate Definition | Min Rating | Min Votes | Success Count | Success % | Less Success Count | Less Success % | Class Imbalance |
|---|---|---|---|---|---|---|---|
| Rating >= 7.0 & Votes >= 1,000 | 7.0 | 1,000 | 14,186 | 4.04% | 337,282 | 95.96% | 1 : 23.8 |
| Rating >= 7.0 & Votes >= 5,000 | 7.0 | 5,000 | 7,050 | 2.01% | 344,418 | 97.99% | 1 : 48.9 |
| Rating >= 7.0 & Votes >= 10,000 (Selected) | 7.0 | 10,000 | 4,968 | 1.41% | 346,500 | 98.59% | 1 : 69.7 |
| Rating >= 7.0 & Votes >= 25,000 | 7.0 | 25,000 | 3,093 | 0.88% | 348,375 | 99.12% | 1 : 112.6 |
| Rating >= 6.5 & Votes >= 10,000 | 6.5 | 10,000 | 7,422 | 2.11% | 344,046 | 97.89% | 1 : 46.4 |
| Rating >= 6.0 & Votes >= 10,000 | 6.0 | 10,000 | 9,704 | 2.76% | 341,764 | 97.24% | 1 : 35.2 |


### Justification & Limitations
- **Industry Validity**: In cinema analytics, a movie must achieve both critical approval (rating $\ge 7.0$) and significant cultural reach (votes $\ge 10,000$) to represent a recognized hit.
- **Class Imbalance**: With **4,968 positive instances (1.41%)** versus **346,467 negative instances (98.59%)**, the target exhibits a ~1:70 class ratio. Phase 4 models should address this using class weighting, PR-AUC evaluation, and probability calibration.
- **Exclusion of Unrated Titles**: **408,864 movies (53.77%)** lack public IMDb ratings or votes. These titles are intentionally excluded from supervised training to prevent injecting unmeasured noise into the ground truth.

---

## 2. Data Leakage Prevention & Excluded Columns

| Column Name | Category | Exclusion Rationale |
|---|---|---|
| `averageRating` | Post-Release Metric | Directly defines user satisfaction after theatrical/digital distribution. |
| `numVotes` | Post-Release Metric | Directly reflects audience size and engagement post-release. |
| `success` | Target Label | Integer ground truth label (1 or 0). |
| `label` | Target Label | Double ground truth label (1.0 or 0.0) for Spark MLlib. |
| `tconst` | Key / Metadata | Non-predictive unique alphanumeric identifier; preserved only as record key. |
| `titleType` | Constant | Invariant ('movie') across all records in the dataset. |
| `primaryTitle` / `originalTitle` | Text Metadata | Unstructured title strings; preserved as human-readable metadata. |
| `endYear` | TV Metric | Invariant null column for feature films. |
| `directors` / `writers` | Raw Identifiers | High-cardinality nominal ID strings (`nm...`); transformed into structural count and existence flags. |

---

## 3. Feature Selection & Engineering

A total of **36 pre-release features** were engineered and assembled:

### A. Numerical & Metadata Features:
1. `startYear` (Integer): Release year, capturing industry macro-trends and production era.
2. `runtimeMinutes_imputed` (Double): Film duration in minutes, with missing values median-imputed.
3. `isAdult` (Integer): Binary content rating indicator (0 = general, 1 = adult).
4. `runtime_missing` (Integer): Binary indicator (1 if original runtime was null, 0 otherwise).

### B. Structural Talent & Crew Features:
5. `has_director` (Integer): 1 if at least one director is credited, 0 otherwise.
6. `director_count` (Integer): Total number of credited directors.
7. `has_writer` (Integer): 1 if at least one writer is credited, 0 otherwise.
8. `writer_count` (Integer): Total number of credited writers.

### C. Multi-Label Genre Binary Features (28 features):
Dynamically discovered and encoded into individual binary flags:
`genre_Action`, `genre_Adult`, `genre_Adventure`, `genre_Animation`, `genre_Biography`, `genre_Comedy`, `genre_Crime`, `genre_Documentary`, `genre_Drama`, `genre_Family`, `genre_Fantasy`, `genre_Film_Noir`, `genre_Game_Show`, `genre_History`, `genre_Horror`, `genre_Music`, `genre_Musical`, `genre_Mystery`, `genre_News`, `genre_Reality_TV`, `genre_Romance`, `genre_Sci_Fi`, `genre_Sport`, `genre_Talk_Show`, `genre_Thriller`, `genre_War`, `genre_Western`, `genre_Unknown`

---

## 4. Missing-Value Handling Summary

| Feature Column | Original Null Count | Original Null % | Treatment Strategy | Post-Treatment Nulls |
|---|---|---|---|---|
| `startYear` | 33 | 0.009% | Removed invalid records (< 1850 or null) required for chronological split | 0 |
| `runtimeMinutes` | 29,743 | 8.46% | Median imputed (90.0 min) + `runtime_missing` flag | 0 |
| `isAdult` | 0 | 0.00% | None needed (complete) | 0 |
| `genres` | 11,476 | 3.27% | Multi-label 0 for all genres + `genre_Unknown = 1` | 0 |
| `directors` | 4,657 | 1.33% | Transformed into `has_director = 0`, `director_count = 0` | 0 |
| `writers` | 43,957 | 12.51% | Transformed into `has_writer = 0`, `writer_count = 0` | 0 |

---

## 5. Chronological Train / Test Split

A strictly temporal train/test split was applied to reflect real-world predictive deployment:

- **Split Cutoff Year**: **2018**
- **Training Set ($\le 2018$)**: 268,188 movies (76.3% of modeling data)
- **Testing Set ($> 2018$)**: 83,247 movies (23.7% of modeling data)

### Class Distribution Across Splits:
| Dataset Split | Period | Total Movies | Success (1) | Success % | Less Success (0) | Less Success % |
|---|---|---|---|---|---|---|
| **Training Set** | 1894 – 2018 | 268,188 | 4,192 | 1.56% | 263,996 | 98.44% |
| **Testing Set** | 2019 – 2025 | 83,247 | 776 | 0.93% | 82,471 | 99.07% |
| **Combined Modeling** | 1894 – 2025 | 351,435 | 4,968 | 1.41% | 346,467 | 98.59% |

- **Temporal Integrity**: Zero overlap in release dates between train and test sets.
- **Leakage Prevention**: Imputer median (90.0 minutes) was computed exclusively on the training set and applied to the test set.

---

## 6. Generated ML Dataset Files

| Dataset Name | Output Path | Record Count | Features Vector Dimension | Storage Size |
|---|---|---|---|---|
| **Full ML Features** | `data/processed/ml_features.parquet` | 351,435 | 36 | 12.64 MB |
| **Training Set** | `data/processed/training_dataset.parquet` | 268,188 | 36 | 9.59 MB |
| **Testing Set** | `data/processed/testing_dataset.parquet` | 83,247 | 36 | 2.92 MB |

---

## 7. Limitations & Modeling Recommendations for Phase 4

1. **Severe Imbalance**: Accuracy is an uninformative metric for ~1.4% hit prediction. Phase 4 evaluation should prioritize **PR-AUC**, **ROC-AUC**, and **F1-Score**.
2. **Missing Cast/Language Signal**: Pre-release predictors currently capture macro genres, era, runtime, and credit structure. Future iterations can incorporate localized language/region from `title.akas` if computational resources permit.
3. **No Retrospective Leakage**: Because vote count and ratings are completely quarantined, models will rely strictly on pre-release properties.
