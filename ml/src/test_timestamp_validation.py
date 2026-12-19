
from pydantic import ValidationError

from backend.app.schemas import PredictionRequest


def create_request(previous_time: str):
    return PredictionRequest(
        current_weather={
            "observed_at": "2021-12-17T09:00:00+05:30",
            "temperature": 12.5,
            "dew_point_temperature": 11.0,
            "relative_humidity": 92.0,
            "wind_speed": 0.5,
            "wind_direction_degrees": 45.0,
        },
        previous_weather={
            "observed_at": previous_time,
            "temperature": 14.0,
            "dew_point_temperature": 10.5,
            "relative_humidity": 85.0,
            "wind_speed": 1.2,
        },
    )


print("=" * 60)
print("FOGGUARD AI - TIMESTAMP VALIDATION TEST")
print("=" * 60)

# Test 1: Exactly three hours apart.
try:
    create_request("2021-12-17T06:00:00+05:30")
    print("\nPASS: Valid three-hour interval accepted.")
except ValidationError as error:
    print("\nFAIL: Valid interval rejected.")
    print(error)
    raise

# Test 2: Four hours apart.
try:
    create_request("2021-12-17T05:00:00+05:30")
    raise AssertionError("Four-hour interval was incorrectly accepted.")
except ValidationError:
    print("PASS: Invalid four-hour interval rejected.")

# Test 3: Timezone missing.
try:
    create_request("2021-12-17T06:00:00")
    raise AssertionError("Timezone-naive timestamp was incorrectly accepted.")
except ValidationError:
    print("PASS: Timestamp without timezone rejected.")

print("\nALL TIMESTAMP VALIDATION TESTS PASSED")
