"""Unit tests for the async OpenWeatherMap API service."""

from __future__ import annotations

from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch

import aiohttp
import pytest

from api_service import (
    ApiConnectionError,
    CityNotFoundError,
    InvalidApiKeyError,
    OpenWeatherMapService,
    RateLimitError,
    WeatherServiceError,
)
from config import Settings
from models import WeatherForecast


@pytest.fixture
def service(settings: Settings) -> OpenWeatherMapService:
    """Return an OpenWeatherMapService wired with test settings."""
    return OpenWeatherMapService(settings)


def _mock_http_session(response: aiohttp.ClientResponse) -> MagicMock:
    """Build a mocked aiohttp ClientSession context manager."""
    mock_get_context = MagicMock()
    mock_get_context.__aenter__ = AsyncMock(return_value=response)
    mock_get_context.__aexit__ = AsyncMock(return_value=None)

    mock_session = MagicMock()
    mock_session.get.return_value = mock_get_context

    mock_session_context = MagicMock()
    mock_session_context.__aenter__ = AsyncMock(return_value=mock_session)
    mock_session_context.__aexit__ = AsyncMock(return_value=None)

    return mock_session_context


class TestOpenWeatherMapServiceFetchForecast:
    """Integration-style tests for the public fetch_forecast method."""

    @pytest.mark.asyncio
    async def test_fetch_forecast_returns_valid_forecast(
        self,
        service: OpenWeatherMapService,
        sample_api_payload: dict[str, Any],
    ) -> None:
        """A successful API call should return a parsed WeatherForecast."""
        response = _mock_response(status=200, json_data=sample_api_payload)

        with patch(
            "api_service.aiohttp.ClientSession",
            return_value=_mock_http_session(response),
        ):
            forecast = await service.fetch_forecast("Istanbul")

        assert isinstance(forecast, WeatherForecast)
        assert forecast.city == "Istanbul"
        assert forecast.country == "TR"
        assert forecast.temperature_c == pytest.approx(18.42)

    @pytest.mark.asyncio
    async def test_fetch_forecast_strips_city_whitespace(
        self,
        service: OpenWeatherMapService,
        sample_api_payload: dict[str, Any],
    ) -> None:
        """Leading and trailing whitespace in city names should be ignored."""
        response = _mock_response(status=200, json_data=sample_api_payload)

        with patch(
            "api_service.aiohttp.ClientSession",
            return_value=_mock_http_session(response),
        ):
            forecast = await service.fetch_forecast("  Istanbul  ")

        assert forecast.city == "Istanbul"

    @pytest.mark.asyncio
    async def test_fetch_forecast_empty_city_raises_city_not_found(
        self, service: OpenWeatherMapService
    ) -> None:
        """Blank city input should raise CityNotFoundError before any HTTP call."""
        with pytest.raises(CityNotFoundError, match="cannot be empty"):
            await service.fetch_forecast("   ")

    @pytest.mark.asyncio
    async def test_fetch_forecast_network_error_raises_connection_error(
        self, service: OpenWeatherMapService
    ) -> None:
        """Network failures should surface as ApiConnectionError."""
        failing_context = MagicMock()
        failing_context.__aenter__ = AsyncMock(
            side_effect=aiohttp.ClientConnectorError(
                connection_key=MagicMock(),
                os_error=OSError("Connection refused"),
            )
        )
        failing_context.__aexit__ = AsyncMock(return_value=None)

        mock_session = MagicMock()
        mock_session.get.return_value = failing_context

        mock_session_context = MagicMock()
        mock_session_context.__aenter__ = AsyncMock(return_value=mock_session)
        mock_session_context.__aexit__ = AsyncMock(return_value=None)

        with patch(
            "api_service.aiohttp.ClientSession",
            return_value=mock_session_context,
        ):
            with pytest.raises(ApiConnectionError, match="Unable to reach"):
                await service.fetch_forecast("Istanbul")


class TestOpenWeatherMapServiceParseResponse:
    """Unit tests for HTTP response parsing and error mapping."""

    @pytest.mark.asyncio
    async def test_parse_response_success(
        self,
        service: OpenWeatherMapService,
        sample_api_payload: dict[str, Any],
    ) -> None:
        """HTTP 200 with valid JSON should produce a WeatherForecast."""
        response = _mock_response(status=200, json_data=sample_api_payload)

        forecast = await service._parse_response(response, "Istanbul")

        assert forecast.city == "Istanbul"
        assert forecast.condition == "Clear"

    @pytest.mark.asyncio
    async def test_parse_response_404_raises_city_not_found(
        self, service: OpenWeatherMapService
    ) -> None:
        """HTTP 404 should map to CityNotFoundError."""
        response = _mock_response(status=404)

        with pytest.raises(CityNotFoundError, match="Istanbul"):
            await service._parse_response(response, "Istanbul")

    @pytest.mark.asyncio
    async def test_parse_response_401_raises_invalid_api_key(
        self, service: OpenWeatherMapService
    ) -> None:
        """HTTP 401 should map to InvalidApiKeyError."""
        response = _mock_response(status=401)

        with pytest.raises(InvalidApiKeyError, match="Invalid API key"):
            await service._parse_response(response, "Istanbul")

    @pytest.mark.asyncio
    async def test_parse_response_429_raises_rate_limit(
        self, service: OpenWeatherMapService
    ) -> None:
        """HTTP 429 should map to RateLimitError."""
        response = _mock_response(status=429)

        with pytest.raises(RateLimitError, match="rate limit"):
            await service._parse_response(response, "Istanbul")

    @pytest.mark.asyncio
    async def test_parse_response_500_raises_service_error(
        self, service: OpenWeatherMapService
    ) -> None:
        """Unexpected HTTP errors should map to WeatherServiceError."""
        response = _mock_response(status=500)

        with pytest.raises(WeatherServiceError, match="HTTP 500"):
            await service._parse_response(response, "Istanbul")

    @pytest.mark.asyncio
    async def test_parse_response_invalid_json_raises_service_error(
        self, service: OpenWeatherMapService
    ) -> None:
        """Non-JSON responses should map to WeatherServiceError."""
        response = _mock_response(
            status=200,
            json_side_effect=aiohttp.ContentTypeError(
                MagicMock(), MagicMock(), message="invalid content type"
            ),
        )

        with pytest.raises(WeatherServiceError, match="invalid response"):
            await service._parse_response(response, "Istanbul")

    @pytest.mark.asyncio
    async def test_parse_response_invalid_payload_raises_service_error(
        self, service: OpenWeatherMapService
    ) -> None:
        """Malformed JSON payloads should map to WeatherServiceError."""
        response = _mock_response(status=200, json_data={"invalid": "payload"})

        with pytest.raises(WeatherServiceError, match="invalid response"):
            await service._parse_response(response, "Istanbul")


def _mock_response(
    status: int,
    json_data: dict[str, Any] | None = None,
    json_side_effect: Exception | None = None,
) -> aiohttp.ClientResponse:
    """Build a minimal aiohttp ClientResponse mock for parser tests."""
    response = MagicMock(spec=aiohttp.ClientResponse)
    response.status = status

    if json_side_effect is not None:
        response.json = AsyncMock(side_effect=json_side_effect)
    else:
        response.json = AsyncMock(return_value=json_data or {})

    return response
