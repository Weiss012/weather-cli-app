# Weather Forecast CLI

[![Python](https://img.shields.io/badge/Python-3.11%2B-blue?logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Tests](https://img.shields.io/badge/Tests-pytest-brightgreen?logo=pytest&logoColor=white)](tests/)

A modular and asynchronous Python CLI application that retrieves real-time weather data using the OpenWeatherMap API.

> Clean Architecture · SOLID · Type Hints · Pydantic · Async I/O

---

## Preview

The following image represents the application's terminal output.

*Example command: `python main.py Istanbul`*

```text
╭──────────────────────── Istanbul, TR ────────────────────────╮
│                                                              │
│   Temperature       18.4 °C                                  │
│   Feels Like        17.9 °C                                  │
│   Condition         Clear                                    │
│   Humidity          62%                                      │
│   Pressure          1015 hPa                                 │
│   Wind              3.2 m/s                                  │
│   Wind Direction    NE (45°)                                 │
│   Visibility        10.0 km                                  │
│                                                              │
╰────────────────────── Clear Sky ─────────────────────────────╯

Features
Modular Architecture — Decoupled config, models, api_service, and main layers.

Asynchronous I/O — Non-blocking HTTP requests using aiohttp.

Type Safety — API response validation using Pydantic models.

Rich Terminal Interface — Readable panel-based output using the rich library.

Comprehensive Error Handling — Intuitive messages for invalid cities, API keys, rate limits, and network errors.

Secure Configuration — API keys are loaded via .env and excluded from version control.

Unit Testing — 19 offline tests using pytest with HTTP mocking.

Project Structure

weather-cli-app/
├── main.py              # CLI entry point (Click + Rich)
├── api_service.py       # Async OpenWeatherMap client
├── models.py            # Pydantic data models
├── config.py            # Configuration and .env loader
├── tests/
│   ├── conftest.py
│   ├── test_models.py
│   └── test_api_service.py
├── requirements.txt
├── .env.example
└── README.md

Installation
Prerequisites
Python 3.11+

OpenWeatherMap API key (Free plan is sufficient).

Steps
1. Clone the repository
git clone [https://github.com/your-username/weather-cli-app.git](https://github.com/your-username/weather-cli-app.git)
cd weather-cli-app

2. Create and activate a virtual environment
# Windows
python -m venv .venv
.venv\Scripts\activate

# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate

3. Install dependencies
pip install -r requirements.txt

4. Configure environment variables
# Windows
copy .env.example .env

# macOS / Linux
cp .env.example .env

Edit the .env file with your API key:
OPENWEATHER_API_KEY=your_api_key_here

Usage
Query the weather for a specific city:
python main.py Istanbul

Run without arguments for an interactive prompt:
python main.py

Help and version info:
python main.py --help
python main.py --version

Testing
Tests utilize HTTP mocks; no live API key is required.
pytest

For verbose output:
pytest -v

Technologies
Library Purpose 
Click CLI framework
aiohttp Async HTTP client 
Pydantic Data validation
Rich Terminal formatting
python-dotenv 
Environment variable management
pytestUnit testing

License
This project is licensed under the MIT License.