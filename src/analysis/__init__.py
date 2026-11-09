"""MediaMind Analysis & EDA Package."""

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
from src.analysis.reporter import generate_eda_markdown
from src.analysis.run_eda import run_eda
from src.analysis.visualizer import generate_all_visualizations

__all__ = [
    "inspect_dataset",
    "get_numerical_summary",
    "analyze_movies_by_year",
    "analyze_genres",
    "analyze_rating_distribution",
    "analyze_vote_distribution",
    "analyze_runtime_distribution",
    "get_top_rated_movies",
    "generate_all_visualizations",
    "generate_eda_markdown",
    "run_eda",
]

