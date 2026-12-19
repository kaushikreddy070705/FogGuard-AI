
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

FILE = ROOT / "ml/data/processed/combined_weather_2021.csv"

df = pd.read_csv(FILE)

print("=" * 75)
print("VISIBILITY ANALYSIS BY STATION")
print("=" * 75)

for station, group in df.groupby("Station_name"):

    print(f"\nSTATION: {station}")
    print("-" * 60)

    print("Observations:", len(group))

    print("\nVisibility distribution:")
    print(
        group["visibility"]
        .value_counts()
        .sort_index()
        .to_string()
    )

    print("\nVisibility statistics:")
    print(group["visibility"].describe())

    print("\nVisibility measurement codes:")
    print(
        group["visibility_Measurement_Code"]
        .value_counts(dropna=False)
    )

    print("\nVisibility quality codes:")
    print(
        group["visibility_Quality_Code"]
        .value_counts(dropna=False)
    )

    print("\nVisibility source codes:")
    print(
        group["visibility_Source_Code"]
        .value_counts(dropna=False)
    )

print("\nANALYSIS COMPLETE")
