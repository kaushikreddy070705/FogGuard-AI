
from pathlib import Path
import joblib

MODEL_PATH = Path("ml/models/random_forest_v2.joblib")

print("=" * 70)
print("FOGGUARD AI - SAVED MODEL INSPECTION")
print("=" * 70)

if not MODEL_PATH.exists():
    raise FileNotFoundError(f"Model not found: {MODEL_PATH}")

model = joblib.load(MODEL_PATH)

print("\n1. MODEL TYPE")
print(type(model))

print("\n2. PIPELINE STEPS")
if hasattr(model, "named_steps"):
    for name, step in model.named_steps.items():
        print(f"{name}: {type(step).__name__}")
else:
    print("No pipeline steps found.")

print("\n3. EXPECTED INPUT FEATURES")
if hasattr(model, "feature_names_in_"):
    for index, feature in enumerate(model.feature_names_in_, start=1):
        print(f"{index}. {feature}")
else:
    print("feature_names_in_ is unavailable.")

print("\n4. EXPECTED FEATURE COUNT")
if hasattr(model, "n_features_in_"):
    print(model.n_features_in_)
else:
    print("Unavailable")

print("\n5. CLASS LABELS")
if hasattr(model, "classes_"):
    print(model.classes_)
else:
    print("classes_ unavailable.")

print("\n6. MODEL INSPECTION COMPLETE")
