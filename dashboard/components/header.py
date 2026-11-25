"""MediaMind - Top Header Component matching Haulix aesthetic."""

from __future__ import annotations

import streamlit as st
from dashboard.components.html_utils import render_html
from dashboard.styles.theme import ACCENT_LIME, CARD_BORDER, TEXT_MUTED, TEXT_PRIMARY, TEXT_SECONDARY
from dashboard.styles.animations import render_page_transition


def render_header(
    page_title: str,
    page_description: str,
    badge_label: str = "PRODUCTION READY",
    show_status_chips: bool = True,
) -> None:
    """Render animated top header bar with page transition, shimmer title and status badges."""
    # ── Page transition animation (fires on every page change) ───────────────
    render_page_transition(page_title)

    # ── Gradient accent line ─────────────────────────────────────────────────
    render_html('<div class="mm-accent-line"></div>')

    col1, col2 = st.columns([3, 2])

    with col1:
        render_html(f"""
<div style="margin-bottom:1.25rem; animation: mm-slide-left 0.6s cubic-bezier(0.22,1,0.36,1) both;">
<div style="display:flex; align-items:center; gap:0.6rem; margin-bottom:0.2rem;">
<h1 class="mm-header-title mm-header-shimmer">{page_title}</h1>
<span class="mm-badge-lime" style="animation-delay:0.3s;">{badge_label}</span>
</div>
<div class="mm-header-subtitle" style="animation: mm-fade-in 0.6s ease 0.2s both;">{page_description}</div>
</div>
""")

    with col2:
        if show_status_chips:
            render_html(f"""
<div style="display:flex; justify-content:flex-end; align-items:center; gap:0.5rem; margin-top:0.5rem; animation: mm-slide-right 0.6s cubic-bezier(0.22,1,0.36,1) 0.1s both;">
<span class="mm-badge-neutral" style="animation-delay:0.15s;">⚡ Spark 4.0.5</span>
<span class="mm-badge-olive" style="animation-delay:0.22s;"><span class="mm-live-dot"></span>Storage Live</span>
<span class="mm-badge-lime" style="animation-delay:0.29s;">★ GBT Champion</span>
</div>
""")
