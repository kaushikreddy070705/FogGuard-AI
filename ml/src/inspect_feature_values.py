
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
    "visibility",
]

def inspect_file(path):

    with path.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        rows = list(csv.DictReader(file, delimiter="|"))

    print("\n" + "=" * 75)
    print(f"FILE: {path.name}")
    print("=" * 75)

    for feature in FEATURES:

        values = []

        for row in rows:
            try:
                value = float(row[feature])
                values.append(value)
            except (ValueError, TypeError):
                continue

        if not values:
            print(f"\n{feature}: No valid numeric values")
            continue

        print(f"\n{feature}")
        print(f"Minimum: {min(values)}")
        print(f"Maximum: {max(values)}")
        print(f"Unique values: {len(set(values))}")

        # Display most frequent values
        counts = Counter(values)

        print("Most frequent values:")
        for value, count in counts.most_common(10):
            print(f"  {value}: {count}")

        # Inspect suspicious sentinel-like values
        suspicious = [
            value for value in values
            if value in (999, 9999, 99999, -9999)
        ]

        if suspicious:
            print(f"Potential sentinel values: {Counter(suspicious)}")


def main():

    for path in sorted(DATA_DIR.glob("*.psv")):
        inspect_file(path)


if __name__ == "__main__":
    main()
