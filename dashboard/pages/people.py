"""MediaMind - People & Cast Intelligence Page matching Haulix aesthetic."""

from __future__ import annotations

import math
import streamlit as st

from dashboard.components.cards import render_person_card
from dashboard.components.header import render_header
from dashboard.services.data_service import search_people
from dashboard.styles.theme import (
    ACCENT_LIME,
    ACCENT_OLIVE,
    CARD_BORDER,
    CARD_SURFACE,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
)

ROLE_FILTERS = {
    "All Industry Professionals": "all",
    "Actors": "actor",
    "Actresses": "actress",
    "Directors": "director",
    "Writers": "writer",
}

PEOPLE_SORT = {
    "Highest Total Audience Votes": "total_votes_desc",
    "Most Credited Feature Films": "movie_count_desc",
    "Highest Career Average Rating": "avg_rating_desc",
}


def render_people_page() -> None:
    """Render the industry talent and cast intelligence dashboard."""
    render_header(
        page_title="People & Cast Intelligence",
        page_description="Attribution profiles for 467,465 actors, actresses, directors, and writers across feature film history.",
        badge_label="INDUSTRY TALENT",
    )

    # Filter Bar
    st.markdown(
        f"""
        <div class="mm-card" style="margin-bottom: 1rem; padding: 1rem 1.25rem;">
            <div style="font-size: 0.75rem; font-weight: 700; color: {TEXT_MUTED}; text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 0.75rem;">
                TALENT SEARCH & DISCOVERY FILTERS
            </div>
        """,
        unsafe_allow_html=True,
    )

    f_col1, f_col2 = st.columns([3, 2])
    with f_col1:
        search_query = st.text_input(
            "Search Person by Name",
            value="",
            placeholder="Search by name (e.g. Christopher Nolan, Meryl Streep, Leonardo DiCaprio...)",
            key="people_search_input",
        )
    with f_col2:
        role_label = st.selectbox(
            "Profession / Role Category",
            options=list(ROLE_FILTERS.keys()),
            index=0,
            key="people_role_select",
        )
        selected_category = ROLE_FILTERS[role_label]

    s_col1, s_col2 = st.columns([3, 2])
    with s_col1:
        sort_choice = st.selectbox(
            "Rank Professionals By",
            options=list(PEOPLE_SORT.keys()),
            index=0,
            key="people_sort_select",
        )
        sort_key = PEOPLE_SORT[sort_choice]
    with s_col2:
        min_movies = st.slider(
            "Minimum Credited Films",
            min_value=2,
            max_value=30,
            value=3,
            step=1,
            key="people_min_films_slider",
        )

    st.markdown("</div>", unsafe_allow_html=True)

    # Pagination state
    PAGE_SIZE = 12
    if "people_page_num" not in st.session_state:
        st.session_state.people_page_num = 1

    offset = (st.session_state.people_page_num - 1) * PAGE_SIZE

    people_df, total_count = search_people(
        category=selected_category,
        search_query=search_query,
        min_movies=min_movies,
        sort_by=sort_key,
        limit=PAGE_SIZE,
        offset=offset,
    )

    total_pages = max(1, math.ceil(total_count / PAGE_SIZE))

    # Pagination bar
    p_col1, p_col2 = st.columns([3, 2])
    with p_col1:
        st.markdown(
            f"""
            <div style="font-size: 0.85rem; color: {TEXT_SECONDARY}; margin: 0.5rem 0 0.75rem 0;">
                Showing <b>{len(people_df)}</b> of <span style="color: {ACCENT_LIME}; font-weight: 600;">{total_count:,}</span> professionals • Page {st.session_state.people_page_num} of {total_pages}
            </div>
            """,
            unsafe_allow_html=True,
        )
    with p_col2:
        b1, b2, b3 = st.columns([1, 1, 1])
        with b1:
            if st.button("← Previous", disabled=(st.session_state.people_page_num <= 1), key="btn_prev_ppl"):
                st.session_state.people_page_num -= 1
                st.rerun()
        with b2:
            st.markdown(f"<div style='text-align: center; padding-top: 5px; color: {TEXT_MUTED}; font-size: 0.8rem;'>Page {st.session_state.people_page_num}/{total_pages}</div>", unsafe_allow_html=True)
        with b3:
            if st.button("Next →", disabled=(st.session_state.people_page_num >= total_pages), key="btn_next_ppl"):
                st.session_state.people_page_num += 1
                st.rerun()

    if people_df.empty:
        st.info("No professionals found matching the search criteria. Try adjusting the name or lowering minimum credited films.")
        return

    # Two columns of talent cards
    col_left, col_right = st.columns(2)
    for idx, row in people_df.iterrows():
        p_data = row.to_dict()
        target_col = col_left if idx % 2 == 0 else col_right
        with target_col:
            render_person_card(p_data)

