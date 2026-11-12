"""MediaMind - Target variable definition and audience success labeling."""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Tuple

from pyspark.sql import DataFrame
from pyspark.sql import functions as F
from pyspark.sql.types import DoubleType, IntegerType

logger = logging.getLogger(__name__)

# Primary target threshold criteria
DEFAULT_MIN_RATING = 7.0
DEFAULT_MIN_VOTES = 10000


def filter_rated_movies(df: DataFrame) -> Tuple[DataFrame, int, int]:
    """Filter out movies missing audience ratings or vote counts.
    
    Movies without valid ratings or votes cannot be automatically marked
    as unsuccessful, as this would distort the classification signal.
    They are excluded from supervised training.
    
    Returns:
        Tuple of (rated_df, total_count, excluded_unrated_count).
    """
    total_count = df.count()
    rated_df = df.filter(
        F.col("averageRating").isNotNull() & F.col("numVotes").isNotNull()
    )
    rated_count = rated_df.count()
    excluded_count = total_count - rated_count

    logger.info(
        "Filtered dataset: %d total movies -> %d rated movies (%d unrated excluded, %.2f%%).",
        total_count,
        rated_count,
        excluded_count,
        (excluded_count / total_count * 100) if total_count > 0 else 0.0,
    )
    return rated_df, total_count, excluded_count


def compare_thresholds(
    df: DataFrame,
    threshold_specs: List[Tuple[str, float, int]] | None = None,
) -> List[Dict[str, Any]]:
    """Compare candidate rating and vote thresholds on rated movies.
    
    Returns list of dictionaries containing threshold metadata, success counts,
    and class distribution percentages.
    """
    if threshold_specs is None:
        threshold_specs = [
            ("Rating >= 7.0 & Votes >= 1,000", 7.0, 1000),
            ("Rating >= 7.0 & Votes >= 5,000", 7.0, 5000),
            ("Rating >= 7.0 & Votes >= 10,000 (Selected)", 7.0, 10000),
            ("Rating >= 7.0 & Votes >= 25,000", 7.0, 25000),
            ("Rating >= 6.5 & Votes >= 10,000", 6.5, 10000),
            ("Rating >= 6.0 & Votes >= 10,000", 6.0, 10000),
        ]

    # Ensure operating on rated rows
    rated_df = df.filter(
        F.col("averageRating").isNotNull() & F.col("numVotes").isNotNull()
    )
    total_rated = rated_df.count()
    results = []

    for name, min_rating, min_votes in threshold_specs:
        condition = (F.col("averageRating") >= min_rating) & (F.col("numVotes") >= min_votes)
        success_count = rated_df.filter(condition).count()
        unsuccess_count = total_rated - success_count
        success_pct = (success_count / total_rated * 100) if total_rated > 0 else 0.0
        unsuccess_pct = 100.0 - success_pct

        results.append({
            "name": name,
            "min_rating": min_rating,
            "min_votes": min_votes,
            "success_count": success_count,
            "unsuccess_count": unsuccess_count,
            "success_pct": success_pct,
            "unsuccess_pct": unsuccess_pct,
            "total_rated": total_rated,
            "imbalance_ratio": (unsuccess_count / success_count) if success_count > 0 else float("inf"),
        })

    return results


def add_target_label(
    df: DataFrame,
    min_rating: float = DEFAULT_MIN_RATING,
    min_votes: int = DEFAULT_MIN_VOTES,
) -> DataFrame:
    """Create binary target columns 'success' and 'label' based on audience reception.
    
    - success (IntegerType): 1 if (averageRating >= min_rating AND numVotes >= min_votes), else 0.
    - label (DoubleType): 1.0 or 0.0 for direct compatibility with Apache Spark MLlib classifiers.
    
    Note: Unrated rows (null averageRating or numVotes) receive null for both target columns.
    """
    condition = (
        F.col("averageRating").isNotNull()
        & F.col("numVotes").isNotNull()
        & (F.col("averageRating") >= min_rating)
        & (F.col("numVotes") >= min_votes)
    )

    is_unrated = F.col("averageRating").isNull() | F.col("numVotes").isNull()

    return df.withColumn(
        "success",
        F.when(is_unrated, F.lit(None).cast(IntegerType()))
         .when(condition, F.lit(1))
         .otherwise(F.lit(0)),
    ).withColumn(
        "label",
        F.when(is_unrated, F.lit(None).cast(DoubleType()))
         .when(condition, F.lit(1.0))
         .otherwise(F.lit(0.0)),
    )

