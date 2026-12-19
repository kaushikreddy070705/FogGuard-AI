import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "ml/data/raw"

files = list(RAW_DIR.glob("*.psv"))

for file in files:
    print("\n" + "=" * 75)
    print("STATION FILE:", file.name)
    print("=" * 75)

    df = pd.read_csv(file, sep="|", low_memory=False)

    for col in ["pres_wx_MW1", "pres_wx_AU1", "pres_wx_AW1"]:

        if col not in df.columns:
            continue

        print(f"\n{col} - value frequencies")

        counts = df[col].value_counts(dropna=False)

        print(counts.to_string())

        print("\nNon-missing observations:", df[col].notna().sum())

print("\nPRESENT WEATHER ANALYSIS COMPLETE")