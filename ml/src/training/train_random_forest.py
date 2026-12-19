
import pandas as pd
import joblib

from pathlib import Path

from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    accuracy_score,
    balanced_accuracy_score,
    f1_score,
)

ROOT = Path(__file__).resolve().parents[3]

DATA_PATH = ROOT / "ml/data/processed/forecasting_dataset_3h.csv"
MODEL_DIR = ROOT / "ml/models"

MODEL_DIR.mkdir(parents=True, exist_ok=True)

# --------------------------------------------------
# 1. Load and sort forecasting data
# --------------------------------------------------

df = pd.read_csv(DATA_PATH)

df["DATE"] = pd.to_datetime(df["DATE"])
df["future_DATE"] = pd.to_datetime(df["future_DATE"])

df = df.sort_values("DATE").reset_index(drop=True)

# --------------------------------------------------
# 2. Recreate chronological split
# --------------------------------------------------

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

# The final test dataset is deliberately not loaded
# into model evaluation or training.

# --------------------------------------------------
# 3. Define input features and target
# --------------------------------------------------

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

X_train = train[FEATURES]
y_train = train[TARGET]

X_validation = validation[FEATURES]
y_validation = validation[TARGET]

LABELS = ["HIGH", "MODERATE", "LOW"]

# --------------------------------------------------
# 4. Build preprocessing and model pipeline
# --------------------------------------------------

pipeline = Pipeline(
    steps=[
        (
            "imputer",
            SimpleImputer(
                strategy="median",
                add_indicator=True
            )
        ),
        (
            "classifier",
            RandomForestClassifier(
                n_estimators=400,
                class_weight="balanced_subsample",
                min_samples_leaf=2,
                random_state=42,
                n_jobs=-1,
            )
        ),
    ]
)

# --------------------------------------------------
# 5. Train model
# --------------------------------------------------

print("=" * 75)
print("FOGGUARD AI - RANDOM FOREST BASELINE")
print("=" * 75)

print("\nTRAINING DATA")
print("-" * 60)
print("Training rows:", len(train))
print("Validation rows:", len(validation))
print("\nTraining class distribution:")
print(y_train.value_counts())

print("\nTraining Random Forest...")
pipeline.fit(X_train, y_train)

print("Training completed.")

# --------------------------------------------------
# 6. Evaluate on validation only
# --------------------------------------------------

predictions = pipeline.predict(X_validation)

print("\nVALIDATION METRICS")
print("-" * 60)

print(
    "Accuracy:",
    round(accuracy_score(y_validation, predictions), 4)
)

print(
    "Balanced accuracy:",
    round(balanced_accuracy_score(y_validation, predictions), 4)
)

print(
    "Macro F1:",
    round(
        f1_score(
            y_validation,
            predictions,
            labels=LABELS,
            average="macro",
            zero_division=0,
        ),
        4,
    )
)

print("\nCLASSIFICATION REPORT")
print("-" * 60)

print(
    classification_report(
        y_validation,
        predictions,
        labels=LABELS,
        zero_division=0,
    )
)

print("\nCONFUSION MATRIX")
print("-" * 60)

matrix = confusion_matrix(
    y_validation,
    predictions,
    labels=LABELS,
)

print("Class order:", LABELS)
print(matrix)

# --------------------------------------------------
# 7. Save baseline model
# --------------------------------------------------

model_path = MODEL_DIR / "random_forest_baseline.joblib"

joblib.dump(pipeline, model_path)

print("\nMODEL SAVED:")
print(model_path)

print("\nRANDOM FOREST BASELINE TRAINING COMPLETE")
print("Note: Final test data has not been evaluated.")
