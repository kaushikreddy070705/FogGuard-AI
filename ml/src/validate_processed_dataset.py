
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_FILE = (
    PROJECT_ROOT
    / "ml"
    / "data"
    / "processed"
    / "combined_weather_2021.csv"
)

df = pd.read_csv(DATA_FILE)

print("=" * 65)
print("PROCESSED DATASET VALIDATION")
print("=" * 65)

# 1. Dataset dimensions
print("\n1. DATASET DIMENSIONS")
print("Rows:", len(df))
print("Columns:", len(df.columns))

# 2. Station distribution
print("\n2. STATION DISTRIBUTION")
print(df["Station_name"].value_counts())

# 3. Missing values
print("\n3. MISSING VALUES")
print(df.isna().sum().sort_values(ascending=False))

# 4. Duplicate records
print("\n4. DUPLICATE CHECK")
print("Duplicate rows:", df.duplicated().sum())

print(
    "Duplicate station timestamps:",
    df.duplicated(subset=["STATION", "DATE"]).sum()
)

# 5. Date range
print("\n5. DATE RANGE")
print("Start:", df["DATE"].min())
print("End:", df["DATE"].max())

# 6. Feature ranges
print("\n6. NUMERIC FEATURE SUMMARY")

features = [
    "temperature",
    "dew_point_temperature",
    "relative_humidity",
    "wind_speed",
    "wind_direction",
    "visibility",
]

print(df[features].describe().T)

# 7. Quality review
print("\n7. QUALITY FLAGS")

for column in [
    "wind_direction_invalid_flag",
    "wind_direction_quality_review_flag",
    "wind_speed_quality_review_flag",
    "wind_quality_review_flag",
]:
    print(f"{column}: {df[column].sum()}")

# 8. Verify invalid directions
print("\n8. WIND DIRECTION VALIDATION")

print(
    "Remaining 999 values:",
    (df["wind_direction"] == 999).sum()
)

print(
    "Missing directions:",
    df["wind_direction"].isna().sum()
)

# 9. Visibility distribution
print("\n9. VISIBILITY DISTRIBUTION")
print(df["visibility"].value_counts().sort_index())

print("\nVALIDATION SCRIPT COMPLETED")
