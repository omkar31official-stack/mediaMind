"""MediaMind - PySpark MLlib feature preprocessing pipeline."""

from __future__ import annotations

import logging
from typing import List, Tuple

from pyspark.ml import Pipeline, PipelineModel
from pyspark.ml.feature import Imputer, VectorAssembler
from pyspark.sql import DataFrame
from pyspark.sql import functions as F

logger = logging.getLogger(__name__)


def clean_missing_records(df: DataFrame) -> Tuple[DataFrame, int]:
    """Filter records with unrecoverable missing attributes required for chronological modeling.
    
    Specifically, filters rows where 'startYear' is null or invalid (<= 1850 or > 2035),
    as release year is mandatory for temporal ordering and train/test partitioning.
    
    Returns:
        Tuple of (cleaned_df, records_removed_count).
    """
    initial_count = df.count()
    cleaned_df = df.filter(
        F.col("startYear").isNotNull()
        & (F.col("startYear") >= 1850)
        & (F.col("startYear") <= 2035)
    )
    final_count = cleaned_df.count()
    removed_count = initial_count - final_count

    logger.info(
        "Cleaned invalid startYear records: %d removed (%d remaining, %.2f%% kept).",
        removed_count,
        final_count,
        (final_count / initial_count * 100) if initial_count > 0 else 0.0,
    )
    return cleaned_df, removed_count


def build_ml_pipeline(
    feature_cols: List[str],
    runtime_imputation_strategy: str = "median",
    output_vector_col: str = "features",
) -> Tuple[Pipeline, List[str]]:
    """Build a reusable Spark MLlib preprocessing Pipeline.
    
    Stages:
    1. Imputer: Imputes missing 'runtimeMinutes' using the specified strategy
       (median by default), fitted strictly on the training set to prevent leakage.
    2. VectorAssembler: Combines all numerical and binary feature columns into a
       single Vector column ('features') for Spark MLlib classifiers.
    
    Returns:
        Tuple of (unfitted_pipeline, final_vector_input_cols).
    """
    imputed_runtime_col = "runtimeMinutes_imputed"
    stages = []

    # 1. Imputer for runtimeMinutes
    imputer = Imputer(
        inputCols=["runtimeMinutes"],
        outputCols=[imputed_runtime_col],
    ).setStrategy(runtime_imputation_strategy)
    stages.append(imputer)

    # Substitute runtimeMinutes with imputed column for vector assembly
    vector_input_cols = [
        imputed_runtime_col if col == "runtimeMinutes" else col
        for col in feature_cols
    ]

    # 2. VectorAssembler to form ML feature vector
    assembler = VectorAssembler(
        inputCols=vector_input_cols,
        outputCol=output_vector_col,
        handleInvalid="error",
    )
    stages.append(assembler)

    pipeline = Pipeline(stages=stages)
    logger.info(
        "Constructed Spark MLlib Pipeline with %d stages for %d input features.",
        len(stages),
        len(vector_input_cols),
    )
    return pipeline, vector_input_cols


def fit_and_transform_pipeline(
    pipeline: Pipeline,
    train_df: DataFrame,
    test_df: DataFrame | None = None,
) -> Tuple[PipelineModel, DataFrame, DataFrame | None]:
    """Fit the preprocessing pipeline strictly on training data and transform splits.
    
    Ensures that statistical parameters (e.g. median runtime) are learned
    exclusively from train_df, preventing information leakage from the test split.
    
    Returns:
        Tuple of (fitted_pipeline_model, train_transformed, test_transformed_or_None).
    """
    logger.info("Fitting preprocessing pipeline on training dataset (%d records)...", train_df.count())
    model = pipeline.fit(train_df)

    train_transformed = model.transform(train_df)
    test_transformed = model.transform(test_df) if test_df is not None else None

    logger.info("Pipeline transformation complete. 'features' vector generated.")
    return model, train_transformed, test_transformed

