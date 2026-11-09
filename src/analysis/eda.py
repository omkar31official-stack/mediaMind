"""MediaMind - Exploratory Data Analysis (EDA) functions using PySpark."""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Tuple

import pandas as pd
from pyspark.sql import DataFrame
from pyspark.sql import functions as F

logger = logging.getLogger(__name__)


def inspect_dataset(df: DataFrame) -> Dict[str, Any]:
    """Inspect the dataset schema, row count, and column-wise null statistics."""
    logger.info("Inspecting dataset...")
    total_records = df.count()
    columns = df.columns

    # Single pass null count aggregation
    null_exprs = [
        F.count(F.when(F.col(c).isNull(), c)).alias(c) for c in columns
    ]
    null_row = df.select(null_exprs).collect()[0]
    null_counts = {c: int(null_row[c]) for c in columns}
    null_percentages = {
        c: round((null_counts[c] / max(1, total_records)) * 100.0, 2)
        for c in columns
    }

    # Primary key duplicate check
    distinct_tconst = df.select("tconst").distinct().count()
    duplicate_count = max(0, total_records - distinct_tconst)

    # Sanity checks
    invalid_runtimes = df.filter(
        F.col("runtimeMinutes").isNotNull() & (F.col("runtimeMinutes") <= 0)
    ).count()
    invalid_years = df.filter(
        F.col("startYear").isNotNull()
        & ((F.col("startYear") < 1850) | (F.col("startYear") > 2035))
    ).count()

    return {
        "total_records": total_records,
        "columns": columns,
        "null_counts": null_counts,
        "null_percentages": null_percentages,
        "duplicate_tconst_count": duplicate_count,
        "invalid_runtimes": invalid_runtimes,
        "invalid_years": invalid_years,
    }


def get_numerical_summary(df: DataFrame) -> pd.DataFrame:
    """Calculate summary statistics (min, mean, stddev, quantiles, max) for numeric columns."""
    logger.info("Computing numerical summary statistics...")
    numeric_cols = ["startYear", "runtimeMinutes", "averageRating", "numVotes"]
    records = []

    for col_name in numeric_cols:
        non_null_df = df.filter(F.col(col_name).isNotNull())
        count_val = non_null_df.count()

        if count_val == 0:
            continue

        # Basic aggregates in single query
        agg_row = non_null_df.select(
            F.min(col_name).alias("min_val"),
            F.max(col_name).alias("max_val"),
            F.avg(col_name).alias("avg_val"),
            F.stddev(col_name).alias("std_val"),
        ).collect()[0]

        # Approximate quantiles for median and percentiles
        quantiles = non_null_df.approxQuantile(
            col_name, [0.05, 0.25, 0.50, 0.75, 0.95], 0.01
        )

        records.append({
            "Column": col_name,
            "Count": count_val,
            "Mean": round(float(agg_row["avg_val"]), 2) if agg_row["avg_val"] else None,
            "StdDev": round(float(agg_row["std_val"]), 2) if agg_row["std_val"] else None,
            "Min": agg_row["min_val"],
            "P5": quantiles[0],
            "P25": quantiles[1],
            "Median (P50)": quantiles[2],
            "P75": quantiles[3],
            "P95": quantiles[4],
            "Max": agg_row["max_val"],
        })

    return pd.DataFrame(records)


def analyze_movies_by_year(
    df: DataFrame, min_year: int = 1890, max_year: int = 2025
) -> pd.DataFrame:
    """Aggregate movie release trends and average rating over time."""
    logger.info("Aggregating movie production by year (%d to %d)...", min_year, max_year)
    year_df = (
        df.filter(
            F.col("startYear").isNotNull()
            & (F.col("startYear") >= min_year)
            & (F.col("startYear") <= max_year)
        )
        .groupBy("startYear")
        .agg(
            F.count(F.lit(1)).alias("total_movies"),
            F.count(F.when(F.col("averageRating").isNotNull(), 1)).alias("rated_movies"),
            F.round(F.avg("averageRating"), 2).alias("avg_rating"),
            F.round(F.avg("numVotes"), 0).alias("avg_votes"),
        )
        .orderBy("startYear")
    )
    return year_df.toPandas()


def analyze_genres(df: DataFrame) -> pd.DataFrame:
    """Analyze movie volume, average ratings, and vote metrics per genre."""
    logger.info("Analyzing movie distribution by genre...")
    # Explode comma-separated genres: e.g. "Action,Comedy" -> "Action", "Comedy"
    exploded_df = (
        df.filter(F.col("genres").isNotNull())
        .withColumn("genre", F.explode(F.split(F.col("genres"), ",")))
        .filter(F.trim(F.col("genre")) != "")
    )

    genre_summary = (
        exploded_df.groupBy("genre")
        .agg(
            F.count(F.lit(1)).alias("movie_count"),
            F.count(F.when(F.col("averageRating").isNotNull(), 1)).alias("rated_count"),
            F.round(F.avg("averageRating"), 2).alias("avg_rating"),
            F.round(F.stddev("averageRating"), 2).alias("stddev_rating"),
            F.round(F.avg("numVotes"), 0).alias("avg_votes"),
            F.round(F.avg("runtimeMinutes"), 1).alias("avg_runtime"),
        )
        .orderBy(F.col("movie_count").desc())
    )
    return genre_summary.toPandas()


def analyze_rating_distribution(df: DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Calculate rating histogram distribution in 1.0 and 0.5 bin increments."""
    logger.info("Analyzing rating distribution...")
    rated_df = df.filter(F.col("averageRating").isNotNull())

    # 1. Broad Bins (1.0 to 10.0)
    binned_df = rated_df.withColumn(
        "rating_bracket",
        F.when(F.col("averageRating") < 2.0, "1.0 - 1.9")
        .when(F.col("averageRating") < 3.0, "2.0 - 2.9")
        .when(F.col("averageRating") < 4.0, "3.0 - 3.9")
        .when(F.col("averageRating") < 5.0, "4.0 - 4.9")
        .when(F.col("averageRating") < 6.0, "5.0 - 5.9")
        .when(F.col("averageRating") < 7.0, "6.0 - 6.9")
        .when(F.col("averageRating") < 8.0, "7.0 - 7.9")
        .when(F.col("averageRating") < 9.0, "8.0 - 8.9")
        .otherwise("9.0 - 10.0"),
    )

    brackets_summary = (
        binned_df.groupBy("rating_bracket")
        .agg(F.count(F.lit(1)).alias("count"))
        .orderBy("rating_bracket")
        .toPandas()
    )

    # 2. Fine-grained 0.5 binning for smooth histogram plotting
    fine_binned = (
        rated_df.withColumn(
            "rating_0_5",
            (F.floor(F.col("averageRating") * 2) / 2.0).cast("double"),
        )
        .groupBy("rating_0_5")
        .agg(F.count(F.lit(1)).alias("count"))
        .orderBy("rating_0_5")
        .toPandas()
    )

    return brackets_summary, fine_binned


def analyze_vote_distribution(df: DataFrame) -> pd.DataFrame:
    """Analyze vote counts grouped into volume tiers."""
    logger.info("Analyzing vote count distribution...")
    rated_df = df.filter(F.col("numVotes").isNotNull())

    tier_df = rated_df.withColumn(
        "vote_tier",
        F.when(F.col("numVotes") < 50, "< 50 votes")
        .when(F.col("numVotes") < 250, "50 - 249 votes")
        .when(F.col("numVotes") < 1000, "250 - 999 votes")
        .when(F.col("numVotes") < 10000, "1,000 - 9,999 votes")
        .when(F.col("numVotes") < 100000, "10,000 - 99,999 votes")
        .when(F.col("numVotes") < 500000, "100,000 - 499,999 votes")
        .otherwise("500,000+ votes (Blockbusters)"),
    ).withColumn(
        "tier_order",
        F.when(F.col("numVotes") < 50, 1)
        .when(F.col("numVotes") < 250, 2)
        .when(F.col("numVotes") < 1000, 3)
        .when(F.col("numVotes") < 10000, 4)
        .when(F.col("numVotes") < 100000, 5)
        .when(F.col("numVotes") < 500000, 6)
        .otherwise(7),
    )

    votes_summary = (
        tier_df.groupBy("vote_tier", "tier_order")
        .agg(
            F.count(F.lit(1)).alias("movie_count"),
            F.round(F.avg("averageRating"), 2).alias("avg_rating"),
        )
        .orderBy("tier_order")
        .drop("tier_order")
        .toPandas()
    )
    return votes_summary


def analyze_runtime_distribution(df: DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Analyze feature film runtime brackets and median runtime over time."""
    logger.info("Analyzing movie runtime distribution...")
    runtime_df = df.filter(
        F.col("runtimeMinutes").isNotNull()
        & (F.col("runtimeMinutes") >= 30)
        & (F.col("runtimeMinutes") <= 300)
    )

    # Brackets
    bracketed = runtime_df.withColumn(
        "runtime_bracket",
        F.when(F.col("runtimeMinutes") < 60, "< 60 min (Very Short)")
        .when(F.col("runtimeMinutes") < 90, "60 - 89 min (Short Feature)")
        .when(F.col("runtimeMinutes") < 120, "90 - 119 min (Standard Feature)")
        .when(F.col("runtimeMinutes") < 150, "120 - 149 min (Long Feature)")
        .when(F.col("runtimeMinutes") < 180, "150 - 179 min (Epic)")
        .otherwise("180+ min (Extended Epic)"),
    ).withColumn(
        "bracket_order",
        F.when(F.col("runtimeMinutes") < 60, 1)
        .when(F.col("runtimeMinutes") < 90, 2)
        .when(F.col("runtimeMinutes") < 120, 3)
        .when(F.col("runtimeMinutes") < 150, 4)
        .when(F.col("runtimeMinutes") < 180, 5)
        .otherwise(6),
    )

    bracket_summary = (
        bracketed.groupBy("runtime_bracket", "bracket_order")
        .agg(
            F.count(F.lit(1)).alias("movie_count"),
            F.round(F.avg("averageRating"), 2).alias("avg_rating"),
        )
        .orderBy("bracket_order")
        .drop("bracket_order")
        .toPandas()
    )

    # Runtime trends by decade
    decade_df = (
        df.filter(
            F.col("runtimeMinutes").isNotNull()
            & (F.col("runtimeMinutes") >= 30)
            & (F.col("runtimeMinutes") <= 300)
            & F.col("startYear").isNotNull()
            & (F.col("startYear") >= 1910)
            & (F.col("startYear") <= 2025)
        )
        .withColumn("decade", (F.floor(F.col("startYear") / 10) * 10).cast("int"))
        .groupBy("decade")
        .agg(
            F.count(F.lit(1)).alias("movie_count"),
            F.round(F.avg("runtimeMinutes"), 1).alias("avg_runtime"),
        )
        .orderBy("decade")
        .toPandas()
    )

    return bracket_summary, decade_df


def get_top_rated_movies(
    df: DataFrame, min_votes: int = 25000, limit: int = 20
) -> pd.DataFrame:
    """Retrieve top-rated feature films with statistically significant vote volume."""
    logger.info("Extracting top %d movies (min_votes >= %d)...", limit, min_votes)
    top_df = (
        df.filter(
            F.col("averageRating").isNotNull()
            & F.col("numVotes").isNotNull()
            & (F.col("numVotes") >= min_votes)
        )
        .select(
            "tconst",
            "primaryTitle",
            "startYear",
            "genres",
            "averageRating",
            "numVotes",
            "directors",
        )
        .orderBy(F.col("averageRating").desc(), F.col("numVotes").desc())
        .limit(limit)
    )
    return top_df.toPandas()

