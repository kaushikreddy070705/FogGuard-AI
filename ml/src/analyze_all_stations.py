
import csv
from pathlib import Path
from collections import Counter

DATA_DIR = Path("ml/data/raw")

FEATURES = [
    "temperature",
    "dew_point_temperature",
    "relative_humidity",
    "wind_speed",
    "wind_direction",
    "station_level_pressure",
    "precipitation",
]

def analyze_station(file_path):

    with file_path.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file, delimiter="|")
        rows = list(reader)

    if not rows:
        print(f"No data in {file_path.name}")
        return

    first = rows[0]

    print("\n" + "=" * 85)
    print(f"STATION: {first.get('Station_name')}")
    print(f"FILE: {file_path.name}")
    print("=" * 85)

    print(f"Total observations: {len(rows)}")
    print(f"Station ID: {first.get('STATION')}")

    # Visibility analysis
    visibility_values = []

    for row in rows:
        try:
            value = float(row["visibility"])
            visibility_values.append(value)
        except (ValueError, TypeError):
            continue

    print("\nVISIBILITY ANALYSIS")

    print(f"Valid values: {len(visibility_values)}")
    print(f"Missing/invalid: {len(rows) - len(visibility_values)}")

    if visibility_values:
        distribution = Counter(visibility_values)

        print(f"Unique values: {len(distribution)}")
        print(f"Minimum: {min(visibility_values)}")
        print(f"Maximum: {max(visibility_values)}")

        for value, count in sorted(distribution.items()):
            print(f"  {value}: {count}")

    # Weather feature availability
    print("\nWEATHER FEATURE AVAILABILITY")

    for feature in FEATURES:

        valid_count = 0

        for row in rows:
            value = row.get(feature, "").strip()

            try:
                float(value)
                valid_count += 1
            except (ValueError, TypeError):
                pass

        missing_count = len(rows) - valid_count
        percentage = valid_count / len(rows) * 100

        print(
            f"{feature}: "
            f"{valid_count} valid, "
            f"{missing_count} missing/invalid "
            f"({percentage:.2f}% available)"
        )

    # Timestamp coverage
    print("\nTIMESTAMP ANALYSIS")

    timestamps = [
        row.get("DATE", "").strip()
        for row in rows
        if row.get("DATE", "").strip()
    ]

    unique_timestamps = set(timestamps)

    print(f"Valid timestamp strings: {len(timestamps)}")
    print(f"Unique timestamps: {len(unique_timestamps)}")
    print(f"Duplicate timestamps: {len(timestamps) - len(unique_timestamps)}")

    if timestamps:
        print(f"First timestamp: {min(timestamps)}")
        print(f"Last timestamp: {max(timestamps)}")


def main():

    files = sorted(DATA_DIR.glob("*.psv"))

    print(f"Found {len(files)} station files.")

    for file_path in files:
        analyze_station(file_path)


if __name__ == "__main__":
    main()
