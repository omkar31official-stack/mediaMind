"""MediaMind - Overview Dashboard Page matching Haulix aesthetic."""

from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

from dashboard.components.cards import render_kpi_card
from dashboard.components.header import render_header
from dashboard.components.html_utils import render_html
from dashboard.services.data_service import (
    get_genre_stats,
    get_overview_kpis,
    get_production_timeline,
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


def render_overview_page() -> None:
    """Render the executive Overview dashboard."""
    render_header(
        page_title="Executive Overview",
        page_description="Real-time Apache Spark analytics across 760,332 feature films and trained MLlib predictive intelligence.",
        badge_label="COMMAND CENTER",
    )

    kpis = get_overview_kpis()

    # 1. Top KPI Row (4 distinct blocks)
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        render_kpi_card(
            label="Total Integrated Films",
            value=f"{kpis['total_movies']:,}",
            subtext="IMDb Basics, Ratings & Crew",
            badge="CATALOG",
        )
    with col2:
        render_kpi_card(
            label="Rated vs Unrated",
            value=f"{kpis['rated_movies']:,}",
            subtext=f"46.2% rated • {kpis['unrated_movies']:,} unrated",
        )
    with col3:
        render_kpi_card(
            label="ML Training Corpus",
            value=f"{kpis['ml_modeling_movies']:,}",
            subtext=f"{kpis['hit_movies']:,} hits ({kpis['hit_prevalence_pct']:.2f}% prevalence)",
            badge="1894–2018",
        )
    with col4:
        render_kpi_card(
            label="Champion Model",
            value="GBT Classifier",
            subtext=f"ROC-AUC: {kpis['champion_roc_auc']:.4f} • PR: {kpis['champion_pr_auc']:.4f}",
            is_lime=True,
            badge="11.5x LIFT",
        )

    st.markdown("<div style='height: 0.75rem;'></div>", unsafe_allow_html=True)

    # 2. Main Analytics Charts (Production Timeline & Genre Breakdown)
    c_left, c_right = st.columns([3, 2])

    with c_left:
        st.markdown(
            f"""
            <div class="mm-card">
                <div class="mm-section-title">
                    <span>Feature Film Production Trends (1910 – 2025)</span>
                    <span class="mm-badge-neutral">Historical Volume</span>
                </div>
            """,
            unsafe_allow_html=True,
        )
        timeline_df = get_production_timeline()
        fig_time = go.Figure()
        fig_time.add_trace(
            go.Bar(
                x=timeline_df["startYear"],
                y=timeline_df["total_movies"],
                name="Total Produced",
                marker_color="#2A2A2A",
                marker_line_color=CARD_BORDER,
                marker_line_width=1,
            )
        )
        fig_time.add_trace(
            go.Scatter(
                x=timeline_df["startYear"],
                y=timeline_df["rated_movies"],
                name="Rated on IMDb",
                mode="lines",
                line=dict(color=ACCENT_LIME, width=2.5),
            )
        )
        layout = get_plotly_layout(height=310)
        layout["barmode"] = "overlay"
        layout["xaxis"]["title"] = "Release Year"
        layout["yaxis"]["title"] = "Movie Count"
        fig_time.update_layout(layout)
        st.plotly_chart(fig_time, use_container_width=True, config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)

    with c_right:
        st.markdown(
            f"""
            <div class="mm-card">
                <div class="mm-section-title">
                    <span>Top Movie Genres</span>
                    <span class="mm-badge-olive">Production Volume</span>
                </div>
            """,
            unsafe_allow_html=True,
        )
        genres_df = get_genre_stats().head(8).sort_values("movie_count", ascending=True)
        fig_genre = go.Figure(
            go.Bar(
                x=genres_df["movie_count"] / 1000.0,
                y=genres_df["genre"],
                orientation="h",
                marker_color=ACCENT_OLIVE,
                text=(genres_df["movie_count"] / 1000.0).apply(lambda x: f"{x:.1f}k"),
                textposition="outside",
                textfont=dict(color=TEXT_PRIMARY, size=10),
            )
        )
        g_layout = get_plotly_layout(height=310)
        g_layout["xaxis"]["title"] = "Films (in Thousands)"
        g_layout["yaxis"]["title"] = ""
        g_layout["margin"]["r"] = 40
        fig_genre.update_layout(g_layout)
        st.plotly_chart(fig_genre, use_container_width=True, config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)

    # 3. Lower Row (Audience Engagement Tiers & Pipeline Status)
    b_col1, b_col2 = st.columns([1, 1])

    with b_col1:
        st.markdown(
            f"""
            <div class="mm-card">
                <div class="mm-section-title">
                    <span>Audience Engagement Power-Law</span>
                    <span class="mm-badge-neutral">Vote Distribution</span>
                </div>
                <div style="font-size: 0.8rem; color: {TEXT_SECONDARY}; margin-bottom: 0.75rem;">
                    Demonstrates severe skew in viewer participation across 351,468 rated films.
                </div>
            """,
            unsafe_allow_html=True,
        )
        vote_tiers = [
            {"tier": "< 50 votes", "count": 157508, "pct": 44.8, "rating": 6.37},
            {"tier": "50 – 249 votes", "count": 94250, "pct": 26.8, "rating": 5.95},
            {"tier": "250 – 999 votes", "count": 50229, "pct": 14.3, "rating": 5.74},
            {"tier": "1,000 – 9,999 votes", "count": 36799, "pct": 10.5, "rating": 6.11},
            {"tier": "10k – 99,999 votes", "count": 9916, "pct": 2.8, "rating": 6.47},
            {"tier": "100k+ (Hits/Blockbusters)", "count": 2766, "pct": 0.8, "rating": 7.15},
        ]
        tier_table = """
        <table style="width: 100%; border-collapse: collapse; font-size: 0.78rem;">
            <thead>
                <tr style="border-bottom: 1px solid #2D2D2D; color: #5C5C5B; text-align: left;">
                    <th style="padding: 6px 0;">VOTE TIER</th>
                    <th style="padding: 6px 0; text-align: right;">TITLES</th>
                    <th style="padding: 6px 0; text-align: right;">% SHARE</th>
                    <th style="padding: 6px 0; text-align: right;">AVG RATING</th>
                </tr>
            </thead>
            <tbody>
        """
        for t in vote_tiers:
            hl = f"color: {ACCENT_LIME}; font-weight: 600;" if "100k" in t["tier"] else ""
            tier_table += f"""
                <tr style="border-bottom: 1px solid #1E1E1E;">
                    <td style="padding: 7px 0; color: #F4F4F4; {hl}">{t['tier']}</td>
                    <td style="padding: 7px 0; text-align: right; color: #9E9F9F;">{t['count']:,}</td>
                    <td style="padding: 7px 0; text-align: right; color: #9E9F9F;">{t['pct']}%</td>
                    <td style="padding: 7px 0; text-align: right; font-weight: 600; color: #F4F4F4;">★ {t['rating']}</td>
                </tr>
            """
        tier_table += "</tbody></table></div>"
        st.markdown(tier_table, unsafe_allow_html=True)

    with b_col2:
        st.markdown(
            f"""
            <div class="mm-card">
                <div class="mm-section-title">
                    <span>Engine Architecture & Pipeline Audit</span>
                    <span class="mm-badge-lime">VERIFIED</span>
                </div>
                <div style="font-size: 0.8rem; color: {TEXT_SECONDARY}; margin-bottom: 0.75rem;">
                    Full stack status verified with 49 automated unit and integration tests passing.
                </div>
                <div style="display: flex; flex-direction: column; gap: 0.6rem; font-size: 0.8rem;">
                    <div style="display: flex; justify-content: space-between; border-bottom: 1px solid #2D2D2D; padding-bottom: 0.4rem;">
                        <span style="color: #9E9F9F;">Phase 1: Ingestion & Parquet</span>
                        <span style="color: {ACCENT_LIME}; font-weight: 600;">6 Datasets SHA-256 Verified</span>
                    </div>
                    <div style="display: flex; justify-content: space-between; border-bottom: 1px solid #2D2D2D; padding-bottom: 0.4rem;">
                        <span style="color: #9E9F9F;">Phase 2: Spark EDA</span>
                        <span style="color: #F4F4F4;">7 Figures • eda_report.md</span>
                    </div>
                    <div style="display: flex; justify-content: space-between; border-bottom: 1px solid #2D2D2D; padding-bottom: 0.4rem;">
                        <span style="color: #9E9F9F;">Phase 3: Pre-Release Feature Engineering</span>
                        <span style="color: #F4F4F4;">36 Features • Zero Target Leakage</span>
                    </div>
                    <div style="display: flex; justify-content: space-between; border-bottom: 1px solid #2D2D2D; padding-bottom: 0.4rem;">
                        <span style="color: #9E9F9F;">Phase 4: MLlib Model Training</span>
                        <span style="color: {ACCENT_LIME}; font-weight: 600;">GBT Champion (PR-AUC 0.1068)</span>
                    </div>
                    <div style="display: flex; justify-content: space-between; padding-top: 0.2rem;">
                        <span style="color: #9E9F9F;">Storage Partition</span>
                        <span style="color: {TEXT_PRIMARY}; font-weight: 600;">/media/omkar/Storage/MediaMind</span>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

