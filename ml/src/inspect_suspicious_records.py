
import csv
from pathlib import Path

DATA_DIR = Path("ml/data/raw")

CHECKS = {
    "wind_direction": lambda x: x == 999,
    "wind_speed": lambda x: x > 20,
    "relative_humidity": lambda x: x < 0 or x > 100,
    "temperature": lambda x: x < -10 or x > 55,
    "dew_point_temperature": lambda x: x < -30 or x > 40,
    "visibility": lambda x: x < 0 or x > 50,
}

METADATA_FIELDS = [
    "STATION",
    "Station_name",
    "DATE",
    "temperature",
    "dew_point_temperature",
    "relative_humidity",
    "wind_speed",
    "wind_direction",
    "visibility",
    "wind_direction_Measurement_Code",
    "wind_direction_Quality_Code",
    "wind_direction_Report_Type",
    "wind_direction_Source_Code",
    "wind_direction_Source_Station_ID",
    "wind_speed_Measurement_Code",
    "wind_speed_Quality_Code",
    "wind_speed_Source_Code",
    "visibility_Measurement_Code",
    "visibility_Quality_Code",
    "visibility_Source_Code",
]

def inspect_file(path):

    with path.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        rows = csv.DictReader(file, delimiter="|")

        for row in rows:

            for feature, condition in CHECKS.items():

                try:
                    value = float(row[feature])
                except (ValueError, TypeError, KeyError):
                    continue

                if condition(value):

                    print("\n" + "-" * 75)
                    print(f"FILE: {path.name}")
                    print(f"CHECK: {feature} = {value}")

                    for field in METADATA_FIELDS:
                        if field in row:
                            print(f"{field}: {row[field]}")


def main():

    for path in sorted(DATA_DIR.glob("*.psv")):
        inspect_file(path)


if __name__ == "__main__":
    main()
