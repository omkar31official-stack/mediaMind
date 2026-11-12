"""MediaMind - Success Predictor Page matching Haulix aesthetic."""

from __future__ import annotations

import streamlit as st

from dashboard.components.header import render_header
from dashboard.services.model_service import predict_single_film
from dashboard.styles.theme import (
    ACCENT_LIME,
    ACCENT_OLIVE,
    CARD_BORDER,
    CARD_SURFACE,
    STATUS_DANGER,
    STATUS_SUCCESS,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
)

PREDICTOR_GENRES = [
    "Action",
    "Adult",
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
    "News",
    "Reality-TV",
    "Romance",
    "Sci-Fi",
    "Sport",
    "Thriller",
    "War",
    "Western",
]


def render_predictor_page() -> None:
    """Render the pre-release film success prediction tool."""
    render_header(
        page_title="Film Success Predictor",
        page_description="Pre-release predictive decision support powered by the champion Gradient-Boosted Trees model.",
        badge_label="PRE-RELEASE INFERENCE",
    )

    # Main Grid: Inputs on Left (3 cols), Inference Results on Right (2 cols)
    c_input, c_result = st.columns([3, 2])

    with c_input:
        st.markdown(
            f"""
            <div class="mm-card">
                <div class="mm-section-title">
                    <span>Pre-Release Project Specifications</span>
                    <span class="mm-badge-neutral">Feature Inputs</span>
                </div>
                <div style="font-size: 0.8rem; color: {TEXT_SECONDARY}; margin-bottom: 1rem;">
                    All input parameters represent attributes knowable <b>strictly prior to theatrical or streaming release</b>.
                </div>
            """,
            unsafe_allow_html=True,
        )

        with st.form("film_prediction_form"):
            p1_c1, p1_c2 = st.columns([1, 1])
            with p1_c1:
                start_year = st.number_input(
                    "Target Release Year",
                    min_value=1920,
                    max_value=2030,
                    value=2026,
                    step=1,
                    key="pred_year_input",
                )
            with p1_c2:
                runtime_val = st.number_input(
                    "Estimated Runtime (Minutes)",
                    min_value=30,
                    max_value=360,
                    value=115,
                    step=5,
                    key="pred_runtime_input",
                )

            selected_genres = st.multiselect(
                "Primary & Secondary Genres (Select up to 3)",
                options=PREDICTOR_GENRES,
                default=["Action", "Sci-Fi", "Drama"],
                key="pred_genres_select",
            )

            is_adult_flag = st.checkbox(
                "Adult / Explicit Content Classification (NC-17 / X equivalent)",
                value=False,
                key="pred_adult_check",
            )

            st.markdown(
                f"""<div style="font-size: 0.75rem; font-weight: 700; color: {TEXT_MUTED}; text-transform: uppercase; letter-spacing: 0.08em; margin: 0.75rem 0 0.5rem 0;">CREATIVE & TALENT CREDITS STRUCTURE</div>""",
                unsafe_allow_html=True,
            )

            p2_c1, p2_c2 = st.columns([1, 1])
            with p2_c1:
                has_dir = st.selectbox("Director Credited?", options=["Yes", "No"], index=0)
                dir_count = st.number_input("Director Count", min_value=1 if has_dir == "Yes" else 0, max_value=6, value=1 if has_dir == "Yes" else 0)

            with p2_c2:
                has_wri = st.selectbox("Screenwriter(s) Credited?", options=["Yes", "No"], index=0)
                wri_count = st.number_input("Screenwriter Count", min_value=1 if has_wri == "Yes" else 0, max_value=10, value=2 if has_wri == "Yes" else 0)

            submit_btn = st.form_submit_button("Run Predictive Greenlight Analysis →", type="primary", use_container_width=True)

        st.markdown("</div>", unsafe_allow_html=True)

    # Inference Execution
    if submit_btn:
        with c_result:
            with st.spinner("Executing GBT 36-feature vector inference..."):
                try:
                    result = predict_single_film(
                        start_year=int(start_year),
                        runtime_minutes=int(runtime_val),
                        is_adult=1 if is_adult_flag else 0,
                        genres=selected_genres,
                        has_director=1 if has_dir == "Yes" else 0,
                        director_count=int(dir_count),
                        has_writer=1 if has_wri == "Yes" else 0,
                        writer_count=int(wri_count),
                    )

                    is_hit = result["is_hit"]
                    prob_pct = result["hit_probability_pct"]
                    prob_color = ACCENT_LIME if is_hit else "#E67E22"
                    badge_style = "mm-badge-lime" if is_hit else "mm-badge-olive"

                    st.markdown(
                        f"""
                        <div class="mm-card" style="border-color: {ACCENT_LIME if is_hit else CARD_BORDER};">
                            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.75rem;">
                                <div class="mm-stat-label">PREDICTIVE VERDICT</div>
                                <span class="{badge_style}">{result['confidence_tag']}</span>
                            </div>
                            <div style="font-size: 1.4rem; font-weight: 700; color: {TEXT_PRIMARY}; margin-bottom: 0.3rem;">
                                {result['verdict']}
                            </div>
                            <div style="font-size: 0.8rem; color: {TEXT_SECONDARY}; margin-bottom: 1.25rem;">
                                Projected probability of achieving consensus audience hit status.
                            </div>
                            
                            <!-- Probability Bar Meter -->
                            <div style="margin-bottom: 1.25rem;">
                                <div style="display: flex; justify-content: space-between; font-size: 0.8rem; margin-bottom: 0.35rem;">
                                    <span style="color: {TEXT_SECONDARY};">Hit Probability Score</span>
                                    <span style="font-weight: 700; color: {prob_color};">{prob_pct}%</span>
                                </div>
                                <div style="width: 100%; height: 8px; background-color: #161616; border-radius: 4px; overflow: hidden; border: 1px solid {CARD_BORDER};">
                                    <div style="width: {prob_pct}%; height: 100%; background-color: {prob_color}; border-radius: 4px;"></div>
                                </div>
                                <div style="display: flex; justify-content: space-between; font-size: 0.68rem; color: {TEXT_MUTED}; margin-top: 0.25rem;">
                                    <span>Historical Baseline: 0.93%</span>
                                    <span>Model Threshold: 50.0%</span>
                                </div>
                            </div>

                            <div style="height: 1px; background-color: {CARD_BORDER}; margin: 1rem 0;"></div>

                            <div style="font-size: 0.75rem; font-weight: 600; color: {TEXT_MUTED}; text-transform: uppercase; margin-bottom: 0.5rem;">
                                INFERENCE AUDIT & SIGNAL PROFILE
                            </div>
                            <div style="font-size: 0.78rem; color: {TEXT_SECONDARY}; display: flex; flex-direction: column; gap: 0.35rem;">
                                <div>• <b>Feature Dimension:</b> 36 verified pre-release features</div>
                                <div>• <b>Runtime Used:</b> {runtime_val} min (no missing imputation)</div>
                                <div>• <b>Genre Signals:</b> {', '.join(selected_genres) if selected_genres else 'Unknown'}</div>
                                <div>• <b>Talent Structure:</b> {dir_count} director(s), {wri_count} writer(s)</div>
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                except Exception as exc:
                    st.error(f"Inference error: {exc}")
    else:
        with c_result:
            st.markdown(
                f"""
                <div class="mm-card" style="border-style: dashed;">
                    <div style="text-align: center; padding: 2.5rem 1rem;">
                        <div style="font-size: 1.8rem; color: {ACCENT_LIME}; margin-bottom: 0.5rem;">★</div>
                        <div style="font-size: 1.05rem; font-weight: 600; color: {TEXT_PRIMARY}; margin-bottom: 0.3rem;">Predictive Intelligence Ready</div>
                        <div style="font-size: 0.8rem; color: {TEXT_SECONDARY}; max-width: 280px; margin: 0 auto;">
                            Configure the film parameters on the left and click <b>Run Predictive Greenlight Analysis</b> to evaluate success probability.
                        </div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # 3. Disclaimers & Methodology Card
    st.markdown(
        f"""
        <div class="mm-card" style="margin-top: 1rem;">
            <div class="mm-section-title">
                <span>Methodology & Target Definition Precaution</span>
                <span class="mm-badge-neutral">Scope & Disclaimers</span>
            </div>
            <div style="font-size: 0.8rem; color: {TEXT_SECONDARY}; line-height: 1.6;">
                <b>Target Definition:</b> The model predicts whether a feature film will achieve retrospective audience success,
                formally defined as <code>averageRating ≥ 7.0 AND numVotes ≥ 10,000</code> on IMDb.<br>
                <b>Pre-Release Guarantee:</b> Input features strictly exclude post-release metrics (box office revenue, marketing spend, critical reviews, actual ratings, or vote volumes).<br>
                <b>Important Caution:</b> This inference engine is designed as a portfolio risk assessment tool for script triage and development benchmarking, not a guarantee of commercial theatrical profits.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

