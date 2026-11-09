"""MediaMind - Dataset loader for raw compressed IMDb TSV files."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Dict, List, Optional

from pyspark.sql import DataFrame, SparkSession
from pyspark.sql.types import StructType

from src.ingestion.config import ALL_DATASET_SPECS, RAW_DATA_DIR
from src.ingestion.schemas import SCHEMAS_MAP

logger = logging.getLogger(__name__)


def load_raw_dataset(
    spark: SparkSession,
    dataset_key: str,
    raw_dir: Optional[Path] = None,
    columns: Optional[List[str]] = None,
) -> DataFrame:
    """Load an individual IMDb dataset from raw compressed TSV (.tsv.gz).
    
    Parameters:
    -----------
    spark: Active SparkSession
    dataset_key: Dataset identifier (e.g., 'title.basics')
    raw_dir: Base directory holding raw datasets (default: data/raw/)
    columns: Optional subset of columns to retain to reduce memory overhead
    
    Returns:
    --------
    pyspark.sql.DataFrame
    """
    if dataset_key not in ALL_DATASET_SPECS:
        raise ValueError(
            f"Unknown dataset_key '{dataset_key}'. Must be one of {list(ALL_DATASET_SPECS.keys())}"
        )

    base_dir = Path(raw_dir or RAW_DATA_DIR).resolve()
    spec = ALL_DATASET_SPECS[dataset_key]
    file_path = base_dir / spec["filename"]

    if not file_path.is_file():
        raise FileNotFoundError(
            f"Dataset file '{spec['filename']}' not found in {base_dir}. "
            "Please ensure raw IMDb datasets are placed in data/raw/."
        )

    file_size_mb = file_path.stat().st_size / (1024 * 1024)
    logger.info(
        "Loading dataset '%s' from %s (%.2f MB compressed)...",
        dataset_key,
        file_path.name,
        file_size_mb,
    )

    schema: StructType = SCHEMAS_MAP[dataset_key]

    # Spark CSV reader options for IMDb TSV:
    # - sep="\t": tab delimiter
    # - header=True: use first line as header
    # - nullValue="\\N": IMDb standard representation for nulls
    # - quote="": disables quote character interpretation to avoid broken rows
    #   on titles/attributes with unbalanced double quotes
    # - escape="\\": handle escaped characters
    df = (
        spark.read.format("csv")
        .option("sep", "\t")
        .option("header", "true")
        .option("nullValue", "\\N")
        .option("quote", "")
        .option("escape", "\\")
        .schema(schema)
        .load(str(file_path))
    )

    if columns:
        valid_cols = [c for c in columns if c in df.columns]
        df = df.select(*valid_cols)

    return df


def load_all_datasets(
    spark: SparkSession,
    raw_dir: Optional[Path] = None,
    include_optional: bool = True,
) -> Dict[str, DataFrame]:
    """Load all required (and optionally optional) IMDb datasets into a dictionary.
    
    Returns:
    --------
    Dict mapping dataset key to PySpark DataFrame
    """
    dfs: Dict[str, DataFrame] = {}
    keys = list(ALL_DATASET_SPECS.keys()) if include_optional else [
        k for k, v in ALL_DATASET_SPECS.items() if v["required"]
    ]

    for key in keys:
        try:
            dfs[key] = load_raw_dataset(spark, key, raw_dir=raw_dir)
        except FileNotFoundError as exc:
            if ALL_DATASET_SPECS[key]["required"]:
                logger.error("Required dataset '%s' failed to load: %s", key, exc)
                raise
            logger.warning("Optional dataset '%s' not found, skipping.", key)

    return dfs

