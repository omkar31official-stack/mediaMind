"""MediaMind - Feature selection and leakage prevention."""

from __future__ import annotations

import logging
from typing import List, Tuple

from pyspark.sql import DataFrame
from pyspark.sql import functions as F
from pyspark.sql.types import IntegerType

logger = logging.getLogger(__name__)

# Target-related and post-release columns that MUST NEVER be used as prediction inputs
EXCLUDED_LEAKAGE_COLUMNS = [
    "averageRating",  # Post-release audience rating
    "numVotes",       # Post-release vote volume
    "success",        # Ground-truth binary target label (int)
    "label",          # Ground-truth binary target label (double)
]

# Raw high-cardinality or textual identifier columns excluded from direct numerical input
EXCLUDED_IDENTIFIER_COLUMNS = [
    "tconst",         # Primary identifier (preserved only as metadata key)
    "titleType",      # Constant ('movie') across all records in this dataset
    "primaryTitle",   # Unstructured free text title
    "originalTitle",  # Unstructured free text original title
    "endYear",        # 100% null for feature films
    "directors",      # Raw comma-separated nconst IDs (replaced by credit indicators)
    "writers",        # Raw comma-separated nconst IDs (replaced by credit indicators)
    "genres",         # Raw comma-separated string (replaced by binary genre flags)
]


def discover_genres(df: DataFrame) -> List[str]:
    """Dynamically discover all distinct genre tags present in the dataset.
    
    Returns a sorted list of unique genres, excluding IMDb '\\N' missing indicators.
    """
    valid_genres_df = df.filter(
        F.col("genres").isNotNull()
        & (F.col("genres") != "\\N")
        & (F.trim(F.col("genres")) != "")
    )
    exploded = valid_genres_df.select(
        F.explode(F.split(F.col("genres"), ",")).alias("genre")
    )
    cleaned = exploded.select(F.trim(F.col("genre")).alias("genre")).filter(
        (F.col("genre") != "") & (F.col("genre") != "\\N")
    )
    distinct_genres = [
        row["genre"] for row in cleaned.distinct().orderBy("genre").collect()
    ]
    logger.info("Discovered %d unique genres in dataset: %s", len(distinct_genres), distinct_genres)
    return distinct_genres


def add_genre_binary_features(df: DataFrame, genres_list: List[str]) -> Tuple[DataFrame, List[str]]:
    """Convert comma-separated genres column into individual binary columns.
    
    Creates:
    - genre_<GenreName>: 1 if movie belongs to genre, 0 otherwise.
    - genre_Unknown: 1 if genres is null or missing, 0 otherwise.
    
    Returns:
        Tuple of (transformed_df, list_of_genre_feature_names).
    """
    transformed = df
    genre_col_names: List[str] = []

    # Safe genre array column for exact matching
    transformed = transformed.withColumn(
        "_genres_array",
        F.when(
            F.col("genres").isNotNull() & (F.col("genres") != "\\N"),
            F.split(F.col("genres"), ","),
        ).otherwise(F.array()),
    )

    for genre in genres_list:
        clean_name = genre.replace("-", "_").replace(" ", "_")
        col_name = f"genre_{clean_name}"
        transformed = transformed.withColumn(
            col_name,
            F.when(F.array_contains(F.col("_genres_array"), genre), F.lit(1)).otherwise(F.lit(0)),
        )
        genre_col_names.append(col_name)

    # Missing genre indicator
    unknown_col = "genre_Unknown"
    transformed = transformed.withColumn(
        unknown_col,
        F.when(
            F.col("genres").isNull()
            | (F.col("genres") == "\\N")
            | (F.trim(F.col("genres")) == ""),
            F.lit(1),
        ).otherwise(F.lit(0)),
    )
    genre_col_names.append(unknown_col)

    transformed = transformed.drop("_genres_array")
    return transformed, genre_col_names


def add_credit_features(df: DataFrame) -> Tuple[DataFrame, List[str]]:
    """Create structural pre-release credit features for directors and writers.
    
    Generates:
    - has_director: 1 if at least one director is credited, 0 otherwise.
    - director_count: integer count of credited directors (0 if none).
    - has_writer: 1 if at least one writer is credited, 0 otherwise.
    - writer_count: integer count of credited writers (0 if none).
    
    Does NOT leak raw person identifiers (nconst) into the feature space.
    
    Returns:
        Tuple of (transformed_df, list_of_credit_feature_names).
    """
    credit_cols = ["has_director", "director_count", "has_writer", "writer_count"]

    is_valid_dir = (
        F.col("directors").isNotNull()
        & (F.col("directors") != "\\N")
        & (F.trim(F.col("directors")) != "")
    )
    is_valid_wri = (
        F.col("writers").isNotNull()
        & (F.col("writers") != "\\N")
        & (F.trim(F.col("writers")) != "")
    )

    transformed = df.withColumn(
        "has_director",
        F.when(is_valid_dir, F.lit(1)).otherwise(F.lit(0)),
    ).withColumn(
        "director_count",
        F.when(is_valid_dir, F.size(F.split(F.col("directors"), ","))).otherwise(F.lit(0)),
    ).withColumn(
        "has_writer",
        F.when(is_valid_wri, F.lit(1)).otherwise(F.lit(0)),
    ).withColumn(
        "writer_count",
        F.when(is_valid_wri, F.size(F.split(F.col("writers"), ","))).otherwise(F.lit(0)),
    )

    return transformed, credit_cols


def prepare_candidate_features(
    df: DataFrame,
    genres_list: List[str] | None = None,
) -> Tuple[DataFrame, List[str]]:
    """Prepare all pre-release feature columns on the DataFrame.
    
    Assembles:
    1. Core numerical pre-release features (startYear, runtimeMinutes, isAdult).
    2. Missingness indicator (runtime_missing).
    3. Structural credit features (has_director, director_count, has_writer, writer_count).
    4. One-hot multi-label genre binary columns.
    
    Verifies that no leakage columns are included in the feature list.
    
    Returns:
        Tuple of (transformed_df, selected_feature_names).
    """
    if genres_list is None:
        genres_list = discover_genres(df)

    # 1. Add runtime missing indicator
    df_with_runtime = df.withColumn(
        "runtime_missing",
        F.when(F.col("runtimeMinutes").isNull(), F.lit(1)).otherwise(F.lit(0)),
    )

    # 2. Add credit features
    df_with_credits, credit_cols = add_credit_features(df_with_runtime)

    # 3. Add genre binary features
    df_with_genres, genre_cols = add_genre_binary_features(df_with_credits, genres_list)

    # 4. Compile candidate feature column names
    core_numerical_cols = ["startYear", "runtimeMinutes", "isAdult", "runtime_missing"]
    selected_features = core_numerical_cols + credit_cols + genre_cols

    # 5. Strict Data Leakage Assertion
    for leakage_col in EXCLUDED_LEAKAGE_COLUMNS:
        if leakage_col in selected_features:
            raise ValueError(
                f"CRITICAL DATA LEAKAGE: '{leakage_col}' is present in selected features list!"
            )

    logger.info(
        "Prepared %d pre-release candidate features: %s",
        len(selected_features),
        selected_features,
    )
    return df_with_genres, selected_features

