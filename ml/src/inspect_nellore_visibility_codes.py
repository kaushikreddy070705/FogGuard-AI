import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FILE = ROOT / "ml/data/raw/GHCNh_INMU0020548_2021.psv"

df = pd.read_csv(FILE, sep="|", low_memory=False)

columns = [
    "DATE",
    "visibility",
    "visibility_Measurement_Code",
    "visibility_Quality_Code",
    "visibility_Report_Type",
    "visibility_Source_Code",
    "visibility_Source_Station_ID",
    "temperature",
    "dew_point_temperature",
    "relative_humidity",
    "wind_speed",
]

print("=" * 75)
print("NELLORE RAW VISIBILITY REPORT INSPECTION")
print("=" * 75)

print("\nVisibility measurement-code counts:")
print(df["visibility_Measurement_Code"].value_counts(dropna=False))

print("\nVisibility report-type counts:")
print(df["visibility_Report_Type"].value_counts(dropna=False))

print("\nVisibility and report type cross-tabulation:")
print(
    pd.crosstab(
        df["visibility"],
        df["visibility_Report_Type"],
        dropna=False
    )
)

print("\nSample observations for each visibility value:")

for value in sorted(df["visibility"].dropna().unique()):
    print(f"\nVisibility = {value}")
    print(
        df.loc[df["visibility"] == value, columns]
        .head(5)
        .to_string(index=False)
    )

print("\nINVESTIGATION COMPLETE")