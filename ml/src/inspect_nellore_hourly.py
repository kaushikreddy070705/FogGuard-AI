import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FILE = ROOT / "ml/data/processed/combined_weather_2021.csv"

df = pd.read_csv(FILE)
df["DATE"] = pd.to_datetime(df["DATE"])

nellore = df[df["Station_name"] == "NELLORE INDIA"].copy()

print("=" * 75)
print("NELLORE HOURLY VISIBILITY INVESTIGATION")
print("=" * 75)

print("\n1. Visibility and observation counts by hour")

hourly = nellore.groupby(nellore["DATE"].dt.hour).agg(
    observations=("visibility", "count"),
    mean_visibility=("visibility", "mean"),
    visibility_2=("visibility", lambda x: (x == 2).sum()),
    visibility_4=("visibility", lambda x: (x == 4).sum()),
    visibility_10=("visibility", lambda x: (x == 10).sum()),
)

print(hourly.round(2))

print("\n2. First 30 records")

print(
    nellore[
        [
            "DATE",
            "temperature",
            "dew_point_temperature",
            "relative_humidity",
            "wind_speed",
            "wind_direction",
            "visibility",
            "visibility_Measurement_Code",
            "visibility_Quality_Code",
            "visibility_Source_Code",
        ]
    ].head(30).to_string(index=False)
)

print("\n3. Records where visibility is 2 km")

print(
    nellore[nellore["visibility"] == 2][
        ["DATE", "temperature", "dew_point_temperature",
         "relative_humidity", "wind_speed", "visibility"]
    ].to_string(index=False)
)

print("\nINVESTIGATION COMPLETE")