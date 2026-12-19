
import pandas as pd
import joblib

from pathlib import Path

from sklearn.dummy import DummyClassifier
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    f1_score,
    classification_report,
    confusion_matrix,
)

ROOT = Path(__file__).resolve().parents[3]

DATA_PATH = ROOT / "ml/data/processed/forecasting_dataset_3h.csv"
MODEL_PATH = ROOT / "ml/models/random_forest_baseline.joblib"

df = pd.read_csv(DATA_PATH)

df["DATE"] = pd.to_datetime(df["DATE"])
df["future_DATE"] = pd.to_datetime(df["future_DATE"])

df = df.sort_values("DATE").reset_index(drop=True)

timestamps = pd.Index(sorted(df["DATE"].unique()))

validation_index = int(len(timestamps) * 0.70)
test_index = int(len(timestamps) * 0.85)

validation_start = timestamps[validation_index]
test_start = timestamps[test_index]

validation = df[
    (df["DATE"] >= validation_start)
    & (df["DATE"] < test_start)
    & (df["future_DATE"] < test_start)
].copy()

FEATURES = [
    "temperature",
    "dew_point_temperature",
    "temperature_dewpoint_spread",
    "relative_humidity",
    "wind_speed",
    "wind_direction_sin",
    "wind_direction_cos",
]

TARGET = "future_risk_level"
LABELS = ["HIGH", "MODERATE", "LOW"]

X_val = validation[FEATURES]
y_val = validation[TARGET]

# Load the already-trained Random Forest.
rf_model = joblib.load(MODEL_PATH)
rf_predictions = rf_model.predict(X_val)

# Build a simple majority-class baseline.

dummy = DummyClassifier(strategy="most_frequent")

# Apply identical chronological filters to features and target.
baseline_train = df[
    (df["DATE"] < validation_start)
    & (df["future_DATE"] < validation_start)
].copy()

X_baseline_train = baseline_train[FEATURES]
y_baseline_train = baseline_train[TARGET]

print("\nBaseline training rows:", len(X_baseline_train))
print("Baseline target rows:", len(y_baseline_train))

assert len(X_baseline_train) == len(y_baseline_train)

dummy.fit(X_baseline_train, y_baseline_train)

dummy_predictions = dummy.predict(X_val)


dummy_predictions = dummy.predict(X_val)

models = {
    "Majority baseline": dummy_predictions,
    "Random Forest": rf_predictions,
}

print("=" * 75)
print("BASELINE MODEL COMPARISON")
print("=" * 75)

for name, predictions in models.items():
    print(f"\n{name}")
    print("-" * 60)

    print(
        "Accuracy:",
        round(accuracy_score(y_val, predictions), 4)
    )

    print(
        "Balanced accuracy:",
        round(balanced_accuracy_score(y_val, predictions), 4)
    )

    print(
        "Macro F1:",
        round(
            f1_score(
                y_val,
                predictions,
                labels=LABELS,
                average="macro",
                zero_division=0,
            ),
            4,
        )
    )

    print("\nClassification report:")
    print(
        classification_report(
            y_val,
            predictions,
            labels=LABELS,
            zero_division=0,
        )
    )

    print("Confusion matrix:")
    print(confusion_matrix(y_val, predictions, labels=LABELS))

print("\nVALIDATION CLASS DISTRIBUTION BY MONTH")
print("-" * 60)

validation["month"] = validation["future_DATE"].dt.month

print(
    pd.crosstab(
        validation["month"],
        validation[TARGET]
    )
)

print("\nBASELINE COMPARISON COMPLETE")
