"""MediaMind - Unit tests for Phase 1 Ingestion Pipeline.

Uses small synthetic in-memory / temporary test data to verify:
- Dataset loading
- Schema validation
- Missing-value handling (\\N -> NULL)
- Duplicate detection
- Join correctness
- Parquet read/write
"""

from __future__ import annotations

import gzip
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

# Ensure project root is in sys.path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from pyspark.sql import SparkSession
from pyspark.sql.types import DoubleType, IntegerType, LongType, StringType

from src.ingestion.config import get_spark_session
from src.ingestion.integrator import integrate_movies, save_as_parquet
from src.ingestion.loader import load_raw_dataset
from src.ingestion.schemas import (
    SCHEMAS_MAP,
    TITLE_BASICS_SCHEMA,
    TITLE_CREW_SCHEMA,
    TITLE_RATINGS_SCHEMA,
)
from src.ingestion.validator import validate_dataset


class TestIngestionPipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.spark = get_spark_session(
            app_name="MediaMind-Ingestion-Test",
            master="local[2]",
            driver_memory="1g",
        )
        cls.temp_dir = Path(tempfile.mkdtemp(prefix="mediamind_test_"))

        # Create synthetic raw files for testing
        cls.synthetic_raw_dir = cls.temp_dir / "raw"
        cls.synthetic_raw_dir.mkdir(parents=True, exist_ok=True)

        # 1. Synthetic title.basics.tsv.gz (including \N, quotes, duplicates)
        basics_path = cls.synthetic_raw_dir / "title.basics.tsv.gz"
        with gzip.open(basics_path, "wt", encoding="utf-8") as f:
            f.write(
                "tconst\ttitleType\tprimaryTitle\toriginalTitle\tisAdult\tstartYear\tendYear\truntimeMinutes\tgenres\n"
            )
            # Normal movie
            f.write("tt0000001\tmovie\tAlpha Movie\tAlpha Movie\t0\t2020\t\\N\t120\tAction,Drama\n")
            # Movie with quotes inside title and \N in genres
            f.write("tt0000002\tmovie\tThe \"Great\" Film\tThe \"Great\" Film\t0\t2021\t\\N\t95\t\\N\n")
            # TV Series (should be filtered out of movie dataset)
            f.write("tt0000003\ttvSeries\tBeta Show\tBeta Show\t0\t2018\t2022\t45\tComedy\n")
            # Duplicate movie (tconst tt0000001 again)
            f.write("tt0000001\tmovie\tAlpha Duplicate\tAlpha Duplicate\t0\t2020\t\\N\t120\tAction\n")
            # Movie with negative runtime anomaly
            f.write("tt0000004\tmovie\tAnomaly Movie\tAnomaly Movie\t0\t1820\t\\N\t-10\tHorror\n")

        # 2. Synthetic title.ratings.tsv.gz
        ratings_path = cls.synthetic_raw_dir / "title.ratings.tsv.gz"
        with gzip.open(ratings_path, "wt", encoding="utf-8") as f:
            f.write("tconst\taverageRating\tnumVotes\n")
            f.write("tt0000001\t8.5\t15000\n")
            f.write("tt0000002\t7.2\t500\n")
            # tt0000004 is unrated (tests left join)
            # Anomaly: rating > 10.0
            f.write("tt9999999\t12.5\t10\n")

        # 3. Synthetic title.crew.tsv.gz
        crew_path = cls.synthetic_raw_dir / "title.crew.tsv.gz"
        with gzip.open(crew_path, "wt", encoding="utf-8") as f:
            f.write("tconst\tdirectors\twriters\n")
            f.write("tt0000001\tnm0000001,nm0000002\tnm0000003\n")
            f.write("tt0000002\tnm0000004\t\\N\n")

    @classmethod
    def tearDownClass(cls) -> None:
        cls.spark.stop()
        if cls.temp_dir.exists():
            shutil.rmtree(cls.temp_dir, ignore_errors=True)

    def test_schema_definitions(self) -> None:
        """Verify that schemas have expected types and field names."""
        for field in TITLE_BASICS_SCHEMA.fields:
            if field.name == "tconst":
                self.assertIsInstance(field.dataType, StringType)
            elif field.name in ("isAdult", "startYear", "endYear", "runtimeMinutes"):
                self.assertIsInstance(field.dataType, IntegerType)

        for field in TITLE_RATINGS_SCHEMA.fields:
            if field.name == "tconst":
                self.assertIsInstance(field.dataType, StringType)
            elif field.name == "averageRating":
                self.assertIsInstance(field.dataType, DoubleType)
            elif field.name == "numVotes":
                self.assertIsInstance(field.dataType, LongType)

        for field in TITLE_CREW_SCHEMA.fields:
            self.assertIsInstance(field.dataType, StringType)

    def test_missing_value_handling_and_loading(self) -> None:
        """Verify that \\N is correctly parsed as null and strings/ints parse properly."""
        df = load_raw_dataset(
            self.spark, "title.basics", raw_dir=self.synthetic_raw_dir
        )
        self.assertEqual(df.count(), 5)

        # Check that genres for tt0000002 is NULL, not the string '\N'
        row_tt2 = df.filter(df.tconst == "tt0000002").first()
        self.assertIsNotNone(row_tt2)
        self.assertIsNone(row_tt2["genres"])
        self.assertIsNone(row_tt2["endYear"])
        self.assertEqual(row_tt2["startYear"], 2021)
        self.assertEqual(row_tt2["runtimeMinutes"], 95)
        # Check that title with embedded double quotes parsed cleanly
        self.assertEqual(row_tt2["primaryTitle"], 'The "Great" Film')

    def test_loader_file_not_found(self) -> None:
        """Verify FileNotFoundError is raised when raw file is missing."""
        empty_dir = self.temp_dir / "empty_dir"
        empty_dir.mkdir(exist_ok=True)
        with self.assertRaises(FileNotFoundError):
            load_raw_dataset(self.spark, "title.basics", raw_dir=empty_dir)

    def test_validation_and_duplicate_detection(self) -> None:
        """Verify duplicate detection and domain anomaly checks."""
        df = load_raw_dataset(
            self.spark, "title.basics", raw_dir=self.synthetic_raw_dir
        )
        res = validate_dataset(df, "title.basics", compute_domain_checks=True)

        self.assertEqual(res.record_count, 5)
        # tt0000001 occurs twice, so duplicate count should be exactly 1
        self.assertEqual(res.duplicate_count, 1)
        self.assertGreater(res.duplicate_rate, 0.0)

        # tt0000004 has runtime -10 and startYear 1820
        self.assertEqual(res.invalid_record_counts.get("non_positive_runtime"), 1)
        self.assertEqual(res.invalid_record_counts.get("unrealistic_startYear"), 1)

    def test_ratings_validation(self) -> None:
        """Verify ratings out-of-bounds anomaly check."""
        df = load_raw_dataset(
            self.spark, "title.ratings", raw_dir=self.synthetic_raw_dir
        )
        res = validate_dataset(df, "title.ratings", compute_domain_checks=True)
        self.assertEqual(res.record_count, 3)
        self.assertEqual(res.invalid_record_counts.get("rating_out_of_bounds"), 1)

    def test_join_correctness(self) -> None:
        """Verify left join between basics, ratings, and crew on tconst."""
        basics_df = load_raw_dataset(
            self.spark, "title.basics", raw_dir=self.synthetic_raw_dir
        )
        ratings_df = load_raw_dataset(
            self.spark, "title.ratings", raw_dir=self.synthetic_raw_dir
        )
        crew_df = load_raw_dataset(
            self.spark, "title.crew", raw_dir=self.synthetic_raw_dir
        )

        integrated_df, stats = integrate_movies(
            basics_df, ratings_df, crew_df, title_type="movie"
        )

        # Out of 5 basics rows: 1 is tvSeries (tt0000003), 4 are movies
        self.assertEqual(stats.feature_film_count, 4)
        self.assertEqual(stats.total_basics_records, 5)

        # Check row schema in integrated output
        expected_cols = [
            "tconst",
            "titleType",
            "primaryTitle",
            "originalTitle",
            "isAdult",
            "startYear",
            "endYear",
            "runtimeMinutes",
            "genres",
            "averageRating",
            "numVotes",
            "directors",
            "writers",
        ]
        self.assertEqual(integrated_df.columns, expected_cols)

        # Verify left join values for tt0000002
        tt2 = integrated_df.filter(integrated_df.tconst == "tt0000002").first()
        self.assertEqual(tt2["averageRating"], 7.2)
        self.assertEqual(tt2["numVotes"], 500)
        self.assertEqual(tt2["directors"], "nm0000004")
        self.assertIsNone(tt2["writers"])

        # Verify unrated movie tt0000004 has null ratings but is preserved
        tt4 = integrated_df.filter(integrated_df.tconst == "tt0000004").first()
        self.assertIsNotNone(tt4)
        self.assertIsNone(tt4["averageRating"])
        self.assertIsNone(tt4["numVotes"])

    def test_parquet_roundtrip(self) -> None:
        """Verify writing and reading back compressed Parquet."""
        basics_df = load_raw_dataset(
            self.spark, "title.basics", raw_dir=self.synthetic_raw_dir
        )
        parquet_out = self.temp_dir / "test_basics.parquet"
        save_as_parquet(basics_df, parquet_out, num_partitions=1, mode="overwrite")

        self.assertTrue(parquet_out.is_dir())
        read_back = self.spark.read.parquet(str(parquet_out))
        self.assertEqual(read_back.count(), 5)
        self.assertEqual(read_back.columns, basics_df.columns)


if __name__ == "__main__":
    unittest.main()
