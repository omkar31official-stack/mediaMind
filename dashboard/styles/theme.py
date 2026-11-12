"""MediaMind - Design System & CSS Styling matching the Haulix dashboard reference."""

from __future__ import annotations

import streamlit as st

# Color Palette (Refined from Haulix by Phenomenon Studio)
BG_MAIN = "#040404"
SURFACE_SECONDARY = "#171717"
CARD_SURFACE = "#202020"
CARD_BORDER = "#2D2D2D"
CARD_BORDER_HOVER = "#3D3D3D"

TEXT_PRIMARY = "#F4F4F4"
TEXT_SECONDARY = "#9E9F9F"
TEXT_MUTED = "#5C5C5B"

ACCENT_LIME = "#CEDE62"
ACCENT_OLIVE = "#8A852B"
ACCENT_BROWN = "#523A19"

STATUS_SUCCESS = "#2ECC71"
STATUS_WARNING = "#F39C12"
STATUS_DANGER = "#E74C3C"


def apply_theme() -> None:
    """Inject global CSS rules to apply the Haulix design system to the Streamlit app."""
    css = f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    html, body, [class*="css"] {{
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        color: {TEXT_PRIMARY};
    }}

    /* Main Application Container */
    .stApp {{
        background-color: {BG_MAIN};
        color: {TEXT_PRIMARY};
    }}

    /* Hide standard Streamlit header and footer decoration */
    header[data-testid="stHeader"] {{
        background-color: {SURFACE_SECONDARY};
        border-bottom: 1px solid {CARD_BORDER};
    }}
    footer {{
        display: none !important;
    }}

    /* Left Sidebar Styling */
    section[data-testid="stSidebar"] {{
        background-color: {SURFACE_SECONDARY} !important;
        border-right: 1px solid {CARD_BORDER} !important;
        padding-top: 1rem;
    }}
    section[data-testid="stSidebar"] div.stRadio > label {{
        display: none;
    }}

    /* Card Containers */
    .mm-card {{
        background-color: {CARD_SURFACE};
        border: 1px solid {CARD_BORDER};
        border-radius: 8px;
        padding: 1.25rem;
        margin-bottom: 1rem;
        transition: border-color 0.15s ease-in-out;
    }}
    .mm-card:hover {{
        border-color: {CARD_BORDER_HOVER};
    }}

    .mm-card-compact {{
        background-color: {CARD_SURFACE};
        border: 1px solid {CARD_BORDER};
        border-radius: 6px;
        padding: 0.9rem;
        margin-bottom: 0.75rem;
    }}

    /* Typography Hierarchy */
    .mm-header-title {{
        font-size: 1.6rem;
        font-weight: 700;
        letter-spacing: -0.02em;
        color: {TEXT_PRIMARY};
        margin: 0;
        padding-bottom: 0.25rem;
    }}
    .mm-header-subtitle {{
        font-size: 0.85rem;
        color: {TEXT_SECONDARY};
        margin-bottom: 1.25rem;
    }}

    .mm-section-title {{
        font-size: 1.05rem;
        font-weight: 600;
        letter-spacing: -0.01em;
        color: {TEXT_PRIMARY};
        margin-bottom: 0.75rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }}

    .mm-stat-label {{
        font-size: 0.72rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: {TEXT_MUTED};
        margin-bottom: 0.25rem;
    }}
    .mm-stat-value {{
        font-size: 1.75rem;
        font-weight: 700;
        color: {TEXT_PRIMARY};
        font-variant-numeric: tabular-nums;
        line-height: 1.2;
    }}
    .mm-stat-value-lime {{
        font-size: 1.75rem;
        font-weight: 700;
        color: {ACCENT_LIME};
        font-variant-numeric: tabular-nums;
        line-height: 1.2;
    }}
    .mm-stat-sub {{
        font-size: 0.75rem;
        color: {TEXT_SECONDARY};
        margin-top: 0.25rem;
    }}

    /* Badges & Status Chips */
    .mm-badge-lime {{
        display: inline-block;
        background-color: rgba(206, 222, 98, 0.12);
        color: {ACCENT_LIME};
        border: 1px solid rgba(206, 222, 98, 0.28);
        border-radius: 4px;
        padding: 0.15rem 0.5rem;
        font-size: 0.72rem;
        font-weight: 600;
        letter-spacing: 0.02em;
    }}
    .mm-badge-olive {{
        display: inline-block;
        background-color: rgba(138, 133, 43, 0.18);
        color: #DDE285;
        border: 1px solid {ACCENT_OLIVE};
        border-radius: 4px;
        padding: 0.15rem 0.5rem;
        font-size: 0.72rem;
        font-weight: 600;
    }}
    .mm-badge-neutral {{
        display: inline-block;
        background-color: {SURFACE_SECONDARY};
        color: {TEXT_SECONDARY};
        border: 1px solid {CARD_BORDER};
        border-radius: 4px;
        padding: 0.15rem 0.5rem;
        font-size: 0.72rem;
    }}
    .mm-badge-brown {{
        display: inline-block;
        background-color: rgba(82, 58, 25, 0.3);
        color: #D7A977;
        border: 1px solid {ACCENT_BROWN};
        border-radius: 4px;
        padding: 0.15rem 0.5rem;
        font-size: 0.72rem;
    }}

    /* Interactive Inputs & Controls */
    .stTextInput > div > div > input,
    .stSelectbox > div > div > div,
    .stMultiSelect > div > div > div {{
        background-color: {CARD_SURFACE} !important;
        color: {TEXT_PRIMARY} !important;
        border: 1px solid {CARD_BORDER} !important;
        border-radius: 6px !important;
    }}
    .stTextInput > div > div > input:focus {{
        border-color: {ACCENT_LIME} !important;
        box-shadow: 0 0 0 1px {ACCENT_LIME} !important;
    }}

    /* Buttons */
    .stButton > button {{
        background-color: {CARD_SURFACE};
        color: {TEXT_PRIMARY};
        border: 1px solid {CARD_BORDER};
        border-radius: 6px;
        font-weight: 500;
        font-size: 0.85rem;
        transition: all 0.15s ease;
    }}
    .stButton > button:hover {{
        border-color: {ACCENT_LIME};
        color: {ACCENT_LIME};
        background-color: rgba(206, 222, 98, 0.05);
    }}
    .stButton > button[kind="primary"] {{
        background-color: {ACCENT_LIME} !important;
        color: {BG_MAIN} !important;
        border: 1px solid {ACCENT_LIME} !important;
        font-weight: 600 !important;
    }}
    .stButton > button[kind="primary"]:hover {{
        background-color: #D7E779 !important;
        color: {BG_MAIN} !important;
    }}

    /* Dataframe / Table styling */
    div[data-testid="stDataFrame"] {{
        background-color: {CARD_SURFACE} !important;
        border: 1px solid {CARD_BORDER} !important;
        border-radius: 6px !important;
    }}

    /* Custom Movie Card in Catalog */
    .mm-movie-box {{
        background-color: {CARD_SURFACE};
        border: 1px solid {CARD_BORDER};
        border-radius: 8px;
        padding: 1.1rem;
        margin-bottom: 0.9rem;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        min-height: 190px;
        transition: transform 0.1s ease, border-color 0.15s ease;
    }}
    .mm-movie-box:hover {{
        border-color: {ACCENT_LIME};
        transform: translateY(-2px);
    }}
    .mm-movie-title {{
        font-size: 1.05rem;
        font-weight: 600;
        color: {TEXT_PRIMARY};
        margin-bottom: 0.3rem;
        line-height: 1.3;
    }}
    .mm-movie-meta {{
        font-size: 0.8rem;
        color: {TEXT_SECONDARY};
        margin-bottom: 0.6rem;
    }}
    .mm-movie-rating {{
        font-size: 0.95rem;
        font-weight: 700;
        color: {ACCENT_LIME};
    }}

    /* Top Brand Block in Sidebar */
    .mm-brand-block {{
        display: flex;
        align-items: center;
        gap: 0.65rem;
        padding: 0.5rem 0.25rem 1.25rem 0.25rem;
        border-bottom: 1px solid {CARD_BORDER};
        margin-bottom: 1.25rem;
    }}
    .mm-brand-logo {{
        width: 32px;
        height: 32px;
        background-color: {ACCENT_LIME};
        border-radius: 6px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 800;
        color: {BG_MAIN};
        font-size: 1.1rem;
    }}
    .mm-brand-text {{
        display: flex;
        flex-direction: column;
    }}
    .mm-brand-name {{
        font-size: 1.05rem;
        font-weight: 700;
        color: {TEXT_PRIMARY};
        letter-spacing: -0.02em;
        line-height: 1.1;
    }}
    .mm-brand-desc {{
        font-size: 0.68rem;
        color: {TEXT_MUTED};
        letter-spacing: 0.04em;
        text-transform: uppercase;
    }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)


def get_plotly_layout(height: int = 350) -> dict:
    """Return a unified dark layout dictionary matching the Haulix palette."""
    return dict(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=40, r=20, t=30, b=40),
        font=dict(family="Inter, sans-serif", color=TEXT_SECONDARY, size=11),
        xaxis=dict(
            gridcolor=CARD_BORDER,
            zerolinecolor=CARD_BORDER,
            tickfont=dict(color=TEXT_MUTED, size=10),
            title_font=dict(color=TEXT_SECONDARY, size=11),
        ),
        yaxis=dict(
            gridcolor=CARD_BORDER,
            zerolinecolor=CARD_BORDER,
            tickfont=dict(color=TEXT_MUTED, size=10),
            title_font=dict(color=TEXT_SECONDARY, size=11),
        ),
        legend=dict(
            bgcolor="rgba(32,32,32,0.8)",
            bordercolor=CARD_BORDER,
            font=dict(color=TEXT_PRIMARY, size=10),
        ),
        hoverlabel=dict(
            bgcolor=CARD_SURFACE,
            font_size=11,
            font_family="Inter, sans-serif",
            bordercolor=CARD_BORDER,
        ),
    )

