"""Application configuration management with .env file support."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


class ConfigurationError(Exception):
    """Raised when required configuration is missing or invalid."""


@dataclass(frozen=True)
class Settings:
    """Immutable application settings loaded from environment variables.

    Attributes:
        api_key: OpenWeatherMap API key used for authenticated requests.
        api_base_url: Base URL for the weather API endpoint.
        request_timeout: HTTP request timeout in seconds.
    """

    api_key: str
    api_base_url: str = "https://api.openweathermap.org/data/2.5/weather"
    request_timeout: float = 10.0


class Config:
    """Loads and validates application configuration from environment variables.

    This class follows the Single Responsibility Principle by isolating
    configuration concerns from business logic and API communication.

    Environment variables:
        OPENWEATHER_API_KEY: Required API key for OpenWeatherMap.
        OPENWEATHER_BASE_URL: Optional custom API base URL.
        REQUEST_TIMEOUT: Optional request timeout in seconds (default: 10.0).
    """

    _ENV_API_KEY: str = "OPENWEATHER_API_KEY"
    _ENV_API_BASE_URL: str = "OPENWEATHER_BASE_URL"
    _ENV_REQUEST_TIMEOUT: str = "REQUEST_TIMEOUT"
    _DEFAULT_BASE_URL: str = "https://api.openweathermap.org/data/2.5/weather"
    _DEFAULT_TIMEOUT: float = 10.0

    def __init__(self, env_file: Path | str | None = None) -> None:
        """Initialize the configuration loader.

        Args:
            env_file: Optional path to a .env file. When omitted, the loader
                searches for a `.env` file in the current working directory.
        """
        self._env_file = Path(env_file) if env_file is not None else None

    def load(self) -> Settings:
        """Load, validate, and return application settings.

        Returns:
            A validated Settings instance containing all runtime configuration.

        Raises:
            ConfigurationError: If the API key is missing or settings are invalid.
        """
        self._load_env_file()
        return self._build_settings()

    @classmethod
    def get_settings(cls, env_file: Path | str | None = None) -> Settings:
        """Convenience factory method to load settings in a single call.

        Args:
            env_file: Optional path to a .env file.

        Returns:
            A validated Settings instance.

        Raises:
            ConfigurationError: If the API key is missing or settings are invalid.
        """
        return cls(env_file=env_file).load()

    def _load_env_file(self) -> None:
        """Load environment variables from the configured or default .env file."""
        if self._env_file is not None:
            if not self._env_file.is_file():
                raise ConfigurationError(
                    f"Environment file not found: {self._env_file}"
                )
            load_dotenv(dotenv_path=self._env_file, override=False)
            return

        load_dotenv(override=False)

    def _build_settings(self) -> Settings:
        """Build and validate Settings from the current environment.

        Returns:
            A validated Settings instance.

        Raises:
            ConfigurationError: If required values are missing or invalid.
        """
        api_key = os.getenv(self._ENV_API_KEY, "").strip()
        if not api_key:
            raise ConfigurationError(
                f"Missing required environment variable: {self._ENV_API_KEY}. "
                "Add it to your .env file or export it in your shell."
            )

        api_base_url = os.getenv(self._ENV_API_BASE_URL, self._DEFAULT_BASE_URL).strip()
        if not api_base_url:
            raise ConfigurationError(
                f"Invalid value for {self._ENV_API_BASE_URL}: URL cannot be empty."
            )

        timeout = self._parse_timeout(os.getenv(self._ENV_REQUEST_TIMEOUT))

        return Settings(
            api_key=api_key,
            api_base_url=api_base_url,
            request_timeout=timeout,
        )

    @classmethod
    def _parse_timeout(cls, raw_value: str | None) -> float:
        """Parse and validate the request timeout value.

        Args:
            raw_value: Raw timeout string from the environment.

        Returns:
            Parsed timeout in seconds.

        Raises:
            ConfigurationError: If the timeout value is not a positive number.
        """
        if raw_value is None or not raw_value.strip():
            return cls._DEFAULT_TIMEOUT

        try:
            timeout = float(raw_value.strip())
        except ValueError as exc:
            raise ConfigurationError(
                f"Invalid value for {cls._ENV_REQUEST_TIMEOUT}: "
                f"'{raw_value}' is not a valid number."
            ) from exc

        if timeout <= 0:
            raise ConfigurationError(
                f"Invalid value for {cls._ENV_REQUEST_TIMEOUT}: "
                "timeout must be greater than zero."
            )

        return timeout
