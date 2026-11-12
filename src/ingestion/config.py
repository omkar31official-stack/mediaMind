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


def ensure_spark_environment() -> None:
    """Ensure runtime environment (Java 21, Python 3.11, loopback IP) is properly configured."""
    import sys

    # Avoid DNS hostname resolution issues by pinning Spark to localhost
    os.environ["SPARK_LOCAL_IP"] = "127.0.0.1"

    # Match driver and worker Python to active virtual environment
    current_python = sys.executable
    os.environ.setdefault("PYSPARK_PYTHON", current_python)
    os.environ.setdefault("PYSPARK_DRIVER_PYTHON", current_python)

    # Guarantee Java 21 LTS is used to avoid Java 25 Subject.getSubject incompatibility
    if not os.environ.get("JAVA_HOME"):
        for jdk_candidate in [
            "/media/omkar/Storage/tools/jdk-21",
            "/usr/lib/jvm/java-21-openjdk-amd64",
        ]:
            if Path(jdk_candidate).is_dir():
                os.environ["JAVA_HOME"] = jdk_candidate
                break

    if os.environ.get("JAVA_HOME"):
        java_bin = str(Path(os.environ["JAVA_HOME"]) / "bin")
        current_path = os.environ.get("PATH", "")
        if java_bin not in current_path:
            os.environ["PATH"] = f"{java_bin}:{current_path}"

    # Ensure Matplotlib cache stays on Storage partition
    mpl_cache = str(TEMP_DIR / "cache" / "matplotlib")
    os.environ.setdefault("MPLCONFIGDIR", mpl_cache)
    Path(mpl_cache).mkdir(parents=True, exist_ok=True)


def get_spark_session(
    app_name: str = "MediaMind-Ingestion",
    master: str = "local[4]",
    driver_memory: str = "3g",
) -> "pyspark.sql.SparkSession":
    """Build and return an isolated SparkSession configured for MediaMind.
    
    Guarantees:
    - Binds strictly to loopback (127.0.0.1) avoiding name resolution failures.
    - Uses Java 21 LTS and current virtualenv Python for workers.
    - Directs all scratch, spill, and warehouse files to Media Storage (temp/).
    - Memory configured conservatively to avoid OOM on local hardware.
    """
    ensure_directories()
    ensure_spark_environment()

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
