"""MediaMind - UI Card & Metric Components matching Haulix aesthetic."""

from __future__ import annotations

from typing import Any, Dict, List, Optional
import streamlit as st
from dashboard.components.html_utils import render_html
from dashboard.styles.theme import (
    ACCENT_LIME,
    ACCENT_OLIVE,
    CARD_BORDER,
    CARD_SURFACE,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
)


def render_kpi_card(
    label: str,
    value: str | int | float,
    subtext: str = "",
    is_lime: bool = False,
    badge: Optional[str] = None,
) -> None:
    """Render a clean rectangular KPI block with tabular figures."""
    val_class = "mm-stat-value-lime" if is_lime else "mm-stat-value"
    badge_html = f"""<span class="mm-badge-lime" style="float: right;">{badge}</span>""" if badge else ""

    html = f"""
    <div class="mm-card">
        <div style="display: flex; justify-content: space-between; align-items: flex-start;">
            <div class="mm-stat-label">{label}</div>
            {badge_html}
        </div>
        <div class="{val_class}">{value}</div>
        <div class="mm-stat-sub">{subtext}</div>
    </div>
    """
    render_html(html)


def render_movie_card(movie: Dict[str, Any]) -> None:
    """Render a structured movie intelligence card."""
    title = movie.get("primaryTitle", "Untitled")
    year = movie.get("startYear", "—")
    runtime = movie.get("runtimeMinutes", None)
    runtime_str = f"{runtime} min" if runtime and str(runtime) != "nan" else "Runtime N/A"
    genres = movie.get("genres", "Uncategorized")
    if str(genres) == "nan" or not genres:
        genres = "Uncategorized"
    rating = movie.get("averageRating", None)
    rating_str = f"★ {rating:.1f}" if rating and str(rating) != "nan" else "Unrated"
    votes = movie.get("numVotes", 0)
    votes_str = f"{int(votes):,} votes" if votes and str(votes) != "nan" and int(votes) > 0 else "No votes"
    directors = movie.get("director_names", "Unknown")
    if str(directors) == "nan" or not directors:
        directors = "Unknown Director"

    # Truncate genres if too long
    genre_list = [g.strip() for g in str(genres).split(",") if g.strip()]
    genre_badges = "".join(f"""<span class="mm-badge-neutral" style="margin-right: 4px; margin-bottom: 4px;">{g}</span>""" for g in genre_list[:3])

    html = f"""
    <div class="mm-movie-box">
        <div>
            <div style="display: flex; justify-content: space-between; align-items: flex-start; gap: 0.5rem;">
                <div class="mm-movie-title" title="{title}">{title}</div>
                <div class="mm-movie-rating">{rating_str}</div>
            </div>
            <div class="mm-movie-meta">
                <span>{year}</span> • <span>{runtime_str}</span> • <span>{votes_str}</span>
            </div>
            <div style="font-size: 0.78rem; color: {TEXT_MUTED}; margin-bottom: 0.6rem;">
                Dir: <span style="color: {TEXT_SECONDARY};">{directors}</span>
            </div>
        </div>
        <div style="display: flex; flex-wrap: wrap; margin-top: 0.4rem;">
            {genre_badges}
        </div>
    </div>
    """
    render_html(html)


def render_person_card(person: Dict[str, Any]) -> None:
    """Render a structured talent card for actors, actresses, and directors."""
    name = person.get("name", "Unknown")
    category = str(person.get("category", "Professional")).title()
    movie_count = person.get("movie_count", 0)
    avg_rating = person.get("avg_rating", None)
    rating_str = f"★ {avg_rating:.1f}" if avg_rating and str(avg_rating) != "nan" else "—"
    total_votes = person.get("total_votes", 0)
    votes_str = f"{int(total_votes):,} audience votes" if total_votes and str(total_votes) != "nan" else "0 votes"
    first_year = person.get("first_year", "")
    latest_year = person.get("latest_year", "")
    span = f"{first_year} – {latest_year}" if first_year and latest_year else "Career span N/A"

    top_movies = person.get("top_movies", [])
    if isinstance(top_movies, list) and top_movies:
        movie_chips = "".join(f"""<span class="mm-badge-neutral" style="margin-right: 4px; margin-bottom: 4px;">{m}</span>""" for m in top_movies[:3])
    else:
        movie_chips = ""

    html = f"""
    <div class="mm-card" style="margin-bottom: 0.9rem;">
        <div style="display: flex; justify-content: space-between; align-items: flex-start;">
            <div>
                <div style="font-size: 1.1rem; font-weight: 700; color: {TEXT_PRIMARY};">{name}</div>
                <div style="font-size: 0.78rem; color: {TEXT_MUTED}; margin-top: 0.1rem;">
                    <span class="mm-badge-olive">{category}</span> • <span>{span}</span>
                </div>
            </div>
            <div style="text-align: right;">
                <div style="font-size: 1.1rem; font-weight: 700; color: {ACCENT_LIME};">{rating_str}</div>
                <div style="font-size: 0.72rem; color: {TEXT_MUTED};">{movie_count} feature films</div>
            </div>
        </div>
        <div style="font-size: 0.75rem; color: {TEXT_SECONDARY}; margin-top: 0.6rem;">
            {votes_str}
        </div>
        <div style="display: flex; flex-wrap: wrap; margin-top: 0.6rem;">
            {movie_chips}
        </div>
    </div>
    """
    render_html(html)

