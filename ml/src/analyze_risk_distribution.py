
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = ROOT / "ml/data/processed/combined_weather_2021.csv"

df = pd.read_csv(DATA_PATH)

# Assign project-defined visibility risk categories.
def classify_visibility(visibility):
    if pd.isna(visibility):
        return None
    elif visibility < 1:
        return "HIGH"
    elif visibility <= 5:
        return "MODERATE"
    else:
        return "LOW"


df["risk_level"] = df["visibility"].apply(classify_visibility)

print("=" * 75)
print("VISIBILITY RISK DISTRIBUTION ANALYSIS")
print("=" * 75)

print("\nOVERALL RISK DISTRIBUTION")
print("-" * 60)

counts = df["risk_level"].value_counts()
percentages = df["risk_level"].value_counts(normalize=True) * 100

for level in ["HIGH", "MODERATE", "LOW"]:
    count = counts.get(level, 0)
    percentage = percentages.get(level, 0)
    print(f"{level:10} | {count:5} observations | {percentage:6.2f}%")

print("\nRISK DISTRIBUTION BY STATION")
print("-" * 60)

station_distribution = pd.crosstab(
    df["Station_name"],
    df["risk_level"]
)

print(station_distribution)

print("\nRISK PERCENTAGES BY STATION")
print("-" * 60)

station_percentages = pd.crosstab(
    df["Station_name"],
    df["risk_level"],
    normalize="index"
) * 100

print(station_percentages.round(2))

print("\nMONTHLY HIGH-RISK OBSERVATIONS")
print("-" * 60)

df["DATE"] = pd.to_datetime(df["DATE"])
df["month"] = df["DATE"].dt.month

high_risk_monthly = (
    df[df["risk_level"] == "HIGH"]
    .groupby(["Station_name", "month"])
    .size()
)

print(high_risk_monthly)

print("\nRISK DISTRIBUTION ANALYSIS COMPLETE")
