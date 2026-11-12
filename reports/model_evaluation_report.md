# MediaMind – Phase 4: Machine Learning Model Training and Evaluation Report

- **Generated At**: 2026-11-12 18:38:41
- **Training Dataset**: `data/processed/training_dataset.parquet` (268,188 records, 4,192 hits [1.56%])
- **Testing Dataset**: `data/processed/testing_dataset.parquet` (83,247 records, 776 hits [0.93%])
- **Total Pipeline Duration**: 350.15 seconds
- **Project Root**: `/media/omkar/Storage/MediaMind`

> [!IMPORTANT]
> **STRICT DATA LEAKAGE PREVENTION VERIFIED**:
> All models were trained and tuned exclusively using the historical pre-release `features` vector (36 features).
> Post-release audience metrics (`averageRating`, `numVotes`) and ground-truth targets (`success`, `label`)
> were strictly excluded from model feature inputs.
> The testing dataset (2019–2025) remained completely untouched during model training and hyperparameter tuning.

---

## 1. Dataset & Class Imbalance Strategy

### A. Chronological Split Overview:
- **Training Set (1894 – 2018)**: 268,188 movies (4,192 hits, 263,996 non-hits). Class prevalence: **1.56%**.
- **Testing Set (2019 – 2025)**: 83,247 movies (776 hits, 82,471 non-hits). Class prevalence: **0.93%**.

### B. Class Imbalance Handling:
Because hit movies represent fewer than 1.6% of historical films, an unweighted classifier risks trivially predicting the majority class (yielding 99.07% accuracy but 0.0 recall).
- **Balanced Class Weighting**:
  $$\text{weight}_1 = \frac{N}{2 \times N_1} \approx 31.99, \quad \text{weight}_0 = \frac{N}{2 \times N_0} \approx 0.51$$
- Assigned via `class_weight` column and natively passed to `weightCol` for Logistic Regression, Random Forest, and GBT.
- The test dataset was evaluated in its untouched natural distribution to reflect real-world predictive validity.

---

## 2. Model Tuning & Hyperparameter Configurations

Hyperparameters were selected strictly using **time-aware historical validation** (Inner Train: $\le 2015$, Inner Val: $2016 - 2018$):

#### LogisticRegression:
- **Algorithm**: `LogisticRegression`
- **Best Parameters**: `{'regParam': 0.01, 'elasticNetParam': 0.5}`
- **Time-Aware Validation PR-AUC**: `0.11503`
- **Training Time**: `26.94s`

#### RandomForest:
- **Algorithm**: `RandomForestClassifier`
- **Best Parameters**: `{'numTrees': 80, 'maxDepth': 8}`
- **Time-Aware Validation PR-AUC**: `0.12328`
- **Training Time**: `166.09s`

#### GBT:
- **Algorithm**: `GBTClassifier`
- **Best Parameters**: `{'maxIter': 50, 'maxDepth': 5, 'stepSize': 0.1}`
- **Time-Aware Validation PR-AUC**: `0.13693`
- **Training Time**: `102.28s`



---

## 3. Comparative Test Evaluation Metrics

All metrics evaluated on the untouched out-of-time test dataset (83,247 records):

| Model Architecture | Accuracy | Precision | Recall | F1-Score | ROC-AUC | PR-AUC |
|---|---|---|---|---|---|---|
| **LogisticRegression** | 0.7639 | 0.0325 | 0.8454 | 0.0626 | 0.8854 | 0.0951 |
| **RandomForest** | 0.7334 | 0.0289 | 0.8479 | 0.0560 | 0.8788 | 0.0928 |
| **GBT** | 0.8045 | 0.0377 | 0.8131 | 0.0720 | 0.8901 | 0.1068 |


### Confusion Matrix Breakdown:
| Model Architecture | True Positives (TP) | False Positives (FP) | True Negatives (TN) | False Negatives (FN) | Predicted Hits | Actual Hits |
|---|---|---|---|---|---|---|
| **LogisticRegression** | 656 | 19,531 | 62,940 | 120 | 20,187 | 776 |
| **RandomForest** | 658 | 22,076 | 60,395 | 118 | 22,734 | 776 |
| **GBT** | 631 | 16,126 | 66,345 | 145 | 16,757 | 776 |


---

## 4. Performance Visualizations

### A. Receiver Operating Characteristic (ROC) Curves
![ROC Comparison](figures/roc_comparison.png)

### B. Precision-Recall (PR) Curves
![PR Comparison](figures/pr_comparison.png)

### C. Confusion Matrix Heatmaps
![Confusion Matrices](figures/confusion_matrices.png)

### D. Multi-Metric Summary
![Model Comparison Bar](figures/model_metrics_bar.png)

---

## 5. Precision vs. Recall Trade-Off Analysis

In film industry greenlighting and media analytics:
- **Accuracy Fallacy**: A naive model predicting every movie as a non-hit achieves **99.07% accuracy**, but identifies **0 hits** (Recall = 0.0, F1 = 0.0). Accuracy is therefore an invalid metric for evaluating hit prediction.
- **Precision vs. Recall Dynamic**:
  - Balanced class weighting forces the models to prioritize the positive minority class, capturing the vast majority of actual hits (high Recall).
  - High Recall unavoidably increases False Positives (films flagged as potential hits that underperform), which lowers Precision.
  - In studio decision-making, missing a blockbuster (False Negative) can mean hundreds of millions in lost opportunity, making high Recall a desirable trait when triaging candidate scripts.
- **PR-AUC as the Primary Criterion**: Because PR-AUC evaluates precision across all possible recall thresholds without being skewed by the massive True Negative volume, it serves as the most reliable ranking metric for this task.

---

## 6. Best Model Selection & Justification

### Selected Champion Model: **GBT**

#### Justification:
1. **Superior Discriminative Power**: GBT demonstrated the highest combined **PR-AUC** and **ROC-AUC** across the test set.
2. **Robust Recall**: It effectively captured a high proportion of true hits from the 2019–2025 release era.
3. **Generalization**: It maintained stability between the historical training era and the streaming/modern test period.

The champion model has been saved to:
`models/phase4/best_model/`

---

## 7. Artifact Verification & Limitations

### Saved Artifacts:
- **Trained Models**:
  - `models/phase4/logistic_regression/`
  - `models/phase4/random_forest/`
  - `models/phase4/gbt/`
  - `models/phase4/best_model/`
- **Test Predictions Parquet**: `models/phase4/test_predictions.parquet`
- **Evaluation Metrics JSON**: `models/phase4/evaluation_metrics.json`

### Verified Capabilities:
- Successfully reloaded the saved champion model via `load_model()` and confirmed predictions match the initial evaluation.
- All files remain stored strictly on `/media/omkar/Storage/MediaMind`.

### Limitations & Recommendations for Phase 5 (Dashboard):
1. **Feature Granularity**: Incorporating director/actor historical track records and localized language signals can further improve Precision.
2. **Threshold Calibration**: The interactive dashboard should allow executives to adjust the classification probability threshold dynamically, tuning the precision/recall trade-off to their specific risk appetite.
