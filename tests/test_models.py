"""Unit tests for weather data models."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from models import OpenWeatherResponse, WeatherForecast


class TestOpenWeatherResponse:
    """Tests for parsing and mapping OpenWeatherMap API responses."""

    def test_parses_valid_api_payload(self, sample_api_payload: dict) -> None:
        """A complete API payload should validate without errors."""
        response = OpenWeatherResponse.model_validate(sample_api_payload)

        assert response.name == "Istanbul"
        assert response.main.temp == pytest.approx(18.42)
        assert response.main.humidity == 62
        assert response.weather[0].main == "Clear"
        assert response.wind.deg == 45
        assert response.visibility == 10000

    def test_to_forecast_maps_all_fields(self, sample_api_payload: dict) -> None:
        """Domain forecast should mirror the validated API response."""
        response = OpenWeatherResponse.model_validate(sample_api_payload)
        forecast = response.to_forecast()

        assert isinstance(forecast, WeatherForecast)
        assert forecast.city == "Istanbul"
        assert forecast.country == "TR"
        assert forecast.temperature_c == pytest.approx(18.42)
        assert forecast.feels_like_c == pytest.approx(17.91)
        assert forecast.humidity == 62
        assert forecast.pressure_hpa == 1015
        assert forecast.description == "clear sky"
        assert forecast.condition == "Clear"
        assert forecast.icon == "01d"
        assert forecast.wind_speed_ms == pytest.approx(3.21)
        assert forecast.wind_direction_deg == 45
        assert forecast.visibility_m == 10000

    def test_empty_weather_list_raises_validation_error(
        self, sample_api_payload: dict
    ) -> None:
        """An empty weather array must fail Pydantic validation."""
        sample_api_payload["weather"] = []

        with pytest.raises(ValidationError, match="Weather data must contain"):
            OpenWeatherResponse.model_validate(sample_api_payload)

    def test_missing_required_field_raises_validation_error(
        self, sample_api_payload: dict
    ) -> None:
        """Omitting required nested fields must fail validation."""
        del sample_api_payload["main"]

        with pytest.raises(ValidationError):
            OpenWeatherResponse.model_validate(sample_api_payload)

    def test_optional_fields_default_to_none(self, sample_api_payload: dict) -> None:
        """Visibility and wind direction may be absent in API responses."""
        sample_api_payload.pop("visibility")
        sample_api_payload["wind"].pop("deg")

        response = OpenWeatherResponse.model_validate(sample_api_payload)
        forecast = response.to_forecast()

        assert response.visibility is None
        assert response.wind.deg is None
        assert forecast.visibility_m is None
        assert forecast.wind_direction_deg is None


class TestWeatherForecast:
    """Tests for the domain-level weather forecast model."""

    def test_formatted_description_title_cases(self) -> None:
        """Display helper should capitalize each word in the description."""
        forecast = WeatherForecast(
            city="London",
            country="GB",
            temperature_c=12.0,
            feels_like_c=11.0,
            humidity=70,
            pressure_hpa=1012,
            description="light rain",
            condition="Rain",
            icon="10d",
            wind_speed_ms=2.5,
        )

        assert forecast.formatted_description == "Light Rain"

    def test_invalid_humidity_raises_validation_error(self) -> None:
        """Humidity outside 0–100 must be rejected."""
        with pytest.raises(ValidationError):
            WeatherForecast(
                city="London",
                country="GB",
                temperature_c=12.0,
                feels_like_c=11.0,
                humidity=150,
                pressure_hpa=1012,
                description="rain",
                condition="Rain",
                icon="10d",
                wind_speed_ms=2.5,
            )

    def test_negative_wind_speed_raises_validation_error(self) -> None:
        """Negative wind speed must be rejected."""
        with pytest.raises(ValidationError):
            WeatherForecast(
                city="London",
                country="GB",
                temperature_c=12.0,
                feels_like_c=11.0,
                humidity=70,
                pressure_hpa=1012,
                description="rain",
                condition="Rain",
                icon="10d",
                wind_speed_ms=-1.0,
            )
