"""Data models for weather forecast information."""

from __future__ import annotations

from pydantic import BaseModel, Field, field_validator


class OpenWeatherMain(BaseModel):
    """Temperature and atmospheric data from the OpenWeatherMap API.

    Attributes:
        temp: Current temperature in Celsius (when units=metric).
        feels_like: Perceived temperature in Celsius.
        humidity: Relative humidity percentage.
        pressure: Atmospheric pressure in hPa.
    """

    temp: float
    feels_like: float
    humidity: int
    pressure: int


class OpenWeatherWind(BaseModel):
    """Wind data from the OpenWeatherMap API.

    Attributes:
        speed: Wind speed in meters per second.
        deg: Wind direction in degrees.
    """

    speed: float
    deg: int | None = None


class OpenWeatherWeatherItem(BaseModel):
    """Weather condition summary from the OpenWeatherMap API.

    Attributes:
        main: Short condition label (e.g. "Clear", "Rain").
        description: Detailed condition description.
        icon: OpenWeatherMap icon code.
    """

    main: str
    description: str
    icon: str


class OpenWeatherSys(BaseModel):
    """System metadata from the OpenWeatherMap API.

    Attributes:
        country: ISO 3166-1 alpha-2 country code.
    """

    country: str


class OpenWeatherResponse(BaseModel):
    """Raw response schema for the OpenWeatherMap current weather endpoint."""

    name: str
    main: OpenWeatherMain
    weather: list[OpenWeatherWeatherItem]
    wind: OpenWeatherWind
    sys: OpenWeatherSys
    visibility: int | None = None

    @field_validator("weather")
    @classmethod
    def validate_weather_not_empty(
        cls, value: list[OpenWeatherWeatherItem]
    ) -> list[OpenWeatherWeatherItem]:
        """Ensure at least one weather condition is present in the response.

        Args:
            value: List of weather condition items from the API.

        Returns:
            The validated weather list.

        Raises:
            ValueError: If the weather list is empty.
        """
        if not value:
            raise ValueError("Weather data must contain at least one condition.")
        return value

    def to_forecast(self) -> WeatherForecast:
        """Convert the API response into a domain-level forecast model.

        Returns:
            A WeatherForecast instance ready for display or further processing.
        """
        condition = self.weather[0]
        return WeatherForecast(
            city=self.name,
            country=self.sys.country,
            temperature_c=self.main.temp,
            feels_like_c=self.main.feels_like,
            humidity=self.main.humidity,
            pressure_hpa=self.main.pressure,
            description=condition.description,
            condition=condition.main,
            icon=condition.icon,
            wind_speed_ms=self.wind.speed,
            wind_direction_deg=self.wind.deg,
            visibility_m=self.visibility,
        )


class WeatherForecast(BaseModel):
    """Domain model representing current weather for a city.

    Attributes:
        city: City name returned by the API.
        country: Country code of the city.
        temperature_c: Current temperature in Celsius.
        feels_like_c: Perceived temperature in Celsius.
        humidity: Relative humidity percentage.
        pressure_hpa: Atmospheric pressure in hectopascals.
        description: Human-readable weather description.
        condition: Short weather condition label.
        icon: OpenWeatherMap icon code.
        wind_speed_ms: Wind speed in meters per second.
        wind_direction_deg: Wind direction in degrees, if available.
        visibility_m: Visibility distance in meters, if available.
    """

    city: str
    country: str
    temperature_c: float = Field(description="Current temperature in Celsius.")
    feels_like_c: float = Field(description="Perceived temperature in Celsius.")
    humidity: int = Field(ge=0, le=100, description="Relative humidity percentage.")
    pressure_hpa: int = Field(description="Atmospheric pressure in hPa.")
    description: str
    condition: str
    icon: str
    wind_speed_ms: float = Field(ge=0, description="Wind speed in m/s.")
    wind_direction_deg: int | None = Field(
        default=None, ge=0, le=360, description="Wind direction in degrees."
    )
    visibility_m: int | None = Field(
        default=None, ge=0, description="Visibility in meters."
    )

    @property
    def formatted_description(self) -> str:
        """Return a title-cased weather description for display.

        Returns:
            The weather description with each word capitalized.
        """
        return self.description.title()
