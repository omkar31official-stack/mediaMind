"""MediaMind - Premium UI Card & Metric Components."""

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
    delay: float = 0.0,
) -> None:
    """Render a premium KPI stat block with ALL-CAPS label, large number, and pill badge."""
    val_class = "mm-stat-value-lime" if is_lime else "mm-stat-value"
    badge_html = (
        f'<span class="mm-badge-lime" style="font-size:0.6rem;">{badge}</span>'
        if badge else ""
    )
    glow_style = (
        "box-shadow: 0 0 24px rgba(206,222,98,0.06), 0 0 1px rgba(206,222,98,0.15);"
        if is_lime else ""
    )
    border_style = (
        "border-color: rgba(206,222,98,0.18);"
        if is_lime else ""
    )
    delay_style = f"animation-delay:{delay:.2f}s;" if delay else ""

    html = f"""
<div class="mm-card mm-kpi-animate" style="{glow_style}{border_style}{delay_style}">
<div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:0.5rem;">
<div class="mm-stat-label">{label}</div>
{badge_html}
</div>
<div class="{val_class}">{value}</div>
<div class="mm-stat-sub">{subtext}</div>
</div>
"""
    render_html(html)


def render_movie_card(movie: Dict[str, Any]) -> None:
    """Render a premium film intelligence card with condensed meta row and color-coded rating."""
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

    genre_list = [g.strip() for g in str(genres).split(",") if g.strip()]
    genre_badges = "".join(
        f'<span class="mm-badge-neutral" style="margin-right:4px;margin-bottom:4px;">{g}</span>'
        for g in genre_list[:3]
    )

    # Rating color-code: ≥8.0 lime, ≥6.5 warm white, else muted
    if rating and str(rating) != "nan":
        r = float(rating)
        if r >= 8.0:
            rating_color = "#CEDE62"
        elif r >= 6.5:
            rating_color = "#EBEBEB"
        else:
            rating_color = "#4A4A4A"
    else:
        rating_color = "#4A4A4A"

    html = f"""
<div class="mm-movie-box">
<div>
<div style="display:flex; justify-content:space-between; align-items:flex-start; gap:0.5rem;">
<div class="mm-movie-title" title="{title}">{title}</div>
<div class="mm-movie-rating" style="color:{rating_color}; white-space:nowrap; flex-shrink:0;">{rating_str}</div>
</div>
<div class="mm-movie-meta">
<span>{year}</span> · <span>{runtime_str}</span> · <span>{votes_str}</span>
</div>
<div style="font-size:0.75rem; color:{TEXT_MUTED}; margin-bottom:0.5rem;">
Dir: <span style="color:{TEXT_SECONDARY};">{directors}</span>
</div>
</div>
<div style="display:flex; flex-wrap:wrap; margin-top:0.4rem;">{genre_badges}</div>
</div>
"""
    render_html(html)


def render_person_card(person: Dict[str, Any]) -> None:
    """Render a clean premium talent card."""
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
        movie_chips = "".join(
            f'<span class="mm-badge-neutral" style="margin-right:4px;margin-bottom:4px;">{m}</span>'
            for m in top_movies[:3]
        )
    else:
        movie_chips = ""

    html = f"""
<div class="mm-card" style="margin-bottom:0.9rem;">
<div style="display:flex; justify-content:space-between; align-items:flex-start;">
<div>
<div style="font-family:'Space Grotesk',sans-serif; font-size:1.05rem; font-weight:700; color:{TEXT_PRIMARY}; letter-spacing:-0.02em;">{name}</div>
<div style="font-size:0.75rem; color:{TEXT_MUTED}; margin-top:0.2rem; display:flex; align-items:center; gap:0.4rem;">
<span class="mm-badge-olive">{category}</span>
<span style="color:#3A3A3A;">·</span>
<span style="color:{TEXT_SECONDARY};">{span}</span>
</div>
</div>
<div style="text-align:right; flex-shrink:0;">
<div style="font-family:'Space Grotesk',sans-serif; font-size:1.1rem; font-weight:700; color:{ACCENT_LIME};">{rating_str}</div>
<div style="font-size:0.68rem; color:{TEXT_MUTED}; margin-top:0.1rem;">{movie_count} films</div>
</div>
</div>
<div style="font-size:0.72rem; color:{TEXT_SECONDARY}; margin-top:0.6rem;">{votes_str}</div>
<div style="display:flex; flex-wrap:wrap; margin-top:0.6rem;">{movie_chips}</div>
</div>
"""
    render_html(html)
