"""MediaMind - Unit tests for Phase 5 Streamlit Dashboard Services and Components."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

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
    TRAINING_MEDIAN_RUNTIME,
    build_feature_vector,
)
from dashboard.styles.theme import (
    ACCENT_LIME,
    BG_MAIN,
    CARD_SURFACE,
    get_plotly_layout,
)


class TestDashboard(unittest.TestCase):
    def test_overview_kpis(self) -> None:
        """Verify that platform KPIs match exact measured Phase 1-4 pipeline results."""
        kpis = get_overview_kpis()
        self.assertEqual(kpis["total_movies"], 760332)
        self.assertEqual(kpis["rated_movies"], 351468)
        self.assertEqual(kpis["unrated_movies"], 408864)
        self.assertEqual(kpis["ml_modeling_movies"], 351435)
        self.assertEqual(kpis["hit_movies"], 4968)
        self.assertAlmostEqual(kpis["champion_roc_auc"], 0.8901, places=4)
        self.assertAlmostEqual(kpis["champion_pr_auc"], 0.1068, places=4)

    def test_search_movies(self) -> None:
        """Verify fast pushdown movie queries."""
        pdf, total = search_movies(
            search_query="Shawshank",
            min_year=1990,
            max_year=2000,
            limit=5,
        )
        self.assertGreater(total, 0)
        self.assertFalse(pdf.empty)
        row = pdf.iloc[0]
        self.assertIn("Shawshank", row["primaryTitle"])
        self.assertEqual(row["startYear"], 1994)
        self.assertGreaterEqual(row["averageRating"], 9.0)

    def test_get_movie_cast(self) -> None:
        """Verify principal cast attribution retrieval."""
        cast = get_movie_cast("tt0111161")  # The Shawshank Redemption
        self.assertGreater(len(cast), 0)
        actor_names = [c["name"] for c in cast]
        self.assertIn("Tim Robbins", actor_names)
        self.assertIn("Morgan Freeman", actor_names)

        # Check character names
        freeman_entry = [c for c in cast if c["name"] == "Morgan Freeman"][0]
        self.assertIn("Red", freeman_entry["characters"])

    def test_search_people(self) -> None:
        """Verify people query across actors, directors, and writers."""
        pdf, total = search_people(
            category="director",
            search_query="Nolan",
            min_movies=3,
            limit=5,
        )
        self.assertGreater(total, 0)
        self.assertFalse(pdf.empty)
        names = pdf["name"].tolist()
        self.assertTrue(any("Nolan" in n for n in names))

    def test_production_timeline(self) -> None:
        """Verify macro production volume aggregation."""
        df = get_production_timeline()
        self.assertFalse(df.empty)
        self.assertIn("startYear", df.columns)
        self.assertIn("total_movies", df.columns)
        self.assertIn("rated_movies", df.columns)
        self.assertGreater(len(df), 50)

    def test_genre_stats(self) -> None:
        """Verify genre aggregation across films."""
        df = get_genre_stats()
        self.assertFalse(df.empty)
        self.assertIn("genre", df.columns)
        self.assertIn("movie_count", df.columns)
        top_genre = df.iloc[0]["genre"]
        self.assertEqual(top_genre, "Drama")

    def test_model_evaluation_data(self) -> None:
        """Verify loading of Phase 4 evaluation metrics JSON."""
        data = get_model_evaluation_data()
        self.assertIn("best_model", data)
        self.assertEqual(data["best_model"], "GBT")
        self.assertIn("metrics", data)
        self.assertEqual(len(data["metrics"]), 3)

    def test_build_feature_vector(self) -> None:
        """Verify exact 36-dimensional feature vector assembly."""
        vec = build_feature_vector(
            start_year=2026,
            runtime_minutes=115,
            is_adult=0,
            genres=["Action", "Sci-Fi"],
            has_director=1,
            director_count=1,
            has_writer=1,
            writer_count=2,
        )
        self.assertEqual(len(vec), 36)
        self.assertEqual(vec[0], 2026.0)
        self.assertEqual(vec[1], 115.0)
        self.assertEqual(vec[2], 0.0)
        self.assertEqual(vec[3], 0.0)  # runtime_missing = 0
        self.assertEqual(vec[4], 1.0)  # has_director = 1
        self.assertEqual(vec[5], 1.0)  # director_count = 1
        self.assertEqual(vec[6], 1.0)  # has_writer = 1
        self.assertEqual(vec[7], 2.0)  # writer_count = 2

        # Check genre flags (Action and Sci-Fi should be 1.0, Unknown should be 0.0)
        action_idx = 8 + GENRE_COLUMNS.index("genre_Action")
        scifi_idx = 8 + GENRE_COLUMNS.index("genre_Sci_Fi")
        unknown_idx = 8 + GENRE_COLUMNS.index("genre_Unknown")

        self.assertEqual(vec[action_idx], 1.0)
        self.assertEqual(vec[scifi_idx], 1.0)
        self.assertEqual(vec[unknown_idx], 0.0)

    def test_build_feature_vector_imputation(self) -> None:
        """Verify that missing runtime triggers median imputation and runtime_missing flag."""
        vec = build_feature_vector(
            start_year=2025,
            runtime_minutes=None,
            is_adult=0,
            genres=[],
            has_director=0,
            director_count=0,
            has_writer=0,
            writer_count=0,
        )
        self.assertEqual(len(vec), 36)
        self.assertEqual(vec[1], TRAINING_MEDIAN_RUNTIME)  # 90.0 min
        self.assertEqual(vec[3], 1.0)  # runtime_missing = 1.0
        # Unknown genre flag should be 1.0
        unknown_idx = 8 + GENRE_COLUMNS.index("genre_Unknown")
        self.assertEqual(vec[unknown_idx], 1.0)

    def test_plotly_theme_layout(self) -> None:
        """Verify dark theme Plotly layout dictionary."""
        layout = get_plotly_layout(height=400)
        self.assertEqual(layout["height"], 400)
        self.assertEqual(layout["paper_bgcolor"], "rgba(0,0,0,0)")
        self.assertEqual(layout["font"]["color"], "#9E9F9F")


if __name__ == "__main__":
    unittest.main()

