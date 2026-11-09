"""MediaMind - Streamlit Analytics & Prediction Dashboard."""

from __future__ import annotations

import os
from pathlib import Path
import streamlit as st

MEDIAMIND_HOME = Path(os.environ.get("MEDIAMIND_HOME", Path(__file__).resolve().parents[1]))

st.set_page_config(
    page_title="MediaMind Dashboard",
    page_icon="🎬",
    layout="wide",
)

st.title("🎬 MediaMind")
st.caption("Apache Spark Big Data Analytics & Media Success Prediction")

st.sidebar.header("Navigation")
page = st.sidebar.radio(
    "Go to",
    ["System Overview", "Data Ingestion", "Analytics & Insights", "Model Prediction"],
)

if page == "System Overview":
    st.subheader("System Status")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(label="Python Version", value="3.11.18")
    with col2:
        st.metric(label="Spark Version", value="4.0.5")
    with col3:
        raw_count = len(list((MEDIAMIND_HOME / "data" / "raw").glob("*")))
        st.metric(label="Raw Datasets", value=raw_count)

    st.markdown("---")
    st.info("Environment is initialized and ready. Use the sidebar to navigate pipeline stages.")

elif page == "Data Ingestion":
    st.subheader("Data Ingestion Pipeline")
    st.write(f"Raw data directory: `{MEDIAMIND_HOME / 'data' / 'raw'}`")
    st.write(f"Processed data directory: `{MEDIAMIND_HOME / 'data' / 'processed'}`")

elif page == "Analytics & Insights":
    st.subheader("Exploratory Data Analysis")
    st.write("Analytics modules and visualizations will appear here once datasets are processed.")

elif page == "Model Prediction":
    st.subheader("Media Success Prediction")
    st.write("Inference interface for trained classification models.")

