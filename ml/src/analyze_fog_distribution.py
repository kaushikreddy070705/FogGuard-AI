
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "ml/data/raw"

print("=" * 75)
print("FOG OBSERVATION DISTRIBUTION ANALYSIS")
print("=" * 75)

for file in sorted(RAW_DIR.glob("*.psv")):
    df = pd.read_csv(file, sep="|", low_memory=False)

    fog = df[
        df["pres_wx_MW1"]
        .astype("string")
        .str.startswith("FG:", na=False)
    ].copy()

    print(f"\nSTATION: {df['Station_name'].iloc[0]}")
    print("-" * 60)

    print("Total observations:", len(df))
    print("Fog-coded observations:", len(fog))

    print("\nFog code distribution:")
    print(fog["pres_wx_MW1"].value_counts().sort_index())

    print("\nVisibility distribution during fog-coded reports:")
    print(fog["visibility"].value_counts(dropna=False).sort_index())

    print("\nVisibility statistics:")
    print(fog["visibility"].describe())

    print("\nMean humidity:", round(fog["relative_humidity"].mean(), 2))
    print("Mean wind speed:", round(fog["wind_speed"].mean(), 2))

print("\nFOG DISTRIBUTION ANALYSIS COMPLETE")
