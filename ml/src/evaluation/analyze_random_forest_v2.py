
import pandas as pd
import joblib

from pathlib import Path

from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    f1_score,
    classification_report,
)

ROOT = Path(__file__).resolve().parents[3]

DATA_PATH = ROOT / "ml/data/processed/forecasting_dataset_v2.csv"
MODEL_PATH = ROOT / "ml/models/random_forest_v2.joblib"

df = pd.read_csv(DATA_PATH)

df["DATE"] = pd.to_datetime(df["DATE"])
df["future_DATE"] = pd.to_datetime(df["future_DATE"])

df = df.sort_values("DATE").reset_index(drop=True)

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

X_val = validation[FEATURES]
y_val = validation[TARGET]

model = joblib.load(MODEL_PATH)

train_predictions = model.predict(X_train)
val_predictions = model.predict(X_val)

print("=" * 75)
print("RANDOM FOREST V2 - MODEL DIAGNOSTICS")
print("=" * 75)

# 1. Training versus validation performance
print("\n1. TRAINING PERFORMANCE")
print("-" * 60)

print("Accuracy:", round(
    accuracy_score(y_train, train_predictions), 4
))

print("Balanced accuracy:", round(
    balanced_accuracy_score(y_train, train_predictions), 4
))

print("Macro F1:", round(
    f1_score(
        y_train,
        train_predictions,
        labels=LABELS,
        average="macro",
        zero_division=0,
    ), 4
))

print("\n2. VALIDATION PERFORMANCE")
print("-" * 60)

print("Accuracy:", round(
    accuracy_score(y_val, val_predictions), 4
))

print("Balanced accuracy:", round(
    balanced_accuracy_score(y_val, val_predictions), 4
))

print("Macro F1:", round(
    f1_score(
        y_val,
        val_predictions,
        labels=LABELS,
        average="macro",
        zero_division=0,
    ), 4
))

print("\n3. TRAINING CLASSIFICATION REPORT")
print("-" * 60)

print(classification_report(
    y_train,
    train_predictions,
    labels=LABELS,
    zero_division=0,
))

# 4. Feature importance
print("\n4. RANDOM FOREST FEATURE IMPORTANCE")
print("-" * 60)

imputer = model.named_steps["imputer"]
classifier = model.named_steps["classifier"]

feature_names = imputer.get_feature_names_out(FEATURES)

importance = pd.DataFrame({
    "feature": feature_names,
    "importance": classifier.feature_importances_,
})

importance = importance.sort_values(
    "importance",
    ascending=False,
)

print(importance.to_string(index=False))

# 5. Validation prediction distribution by station
print("\n5. VALIDATION PREDICTIONS BY STATION")
print("-" * 60)

validation_results = validation[
    ["Station_name", TARGET]
].copy()

validation_results["predicted_risk"] = val_predictions

print(
    pd.crosstab(
        validation_results["Station_name"],
        validation_results["predicted_risk"],
    )
)

# 6. Per-station validation accuracy
print("\n6. ACCURACY BY STATION")
print("-" * 60)

for station, group in validation_results.groupby("Station_name"):
    print(
        station,
        round(
            accuracy_score(
                group[TARGET],
                group["predicted_risk"],
            ),
            4,
        ),
        "observations:",
        len(group),
    )

print("\nMODEL DIAGNOSTICS COMPLETE")
