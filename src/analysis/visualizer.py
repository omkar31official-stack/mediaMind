"""MediaMind - Visualization generator for Exploratory Data Analysis."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Dict, List, Tuple

import matplotlib

# Headless configuration for server execution
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

logger = logging.getLogger(__name__)

# Configure visualization theme
sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams["font.sans-serif"] = "DejaVu Sans"
plt.rcParams["axes.edgecolor"] = "#cccccc"
plt.rcParams["axes.linewidth"] = 0.8


def plot_movies_per_year(df_year: pd.DataFrame, output_dir: Path) -> Path:
    """Plot movie production volume and rated movie count over time."""
    dest = output_dir / "movies_per_year.png"
    logger.info("Generating %s...", dest.name)

    fig, ax1 = plt.subplots(figsize=(12, 6))

    # Production volume bars
    ax1.bar(
        df_year["startYear"],
        df_year["total_movies"],
        color="#3498db",
        alpha=0.6,
        label="Total Movies Produced",
        width=0.8,
    )
    ax1.plot(
        df_year["startYear"],
        df_year["rated_movies"],
        color="#2c3e50",
        linewidth=2,
        label="Rated Movies (with IMDb votes)",
    )

    ax1.set_xlabel("Release Year", fontsize=11, fontweight="bold")
    ax1.set_ylabel("Number of Feature Films", fontsize=11, fontweight="bold")
    ax1.set_title(
        "Feature Film Production Trends Over Time (1890 – 2025)",
        fontsize=14,
        fontweight="bold",
        pad=15,
    )
    min_yr = max(1900, int(df_year["startYear"].min())) if len(df_year) else 1900
    max_yr = min(2025, int(df_year["startYear"].max())) if len(df_year) else 2025
    if min_yr < max_yr:
        ax1.set_xlim(min_yr, max_yr)
    ax1.legend(loc="upper left", frameon=True)

    try:
        fig.tight_layout()
    except Exception:
        pass
    fig.savefig(dest, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return dest


def plot_top_genres(df_genres: pd.DataFrame, output_dir: Path, top_n: int = 15) -> Path:
    """Plot top N movie genres by frequency."""
    dest = output_dir / "top_genres.png"
    logger.info("Generating %s...", dest.name)

    top_df = df_genres.head(top_n).sort_values("movie_count", ascending=True)

    fig, ax = plt.subplots(figsize=(10, 7))
    bars = ax.barh(
        top_df["genre"],
        top_df["movie_count"] / 1000.0,
        color="#2ecc71",
        alpha=0.85,
        edgecolor="#27ae60",
    )

    ax.set_xlabel("Number of Movies (in Thousands)", fontsize=11, fontweight="bold")
    ax.set_ylabel("Genre", fontsize=11, fontweight="bold")
    ax.set_title(
        f"Top {top_n} Movie Genres by Production Volume",
        fontsize=14,
        fontweight="bold",
        pad=15,
    )

    # Add data labels
    for bar in bars:
        w = bar.get_width()
        label_text = f"{w:.1f}k" if w >= 0.1 else f"{w * 1000:.0f}"
        ax.annotate(
            label_text,
            (w, bar.get_y() + bar.get_height() / 2),
            textcoords="offset points",
            xytext=(4, 0),
            va="center",
            fontsize=9,
            color="#2c3e50",
        )

    max_val = max(top_df["movie_count"] / 1000.0) if len(top_df) > 0 else 1.0
    ax.set_xlim(0, max(max_val * 1.15, 0.01))
    try:
        fig.tight_layout()
    except Exception:
        pass
    fig.savefig(dest, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return dest


def plot_rating_distribution(df_fine: pd.DataFrame, output_dir: Path) -> Path:
    """Plot the distribution of IMDb user ratings."""
    dest = output_dir / "rating_distribution.png"
    logger.info("Generating %s...", dest.name)

    fig, ax = plt.subplots(figsize=(10, 6))

    ax.bar(
        df_fine["rating_0_5"],
        df_fine["count"] / 1000.0,
        width=0.45,
        color="#e74c3c",
        alpha=0.8,
        edgecolor="#c0392b",
    )

    # Calculate weighted mean
    total_count = df_fine["count"].sum()
    weighted_mean = (df_fine["rating_0_5"] * df_fine["count"]).sum() / total_count

    ax.axvline(
        weighted_mean,
        color="#2c3e50",
        linestyle="--",
        linewidth=2,
        label=f"Mean Rating: {weighted_mean:.2f}",
    )

    ax.set_xlabel("IMDb Average Rating", fontsize=11, fontweight="bold")
    ax.set_ylabel("Movie Count (Thousands)", fontsize=11, fontweight="bold")
    ax.set_title(
        "IMDb User Rating Distribution for Feature Films",
        fontsize=14,
        fontweight="bold",
        pad=15,
    )
    ax.set_xlim(1.0, 10.0)
    ax.legend(loc="upper left", frameon=True)

    try:
        fig.tight_layout()
    except Exception:
        pass
    fig.savefig(dest, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return dest


def plot_ratings_by_genre(df_genres: pd.DataFrame, output_dir: Path, min_movies: int = 1000) -> Path:
    """Compare average IMDb rating and standard deviation across genres."""
    dest = output_dir / "ratings_by_genre.png"
    logger.info("Generating %s...", dest.name)

    filtered = df_genres[df_genres["rated_count"] >= min_movies].sort_values(
        "avg_rating", ascending=True
    )
    if filtered.empty:
        filtered = df_genres.sort_values("avg_rating", ascending=True)

    fig, ax = plt.subplots(figsize=(10, 8))
    bars = ax.barh(
        filtered["genre"],
        filtered["avg_rating"],
        xerr=filtered["stddev_rating"] * 0.25 if "stddev_rating" in filtered.columns else None,
        color="#9b59b6",
        alpha=0.85,
        edgecolor="#8e44ad",
        capsize=3,
    )

    ax.set_xlabel("Average IMDb Rating (Scale 1 – 10)", fontsize=11, fontweight="bold")
    ax.set_ylabel("Genre", fontsize=11, fontweight="bold")
    subtitle = f"(Min {min_movies:,} Rated Movies)" if len(filtered) < len(df_genres) else ""
    ax.set_title(
        f"Average IMDb Rating by Genre {subtitle}".strip(),
        fontsize=14,
        fontweight="bold",
        pad=15,
    )
    min_rating = max(1.0, filtered["avg_rating"].min() - 0.5) if not filtered.empty else 1.0
    max_rating = min(10.0, filtered["avg_rating"].max() + 0.8) if not filtered.empty else 10.0
    ax.set_xlim(min_rating, max_rating)

    for bar in bars:
        w = bar.get_width()
        ax.annotate(
            f"{w:.2f}",
            (w, bar.get_y() + bar.get_height() / 2),
            textcoords="offset points",
            xytext=(4, 0),
            va="center",
            fontsize=9,
            fontweight="bold",
            color="#2c3e50",
        )

    try:
        fig.tight_layout()
    except Exception:
        pass
    fig.savefig(dest, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return dest


def plot_votes_distribution(df_votes: pd.DataFrame, output_dir: Path) -> Path:
    """Plot the distribution of movies across vote volume tiers."""
    dest = output_dir / "votes_distribution.png"
    logger.info("Generating %s...", dest.name)

    fig, ax = plt.subplots(figsize=(11, 6))

    bars = ax.bar(
        df_votes["vote_tier"],
        df_votes["movie_count"] / 1000.0,
        color="#f39c12",
        alpha=0.85,
        edgecolor="#d35400",
    )

    ax.set_xlabel("Vote Count Tier", fontsize=11, fontweight="bold")
    ax.set_ylabel("Number of Movies (Thousands)", fontsize=11, fontweight="bold")
    ax.set_title(
        "Audience Engagement Tiers: Distribution of IMDb Vote Counts",
        fontsize=14,
        fontweight="bold",
        pad=15,
    )
    plt.xticks(rotation=20, ha="right")

    for bar in bars:
        h = bar.get_height()
        label_text = f"{h:.1f}k" if h >= 0.1 else f"{h * 1000:.0f}"
        ax.annotate(
            label_text,
            (bar.get_x() + bar.get_width() / 2, h),
            textcoords="offset points",
            xytext=(0, 4),
            ha="center",
            fontsize=9,
            fontweight="bold",
            color="#2c3e50",
        )

    try:
        fig.tight_layout()
    except Exception:
        pass
    fig.savefig(dest, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return dest


def plot_runtime_distribution(
    df_brackets: pd.DataFrame, df_decades: pd.DataFrame, output_dir: Path
) -> Tuple[Path, Path]:
    """Plot runtime brackets and runtime trends over decades."""
    dest_bracket = output_dir / "runtime_distribution.png"
    dest_trends = output_dir / "runtime_trends_by_decade.png"
    logger.info("Generating %s and %s...", dest_bracket.name, dest_trends.name)

    # 1. Runtime Brackets
    fig1, ax1 = plt.subplots(figsize=(10, 6))
    bars = ax1.bar(
        df_brackets["runtime_bracket"],
        df_brackets["movie_count"] / 1000.0,
        color="#1abc9c",
        alpha=0.85,
        edgecolor="#16a085",
    )
    ax1.set_xlabel("Runtime Category", fontsize=11, fontweight="bold")
    ax1.set_ylabel("Movie Count (Thousands)", fontsize=11, fontweight="bold")
    ax1.set_title(
        "Feature Film Runtime Distribution",
        fontsize=14,
        fontweight="bold",
        pad=15,
    )
    plt.xticks(rotation=20, ha="right")

    for bar in bars:
        h = bar.get_height()
        label_text = f"{h:.1f}k" if h >= 0.1 else f"{h * 1000:.0f}"
        ax1.annotate(
            label_text,
            (bar.get_x() + bar.get_width() / 2, h),
            textcoords="offset points",
            xytext=(0, 4),
            ha="center",
            fontsize=9,
            fontweight="bold",
            color="#2c3e50",
        )

    try:
        fig1.tight_layout()
    except Exception:
        pass
    fig1.savefig(dest_bracket, dpi=300, bbox_inches="tight")
    plt.close(fig1)

    # 2. Runtime trends across decades
    fig2, ax2 = plt.subplots(figsize=(10, 6))
    ax2.plot(
        df_decades["decade"],
        df_decades["avg_runtime"],
        marker="o",
        color="#2980b9",
        linewidth=2.5,
        markersize=6,
    )
    ax2.set_xlabel("Decade", fontsize=11, fontweight="bold")
    ax2.set_ylabel("Average Runtime (Minutes)", fontsize=11, fontweight="bold")
    ax2.set_title(
        "Evolution of Feature Film Average Runtime by Decade (1910s – 2020s)",
        fontsize=14,
        fontweight="bold",
        pad=15,
    )
    ax2.set_ylim(60, 120)

    for _, row in df_decades.iterrows():
        ax2.annotate(
            f"{row['avg_runtime']:.1f}m",
            (row["decade"], row["avg_runtime"]),
            textcoords="offset points",
            xytext=(0, 8),
            ha="center",
            fontsize=8.5,
            color="#2c3e50",
            fontweight="bold",
        )

    try:
        fig2.tight_layout()
    except Exception:
        pass
    fig2.savefig(dest_trends, dpi=300, bbox_inches="tight")
    plt.close(fig2)

    return dest_bracket, dest_trends


def generate_all_visualizations(
    df_year: pd.DataFrame,
    df_genres: pd.DataFrame,
    df_fine_rating: pd.DataFrame,
    df_votes: pd.DataFrame,
    df_runtime_brackets: pd.DataFrame,
    df_runtime_decades: pd.DataFrame,
    output_dir: Path,
) -> Dict[str, Path]:
    """Generate all Phase 2 EDA figures and return a dictionary of saved paths."""
    output_dir.mkdir(parents=True, exist_ok=True)
    paths: Dict[str, Path] = {}

    paths["movies_per_year"] = plot_movies_per_year(df_year, output_dir)
    paths["top_genres"] = plot_top_genres(df_genres, output_dir)
    paths["rating_distribution"] = plot_rating_distribution(df_fine_rating, output_dir)
    paths["ratings_by_genre"] = plot_ratings_by_genre(df_genres, output_dir)
    paths["votes_distribution"] = plot_votes_distribution(df_votes, output_dir)
    paths["runtime_distribution"], paths["runtime_trends"] = plot_runtime_distribution(
        df_runtime_brackets, df_runtime_decades, output_dir
    )

    logger.info("All %d EDA visualizations saved successfully.", len(paths))
    return paths
