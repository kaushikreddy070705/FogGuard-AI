
from datetime import datetime, timedelta, timezone

import httpx

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"

HOURLY_VARIABLES = [
    "temperature_2m",
    "dew_point_2m",
    "relative_humidity_2m",
    "wind_speed_10m",
    "wind_direction_10m",
]


def parse_provider_time(value: str) -> datetime:
    """Parse Open-Meteo timestamps. The request uses UTC."""
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))

    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)

    return parsed.astimezone(timezone.utc)


async def fetch_weather_observations(
    latitude: float,
    longitude: float,
) -> dict:
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": ",".join(HOURLY_VARIABLES),
        "past_hours": 12,
        "forecast_hours": 0,
        "timezone": "UTC",
        "wind_speed_unit": "ms",
        "temperature_unit": "celsius",
    }

    try:
        async with httpx.AsyncClient(timeout=25.0) as client:
            response = await client.get(OPEN_METEO_URL, params=params)
            response.raise_for_status()
            data = response.json()

    except httpx.TimeoutException as exc:
        raise ValueError("Weather provider request timed out.") from exc
    except httpx.HTTPStatusError as exc:
        raise ValueError(
            f"Weather provider returned HTTP {exc.response.status_code}."
        ) from exc
    except httpx.RequestError as exc:
        raise ValueError("Could not connect to the weather provider.") from exc

    hourly = data.get("hourly")
    if not hourly or not hourly.get("time"):
        raise ValueError("Weather provider returned no hourly observations.")

    times = hourly["time"]

    for variable in HOURLY_VARIABLES:
        if variable not in hourly or len(hourly[variable]) != len(times):
            raise ValueError(f"Missing or incomplete weather variable: {variable}")

    parsed_times = [parse_provider_time(value) for value in times]
    now = datetime.now(timezone.utc)

    eligible = [
        (timestamp, index)
        for index, timestamp in enumerate(parsed_times)
        if timestamp <= now
        and timestamp.minute == 0
        and timestamp.second == 0
        and timestamp.hour % 3 == 0
    ]

    if not eligible:
        raise ValueError(
            "No completed three-hour-aligned weather observation is available."
        )

    current_time, current_index = max(eligible, key=lambda item: item[0])
    previous_time = current_time - timedelta(hours=3)

    previous_matches = [
        index
        for index, timestamp in enumerate(parsed_times)
        if timestamp == previous_time
    ]

    if not previous_matches:
        raise ValueError(
            "The weather provider did not return the observation "
            "three hours before the latest observation."
        )

    previous_index = previous_matches[0]

    def read_value(variable: str, index: int) -> float:
        value = hourly[variable][index]
        if value is None:
            raise ValueError(f"Weather value {variable} is missing.")

        try:
            return float(value)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"Invalid value for {variable}.") from exc

    def make_observation(index: int, timestamp: datetime) -> dict:
        observation = {
            "observed_at": timestamp.isoformat(),
            "temperature": read_value("temperature_2m", index),
            "dew_point_temperature": read_value("dew_point_2m", index),
            "relative_humidity": read_value("relative_humidity_2m", index),
            "wind_speed": read_value("wind_speed_10m", index),
        }

        if observation["dew_point_temperature"] > observation["temperature"]:
            raise ValueError("Weather data failed dew point validation.")

        return observation

    current_weather = make_observation(current_index, current_time)
    current_weather["wind_direction_degrees"] = read_value(
        "wind_direction_10m", current_index
    )

    previous_weather = make_observation(previous_index, previous_time)

    return {
        "location": {
            "latitude": data.get("latitude"),
            "longitude": data.get("longitude"),
            "timezone": data.get("timezone"),
        },
        "source": "Open-Meteo",
        "data_type": "weather_model_estimates",
        "current_weather": current_weather,
        "previous_weather": previous_weather,
    }
