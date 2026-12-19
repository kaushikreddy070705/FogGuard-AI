
import csv
from pathlib import Path

DATA_DIR = Path("ml/data/raw")

for path in sorted(DATA_DIR.glob("*.psv")):

    with path.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        rows = csv.DictReader(file, delimiter="|")

        for row in rows:

            direction_code = row.get(
                "wind_direction_Measurement_Code", ""
            ).strip()

            if direction_code == "V":

                print("\n" + "=" * 65)
                print("FILE:", path.name)

                for field in [
                    "STATION",
                    "Station_name",
                    "DATE",
                    "wind_speed",
                    "wind_direction",
                    "wind_direction_Measurement_Code",
                    "wind_direction_Quality_Code",
                    "wind_speed_Measurement_Code",
                    "wind_speed_Quality_Code",
                    "visibility",
                    "visibility_Quality_Code",
                ]:

                    print(f"{field}: {row.get(field, '')}")
