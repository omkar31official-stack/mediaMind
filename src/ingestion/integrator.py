"""MediaMind - Dataset integration for primary movie success prediction."""

from __future__ import annotations

import logging
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, Optional

from pyspark.sql import DataFrame
from pyspark.sql import functions as F

from src.ingestion.config import PROCESSED_DATA_DIR

logger = logging.getLogger(__name__)


@dataclass
class IntegrationStats:
    total_basics_records: int
    feature_film_count: int
    movies_with_ratings: int
    movies_unrated: int
    movies_with_directors: int
    movies_with_writers: int
    output_path: str
    output_records: int

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def integrate_movies(
    basics_df: DataFrame,
    ratings_df: DataFrame,
    crew_df: DataFrame,
    title_type: str = "movie",
) -> tuple[DataFrame, IntegrationStats]:
    """Join title.basics, title.ratings, and title.crew to create the core movie dataset.
    
    Join Strategy:
    - Left joins from feature films in title.basics (`titleType == 'movie'`) to ratings and crew.
    - Left joins ensure we never drop unrated or crewless movies prematurely.
    
    Machine Learning Pre-Release Notice:
    - Pre-release metadata: `titleType`, `primaryTitle`, `originalTitle`, `isAdult`,
      `startYear`, `runtimeMinutes`, `genres`, `directors`, `writers`.
    - Post-release outcomes / target metrics: `averageRating`, `numVotes`.
      These columns must NOT be passed as input features to pre-release models.
    """
    logger.info("Integrating primary movie dataset (titleType = '%s')...", title_type)

    total_basics = basics_df.count()

    # 1. Filter for feature films (preserves other title types in raw/processed tables)
    movies_df = basics_df.filter(F.col("titleType") == title_type)
    total_movies = movies_df.count()
    logger.info(
        "Filtered %d feature films from %d total titles.", total_movies, total_basics
    )

    # 2. Join with ratings on tconst (Left Join)
    # Using explicit column selection to avoid duplicate tconst columns
    ratings_sel = ratings_df.select(
        F.col("tconst").alias("r_tconst"),
        F.col("averageRating"),
        F.col("numVotes"),
    )
    joined_ratings = movies_df.join(
        ratings_sel, movies_df.tconst == ratings_sel.r_tconst, how="left"
    ).drop("r_tconst")

    # 3. Join with crew on tconst (Left Join)
    crew_sel = crew_df.select(
        F.col("tconst").alias("c_tconst"),
        F.col("directors"),
        F.col("writers"),
    )
    integrated_df = joined_ratings.join(
        crew_sel, joined_ratings.tconst == crew_sel.c_tconst, how="left"
    ).drop("c_tconst")

    # 4. Compute join statistics
    movies_rated = integrated_df.filter(F.col("averageRating").isNotNull()).count()
    movies_unrated = total_movies - movies_rated
    movies_with_directors = integrated_df.filter(
        F.col("directors").isNotNull()
    ).count()
    movies_with_writers = integrated_df.filter(F.col("writers").isNotNull()).count()

    stats = IntegrationStats(
        total_basics_records=total_basics,
        feature_film_count=total_movies,
        movies_with_ratings=movies_rated,
        movies_unrated=movies_unrated,
        movies_with_directors=movies_with_directors,
        movies_with_writers=movies_with_writers,
        output_path="",
        output_records=total_movies,
    )

    logger.info(
        "Integration complete: %d movies total (%d rated, %d unrated, %d with directors).",
        total_movies,
        movies_rated,
        movies_unrated,
        movies_with_directors,
    )

    return integrated_df, stats


def save_as_parquet(
    df: DataFrame,
    output_path: Path,
    num_partitions: int = 4,
    partition_by: Optional[list[str]] = None,
    mode: str = "overwrite",
) -> None:
    """Save DataFrame as optimized compressed Parquet without excessive small files.
    
    Parameters:
    -----------
    df: PySpark DataFrame
    output_path: Destination path on Media Storage
    num_partitions: Target partition count (default: 4 for clean, right-sized files)
    partition_by: Optional column(s) to partition directory tree by
    mode: Write mode ('overwrite', 'error', 'ignore')
    """
    dest = Path(output_path).resolve()
    dest.parent.mkdir(parents=True, exist_ok=True)
    logger.info("Saving dataset to Parquet at %s...", dest)

    writer = df.coalesce(num_partitions) if num_partitions > 0 else df

    if partition_by:
        writer.write.mode(mode).partitionBy(*partition_by).parquet(str(dest))
    else:
        writer.write.mode(mode).parquet(str(dest))

    logger.info("Successfully written Parquet dataset to %s.", dest)

