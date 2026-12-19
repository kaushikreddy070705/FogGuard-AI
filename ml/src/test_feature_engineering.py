
from backend.app.schemas import PredictionRequest
from backend.app.services.feature_engineering import (
    FEATURE_NAMES,
    build_feature_dataframe,
)


sample_request = PredictionRequest(
    current_weather={
        "temperature": 12.5,
        "dew_point_temperature": 11.0,
        "relative_humidity": 92.0,
        "wind_speed": 0.5,
        "wind_direction_degrees": 45.0,
    },
    previous_weather={
        "temperature": 14.0,
        "dew_point_temperature": 10.5,
        "relative_humidity": 85.0,
        "wind_speed": 1.2,
    },
)

features = build_feature_dataframe(sample_request)

print("=" * 65)
print("FOGGUARD AI - FEATURE ENGINEERING TEST")
print("=" * 65)

print("\nGENERATED FEATURES")
print(features.to_string(index=False))

print("\nFEATURE COUNT:", len(features.columns))
print("FEATURE ORDER CORRECT:", list(features.columns) == FEATURE_NAMES)

print("\nTEMPERATURE CHANGE:", features.iloc[0]["temperature_change_3h"])
print("CURRENT SPREAD:", features.iloc[0]["temperature_dewpoint_spread"])
print(
    "SPREAD CHANGE:",
    features.iloc[0]["temperature_dewpoint_spread_change_3h"],
)

assert len(features.columns) == 12
assert list(features.columns) == FEATURE_NAMES
assert features.iloc[0]["temperature_change_3h"] == -1.5
assert features.iloc[0]["temperature_dewpoint_spread"] == 1.5
assert features.iloc[0]["temperature_dewpoint_spread_change_3h"] == -2.0

print("\nALL FEATURE ENGINEERING TESTS PASSED")
