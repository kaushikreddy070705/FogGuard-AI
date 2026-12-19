import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FILE = ROOT / "ml/data/raw/GHCNh_INMU0020548_2021.psv"

df = pd.read_csv(FILE, sep="|", low_memory=False)

print("=" * 75)
print("NELLORE RAW REPORT FIELD INVESTIGATION")
print("=" * 75)

# Find relevant raw columns
keywords = ["visibility", "Remarks", "pres_wx"]

relevant = [
    col for col in df.columns
    if any(word.lower() in col.lower() for word in keywords)
]

print("\n1. Relevant raw columns:")
print(relevant)

print("\n2. Available present-weather fields:")

weather_cols = [
    col for col in df.columns
    if "pres_wx" in col.lower()
]

for col in weather_cols:
    print(f"\n{col}")
    print(df[col].value_counts(dropna=False).head(15))

print("\n3. Remarks field:")

remarks_cols = [
    col for col in df.columns
    if "remarks" in col.lower()
]

for col in remarks_cols:
    print(f"\n{col}")
    print(df[col].value_counts(dropna=False).head(15))

print("\n4. Raw visibility records with all relevant fields:")

sample_cols = [
    "DATE",
    "visibility",
    "visibility_Measurement_Code",
    "visibility_Quality_Code",
    "visibility_Report_Type",
    "visibility_Source_Code",
    "Remarks",
]

sample_cols = [col for col in sample_cols if col in df.columns]

print(df[sample_cols].head(20).to_string(index=False))

print("\nINVESTIGATION COMPLETE")