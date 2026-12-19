
# FogGuard AI — Model Card

## 1. Model Identity

| Field | Description |
|---|---|
| Project | FogGuard AI |
| Model name | Random Forest V2 |
| Model type | Supervised classification |
| Algorithm | Random Forest Classifier |
| Prediction task | Three-hour-ahead visibility-risk classification |
| Framework | Scikit-learn |
| Model artifact | `ml/models/random_forest_v2.joblib` |
| Current status | Experimental prototype |

## 2. Intended Purpose

FogGuard AI is an experimental machine learning system that analyzes historical weather observations to estimate the visibility-risk category three hours ahead.

Its purpose is to demonstrate how weather-related variables can be used for visibility-risk classification.

It is intended for:
- Educational demonstrations.
- Machine learning experimentation.
- Weather-data analysis.
- Prototype visibility-risk dashboards.

It is not intended to replace official meteorological warnings or road-safety systems.

## 3. Data Provenance

**Dataset source:** NOAA Global Historical Climatological Network hourly (GHCNh).

**Observation period:** 2021.

**Weather stations:**
- Nellore, India.
- Trivandrum, India.
- Ganganagar, India.

**Original combined observations:** 8,685.

**Forecasting observations:** 8,646.

The forecasting dataset uses weather measurements at time T and the visibility-risk category at T + 3 hours.

## 4. Prediction Classes

The project defines three visibility-risk categories:

| Class | Visibility range |
|---|---|
| HIGH | Less than 1 km |
| MODERATE | 1–5 km inclusive |
| LOW | Greater than 5 km |

These are project-defined thresholds. They should not be interpreted as official universal road-safety standards.

## 5. Model Inputs

The model uses 12 input features:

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

Actual future visibility is used to construct the training target. It is not an input feature.

Present-weather fog codes are not used as model inputs.

## 6. Model Configuration

| Parameter | Value |
|---|---|
| Algorithm | Random Forest |
| Trees | 400 |
| Maximum depth | 10 |
| Minimum samples per leaf | 10 |
| Maximum features | sqrt |
| Class weighting | balanced_subsample |
| Random state | 42 |

Missing feature values are handled using median imputation in the fitted model pipeline.

## 7. Evaluation Results

Final chronological test results:

| Metric | Result |
|---|---:|
| Accuracy | 79.60% |
| Balanced accuracy | 68.49% |
| Macro F1 | 62.42% |

### Class-wise results

| Class | Precision | Recall | F1 |
|---|---:|---:|---:|
| HIGH | 28.36% | 61.29% | 38.78% |
| MODERATE | 86% | 87% | 86% |
| LOW | 67% | 57% | 62% |

The final test included 1,304 observations, including 31 HIGH-risk observations.

## 8. Known Limitations

- Training data covers only 2021.
- Only three weather stations are represented.
- All observed HIGH-risk examples came from Ganganagar.
- The test set contains only 31 HIGH-risk observations.
- HIGH-risk precision is only 28.36%, indicating substantial false alerts.
- Weather-station visibility is not equivalent to road-level visibility.
- Performance at unseen locations has not been established.
- Performance across multiple years and different weather seasons has not been established.
- The model has not undergone real-world operational validation.

## 9. Responsible Use

FogGuard AI must be treated as an experimental decision-support prototype.

Users must not:
- Treat predictions as guaranteed weather conditions.
- Use predictions as the sole basis for driving decisions.
- Assume the model is validated for every Indian location.
- Replace official weather alerts or local authorities' guidance with model outputs.

The interface should communicate uncertainty and clearly identify predictions as experimental.

## 10. Future Improvements

- Collect multiple years of historical weather observations.
- Add more geographically diverse weather stations.
- Validate performance on completely unseen stations.
- Improve HIGH-risk detection and reduce false alerts.
- Investigate probability calibration.
- Evaluate performance across seasons.
- Compare additional classification algorithms.
- Conduct independent validation before any real-world deployment.

## 11. Final Status

**Model:** Random Forest V2

**Status:** Experimental prototype.

**Evaluation:** Chronological holdout test completed.

**Production readiness:** Not established.

**Road-safety validation:** Not performed.
