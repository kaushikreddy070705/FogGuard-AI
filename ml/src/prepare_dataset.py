
import csv
from pathlib import Path

import pandas as pd


# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

RAW_DIR = PROJECT_ROOT / "ml" / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "ml" / "data" / "processed"

OUTPUT_FILE = PROCESSED_DIR / "combined_weather_2021.csv"


# --------------------------------------------------
# FEATURES
# --------------------------------------------------

NUMERIC_FEATURES = [
    "temperature",
    "dew_point_temperature",
    "relative_humidity",
    "wind_speed",
    "wind_direction",
    "visibility",
]

QUALITY_COLUMNS = [
    "wind_direction_Quality_Code",
    "wind_speed_Quality_Code",
]

SELECTED_COLUMNS = [
    "STATION",
    "Station_name",
    "DATE",
    "temperature",
    "visibility_Measurement_Code",
    "visibility_Source_Code",
    "dew_point_temperature",
    "relative_humidity",
    "wind_speed",
    "wind_direction",
    "visibility",
    "wind_direction_Measurement_Code",
    "wind_direction_Quality_Code",
    "wind_speed_Measurement_Code",
    "wind_speed_Quality_Code",
    "visibility_Quality_Code",
]


# --------------------------------------------------
# LOAD ONE STATION
# --------------------------------------------------

def load_station(file_path):

    print(f"\nLoading: {file_path.name}")

    df = pd.read_csv(
        file_path,
        sep="|",
        usecols=lambda column: column in SELECTED_COLUMNS,
        dtype=str,
    )

    return df


# --------------------------------------------------
# CLEAN ONE STATION
# --------------------------------------------------

def clean_station(df):

    df = df.copy()

    # Convert numeric columns safely.
    for column in NUMERIC_FEATURES:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce",
        )

    # Parse timestamps.
    df["DATE"] = pd.to_datetime(
        df["DATE"],
        errors="coerce",
    )

    # Rule 1:
    # Wind direction 999 means unavailable in
    # the records we inspected.
    invalid_direction = df["wind_direction"].eq(999)

    df["wind_direction_invalid_flag"] = (
        invalid_direction.astype(int)
    )

    df.loc[
        invalid_direction,
        "wind_direction"
    ] = float("nan")

    # Rule 2:
    # Preserve original quality codes.
    # Flag codes 2 and 4 for investigation.
    for column in QUALITY_COLUMNS:

        df[column] = df[column].fillna("").astype(str).str.strip()

    df["wind_direction_quality_review_flag"] = (
        df["wind_direction_Quality_Code"]
        .isin(["2", "4"])
        .astype(int)
    )

    df["wind_speed_quality_review_flag"] = (
        df["wind_speed_Quality_Code"]
        .isin(["2", "4"])
        .astype(int)
    )

    # Combined flag: at least one wind field
    # has a quality code requiring review.
    df["wind_quality_review_flag"] = (
        (
            df["wind_direction_quality_review_flag"].eq(1)
            | df["wind_speed_quality_review_flag"].eq(1)
        )
        .astype(int)
    )

    return df


# --------------------------------------------------
# MAIN PIPELINE
# --------------------------------------------------

def main():

    PROCESSED_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    files = sorted(RAW_DIR.glob("*.psv"))

    if not files:
        raise FileNotFoundError(
            f"No PSV files found in {RAW_DIR}"
        )

    station_frames = []

    for file_path in files:

        df = load_station(file_path)

        df = clean_station(df)

        station_frames.append(df)

        print(f"Rows loaded: {len(df)}")
        print(
            "Wind direction 999 converted:",
            int(df["wind_direction_invalid_flag"].sum()),
        )
        print(
            "Wind direction quality flags:",
            int(df["wind_direction_quality_review_flag"].sum()),
        )
        print(
            "Wind speed quality flags:",
            int(df["wind_speed_quality_review_flag"].sum()),
        )

    # Combine all stations.
    combined_df = pd.concat(
        station_frames,
        ignore_index=True,
    )

    # Sort chronologically and by station.
    combined_df = combined_df.sort_values(
        ["STATION", "DATE"]
    ).reset_index(drop=True)

    # Save processed dataset.
    combined_df.to_csv(
        OUTPUT_FILE,
        index=False,
        na_rep="",
    )

    print("\n" + "=" * 65)
    print("DATASET PREPARATION COMPLETE")
    print("=" * 65)

    print("Total observations:", len(combined_df))
    print("Number of stations:", combined_df["STATION"].nunique())

    print(
        "Wind direction missing after cleaning:",
        int(combined_df["wind_direction"].isna().sum()),
    )

    print(
        "Wind direction invalid flags:",
        int(combined_df["wind_direction_invalid_flag"].sum()),
    )

    print(
        "Wind quality review records:",
        int(combined_df["wind_quality_review_flag"].sum()),
    )

    print("Output:", OUTPUT_FILE)


if __name__ == "__main__":
    main()
