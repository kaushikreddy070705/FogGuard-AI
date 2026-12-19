import csv
from collections import Counter
from pathlib import Path

DATA_FILE = Path("ml/data/raw/GHCNh_INMU0020548_2021.psv")

if not DATA_FILE.exists():
    raise FileNotFoundError(f"Dataset not found: {DATA_FILE}")

total_rows = 0
visibility_values = []
missing_visibility = 0
quality_codes = Counter()
sample_rows = []

with DATA_FILE.open("r", encoding="utf-8", newline="") as file:
    reader = csv.DictReader(file, delimiter="|")

    print("TOTAL COLUMNS:", len(reader.fieldnames))
    print("VISIBILITY COLUMN EXISTS:", "visibility" in reader.fieldnames)

    required_columns = [
        "DATE",
        "temperature",
        "dew_point_temperature",
        "relative_humidity",
        "wind_speed",
        "visibility",
        "visibility_Quality_Code",
    ]

    missing_columns = [
        column for column in required_columns
        if column not in reader.fieldnames
    ]

    if missing_columns:
        raise ValueError(f"Missing expected columns: {missing_columns}")

    for row in reader:
        total_rows += 1

        value = (row.get("visibility") or "").strip()
        quality = (row.get("visibility_Quality_Code") or "").strip()

        if value:
            try:
                visibility_values.append(float(value))
                quality_codes[quality or "(blank)"] += 1
            except ValueError:
                pass
        else:
            missing_visibility += 1

        if len(sample_rows) < 5:
            sample_rows.append({
                "DATE": row["DATE"],
                "temperature": row["temperature"],
                "dew_point_temperature": row["dew_point_temperature"],
                "relative_humidity": row["relative_humidity"],
                "wind_speed": row["wind_speed"],
                "visibility": value,
                "visibility_Quality_Code": quality,
            })

print("\n========== DATASET INSPECTION ==========")
print("Total observations:", total_rows)
print("Non-empty numeric visibility:", len(visibility_values))
print("Missing or non-numeric visibility:", total_rows - len(visibility_values))

if visibility_values:
    print("Minimum visibility:", min(visibility_values))
    print("Maximum visibility:", max(visibility_values))
    print("Unique visibility values:", len(set(visibility_values)))

print("\nVisibility quality-code counts:")
for code, count in quality_codes.most_common():
    print(f"  {code}: {count}")

print("\nFirst five observations:")
for observation in sample_rows:
    print(observation)

print("\n========================================")
