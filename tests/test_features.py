"""MediaMind - Unit tests for Phase 3 Feature Engineering."""

from __future__ import annotations

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from pyspark.sql.types import (
    DoubleType,
    IntegerType,
    LongType,
    StringType,
    StructField,
    StructType,
)

from src.features.preprocessor import (
    build_ml_pipeline,
    clean_missing_records,
    fit_and_transform_pipeline,
)
from src.features.selector import (
    EXCLUDED_LEAKAGE_COLUMNS,
    add_credit_features,
    add_genre_binary_features,
    discover_genres,
    prepare_candidate_features,
)
from src.features.target import (
    add_target_label,
    compare_thresholds,
    filter_rated_movies,
)
from src.ingestion.config import get_spark_session


class TestFeatureEngineering(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.spark = get_spark_session(
            app_name="MediaMind-FE-Test",
            master="local[2]",
            driver_memory="1g",
        )
        cls.temp_dir = Path(tempfile.mkdtemp(prefix="mediamind_fe_test_"))

        # Synthetic movie dataset covering rated, unrated, various years, missing values, and genres
        rows = [
            # High rating & high votes -> SUCCESS
            ("tt0001", "movie", "Hit Drama", "Hit Drama", 0, 2015, None, 120, "Drama,Romance", 8.2, 50000, "nm001", "nm002,nm003"),
            # High rating but LOW votes -> LESS SUCCESSFUL
            ("tt0002", "movie", "Niche Gem", "Niche Gem", 0, 2017, None, 95, "Comedy", 7.8, 1200, "nm004", None),
            # Low rating but HIGH votes -> LESS SUCCESSFUL
            ("tt0003", "movie", "Popular Flop", "Popular Flop", 0, 2012, None, 110, "Action,Sci-Fi", 5.2, 80000, "nm001", "nm005"),
            # Low rating & low votes -> LESS SUCCESSFUL
            ("tt0004", "movie", "Indie Short", "Indie Short", 0, 2018, None, 75, "Horror", 4.5, 300, None, None),
            # Modern release for test split -> SUCCESS
            ("tt0005", "movie", "Modern Hit", "Modern Hit", 0, 2021, None, 140, "Action,Drama", 8.0, 35000, "nm006", "nm007"),
            # Modern release for test split -> LESS SUCCESSFUL
            ("tt0006", "movie", "Modern Indie", "Modern Indie", 0, 2022, None, None, "Comedy", 6.8, 500, "nm008", None),
            # Unrated movie 1 (missing both) -> EXCLUDED
            ("tt0007", "movie", "Unrated Film 1", "Unrated Film 1", 0, 2019, None, 90, "Documentary", None, None, "nm009", "nm010"),
            # Unrated movie 2 (missing votes) -> EXCLUDED
            ("tt0008", "movie", "Unrated Film 2", "Unrated Film 2", 0, 2016, None, 85, None, 6.0, None, None, None),
            # Missing startYear -> CLEANED OUT
            ("tt0009", "movie", "No Year Film", "No Year Film", 0, None, None, 100, "Drama", 7.5, 15000, "nm011", "nm012"),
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

    def test_filter_rated_movies(self) -> None:
        """Verify that unrated titles are correctly excluded from training candidates."""
        rated_df, total_cnt, excluded_cnt = filter_rated_movies(self.df)
        self.assertEqual(total_cnt, 9)
        self.assertEqual(excluded_cnt, 2)
        self.assertEqual(rated_df.count(), 7)

    def test_target_labeling_logic(self) -> None:
        """Verify that success and label adhere strictly to the dual threshold."""
        labeled = add_target_label(self.df, min_rating=7.0, min_votes=10000)

        # tt0001 (8.2 rating, 50k votes) -> 1
        row1 = labeled.filter("tconst = 'tt0001'").first()
        self.assertEqual(row1["success"], 1)
        self.assertEqual(row1["label"], 1.0)

        # tt0002 (7.8 rating, 1.2k votes) -> 0 (fails vote threshold)
        row2 = labeled.filter("tconst = 'tt0002'").first()
        self.assertEqual(row2["success"], 0)
        self.assertEqual(row2["label"], 0.0)

        # tt0003 (5.2 rating, 80k votes) -> 0 (fails rating threshold)
        row3 = labeled.filter("tconst = 'tt0003'").first()
        self.assertEqual(row3["success"], 0)
        self.assertEqual(row3["label"], 0.0)

        # tt0007 (unrated) -> Null
        row7 = labeled.filter("tconst = 'tt0007'").first()
        self.assertIsNone(row7["success"])
        self.assertIsNone(row7["label"])

    def test_compare_thresholds(self) -> None:
        """Verify threshold comparison logic across multiple criteria."""
        results = compare_thresholds(self.df)
        self.assertTrue(len(results) > 0)
        proposed = [r for r in results if "10,000" in r["name"] and "7.0" in r["name"]][0]
        # In our synthetic dataset: tt0001 (8.2, 50k), tt0005 (8.0, 35k), tt0009 (7.5, 15k) meet threshold = 3
        self.assertEqual(proposed["success_count"], 3)
        self.assertEqual(proposed["total_rated"], 7)

    def test_leakage_prevention(self) -> None:
        """Ensure no post-release target metrics exist in selected pre-release features."""
        genres = discover_genres(self.df)
        _, selected_features = prepare_candidate_features(self.df, genres)

        for col in EXCLUDED_LEAKAGE_COLUMNS:
            self.assertNotIn(col, selected_features, f"Data leakage detected! {col} found in features.")

    def test_genre_discovery_and_encoding(self) -> None:
        """Verify dynamic genre extraction and multi-label binary flag creation."""
        genres = discover_genres(self.df)
        self.assertIn("Drama", genres)
        self.assertIn("Comedy", genres)
        self.assertIn("Action", genres)

        transformed, genre_cols = add_genre_binary_features(self.df, genres)
        self.assertIn("genre_Drama", genre_cols)
        self.assertIn("genre_Unknown", genre_cols)

        # Check tt0001 (Drama,Romance)
        row1 = transformed.filter("tconst = 'tt0001'").first()
        self.assertEqual(row1["genre_Drama"], 1)
        self.assertEqual(row1["genre_Romance"], 1)
        self.assertEqual(row1["genre_Action"], 0)
        self.assertEqual(row1["genre_Unknown"], 0)

        # Check tt0008 (genres is None)
        row8 = transformed.filter("tconst = 'tt0008'").first()
        self.assertEqual(row8["genre_Unknown"], 1)
        self.assertEqual(row8["genre_Drama"], 0)

    def test_credit_features(self) -> None:
        """Verify director and writer credit indicators and counts."""
        transformed, credit_cols = add_credit_features(self.df)
        self.assertEqual(credit_cols, ["has_director", "director_count", "has_writer", "writer_count"])

        # tt0001: 1 director ("nm001"), 2 writers ("nm002,nm003")
        row1 = transformed.filter("tconst = 'tt0001'").first()
        self.assertEqual(row1["has_director"], 1)
        self.assertEqual(row1["director_count"], 1)
        self.assertEqual(row1["has_writer"], 1)
        self.assertEqual(row1["writer_count"], 2)

        # tt0004: None for both
        row4 = transformed.filter("tconst = 'tt0004'").first()
        self.assertEqual(row4["has_director"], 0)
        self.assertEqual(row4["director_count"], 0)
        self.assertEqual(row4["has_writer"], 0)
        self.assertEqual(row4["writer_count"], 0)

    def test_clean_missing_start_year(self) -> None:
        """Verify that rows without valid release year are safely removed."""
        cleaned, removed = clean_missing_records(self.df)
        self.assertEqual(removed, 1)  # tt0009 removed
        self.assertEqual(cleaned.count(), 8)

    def test_pipeline_imputation_and_vector_assembly(self) -> None:
        """Verify that missing runtime is imputed and VectorAssembler outputs 'features' vector."""
        rated_df, _, _ = filter_rated_movies(self.df)
        cleaned_df, _ = clean_missing_records(rated_df)
        genres = discover_genres(cleaned_df)
        df_candidates, selected_features = prepare_candidate_features(cleaned_df, genres)

        pipeline, vector_inputs = build_ml_pipeline(selected_features, runtime_imputation_strategy="median")
        model, train_transformed, _ = fit_and_transform_pipeline(pipeline, df_candidates)

        self.assertIn("features", train_transformed.columns)
        self.assertIn("runtimeMinutes_imputed", train_transformed.columns)

        # Row with missing runtime (tt0006) should now have a positive numeric imputed value
        imputed_row = train_transformed.filter("tconst = 'tt0006'").first()
        self.assertIsNotNone(imputed_row["runtimeMinutes_imputed"])
        self.assertGreater(imputed_row["runtimeMinutes_imputed"], 0)

        # Verify Vector size matches vector input count
        vec = imputed_row["features"]
        self.assertEqual(len(vec), len(vector_inputs))

    def test_chronological_split(self) -> None:
        """Verify that train and test partitions do not overlap in release years."""
        rated_df, _, _ = filter_rated_movies(self.df)
        cleaned_df, _ = clean_missing_records(rated_df)

        cutoff = 2018
        train_df = cleaned_df.filter(cleaned_df.startYear <= cutoff)
        test_df = cleaned_df.filter(cleaned_df.startYear > cutoff)

        train_max_year = train_df.agg({"startYear": "max"}).first()[0]
        test_min_year = test_df.agg({"startYear": "min"}).first()[0]

        self.assertLessEqual(train_max_year, cutoff)
        self.assertGreater(test_min_year, cutoff)
        self.assertEqual(train_df.count() + test_df.count(), cleaned_df.count())

    def test_parquet_roundtrip(self) -> None:
        """Verify that generated ML datasets write to and read back from Parquet properly."""
        rated_df, _, _ = filter_rated_movies(self.df)
        labeled = add_target_label(rated_df)
        cleaned_df, _ = clean_missing_records(labeled)
        genres = discover_genres(cleaned_df)
        df_candidates, selected_features = prepare_candidate_features(cleaned_df, genres)

        pipeline, _ = build_ml_pipeline(selected_features)
        _, transformed, _ = fit_and_transform_pipeline(pipeline, df_candidates)

        cols_to_save = ["tconst", "primaryTitle", "startYear", "success", "label", "features"]
        subset = transformed.select(*cols_to_save)

        output_path = self.temp_dir / "test_ml_dataset.parquet"
        subset.write.mode("overwrite").parquet(str(output_path))

        read_df = self.spark.read.parquet(str(output_path))
        self.assertEqual(read_df.count(), subset.count())
        self.assertIn("features", read_df.columns)
        self.assertIn("label", read_df.columns)
        self.assertIn("success", read_df.columns)


if __name__ == "__main__":
    unittest.main()

