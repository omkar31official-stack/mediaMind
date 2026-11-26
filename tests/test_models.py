"""MediaMind - Unit tests for Phase 4 Machine Learning Modeling & Evaluation."""

from __future__ import annotations

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import numpy as np
from pyspark.ml.linalg import Vectors, VectorUDT
from pyspark.sql.types import (
    DoubleType,
    IntegerType,
    StringType,
    StructField,
    StructType,
)

from src.ingestion.config import get_spark_session
from src.models.evaluator import (
    compute_confusion_matrix_elements,
    evaluate_model_predictions,
    plot_confusion_matrices,
    plot_model_metrics_bar,
    plot_pr_comparison,
    plot_roc_comparison,
)
from src.models.predictor import load_model, predict, save_model
from src.models.trainer import (
    add_class_weights,
    split_time_aware_validation,
    tune_and_train_gbt,
    tune_and_train_logistic_regression,
    tune_and_train_random_forest,
)


class TestModelsModule(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.spark = get_spark_session(
            app_name="MediaMind-Models-Test",
            master="local[2]",
            driver_memory="1g",
        )
        cls.temp_dir = Path(tempfile.mkdtemp(prefix="mediamind_models_test_"))

        # Synthetic dataset with features vector of length 5
        rows = [
            ("tt01", 2010, 1.0, Vectors.dense([1.0, 120.0, 1.0, 8.0, 1.0])),
            ("tt02", 2012, 0.0, Vectors.dense([0.0, 90.0, 0.0, 5.0, 0.0])),
            ("tt03", 2014, 0.0, Vectors.dense([0.0, 95.0, 1.0, 4.5, 0.0])),
            ("tt04", 2016, 1.0, Vectors.dense([1.0, 130.0, 1.0, 8.5, 1.0])),
            ("tt05", 2017, 0.0, Vectors.dense([0.0, 85.0, 0.0, 5.2, 0.0])),
            ("tt06", 2018, 0.0, Vectors.dense([0.0, 100.0, 0.0, 6.0, 0.0])),
            ("tt07", 2018, 1.0, Vectors.dense([1.0, 140.0, 1.0, 7.8, 1.0])),
            ("tt08", 2020, 0.0, Vectors.dense([0.0, 75.0, 0.0, 4.0, 0.0])),
            ("tt09", 2021, 1.0, Vectors.dense([1.0, 115.0, 1.0, 8.1, 1.0])),
            ("tt10", 2022, 0.0, Vectors.dense([0.0, 92.0, 0.0, 5.5, 0.0])),
        ]

        schema = StructType([
            StructField("tconst", StringType(), True),
            StructField("startYear", IntegerType(), True),
            StructField("label", DoubleType(), True),
            StructField("features", VectorUDT(), True),
        ])
        cls.df = cls.spark.createDataFrame(rows, schema=schema)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.spark.stop()
        if cls.temp_dir.exists():
            shutil.rmtree(cls.temp_dir, ignore_errors=True)

    def test_add_class_weights(self) -> None:
        """Verify that balanced class weights are computed accurately."""
        weighted_df, w0, w1 = add_class_weights(self.df, label_col="label", weight_col="class_weight")
        self.assertIn("class_weight", weighted_df.columns)
        # In our dataset: 4 positives, 6 negatives, total 10
        # w0 = 10 / (2*6) = 10/12 = 0.8333, w1 = 10 / (2*4) = 1.25
        self.assertAlmostEqual(w0, 10.0 / 12.0, places=3)
        self.assertAlmostEqual(w1, 10.0 / 8.0, places=3)

    def test_split_time_aware_validation(self) -> None:
        """Verify chronological inner validation split."""
        inner_train, inner_val = split_time_aware_validation(self.df, val_split_year=2016)
        train_max = inner_train.agg({"startYear": "max"}).first()[0]
        val_min = inner_val.agg({"startYear": "min"}).first()[0]

        self.assertLessEqual(train_max, 2016)
        self.assertGreater(val_min, 2016)
        self.assertEqual(inner_train.count() + inner_val.count(), self.df.count())

    def test_confusion_matrix_elements(self) -> None:
        """Verify confusion matrix counting logic."""
        # Create a mock predictions DataFrame
        mock_rows = [
            (1.0, 1.0),  # TP
            (1.0, 0.0),  # FN
            (0.0, 1.0),  # FP
            (0.0, 0.0),  # TN
            (0.0, 0.0),  # TN
        ]
        mock_schema = StructType([
            StructField("label", DoubleType(), True),
            StructField("prediction", DoubleType(), True),
        ])
        mock_df = self.spark.createDataFrame(mock_rows, schema=mock_schema)
        cm = compute_confusion_matrix_elements(mock_df)

        self.assertEqual(cm["tp"], 1)
        self.assertEqual(cm["fn"], 1)
        self.assertEqual(cm["fp"], 1)
        self.assertEqual(cm["tn"], 2)
        self.assertEqual(cm["total"], 5)
        self.a[5] Streamlit documentation: docs.streamlit.io

[6] IMDb non-commercial datasets: datasets.imdbws.com

[7] TMDB developer documentation: developer.themoviedb.org/docs

[8] Kaggle datasets: kaggle.com/datasetsssertEqual(cm["actual_positive"], 2)

    def test_train_and_evaluate_logistic_regression(self) -> None:
        """Verify Logistic Regression training, tuning, and evaluation."""
        train_df = self.df.filter("startYear <= 2018")
        test_df = self.df.filter("startYear > 2018")

        model, config = tune_and_train_logistic_regression(
            train_df=train_df,
            features_col="features",
            label_col="label",
            val_split_year=2014,
        )
        self.assertIsNotNone(model)
        self.assertEqual(config["model_type"], "LogisticRegression")

        preds = predict(model, test_df)
        self.assertIn("prediction", preds.columns)
        self.assertIn("probability", preds.columns)

        metrics = evaluate_model_predictions(preds, model_name="TestLR")
        self.assertGreaterEqual(metrics["accuracy"], 0.0)
        self.assertLessEqual(metrics["accuracy"], 1.0)
        self.assertGreaterEqual(metrics["roc_auc"], 0.0)

    def test_train_random_forest(self) -> None:
        """Verify Random Forest training and prediction."""
        train_df = self.df.filter("startYear <= 2018")
        test_df = self.df.filter("startYear > 2018")

        model, config = tune_and_train_random_forest(
            train_df=train_df,
            features_col="features",
            label_col="label",
            val_split_year=2014,
        )
        self.assertIsNotNone(model)
        self.assertEqual(config["model_type"], "RandomForestClassifier")

        preds = predict(model, test_df)
        metrics = evaluate_model_predictions(preds, model_name="TestRF")
        self.assertIn("f1_score", metrics)

    def test_train_gbt(self) -> None:
        """Verify GBT Classifier training and prediction."""
        train_df = self.df.filter("startYear <= 2018")
        test_df = self.df.filter("startYear > 2018")

        model, config = tune_and_train_gbt(
            train_df=train_df,
            features_col="features",
            label_col="label",
            val_split_year=2014,
        )
        self.assertIsNotNone(model)
        self.assertEqual(config["model_type"], "GBTClassifier")

        preds = predict(model, test_df)
        metrics = evaluate_model_predictions(preds, model_name="TestGBT")
        self.assertIn("pr_auc", metrics)

    def test_model_save_and_reload(self) -> None:
        """Verify model persistence to disk and reloading."""
        train_df = self.df.filter("startYear <= 2018")
        test_df = self.df.filter("startYear > 2018")

        model, _ = tune_and_train_logistic_regression(train_df, val_split_year=2014)
        save_path = self.temp_dir / "saved_test_lr"
        save_model(model, save_path)

        reloaded = load_model("LogisticRegression", save_path)
        preds_orig = model.transform(test_df).select("prediction").collect()
        preds_reloaded = reloaded.transform(test_df).select("prediction").collect()

        self.assertEqual([r["prediction"] for r in preds_orig], [r["prediction"] for r in preds_reloaded])

    def test_custom_threshold_prediction(self) -> None:
        """Verify that custom decision thresholds alter prediction binary output."""
        train_df = self.df.filter("startYear <= 2018")
        test_df = self.df.filter("startYear > 2018")

        model, _ = tune_and_train_logistic_regression(train_df, val_split_year=2014)
        preds_low = predict(model, test_df, threshold=0.01)
        preds_high = predict(model, test_df, threshold=0.99)

        pos_low = preds_low.filter("prediction = 1.0").count()
        pos_high = preds_high.filter("prediction = 1.0").count()
        self.assertGreaterEqual(pos_low, pos_high)

    def test_visualization_generation(self) -> None:
        """Verify that visualization functions render without errors."""
        fig_dir = self.temp_dir / "test_figures"
        fig_dir.mkdir(parents=True, exist_ok=True)

        y_score = np.array([0.1, 0.4, 0.8, 0.9, 0.2, 0.7])
        y_true = np.array([0.0, 0.0, 1.0, 1.0, 0.0, 1.0])

        curve_data = {"ModelA": (y_score, y_true, 0.85)}
        metrics_list = [{
            "model_name": "ModelA",
            "tp": 3, "fp": 1, "tn": 2, "fn": 0,
            "accuracy": 0.833, "precision": 0.75, "recall": 1.0, "f1_score": 0.857,
            "roc_auc": 0.85, "pr_auc": 0.80,
            "actual_positive": 3, "actual_negative": 3, "predicted_positive": 4, "predicted_negative": 2,
        }]

        p_roc = plot_roc_comparison(curve_data, fig_dir)
        p_pr = plot_pr_comparison(curve_data, fig_dir, baseline_prevalence=0.5)
        p_cm = plot_confusion_matrices(metrics_list, fig_dir)
        p_bar = plot_model_metrics_bar(metrics_list, fig_dir)

        self.assertTrue(p_roc.exists())
        self.assertTrue(p_pr.exists())
        self.assertTrue(p_cm.exists())
        self.assertTrue(p_bar.exists())


if __name__ == "__main__":
    unittest.main()

