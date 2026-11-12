"""MediaMind - Model Inference Service for Streamlit Predictor."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

import streamlit as st

from src.ingestion.config import MEDIAMIND_HOME, get_spark_session
from src.models.predictor import load_model

logger = logging.getLogger(__name__)

MODEL_PATH = MEDIAMIND_HOME / "models" / "phase4" / "best_model"

# Exact 28 genre feature names matching training vector order
GENRE_COLUMNS = [
    "genre_Action",
    "genre_Adult",
    "genre_Adventure",
    "genre_Animation",
    "genre_Biography",
    "genre_Comedy",
    "genre_Crime",
    "genre_Documentary",
    "genre_Drama",
    "genre_Family",
    "genre_Fantasy",
    "genre_Film_Noir",
    "genre_Game_Show",
    "genre_History",
    "genre_Horror",
    "genre_Music",
    "genre_Musical",
    "genre_Mystery",
    "genre_News",
    "genre_Reality_TV",
    "genre_Romance",
    "genre_Sci_Fi",
    "genre_Sport",
    "genre_Talk_Show",
    "genre_Thriller",
    "genre_War",
    "genre_Western",
    "genre_Unknown",
]

TRAINING_MEDIAN_RUNTIME = 90.0


@st.cache_resource
def get_prediction_spark_session():
    """Build or retrieve a lightweight SparkSession for dashboard inference."""
    spark = get_spark_session(
        app_name="MediaMind-DashboardInference",
        master="local[2]",
        driver_memory="1g",
    )
    spark.sparkContext.setLogLevel("ERROR")
    return spark


@st.cache_resource
def get_champion_model():
    """Load and cache the trained Champion GBT Model."""
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Champion model directory not found at {MODEL_PATH}")
    # Touch spark session first
    get_prediction_spark_session()
    model = load_model("GBT", MODEL_PATH)
    logger.info("Champion GBT model successfully loaded into dashboard memory.")
    return model


def build_feature_vector(
    start_year: int,
    runtime_minutes: Optional[int],
    is_adult: int,
    genres: List[str],
    has_director: int,
    director_count: int,
    has_writer: int,
    writer_count: int,
) -> List[float]:
    """Construct the exact 36-dimensional pre-release feature vector."""
    from pyspark.ml.linalg import Vectors

    # 1. Runtime handling with training median imputation
    if runtime_minutes is None or runtime_minutes <= 0:
        runtime_imputed = TRAINING_MEDIAN_RUNTIME
        runtime_missing = 1.0
    else:
        runtime_imputed = float(runtime_minutes)
        runtime_missing = 0.0

    # 2. Structural numerical features
    base_features = [
        float(start_year),
        runtime_imputed,
        float(is_adult),
        runtime_missing,
        float(has_director),
        float(director_count),
        float(has_writer),
        float(writer_count),
    ]

    # 3. Multi-label binary genre features
    genres_set = {g.strip().lower() for g in genres}
    genre_features = []
    has_any_known_genre = False

    for col in GENRE_COLUMNS:
        if col == "genre_Unknown":
            continue
        genre_name = col.replace("genre_", "").replace("_", "-").lower()
        if genre_name in genres_set:
            genre_features.append(1.0)
            has_any_known_genre = True
        else:
            genre_features.append(0.0)

    # genre_Unknown indicator
    genre_unknown = 0.0 if has_any_known_genre else 1.0
    genre_features.append(genre_unknown)

    # Total: 8 base + 28 genre = 36 features
    full_vector = base_features + genre_features
    assert len(full_vector) == 36, f"Vector dimension error: expected 36, got {len(full_vector)}"
    return full_vector


def predict_single_film(
    start_year: int,
    runtime_minutes: Optional[int],
    is_adult: int,
    genres: List[str],
    has_director: int,
    director_count: int,
    has_writer: int,
    writer_count: int,
) -> Dict[str, Any]:
    """Run real-time inference on pre-release film specifications."""
    from pyspark.ml.linalg import Vectors, VectorUDT
    from pyspark.sql.types import StringType, StructField, StructType

    spark = get_prediction_spark_session()
    model = get_champion_model()

    feature_values = build_feature_vector(
        start_year=start_year,
        runtime_minutes=runtime_minutes,
        is_adult=is_adult,
        genres=genres,
        has_director=has_director,
        director_count=director_count,
        has_writer=has_writer,
        writer_count=writer_count,
    )

    vec = Vectors.dense(feature_values)
    schema = StructType([
        StructField("tconst", StringType(), True),
        StructField("features", VectorUDT(), True),
    ])

    input_df = spark.createDataFrame([("eval_film", vec)], schema=schema)
    prediction_df = model.transform(input_df).select("prediction", "probability")
    row = prediction_df.first()

    pred_class = int(row["prediction"])
    prob_0 = float(row["probability"][0])
    prob_1 = float(row["probability"][1])

    # Qualitative status based on predicted probability
    if prob_1 >= 0.70:
        verdict = "High Success Probability"
        confidence_tag = "Strong Greenlight Signal"
    elif prob_1 >= 0.50:
        verdict = "Moderate Success Probability"
        confidence_tag = "Viable Candidate"
    elif prob_1 >= 0.30:
        verdict = "Selective Niche Potential"
        confidence_tag = "Elevated Risk"
    else:
        verdict = "Low Success Probability"
        confidence_tag = "High Commercial Risk"

    return {
        "predicted_class": pred_class,
        "is_hit": pred_class == 1,
        "hit_probability": round(prob_1, 4),
        "hit_probability_pct": round(prob_1 * 100.0, 1),
        "less_probability_pct": round(prob_0 * 100.0, 1),
        "verdict": verdict,
        "confidence_tag": confidence_tag,
        "features_count": len(feature_values),
        "runtime_imputed_used": runtime_minutes is None or runtime_minutes <= 0,
    }

