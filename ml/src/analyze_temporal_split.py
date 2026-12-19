
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

DATA_PATH = ROOT / "ml/data/processed/forecasting_dataset_3h.csv"

df = pd.read_csv(DATA_PATH)

df["DATE"] = pd.to_datetime(df["DATE"])
df["future_DATE"] = pd.to_datetime(df["future_DATE"])

df = df.sort_values("DATE").reset_index(drop=True)

# Use unique input timestamps to determine chronological boundaries.
timestamps = pd.Index(sorted(df["DATE"].unique()))

train_index = int(len(timestamps) * 0.70)
validation_index = int(len(timestamps) * 0.85)

validation_start = timestamps[train_index]
test_start = timestamps[validation_index]

# Purged chronological splits:
# Every target must occur before the next split begins.
train = df[
    (df["DATE"] < validation_start)
    & (df["future_DATE"] < validation_start)
].copy()

validation = df[
    (df["DATE"] >= validation_start)
    & (df["DATE"] < test_start)
    & (df["future_DATE"] < test_start)
].copy()

test = df[
    (df["DATE"] >= test_start)
].copy()

print("=" * 75)
print("CHRONOLOGICAL TRAIN / VALIDATION / TEST SPLIT AUDIT")
print("=" * 75)

print("\n1. SPLIT BOUNDARIES")
print("-" * 60)

print("Total unique timestamps:", len(timestamps))
print("Validation starts:", validation_start)
print("Test starts:", test_start)

print("\n2. SPLIT SIZES")
print("-" * 60)

for name, subset in [
    ("TRAIN", train),
    ("VALIDATION", validation),
    ("TEST", test),
]:
    print(f"\n{name}")
    print("Rows:", len(subset))

    if len(subset):
        print("Input start:", subset["DATE"].min())
        print("Input end:", subset["DATE"].max())
        print("Target start:", subset["future_DATE"].min())
        print("Target end:", subset["future_DATE"].max())

print("\n3. TARGET CLASS DISTRIBUTION")
print("-" * 60)

for name, subset in [
    ("TRAIN", train),
    ("VALIDATION", validation),
    ("TEST", test),
]:
    print(f"\n{name}")
    print(subset["future_risk_level"].value_counts())
    print(
        (subset["future_risk_level"].value_counts(normalize=True) * 100)
        .round(2)
    )

print("\n4. CLASS DISTRIBUTION BY STATION")
print("-" * 60)

for name, subset in [
    ("TRAIN", train),
    ("VALIDATION", validation),
    ("TEST", test),
]:
    print(f"\n{name}")
    print(
        pd.crosstab(
            subset["Station_name"],
            subset["future_risk_level"]
        )
    )

print("\n5. BOUNDARY LEAKAGE CHECK")
print("-" * 60)

print(
    "Latest training target:",
    train["future_DATE"].max()
)

print(
    "Validation begins:",
    validation_start
)

print(
    "Latest validation target:",
    validation["future_DATE"].max()
)

print(
    "Test begins:",
    test_start
)

assert train["future_DATE"].max() < validation_start
assert validation["future_DATE"].max() < test_start
assert (train["DATE"] < validation_start).all()
assert (validation["DATE"] >= validation_start).all()
assert (test["DATE"] >= test_start).all()

print("\nAll chronological boundary checks passed.")

print("\nTEMPORAL SPLIT AUDIT COMPLETE")
