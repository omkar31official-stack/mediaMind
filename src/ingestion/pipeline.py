"""MediaMind - Main Ingestion Pipeline Orchestrator."""

from __future__ import annotations

import argparse
import datetime
import json
import logging
import sys
import time
from pathlib import Path
from typing import Dict, List

from src.ingestion.config import (
    ALL_DATASET_SPECS,
    LOGS_DIR,
    PROCESSED_DATA_DIR,
    RAW_DATA_DIR,
    REPORTS_DIR,
    REQUIRED_DATASETS,
    ensure_directories,
    get_spark_session,
)
from src.ingestion.integrator import integrate_movies, save_as_parquet
from src.ingestion.loader import load_raw_dataset
from src.ingestion.validator import DatasetValidationResult, validate_dataset


def setup_logging(log_dir: Path) -> Path:
    """Configure file and console logging."""
    log_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = log_dir / f"ingestion_{timestamp}.log"
    latest_log = log_dir / "ingestion.log"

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


def format_report_markdown(
    execution_start: str,
    execution_duration: float,
    validation_results: List[DatasetValidationResult],
    integration_stats: Dict[str, any],
    output_files: List[Dict[str, any]],
    status: str,
) -> str:
    """Generate a clean, structured Markdown ingestion report."""
    lines: List[str] = [
        "# MediaMind – Data Ingestion & Validation Report",
        "",
        f"- **Execution Timestamp**: {execution_start}",
        f"- **Pipeline Status**: **{status}**",
        f"- **Total Duration**: {execution_duration:.2f} seconds ({execution_duration/60:.2f} minutes)",
        f"- **Project Root**: `/media/omkar/Storage/MediaMind`",
        "",
        "---",
        "",
        "## 1. Raw Dataset Validation Summary",
        "",
        "| Dataset | File | Compressed Size | Records | Duplicates | Duplicate % | Schema Check |",
        "|---|---|---|---|---|---|---|",
    ]

    for res in validation_results:
        spec = ALL_DATASET_SPECS[res.dataset_name]
        raw_file = RAW_DATA_DIR / spec["filename"]
        size_str = (
            f"{raw_file.stat().st_size / (1024*1024):.1f} MB"
            if raw_file.exists()
            else "N/A"
        )
        schema_badge = " PASS " if res.schema_matched else " FAIL "
        lines.append(
            f"| `{res.dataset_name}` | `{spec['filename']}` | {size_str} | "
            f"{res.record_count:,} | {res.duplicate_count:,} | {res.duplicate_rate}% | {schema_badge} |"
        )

    lines.extend([
        "",
        "### Detailed Null Value Statistics",
        "",
    ])

    for res in validation_results:
        lines.append(f"#### `{res.dataset_name}` ({res.record_count:,} total records)")
        lines.append("")
        lines.append("| Column | Null Count | Null % |")
        lines.append("|---|---|---|")
        for col in res.columns:
            cnt = res.null_counts.get(col, 0)
            pct = res.null_percentages.get(col, 0.0)
            lines.append(f"| `{col}` | {cnt:,} | {pct:.2f}% |")
        lines.append("")

        if res.invalid_record_counts:
            lines.append("**Domain Anomalies Detected (preserved, not deleted):**")
            for anom, acnt in res.invalid_record_counts.items():
                lines.append(f"- `{anom}`: {acnt:,} records")
            lines.append("")

    lines.extend([
        "---",
        "",
        "## 2. Dataset Integration Statistics",
        "",
        "The primary feature film dataset was constructed by left-joining `title.basics` with `title.ratings` and `title.crew` on `tconst`.",
        "",
        "| Metric | Count | Percentage |",
        "|---|---|---|",
        f"| Total Titles in `title.basics` | {integration_stats.get('total_basics_records', 0):,} | 100.0% |",
        f"| Feature Films (`titleType = 'movie'`) | {integration_stats.get('feature_film_count', 0):,} | {integration_stats.get('feature_film_count', 0) / max(1, integration_stats.get('total_basics_records', 1)) * 100:.2f}% |",
        f"| Movies with IMDb Ratings | {integration_stats.get('movies_with_ratings', 0):,} | {integration_stats.get('movies_with_ratings', 0) / max(1, integration_stats.get('feature_film_count', 1)) * 100:.2f}% |",
        f"| Unrated Movies | {integration_stats.get('movies_unrated', 0):,} | {integration_stats.get('movies_unrated', 0) / max(1, integration_stats.get('feature_film_count', 1)) * 100:.2f}% |",
        f"| Movies with Director Information | {integration_stats.get('movies_with_directors', 0):,} | {integration_stats.get('movies_with_directors', 0) / max(1, integration_stats.get('feature_film_count', 1)) * 100:.2f}% |",
        f"| Movies with Writer Information | {integration_stats.get('movies_with_writers', 0):,} | {integration_stats.get('movies_with_writers', 0) / max(1, integration_stats.get('feature_film_count', 1)) * 100:.2f}% |",
        f"| **Final Integrated Movie Records** | **{integration_stats.get('output_records', 0):,}** | **100.0%** |",
        "",
        "> [!IMPORTANT]",
        "> **Pre-Release vs Post-Release Distinction**:",
        "> `averageRating` and `numVotes` are audience post-release evaluation metrics.",
        "> They are included for performance analysis and target creation, but MUST NOT be used as input features in pre-release predictive models.",
        "",
        "---",
        "",
        "## 3. Output Processed Parquet Datasets",
        "",
        "| Dataset Name | Destination Path | Size on Disk | Partitioning |",
        "|---|---|---|---|",
    ])

    for out in output_files:
        lines.append(
            f"| `{out['name']}` | `{out['path']}` | {out['size']} | {out['partitioning']} |"
        )

    lines.extend([
        "",
        "---",
        "",
        "## 4. Pipeline Execution Summary",
        "",
        "- Original raw `.tsv.gz` archives in `data/raw/` were completely preserved.",
        "- No records were silently deleted.",
        "- Output Parquet files are stored on the Media Storage partition.",
    ])

    return "\n".join(lines)


def run_pipeline(
    include_optional: bool = False,
    driver_memory: str = "3g",
) -> int:
    """Execute the full IMDb ingestion, validation, and integration pipeline."""
    ensure_directories()
    log_file = setup_logging(LOGS_DIR)
    logger = logging.getLogger("MediaMind.Pipeline")

    start_time = time.time()
    start_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    logger.info("Starting MediaMind IMDb Ingestion Pipeline at %s", start_str)

    spark = None
    status = "SUCCESS"
    validation_results: List[DatasetValidationResult] = []
    integration_stats: Dict[str, any] = {}
    output_files: List[Dict[str, any]] = []

    try:
        spark = get_spark_session(driver_memory=driver_memory)
        logger.info(
            "SparkSession initialized (version %s, master %s)",
            spark.version,
            spark.sparkContext.master,
        )

        # 1. Load Required Datasets
        logger.info("=== STEP 1: Loading Required Datasets ===")
        basics_df = load_raw_dataset(spark, "title.basics")
        ratings_df = load_raw_dataset(spark, "title.ratings")
        crew_df = load_raw_dataset(spark, "title.crew")

        # 2. Validation
        logger.info("=== STEP 2: Running Data Validation ===")
        val_basics = validate_dataset(basics_df, "title.basics")
        val_ratings = validate_dataset(ratings_df, "title.ratings")
        val_crew = validate_dataset(crew_df, "title.crew")

        validation_results.extend([val_basics, val_ratings, val_crew])

        if include_optional:
            logger.info("=== Validating Optional Datasets ===")
            for opt_key in ["name.basics", "title.akas", "title.principals"]:
                try:
                    opt_df = load_raw_dataset(spark, opt_key)
                    val_opt = validate_dataset(opt_df, opt_key, compute_domain_checks=False)
                    validation_results.append(val_opt)
                except Exception as exc:
                    logger.warning("Optional dataset '%s' validation skipped: %s", opt_key, exc)

        # 3. Integration: Feature Films
        logger.info("=== STEP 3: Integrating Movie Dataset ===")
        movies_integrated_df, stats = integrate_movies(
            basics_df, ratings_df, crew_df, title_type="movie"
        )
        integration_stats = stats.to_dict()

        # 4. Save to Processed Parquet
        logger.info("=== STEP 4: Writing Output Parquet Files ===")
        movies_parquet_path = PROCESSED_DATA_DIR / "movies_integrated.parquet"
        save_as_parquet(
            movies_integrated_df,
            movies_parquet_path,
            num_partitions=4,
            mode="overwrite",
        )
        integration_stats["output_path"] = str(movies_parquet_path)

        # Calculate directory size
        movies_size = sum(
            f.stat().st_size
            for f in movies_parquet_path.rglob("*")
            if f.is_file()
        ) / (1024 * 1024)

        output_files.append({
            "name": "movies_integrated.parquet",
            "path": str(movies_parquet_path.relative_to(PROCESSED_DATA_DIR.parent.parent)),
            "size": f"{movies_size:.2f} MB",
            "partitioning": "Coalesced (4 files)",
        })

        # Also save the clean title_basics and title_ratings to parquet for modular downstream access
        basics_parquet_path = PROCESSED_DATA_DIR / "title_basics.parquet"
        save_as_parquet(basics_df, basics_parquet_path, num_partitions=8, mode="overwrite")
        basics_size = sum(
            f.stat().st_size
            for f in basics_parquet_path.rglob("*")
            if f.is_file()
        ) / (1024 * 1024)

        output_files.append({
            "name": "title_basics.parquet",
            "path": str(basics_parquet_path.relative_to(PROCESSED_DATA_DIR.parent.parent)),
            "size": f"{basics_size:.2f} MB",
            "partitioning": "Coalesced (8 files)",
        })

        ratings_parquet_path = PROCESSED_DATA_DIR / "title_ratings.parquet"
        save_as_parquet(ratings_df, ratings_parquet_path, num_partitions=2, mode="overwrite")
        ratings_size = sum(
            f.stat().st_size
            for f in ratings_parquet_path.rglob("*")
            if f.is_file()
        ) / (1024 * 1024)

        output_files.append({
            "name": "title_ratings.parquet",
            "path": str(ratings_parquet_path.relative_to(PROCESSED_DATA_DIR.parent.parent)),
            "size": f"{ratings_size:.2f} MB",
            "partitioning": "Coalesced (2 files)",
        })

        crew_parquet_path = PROCESSED_DATA_DIR / "title_crew.parquet"
        save_as_parquet(crew_df, crew_parquet_path, num_partitions=4, mode="overwrite")
        crew_size = sum(
            f.stat().st_size
            for f in crew_parquet_path.rglob("*")
            if f.is_file()
        ) / (1024 * 1024)

        output_files.append({
            "name": "title_crew.parquet",
            "path": str(crew_parquet_path.relative_to(PROCESSED_DATA_DIR.parent.parent)),
            "size": f"{crew_size:.2f} MB",
            "partitioning": "Coalesced (4 files)",
        })

        logger.info("All processed Parquet datasets successfully saved.")

    except Exception as exc:
        status = f"FAILED: {exc}"
        logger.exception("Pipeline failed with exception: %s", exc)
        return 1
    finally:
        duration = time.time() - start_time
        logger.info(
            "Pipeline completed in %.2f seconds with status: %s", duration, status
        )

        if spark is not None:
            spark.stop()
            logger.info("SparkSession stopped.")

        # Write reports
        report_md = format_report_markdown(
            execution_start=start_str,
            execution_duration=duration,
            validation_results=validation_results,
            integration_stats=integration_stats,
            output_files=output_files,
            status=status,
        )
        report_file = REPORTS_DIR / "ingestion_report.md"
        with open(report_file, "w", encoding="utf-8") as f:
            f.write(report_md)
        logger.info("Ingestion report written to %s", report_file)

    return 0


def main() -> None:
    parser = argparse.ArgumentParser(description="MediaMind Ingestion Pipeline")
    parser.add_argument(
        "--include-optional",
        dest="include_optional",
        action="store_true",
        default=True,
        help="Also validate optional datasets (principals, names, akas) [default: True]",
    )
    parser.add_argument(
        "--skip-optional",
        dest="include_optional",
        action="store_false",
        help="Skip validating optional datasets (focus only on required 3)",
    )
    parser.add_argument(
        "--driver-memory",
        default="3g",
        help="Spark driver memory (default: 3g)",
    )
    args = parser.parse_args()
    code = run_pipeline(
        include_optional=args.include_optional,
        driver_memory=args.driver_memory,
    )
    sys.exit(code)


if __name__ == "__main__":
    main()
