"""MediaMind - Premium Design System matching Linear / Vercel / Raycast aesthetic."""

from __future__ import annotations

import streamlit as st

# ── Colour Palette ────────────────────────────────────────────────────────────
BG_MAIN            = "#040404"
SURFACE_SECONDARY  = "#0C0C0C"
CARD_SURFACE       = "#0C0C0C"
CARD_BORDER        = "#1A1A1A"
CARD_BORDER_HOVER  = "#242424"

TEXT_PRIMARY   = "#EBEBEB"
TEXT_SECONDARY = "#6B6B6B"
TEXT_MUTED     = "#3A3A3A"

ACCENT_LIME  = "#CEDE62"
ACCENT_OLIVE = "#8A852B"
ACCENT_BROWN = "#523A19"

STATUS_SUCCESS = "#2ECC71"
STATUS_WARNING = "#F39C12"
STATUS_DANGER  = "#E74C3C"


def apply_theme() -> None:
    """Inject global premium CSS into the Streamlit app."""
    css = f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=Space+Grotesk:wght@400;500;600;700;800;900&display=swap');

    /* ── Reset & base ──────────────────────────────────────────────── */
    html, body, [class*="css"] {{
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        color: {TEXT_PRIMARY};
        -webkit-font-smoothing: antialiased;
        -moz-osx-font-smoothing: grayscale;
    }}

    /* ── App shell ─────────────────────────────────────────────────── */
    .stApp {{
        background: {BG_MAIN};
        color: {TEXT_PRIMARY};
    }}

    /* ── Streamlit chrome ───────────────────────────────────────────── */
    header[data-testid="stHeader"] {{
        background-color: {BG_MAIN};
        border-bottom: 1px solid {CARD_BORDER};
    }}
    footer {{
        display: none !important;
    }}

    /* ── Sidebar ────────────────────────────────────────────────────── */
    section[data-testid="stSidebar"] {{
        background: #060606 !important;
        border-right: 1px solid {CARD_BORDER} !important;
        padding-top: 1rem;
    }}
    section[data-testid="stSidebar"] div.stRadio > label {{
        display: none;
    }}
    /* Style radio options as nav rows */
    section[data-testid="stSidebar"] div.stRadio > div {{
        gap: 2px;
    }}
    section[data-testid="stSidebar"] div.stRadio > div > label {{
        display: flex !important;
        align-items: center;
        width: 100%;
        padding: 0.5rem 0.75rem;
        border-radius: 7px;
        border-left: 2px solid transparent;
        font-size: 0.82rem;
        font-weight: 500;
        color: {TEXT_SECONDARY};
        cursor: pointer;
        transition: background 0.15s ease, color 0.15s ease, border-color 0.15s ease;
    }}
    section[data-testid="stSidebar"] div.stRadio > div > label:hover {{
        background: rgba(255,255,255,0.03);
        color: {TEXT_PRIMARY};
    }}
    section[data-testid="stSidebar"] div.stRadio > div > label[data-baseweb="radio"]:has(input:checked),
    section[data-testid="stSidebar"] div.stRadio > div > label:has(input:checked) {{
        background: rgba(206,222,98,0.06);
        color: {ACCENT_LIME};
        border-left-color: {ACCENT_LIME};
        font-weight: 600;
    }}
    /* Hide the actual radio circle */
    section[data-testid="stSidebar"] div.stRadio > div > label > div:first-child {{
        display: none;
    }}

    /* ── Cards ──────────────────────────────────────────────────────── */
    .mm-card {{
        background: {CARD_SURFACE};
        border: 1px solid {CARD_BORDER};
        border-radius: 12px;
        padding: 1.5rem;
        margin-bottom: 1rem;
        position: relative;
        overflow: hidden;
        transition: border-color 0.2s ease, box-shadow 0.2s ease;
    }}
    .mm-card::before {{
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 1px;
        background: rgba(255,255,255,0.03);
        pointer-events: none;
    }}
    .mm-card:hover {{
        border-color: {CARD_BORDER_HOVER};
        box-shadow: 0 2px 20px rgba(0,0,0,0.6);
    }}

    .mm-card-compact {{
        background: {CARD_SURFACE};
        border: 1px solid {CARD_BORDER};
        border-radius: 8px;
        padding: 1rem;
        margin-bottom: 0.75rem;
        position: relative;
        overflow: hidden;
    }}

    /* ── Typography ────────────────────────────────────────────────── */
    .mm-header-title {{
        font-family: 'Space Grotesk', 'Inter', sans-serif;
        font-size: 1.5rem;
        font-weight: 700;
        letter-spacing: -0.03em;
        color: {TEXT_PRIMARY};
        margin: 0;
        line-height: 1.2;
    }}
    .mm-header-subtitle {{
        font-size: 0.82rem;
        font-weight: 400;
        color: {TEXT_SECONDARY};
        margin-top: 0.3rem;
        margin-bottom: 1.25rem;
    }}

    .mm-section-title {{
        font-family: 'Space Grotesk', 'Inter', sans-serif;
        font-size: 0.95rem;
        font-weight: 600;
        letter-spacing: -0.01em;
        color: {TEXT_PRIMARY};
        margin-bottom: 0.75rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }}

    .mm-stat-label {{
        font-size: 0.65rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.12em;
        color: {TEXT_MUTED};
        margin-bottom: 0.4rem;
    }}
    .mm-stat-value {{
        font-family: 'Space Grotesk', 'Inter', sans-serif;
        font-size: 2.2rem;
        font-weight: 800;
        color: {TEXT_PRIMARY};
        font-variant-numeric: tabular-nums;
        letter-spacing: -0.04em;
        line-height: 1.1;
    }}
    .mm-stat-value-lime {{
        font-family: 'Space Grotesk', 'Inter', sans-serif;
        font-size: 2.2rem;
        font-weight: 800;
        color: {ACCENT_LIME};
        font-variant-numeric: tabular-nums;
        letter-spacing: -0.04em;
        line-height: 1.1;
    }}
    .mm-stat-sub {{
        font-size: 0.75rem;
        font-weight: 400;
        color: #4A4A4A;
        margin-top: 0.4rem;
    }}

    /* ── Badges — refined pill style ───────────────────────────────── */
    .mm-badge-lime {{
        display: inline-flex;
        align-items: center;
        background: rgba(206,222,98,0.08);
        color: {ACCENT_LIME};
        border: 1px solid rgba(206,222,98,0.2);
        border-radius: 20px;
        padding: 2px 10px;
        font-size: 0.65rem;
        font-weight: 600;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        white-space: nowrap;
    }}
    .mm-badge-olive {{
        display: inline-flex;
        align-items: center;
        background: rgba(138,133,43,0.1);
        color: #C8C45A;
        border: 1px solid rgba(138,133,43,0.25);
        border-radius: 20px;
        padding: 2px 10px;
        font-size: 0.65rem;
        font-weight: 600;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        white-space: nowrap;
    }}
    .mm-badge-neutral {{
        display: inline-flex;
        align-items: center;
        background: rgba(255,255,255,0.03);
        color: #5A5A5A;
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 20px;
        padding: 2px 10px;
        font-size: 0.65rem;
        font-weight: 500;
        letter-spacing: 0.04em;
        white-space: nowrap;
    }}
    .mm-badge-brown {{
        display: inline-flex;
        align-items: center;
        background: rgba(82,58,25,0.2);
        color: #D7A977;
        border: 1px solid rgba(82,58,25,0.4);
        border-radius: 20px;
        padding: 2px 10px;
        font-size: 0.65rem;
        font-weight: 500;
        letter-spacing: 0.04em;
        white-space: nowrap;
    }}

    /* ── Accent line ────────────────────────────────────────────────── */
    .mm-accent-line {{
        height: 1px;
        background: linear-gradient(90deg, {ACCENT_LIME} 0%, transparent 60%);
        margin-bottom: 1.5rem;
        opacity: 0.5;
    }}

    /* ── Movie cards ────────────────────────────────────────────────── */
    .mm-movie-box {{
        background: {CARD_SURFACE};
        border: 1px solid {CARD_BORDER};
        border-radius: 12px;
        padding: 1.25rem;
        margin-bottom: 0.9rem;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        min-height: 180px;
        position: relative;
        overflow: hidden;
        transition: border-color 0.2s ease, box-shadow 0.2s ease;
    }}
    .mm-movie-box::before {{
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 1px;
        background: rgba(255,255,255,0.03);
        pointer-events: none;
    }}
    .mm-movie-box:hover {{
        border-color: {CARD_BORDER_HOVER};
        box-shadow: 0 2px 20px rgba(0,0,0,0.6);
    }}
    .mm-movie-title {{
        font-family: 'Space Grotesk', 'Inter', sans-serif;
        font-size: 1rem;
        font-weight: 700;
        color: {TEXT_PRIMARY};
        margin-bottom: 0.25rem;
        line-height: 1.3;
        letter-spacing: -0.01em;
    }}
    .mm-movie-meta {{
        font-size: 0.78rem;
        color: {TEXT_SECONDARY};
        margin-bottom: 0.5rem;
    }}
    .mm-movie-rating {{
        font-family: 'Space Grotesk', 'Inter', sans-serif;
        font-size: 0.95rem;
        font-weight: 700;
    }}

    /* ── Brand block (sidebar) ──────────────────────────────────────── */
    .mm-brand-block {{
        display: flex;
        align-items: center;
        gap: 0.75rem;
        padding: 0.5rem 0.25rem 1.25rem 0.25rem;
        border-bottom: 1px solid {CARD_BORDER};
        margin-bottom: 1.25rem;
    }}
    .mm-brand-logo {{
        width: 36px;
        height: 36px;
        background: {ACCENT_LIME};
        border-radius: 10px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-family: 'Space Grotesk', sans-serif;
        font-weight: 900;
        font-size: 1.15rem;
        color: {BG_MAIN};
        letter-spacing: -0.04em;
        flex-shrink: 0;
    }}
    .mm-brand-text {{
        display: flex;
        flex-direction: column;
    }}
    .mm-brand-name {{
        font-family: 'Space Grotesk', sans-serif;
        font-size: 1rem;
        font-weight: 700;
        color: {TEXT_PRIMARY};
        letter-spacing: -0.025em;
        line-height: 1.1;
    }}
    .mm-brand-desc {{
        font-size: 0.65rem;
        color: {TEXT_MUTED};
        letter-spacing: 0.08em;
        text-transform: uppercase;
        margin-top: 1px;
    }}

    /* ── Inputs ─────────────────────────────────────────────────────── */
    .stTextInput > div > div > input,
    .stSelectbox > div > div > div,
    .stMultiSelect > div > div > div {{
        background-color: {CARD_SURFACE} !important;
        color: {TEXT_PRIMARY} !important;
        border: 1px solid {CARD_BORDER} !important;
        border-radius: 8px !important;
    }}
    .stTextInput > div > div > input:focus {{
        border-color: {ACCENT_LIME} !important;
        box-shadow: 0 0 0 3px rgba(206,222,98,0.08) !important;
    }}

    /* ── Buttons ────────────────────────────────────────────────────── */
    .stButton > button {{
        background: {CARD_SURFACE};
        color: {TEXT_PRIMARY};
        border: 1px solid {CARD_BORDER};
        border-radius: 8px;
        font-weight: 500;
        font-size: 0.82rem;
        transition: all 0.15s ease;
    }}
    .stButton > button:hover {{
        border-color: {ACCENT_LIME};
        color: {ACCENT_LIME};
        background: rgba(206,222,98,0.04);
    }}
    .stButton > button[kind="primary"] {{
        background: {ACCENT_LIME} !important;
        color: {BG_MAIN} !important;
        border: 1px solid {ACCENT_LIME} !important;
        font-weight: 700 !important;
    }}
    .stButton > button[kind="primary"]:hover {{
        background: #D7E779 !important;
        color: {BG_MAIN} !important;
    }}

    /* ── Dataframe ──────────────────────────────────────────────────── */
    div[data-testid="stDataFrame"] {{
        background: {CARD_SURFACE} !important;
        border: 1px solid {CARD_BORDER} !important;
        border-radius: 8px !important;
    }}

    </style>
    """
    st.markdown(css, unsafe_allow_html=True)


def get_plotly_layout(height: int = 350) -> dict:
    """Return a unified dark Plotly layout matching the premium palette."""
    return dict(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=40, r=20, t=30, b=40),
        font=dict(family="Inter, sans-serif", color=TEXT_SECONDARY, size=11),
        xaxis=dict(
            gridcolor="#111111",
            zerolinecolor="#1A1A1A",
            tickfont=dict(color=TEXT_MUTED, size=10),
            title_font=dict(color=TEXT_SECONDARY, size=11),
        ),
        yaxis=dict(
            gridcolor="#111111",
            zerolinecolor="#1A1A1A",
            tickfont=dict(color=TEXT_MUTED, size=10),
            title_font=dict(color=TEXT_SECONDARY, size=11),
        ),
        legend=dict(
            bgcolor="rgba(12,12,12,0.9)",
            bordercolor=CARD_BORDER,
            font=dict(color=TEXT_PRIMARY, size=10),
        ),
        hoverlabel=dict(
            bgcolor="#111111",
            font_size=11,
            font_family="Inter, sans-serif",
            bordercolor=CARD_BORDER,
        ),
    )
