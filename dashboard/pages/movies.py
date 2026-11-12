"""MediaMind - Explore Movies Page matching Haulix aesthetic."""

from __future__ import annotations

import math
import streamlit as st

from dashboard.components.cards import render_movie_card
from dashboard.components.header import render_header
from dashboard.services.data_service import get_movie_cast, search_movies
from dashboard.styles.theme import (
    ACCENT_LIME,
    ACCENT_OLIVE,
    CARD_BORDER,
    CARD_SURFACE,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
)

GENRE_OPTIONS = [
    "Action",
    "Adventure",
    "Animation",
    "Biography",
    "Comedy",
    "Crime",
    "Documentary",
    "Drama",
    "Family",
    "Fantasy",
    "Film-Noir",
    "History",
    "Horror",
    "Music",
    "Musical",
    "Mystery",
    "Romance",
    "Sci-Fi",
    "Sport",
    "Thriller",
    "War",
    "Western",
]

SORT_OPTIONS = {
    "Most Popular (Highest Votes)": "numVotes_desc",
    "Highest IMDb Rating": "averageRating_desc",
    "Newest Release Year": "startYear_desc",
    "Title (A – Z)": "primaryTitle_asc",
}


def render_movies_page() -> None:
    """Render the feature film exploration catalogue."""
    render_header(
        page_title="Explore Movies",
        page_description="Query and inspect 760,332 feature films with verified credits, audience ratings, and full cast attribution.",
        badge_label="CATALOGUE",
    )

    # 1. Filter Panel (Collapsible / Card)
    with st.container():
        st.markdown(
            f"""
            <div class="mm-card" style="margin-bottom: 1rem; padding: 1rem 1.25rem;">
                <div style="font-size: 0.75rem; font-weight: 700; color: {TEXT_MUTED}; text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 0.75rem;">
                    SEARCH & MULTI-DIMENSIONAL FILTERS
                </div>
            """,
            unsafe_allow_html=True,
        )

        r1_c1, r1_c2 = st.columns([3, 2])
        with r1_c1:
            search_query = st.text_input(
                "Search Movie Title",
                value="",
                placeholder="Search by title (e.g. Inception, Shawshank, Godfather...)",
                key="movie_search_input",
            )
        with r1_c2:
            sort_choice = st.selectbox(
                "Sort Results By",
                options=list(SORT_OPTIONS.keys()),
                index=0,
                key="movie_sort_select",
            )
            sort_key = SORT_OPTIONS[sort_choice]

        r2_c1, r2_c2, r2_c3 = st.columns([2, 2, 1])
        with r2_c1:
            selected_genres = st.multiselect(
                "Filter Genres",
                options=GENRE_OPTIONS,
                default=[],
                placeholder="All genres",
                key="movie_genre_select",
            )
        with r2_c2:
            year_range = st.slider(
                "Release Year",
                min_value=1900,
                max_value=2025,
                value=(1970, 2025),
                key="movie_year_slider",
            )
        with r2_c3:
            min_rating_val = st.slider(
                "Min Rating",
                min_value=1.0,
                max_value=9.5,
                value=6.0,
                step=0.5,
                key="movie_rating_slider",
            )

        st.markdown("</div>", unsafe_allow_html=True)

    # Pagination state management
    PAGE_SIZE = 12
    if "movie_page_num" not in st.session_state:
        st.session_state.movie_page_num = 1

    offset = (st.session_state.movie_page_num - 1) * PAGE_SIZE

    # Execute fast Parquet Query
    results_df, total_matches = search_movies(
        search_query=search_query,
        min_year=year_range[0],
        max_year=year_range[1],
        selected_genres=selected_genres,
        min_rating=min_rating_val,
        max_rating=10.0,
        min_votes=50,
        sort_by=sort_key,
        limit=PAGE_SIZE,
        offset=offset,
    )

    total_pages = max(1, math.ceil(total_matches / PAGE_SIZE))

    # Results Header & Pagination Bar
    p_col1, p_col2 = st.columns([3, 2])
    with p_col1:
        st.markdown(
            f"""
            <div style="font-size: 0.85rem; color: {TEXT_SECONDARY}; margin: 0.5rem 0 0.75rem 0;">
                Showing <b>{len(results_df)}</b> of <span style="color: {ACCENT_LIME}; font-weight: 600;">{total_matches:,}</span> matching films • Page {st.session_state.movie_page_num} of {total_pages}
            </div>
            """,
            unsafe_allow_html=True,
        )
    with p_col2:
        btn_c1, btn_c2, btn_c3 = st.columns([1, 1, 1])
        with btn_c1:
            if st.button("← Previous", disabled=(st.session_state.movie_page_num <= 1), key="btn_prev_mov"):
                st.session_state.movie_page_num -= 1
                st.rerun()
        with btn_c2:
            st.markdown(f"<div style='text-align: center; padding-top: 5px; color: {TEXT_MUTED}; font-size: 0.8rem;'>Page {st.session_state.movie_page_num}/{total_pages}</div>", unsafe_allow_html=True)
        with btn_c3:
            if st.button("Next →", disabled=(st.session_state.movie_page_num >= total_pages), key="btn_next_mov"):
                st.session_state.movie_page_num += 1
                st.rerun()

    if results_df.empty:
        st.info("No feature films matched your filter criteria. Try adjusting release year or relaxing the minimum rating.")
        return

    # Movie Grid (3 cards per row)
    for row_idx in range(0, len(results_df), 3):
        cols = st.columns(3)
        for col_idx in range(3):
            item_idx = row_idx + col_idx
            if item_idx < len(results_df):
                movie_data = results_df.iloc[item_idx].to_dict()
                with cols[col_idx]:
                    render_movie_card(movie_data)

    st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)

    # 3. Interactive Deep Inspection Drawer / Detail View
    st.markdown(
        f"""
        <div class="mm-card">
            <div class="mm-section-title">
                <span>Film Cast & Production Inspector</span>
                <span class="mm-badge-lime">Full Credits</span>
            </div>
            <div style="font-size: 0.8rem; color: {TEXT_SECONDARY}; margin-bottom: 0.75rem;">
                Select any film from the current page to inspect principal cast members, character roles, and technical credits.
            </div>
        """,
        unsafe_allow_html=True,
    )

    tconst_list = results_df["tconst"].tolist()
    title_lookup = {
        row["tconst"]: f"{row['primaryTitle']} ({row['startYear']}) [{row['tconst']}]"
        for _, row in results_df.iterrows()
    }
    selected_tconst = st.selectbox(
        "Select Movie to Inspect",
        options=tconst_list,
        format_func=lambda tid: title_lookup.get(tid, tid),
        key="inspect_movie_select",
    )

    if selected_tconst:
        selected_row = results_df[results_df["tconst"] == selected_tconst].iloc[0]
        tconst = selected_tconst
        cast_list = get_movie_cast(tconst)

        m_info_col1, m_info_col2 = st.columns([1, 2])
        with m_info_col1:
            st.markdown(
                f"""
                <div style="background-color: #161616; border: 1px solid {CARD_BORDER}; border-radius: 6px; padding: 1rem;">
                    <div style="font-size: 1.15rem; font-weight: 700; color: {TEXT_PRIMARY};">{selected_row['primaryTitle']}</div>
                    <div style="font-size: 0.78rem; color: {TEXT_MUTED}; margin-bottom: 0.6rem;">ID: {tconst} • {selected_row['startYear']}</div>
                    <div style="font-size: 0.82rem; color: {TEXT_SECONDARY}; margin-bottom: 0.3rem;"><b>Genres:</b> {selected_row['genres']}</div>
                    <div style="font-size: 0.82rem; color: {TEXT_SECONDARY}; margin-bottom: 0.3rem;"><b>Director(s):</b> {selected_row.get('director_names', 'Unknown')}</div>
                    <div style="font-size: 0.82rem; color: {TEXT_SECONDARY}; margin-bottom: 0.3rem;"><b>Runtime:</b> {selected_row['runtimeMinutes']} minutes</div>
                    <div style="font-size: 0.82rem; color: {TEXT_SECONDARY};"><b>IMDb Rating:</b> <span style="color: {ACCENT_LIME}; font-weight: 700;">★ {selected_row['averageRating']}</span> ({int(selected_row['numVotes']):,} votes)</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with m_info_col2:
            if cast_list:
                st.markdown(f"<div style='font-size: 0.78rem; font-weight: 600; color: {TEXT_MUTED}; text-transform: uppercase; margin-bottom: 0.4rem;'>PRINCIPAL CAST & CREW ATTRIBUTION ({len(cast_list)} credited)</div>", unsafe_allow_html=True)
                cast_table = """
                <table style="width: 100%; border-collapse: collapse; font-size: 0.78rem;">
                    <thead>
                        <tr style="border-bottom: 1px solid #2D2D2D; color: #5C5C5B; text-align: left;">
                            <th style="padding: 4px 0;">#</th>
                            <th style="padding: 4px 0;">PERSON</th>
                            <th style="padding: 4px 0;">ROLE CATEGORY</th>
                            <th style="padding: 4px 0;">CHARACTER NAME(S)</th>
                        </tr>
                    </thead>
                    <tbody>
                """
                for c in cast_list:
                    chars = c['characters'] if c['characters'] else "—"
                    cast_table += f"""
                    <tr style="border-bottom: 1px solid #1E1E1E;">
                        <td style="padding: 6px 0; color: #5C5C5B;">{c['ordering']}</td>
                        <td style="padding: 6px 0; font-weight: 600; color: #F4F4F4;">{c['name']}</td>
                        <td style="padding: 6px 0;"><span class="mm-badge-olive">{c['category']}</span></td>
                        <td style="padding: 6px 0; color: #9E9F9F;">{chars}</td>
                    </tr>
                    """
                cast_table += "</tbody></table>"
                st.markdown(cast_table, unsafe_allow_html=True)
            else:
                st.info("No detailed principal cast records are available for this specific title.")

    st.markdown("</div>", unsafe_allow_html=True)

