
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "ml/data/raw"

for file in RAW_DIR.glob("*.psv"):
    df = pd.read_csv(file, sep="|", low_memory=False)

    print("\n" + "=" * 75)
    print("FOG RECORD INVESTIGATION:", file.name)
    print("=" * 75)

    fog = df[
        df["pres_wx_MW1"]
        .astype(str)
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

    print(fog[columns].to_string(index=False))

print("\nFOG RECORD INVESTIGATION COMPLETE")
