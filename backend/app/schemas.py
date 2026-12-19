
from datetime import datetime, timedelta

from pydantic import BaseModel, Field, model_validator


class WeatherObservation(BaseModel):
    """Weather measurements at a specific observation time."""

    observed_at: datetime = Field(
        ...,
        description="Timezone-aware observation timestamp",
    )

    temperature: float = Field(..., ge=-100, le=70)
    dew_point_temperature: float = Field(..., ge=-100, le=70)
    relative_humidity: float = Field(..., ge=0, le=100)
    wind_speed: float = Field(..., ge=0)


class CurrentWeather(WeatherObservation):
    wind_direction_degrees: float = Field(
        ..., ge=0, lt=360
    )


class PredictionRequest(BaseModel):
    current_weather: CurrentWeather
    previous_weather: WeatherObservation

    @model_validator(mode="after")
    def validate_observations(self):
        current = self.current_weather
        previous = self.previous_weather

        # Require timezone-aware timestamps.
        if (
            current.observed_at.tzinfo is None
            or current.observed_at.utcoffset() is None
        ):
            raise ValueError(
                "Current observation timestamp must include a timezone."
            )

        if (
            previous.observed_at.tzinfo is None
            or previous.observed_at.utcoffset() is None
        ):
            raise ValueError(
                "Previous observation timestamp must include a timezone."
            )

        # Require exactly three hours between observations.
        time_difference = (
            current.observed_at - previous.observed_at
        )

        if time_difference != timedelta(hours=3):
            raise ValueError(
                "Previous observation must be exactly 3 hours "
                "before the current observation."
            )

        # Validate dew point values.
        if current.dew_point_temperature > current.temperature:
            raise ValueError(
                "Current dew point cannot exceed current temperature."
            )

        if previous.dew_point_temperature > previous.temperature:
            raise ValueError(
                "Previous dew point cannot exceed previous temperature."
            )

        return self
