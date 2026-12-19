
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = ROOT / "ml/data/processed/combined_weather_2021.csv"

df = pd.read_csv(DATA_PATH)
df["DATE"] = pd.to_datetime(df["DATE"])

# Project-defined visibility risk labels
def classify_visibility(value):
    if pd.isna(value):
        return None
    if value < 1:
        return "HIGH"
    elif value <= 5:
        return "MODERATE"
    return "LOW"


df["risk_level"] = df["visibility"].apply(classify_visibility)

features = [
    "temperature",
    "dew_point_temperature",
    "relative_humidity",
    "wind_speed",
    "wind_direction",
]

print("=" * 75)
print("WEATHER FEATURE ANALYSIS BY VISIBILITY RISK")
print("=" * 75)

# 1. Feature statistics for each risk class
for risk in ["HIGH", "MODERATE", "LOW"]:
    subset = df[df["risk_level"] == risk]

    print(f"\n{'=' * 65}")
    print(f"RISK LEVEL: {risk}")
    print(f"Observations: {len(subset)}")
    print("=" * 65)

    print(subset[features].describe().round(2))

# 2. Missing feature values by risk class
print("\n\nMISSING VALUES BY RISK CLASS")
print("-" * 65)

missing = df.groupby("risk_level")[features].apply(
    lambda group: group.isna().sum()
)

print(missing)

# 3. Feature statistics by station and risk
print("\n\nHIGH-RISK WEATHER CONDITIONS BY STATION")
print("-" * 65)

high_risk = df[df["risk_level"] == "HIGH"]

if high_risk.empty:
    print("No high-risk observations found.")
else:
    print(
        high_risk.groupby("Station_name")[features]
        .mean()
        .round(2)
    )

# 4. Quality review records by risk class
print("\n\nQUALITY REVIEW FLAGS BY RISK CLASS")
print("-" * 65)

print(
    df.groupby("risk_level")[
        ["wind_direction_invalid_flag",
         "wind_direction_quality_review_flag",
         "wind_speed_quality_review_flag",
         "wind_quality_review_flag"]
    ].sum()
)

print("\nFEATURE ANALYSIS COMPLETE")
