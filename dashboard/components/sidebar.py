"""MediaMind - Left Sidebar Navigation Component matching Haulix aesthetic."""

from __future__ import annotations

import streamlit as st
from dashboard.styles.theme import (
    ACCENT_LIME,
    ACCENT_OLIVE,
    CARD_BORDER,
    CARD_SURFACE,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
)

NAV_PAGES = [
    "Overview",
    "Explore Movies",
    "People & Cast",
    "Actors & Actresses",
    "Directors & Writers",
    "Film Analytics",
    "Success Predictor",
    "Model Performance",
    "About MediaMind",
]


def render_sidebar() -> str:
    """Render the persistent sidebar navigation and return the selected page name."""
    with st.sidebar:
        # Brand Block
        st.markdown(
            """
            <div class="mm-brand-block">
                <div class="mm-brand-logo">M</div>
                <div class="mm-brand-text">
                    <span class="mm-brand-name">MediaMind</span>
                    <span class="mm-brand-desc">Film Intelligence</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            f"""<div style="font-size: 0.68rem; font-weight: 700; color: {TEXT_MUTED}; text-transform: uppercase; letter-spacing: 0.1em; margin-bottom: 0.5rem; padding-left: 0.25rem;">PLATFORM NAVIGATION</div>""",
            unsafe_allow_html=True,
        )

        # Navigation menu
        selected_page = st.radio(
            label="Navigation",
            options=NAV_PAGES,
            index=0,
            key="mm_nav_page",
            label_visibility="collapsed",
        )

        st.markdown("<div style='height: 2rem;'></div>", unsafe_allow_html=True)

        # System Status Card
        st.markdown(
            f"""
            <div class="mm-card-compact" style="background-color: #121212; border-color: {CARD_BORDER};">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.4rem;">
                    <span style="font-size: 0.72rem; font-weight: 600; color: {TEXT_MUTED}; text-transform: uppercase; letter-spacing: 0.05em;">ENGINE STATUS</span>
                    <span class="mm-badge-lime" style="font-size: 0.65rem; padding: 1px 5px;">LIVE</span>
                </div>
                <div style="font-size: 0.8rem; font-weight: 600; color: {TEXT_PRIMARY}; margin-bottom: 0.2rem;">Apache Spark 4.0.5</div>
                <div style="font-size: 0.72rem; color: {TEXT_SECONDARY}; margin-bottom: 0.4rem;">Catalog: 760,332 feature films</div>
                <div style="height: 1px; background-color: {CARD_BORDER}; margin: 0.4rem 0;"></div>
                <div style="display: flex; justify-content: space-between; font-size: 0.7rem; color: {TEXT_MUTED};">
                    <span>Champion Model</span>
                    <span style="color: {ACCENT_LIME}; font-weight: 600;">GBT Classifier</span>
                </div>
                <div style="display: flex; justify-content: space-between; font-size: 0.7rem; color: {TEXT_MUTED}; margin-top: 0.2rem;">
                    <span>PR-AUC / ROC-AUC</span>
                    <span style="color: {TEXT_PRIMARY};">0.1068 / 0.8901</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            f"""<div style="font-size: 0.68rem; color: {TEXT_MUTED}; text-align: center; margin-top: 1rem;">MediaMind v2.4 • Media Storage</div>""",
            unsafe_allow_html=True,
        )

    return selected_page

