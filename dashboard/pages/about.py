"""MediaMind - About & Platform Architecture Page matching Haulix aesthetic."""

from __future__ import annotations

import streamlit as st

from dashboard.components.header import render_header
from dashboard.styles.theme import (
    ACCENT_LIME,
    ACCENT_OLIVE,
    CARD_BORDER,
    CARD_SURFACE,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
)


def render_about_page() -> None:
    """Render the platform architecture, data engineering, and methodology documentation."""
    render_header(
        page_title="About MediaMind",
        page_description="Enterprise architecture, data engineering pipelines, machine learning methodology, and reproducibility standards.",
        badge_label="PLATFORM DOCS",
    )

    c1, c2 = st.columns([1, 1])

    with c1:
        st.markdown(
            f"""
            <div class="mm-card">
                <div class="mm-section-title">
                    <span>Mission & Core Purpose</span>
                    <span class="mm-badge-lime">Vision</span>
                </div>
                <div style="font-size: 0.82rem; color: {TEXT_SECONDARY}; line-height: 1.6;">
                    <b>MediaMind</b> is an Apache Spark-based classification and prediction platform for media success.
                    By transforming 130 years of global cinema data (760,332 feature films) into structured predictive intelligence,
                    the platform enables producers, studio executives, and media analysts to evaluate creative projects
                    prior to capital deployment.
                </div>
            </div>

            <div class="mm-card">
                <div class="mm-section-title">
                    <span>Strict Data Leakage Prevention</span>
                    <span class="mm-badge-olive">Methodology</span>
                </div>
                <div style="font-size: 0.82rem; color: {TEXT_SECONDARY}; line-height: 1.6;">
                    Unlike naive predictive systems that leak post-release signals, MediaMind enforces a strict quarantine:
                    <ul style="margin-top: 0.4rem; padding-left: 1.2rem; color: #9E9F9F;">
                        <li><b>Post-Release Quarantine:</b> <code>averageRating</code> and <code>numVotes</code> are strictly isolated as retrospective evaluation metrics and never exposed to the feature matrix.</li>
                        <li><b>Chronological Out-of-Time Splitting:</b> Training on historical films (≤ 2018) and testing on the subsequent era (2019–2025) guarantees real-world temporal validity with zero lookahead bias.</li>
                        <li><b>Pre-Release Feature Set:</b> All 36 features represent attributes knowable before distribution (macro era, runtime, maturity rating, multi-label genre mix, and structural talent credit counts).</li>
                    </ul>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c2:
        st.markdown(
            f"""
            <div class="mm-card">
                <div class="mm-section-title">
                    <span>Engineering Stack & Specifications</span>
                    <span class="mm-badge-neutral">Technology</span>
                </div>
                <table style="width: 100%; border-collapse: collapse; font-size: 0.8rem;">
                    <tbody>
                        <tr style="border-bottom: 1px solid #2D2D2D;">
                            <td style="padding: 6px 0; color: #9E9F9F;">Distributed Processing</td>
                            <td style="padding: 6px 0; text-align: right; font-weight: 600; color: #F4F4F4;">Apache Spark 4.0.5 / PySpark</td>
                        </tr>
                        <tr style="border-bottom: 1px solid #2D2D2D;">
                            <td style="padding: 6px 0; color: #9E9F9F;">Runtime Environment</td>
                            <td style="padding: 6px 0; text-align: right; color: #F4F4F4;">Python 3.11.18 • OpenJDK 21 LTS</td>
                        </tr>
                        <tr style="border-bottom: 1px solid #2D2D2D;">
                            <td style="padding: 6px 0; color: #9E9F9F;">Storage Architecture</td>
                            <td style="padding: 6px 0; text-align: right; color: #F4F4F4;">Snappy Parquet on Media Storage</td>
                        </tr>
                        <tr style="border-bottom: 1px solid #2D2D2D;">
                            <td style="padding: 6px 0; color: #9E9F9F;">Frontend Analytics UI</td>
                            <td style="padding: 6px 0; text-align: right; color: #F4F4F4;">Streamlit 1.40.2 • Plotly 5.24.1</td>
                        </tr>
                        <tr style="border-bottom: 1px solid #2D2D2D;">
                            <td style="padding: 6px 0; color: #9E9F9F;">Machine Learning Library</td>
                            <td style="padding: 6px 0; text-align: right; color: {ACCENT_LIME}; font-weight: 600;">Spark MLlib (GBT Classifier)</td>
                        </tr>
                        <tr>
                            <td style="padding: 6px 0; color: #9E9F9F;">Automated Test Suite</td>
                            <td style="padding: 6px 0; text-align: right; color: {ACCENT_LIME}; font-weight: 600;">49 Passed • 0 Failed (100%)</td>
                        </tr>
                    </tbody>
                </table>
            </div>

            <div class="mm-card">
                <div class="mm-section-title">
                    <span>Verified IMDb Datasets Ingested</span>
                    <span class="mm-badge-neutral">Data Sources</span>
                </div>
                <div style="font-size: 0.8rem; color: {TEXT_SECONDARY}; display: flex; flex-direction: column; gap: 0.35rem;">
                    <div>• <b>title.basics.tsv.gz:</b> 12.95M titles (filtered to 760,332 feature films)</div>
                    <div>• <b>title.ratings.tsv.gz:</b> 1.73M audience rating scores</div>
                    <div>• <b>title.crew.tsv.gz:</b> 12.95M director & screenwriter attributions</div>
                    <div>• <b>title.principals.tsv.gz:</b> 50M+ cast and crew member records</div>
                    <div>• <b>name.basics.tsv.gz:</b> 13.5M person profiles & career biographies</div>
                    <div>• <b>title.akas.tsv.gz:</b> 45M+ localized regional & language titles</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Project commands block
    st.markdown(
        f"""
        <div class="mm-card" style="margin-top: 0.5rem;">
            <div class="mm-section-title">
                <span>Pipeline Execution Commands</span>
                <span class="mm-badge-neutral">CLI Reproducibility</span>
            </div>
            <pre style="background-color: #121212; border: 1px solid {CARD_BORDER}; border-radius: 6px; padding: 0.75rem; color: {ACCENT_LIME}; font-size: 0.75rem; overflow-x: auto;">
# 1. Environment Activation
cd /media/omkar/Storage/MediaMind && source .venv/bin/activate

# 2. Phase 1: Ingestion
python -m src.ingestion.pipeline

# 3. Phase 2: Exploratory Data Analysis
python -m src.analysis.run_eda --driver-memory 3g

# 4. Phase 3: Feature Engineering
python -m src.features.dataset_builder --driver-memory 3g --cutoff-year 2018

# 5. Phase 4: Model Training & Evaluation
python -m src.models.model_comparison --driver-memory 3g --val-split-year 2015

# 6. Phase 5: Launch Streamlit Dashboard
streamlit run dashboard/app.py --server.port 8501
            </pre>
        </div>
        """,
        unsafe_allow_html=True,
    )

