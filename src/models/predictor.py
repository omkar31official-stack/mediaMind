"""MediaMind - Model persistence and prediction service."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Optional

from pyspark.ml.classification import (
    ClassificationModel,
    GBTClassificationModel,
    LogisticRegressionModel,
    RandomForestClassificationModel,
)
from pyspark.ml.functions import vector_to_array
from pyspark.sql import DataFrame
from pyspark.sql import functions as F

logger = logging.getLogger(__name__)


def save_model(model: ClassificationModel, path: Path) -> Path:
    """Save a trained Spark MLlib classification model to disk."""
    path.parent.mkdir(parents=True, exist_ok=True)
    logger.info("Saving model to %s...", path)
    model.write().overwrite().save(str(path))
    logger.info("Model successfully saved to %s", path)
    return path


def load_model(model_type: str, path: Path) -> ClassificationModel:
    """Load a trained Spark MLlib model from disk given its model type and directory path."""
    if not path.exists():
        raise FileNotFoundError(f"Model path does not exist: {path}")

    model_type_lower = model_type.lower()
    logger.info("Loading %s model from %s...", model_type, path)

    if "logistic" in model_type_lower:
        model = LogisticRegressionModel.load(str(path))
    elif "random" in model_type_lower or "forest" in model_type_lower or model_type_lower == "rf":
        model = RandomForestClassificationModel.load(str(path))
    elif "gbt" in model_type_lower or "boost" in model_type_lower:
        model = GBTClassificationModel.load(str(path))
    else:
        raise ValueError(
            f"Unsupported model type '{model_type}'. Expected LogisticRegression, RandomForest, or GBT."
        )

    logger.info("Successfully loaded %s model.", model_type)
    return model


def predict(
    model: ClassificationModel,
    df: DataFrame,
    threshold: Optional[float] = None,
) -> DataFrame:
    """Generate predictions on a DataFrame with optional custom probability thresholding."""
    predictions = model.transform(df)

    if threshold is not None and "probability" in predictions.columns:
        logger.info("Applying custom decision threshold: %.3f", threshold)
        prob_1 = vector_to_array(F.col("probability"))[1]
        predictions = predictions.withColumn(
            "prediction",
            F.when(prob_1 >= threshold, F.lit(1.0)).otherwise(F.lit(0.0)),
        )

    return predictions

