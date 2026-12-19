
import pandas as pd
import joblib

from pathlib import Path

from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    f1_score,
    classification_report,
    confusion_matrix,
)

ROOT = Path(__file__).resolve().parents[3]

DATA_PATH = ROOT / "ml/data/processed/forecasting_dataset_v2.csv"
MODEL_DIR = ROOT / "ml/models"

MODEL_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(DATA_PATH)

df["DATE"] = pd.to_datetime(df["DATE"])
df["future_DATE"] = pd.to_datetime(df["future_DATE"])

df = df.sort_values("DATE").reset_index(drop=True)

# Reproduce the same chronological boundaries.
timestamps = pd.Index(sorted(df["DATE"].unique()))

validation_index = int(len(timestamps) * 0.70)
test_index = int(len(timestamps) * 0.85)

validation_start = timestamps[validation_index]
test_start = timestamps[test_index]

train = df[
    (df["DATE"] < validation_start)
    & (df["future_DATE"] < validation_start)
].copy()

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
    "temperature_change_3h",
    "dew_point_temperature_change_3h",
    "relative_humidity_change_3h",
    "wind_speed_change_3h",
    "temperature_dewpoint_spread_change_3h",
]

TARGET = "future_risk_level"
LABELS = ["HIGH", "MODERATE", "LOW"]

X_train = train[FEATURES]
y_train = train[TARGET]

X_validation = validation[FEATURES]
y_validation = validation[TARGET]

pipeline = Pipeline(
    steps=[
        (
            "imputer",
            SimpleImputer(
                strategy="median",
                add_indicator=True,
            ),
        ),
        (
            "classifier",
            RandomForestClassifier(
                n_estimators=400,
                max_depth=10,
                min_samples_leaf=10,
                max_features="sqrt",
                class_weight="balanced_subsample",
                random_state=42,
                n_jobs=-1,
            ),
        ),
    ]
)

print("=" * 75)
print("FOGGUARD AI - RANDOM FOREST EXPERIMENT 3")
print("=" * 75)

print("\nTraining rows:", len(train))
print("Validation rows:", len(validation))
print("Features:", len(FEATURES))

print("\nTraining class distribution:")
print(y_train.value_counts())

print("\nTraining regularized Random Forest...")
pipeline.fit(X_train, y_train)

train_predictions = pipeline.predict(X_train)
validation_predictions = pipeline.predict(X_validation)

def show_metrics(name, actual, predicted):
    print(f"\n{name}")
    print("-" * 60)

    print(
        "Accuracy:",
        round(accuracy_score(actual, predicted), 4),
    )

    print(
        "Balanced accuracy:",
        round(balanced_accuracy_score(actual, predicted), 4),
    )

    print(
        "Macro F1:",
        round(
            f1_score(
                actual,
                predicted,
                labels=LABELS,
                average="macro",
                zero_division=0,
            ),
            4,
        ),
    )


show_metrics("TRAINING METRICS", y_train, train_predictions)
show_metrics(
    "VALIDATION METRICS",
    y_validation,
    validation_predictions,
)

print("\nVALIDATION CLASSIFICATION REPORT")
print("-" * 60)

print(
    classification_report(
        y_validation,
        validation_predictions,
        labels=LABELS,
        zero_division=0,
    )
)

print("\nVALIDATION CONFUSION MATRIX")
print("-" * 60)
print("Class order:", LABELS)

print(
    confusion_matrix(
        y_validation,
        validation_predictions,
        labels=LABELS,
    )
)

model_path = MODEL_DIR / "random_forest_v3.joblib"

joblib.dump(pipeline, model_path)

print("\nMODEL SAVED:")
print(model_path)

print("\nEXPERIMENT 3 COMPLETE")
print("Final test data has not been evaluated.")
