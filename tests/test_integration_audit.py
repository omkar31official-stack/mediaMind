"""MediaMind - Comprehensive Frontend & Backend Integration Audit Test Suite."""

from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Ensure runtime environment
os.environ.setdefault("PYSPARK_PYTHON", sys.executable)
os.environ.setdefault("PYSPARK_DRIVER_PYTHON", sys.executable)
os.environ.setdefault("SPARK_LOCAL_IP", "127.0.0.1")
if not os.environ.get("JAVA_HOME"):
    for jdk in ["/media/omkar/Storage/tools/jdk-21", "/usr/lib/jvm/java-21-openjdk-amd64"]:
        if Path(jdk).is_dir():
            os.environ["JAVA_HOME"] = jdk
            break
if os.environ.get("JAVA_HOME"):
    java_bin = str(Path(os.environ["JAVA_HOME"]) / "bin")
    if java_bin not in os.environ.get("PATH", ""):
        os.environ["PATH"] = f"{java_bin}:{os.environ.get('PATH', '')}"

os.environ["MPLCONFIGDIR"] = str(PROJECT_ROOT / "temp" / "cache" / "matplotlib")
(PROJECT_ROOT / "temp" / "cache" / "matplotlib").mkdir(parents=True, exist_ok=True)

from dashboard.services.data_service import (
    get_genre_stats,
    get_model_evaluation_data,
    get_movie_cast,
    get_overview_kpis,
    get_production_timeline,
    search_movies,
    search_people,
)
from dashboard.services.model_service import (
    GENRE_COLUMNS,
    build_feature_vector,
    predict_single_film,
)


class TestIntegrationAudit(unittest.TestCase):
    """Systematic integration tests verifying real data flow between backend and frontend."""

    def test_overview_service_data_flow(self) -> None:
        """Verify Overview page KPIs, production timeline, and genre statistics."""
        kpis = get_overview_kpis()
        self.assertEqual(kpis["total_movies"], 760332)
        self.assertEqual(kpis["rated_movies"], 351468)
        self.assertEqual(kpis["champion_model"], "Gradient-Boosted Trees (GBT)")
        self.assertAlmostEqual(kpis["champion_roc_auc"], 0.8901, places=4)

        timeline = get_production_timeline()
        self.assertFalse(timeline.empty)
        self.assertIn("startYear", timeline.columns)
        self.assertIn("total_movies", timeline.columns)
        self.assertIn("rated_movies", timeline.columns)
        self.assertTrue((timeline["startYear"] >= 1910).all())

        genres = get_genre_stats()
        self.assertFalse(genres.empty)
        self.assertIn("genre", genres.columns)
        self.assertIn("movie_count", genres.columns)
        self.assertIn("avg_rating", genres.columns)

    def test_movie_search_and_pagination(self) -> None:
        """Verify Explore Movies pushdown search, multi-genre filter, and pagination."""
        # 1. Search by title
        pdf, total = search_movies(search_query="Inception", limit=5)
        self.assertGreater(total, 0)
        self.assertFalse(pdf.empty)
        self.assertIn("tconst", pdf.columns)
        self.assertIn("director_names", pdf.columns)
        inception = pdf.iloc[0]
        self.assertIn("Inception", inception["primaryTitle"])

        # 2. Pagination test: Page 1 and Page 2 should have distinct records
        p1, t1 = search_movies(limit=10, offset=0, sort_by="numVotes_desc")
        p2, t2 = search_movies(limit=10, offset=10, sort_by="numVotes_desc")
        self.assertEqual(t1, t2)
        self.assertEqual(len(p1), 10)
        self.assertEqual(len(p2), 10)
        p1_ids = set(p1["tconst"])
        p2_ids = set(p2["tconst"])
        self.assertTrue(p1_ids.isdisjoint(p2_ids), "Pagination offset must produce non-overlapping results")

    def test_movie_cast_credits_attribution(self) -> None:
        """Verify Film Inspector cast retrieval for known films."""
        cast = get_movie_cast("tt0111161")  # The Shawshank Redemption
        self.assertGreater(len(cast), 0)
        names = [c["name"] for c in cast]
        self.assertIn("Tim Robbins", names)
        self.assertIn("Morgan Freeman", names)

        # Characters check
        roles = [c["characters"] for c in cast if c["name"] == "Morgan Freeman"]
        self.assertTrue(any("Red" in str(r) for r in roles))

    def test_people_search_performers_filtering(self) -> None:
        """Verify Actors & Actresses view returns 12 performers with exact counting."""
        pdf, total = search_people(category="performers", limit=12, offset=0)
        self.assertFalse(pdf.empty)
        self.assertEqual(len(pdf), 12)
        # All returned categories must be actor or actress
        self.assertTrue(pdf["category"].isin(["actor", "actress"]).all())
        # Total count should match total performers in curated dataset (~368k)
        self.assertGreater(total, 300000)

    def test_people_search_creatives_filtering(self) -> None:
        """Verify Directors & Writers view returns 12 filmmakers (reproducing and fixing the 0-item bug)."""
        pdf, total = search_people(category="creatives", limit=12, offset=0)
        self.assertFalse(pdf.empty)
        self.assertEqual(len(pdf), 12, "Creatives search must return full page limit, not 0!")
        self.assertTrue(pdf["category"].isin(["director", "writer"]).all())
        self.assertGreater(total, 50000)

    def test_people_specific_roles(self) -> None:
        """Verify individual category filters: director, writer, actor, actress."""
        for cat in ["director", "writer", "actor", "actress"]:
            pdf, total = search_people(category=cat, limit=5)
            self.assertFalse(pdf.empty)
            self.assertTrue((pdf["category"] == cat).all())
            self.assertGreater(total, 0)

    def test_strict_leakage_prevention(self) -> None:
        """Verify that retrospective post-release metrics are never leaked into the model."""
        leakage_cols = {"averageRating", "numVotes", "success", "label"}
        for col in GENRE_COLUMNS:
            self.assertNotIn(col, leakage_cols)

        # Build feature vector and verify dimensions
        vec = build_feature_vector(
            start_year=2026,
            runtime_minutes=120,
            is_adult=0,
            genres=["Action", "Thriller"],
            has_director=1,
            director_count=1,
            has_writer=1,
            writer_count=1,
        )
        self.assertEqual(len(vec), 36)

    def test_model_inference_pipeline(self) -> None:
        """Verify end-to-end model inference via predict_single_film."""
        res = predict_single_film(
            start_year=2026,
            runtime_minutes=115,
            is_adult=0,
            genres=["Action", "Sci-Fi"],
            has_director=1,
            director_count=1,
            has_writer=1,
            writer_count=2,
        )
        self.assertIn("predicted_class", res)
        self.assertIn(res["predicted_class"], [0, 1])
        self.assertIn("hit_probability", res)
        self.assertTrue(0.0 <= res["hit_probability"] <= 1.0)
        self.assertIn("verdict", res)
        self.assertEqual(res["features_count"], 36)
        self.assertFalse(res["runtime_imputed_used"])

    def test_model_inference_edge_case_imputation(self) -> None:
        """Verify model inference with missing runtime and no genres."""
        res = predict_single_film(
            start_year=2027,
            runtime_minutes=None,
            is_adult=0,
            genres=[],
            has_director=0,
            director_count=0,
            has_writer=0,
            writer_count=0,
        )
        self.assertIn("predicted_class", res)
        self.assertTrue(res["runtime_imputed_used"])
        self.assertEqual(res["features_count"], 36)

    def test_model_evaluation_metrics_load(self) -> None:
        """Verify Model Performance page loads Phase 4 evaluation metrics."""
        data = get_model_evaluation_data()
        self.assertEqual(data.get("best_model"), "GBT")
        metrics = data.get("metrics", [])
        self.assertEqual(len(metrics), 3)
        gbt_metric = next((m for m in metrics if m["model_name"] == "GBT"), None)
        self.assertIsNotNone(gbt_metric)
        self.assertAlmostEqual(gbt_metric["pr_auc"], 0.1068, places=4)
        self.assertAlmostEqual(gbt_metric["roc_auc"], 0.8901, places=4)


if __name__ == "__main__":
    unittest.main()

