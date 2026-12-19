import csv
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

path = Path("ml/data/raw/GHCNh_INMU0020548_2021.psv")

rows = []
visibility_counts = Counter()
quality_counts = Counter()
measurement_counts = Counter()
source_counts = Counter()

with path.open("r", encoding="utf-8", newline="") as file:
    reader = csv.DictReader(file, delimiter="|")

    for row in reader:
        rows.append(row)

        value = (row.get("visibility") or "").strip()
        if value:
            visibility_counts[value] += 1
            quality_counts[row.get("visibility_Quality_Code", "")] += 1
            measurement_counts[
                row.get("visibility_Measurement_Code", "")
            ] += 1
            source_counts[
                row.get("visibility_Source_Code", "")
            ] += 1

dates = [
    datetime.fromisoformat(row["DATE"])
    for row in rows
    if row.get("DATE")
]

dates.sort()

gaps = []
for previous, current in zip(dates, dates[1:]):
    difference = current - previous
    if difference != timedelta(hours=3):
        gaps.append((previous, current, difference))

print("\n========== DEEP DATA INSPECTION ==========")
print("Total records:", len(rows))
print("First timestamp:", dates[0] if dates else "None")
print("Last timestamp:", dates[-1] if dates else "None")
print("Unique visibility values:", len(visibility_counts))

print("\nVisibility frequency:")
for value, count in sorted(visibility_counts.items()):
    print(f"  {value}: {count}")

print("\nVisibility quality codes:")
for code, count in quality_counts.items():
    print(f"  {code or '(blank)'}: {count}")

print("\nVisibility measurement codes:")
for code, count in measurement_counts.items():
    print(f"  {code or '(blank)'}: {count}")

print("\nVisibility source codes:")
for code, count in source_counts.items():
    print(f"  {code or '(blank)'}: {count}")

print("\nUnexpected timestamp intervals:", len(gaps))
for previous, current, difference in gaps[:10]:
    print(f"  {previous} -> {current}: {difference}")

print("\n==========================================")
