"""Open-Meteo geocoding and current-weather integration."""

from __future__ import annotations

import json
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
REQUEST_TIMEOUT_SECONDS = 8
MAX_LOCATION_LENGTH = 100


class WeatherError(RuntimeError):
    """Base error for weather lookup failures."""


class WeatherLocationNotFoundError(WeatherError):
    """Raised when the provider cannot find the requested place."""


class WeatherProviderError(WeatherError):
    """Raised when the weather provider is unavailable."""


class WeatherDataError(WeatherError):
    """Raised when the provider returns incomplete or invalid data."""


WEATHER_CONDITIONS = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    56: "Light freezing drizzle",
    57: "Dense freezing drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    66: "Light freezing rain",
    67: "Heavy freezing rain",
    71: "Slight snowfall",
    73: "Moderate snowfall",
    75: "Heavy snowfall",
    77: "Snow grains",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    85: "Slight snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail",
}


class OpenMeteoWeatherService:
    """Resolve a place and retrieve its current conditions from Open-Meteo."""

    def __init__(self, timeout: int = REQUEST_TIMEOUT_SECONDS) -> None:
        self._timeout = timeout

    def get_current_weather(self, location: str) -> dict[str, Any]:
        cleaned_location = location.strip()
        if not cleaned_location:
            raise ValueError("Enter a town, city, or region.")
        if len(cleaned_location) > MAX_LOCATION_LENGTH:
            raise ValueError(f"Keep the location under {MAX_LOCATION_LENGTH} characters.")

        geocoding = self._get_json(
            GEOCODING_URL,
            {
                "name": cleaned_location,
                "count": 1,
                "language": "en",
                "format": "json",
            },
        )
        results = geocoding.get("results")
        if not isinstance(results, list) or not results:
            raise WeatherLocationNotFoundError(
                f"No matching location was found for “{cleaned_location}”. Check the spelling and try again."
            )
        place = results[0]
        if not isinstance(place, dict):
            raise WeatherDataError("The location service returned invalid location data.")
        latitude = place.get("latitude")
        longitude = place.get("longitude")
        if not self._is_number(latitude) or not self._is_number(longitude):
            raise WeatherDataError("The location service returned invalid coordinates.")

        forecast = self._get_json(
            FORECAST_URL,
            {
                "latitude": latitude,
                "longitude": longitude,
                "current": (
                    "temperature_2m,relative_humidity_2m,precipitation,"
                    "weather_code,wind_speed_10m"
                ),
                "timezone": "auto",
            },
        )
        current = forecast.get("current")
        units = forecast.get("current_units")
        if not isinstance(current, dict) or not isinstance(units, dict):
            raise WeatherDataError("Current weather data is unavailable for this location.")

        temperature = current.get("temperature_2m")
        humidity = current.get("relative_humidity_2m")
        weather_code = current.get("weather_code")
        precipitation = current.get("precipitation")
        timestamp = current.get("time")
        if (
            not self._is_number(temperature)
            or not self._is_number(humidity)
            or isinstance(weather_code, bool)
            or not isinstance(weather_code, int)
            or not isinstance(timestamp, str)
        ):
            raise WeatherDataError("The provider returned incomplete current conditions.")

        condition = WEATHER_CONDITIONS.get(weather_code)
        if condition is None:
            raise WeatherDataError(
                f"The provider returned an unsupported weather code ({weather_code})."
            )
        rainfall = (
            {
                "amount": precipitation,
                "unit": units.get("precipitation", "mm"),
            }
            if self._is_number(precipitation)
            else None
        )
        wind_speed = current.get("wind_speed_10m")
        wind = (
            {
                "value": wind_speed,
                "unit": units.get("wind_speed_10m", "km/h"),
            }
            if self._is_number(wind_speed)
            else None
        )
        return {
            "location": {
                "name": place.get("name", cleaned_location),
                "admin1": place.get("admin1"),
                "country": place.get("country"),
                "timezone": forecast.get("timezone"),
            },
            "temperature": {
                "value": temperature,
                "unit": units.get("temperature_2m", "°C"),
            },
            "humidity": {
                "value": humidity,
                "unit": units.get("relative_humidity_2m", "%"),
            },
            "precipitation": rainfall,
            "condition": condition,
            "condition_icon": self._condition_icon(weather_code),
            "wind_speed": wind,
            "observed_at": timestamp,
            "guidance": self._crop_guidance(weather_code, temperature, precipitation),
            "source": "Open-Meteo",
            "source_url": "https://open-meteo.com/",
        }

    def _get_json(self, base_url: str, params: dict[str, Any]) -> dict[str, Any]:
        url = f"{base_url}?{urlencode(params)}"
        request = Request(
            url,
            headers={"Accept": "application/json", "User-Agent": "AICropDoctor/1.0"},
        )
        try:
            with urlopen(request, timeout=self._timeout) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except (HTTPError, URLError, TimeoutError, OSError) as error:
            raise WeatherProviderError(
                "The weather service could not be reached. Please try again."
            ) from error
        except (UnicodeDecodeError, json.JSONDecodeError) as error:
            raise WeatherProviderError(
                "The weather service returned an unreadable response."
            ) from error
        if not isinstance(payload, dict):
            raise WeatherDataError("The weather service returned an invalid response.")
        if payload.get("error"):
            reason = payload.get("reason")
            raise WeatherProviderError(
                reason if isinstance(reason, str) else "The weather provider rejected the request."
            )
        return payload

    @staticmethod
    def _is_number(value: object) -> bool:
        return isinstance(value, (int, float)) and not isinstance(value, bool)

    @staticmethod
    def _crop_guidance(
        weather_code: int,
        temperature: float,
        precipitation: float | None,
    ) -> list[str]:
        guidance: list[str] = []
        if weather_code in {51, 53, 55, 61, 63, 65, 66, 67, 80, 81, 82, 95, 96, 99}:
            guidance.append(
                "Rain or storm conditions are reported. Check field drainage and avoid unnecessary irrigation while soil is wet."
            )
        elif precipitation == 0:
            guidance.append(
                "No current precipitation is reported. Check soil moisture before irrigating; current conditions alone do not indicate crop water need."
            )
        if temperature >= 35:
            guidance.append(
                "High air temperature is reported. Check crops for heat stress and monitor soil moisture; follow local advisories for irrigation timing."
            )
        elif temperature <= 5:
            guidance.append(
                "Low air temperature is reported. Check crop-specific cold sensitivity and local advisories before taking protective action."
            )
        if not guidance:
            guidance.append(
                "Use these current conditions as context only. Check field soil moisture and crop stage before changing irrigation or other farm practices."
            )
        guidance.append(
            "Weather readings are not a field-level diagnosis; local conditions can differ from this provider estimate."
        )
        return guidance

    @staticmethod
    def _condition_icon(weather_code: int) -> str:
        if weather_code == 0:
            return "☀️"
        if weather_code in {1, 2}:
            return "⛅"
        if weather_code == 3:
            return "☁️"
        if weather_code in {45, 48}:
            return "🌫️"
        if weather_code in {71, 73, 75, 77, 85, 86}:
            return "❄️"
        if weather_code in {95, 96, 99}:
            return "⛈️"
        return "🌧️"
