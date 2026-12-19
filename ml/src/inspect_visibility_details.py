
import csv
from pathlib import Path
from collections import Counter

FILE_PATH = Path(
    "ml/data/raw/GHCNh_INU042123-1_2021.psv"
)

def main():

    if not FILE_PATH.exists():
        raise FileNotFoundError(FILE_PATH)

    with FILE_PATH.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file, delimiter="|")
        rows = list(reader)

    print("=" * 80)
    print("GANGANAGAR VISIBILITY ANALYSIS")
    print("=" * 80)

    print(f"Total observations: {len(rows)}")

    # 1. Visibility distribution

    visibility_counts = Counter()

    for row in rows:
        try:
            value = float(row["visibility"])
            visibility_counts[value] += 1
        except (ValueError, TypeError):
            continue

    print("\nVISIBILITY DISTRIBUTION")

    for value, count in sorted(visibility_counts.items()):
        print(f"{value}: {count}")

    # 2. Quality and source distributions

    for field in [
        "visibility_Quality_Code",
        "visibility_Measurement_Code",
        "visibility_Source_Code",
        "visibility_Report_Type",
    ]:

        counts = Counter(
            row.get(field, "").strip()
            for row in rows
        )

        print(f"\n{field}")

        for key, count in counts.items():
            print(f"{key}: {count}")

    # 3. Inspect low visibility and unusually high values

    print("\nDETAILED WEATHER OBSERVATIONS")
    print("-" * 100)

    inspected = 0
    limit = 30

    for row in rows:

        try:
            visibility = float(row["visibility"])
        except (ValueError, TypeError):
            continue

        if visibility <= 0.5 or visibility > 10:

            print(f"\nDate: {row.get('DATE')}")
            print(f"Visibility: {visibility}")
            print(f"Temperature: {row.get('temperature')}")
            print(f"Dew point: {row.get('dew_point_temperature')}")
            print(f"Relative humidity: {row.get('relative_humidity')}")
            print(f"Wind speed: {row.get('wind_speed')}")
            print(f"Wind direction: {row.get('wind_direction')}")
            print(f"Quality code: {row.get('visibility_Quality_Code')}")
            print(f"Measurement code: {row.get('visibility_Measurement_Code')}")
            print(f"Source code: {row.get('visibility_Source_Code')}")
            print(f"Report type: {row.get('visibility_Report_Type')}")

            inspected += 1

            if inspected >= limit:
                break

    print("\n" + "=" * 80)
    print(f"Displayed {inspected} detailed observations.")
    print("Analysis completed.")
    print("=" * 80)


if __name__ == "__main__":
    main()
