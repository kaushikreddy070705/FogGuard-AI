
import csv
from pathlib import Path
from collections import Counter

DATA_DIR = Path("ml/data/raw")

def analyze(path):

    with path.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        rows = list(csv.DictReader(file, delimiter="|"))

    print("\n" + "=" * 70)
    print(path.name)
    print("=" * 70)

    for element in ["wind_direction", "wind_speed"]:

        measurement = Counter(
            row.get(f"{element}_Measurement_Code", "").strip()
            for row in rows
        )

        quality = Counter(
            row.get(f"{element}_Quality_Code", "").strip()
            for row in rows
        )

        print(f"\n{element.upper()}")
        print("Measurement codes:", measurement)
        print("Quality codes:", quality)

    calm_records = [
        row for row in rows
        if row.get("wind_direction_Measurement_Code", "").strip() == "C"
    ]

    print("\nCALM-CODE RECORDS")
    print("Total:", len(calm_records))

    print(
        "Direction 999:",
        sum(float(row["wind_direction"]) == 999 for row in calm_records)
    )

    print(
        "Wind speed zero:",
        sum(float(row["wind_speed"]) == 0 for row in calm_records)
    )


def main():

    for path in sorted(DATA_DIR.glob("*.psv")):
        analyze(path)


if __name__ == "__main__":
    main()
