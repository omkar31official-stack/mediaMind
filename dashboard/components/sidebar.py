"""MediaMind - Left Sidebar Navigation Component matching Haulix aesthetic."""

from __future__ import annotations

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

# Icons for each nav item
NAV_ICONS = {
    "Overview": "◉",
    "Explore Movies": "▶",
    "People & Cast": "◈",
    "Actors & Actresses": "◆",
    "Directors & Writers": "◇",
    "Film Analytics": "◎",
    "Success Predictor": "◑",
    "Model Performance": "◐",
    "About MediaMind": "◌",
}


def render_sidebar() -> str:
    """Render the persistent animated sidebar navigation and return the selected page name."""
    with st.sidebar:
        # ── Animated Brand Block ───────────────────────────────────────
        render_html("""
<div class="mm-brand-block" style="animation: mm-slide-left 0.5s cubic-bezier(0.22,1,0.36,1) both;">
<div class="mm-brand-logo" style="
background: linear-gradient(135deg, #CEDE62 0%, #8A852B 100%);
font-family: 'Space Grotesk', sans-serif;
font-size: 1.3rem;
letter-spacing: -0.04em;
cursor: default;
">M</div>
<div class="mm-brand-text">
<span class="mm-brand-name" style="font-family:'Space Grotesk',sans-serif; letter-spacing:-0.03em;">MediaMind</span>
<span class="mm-brand-desc">Film Intelligence</span>
</div>
</div>
""")

        # ── Nav Label ─────────────────────────────────────────────────
        render_html(f"""
<div style="
font-size:0.65rem;
font-weight:700;
color:{TEXT_MUTED};
text-transform:uppercase;
letter-spacing:0.12em;
margin-bottom:0.5rem;
padding-left:0.25rem;
animation: mm-fade-in 0.6s ease 0.1s both;
">Platform Navigation</div>
""")

        # ── Navigation Radio ──────────────────────────────────────────
        selected_page = st.radio(
            label="Navigation",
            options=NAV_PAGES,
            index=0,
            key="mm_nav_page",
            label_visibility="collapsed",
        )

        render_html("<div style='height:1.5rem;'></div>")

        # ── Animated Engine Status Card ───────────────────────────────
        render_html(f"""
<div style="
background: linear-gradient(135deg, #0E0E0E 0%, #141414 100%);
border: 1px solid {CARD_BORDER};
border-radius: 8px;
padding: 0.9rem;
margin-bottom: 0.6rem;
animation: mm-fade-up 0.6s ease 0.25s both;
transition: border-color 0.3s ease, box-shadow 0.3s ease;
">
<div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.5rem;">
<span style="font-size:0.68rem; font-weight:700; color:{TEXT_MUTED}; text-transform:uppercase; letter-spacing:0.08em;">Engine Status</span>
<span style="display:inline-flex; align-items:center; gap:4px; background:rgba(206,222,98,0.1); border:1px solid rgba(206,222,98,0.3); border-radius:4px; padding:1px 6px; font-size:0.62rem; font-weight:700; color:#CEDE62; letter-spacing:0.05em;">
<span class="mm-live-dot" style="width:5px;height:5px;"></span>LIVE
</span>
</div>
<div style="font-size:0.82rem; font-weight:700; color:{TEXT_PRIMARY}; margin-bottom:0.15rem; font-family:'Space Grotesk',sans-serif;">Apache Spark 4.0.5</div>
<div style="font-size:0.7rem; color:{TEXT_SECONDARY}; margin-bottom:0.5rem;">760,332 feature films indexed</div>
<div style="height:1px; background:linear-gradient(90deg,transparent,{CARD_BORDER},transparent); margin:0.4rem 0;"></div>
<div style="display:flex; justify-content:space-between; font-size:0.68rem; color:{TEXT_MUTED}; margin-bottom:0.2rem;">
<span>Champion Model</span>
<span style="color:{ACCENT_LIME}; font-weight:700;">GBT Classifier</span>
</div>
<div style="display:flex; justify-content:space-between; font-size:0.68rem; color:{TEXT_MUTED};">
<span>PR-AUC / ROC-AUC</span>
<span style="color:{TEXT_PRIMARY}; font-weight:600;">0.1068 / 0.8901</span>
</div>
<div style="margin-top:0.6rem; height:2px; background:#1A1A1A; border-radius:2px; overflow:hidden;">
<div style="width:89%; height:100%; background:linear-gradient(90deg,#8A852B,#CEDE62); border-radius:2px; animation: mm-bar-fill 1.5s ease 0.8s both;"></div>
</div>
<div style="font-size:0.62rem; color:{TEXT_MUTED}; margin-top:0.25rem; text-align:right;">ROC-AUC confidence</div>
</div>
""")

        # ── Footer ────────────────────────────────────────────────────
        render_html(f"""
<div style="
font-size:0.65rem;
color:{TEXT_MUTED};
text-align:center;
margin-top:0.5rem;
animation: mm-fade-in 0.6s ease 0.4s both;
letter-spacing:0.03em;
">MediaMind v2.5 • /media/omkar/Storage</div>
""")

    return selected_page
