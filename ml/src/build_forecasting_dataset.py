
import pandas as pd
import numpy as np
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

INPUT_PATH = ROOT / "ml/data/processed/combined_weather_2021.csv"
OUTPUT_PATH = ROOT / "ml/data/processed/forecasting_dataset_3h.csv"

df = pd.read_csv(INPUT_PATH)
df["DATE"] = pd.to_datetime(df["DATE"])

df = df.sort_values(["STATION", "DATE"]).copy()

# Consistent project-defined target classification
def classify_visibility(value):
    if pd.isna(value):
        return None
    if value < 1:
        return "HIGH"
    elif value <= 5:
        return "MODERATE"
    return "LOW"


# Features available at the current observation time
df["temperature_dewpoint_spread"] = (
    df["temperature"] - df["dew_point_temperature"]
)

wind_direction = pd.to_numeric(
    df["wind_direction"], errors="coerce"
)

wind_radians = np.deg2rad(wind_direction)

df["wind_direction_sin"] = np.sin(wind_radians)
df["wind_direction_cos"] = np.cos(wind_radians)

# Construct the next observation within each station
grouped = df.groupby("STATION", sort=False)

df["future_DATE"] = grouped["DATE"].shift(-1)
df["future_visibility"] = grouped["visibility"].shift(-1)

df["future_interval_hours"] = (
    df["future_DATE"] - df["DATE"]
).dt.total_seconds() / 3600

df["future_risk_level"] = df["future_visibility"].apply(
    classify_visibility
)

# Keep only exact three-hour forecasting pairs
forecast_df = df[
    (df["future_interval_hours"] == 3)
    & df["future_risk_level"].notna()
].copy()

# Only current-time weather information is used as model input.
feature_columns = [
    "temperature",
    "dew_point_temperature",
    "temperature_dewpoint_spread",
    "relative_humidity",
    "wind_speed",
    "wind_direction_sin",
    "wind_direction_cos",
]

# Keep timestamps and station identifiers for auditing/splitting.
output_columns = [
    "STATION",
    "Station_name",
    "DATE",
    "future_DATE",
    *feature_columns,
    "future_visibility",
    "future_risk_level",
]

forecast_df = forecast_df[output_columns].copy()

print("=" * 75)
print("THREE-HOUR FORECASTING DATASET INVESTIGATION")
print("=" * 75)

print("\n1. DATASET SIZE")
print("-" * 60)
print("Original observations:", len(df))
print("Valid three-hour pairs:", len(forecast_df))
print("Rejected or unavailable pairs:", len(df) - len(forecast_df))

print("\n2. FUTURE RISK DISTRIBUTION")
print("-" * 60)

print(forecast_df["future_risk_level"].value_counts())

print("\nFuture risk percentages:")
print(
    (forecast_df["future_risk_level"].value_counts(normalize=True) * 100)
    .round(2)
)

print("\n3. FUTURE RISK DISTRIBUTION BY STATION")
print("-" * 60)

print(
    pd.crosstab(
        forecast_df["Station_name"],
        forecast_df["future_risk_level"]
    )
)

print("\n4. INPUT FEATURE MISSING VALUES")
print("-" * 60)
print(forecast_df[feature_columns].isna().sum())

print("\n5. TIME RANGE")
print("-" * 60)
print("Input start:", forecast_df["DATE"].min())
print("Input end:", forecast_df["DATE"].max())
print("Target end:", forecast_df["future_DATE"].max())

print("\n6. SAMPLE FORECASTING ROWS")
print("-" * 60)

print(
    forecast_df[
        [
            "Station_name",
            "DATE",
            "future_DATE",
            "temperature",
            "relative_humidity",
            "wind_speed",
            "future_visibility",
            "future_risk_level",
        ]
    ].head(10).to_string(index=False)
)

# Save for subsequent inspection and model development.
forecast_df.to_csv(OUTPUT_PATH, index=False)

print("\nSaved forecasting dataset to:")
print(OUTPUT_PATH)

print("\nTHREE-HOUR FORECASTING DATASET BUILD COMPLETE")
