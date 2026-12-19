
from backend.app.schemas import PredictionRequest
from backend.app.services.prediction_service import (
    model,
    predict_weather_risk,
)

print("=" * 65)
print("FOGGUARD AI - MODEL PREDICTION SERVICE TEST")
print("=" * 65)

print("\nMODEL LOADED:", type(model).__name__)
print("MODEL CLASSES:", model.classes_)

sample_request = PredictionRequest(
    current_weather={
        "observed_at": "2021-12-17T09:00:00+05:30",
        "temperature": 12.5,
        "dew_point_temperature": 11.0,
        "relative_humidity": 92.0,
        "wind_speed": 0.5,
        "wind_direction_degrees": 45.0,
    },
    previous_weather={
        "observed_at": "2021-12-17T06:00:00+05:30",
        "temperature": 14.0,
        "dew_point_temperature": 10.5,
        "relative_humidity": 85.0,
        "wind_speed": 1.2,
    },
)

result = predict_weather_risk(sample_request)

print("\nPREDICTION RESULT")
print("Predicted risk:", result["predicted_risk"])
print("Prediction horizon:", result["prediction_horizon"])

print("\nCLASS PROBABILITIES")
for risk, probability in result["class_probabilities"].items():
    print(f"{risk}: {probability:.4f}")

print("\nPROBABILITY SUM:")
print(sum(result["class_probabilities"].values()))

assert result["predicted_risk"] in ["HIGH", "MODERATE", "LOW"]
assert set(result["class_probabilities"]) == {
    "HIGH", "MODERATE", "LOW"
}
assert abs(
    sum(result["class_probabilities"].values()) - 1.0
) < 0.001

print("\nALL PREDICTION SERVICE TESTS PASSED")
