
# FogGuard AI — Model Evaluation Report

## 1. Project Overview

**Project:** FogGuard AI  
**Task:** Three-hour-ahead visibility-risk classification  
**Model:** Random Forest Classifier V2  
**Dataset:** NOAA GHCNh historical weather observations  
**Dataset period:** 2021  
**Stations:** Nellore, Trivandrum, Ganganagar  
**Evaluation type:** Chronological holdout test

FogGuard AI uses historical weather observations to classify future visibility conditions into three project-defined risk categories.

## 2. Prediction Objective

The model uses weather observations at time T to predict the visibility-risk category at T + 3 hours.

### Risk categories

| Category | Visibility |
|---|---|
| HIGH | Less than 1 km |
| MODERATE | 1 km to 5 km inclusive |
| LOW | Greater than 5 km |

These thresholds are project-defined categories, not official universal road-safety classifications.

## 3. Model Configuration

**Algorithm:** Random Forest Classifier

**Configuration:**
- Number of estimators: 400
- Maximum depth: 10
- Minimum samples per leaf: 10
- Maximum features: sqrt
- Class weighting: balanced_subsample
- Random state: 42

### Input Features

1. Temperature
2. Dew point temperature
3. Temperature-dewpoint spread
4. Relative humidity
5. Wind speed
6. Wind direction sine
7. Wind direction cosine
8. Temperature change over 3 hours
9. Dew point temperature change over 3 hours
10. Relative humidity change over 3 hours
11. Wind speed change over 3 hours
12. Temperature-dewpoint spread change over 3 hours

Missing values are handled using the model's fitted median imputation pipeline.

## 4. Chronological Data Split

The dataset was divided by time to prevent future observations from entering the training data.

| Dataset | Observations |
|---|---:|
| Training | 6,035 |
| Validation | 1,301 |
| Final Test | 1,304 |

Final test period:

- Start: 2021-11-07 09:00
- End: 2021-12-31 18:00

The test dataset was kept separate from model development and was evaluated after selecting V2 as the primary candidate.

## 5. Final Test Results

| Metric | Score |
|---|---:|
| Accuracy | 0.7960 |
| Balanced Accuracy | 0.6849 |
| Macro F1-score | 0.6242 |

### Classification Report

| Class | Precision | Recall | F1-score | Support |
|---|---:|---:|---:|---:|
| HIGH | 0.28 | 0.61 | 0.39 | 31 |
| MODERATE | 0.86 | 0.87 | 0.86 | 980 |
| LOW | 0.67 | 0.57 | 0.62 | 293 |

### Confusion Matrix

Rows represent actual classes. Columns represent predicted classes.

| Actual / Predicted | HIGH | MODERATE | LOW |
|---|---:|---:|---:|
| HIGH | 19 | 12 | 0 |
| MODERATE | 48 | 851 | 81 |
| LOW | 0 | 125 | 168 |

## 6. HIGH-Risk Detection Analysis

- Actual HIGH observations: 31
- Correctly detected HIGH observations: 19
- Missed HIGH observations: 12
- False HIGH predictions: 48
- HIGH precision: 28.36%
- HIGH recall: 61.29%
- HIGH F1-score: 38.78%

The model detected approximately 61% of the HIGH-risk observations in the test period. However, many predicted HIGH-risk observations were actually MODERATE.

This indicates that the model still produces a substantial number of false HIGH-risk alerts.

## 7. Model Strengths

- Achieved 79.60% overall test accuracy.
- Achieved 68.49% balanced accuracy.
- Detected 19 of 31 HIGH-risk observations.
- Performed strongly on the MODERATE class.
- Used chronological evaluation rather than a random train-test split.
- Used weather observations available at prediction time rather than future measurements.

## 8. Model Limitations

1. The dataset contains only one year of observations.
2. Only three weather stations are represented.
3. All HIGH-risk observations came from Ganganagar.
4. The final test contains only 31 HIGH-risk observations.
5. HIGH-risk precision is low, at 28.36%.
6. Station-level observations do not directly represent road-level visibility.
7. Performance at unseen stations and in future years has not been established.
8. The model has not been validated for operational road-safety decisions.

## 9. Conclusion

Random Forest V2 is a promising experimental baseline for three-hour-ahead visibility-risk classification.

The final test achieved:
- 79.60% accuracy
- 68.49% balanced accuracy
- 62.42% macro F1-score
- 61.29% HIGH-risk recall

The results demonstrate useful predictive patterns in the selected historical dataset. However, the model requires broader multi-year and multi-location validation, particularly for HIGH-risk detection.

**Current status:** Experimental prototype — not approved for real-world road-safety decisions.

## 10. Reproducibility

Model artifact:

`ml/models/random_forest_v2.joblib`

Dataset:

`ml/data/processed/forecasting_dataset_v2.csv`

Evaluation script:

`ml/src/evaluation/evaluate_random_forest_v2_test.py`

The final test results must not be used to tune or select model hyperparameters.
