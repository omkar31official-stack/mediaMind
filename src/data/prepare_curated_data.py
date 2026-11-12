"""MediaMind - Curate fast, compact datasets for the Streamlit dashboard."""

from __future__ import annotations

import logging
import sys
import time
from pathlib import Path

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from pyspark.sql import functions as F
from pyspark.sql.types import IntegerType, StringType, StructField, StructType
from src.ingestion.config import (
    PROCESSED_DATA_DIR,
    RAW_DATA_DIR,
    ensure_directories,
    get_spark_session,
)

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] [%(levelname)s] [%(name)s]: %(message)s",
)
logger = logging.getLogger("MediaMind.CurateData")


def curate_dashboard_datasets(driver_memory: str = "3g") -> None:
    """Build compact, curated Parquet datasets for the Streamlit application."""
    ensure_directories()
    spark = get_spark_session(app_name="MediaMind-CurateDashboardData", driver_memory=driver_memory)
    spark.sparkContext.setLogLevel("WARN")

    start_time = time.time()
    logger.info("Starting curated dataset generation for Phase 5 Dashboard...")

    # 1. Load movies_integrated.parquet
    movies_path = PROCESSED_DATA_DIR / "movies_integrated.parquet"
    logger.info("Loading movies from %s...", movies_path)
    df_movies = spark.read.parquet(str(movies_path)).select(
        "tconst",
        "primaryTitle",
        "originalTitle",
        "startYear",
        "runtimeMinutes",
        "genres",
        "averageRating",
        "numVotes",
        "directors",
        "writers",
    ).cache()
    movie_count = df_movies.count()
    logger.info("Loaded %d integrated feature films.", movie_count)

    # 2. Load raw name.basics (schema: nconst, primaryName, birthYear, deathYear, primaryProfession, knownForTitles)
    names_path = RAW_DATA_DIR / "name.basics.tsv.gz"
    logger.info("Loading name.basics from %s...", names_path)
    df_names = (
        spark.read.option("sep", "\t")
        .option("header", "true")
        .option("nullValue", "\\N")
        .csv(str(names_path))
        .select(
            F.col("nconst"),
            F.col("primaryName").alias("name"),
            F.col("birthYear").cast(IntegerType()),
            F.col("primaryProfession"),
        )
    )

    # 3. Load raw title.principals (schema: tconst, ordering, nconst, category, job, characters)
    principals_path = RAW_DATA_DIR / "title.principals.tsv.gz"
    logger.info("Loading title.principals from %s...", principals_path)
    df_principals_raw = (
        spark.read.option("sep", "\t")
        .option("header", "true")
        .option("nullValue", "\\N")
        .csv(str(principals_path))
        .select(
            F.col("tconst"),
            F.col("ordering").cast(IntegerType()),
            F.col("nconst"),
            F.col("category"),
            F.col("job"),
            F.col("characters"),
        )
    )

    # Filter principals to feature films only:
    # Top 8 billing for actors/actresses to avoid table bloat,
    # plus ALL directors, writers, producers, composers, cinematographers regardless of billing position
    df_principals = (
        df_principals_raw.join(df_movies.select("tconst"), on="tconst", how="inner")
        .filter(
            (F.col("category").isin("actor", "actress") & (F.col("ordering") <= 8))
            | F.col("category").isin("director", "writer", "producer", "composer", "cinematographer")
        )
    )

    # Join principals with names to get readable cast names
    logger.info("Joining principals with names...")
    df_cast = (
        df_principals.join(df_names.select("nconst", "name"), on="nconst", how="left")
        .select(
            "tconst",
            "ordering",
            "nconst",
            "name",
            "category",
            "characters",
        )
    )

    # Save curated cast dataset
    cast_dest = PROCESSED_DATA_DIR / "movie_cast_curated.parquet"
    logger.info("Saving curated cast to %s...", cast_dest)
    df_cast.write.mode("overwrite").parquet(str(cast_dest))
    cast_count = spark.read.parquet(str(cast_dest)).count()
    logger.info("Saved %d curated cast records.", cast_count)

    # 4. Generate curated people dataset (top actors, actresses, directors, writers with >= 2 credits)
    logger.info("Generating curated people dataset...")
    # Join cast with movie metadata (rating, votes, genres, year)
    cast_movies = df_cast.join(
        df_movies.select("tconst", "primaryTitle", "startYear", "genres", "averageRating", "numVotes"),
        on="tconst",
        how="inner",
    )

    df_people = (
        cast_movies.filter(F.col("category").isin("actor", "actress", "director", "writer"))
        .groupBy("nconst", "name", "category")
        .agg(
            F.countDistinct("tconst").alias("movie_count"),
            F.round(F.avg("averageRating"), 2).alias("avg_rating"),
            F.sum("numVotes").alias("total_votes"),
            F.min("startYear").alias("first_year"),
            F.max("startYear").alias("latest_year"),
            F.slice(F.collect_list("primaryTitle"), 1, 5).alias("top_movies"),
        )
        .filter(F.col("movie_count") >= 2)
    )

    people_dest = PROCESSED_DATA_DIR / "people_curated.parquet"
    logger.info("Saving curated people to %s...", people_dest)
    df_people.write.mode("overwrite").parquet(str(people_dest))
    people_count = spark.read.parquet(str(people_dest)).count()
    logger.info("Saved %d curated industry professionals.", people_count)

    # 5. Build curated movies with readable director names
    logger.info("Generating curated movies dataset with readable credits...")
    # Extract director mappings from authoritative title.crew (directors column)
    df_crew_directors = (
        df_movies.select("tconst", F.explode(F.split(F.col("directors"), ",")).alias("nconst"))
        .filter(F.col("nconst").isNotNull() & (F.col("nconst") != "") & (F.col("nconst") != "\\N"))
        .join(df_names.select("nconst", "name"), on="nconst", how="inner")
        .groupBy("tconst")
        .agg(F.concat_ws(", ", F.collect_list("name")).alias("crew_director_names"))
    )

    # Also extract from df_cast where category == 'director'
    df_cast_directors = (
        df_cast.filter(F.col("category") == "director")
        .groupBy("tconst")
        .agg(F.concat_ws(", ", F.collect_list("name")).alias("cast_director_names"))
    )

    df_movies_curated = (
        df_movies.join(df_crew_directors, on="tconst", how="left")
        .join(df_cast_directors, on="tconst", how="left")
        .withColumn(
            "director_names",
            F.coalesce(
                F.col("crew_director_names"),
                F.col("cast_director_names"),
                F.lit("Unknown Director"),
            ),
        )
        .drop("crew_director_names", "cast_director_names")
    )

    movies_dest = PROCESSED_DATA_DIR / "movies_curated.parquet"
    logger.info("Saving curated movies to %s...", movies_dest)
    df_movies_curated.write.mode("overwrite").parquet(str(movies_dest))
    curated_movies_count = spark.read.parquet(str(movies_dest)).count()
    logger.info("Saved %d curated movie records.", curated_movies_count)

    duration = time.time() - start_time
    logger.info("Curated datasets generated successfully in %.2f seconds.", duration)
    spark.stop()


def main():
    curate_dashboard_datasets()


if __name__ == "__main__":
    main()

