"""MediaMind - Unit tests for Phase 2 Exploratory Data Analysis (EDA)."""

from __future__ import annotations

import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

# Ensure project root in sys.path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from pyspark.sql import SparkSession
from pyspark.sql.types import (
    DoubleType,
    IntegerType,
    LongType,
    StringType,
    StructField,
    StructType,
)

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
from src.analysis.visualizer import generate_all_visualizations
from src.ingestion.config import get_spark_session


class TestAnalysisModule(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.spark = get_spark_session(
            app_name="MediaMind-EDA-Test",
            master="local[2]",
            driver_memory="1g",
        )
        cls.temp_dir = Path(tempfile.mkdtemp(prefix="mediamind_eda_test_"))

        # Synthetic movie dataset
        rows = [
            ("tt0000001", "movie", "Film Alpha", "Film Alpha", 0, 2015, None, 120, "Action,Drama", 8.2, 50000, "nm0001", "nm0002"),
            ("tt0000002", "movie", "Film Beta", "Film Beta", 0, 2018, None, 95, "Comedy,Romance", 6.5, 1200, "nm0003", None),
            ("tt0000003", "movie", "Film Gamma", "Film Gamma", 0, 2020, None, 140, "Action,Sci-Fi", 9.1, 150000, "nm0001", "nm0004"),
            ("tt0000004", "movie", "Film Delta", "Film Delta", 0, 1995, None, 85, "Horror", 5.0, 300, None, None),
            ("tt0000005", "movie", "Film Epsilon", "Film Epsilon", 0, 2022, None, None, None, None, None, "nm0005", "nm0006"),
            ("tt0000006", "movie", "Film Zeta", "Film Zeta", 0, 1930, None, 75, "Drama", 7.8, 8000, "nm0007", "nm0008"),
            ("tt0000007", "movie", "Film Eta", "Film Eta", 0, 2018, None, 110, "Comedy", 4.2, 50, "nm0009", None),
        ]
        schema = StructType([
            StructField("tconst", StringType(), True),
            StructField("titleType", StringType(), True),
            StructField("primaryTitle", StringType(), True),
            StructField("originalTitle", StringType(), True),
            StructField("isAdult", IntegerType(), True),
            StructField("startYear", IntegerType(), True),
            StructField("endYear", IntegerType(), True),
            StructField("runtimeMinutes", IntegerType(), True),
            StructField("genres", StringType(), True),
            StructField("averageRating", DoubleType(), True),
            StructField("numVotes", LongType(), True),
            StructField("directors", StringType(), True),
            StructField("writers", StringType(), True),
        ])
        cls.df = cls.spark.createDataFrame(rows, schema=schema)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.spark.stop()
        if cls.temp_dir.exists():
            shutil.rmtree(cls.temp_dir, ignore_errors=True)

    def test_inspect_dataset(self) -> None:
        """Verify column inspection and null counting."""
        info = inspect_dataset(self.df)
        self.assertEqual(info["total_records"], 7)
        self.assertEqual(len(info["columns"]), 13)
        self.assertEqual(info["null_counts"]["averageRating"], 1)
        self.assertEqual(info["null_counts"]["runtimeMinutes"], 1)
        self.assertEqual(info["null_counts"]["genres"], 1)
        self.assertEqual(info["duplicate_tconst_count"], 0)

    def test_numerical_summary(self) -> None:
        """Verify summary statistics for numeric columns."""
        summary = get_numerical_summary(self.df)
        self.assertEqual(len(summary), 4)  # startYear, runtimeMinutes, averageRating, numVotes
        cols = summary["Column"].tolist()
        self.assertIn("startYear", cols)
        self.assertIn("averageRating", cols)

        rating_row = summary[summary["Column"] == "averageRating"].iloc[0]
        self.assertEqual(rating_row["Count"], 6)
        self.assertAlmostEqual(rating_row["Min"], 4.2)
        self.assertAlmostEqual(rating_row["Max"], 9.1)

    def test_movies_by_year(self) -> None:
        """Verify production over time aggregation."""
        df_year = analyze_movies_by_year(self.df, min_year=1900, max_year=2025)
        self.assertEqual(len(df_year), 6)  # 1930, 1995, 2015, 2018, 2020, 2022
        year_2018 = df_year[df_year["startYear"] == 2018].iloc[0]
        self.assertEqual(year_2018["total_movies"], 2)
        self.assertEqual(year_2018["rated_movies"], 2)

    def test_genre_analysis(self) -> None:
        """Verify comma-separated genre explosion and aggregation."""
        df_genres = analyze_genres(self.df)
        genres = df_genres["genre"].tolist()
        self.assertIn("Action", genres)
        self.assertIn("Comedy", genres)
        self.assertIn("Drama", genres)

        action_row = df_genres[df_genres["genre"] == "Action"].iloc[0]
        self.assertEqual(action_row["movie_count"], 2)  # Film Alpha & Film Gamma
        # avg rating of Film Alpha (8.2) and Film Gamma (9.1) = 8.65
        self.assertAlmostEqual(action_row["avg_rating"], 8.65, places=2)

    def test_rating_and_vote_distributions(self) -> None:
        """Verify rating brackets and vote tier calculations."""
        df_brackets, df_fine = analyze_rating_distribution(self.df)
        self.assertEqual(df_brackets["count"].sum(), 6)

        df_votes = analyze_vote_distribution(self.df)
        self.assertEqual(df_votes["movie_count"].sum(), 6)

    def test_runtime_distribution(self) -> None:
        """Verify runtime brackets and decade analysis."""
        df_brackets, df_decades = analyze_runtime_distribution(self.df)
        self.assertEqual(df_brackets["movie_count"].sum(), 6)
        self.assertTrue(len(df_decades) > 0)

    def test_top_rated_movies(self) -> None:
        """Verify filtering by minimum vote threshold."""
        # Minimum 25,000 votes should return Film Gamma (150k) and Film Alpha (50k)
        top = get_top_rated_movies(self.df, min_votes=25000, limit=10)
        self.assertEqual(len(top), 2)
        self.assertEqual(top.iloc[0]["primaryTitle"], "Film Gamma")
        self.assertEqual(top.iloc[1]["primaryTitle"], "Film Alpha")

    def test_visualization_generation(self) -> None:
        """Verify that charts render cleanly to disk without errors."""
        df_year = analyze_movies_by_year(self.df)
        df_genres = analyze_genres(self.df)
        _, df_fine = analyze_rating_distribution(self.df)
        df_votes = analyze_vote_distribution(self.df)
        df_brackets, df_decades = analyze_runtime_distribution(self.df)

        fig_dir = self.temp_dir / "figures"
        paths = generate_all_visualizations(
            df_year=df_year,
            df_genres=df_genres,
            df_fine_rating=df_fine,
            df_votes=df_votes,
            df_runtime_brackets=df_brackets,
            df_runtime_decades=df_decades,
            output_dir=fig_dir,
        )

        self.assertEqual(len(paths), 7)
        for key, p in paths.items():
            self.assertTrue(p.is_file(), f"Chart {key} was not generated: {p}")
            self.assertGreater(p.stat().st_size, 1000)


if __name__ == "__main__":
    unittest.main()
