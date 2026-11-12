"""MediaMind - PySpark MLlib Model Training and Time-Aware Hyperparameter Tuning."""

from __future__ import annotations

import logging
import time
from typing import Any, Dict, List, Tuple

from pyspark.ml.classification import (
    ClassificationModel,
    GBTClassificationModel,
    GBTClassifier,
    LogisticRegression,
    LogisticRegressionModel,
    RandomForestClassificationModel,
    RandomForestClassifier,
)
from pyspark.ml.evaluation import BinaryClassificationEvaluator
from pyspark.sql import DataFrame
from pyspark.sql import functions as F

logger = logging.getLogger(__name__)


def add_class_weights(
    df: DataFrame,
    label_col: str = "label",
    weight_col: str = "class_weight",
) -> Tuple[DataFrame, float, float]:
    """Calculate and attach balanced class weights to the DataFrame.
    
    Formula:
        w_1 = N / (2 * N_1)
        w_0 = N / (2 * N_0)
        
    Ensures that total positive weight equals total negative weight,
    compensating for the severe class imbalance (~1.5% positive).
    """
    counts = df.groupBy(label_col).count().collect()
    n_0 = 0
    n_1 = 0
    for row in counts:
        lbl = float(row[label_col])
        cnt = int(row["count"])
        if lbl == 1.0:
            n_1 = cnt
        elif lbl == 0.0:
            n_0 = cnt

    total = n_0 + n_1
    w_0 = total / (2.0 * n_0) if n_0 > 0 else 1.0
    w_1 = total / (2.0 * n_1) if n_1 > 0 else 1.0

    logger.info(
        "Computed balanced weights: w0=%.4f (N0=%d), w1=%.4f (N1=%d), Ratio=%.2f:1",
        w_0,
        n_0,
        w_1,
        n_1,
        w_1 / w_0 if w_0 > 0 else 0,
    )

    weighted_df = df.withColumn(
        weight_col,
        F.when(F.col(label_col) == 1.0, F.lit(w_1)).otherwise(F.lit(w_0)),
    )
    return weighted_df, w_0, w_1


def split_time_aware_validation(
    train_df: DataFrame,
    val_split_year: int = 2015,
) -> Tuple[DataFrame, DataFrame]:
    """Partition the historical training set into an inner-train and inner-validation set.
    
    - Inner Train: startYear <= val_split_year (historical baseline)
    - Inner Validation: startYear > val_split_year (recent historical validation)
    
    Guarantees that hyperparameter tuning uses out-of-time evaluation without
    ever seeing the final testing dataset (2019-2025).
    """
    inner_train = train_df.filter(F.col("startYear") <= val_split_year)
    inner_val = train_df.filter(F.col("startYear") > val_split_year)

    logger.info(
        "Time-aware validation split (cutoff %d): Inner-Train=%d, Inner-Validation=%d",
        val_split_year,
        inner_train.count(),
        inner_val.count(),
    )
    return inner_train, inner_val


def tune_and_train_logistic_regression(
    train_df: DataFrame,
    features_col: str = "features",
    label_col: str = "label",
    weight_col: str = "class_weight",
    val_split_year: int = 2015,
) -> Tuple[LogisticRegressionModel, Dict[str, Any]]:
    """Tune hyperparameters via time-aware validation and fit final Logistic Regression model."""
    logger.info("=== Tuning & Training Logistic Regression ===")
    start_time = time.time()

    # Time-aware split within training period
    inner_train, inner_val = split_time_aware_validation(train_df, val_split_year=val_split_year)
    inner_train_weighted, _, _ = add_class_weights(inner_train, label_col=label_col, weight_col=weight_col)

    param_grid = [
        {"regParam": 0.01, "elasticNetParam": 0.0},
        {"regParam": 0.05, "elasticNetParam": 0.0},
        {"regParam": 0.01, "elasticNetParam": 0.5},
    ]

    evaluator = BinaryClassificationEvaluator(
        labelCol=label_col,
        rawPredictionCol="rawPrediction",
        metricName="areaUnderPR",
    )

    best_score = -1.0
    best_params = param_grid[0]

    for params in param_grid:
        lr = LogisticRegression(
            featuresCol=features_col,
            labelCol=label_col,
            weightCol=weight_col,
            maxIter=100,
            regParam=params["regParam"],
            elasticNetParam=params["elasticNetParam"],
        )
        model = lr.fit(inner_train_weighted)
        val_preds = model.transform(inner_val)
        pr_auc = evaluator.evaluate(val_preds)
        logger.info("LR candidate %s -> Val PR-AUC: %.4f", params, pr_auc)

        if pr_auc > best_score:
            best_score = pr_auc
            best_params = params

    logger.info("Best Logistic Regression configuration: %s (Val PR-AUC: %.4f)", best_params, best_score)

    # Train final model on full training set with class weights
    full_train_weighted, _, _ = add_class_weights(train_df, label_col=label_col, weight_col=weight_col)
    final_lr = LogisticRegression(
        featuresCol=features_col,
        labelCol=label_col,
        weightCol=weight_col,
        maxIter=100,
        regParam=best_params["regParam"],
        elasticNetParam=best_params["elasticNetParam"],
    )
    final_model = final_lr.fit(full_train_weighted)
    duration = time.time() - start_time
    logger.info("Trained final Logistic Regression in %.2f seconds.", duration)

    config = {
        "model_type": "LogisticRegression",
        "best_params": best_params,
        "val_pr_auc": round(best_score, 5),
        "training_duration_seconds": round(duration, 2),
        "weight_col": weight_col,
    }
    return final_model, config


def tune_and_train_random_forest(
    train_df: DataFrame,
    features_col: str = "features",
    label_col: str = "label",
    weight_col: str = "class_weight",
    val_split_year: int = 2015,
) -> Tuple[RandomForestClassificationModel, Dict[str, Any]]:
    """Tune hyperparameters via time-aware validation and fit final Random Forest model."""
    logger.info("=== Tuning & Training Random Forest Classifier ===")
    start_time = time.time()

    inner_train, inner_val = split_time_aware_validation(train_df, val_split_year=val_split_year)
    inner_train_weighted, _, _ = add_class_weights(inner_train, label_col=label_col, weight_col=weight_col)

    param_grid = [
        {"numTrees": 50, "maxDepth": 6},
        {"numTrees": 80, "maxDepth": 8},
        {"numTrees": 100, "maxDepth": 10},
    ]

    evaluator = BinaryClassificationEvaluator(
        labelCol=label_col,
        rawPredictionCol="rawPrediction",
        metricName="areaUnderPR",
    )

    best_score = -1.0
    best_params = param_grid[0]

    for params in param_grid:
        rf = RandomForestClassifier(
            featuresCol=features_col,
            labelCol=label_col,
            weightCol=weight_col,
            numTrees=params["numTrees"],
            maxDepth=params["maxDepth"],
            seed=42,
        )
        model = rf.fit(inner_train_weighted)
        val_preds = model.transform(inner_val)
        pr_auc = evaluator.evaluate(val_preds)
        logger.info("RF candidate %s -> Val PR-AUC: %.4f", params, pr_auc)

        if pr_auc > best_score:
            best_score = pr_auc
            best_params = params

    logger.info("Best Random Forest configuration: %s (Val PR-AUC: %.4f)", best_params, best_score)

    full_train_weighted, _, _ = add_class_weights(train_df, label_col=label_col, weight_col=weight_col)
    final_rf = RandomForestClassifier(
        featuresCol=features_col,
        labelCol=label_col,
        weightCol=weight_col,
        numTrees=best_params["numTrees"],
        maxDepth=best_params["maxDepth"],
        seed=42,
    )
    final_model = final_rf.fit(full_train_weighted)
    duration = time.time() - start_time
    logger.info("Trained final Random Forest in %.2f seconds.", duration)

    config = {
        "model_type": "RandomForestClassifier",
        "best_params": best_params,
        "val_pr_auc": round(best_score, 5),
        "training_duration_seconds": round(duration, 2),
        "weight_col": weight_col,
    }
    return final_model, config


def tune_and_train_gbt(
    train_df: DataFrame,
    features_col: str = "features",
    label_col: str = "label",
    weight_col: str = "class_weight",
    val_split_year: int = 2015,
) -> Tuple[GBTClassificationModel, Dict[str, Any]]:
    """Tune hyperparameters via time-aware validation and fit final GBT Classifier model."""
    logger.info("=== Tuning & Training Gradient-Boosted Trees (GBT) ===")
    start_time = time.time()

    inner_train, inner_val = split_time_aware_validation(train_df, val_split_year=val_split_year)
    inner_train_weighted, _, _ = add_class_weights(inner_train, label_col=label_col, weight_col=weight_col)

    param_grid = [
        {"maxIter": 30, "maxDepth": 4, "stepSize": 0.1},
        {"maxIter": 50, "maxDepth": 5, "stepSize": 0.1},
    ]

    evaluator = BinaryClassificationEvaluator(
        labelCol=label_col,
        rawPredictionCol="rawPrediction",
        metricName="areaUnderPR",
    )

    best_score = -1.0
    best_params = param_grid[0]

    for params in param_grid:
        gbt = GBTClassifier(
            featuresCol=features_col,
            labelCol=label_col,
            weightCol=weight_col,
            maxIter=params["maxIter"],
            maxDepth=params["maxDepth"],
            stepSize=params["stepSize"],
            seed=42,
        )
        model = gbt.fit(inner_train_weighted)
        val_preds = model.transform(inner_val)
        pr_auc = evaluator.evaluate(val_preds)
        logger.info("GBT candidate %s -> Val PR-AUC: %.4f", params, pr_auc)

        if pr_auc > best_score:
            best_score = pr_auc
            best_params = params

    logger.info("Best GBT configuration: %s (Val PR-AUC: %.4f)", best_params, best_score)

    full_train_weighted, _, _ = add_class_weights(train_df, label_col=label_col, weight_col=weight_col)
    final_gbt = GBTClassifier(
        featuresCol=features_col,
        labelCol=label_col,
        weightCol=weight_col,
        maxIter=best_params["maxIter"],
        maxDepth=best_params["maxDepth"],
        stepSize=best_params["stepSize"],
        seed=42,
    )
    final_model = final_gbt.fit(full_train_weighted)
    duration = time.time() - start_time
    logger.info("Trained final GBT Classifier in %.2f seconds.", duration)

    config = {
        "model_type": "GBTClassifier",
        "best_params": best_params,
        "val_pr_auc": round(best_score, 5),
        "training_duration_seconds": round(duration, 2),
        "weight_col": weight_col,
    }
    return final_model, config


def train_all_models(
    train_df: DataFrame,
    features_col: str = "features",
    label_col: str = "label",
    weight_col: str = "class_weight",
    val_split_year: int = 2015,
) -> Dict[str, Tuple[ClassificationModel, Dict[str, Any]]]:
    """Train and tune Logistic Regression, Random Forest, and GBT Classifier."""
    models: Dict[str, Tuple[ClassificationModel, Dict[str, Any]]] = {}

    lr_model, lr_config = tune_and_train_logistic_regression(
        train_df, features_col=features_col, label_col=label_col, weight_col=weight_col, val_split_year=val_split_year
    )
    models["LogisticRegression"] = (lr_model, lr_config)

    rf_model, rf_config = tune_and_train_random_forest(
        train_df, features_col=features_col, label_col=label_col, weight_col=weight_col, val_split_year=val_split_year
    )
    models["RandomForest"] = (rf_model, rf_config)

    gbt_model, gbt_config = tune_and_train_gbt(
        train_df, features_col=features_col, label_col=label_col, weight_col=weight_col, val_split_year=val_split_year
    )
    models["GBT"] = (gbt_model, gbt_config)

    return models

