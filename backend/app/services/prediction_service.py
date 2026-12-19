
from pathlib import Path

import joblib

from backend.app.schemas import PredictionRequest
from backend.app.services.feature_engineering import (
    build_feature_dataframe,
    FEATURE_NAMES,
)


# Resolve the project root independently of the terminal's working directory.
PROJECT_ROOT = Path(__file__).resolve().parents[3]
MODEL_PATH = PROJECT_ROOT / "ml" / "models" / "random_forest_v2.joblib"


def load_model():
    """Load the trained Random Forest V2 pipeline."""

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Trained model not found: {MODEL_PATH}"
        )

    model = joblib.load(MODEL_PATH)
    model.named_steps["classifier"].n_jobs = 1

    if list(model.feature_names_in_) != FEATURE_NAMES:
        raise ValueError(
            "Model feature names or order do not match "
            "the feature-engineering service."
        )

    return model


# Load the model once when this module is imported.
model = load_model()


def predict_weather_risk(request: PredictionRequest) -> dict:
    """Generate a three-hour-ahead visibility-risk prediction."""

    features = build_feature_dataframe(request)

    predicted_class = str(model.predict(features)[0])

    probabilities = model.predict_proba(features)[0]

    # Use the model's actual class order.
    class_probabilities = {
        str(class_name): round(float(probability), 4)
        for class_name, probability in zip(
            model.classes_,
            probabilities,
        )
    }

    return {
        "predicted_risk": predicted_class,
        "prediction_horizon": "3 hours",
        "class_probabilities": class_probabilities,
        "model": "Random Forest V2",
        "experimental": True,
    }
