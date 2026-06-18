"""Weather Forecast CLI application entry point."""

from __future__ import annotations

import asyncio
import sys

import click
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from api_service import (
    ApiConnectionError,
    CityNotFoundError,
    InvalidApiKeyError,
    OpenWeatherMapService,
    RateLimitError,
    WeatherServiceError,
)
from config import Config, ConfigurationError
from models import WeatherForecast

console = Console()


def _format_wind_direction(degrees: int | None) -> str:
    """Convert wind direction degrees to a compass label.

    Args:
        degrees: Wind direction in degrees, or None if unavailable.

    Returns:
        A compass direction string or 'N/A' when data is missing.
    """
    if degrees is None:
        return "N/A"

    directions = ("N", "NE", "E", "SE", "S", "SW", "W", "NW")
    index = round(degrees / 45) % len(directions)
    return f"{directions[index]} ({degrees}°)"


def _format_visibility(visibility_m: int | None) -> str:
    """Format visibility distance for terminal display.

    Args:
        visibility_m: Visibility in meters, or None if unavailable.

    Returns:
        A human-readable visibility string.
    """
    if visibility_m is None:
        return "N/A"
    return f"{visibility_m / 1000:.1f} km"


def render_forecast(forecast: WeatherForecast) -> None:
    """Render weather forecast data to the terminal using Rich.

    Args:
        forecast: Validated weather forecast to display.
    """
    title = Text()
    title.append(f"{forecast.city}, ", style="bold cyan")
    title.append(forecast.country, style="bold white")

    subtitle = Text(forecast.formatted_description, style="italic yellow")

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("Label", style="dim")
    table.add_column("Value", style="bold")

    table.add_row("Temperature", f"{forecast.temperature_c:.1f} °C")
    table.add_row("Feels Like", f"{forecast.feels_like_c:.1f} °C")
    table.add_row("Condition", forecast.condition)
    table.add_row("Humidity", f"{forecast.humidity}%")
    table.add_row("Pressure", f"{forecast.pressure_hpa} hPa")
    table.add_row("Wind", f"{forecast.wind_speed_ms:.1f} m/s")
    table.add_row("Wind Direction", _format_wind_direction(forecast.wind_direction_deg))
    table.add_row("Visibility", _format_visibility(forecast.visibility_m))

    panel = Panel(
        table,
        title=title,
        subtitle=subtitle,
        border_style="bright_blue",
        padding=(1, 2),
    )
    console.print(panel)


async def _fetch_weather(city: str) -> WeatherForecast:
    """Load configuration and fetch weather data asynchronously.

    Args:
        city: Name of the city to look up.

    Returns:
        Parsed weather forecast for the requested city.

    Raises:
        ConfigurationError: If application settings are invalid.
        WeatherServiceError: If the weather data cannot be retrieved.
    """
    settings = Config.get_settings()
    service = OpenWeatherMapService(settings)
    return await service.fetch_forecast(city)


def _handle_service_error(error: Exception) -> None:
    """Print a user-friendly error message and exit with a non-zero code.

    Args:
        error: The exception that caused the failure.
    """
    if isinstance(error, ConfigurationError):
        console.print(f"[bold red]Configuration Error:[/] {error}")
    elif isinstance(error, CityNotFoundError):
        console.print(f"[bold yellow]Not Found:[/] {error}")
    elif isinstance(error, InvalidApiKeyError):
        console.print(f"[bold red]Authentication Error:[/] {error}")
    elif isinstance(error, RateLimitError):
        console.print(f"[bold yellow]Rate Limit:[/] {error}")
    elif isinstance(error, ApiConnectionError):
        console.print(f"[bold red]Connection Error:[/] {error}")
    elif isinstance(error, WeatherServiceError):
        console.print(f"[bold red]Service Error:[/] {error}")
    else:
        console.print(f"[bold red]Unexpected Error:[/] {error}")

    sys.exit(1)


@click.command(context_settings={"help_option_names": ["-h", "--help"]})
@click.argument("city", required=False)
@click.option(
    "--version",
    is_flag=True,
    help="Show the application version and exit.",
)
def cli(city: str | None, version: bool) -> None:
    """Fetch and display current weather for a given city.

    Example:

        python main.py Istanbul
    """
    if version:
        console.print("[bold cyan]Weather Forecast CLI[/] v1.0.0")
        return

    if not city or not city.strip():
        city = click.prompt("Enter city name", type=str).strip()

    try:
        forecast = asyncio.run(_fetch_weather(city))
        render_forecast(forecast)
    except (
        ConfigurationError,
        CityNotFoundError,
        InvalidApiKeyError,
        RateLimitError,
        ApiConnectionError,
        WeatherServiceError,
    ) as exc:
        _handle_service_error(exc)


if __name__ == "__main__":
    cli()
