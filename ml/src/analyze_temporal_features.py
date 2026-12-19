
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = ROOT / "ml/data/processed/combined_weather_2021.csv"

df = pd.read_csv(DATA_PATH)
df["DATE"] = pd.to_datetime(df["DATE"])

df = df.sort_values(["STATION", "DATE"]).copy()

# Project-defined risk labels
df["risk_level"] = pd.cut(
    df["visibility"],
    bins=[-float("inf"), 1, 5, float("inf")],
    labels=["HIGH", "MODERATE", "LOW"],
    right=True,
    include_lowest=True
)

# Temperature-dew point spread
df["temperature_dewpoint_spread"] = (
    df["temperature"] - df["dew_point_temperature"]
)

# Circular encoding of wind direction
radians = pd.to_numeric(
    df["wind_direction"], errors="coerce"
) * 3.141592653589793 / 180

df["wind_direction_sin"] = radians.apply(
    lambda x: __import__("math").sin(x) if pd.notna(x) else None
)

df["wind_direction_cos"] = radians.apply(
    lambda x: __import__("math").cos(x) if pd.notna(x) else None
)

# Calculate time differences independently per station
df["time_difference_hours"] = (
    df.groupby("STATION")["DATE"]
    .diff()
    .dt.total_seconds() / 3600
)

print("=" * 75)
print("TEMPORAL AND FEATURE ENGINEERING INVESTIGATION")
print("=" * 75)

print("\n1. TIMESTAMP INTERVAL DISTRIBUTION")
print("-" * 60)
print(df["time_difference_hours"].value_counts(dropna=False).sort_index())

print("\n2. TIME INTERVALS BY STATION")
print("-" * 60)

for station, group in df.groupby("Station_name"):
    print(f"\n{station}")
    print(group["time_difference_hours"].describe().round(2))

print("\n3. TEMPERATURE-DEW POINT SPREAD BY RISK")
print("-" * 60)

print(
    df.groupby("risk_level", observed=False)[
        "temperature_dewpoint_spread"
    ].describe().round(2)
)

print("\n4. WIND DIRECTION CIRCULAR FEATURES")
print("-" * 60)

print(
    df[
        ["wind_direction", "wind_direction_sin", "wind_direction_cos"]
    ].describe().round(3)
)

print("\n5. WEATHER FEATURE CORRELATIONS")
print("-" * 60)

correlation_features = [
    "visibility",
    "temperature",
    "dew_point_temperature",
    "temperature_dewpoint_spread",
    "relative_humidity",
    "wind_speed",
    "wind_direction_sin",
    "wind_direction_cos",
]

print(
    df[correlation_features]
    .corr(method="spearman")
    .round(3)
)

print("\n6. OBSERVATION COUNTS BY STATION AND YEAR")
print("-" * 60)

df["year"] = df["DATE"].dt.year

print(
    df.groupby(["Station_name", "year"])
    .size()
)

print("\nTEMPORAL FEATURE INVESTIGATION COMPLETE")
