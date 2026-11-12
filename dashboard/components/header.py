"""MediaMind - Top Header Component matching Haulix aesthetic."""

from __future__ import annotations

import streamlit as st
from dashboard.styles.theme import ACCENT_LIME, CARD_BORDER, TEXT_MUTED, TEXT_PRIMARY, TEXT_SECONDARY


def render_header(
    page_title: str,
    page_description: str,
    badge_label: str = "PRODUCTION READY",
    show_status_chips: bool = True,
) -> None:
    """Render top header bar with page title, description, and status badges."""
    col1, col2 = st.columns([3, 2])

    with col1:
        st.markdown(
            f"""
            <div style="margin-bottom: 1.25rem;">
                <div style="display: flex; align-items: center; gap: 0.6rem; margin-bottom: 0.2rem;">
                    <h1 class="mm-header-title">{page_title}</h1>
                    <span class="mm-badge-lime">{badge_label}</span>
                </div>
                <div class="mm-header-subtitle">{page_description}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col2:
        if show_status_chips:
            st.markdown(
                f"""
                <div style="display: flex; justify-content: flex-end; align-items: center; gap: 0.5rem; margin-top: 0.5rem;">
                    <span class="mm-badge-neutral">⚡ Spark 4.0.5</span>
                    <span class="mm-badge-olive">● Storage 10.7 GB Free</span>
                    <span class="mm-badge-lime">★ GBT Champion</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

