
import math

import pandas as pd

from backend.app.schemas import PredictionRequest


# This order MUST match the training feature order.
FEATURE_NAMES = [
    "temperature",
    "dew_point_temperature",
    "temperature_dewpoint_spread",
    "relative_humidity",
    "wind_speed",
    "wind_direction_sin",
    "wind_direction_cos",
    "temperature_change_3h",
    "dew_point_temperature_change_3h",
    "relative_humidity_change_3h",
    "wind_speed_change_3h",
    "temperature_dewpoint_spread_change_3h",
]


def build_feature_dataframe(
    request: PredictionRequest,
) -> pd.DataFrame:
    """
    Convert current and previous weather observations into
    the 12 features expected by Random Forest V2.
    """

    current = request.current_weather
    previous = request.previous_weather

    # Calculate temperature-dewpoint spread.
    current_spread = (
        current.temperature - current.dew_point_temperature
    )

    previous_spread = (
        previous.temperature - previous.dew_point_temperature
    )

    # Convert wind direction from degrees to radians.
    direction_radians = math.radians(
        current.wind_direction_degrees
    )

    # Circular encoding of wind direction.
    wind_direction_sin = math.sin(direction_radians)
    wind_direction_cos = math.cos(direction_radians)

    features = {
        "temperature": current.temperature,
        "dew_point_temperature": current.dew_point_temperature,
        "temperature_dewpoint_spread": current_spread,
        "relative_humidity": current.relative_humidity,
        "wind_speed": current.wind_speed,
        "wind_direction_sin": wind_direction_sin,
        "wind_direction_cos": wind_direction_cos,
        "temperature_change_3h": (
            current.temperature - previous.temperature
        ),
        "dew_point_temperature_change_3h": (
            current.dew_point_temperature
            - previous.dew_point_temperature
        ),
        "relative_humidity_change_3h": (
            current.relative_humidity
            - previous.relative_humidity
        ),
        "wind_speed_change_3h": (
            current.wind_speed - previous.wind_speed
        ),
        "temperature_dewpoint_spread_change_3h": (
            current_spread - previous_spread
        ),
    }

    # Preserve exact training feature order.
    dataframe = pd.DataFrame(
        [[features[name] for name in FEATURE_NAMES]],
        columns=FEATURE_NAMES,
    )

    if not dataframe.map(math.isfinite).all().all():
        raise ValueError("Weather features must contain finite numbers.")

    return dataframe
