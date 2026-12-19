
import pandas as pd
import joblib

from pathlib import Path

from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    f1_score,
    classification_report,
    confusion_matrix,
    precision_recall_fscore_support,
)

ROOT = Path(__file__).resolve().parents[3]

DATA_PATH = ROOT / "ml/data/processed/forecasting_dataset_v2.csv"
MODEL_PATH = ROOT / "ml/models/random_forest_v2.joblib"

df = pd.read_csv(DATA_PATH)

df["DATE"] = pd.to_datetime(df["DATE"])
df["future_DATE"] = pd.to_datetime(df["future_DATE"])

df = df.sort_values("DATE").reset_index(drop=True)

# Reconstruct the original chronological boundaries.
timestamps = pd.Index(sorted(df["DATE"].unique()))

validation_index = int(len(timestamps) * 0.70)
test_index = int(len(timestamps) * 0.85)

test_start = timestamps[test_index]

# Final test data only.
test = df[
    (df["DATE"] >= test_start)
].copy()

FEATURES = [
    "temperature",
    "dew_point_temperature",
    "temperature_dewpoint_spread",
    "relative_humidity",
    "wind_speed",
    "wind_direction_sin",
    "wind_direction_cos",
    "temperature_change_3h",
    "dew_point_temperature_change_3h",
    "relative_humidity_change_3h",
    "wind_speed_change_3h",
    "temperature_dewpoint_spread_change_3h",
]

TARGET = "future_risk_level"
LABELS = ["HIGH", "MODERATE", "LOW"]

X_test = test[FEATURES]
y_test = test[TARGET]

# Load the frozen V2 candidate.
model = joblib.load(MODEL_PATH)

# Evaluate once on the reserved test period.
predictions = model.predict(X_test)

print("=" * 75)
print("FOGGUARD AI - FINAL RANDOM FOREST V2 TEST EVALUATION")
print("=" * 75)

print("\nTEST DATA")
print("-" * 60)
print("Test observations:", len(test))
print("Test start:", test["DATE"].min())
print("Test end:", test["DATE"].max())

print("\nActual class distribution:")
print(y_test.value_counts())

print("\nTEST METRICS")
print("-" * 60)

print("Accuracy:", round(
    accuracy_score(y_test, predictions), 4
))

print("Balanced accuracy:", round(
    balanced_accuracy_score(y_test, predictions), 4
))

print("Macro F1:", round(
    f1_score(
        y_test,
        predictions,
        labels=LABELS,
        average="macro",
        zero_division=0,
    ), 4
))

print("\nCLASSIFICATION REPORT")
print("-" * 60)

print(classification_report(
    y_test,
    predictions,
    labels=LABELS,
    zero_division=0,
))

print("\nCONFUSION MATRIX")
print("-" * 60)
print("Class order:", LABELS)

print(confusion_matrix(
    y_test,
    predictions,
    labels=LABELS,
))

# Explicit high-risk metrics.
precision, recall, f1, support = precision_recall_fscore_support(
    y_test,
    predictions,
    labels=LABELS,
    zero_division=0,
)

print("\nHIGH-RISK DETECTION")
print("-" * 60)
print("High-risk precision:", round(precision[0], 4))
print("High-risk recall:", round(recall[0], 4))
print("High-risk F1:", round(f1[0], 4))
print("Actual high-risk observations:", support[0])

print("\nTEST EVALUATION COMPLETE")
print("Do not tune the model using these test results.")
