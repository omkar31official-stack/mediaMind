"""MediaMind - Safe HTML rendering utility for Streamlit."""

from __future__ import annotations

import textwrap
import streamlit as st


def render_html(html_str: str) -> None:
    """Render HTML safely without triggering Markdown indented code block parsing.
    
    Standard CommonMark parsers treat any line with 4+ leading spaces as an indented code block (<pre><code>).
    This utility strips all leading indentation from every line, guaranteeing that raw HTML blocks render
    natively as DOM elements rather than code snippets.
    """
    cleaned = "\n".join(line.strip() for line in textwrap.dedent(html_str).splitlines() if line.strip())
    st.markdown(cleaned, unsafe_allow_html=True)

