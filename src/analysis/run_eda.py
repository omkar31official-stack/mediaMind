"""MediaMind - Phase 2 Exploratory Data Analysis Pipeline."""

from __future__ import annotations

import argparse
import datetime
import logging
import shutil
import sys
import time
from pathlib import Path

from src.analysis.eda import (
    analyze_genres,
    analyze_movies_by_year,
    analyze_rating_distribution,
    analyze_runtime_distribution,
    analyze_vote_distribution,
    get_numerical_summary,
    get_top_rated_movies,
    inspect_dataset,
)
from src.analysis.reporter import generate_eda_markdown
from src.analysis.visualizer import generate_all_visualizations
from src.ingestion.config import (
    LOGS_DIR,
    PROCESSED_DATA_DIR,
    REPORTS_DIR,
    ensure_directories,
    get_spark_session,
)


def setup_eda_logging(log_dir: Path) -> Path:
    """Configure logging for the EDA pipeline."""
    log_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = log_dir / f"eda_{timestamp}.log"
    latest_log = log_dir / "eda.log"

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


def run_eda(
    driver_memory: str = "3g",
    figures_dir: Path = REPORTS_DIR / "figures",
    report_file: Path = REPORTS_DIR / "eda_report.md",
) -> int:
    """Execute complete Exploratory Data Analysis workflow on movies_integrated.parquet."""
    ensure_directories()
    figures_dir.mkdir(parents=True, exist_ok=True)
    setup_eda_logging(LOGS_DIR)
    logger = logging.getLogger("MediaMind.EDA")

    # 1. Check storage space before generating outputs
    usage = shutil.disk_usage(PROCESSED_DATA_DIR)
    free_gb = usage.free / (1024**3)
    logger.info("Storage pre-check: %.2f GB available on storage partition.", free_gb)
    if free_gb < 1.0:
        logger.error("Insufficient disk space (< 1.0 GB free). Aborting EDA.")
        return 1

    dataset_path = PROCESSED_DATA_DIR / "movies_integrated.parquet"
    if not dataset_path.exists():
        logger.error("Integrated dataset not found at %s. Run Phase 1 ingestion first.", dataset_path)
        return 1

    start_time = time.time()
    logger.info("Starting Phase 2 Exploratory Data Analysis at %s", datetime.datetime.now())

    spark = None
    try:
        spark = get_spark_session(app_name="MediaMind-EDA", driver_memory=driver_memory)
        logger.info("SparkSession initialized (version %s)", spark.version)

        # 2. Load integrated movie dataset
        logger.info("Loading %s...", dataset_path)
        df = spark.read.parquet(str(dataset_path))

        # 3. Comprehensive Column & Null Inspection
        logger.info("=== STEP 1: Inspecting Dataset Structure ===")
        inspection = inspect_dataset(df)
        logger.info(
            "Audited %d feature films across %d columns.",
            inspection["total_records"],
            len(inspection["columns"]),
        )

        # 4. Numerical Summary Statistics
        logger.info("=== STEP 2: Computing Numerical Statistics ===")
        num_summary = get_numerical_summary(df)

        # 5. Production Volume Over Time
        logger.info("=== STEP 3: Aggregating Production Trends ===")
        df_year = analyze_movies_by_year(df, min_year=1890, max_year=2025)

        # 6. Genre Landscape & Ratings
        logger.info("=== STEP 4: Analyzing Genre Landscape ===")
        df_genres = analyze_genres(df)

        # 7. Rating & Vote Distributions
        logger.info("=== STEP 5: Analyzing Rating & Vote Distributions ===")
        df_rating_brackets, df_fine_rating = analyze_rating_distribution(df)
        df_votes = analyze_vote_distribution(df)

        # 8. Runtime Distributions
        logger.info("=== STEP 6: Analyzing Runtime Patterns ===")
        df_runtime_brackets, df_runtime_decades = analyze_runtime_distribution(df)

        # 9. Top-Rated Movies (min 25,000 votes)
        logger.info("=== STEP 7: Extracting Top-Rated Feature Films ===")
        df_top_movies = get_top_rated_movies(df, min_votes=25000, limit=20)

        # 10. Generate Visualizations
        logger.info("=== STEP 8: Rendering Visualizations ===")
        figure_paths = generate_all_visualizations(
            df_year=df_year,
            df_genres=df_genres,
            df_fine_rating=df_fine_rating,
            df_votes=df_votes,
            df_runtime_brackets=df_runtime_brackets,
            df_runtime_decades=df_runtime_decades,
            output_dir=figures_dir,
        )

        # 11. Generate Markdown Report
        logger.info("=== STEP 9: Writing Comprehensive EDA Report ===")
        duration = time.time() - start_time
        report_content = generate_eda_markdown(
            inspection=inspection,
            num_summary=num_summary,
            df_year=df_year,
            df_genres=df_genres,
            df_rating_brackets=df_rating_brackets,
            df_votes=df_votes,
            df_runtime_brackets=df_runtime_brackets,
            df_runtime_decades=df_runtime_decades,
            df_top_movies=df_top_movies,
            figure_paths=figure_paths,
            execution_duration=duration,
        )

        with open(report_file, "w", encoding="utf-8") as f:
            f.write(report_content)
        logger.info("EDA report successfully written to %s", report_file)

        logger.info("Phase 2 EDA completed successfully in %.2f seconds.", duration)
        return 0

    except Exception as exc:
        logger.exception("EDA pipeline encountered an error: %s", exc)
        return 1
    finally:
        if spark is not None:
            spark.stop()
            logger.info("SparkSession stopped.")


def main() -> None:
    parser = argparse.ArgumentParser(description="MediaMind Phase 2 EDA")
    parser.add_argument("--driver-memory", default="3g", help="Spark driver memory")
    args = parser.parse_args()
    code = run_eda(driver_memory=args.driver_memory)
    sys.exit(code)


if __name__ == "__main__":
    main()

