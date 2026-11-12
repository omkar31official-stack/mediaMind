"""MediaMind - End-to-end Feature Engineering and ML Dataset Builder."""

from __future__ import annotations

import argparse
import datetime
import logging
import shutil
import sys
import time
from pathlib import Path
from typing import Any, Dict, List

from pyspark.sql import DataFrame
from pyspark.sql import functions as F

from src.features.preprocessor import (
    build_ml_pipeline,
    clean_missing_records,
    fit_and_transform_pipeline,
)
from src.features.selector import (
    EXCLUDED_IDENTIFIER_COLUMNS,
    EXCLUDED_LEAKAGE_COLUMNS,
    discover_genres,
    prepare_candidate_features,
)
from src.features.target import (
    DEFAULT_MIN_RATING,
    DEFAULT_MIN_VOTES,
    add_target_label,
    compare_thresholds,
    filter_rated_movies,
)
from src.ingestion.config import (
    LOGS_DIR,
    PROCESSED_DATA_DIR,
    REPORTS_DIR,
    ensure_directories,
    get_spark_session,
)

logger = logging.getLogger(__name__)


def setup_fe_logging(log_dir: Path) -> Path:
    """Configure logging for the Feature Engineering pipeline."""
    log_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = log_dir / f"feature_engineering_{timestamp}.log"
    latest_log = log_dir / "feature_engineering.log"

    formatter = logging.Formatter(
        "[%(asctime)s] [%(levelname)s] [%(name)s]: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)

    latest_handler = logging.FileHandler(latest_log, mode="w", encoding="utf-8")
    latest_handler.setLevel(logging.INFO)
    latest_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    root_logger.handlers = []
    root_logger.addHandler(file_handler)
    root_logger.addHandler(latest_handler)
    root_logger.addHandler(console_handler)

    return log_file


def generate_feature_engineering_report(
    metrics: Dict[str, Any],
    report_path: Path,
) -> None:
    """Generate comprehensive Markdown report documenting feature engineering decisions."""
    report_path.parent.mkdir(parents=True, exist_ok=True)

    threshold_rows = ""
    for row in metrics["threshold_comparison"]:
        threshold_rows += (
            f"| {row['name']} | {row['min_rating']} | {row['min_votes']:,} | "
            f"{row['success_count']:,} | {row['success_pct']:.2f}% | "
            f"{row['unsuccess_count']:,} | {row['unsuccess_pct']:.2f}% | "
            f"1 : {row['imbalance_ratio']:.1f} |\n"
        )

    selected_features_list = "\n".join(
        f"- `{feat}`" for feat in metrics["selected_features"]
    )

    leakage_columns_list = "\n".join(
        f"- `{col}` (Reason: {reason})"
        for col, reason in metrics["leakage_exclusions"].items()
    )

    content = f"""# MediaMind – Phase 3: Feature Engineering and ML Dataset Preparation Report

- **Generated At**: {datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
- **Source Dataset**: `data/processed/movies_integrated.parquet`
- **Total Initial Records**: {metrics['total_raw_movies']:,} feature films
- **Pipeline Execution Time**: {metrics['duration_seconds']:.2f} seconds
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
$$\\text{{averageRating}} \\ge {metrics['min_rating']} \\quad \\text{{AND}} \\quad \\text{{numVotes}} \\ge {metrics['min_votes']:,}$$

- `success = 1` / `label = 1.0`: High-quality, widely seen feature film.
- `success = 0` / `label = 0.0`: Lower-rated or niche-audience film.

### Threshold Evaluation on Rated Movies ({metrics['total_rated']:,} records):
| Candidate Definition | Min Rating | Min Votes | Success Count | Success % | Less Success Count | Less Success % | Class Imbalance |
|---|---|---|---|---|---|---|---|
{threshold_rows}

### Justification & Limitations
- **Industry Validity**: In cinema analytics, a movie must achieve both critical approval (rating $\ge 7.0$) and significant cultural reach (votes $\ge 10,000$) to represent a recognized hit.
- **Class Imbalance**: With **{metrics['success_count']:,} positive instances ({metrics['success_pct']:.2f}%)** versus **{metrics['unsuccess_count']:,} negative instances ({metrics['unsuccess_pct']:.2f}%)**, the target exhibits a ~1:70 class ratio. Phase 4 models should address this using class weighting, PR-AUC evaluation, and probability calibration.
- **Exclusion of Unrated Titles**: **{metrics['unrated_excluded']:,} movies ({metrics['unrated_pct']:.2f}%)** lack public IMDb ratings or votes. These titles are intentionally excluded from supervised training to prevent injecting unmeasured noise into the ground truth.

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

A total of **{len(metrics['selected_features'])} pre-release features** were engineered and assembled:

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

### C. Multi-Label Genre Binary Features ({len(metrics['genre_features'])} features):
Dynamically discovered and encoded into individual binary flags:
{", ".join(f"`{g}`" for g in metrics['genre_features'])}

---

## 4. Missing-Value Handling Summary

| Feature Column | Original Null Count | Original Null % | Treatment Strategy | Post-Treatment Nulls |
|---|---|---|---|---|
| `startYear` | {metrics['missing_startYear_initial']:,} | {metrics['missing_startYear_initial']/metrics['total_rated']*100:.3f}% | Removed invalid records (< 1850 or null) required for chronological split | 0 |
| `runtimeMinutes` | {metrics['missing_runtime_initial']:,} | {metrics['missing_runtime_initial']/metrics['total_rated']*100:.2f}% | Median imputed ({metrics['runtime_median_imputed']:.1f} min) + `runtime_missing` flag | 0 |
| `isAdult` | 0 | 0.00% | None needed (complete) | 0 |
| `genres` | {metrics['missing_genres_initial']:,} | {metrics['missing_genres_initial']/metrics['total_rated']*100:.2f}% | Multi-label 0 for all genres + `genre_Unknown = 1` | 0 |
| `directors` | {metrics['missing_directors_initial']:,} | {metrics['missing_directors_initial']/metrics['total_rated']*100:.2f}% | Transformed into `has_director = 0`, `director_count = 0` | 0 |
| `writers` | {metrics['missing_writers_initial']:,} | {metrics['missing_writers_initial']/metrics['total_rated']*100:.2f}% | Transformed into `has_writer = 0`, `writer_count = 0` | 0 |

---

## 5. Chronological Train / Test Split

A strictly temporal train/test split was applied to reflect real-world predictive deployment:

- **Split Cutoff Year**: **{metrics['cutoff_year']}**
- **Training Set ($\le {metrics['cutoff_year']}$)**: {metrics['train_count']:,} movies ({metrics['train_pct']:.1f}% of modeling data)
- **Testing Set ($> {metrics['cutoff_year']}$)**: {metrics['test_count']:,} movies ({metrics['test_pct']:.1f}% of modeling data)

### Class Distribution Across Splits:
| Dataset Split | Period | Total Movies | Success (1) | Success % | Less Success (0) | Less Success % |
|---|---|---|---|---|---|---|
| **Training Set** | 1894 – {metrics['cutoff_year']} | {metrics['train_count']:,} | {metrics['train_success']:,} | {metrics['train_success_pct']:.2f}% | {metrics['train_unsuccess']:,} | {metrics['train_unsuccess_pct']:.2f}% |
| **Testing Set** | {metrics['cutoff_year'] + 1} – 2025 | {metrics['test_count']:,} | {metrics['test_success']:,} | {metrics['test_success_pct']:.2f}% | {metrics['test_unsuccess']:,} | {metrics['test_unsuccess_pct']:.2f}% |
| **Combined Modeling** | 1894 – 2025 | {metrics['modeling_total']:,} | {metrics['success_count']:,} | {metrics['success_pct']:.2f}% | {metrics['unsuccess_count']:,} | {metrics['unsuccess_pct']:.2f}% |

- **Temporal Integrity**: Zero overlap in release dates between train and test sets.
- **Leakage Prevention**: Imputer median ({metrics['runtime_median_imputed']:.1f} minutes) was computed exclusively on the training set and applied to the test set.

---

## 6. Generated ML Dataset Files

| Dataset Name | Output Path | Record Count | Features Vector Dimension | Storage Size |
|---|---|---|---|---|
| **Full ML Features** | `data/processed/ml_features.parquet` | {metrics['modeling_total']:,} | {len(metrics['selected_features'])} | {metrics['size_ml_features']:.2f} MB |
| **Training Set** | `data/processed/training_dataset.parquet` | {metrics['train_count']:,} | {len(metrics['selected_features'])} | {metrics['size_train']:.2f} MB |
| **Testing Set** | `data/processed/testing_dataset.parquet` | {metrics['test_count']:,} | {len(metrics['selected_features'])} | {metrics['size_test']:.2f} MB |

---

## 7. Limitations & Modeling Recommendations for Phase 4

1. **Severe Imbalance**: Accuracy is an uninformative metric for ~1.4% hit prediction. Phase 4 evaluation should prioritize **PR-AUC**, **ROC-AUC**, and **F1-Score**.
2. **Missing Cast/Language Signal**: Pre-release predictors currently capture macro genres, era, runtime, and credit structure. Future iterations can incorporate localized language/region from `title.akas` if computational resources permit.
3. **No Retrospective Leakage**: Because vote count and ratings are completely quarantined, models will rely strictly on pre-release properties.
"""

    with open(report_path, "w", encoding="utf-8") as f:
        f.write(content)
    logger.info("Feature engineering report successfully written to %s", report_path)


def run_feature_engineering(
    driver_memory: str = "3g",
    cutoff_year: int = 2018,
    min_rating: float = DEFAULT_MIN_RATING,
    min_votes: int = DEFAULT_MIN_VOTES,
) -> int:
    """Execute complete Phase 3 Feature Engineering pipeline."""
    ensure_directories()
    setup_fe_logging(LOGS_DIR)
    logger = logging.getLogger("MediaMind.Features")

    start_time = time.time()
    logger.info("Starting Phase 3 Feature Engineering Pipeline at %s", datetime.datetime.now())

    # 1. Storage Pre-Check
    usage = shutil.disk_usage(PROCESSED_DATA_DIR)
    free_gb = usage.free / (1024**3)
    logger.info("Storage pre-check: %.2f GB free on Storage partition.", free_gb)
    if free_gb < 1.0:
        logger.error("Insufficient disk space (< 1.0 GB free). Aborting.")
        return 1

    input_parquet = PROCESSED_DATA_DIR / "movies_integrated.parquet"
    if not input_parquet.exists():
        logger.error("Source dataset not found at %s. Run Phase 1 first.", input_parquet)
        return 1

    spark = None
    try:
        spark = get_spark_session(
            app_name="MediaMind-FeatureEngineering",
            driver_memory=driver_memory,
        )
        logger.info("SparkSession initialized (version %s)", spark.version)

        # 2. Load Integrated Movie Dataset
        logger.info("Loading integrated movies from %s...", input_parquet)
        df_raw = spark.read.parquet(str(input_parquet))
        total_raw_movies = df_raw.count()
        logger.info("Loaded %d total feature film records.", total_raw_movies)

        # 3. Filter Unrated Movies
        logger.info("=== STEP 1: Filtering Unrated Movies ===")
        df_rated, _, unrated_excluded = filter_rated_movies(df_raw)
        total_rated = df_rated.count()
        unrated_pct = (unrated_excluded / total_raw_movies * 100) if total_raw_movies > 0 else 0.0

        # 4. Compare Target Thresholds
        logger.info("=== STEP 2: Comparing Target Thresholds ===")
        threshold_comparison = compare_thresholds(df_rated)
        for t in threshold_comparison:
            logger.info(
                "Threshold '%s': %d success (%.2f%%) vs %d unsuccess (%.2f%%)",
                t["name"],
                t["success_count"],
                t["success_pct"],
                t["unsuccess_count"],
                t["unsuccess_pct"],
            )

        # 5. Add Target Label
        logger.info("=== STEP 3: Assigning Target Labels (Rating >= %.1f, Votes >= %d) ===", min_rating, min_votes)
        df_labeled = add_target_label(df_rated, min_rating=min_rating, min_votes=min_votes)

        # 6. Clean Invalid startYear (required for chronological split)
        logger.info("=== STEP 4: Cleaning Missing / Invalid Temporal Records ===")
        missing_startYear_initial = df_labeled.filter(F.col("startYear").isNull()).count()
        missing_runtime_initial = df_labeled.filter(F.col("runtimeMinutes").isNull()).count()
        missing_genres_initial = df_labeled.filter(F.col("genres").isNull() | (F.col("genres") == "\\N")).count()
        missing_directors_initial = df_labeled.filter(F.col("directors").isNull() | (F.col("directors") == "\\N")).count()
        missing_writers_initial = df_labeled.filter(F.col("writers").isNull() | (F.col("writers") == "\\N")).count()

        df_clean, removed_invalid_year = clean_missing_records(df_labeled)
        modeling_total = df_clean.count()

        # 7. Chronological Train / Test Split
        logger.info("=== STEP 5: Splitting Data Chronologically at Cutoff Year %d ===", cutoff_year)
        train_raw = df_clean.filter(F.col("startYear") <= cutoff_year)
        test_raw = df_clean.filter(F.col("startYear") > cutoff_year)

        train_count = train_raw.count()
        test_count = test_raw.count()
        train_pct = (train_count / modeling_total * 100) if modeling_total > 0 else 0.0
        test_pct = (test_count / modeling_total * 100) if modeling_total > 0 else 0.0

        train_success = train_raw.filter(F.col("success") == 1).count()
        train_unsuccess = train_count - train_success
        train_success_pct = (train_success / train_count * 100) if train_count > 0 else 0.0
        train_unsuccess_pct = 100.0 - train_success_pct

        test_success = test_raw.filter(F.col("success") == 1).count()
        test_unsuccess = test_count - test_success
        test_success_pct = (test_success / test_count * 100) if test_count > 0 else 0.0
        test_unsuccess_pct = 100.0 - test_success_pct

        success_count = train_success + test_success
        unsuccess_count = train_unsuccess + test_unsuccess
        success_pct = (success_count / modeling_total * 100) if modeling_total > 0 else 0.0
        unsuccess_pct = 100.0 - success_pct

        logger.info(
            "Split results -> Train: %d (%.1f%%, %d success [%.2f%%]) | Test: %d (%.1f%%, %d success [%.2f%%])",
            train_count,
            train_pct,
            train_success,
            train_success_pct,
            test_count,
            test_pct,
            test_success,
            test_success_pct,
        )

        # 8. Discover Genres and Prepare Candidate Features
        logger.info("=== STEP 6: Discovering Genres and Engineering Pre-Release Features ===")
        discovered_genres = discover_genres(df_clean)

        train_candidates, selected_features = prepare_candidate_features(train_raw, discovered_genres)
        test_candidates, _ = prepare_candidate_features(test_raw, discovered_genres)
        full_candidates, _ = prepare_candidate_features(df_clean, discovered_genres)

        genre_features = [f for f in selected_features if f.startswith("genre_")]

        # 9. Build and Fit MLlib Pipeline (Median Runtime Imputation + VectorAssembler)
        logger.info("=== STEP 7: Fitting MLlib Preprocessing Pipeline ===")
        pipeline, vector_inputs = build_ml_pipeline(
            feature_cols=selected_features,
            runtime_imputation_strategy="median",
            output_vector_col="features",
        )

        # Fit exclusively on training data
        pipeline_model, train_transformed, test_transformed = fit_and_transform_pipeline(
            pipeline=pipeline,
            train_df=train_candidates,
            test_df=test_candidates,
        )
        full_transformed = pipeline_model.transform(full_candidates)

        # Compute median runtime learned by imputer
        imputer_model = pipeline_model.stages[0]
        runtime_median_imputed = float(imputer_model.surrogateDF.select("runtimeMinutes").first()[0])
        logger.info("Learned training median runtime for imputation: %.1f minutes", runtime_median_imputed)

        # 10. Columns to Save
        # Preserve primary key metadata, targets, and engineered feature columns
        metadata_cols = ["tconst", "primaryTitle", "startYear", "success", "label", "features"]
        feature_cols_to_keep = [col for col in vector_inputs if col not in metadata_cols]
        output_columns = metadata_cols + feature_cols_to_keep

        train_final = train_transformed.select(*output_columns)
        test_final = test_transformed.select(*output_columns)
        full_final = full_transformed.select(*output_columns)

        # 11. Save Datasets to Parquet
        logger.info("=== STEP 8: Saving Processed Datasets ===")
        train_path = PROCESSED_DATA_DIR / "training_dataset.parquet"
        test_path = PROCESSED_DATA_DIR / "testing_dataset.parquet"
        full_path = PROCESSED_DATA_DIR / "ml_features.parquet"

        logger.info("Writing %s...", train_path)
        train_final.write.mode("overwrite").parquet(str(train_path))

        logger.info("Writing %s...", test_path)
        test_final.write.mode("overwrite").parquet(str(test_path))

        logger.info("Writing %s...", full_path)
        full_final.write.mode("overwrite").parquet(str(full_path))

        # Measure file sizes
        def get_dir_size_mb(path: Path) -> float:
            return sum(f.stat().st_size for f in path.glob("**/*") if f.is_file()) / (1024**2)

        size_train = get_dir_size_mb(train_path)
        size_test = get_dir_size_mb(test_path)
        size_full = get_dir_size_mb(full_path)
        logger.info(
            "Datasets saved: train=%.2f MB, test=%.2f MB, full=%.2f MB",
            size_train,
            size_test,
            size_full,
        )

        # 12. Verify Datasets by Reading Back
        logger.info("=== STEP 9: Verifying Output Datasets ===")
        read_train = spark.read.parquet(str(train_path))
        read_test = spark.read.parquet(str(test_path))
        read_full = spark.read.parquet(str(full_path))

        assert read_train.count() == train_count, f"Train count mismatch: {read_train.count()} != {train_count}"
        assert read_test.count() == test_count, f"Test count mismatch: {read_test.count()} != {test_count}"
        assert read_full.count() == modeling_total, f"Full count mismatch: {read_full.count()} != {modeling_total}"
        assert "features" in read_train.columns, "Vector 'features' column missing in training_dataset.parquet"
        assert "label" in read_train.columns, "Target 'label' column missing in training_dataset.parquet"
        assert "success" in read_train.columns, "Target 'success' column missing in training_dataset.parquet"
        logger.info("Dataset verification PASSED. All Parquet datasets read back cleanly.")

        # 13. Generate Documentation Report
        logger.info("=== STEP 10: Writing Feature Engineering Report ===")
        duration = time.time() - start_time
        metrics: Dict[str, Any] = {
            "total_raw_movies": total_raw_movies,
            "total_rated": total_rated,
            "unrated_excluded": unrated_excluded,
            "unrated_pct": unrated_pct,
            "modeling_total": modeling_total,
            "min_rating": min_rating,
            "min_votes": min_votes,
            "success_count": success_count,
            "unsuccess_count": unsuccess_count,
            "success_pct": success_pct,
            "unsuccess_pct": unsuccess_pct,
            "threshold_comparison": threshold_comparison,
            "cutoff_year": cutoff_year,
            "train_count": train_count,
            "train_pct": train_pct,
            "train_success": train_success,
            "train_unsuccess": train_unsuccess,
            "train_success_pct": train_success_pct,
            "train_unsuccess_pct": train_unsuccess_pct,
            "test_count": test_count,
            "test_pct": test_pct,
            "test_success": test_success,
            "test_unsuccess": test_unsuccess,
            "test_success_pct": test_success_pct,
            "test_unsuccess_pct": test_unsuccess_pct,
            "missing_startYear_initial": missing_startYear_initial,
            "missing_runtime_initial": missing_runtime_initial,
            "missing_genres_initial": missing_genres_initial,
            "missing_directors_initial": missing_directors_initial,
            "missing_writers_initial": missing_writers_initial,
            "runtime_median_imputed": runtime_median_imputed,
            "selected_features": vector_inputs,
            "genre_features": genre_features,
            "leakage_exclusions": {
                "averageRating": "Post-release audience reception metric",
                "numVotes": "Post-release audience engagement metric",
                "success": "Ground-truth target indicator",
                "label": "Spark MLlib label column",
            },
            "size_train": size_train,
            "size_test": size_test,
            "size_ml_features": size_full,
            "duration_seconds": duration,
        }

        report_path = REPORTS_DIR / "feature_engineering_report.md"
        generate_feature_engineering_report(metrics, report_path)

        logger.info("Phase 3 Feature Engineering completed successfully in %.2f seconds.", duration)
        return 0

    except Exception as exc:
        logger.exception("Feature engineering pipeline encountered an error: %s", exc)
        return 1
    finally:
        if spark is not None:
            spark.stop()
            logger.info("SparkSession stopped.")


def main() -> None:
    parser = argparse.ArgumentParser(description="MediaMind Phase 3 Feature Engineering")
    parser.add_argument("--driver-memory", default="3g", help="Spark driver memory allocation")
    parser.add_argument("--cutoff-year", type=int, default=2018, help="Chronological split cutoff year")
    args = parser.parse_args()

    code = run_feature_engineering(
        driver_memory=args.driver_memory,
        cutoff_year=args.cutoff_year,
    )
    sys.exit(code)


if __name__ == "__main__":
    main()

