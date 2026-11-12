"""MediaMind - Feature Engineering and ML Dataset Preparation Module."""

from src.features.dataset_builder import run_feature_engineering
from src.features.preprocessor import build_ml_pipeline, fit_and_transform_pipeline
from src.features.selector import (
    EXCLUDED_LEAKAGE_COLUMNS,
    add_credit_features,
    add_genre_binary_features,
    discover_genres,
    prepare_candidate_features,
)
from src.features.target import (
    DEFAULT_MIN_RATING,
    DEFAULT_MIN_VOTES,
    add_target_label,
    compare_thresholds,
    filter_rated_movies,
)

__all__ = [
    "DEFAULT_MIN_RATING",
    "DEFAULT_MIN_VOTES",
    "EXCLUDED_LEAKAGE_COLUMNS",
    "add_target_label",
    "compare_thresholds",
    "filter_rated_movies",
    "discover_genres",
    "add_genre_binary_features",
    "add_credit_features",
    "prepare_candidate_features",
    "build_ml_pipeline",
    "fit_and_transform_pipeline",
    "run_feature_engineering",
]

