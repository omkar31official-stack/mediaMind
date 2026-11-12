"""MediaMind - Directors & Writers Page matching Haulix aesthetic."""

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


def render_directors_page() -> None:
    """Render the dedicated Directors & Writers intelligence view."""
    render_header(
        page_title="Directors & Writers",
        page_description="Career track records, filmographies, and critical reception for film directors and credited screenwriters.",
        badge_label="CREATIVE VISION",
    )

    col_t1, col_t2 = st.columns([1, 2])
    with col_t1:
        creative_role = st.radio(
            "Creative Discipline",
            options=["Directors", "Screenwriters", "Both"],
            horizontal=True,
            key="creative_role_radio",
        )

    cat_arg = "director" if creative_role == "Directors" else ("writer" if creative_role == "Screenwriters" else "creatives")

    with col_t2:
        search_query = st.text_input(
            "Search Director or Writer",
            value="",
            placeholder="Search by name (e.g. Quentin Tarantino, Stanley Kubrick, Billy Wilder...)",
            key="director_search_input",
        )

    f_col1, f_col2 = st.columns([2, 1])
    with f_col1:
        sort_choice = st.selectbox(
            "Rank By",
            options=[
                "Highest Total Audience Votes",
                "Most Credited Feature Films",
                "Highest Career Average Rating",
            ],
            key="director_sort_select",
        )
        sort_map = {
            "Highest Total Audience Votes": "total_votes_desc",
            "Most Credited Feature Films": "movie_count_desc",
            "Highest Career Average Rating": "avg_rating_desc",
        }
        sort_key = sort_map[sort_choice]
    with f_col2:
        min_movies = st.slider(
            "Min Credited Films",
            min_value=2,
            max_value=30,
            value=3,
            step=1,
            key="director_min_films_slider",
        )

    PAGE_SIZE = 12
    if "director_page_num" not in st.session_state:
        st.session_state.director_page_num = 1

    offset = (st.session_state.director_page_num - 1) * PAGE_SIZE

    # Query filmmakers with pushdown filtering
    creatives_df, total_count = search_people(
        category=cat_arg,
        search_query=search_query,
        min_movies=min_movies,
        sort_by=sort_key,
        limit=PAGE_SIZE,
        offset=offset,
    )

    total_pages = max(1, math.ceil(total_count / PAGE_SIZE))

    # Pagination header
    p_col1, p_col2 = st.columns([3, 2])
    with p_col1:
        st.markdown(
            f"""
            <div style="font-size: 0.85rem; color: {TEXT_SECONDARY}; margin: 0.5rem 0 0.75rem 0;">
                Showing <b>{len(creatives_df)}</b> filmmakers • Page {st.session_state.director_page_num} of {total_pages}
            </div>
            """,
            unsafe_allow_html=True,
        )
    with p_col2:
        b1, b2, b3 = st.columns([1, 1, 1])
        with b1:
            if st.button("← Previous", disabled=(st.session_state.director_page_num <= 1), key="btn_prev_dir"):
                st.session_state.director_page_num -= 1
                st.rerun()
        with b2:
            st.markdown(f"<div style='text-align: center; padding-top: 5px; color: {TEXT_MUTED}; font-size: 0.8rem;'>Page {st.session_state.director_page_num}/{total_pages}</div>", unsafe_allow_html=True)
        with b3:
            if st.button("Next →", disabled=(st.session_state.director_page_num >= total_pages), key="btn_next_dir"):
                st.session_state.director_page_num += 1
                st.rerun()

    if creatives_df.empty:
        st.info("No directors or writers found matching the criteria.")
        return

    col_left, col_right = st.columns(2)
    for idx, row in creatives_df.iterrows():
        p_data = row.to_dict()
        target_col = col_left if idx % 2 == 0 else col_right
        with target_col:
            render_person_card(p_data)

