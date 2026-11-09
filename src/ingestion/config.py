"""MediaMind - Ingestion configuration and Spark session builder."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

# Base directories (all project files stay strictly inside MediaMind on Storage)
MEDIAMIND_HOME = Path(
    os.environ.get("MEDIAMIND_HOME", Path(__file__).resolve().parents[2])
).resolve()

RAW_DATA_DIR = MEDIAMIND_HOME / "data" / "raw"
PROCESSED_DATA_DIR = MEDIAMIND_HOME / "data" / "processed"
REPORTS_DIR = MEDIAMIND_HOME / "reports"
LOGS_DIR = MEDIAMIND_HOME / "logs"
TEMP_DIR = MEDIAMIND_HOME / "temp"

# Raw dataset definitions
REQUIRED_DATASETS = {
    "title.basics": {
        "filename": "title.basics.tsv.gz",
        "primary_key": ["tconst"],
        "required": True,
        "description": "Basic title information (type, title, year, runtime, genres)",
    },
    "title.ratings": {
        "filename": "title.ratings.tsv.gz",
        "primary_key": ["tconst"],
        "required": True,
        "description": "Title ratings and votes (post-release performance metric)",
    },
    "title.crew": {
        "filename": "title.crew.tsv.gz",
        "primary_key": ["tconst"],
        "required": True,
        "description": "Directors and writers for each title",
    },
}

OPTIONAL_DATASETS = {
    "title.principals": {
        "filename": "title.principals.tsv.gz",
        "primary_key": ["tconst", "ordering"],
        "required": False,
        "description": "Principal cast and crew members with specific job categories",
    },
    "name.basics": {
        "filename": "name.basics.tsv.gz",
        "primary_key": ["nconst"],
        "required": False,
        "description": "Name and biographical information for people",
    },
    "title.akas": {
        "filename": "title.akas.tsv.gz",
        "primary_key": ["titleId", "ordering"],
        "required": False,
        "description": "Alternative and localized titles per region/language",
    },
}

ALL_DATASET_SPECS = {**REQUIRED_DATASETS, **OPTIONAL_DATASETS}


def ensure_directories() -> None:
    """Ensure all required project directories exist."""
    for directory in [
        RAW_DATA_DIR,
        PROCESSED_DATA_DIR,
        REPORTS_DIR,
        LOGS_DIR,
        TEMP_DIR,
        TEMP_DIR / "spark-local",
        TEMP_DIR / "spark-warehouse",
    ]:
        directory.mkdir(parents=True, exist_ok=True)


def get_spark_session(
    app_name: str = "MediaMind-Ingestion",
    master: str = "local[4]",
    driver_memory: str = "3g",
) -> "pyspark.sql.SparkSession":
    """Build and return an isolated SparkSession configured for MediaMind.
    
    Guarantees:
    - Binds strictly to loopback (127.0.0.1) avoiding name resolution failures.
    - Directs all scratch, spill, and warehouse files to Media Storage (temp/).
    - Memory configured conservatively to avoid OOM on local hardware.
    """
    ensure_directories()

    # Avoid DNS hostname resolution issues by pinning Spark to localhost
    os.environ["SPARK_LOCAL_IP"] = "127.0.0.1"

    from pyspark.sql import SparkSession

    builder = (
        SparkSession.builder.appName(app_name)
        .master(master)
        .config("spark.driver.host", "127.0.0.1")
        .config("spark.driver.bindAddress", "127.0.0.1")
        .config("spark.driver.memory", driver_memory)
        .config("spark.local.dir", str(TEMP_DIR / "spark-local"))
        .config("spark.sql.warehouse.dir", str(TEMP_DIR / "spark-warehouse"))
        .config("spark.driver.extraJavaOptions", f"-Djava.io.tmpdir={TEMP_DIR}")
        .config("spark.executor.extraJavaOptions", f"-Djava.io.tmpdir={TEMP_DIR}")
        .config("spark.ui.enabled", "false")
        .config("spark.sql.shuffle.partitions", "8")
        .config("spark.sql.parquet.compression.codec", "snappy")
        .config("spark.sql.adaptive.enabled", "true")
    )

    spark = builder.getOrCreate()
    spark.sparkContext.setLogLevel("WARN")
    return spark
