"""Asynchronous weather API client service."""

from __future__ import annotations

from abc import ABC, abstractmethod

import aiohttp
from pydantic import ValidationError

from config import Settings
from models import OpenWeatherResponse, WeatherForecast


class WeatherServiceError(Exception):
    """Base exception for weather service failures."""


class CityNotFoundError(WeatherServiceError):
    """Raised when the requested city cannot be found."""


class ApiConnectionError(WeatherServiceError):
    """Raised when the API cannot be reached."""


class InvalidApiKeyError(WeatherServiceError):
    """Raised when the API key is invalid or unauthorized."""


class RateLimitError(WeatherServiceError):
    """Raised when the API rate limit is exceeded."""


class WeatherApiClient(ABC):
    """Abstract interface for weather data providers."""

    @abstractmethod
    async def fetch_forecast(self, city: str) -> WeatherForecast:
        """Fetch current weather forecast for the given city.

        Args:
            city: Name of the city to look up.

        Returns:
            Parsed weather forecast data.

        Raises:
            WeatherServiceError: If the forecast cannot be retrieved.
        """
        raise NotImplementedError


class OpenWeatherMapService(WeatherApiClient):
    """Asynchronous client for the OpenWeatherMap current weather API."""

    def __init__(self, settings: Settings) -> None:
        """Initialize the service with application settings.

        Args:
            settings: Configuration containing API credentials and request options.
        """
        self._settings = settings

    async def fetch_forecast(self, city: str) -> WeatherForecast:
        """Fetch and parse current weather data for a city.

        Args:
            city: Name of the city to look up.

        Returns:
            A validated WeatherForecast instance.

        Raises:
            CityNotFoundError: If the city name does not match any location.
            InvalidApiKeyError: If authentication fails.
            RateLimitError: If the API rate limit is exceeded.
            ApiConnectionError: If a network or timeout error occurs.
            WeatherServiceError: For other unexpected API failures.
        """
        normalized_city = city.strip()
        if not normalized_city:
            raise CityNotFoundError("City name cannot be empty.")

        params = {
            "q": normalized_city,
            "appid": self._settings.api_key,
            "units": "metric",
            "lang": "en",
        }

        timeout = aiohttp.ClientTimeout(total=self._settings.request_timeout)

        try:
            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.get(
                    self._settings.api_base_url, params=params
                ) as response:
                    return await self._parse_response(response, normalized_city)
        except aiohttp.ClientError as exc:
            raise ApiConnectionError(
                "Unable to reach the weather service. "
                "Please check your internet connection and try again."
            ) from exc

    async def _parse_response(
        self, response: aiohttp.ClientResponse, city: str
    ) -> WeatherForecast:
        """Parse the HTTP response into a WeatherForecast model.

        Args:
            response: aiohttp response from the weather API.
            city: Original city name used in the request.

        Returns:
            A validated WeatherForecast instance.

        Raises:
            CityNotFoundError: If the city was not found (HTTP 404).
            InvalidApiKeyError: If the API key is invalid (HTTP 401).
            RateLimitError: If rate limit is exceeded (HTTP 429).
            WeatherServiceError: For other API or parsing errors.
        """
        if response.status == 404:
            raise CityNotFoundError(
                f"City '{city}' was not found. "
                "Please check the spelling or try a nearby major city."
            )

        if response.status == 401:
            raise InvalidApiKeyError(
                "Invalid API key. Verify OPENWEATHER_API_KEY in your .env file."
            )

        if response.status == 429:
            raise RateLimitError(
                "API rate limit exceeded. Please wait a moment and try again."
            )

        if response.status >= 400:
            raise WeatherServiceError(
                f"Weather service returned an unexpected error (HTTP {response.status})."
            )

        try:
            payload = await response.json()
            api_response = OpenWeatherResponse.model_validate(payload)
        except (aiohttp.ContentTypeError, ValidationError) as exc:
            raise WeatherServiceError(
                "Received an invalid response from the weather service."
            ) from exc

        return api_response.to_forecast()
