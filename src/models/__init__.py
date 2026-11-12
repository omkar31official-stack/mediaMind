"""MediaMind - Machine Learning Modeling Module."""

from src.models.evaluator import (
    compute_confusion_matrix_elements,
    evaluate_model_predictions,
    extract_probabilities_and_labels,
    plot_confusion_matrices,
    plot_model_metrics_bar,
    plot_pr_comparison,
    plot_roc_comparison,
)
from src.models.model_comparison import run_model_training_and_evaluation
from src.models.predictor import load_model, predict, save_model
from src.models.trainer import (
    add_class_weights,
    split_time_aware_validation,
    train_all_models,
    tune_and_train_gbt,
    tune_and_train_logistic_regression,
    tune_and_train_random_forest,
)

__all__ = [
    "compute_confusion_matrix_elements",
    "evaluate_model_predictions",
    "extract_probabilities_and_labels",
    "plot_roc_comparison",
    "plot_pr_comparison",
    "plot_confusion_matrices",
    "plot_model_metrics_bar",
    "add_class_weights",
    "split_time_aware_validation",
    "tune_and_train_logistic_regression",
    "tune_and_train_random_forest",
    "tune_and_train_gbt",
    "train_all_models",
    "save_model",
    "load_model",
    "predict",
    "run_model_training_and_evaluation",
]

