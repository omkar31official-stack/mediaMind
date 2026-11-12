"""MediaMind - Film Analytics Page matching Haulix aesthetic."""

from __future__ import annotations

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from dashboard.components.header import render_header
from dashboard.services.data_service import (
    get_genre_stats,
    get_production_timeline,
    search_movies,
)
from dashboard.styles.theme import (
    ACCENT_BROWN,
    ACCENT_LIME,
    ACCENT_OLIVE,
    CARD_BORDER,
    CARD_SURFACE,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    get_plotly_layout,
)


def render_analytics_page() -> None:
    """Render the comprehensive film industry analytics and visualizations."""
    render_header(
        page_title="Film Industry Analytics",
        page_description="Macro trends, genre dynamics, audience distributions, and runtime evolution across 130 years of cinema.",
        badge_label="MACRO INTELLIGENCE",
    )

    # 1. Row 1: Long-term Production Volume & Genre Volume vs Rating
    col1, col2 = st.columns([1, 1])

    with col1:
        st.markdown(
            f"""
            <div class="mm-card">
                <div class="mm-section-title">
                    <span>Cinema Production Volume by Year</span>
                    <span class="mm-badge-neutral">1910 – 2025</span>
                </div>
            """,
            unsafe_allow_html=True,
        )
        timeline_df = get_production_timeline()
        fig_prod = go.Figure()
        fig_prod.add_trace(
            go.Bar(
                x=timeline_df["startYear"],
                y=timeline_df["total_movies"],
                name="Total Movies",
                marker_color="#262626",
            )
        )
        fig_prod.add_trace(
            go.Scatter(
                x=timeline_df["startYear"],
                y=timeline_df["rated_movies"],
                name="Rated Movies",
                line=dict(color=ACCENT_LIME, width=2),
            )
        )
        layout1 = get_plotly_layout(height=300)
        layout1["xaxis"]["title"] = "Release Year"
        layout1["yaxis"]["title"] = "Number of Films"
        fig_prod.update_layout(layout1)
        st.plotly_chart(fig_prod, use_container_width=True, config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        st.markdown(
            f"""
            <div class="mm-card">
                <div class="mm-section-title">
                    <span>Average IMDb Rating by Genre</span>
                    <span class="mm-badge-olive">Critical Reception</span>
                </div>
            """,
            unsafe_allow_html=True,
        )
        genre_df = get_genre_stats().head(12).sort_values("avg_rating", ascending=True)
        fig_genre = go.Figure(
            go.Bar(
                x=genre_df["avg_rating"],
                y=genre_df["genre"],
                orientation="h",
                marker_color=ACCENT_OLIVE,
                text=genre_df["avg_rating"].apply(lambda r: f"★ {r:.2f}"),
                textposition="outside",
                textfont=dict(color=TEXT_PRIMARY, size=10),
            )
        )
        layout2 = get_plotly_layout(height=300)
        layout2["xaxis"]["title"] = "Mean IMDb Rating (Scale 1–10)"
        layout2["xaxis"]["range"] = [4.5, 7.8]
        layout2["yaxis"]["title"] = ""
        fig_genre.update_layout(layout2)
        st.plotly_chart(fig_genre, use_container_width=True, config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)

    # 2. Row 2: Rating Distribution Bell Curve & Runtime Decade Trends
    col3, col4 = st.columns([1, 1])

    with col3:
        st.markdown(
            f"""
            <div class="mm-card">
                <div class="mm-section-title">
                    <span>IMDb User Rating Distribution</span>
                    <span class="mm-badge-neutral">Bell Curve (351,468 Films)</span>
                </div>
            """,
            unsafe_allow_html=True,
        )
        # Measured binned rating distribution from EDA
        rating_bins = [
            {"bin": "1.0 – 1.9", "count": 1252},
            {"bin": "2.0 – 2.9", "count": 5672},
            {"bin": "3.0 – 3.9", "count": 17232},
            {"bin": "4.0 – 4.9", "count": 40329},
            {"bin": "5.0 – 5.9", "count": 79030},
            {"bin": "6.0 – 6.9", "count": 107255},
            {"bin": "7.0 – 7.9", "count": 70290},
            {"bin": "8.0 – 8.9", "count": 25806},
            {"bin": "9.0 – 10.0", "count": 4602},
        ]
        fig_rating = go.Figure(
            go.Bar(
                x=[b["bin"] for b in rating_bins],
                y=[b["count"] / 1000.0 for b in rating_bins],
                marker_color=ACCENT_LIME,
                text=[f"{b['count']/1000.0:.1f}k" for b in rating_bins],
                textposition="outside",
                textfont=dict(color=TEXT_PRIMARY, size=10),
            )
        )
        layout3 = get_plotly_layout(height=300)
        layout3["xaxis"]["title"] = "Rating Bracket"
        layout3["yaxis"]["title"] = "Films (in Thousands)"
        fig_rating.update_layout(layout3)
        st.plotly_chart(fig_rating, use_container_width=True, config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)

    with col4:
        st.markdown(
            f"""
            <div class="mm-card">
                <div class="mm-section-title">
                    <span>Average Runtime Evolution by Decade</span>
                    <span class="mm-badge-brown">1910s – 2020s</span>
                </div>
            """,
            unsafe_allow_html=True,
        )
        # Measured decade runtimes from EDA
        decade_data = [
            {"decade": "1910s", "mins": 59.3},
            {"decade": "1920s", "mins": 70.9},
            {"decade": "1930s", "mins": 80.3},
            {"decade": "1940s", "mins": 86.4},
            {"decade": "1950s", "mins": 90.5},
            {"decade": "1960s", "mins": 92.8},
            {"decade": "1970s", "mins": 90.4},
            {"decade": "1980s", "mins": 91.6},
            {"decade": "1990s", "mins": 92.2},
            {"decade": "2000s", "mins": 88.9},
            {"decade": "2010s", "mins": 88.1},
            {"decade": "2020s", "mins": 90.7},
        ]
        fig_runtime = go.Figure(
            go.Scatter(
                x=[d["decade"] for d in decade_data],
                y=[d["mins"] for d in decade_data],
                mode="lines+markers+text",
                line=dict(color="#3498DB", width=2.5),
                marker=dict(size=7, color=ACCENT_LIME),
                text=[f"{d['mins']:.1f}m" for d in decade_data],
                textposition="top center",
                textfont=dict(color=TEXT_PRIMARY, size=9),
            )
        )
        layout4 = get_plotly_layout(height=300)
        layout4["xaxis"]["title"] = "Decade"
        layout4["yaxis"]["title"] = "Average Runtime (Minutes)"
        layout4["yaxis"]["range"] = [50, 105]
        fig_runtime.update_layout(layout4)
        st.plotly_chart(fig_runtime, use_container_width=True, config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)

    # 3. Row 3: High-Engagement Scatter Plot (Top 100 Voted Movies)
    st.markdown(
        f"""
        <div class="mm-card">
            <div class="mm-section-title">
                <span>Audience Scale vs Critical Reception</span>
                <span class="mm-badge-lime">Top 100 Most Voted Feature Films</span>
            </div>
            <div style="font-size: 0.8rem; color: {TEXT_SECONDARY}; margin-bottom: 0.75rem;">
                Visualizes the high-engagement frontier. Notice the tight clustering above 8.0 for films with over 1.5 million audience votes.
            </div>
        """,
        unsafe_allow_html=True,
    )
    scatter_df, _ = search_movies(min_votes=500000, limit=100, sort_by="numVotes_desc")
    if not scatter_df.empty:
        fig_scatter = go.Figure(
            go.Scatter(
                x=scatter_df["numVotes"] / 1000000.0,
                y=scatter_df["averageRating"],
                mode="markers+text",
                marker=dict(
                    size=10,
                    color=scatter_df["averageRating"],
                    colorscale="Viridis",
                    showscale=True,
                    line=dict(width=1, color=CARD_BORDER),
                ),
                text=scatter_df["primaryTitle"],
                textposition="top right",
                textfont=dict(color=TEXT_PRIMARY, size=9),
                hoverinfo="text+x+y",
            )
        )
        layout5 = get_plotly_layout(height=420)
        layout5["xaxis"]["title"] = "Audience Votes (Millions)"
        layout5["yaxis"]["title"] = "IMDb Rating (Scale 1–10)"
        layout5["yaxis"]["range"] = [7.5, 9.5]
        fig_scatter.update_layout(layout5)
        st.plotly_chart(fig_scatter, use_container_width=True, config={"displayModeBar": False})
    st.markdown("</div>", unsafe_allow_html=True)

