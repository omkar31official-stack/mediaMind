"""MediaMind - MLlib Model Evaluation and Metrics Engine."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, Dict, List, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from pyspark.ml.evaluation import BinaryClassificationEvaluator, MulticlassClassificationEvaluator
from pyspark.ml.functions import vector_to_array
from pyspark.sql import DataFrame
from pyspark.sql import functions as F
from sklearn.metrics import precision_recall_curve, roc_curve

logger = logging.getLogger(__name__)

# Configure visualization styling
sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams["font.sans-serif"] = "DejaVu Sans"
plt.rcParams["axes.edgecolor"] = "#cccccc"
plt.rcParams["axes.linewidth"] = 0.8


def compute_confusion_matrix_elements(
    predictions: DataFrame,
    label_col: str = "label",
    prediction_col: str = "prediction",
) -> Dict[str, int]:
    """Compute TP, FP, TN, FN in a single Spark aggregation scan."""
    grouped = (
        predictions.groupBy(label_col, prediction_col)
        .count()
        .collect()
    )

    counts = {(0.0, 0.0): 0, (0.0, 1.0): 0, (1.0, 0.0): 0, (1.0, 1.0): 0}
    for row in grouped:
        lbl = float(row[label_col])
        pred = float(row[prediction_col])
        counts[(lbl, pred)] = int(row["count"])

    tn = counts[(0.0, 0.0)]
    fp = counts[(0.0, 1.0)]
    fn = counts[(1.0, 0.0)]
    tp = counts[(1.0, 1.0)]

    return {
        "tp": tp,
        "fp": fp,
        "tn": tn,
        "fn": fn,
        "actual_positive": tp + fn,
        "actual_negative": tn + fp,
        "predicted_positive": tp + fp,
        "predicted_negative": tn + fn,
        "total": tp + fp + tn + fn,
    }


def evaluate_model_predictions(
    predictions: DataFrame,
    model_name: str,
    label_col: str = "label",
    prediction_col: str = "prediction",
    raw_prediction_col: str = "rawPrediction",
    probability_col: str = "probability",
) -> Dict[str, Any]:
    """Compute comprehensive classification metrics for a model's test predictions.
    
    Metrics include:
    - Confusion Matrix (TP, FP, TN, FN)
    - Accuracy, Precision, Recall, F1-Score
    - ROC-AUC and PR-AUC
    """
    logger.info("Evaluating predictions for %s...", model_name)
    cm = compute_confusion_matrix_elements(predictions, label_col=label_col, prediction_col=prediction_col)

    total = cm["total"]
    tp = cm["tp"]
    fp = cm["fp"]
    tn = cm["tn"]
    fn = cm["fn"]

    accuracy = (tp + tn) / total if total > 0 else 0.0
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1_score = (
        2.0 * (precision * recall) / (precision + recall)
        if (precision + recall) > 0
        else 0.0
    )

    # ROC-AUC and PR-AUC via Spark MLlib Evaluator
    evaluator_roc = BinaryClassificationEvaluator(
        labelCol=label_col,
        rawPredictionCol=raw_prediction_col if raw_prediction_col in predictions.columns else probability_col,
        metricName="areaUnderROC",
    )
    evaluator_pr = BinaryClassificationEvaluator(
        labelCol=label_col,
        rawPredictionCol=raw_prediction_col if raw_prediction_col in predictions.columns else probability_col,
        metricName="areaUnderPR",
    )

    roc_auc = float(evaluator_roc.evaluate(predictions))
    pr_auc = float(evaluator_pr.evaluate(predictions))

    metrics = {
        "model_name": model_name,
        "total_records": total,
        "tp": tp,
        "fp": fp,
        "tn": tn,
        "fn": fn,
        "accuracy": round(accuracy, 5),
        "precision": round(precision, 5),
        "recall": round(recall, 5),
        "f1_score": round(f1_score, 5),
        "roc_auc": round(roc_auc, 5),
        "pr_auc": round(pr_auc, 5),
        "actual_positive": cm["actual_positive"],
        "actual_negative": cm["actual_negative"],
        "predicted_positive": cm["predicted_positive"],
        "predicted_negative": cm["predicted_negative"],
    }

    logger.info(
        "[%s] Acc: %.4f | Prec: %.4f | Rec: %.4f | F1: %.4f | ROC-AUC: %.4f | PR-AUC: %.4f | TP: %d, FP: %d, TN: %d, FN: %d",
        model_name,
        accuracy,
        precision,
        recall,
        f1_score,
        roc_auc,
        pr_auc,
        tp,
        fp,
        tn,
        fn,
    )
    return metrics


def extract_probabilities_and_labels(
    predictions: DataFrame,
    label_col: str = "label",
    probability_col: str = "probability",
) -> Tuple[np.ndarray, np.ndarray]:
    """Extract 1D numpy arrays of positive class probabilities and ground truth labels.
    
    Used strictly for generating high-resolution ROC and PR curves.
    """
    df_prob = predictions.select(
        vector_to_array(F.col(probability_col))[1].alias("prob_1"),
        F.col(label_col).cast("double").alias("true_label"),
    )
    pdf = df_prob.toPandas()
    y_score = pdf["prob_1"].to_numpy()
    y_true = pdf["true_label"].to_numpy()
    return y_score, y_true


# --- Visualization Routines ---

def plot_roc_comparison(
    models_data: Dict[str, Tuple[np.ndarray, np.ndarray, float]],
    output_dir: Path,
) -> Path:
    """Plot comparative ROC curves for all evaluated models."""
    dest = output_dir / "roc_comparison.png"
    fig, ax = plt.subplots(figsize=(9, 7))

    colors = ["#2980b9", "#27ae60", "#e67e22", "#8e44ad"]
    for i, (name, (y_score, y_true, auc)) in enumerate(models_data.items()):
        fpr, tpr, _ = roc_curve(y_true, y_score)
        ax.plot(
            fpr,
            tpr,
            label=f"{name} (ROC-AUC = {auc:.4f})",
            linewidth=2.2,
            color=colors[i % len(colors)],
        )

    ax.plot([0, 1], [0, 1], color="#7f8c8d", linestyle="--", linewidth=1.5, label="Random Guess (0.5000)")
    ax.set_xlabel("False Positive Rate (1 - Specificity)", fontsize=11, fontweight="bold")
    ax.set_ylabel("True Positive Rate (Recall / Sensitivity)", fontsize=11, fontweight="bold")
    ax.set_title("Receiver Operating Characteristic (ROC) Comparison", fontsize=14, fontweight="bold", pad=15)
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(-0.02, 1.02)
    ax.legend(loc="lower right", frameon=True, fontsize=10)

    try:
        fig.tight_layout()
    except Exception:
        pass
    fig.savefig(dest, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return dest


def plot_pr_comparison(
    models_data: Dict[str, Tuple[np.ndarray, np.ndarray, float]],
    output_dir: Path,
    baseline_prevalence: float = 0.0093,
) -> Path:
    """Plot comparative Precision-Recall curves for all evaluated models."""
    dest = output_dir / "pr_comparison.png"
    fig, ax = plt.subplots(figsize=(9, 7))

    colors = ["#2980b9", "#27ae60", "#e67e22", "#8e44ad"]
    for i, (name, (y_score, y_true, auc)) in enumerate(models_data.items()):
        prec, rec, _ = precision_recall_curve(y_true, y_score)
        ax.plot(
            rec,
            prec,
            label=f"{name} (PR-AUC = {auc:.4f})",
            linewidth=2.2,
            color=colors[i % len(colors)],
        )

    ax.axhline(
        baseline_prevalence,
        color="#7f8c8d",
        linestyle="--",
        linewidth=1.5,
        label=f"Baseline Prevalence ({baseline_prevalence*100:.2f}%)",
    )
    ax.set_xlabel("Recall", fontsize=11, fontweight="bold")
    ax.set_ylabel("Precision", fontsize=11, fontweight="bold")
    ax.set_title("Precision-Recall (PR) Curve Comparison (Imbalanced Target)", fontsize=14, fontweight="bold", pad=15)
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(-0.02, 1.02)
    ax.legend(loc="upper right", frameon=True, fontsize=10)

    try:
        fig.tight_layout()
    except Exception:
        pass
    fig.savefig(dest, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return dest


def plot_confusion_matrices(
    all_metrics: List[Dict[str, Any]],
    output_dir: Path,
) -> Path:
    """Plot side-by-side heatmaps of confusion matrices for all models."""
    dest = output_dir / "confusion_matrices.png"
    n_models = len(all_metrics)
    fig, axes = plt.subplots(1, n_models, figsize=(5 * n_models, 4.5))
    if n_models == 1:
        axes = [axes]

    for ax, m in zip(axes, all_metrics):
        cm_data = np.array([
            [m["tn"], m["fp"]],
            [m["fn"], m["tp"]]
        ])
        sns.heatmap(
            cm_data,
            annot=True,
            fmt="d",
            cmap="Blues",
            cbar=False,
            ax=ax,
            xticklabels=["Pred: Less (0)", "Pred: Hit (1)"],
            yticklabels=["True: Less (0)", "True: Hit (1)"],
            annot_kws={"size": 11, "weight": "bold"},
        )
        ax.set_title(f"{m['model_name']}\n(F1: {m['f1_score']:.4f})", fontsize=12, fontweight="bold", pad=10)

    try:
        fig.tight_layout()
    except Exception:
        pass
    fig.savefig(dest, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return dest


def plot_model_metrics_bar(
    all_metrics: List[Dict[str, Any]],
    output_dir: Path,
) -> Path:
    """Plot bar chart comparing PR-AUC, ROC-AUC, F1, Precision, and Recall across models."""
    dest = output_dir / "model_metrics_bar.png"
    df = pd.DataFrame(all_metrics)

    metrics_to_plot = ["roc_auc", "pr_auc", "f1_score", "precision", "recall"]
    metric_labels = ["ROC-AUC", "PR-AUC", "F1-Score", "Precision", "Recall"]

    melted = df.melt(
        id_vars=["model_name"],
        value_vars=metrics_to_plot,
        var_name="Metric",
        value_name="Score",
    )
    metric_map = dict(zip(metrics_to_plot, metric_labels))
    melted["Metric"] = melted["Metric"].map(metric_map)

    fig, ax = plt.subplots(figsize=(11, 6))
    bar_plot = sns.barplot(
        data=melted,
        x="Metric",
        y="Score",
        hue="model_name",
        palette="viridis",
        ax=ax,
    )

    ax.set_xlabel("Evaluation Metric", fontsize=11, fontweight="bold")
    ax.set_ylabel("Score", fontsize=11, fontweight="bold")
    ax.set_title("Performance Comparison Across Evaluated Classifiers", fontsize=14, fontweight="bold", pad=15)
    ax.set_ylim(0, 1.05)
    ax.legend(title="Model", frameon=True)

    # Annotate values
    for p in bar_plot.patches:
        h = p.get_height()
        if not np.isnan(h) and h > 0:
            ax.annotate(
                f"{h:.3f}",
                (p.get_x() + p.get_width() / 2.0, h),
                ha="center",
                va="bottom",
                fontsize=8.5,
                xytext=(0, 3),
                textcoords="offset points",
                fontweight="bold",
            )

    try:
        fig.tight_layout()
    except Exception:
        pass
    fig.savefig(dest, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return dest

