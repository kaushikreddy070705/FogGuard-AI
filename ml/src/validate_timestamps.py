import csv
from pathlib import Path
from datetime import datetime, timedelta

path = Path("ml/data/raw/GHCNh_INMU0020548_2021.psv")

with path.open("r", encoding="utf-8", newline="") as file:
    reader = csv.DictReader(file, delimiter="|")
    timestamps = [
        datetime.fromisoformat(row["DATE"])
        for row in reader
        if row.get("DATE")
    ]

timestamps.sort()

start = datetime(2021, 1, 1, 0, 0)
end = datetime(2021, 12, 31, 21, 0)

expected = []
current = start

while current <= end:
    expected.append(current)
    current += timedelta(hours=3)

actual_counts = {}
for timestamp in timestamps:
    actual_counts[timestamp] = actual_counts.get(timestamp, 0) + 1

missing = [timestamp for timestamp in expected if timestamp not in actual_counts]
duplicates = {
    timestamp: count
    for timestamp, count in actual_counts.items()
    if count > 1
}

print("\n========== TIMESTAMP VALIDATION ==========")
print("Expected timestamps:", len(expected))
print("Actual records:", len(timestamps))
print("Unique timestamps:", len(actual_counts))
print("Missing timestamps:", len(missing))
print("Duplicate timestamps:", len(duplicates))

print("\nFirst 15 missing timestamps:")
for timestamp in missing[:15]:
    print(timestamp)

print("\nDuplicate timestamp details:")
for timestamp, count in duplicates.items():
    print(timestamp, "appears", count, "times")

print("\n==========================================")
