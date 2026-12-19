
import csv
from collections import Counter
from datetime import datetime
from pathlib import Path

DATA_DIR = Path("ml/data/raw")

def inspect_station(file_path):
    print("\n" + "=" * 75)
    print(f"FILE: {file_path.name}")
    print("=" * 75)

    with file_path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file, delimiter="|")
        rows = list(reader)

    if not rows:
        print("No records found.")
        return

    first = rows[0]

    station_id = first.get("STATION", "Unknown")
    station_name = first.get("Station_name", "Unknown")

    timestamps = []
    visibility_values = []
    visibility_quality = Counter()
    visibility_measurement = Counter()
    feature_counts = Counter()

    for row in rows:
        date_text = row.get("DATE", "").strip()

        if date_text:
            try:
                timestamps.append(datetime.fromisoformat(date_text))
            except ValueError:
                pass

        value = row.get("visibility", "").strip()

        if value:
            try:
                visibility_values.append(float(value))
            except ValueError:
                pass

        visibility_quality[row.get("visibility_Quality_Code", "Missing")] += 1
        visibility_measurement[row.get("visibility_Measurement_Code", "Missing")] += 1

        for feature in [
            "temperature",
            "dew_point_temperature",
            "relative_humidity",
            "wind_speed",
            "wind_direction",
            "station_level_pressure",
            "precipitation",
        ]:
            if row.get(feature, "").strip():
                feature_counts[feature] += 1

    timestamps.sort()
    visibility_frequency = Counter(visibility_values)

    print(f"Station ID: {station_id}")
    print(f"Station name: {station_name}")
    print(f"Total records: {len(rows)}")
    print(f"Valid timestamps: {len(timestamps)}")

    if timestamps:
        print(f"First timestamp: {timestamps[0]}")
        print(f"Last timestamp:  {timestamps[-1]}")

        intervals = Counter(
            (timestamps[i] - timestamps[i - 1]).total_seconds() / 3600
            for i in range(1, len(timestamps))
        )

        print("\nTimestamp interval distribution (hours):")
        for interval, count in sorted(intervals.items()):
            print(f"  {interval:g} hours: {count}")

        gaps = sum(
            1 for interval in intervals.elements() if interval > 3
        )
        print(f"Intervals longer than 3 hours: {gaps}")

    print("\nVisibility:")
    print(f"Valid visibility observations: {len(visibility_values)}")
    print(f"Unique visibility values: {len(visibility_frequency)}")

    if visibility_values:
        print(f"Minimum visibility: {min(visibility_values)}")
        print(f"Maximum visibility: {max(visibility_values)}")
        print("Visibility frequency:")
        for value, count in sorted(visibility_frequency.items()):
            print(f"  {value}: {count}")

    print("\nVisibility quality codes:")
    for code, count in sorted(visibility_quality.items()):
        print(f"  {code}: {count}")

    print("\nVisibility measurement codes:")
    for code, count in sorted(visibility_measurement.items()):
        print(f"  {code}: {count}")

    print("\nWeather feature availability:")
    for feature, count in feature_counts.items():
        percentage = count / len(rows) * 100
        print(f"  {feature}: {count}/{len(rows)} ({percentage:.2f}%)")


def main():
    files = sorted(DATA_DIR.glob("*.psv"))

    if not files:
        print(f"No PSV files found in {DATA_DIR}")
        return

    print(f"Found {len(files)} station files.")

    for file_path in files:
        inspect_station(file_path)


if __name__ == "__main__":
    main()
