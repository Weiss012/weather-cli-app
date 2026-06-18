"""Shared pytest fixtures for weather CLI tests."""

from __future__ import annotations

from typing import Any

import pytest

from config import Settings


@pytest.fixture
def settings() -> Settings:
    """Return test application settings with a dummy API key."""
    return Settings(
        api_key="test-api-key",
        api_base_url="https://api.openweathermap.org/data/2.5/weather",
        request_timeout=5.0,
    )


@pytest.fixture
def sample_api_payload() -> dict[str, Any]:
    """Return a realistic OpenWeatherMap current weather API response."""
    return {
        "name": "Istanbul",
        "main": {
            "temp": 18.42,
            "feels_like": 17.91,
            "humidity": 62,
            "pressure": 1015,
        },
        "weather": [
            {
                "main": "Clear",
                "description": "clear sky",
                "icon": "01d",
            }
        ],
        "wind": {"speed": 3.21, "deg": 45},
        "sys": {"country": "TR"},
        "visibility": 10000,
    }
