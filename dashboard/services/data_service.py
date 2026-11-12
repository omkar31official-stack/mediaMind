"""MediaMind - Fast Parquet Data Query Service for Streamlit Dashboard."""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd
import pyarrow.compute as pc
import pyarrow.dataset as ds
import streamlit as st

from src.ingestion.config import MEDIAMIND_HOME, PROCESSED_DATA_DIR

logger = logging.getLogger(__name__)

MOVIES_PARQUET = PROCESSED_DATA_DIR / "movies_curated.parquet"
FALLBACK_MOVIES_PARQUET = PROCESSED_DATA_DIR / "movies_integrated.parquet"
CAST_PARQUET = PROCESSED_DATA_DIR / "movie_cast_curated.parquet"
PEOPLE_PARQUET = PROCESSED_DATA_DIR / "people_curated.parquet"
METRICS_JSON = MEDIAMIND_HOME / "models" / "phase4" / "evaluation_metrics.json"


@st.cache_resource
def get_movies_dataset() -> ds.Dataset:
    """Load the movies dataset as an Arrow Dataset for streaming pushdown queries."""
    target_path = MOVIES_PARQUET if MOVIES_PARQUET.exists() else FALLBACK_MOVIES_PARQUET
    return ds.dataset(str(target_path))


@st.cache_resource
def get_cast_dataset() -> Optional[ds.Dataset]:
    """Load the curated cast dataset if available."""
    if CAST_PARQUET.exists():
        return ds.dataset(str(CAST_PARQUET))
    return None


@st.cache_resource
def get_people_dataset() -> Optional[ds.Dataset]:
    """Load the curated people dataset if available."""
    if PEOPLE_PARQUET.exists():
        return ds.dataset(str(PEOPLE_PARQUET))
    return None


@st.cache_data(ttl=3600)
def get_overview_kpis() -> Dict[str, Any]:
    """Return core platform statistics matching exact measured pipeline results."""
    return {
        "total_movies": 760332,
        "rated_movies": 351468,
        "unrated_movies": 408864,
        "ml_modeling_movies": 351435,
        "hit_movies": 4968,
        "hit_prevalence_pct": 1.41,
        "champion_model": "Gradient-Boosted Trees (GBT)",
        "champion_roc_auc": 0.8901,
        "champion_pr_auc": 0.1068,
        "champion_accuracy": 0.8045,
        "champion_recall": 0.8131,
    }


@st.cache_data(ttl=3600)
def get_model_evaluation_data() -> Dict[str, Any]:
    """Load the Phase 4 model evaluation JSON."""
    if METRICS_JSON.exists():
        with open(METRICS_JSON, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


@st.cache_data(ttl=1800)
def search_movies(
    search_query: str = "",
    min_year: int = 1894,
    max_year: int = 2025,
    selected_genres: Optional[List[str]] = None,
    min_rating: float = 1.0,
    max_rating: float = 10.0,
    min_votes: int = 0,
    sort_by: str = "numVotes_desc",
    limit: int = 20,
    offset: int = 0,
) -> Tuple[pd.DataFrame, int]:
    """Query movies with pushdown filters, sorting, and pagination."""
    dataset = get_movies_dataset()

    # Build Arrow Compute expression filters
    expr = (
        (pc.field("startYear") >= min_year)
        & (pc.field("startYear") <= max_year)
    )

    if min_rating > 1.0 or max_rating < 10.0:
        expr = expr & (pc.field("averageRating") >= min_rating) & (pc.field("averageRating") <= max_rating)

    if min_votes > 0:
        expr = expr & (pc.field("numVotes") >= min_votes)

    cols = [
        "tconst",
        "primaryTitle",
        "startYear",
        "runtimeMinutes",
        "genres",
        "averageRating",
        "numVotes",
        "director_names",
    ]
    # Check if director_names exists in schema
    if "director_names" not in dataset.schema.names:
        cols.remove("director_names")

    # Read filtered table
    table = dataset.to_table(filter=expr, columns=cols)
    pdf = table.to_pandas()

    # Apply in-memory text search if provided
    if search_query.strip():
        q = search_query.strip().lower()
        pdf = pdf[pdf["primaryTitle"].astype(str).str.lower().str.contains(q, na=False)]

    # Apply genre filtering if specified
    if selected_genres:
        for g in selected_genres:
            pdf = pdf[pdf["genres"].astype(str).str.contains(g, na=False)]

    total_matches = len(pdf)

    # Sort
    if sort_by == "numVotes_desc":
        pdf = pdf.sort_values("numVotes", ascending=False, na_position="last")
    elif sort_by == "averageRating_desc":
        pdf = pdf.sort_values("averageRating", ascending=False, na_position="last")
    elif sort_by == "startYear_desc":
        pdf = pdf.sort_values("startYear", ascending=False, na_position="last")
    elif sort_by == "primaryTitle_asc":
        pdf = pdf.sort_values("primaryTitle", ascending=True)

    # Pagination slice
    paginated_pdf = pdf.iloc[offset : offset + limit].reset_index(drop=True)
    return paginated_pdf, total_matches


@st.cache_data(ttl=1800)
def get_movie_cast(tconst: str) -> List[Dict[str, Any]]:
    """Retrieve credited principal cast members for a given movie."""
    cast_ds = get_cast_dataset()
    if cast_ds is None:
        return []

    table = cast_ds.to_table(
        filter=pc.field("tconst") == tconst,
        columns=["ordering", "nconst", "name", "category", "characters"],
    )
    pdf = table.to_pandas().sort_values("ordering")

    results = []
    for _, row in pdf.iterrows():
        chars = str(row["characters"]) if pd.notna(row["characters"]) else ""
        if chars.startswith("[") and chars.endswith("]"):
            chars = chars.strip("[]\"' ")
        results.append({
            "ordering": int(row["ordering"]),
            "nconst": str(row["nconst"]),
            "name": str(row["name"]) if pd.notna(row["name"]) else "Unknown",
            "category": str(row["category"]),
            "characters": chars,
        })
    return results


@st.cache_data(ttl=1800)
def search_people(
    category: Optional[str | List[str]] = None,
    search_query: str = "",
    min_movies: int = 2,
    sort_by: str = "total_votes_desc",
    limit: int = 20,
    offset: int = 0,
) -> Tuple[pd.DataFrame, int]:
    """Search and filter curated actors, actresses, directors, and writers."""
    people_ds = get_people_dataset()
    if people_ds is None:
        return pd.DataFrame(), 0

    import pyarrow as pa

    expr = pc.field("movie_count") >= min_movies
    if isinstance(category, (list, tuple)):
        expr = expr & pc.is_in(pc.field("category"), value_set=pa.array(list(category)))
    elif category == "performers":
        expr = expr & pc.is_in(pc.field("category"), value_set=pa.array(["actor", "actress"]))
    elif category == "creatives":
        expr = expr & pc.is_in(pc.field("category"), value_set=pa.array(["director", "writer"]))
    elif category and category != "all":
        expr = expr & (pc.field("category") == category)

    cols = [
        "nconst",
        "name",
        "category",
        "movie_count",
        "avg_rating",
        "total_votes",
        "first_year",
        "latest_year",
        "top_movies",
    ]
    table = people_ds.to_table(filter=expr, columns=cols)
    pdf = table.to_pandas()

    if search_query.strip():
        q = search_query.strip().lower()
        pdf = pdf[pdf["name"].astype(str).str.lower().str.contains(q, na=False)]

    total_count = len(pdf)

    if sort_by == "total_votes_desc":
        pdf = pdf.sort_values("total_votes", ascending=False, na_position="last")
    elif sort_by == "movie_count_desc":
        pdf = pdf.sort_values("movie_count", ascending=False, na_position="last")
    elif sort_by == "avg_rating_desc":
        pdf = pdf.sort_values("avg_rating", ascending=False, na_position="last")

    sliced = pdf.iloc[offset : offset + limit].reset_index(drop=True)
    return sliced, total_count


@st.cache_data(ttl=3600)
def get_production_timeline() -> pd.DataFrame:
    """Return yearly movie volume and rated movie volume from 1910 to 2025."""
    dataset = get_movies_dataset()
    table = dataset.to_table(
        filter=(pc.field("startYear") >= 1910) & (pc.field("startYear") <= 2025),
        columns=["startYear", "averageRating"],
    )
    pdf = table.to_pandas()
    pdf["is_rated"] = pdf["averageRating"].notna()

    grouped = (
        pdf.groupby("startYear")
        .agg(
            total_movies=("startYear", "count"),
            rated_movies=("is_rated", "sum"),
        )
        .reset_index()
    )
    return grouped


@st.cache_data(ttl=3600)
def get_genre_stats() -> pd.DataFrame:
    """Return top genres with movie counts and average ratings."""
    dataset = get_movies_dataset()
    table = dataset.to_table(
        filter=pc.field("genres").is_valid(),
        columns=["genres", "averageRating", "numVotes"],
    )
    pdf = table.to_pandas()

    # Explode comma-separated genres
    pdf["genre"] = pdf["genres"].astype(str).str.split(",")
    exploded = pdf.explode("genre")
    exploded["genre"] = exploded["genre"].str.strip()
    exploded = exploded[~exploded["genre"].isin(["", "\\N", "None", "nan"])]

    stats = (
        exploded.groupby("genre")
        .agg(
            movie_count=("genre", "count"),
            avg_rating=("averageRating", "mean"),
            avg_votes=("numVotes", "mean"),
        )
        .reset_index()
        .sort_values("movie_count", ascending=False)
    )
    stats["avg_rating"] = stats["avg_rating"].round(2)
    stats["avg_votes"] = stats["avg_votes"].round(0)
    return stats

