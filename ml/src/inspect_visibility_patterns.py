import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FILE = ROOT / "ml/data/processed/combined_weather_2021.csv"

df = pd.read_csv(FILE)
df["DATE"] = pd.to_datetime(df["DATE"])

print("=" * 70)
print("VISIBILITY REPORTING PATTERNS")
print("=" * 70)

for station, group in df.groupby("Station_name"):

    print(f"\nSTATION: {station}")
    print("-" * 60)

    print("\nVisibility value frequencies:")
    print(group["visibility"].value_counts().sort_index())

    print("\nVisibility by month:")
    monthly = group.groupby(group["DATE"].dt.month)["visibility"].agg(
        ["count", "mean", "min", "max"]
    )
    print(monthly.round(2))

    print("\nVisibility by hour:")
    hourly = group.groupby(group["DATE"].dt.hour)["visibility"].agg(
        ["count", "mean", "min", "max"]
    )
    print(hourly.round(2))

print("\nANALYSIS COMPLETE")