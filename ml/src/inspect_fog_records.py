
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "ml" / "data" / "raw"

print("=" * 75)
print("FOG RECORD INVESTIGATION")
print("=" * 75)

for file in sorted(RAW_DIR.glob("*.psv")):

    print(f"\nSTATION FILE: {file.name}")

    df = pd.read_csv(file, sep="|", low_memory=False)

    fog = df[
        df["pres_wx_MW1"]
        .astype("string")
        .str.startswith("FG:", na=False)
    ]

    print("Fog-coded observations:", len(fog))

    columns = [
        "DATE",
        "pres_wx_MW1",
        "pres_wx_MW1_Quality_Code",
        "pres_wx_MW1_Report_Type",
        "visibility",
        "visibility_Quality_Code",
        "temperature",
        "dew_point_temperature",
        "relative_humidity",
        "wind_speed",
    ]

    print("\nFog observations:")
    if len(fog) > 0:
        print(fog[columns].to_string(index=False))
    else:
        print("No fog-coded observations found.")

print("\nFOG RECORD INVESTIGATION COMPLETE")
