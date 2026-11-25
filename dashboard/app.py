"""MediaMind - Premium Film Intelligence Platform (Phase 5).

Apache Spark Big Data Analytics & Machine Learning Media Success Prediction.
Designed in the restrained, high-density visual philosophy of Haulix by Phenomenon Studio.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

# Ensure project root is in sys.path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Guarantee PySpark worker Python and Java 21 LTS compatibility
os.environ.setdefault("PYSPARK_PYTHON", sys.executable)
os.environ.setdefault("PYSPARK_DRIVER_PYTHON", sys.executable)
os.environ.setdefault("SPARK_LOCAL_IP", "127.0.0.1")
if not os.environ.get("JAVA_HOME"):
    for jdk_candidate in [
        "/media/omkar/Storage/tools/jdk-21",
        "/usr/lib/jvm/java-21-openjdk-amd64",
    ]:
        if Path(jdk_candidate).is_dir():
            os.environ["JAVA_HOME"] = jdk_candidate
            break
if os.environ.get("JAVA_HOME"):
    java_bin = str(Path(os.environ["JAVA_HOME"]) / "bin")
    current_path = os.environ.get("PATH", "")
    if java_bin not in current_path:
        os.environ["PATH"] = f"{java_bin}:{current_path}"

# Guarantee MPLCONFIGDIR points to Storage temp to avoid root partition warnings
os.environ["MPLCONFIGDIR"] = str(PROJECT_ROOT / "temp" / "cache" / "matplotlib")
(PROJECT_ROOT / "temp" / "cache" / "matplotlib").mkdir(parents=True, exist_ok=True)

import streamlit as st

from dashboard.components.sidebar import render_sidebar
from dashboard.views.about import render_about_page
from dashboard.views.actors import render_actors_page
from dashboard.views.analytics import render_analytics_page
from dashboard.views.directors import render_directors_page
from dashboard.views.model_performance import render_model_performance_page
from dashboard.views.movies import render_movies_page
from dashboard.views.overview import render_overview_page
from dashboard.views.people import render_people_page
from dashboard.views.predictor import render_predictor_page
from dashboard.styles.theme import apply_theme
from dashboard.styles.animations import inject_animations, render_accent_line

# Page configuration
st.set_page_config(
    page_title="MediaMind — Premium Film Intelligence Platform",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Apply global dark Haulix styling
apply_theme()
# Inject cinematic animation system
inject_animations()

# Render persistent sidebar navigation
selected_page = render_sidebar()

# Store selected page in session state for transition system
if st.session_state.get("_mm_nav_page") != selected_page:
    st.session_state["_mm_nav_page"] = selected_page

# Page routing
if selected_page == "Overview":
    render_overview_page()
elif selected_page == "Explore Movies":
    render_movies_page()
elif selected_page == "People & Cast":
    render_people_page()
elif selected_page == "Actors & Actresses":
    render_actors_page()
elif selected_page == "Directors & Writers":
    render_directors_page()
elif selected_page == "Film Analytics":
    render_analytics_page()
elif selected_page == "Success Predictor":
    render_predictor_page()
elif selected_page == "Model Performance":
    render_model_performance_page()
elif selected_page == "About MediaMind":
    render_about_page()
else:
    st.error(f"Page '{selected_page}' not found.")
