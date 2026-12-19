
import pandas as pd
import numpy as np
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

INPUT_PATH = ROOT / "ml/data/processed/combined_weather_2021.csv"
OUTPUT_PATH = ROOT / "ml/data/processed/forecasting_dataset_v2.csv"

df = pd.read_csv(INPUT_PATH)
df["DATE"] = pd.to_datetime(df["DATE"])

df = df.sort_values(["STATION", "DATE"]).copy()

# Current-time weather features
df["temperature_dewpoint_spread"] = (
    df["temperature"] - df["dew_point_temperature"]
)

direction = pd.to_numeric(df["wind_direction"], errors="coerce")
radians = np.deg2rad(direction)

df["wind_direction_sin"] = np.sin(radians)
df["wind_direction_cos"] = np.cos(radians)

# Previous observation within the same station
grouped = df.groupby("STATION", sort=False)

previous_date = grouped["DATE"].shift(1)

weather_columns = [
    "temperature",
    "dew_point_temperature",
    "relative_humidity",
    "wind_speed",
    "temperature_dewpoint_spread",
]

for column in weather_columns:
    previous_values = grouped[column].shift(1)

    df[f"{column}_change_3h"] = (
        df[column] - previous_values
    )

    # Do not use the previous row if it is not exactly 3 hours earlier.
    df.loc[
        (df["DATE"] - previous_date).dt.total_seconds() != 10800,
        f"{column}_change_3h"
    ] = np.nan

# Construct the next observation as the forecasting target.
df["future_DATE"] = grouped["DATE"].shift(-1)
df["future_visibility"] = grouped["visibility"].shift(-1)

df["future_interval_hours"] = (
    df["future_DATE"] - df["DATE"]
).dt.total_seconds() / 3600


def classify_visibility(value):
    if pd.isna(value):
        return None
    if value < 1:
        return "HIGH"
    if value <= 5:
        return "MODERATE"
    return "LOW"


df["future_risk_level"] = df["future_visibility"].apply(
    classify_visibility
)

# Keep only exact three-hour forecasting pairs.
forecast_df = df[
    (df["future_interval_hours"] == 3)
    & df["future_risk_level"].notna()
].copy()

features = [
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

output_columns = [
    "STATION",
    "Station_name",
    "DATE",
    "future_DATE",
    *features,
    "future_visibility",
    "future_risk_level",
]

forecast_df = forecast_df[output_columns].copy()

print("=" * 75)
print("FOGGUARD AI - FORECASTING DATASET V2")
print("=" * 75)

print("\nDataset shape:", forecast_df.shape)

print("\nRisk distribution:")
print(forecast_df["future_risk_level"].value_counts())

print("\nMissing values:")
print(forecast_df[features].isna().sum())

print("\nSample weather trends:")
print(
    forecast_df[
        [
            "Station_name",
            "DATE",
            "temperature_change_3h",
            "relative_humidity_change_3h",
            "wind_speed_change_3h",
            "future_risk_level",
        ]
    ].head(10).to_string(index=False)
)

forecast_df.to_csv(OUTPUT_PATH, index=False)

print("\nSaved:", OUTPUT_PATH)
print("\nFORECASTING DATASET V2 COMPLETE")
