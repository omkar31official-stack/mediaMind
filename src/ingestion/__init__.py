"""MediaMind Ingestion Package."""

from src.ingestion.config import (
    ALL_DATASET_SPECS,
    OPTIONAL_DATASETS,
    REQUIRED_DATASETS,
    get_spark_session,
)
from src.ingestion.integrator import integrate_movies, save_as_parquet
from src.ingestion.loader import load_all_datasets, load_raw_dataset
from src.ingestion.schemas import (
    NAME_BASICS_SCHEMA,
    SCHEMAS_MAP,
    TITLE_AKAS_SCHEMA,
    TITLE_BASICS_SCHEMA,
    TITLE_CREW_SCHEMA,
    TITLE_PRINCIPALS_SCHEMA,
    TITLE_RATINGS_SCHEMA,
)
from src.ingestion.validator import DatasetValidationResult, validate_dataset

__all__ = [
    "ALL_DATASET_SPECS",
    "REQUIRED_DATASETS",
    "OPTIONAL_DATASETS",
    "get_spark_session",
    "TITLE_BASICS_SCHEMA",
    "TITLE_RATINGS_SCHEMA",
    "TITLE_CREW_SCHEMA",
    "TITLE_PRINCIPALS_SCHEMA",
    "NAME_BASICS_SCHEMA",
    "TITLE_AKAS_SCHEMA",
    "SCHEMAS_MAP",
    "load_raw_dataset",
    "load_all_datasets",
    "validate_dataset",
    "DatasetValidationResult",
    "integrate_movies",
    "save_as_parquet",
]

