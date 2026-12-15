from __future__ import annotations

import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from app import create_app
from backend.weather_service import (
    OpenMeteoWeatherService,
    WeatherDataError,
    WeatherLocationNotFoundError,
)


class FakeWeatherService:
    def __init__(self) -> None:
        self.locations: list[str] = []
        self.fail: Exception | None = None

    def get_current_weather(self, location: str) -> dict:
        self.locations.append(location)
        if self.fail:
            raise self.fail
        return {
            "location": {
                "name": "Vijayawada",
                "admin1": "Andhra Pradesh",
                "country": "India",
                "timezone": "Asia/Kolkata",
            },
            "temperature": {"value": 32.4, "unit": "°C"},
            "humidity": {"value": 58, "unit": "%"},
            "precipitation": {"amount": 0.1, "unit": "mm"},
            "condition": "Partly cloudy",
            "condition_icon": "⛅",
            "wind_speed": {"value": 8.2, "unit": "km/h"},
            "observed_at": "2026-12-10T15:00",
            "guidance": ["Check field soil moisture before changing irrigation."],
            "source": "Open-Meteo",
            "source_url": "https://open-meteo.com/",
        }


class FakeHttpResponse:
    def __init__(self, payload: dict) -> None:
        self.payload = payload

    def __enter__(self):
        return self

    def __exit__(self, *_: object) -> None:
        return None

    def read(self) -> bytes:
        return json.dumps(self.payload).encode("utf-8")


class WeatherServiceTests(unittest.TestCase):
    def test_open_meteo_response_is_parsed_without_fabrication(self) -> None:
        geocoding = {
            "results": [
                {
                    "name": "Vijayawada",
                    "admin1": "Andhra Pradesh",
                    "country": "India",
                    "latitude": 16.5,
                    "longitude": 80.6,
                }
            ]
        }
        forecast = {
            "timezone": "Asia/Kolkata",
            "current": {
                "time": "2026-12-10T15:00",
                "temperature_2m": 32.4,
                "relative_humidity_2m": 58,
                "precipitation": 0.1,
                "weather_code": 2,
                "wind_speed_10m": 8.2,
            },
            "current_units": {
                "temperature_2m": "°C",
                "relative_humidity_2m": "%",
                "precipitation": "mm",
                "wind_speed_10m": "km/h",
            },
        }
        service = OpenMeteoWeatherService()
        with patch(
            "backend.weather_service.urlopen",
            side_effect=[FakeHttpResponse(geocoding), FakeHttpResponse(forecast)],
        ):
            result = service.get_current_weather("Vijayawada")

        self.assertEqual(result["temperature"], {"value": 32.4, "unit": "°C"})
        self.assertEqual(result["humidity"], {"value": 58, "unit": "%"})
        self.assertEqual(result["precipitation"], {"amount": 0.1, "unit": "mm"})
        self.assertEqual(result["condition"], "Partly cloudy")
        self.assertEqual(result["condition_icon"], "⛅")
        self.assertEqual(result["wind_speed"], {"value": 8.2, "unit": "km/h"})
        self.assertEqual(result["source"], "Open-Meteo")

    def test_missing_rainfall_stays_unavailable(self) -> None:
        geocoding = {"results": [{"name": "Town", "latitude": 1.0, "longitude": 2.0}]}
        forecast = {
            "timezone": "Etc/UTC",
            "current": {
                "time": "2026-12-10T10:00",
                "temperature_2m": 20,
                "relative_humidity_2m": 45,
                "weather_code": 0,
            },
            "current_units": {"temperature_2m": "°C", "relative_humidity_2m": "%"},
        }
        with patch(
            "backend.weather_service.urlopen",
            side_effect=[FakeHttpResponse(geocoding), FakeHttpResponse(forecast)],
        ):
            result = OpenMeteoWeatherService().get_current_weather("Town")
        self.assertIsNone(result["precipitation"])
        self.assertIsNone(result["wind_speed"])

    def test_unknown_place_and_invalid_provider_data_raise_errors(self) -> None:
        with patch(
            "backend.weather_service.urlopen",
            return_value=FakeHttpResponse({"results": []}),
        ):
            with self.assertRaises(WeatherLocationNotFoundError):
                OpenMeteoWeatherService().get_current_weather("No such place")

        invalid_place = {"results": [{"name": "Town"}]}
        with patch(
            "backend.weather_service.urlopen",
            return_value=FakeHttpResponse(invalid_place),
        ):
            with self.assertRaises(WeatherDataError):
                OpenMeteoWeatherService().get_current_weather("Town")


class WeatherRouteTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        root = Path(self.temp_dir.name)
        self.app = create_app(
            {
                "TESTING": True,
                "SECRET_KEY": "test-only-weather-key",
                "DATABASE_PATH": root / "weather.sqlite3",
                "UPLOAD_FOLDER": root / "uploads",
            }
        )
        self.weather_service = FakeWeatherService()
        self.app.extensions["weather_service"] = self.weather_service
        self.client = self.app.test_client()

    def test_weather_api_returns_real_service_shape_and_rejects_bad_query(self) -> None:
        response = self.client.get("/api/weather?location=Vijayawada")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["temperature"]["value"], 32.4)
        self.assertEqual(self.weather_service.locations, ["Vijayawada"])
        self.assertEqual(self.client.get("/api/weather").status_code, 400)
        self.assertEqual(
            self.client.get("/api/weather?location=" + "x" * 101).status_code,
            400,
        )

    def test_invalid_location_and_provider_failures_are_reported(self) -> None:
        self.weather_service.fail = WeatherLocationNotFoundError("Place not found.")
        not_found = self.client.get("/api/weather?location=Unknown")
        self.assertEqual(not_found.status_code, 404)
        self.assertEqual(not_found.json["code"], "location_not_found")

        from backend.weather_service import WeatherProviderError

        self.weather_service.fail = WeatherProviderError("offline")
        with self.assertLogs("app", level="ERROR"):
            failed = self.client.get("/api/weather?location=Vijayawada")
        self.assertEqual(failed.status_code, 502)
        self.assertEqual(failed.json["code"], "weather_provider_error")

    def test_weather_page_and_dashboard_have_weather_information_surfaces(self) -> None:
        page = self.client.get("/weather?city=Vijayawada")
        self.assertEqual(page.status_code, 200)
        self.assertIn(b"32.4", page.data)
        self.assertIn(b"Open-Meteo", page.data)
        dashboard_client = self.app.test_client()
        dashboard_client.post(
            "/register",
            data={
                "full_name": "Weather Farmer",
                "email": "weather@example.com",
                "mobile_number": "+15551234567",
                "password": "weather-test-password",
                "confirm_password": "weather-test-password",
            },
        )
        dashboard_client.post(
            "/login",
            data={
                "email": "weather@example.com",
                "password": "weather-test-password",
            },
        )
        dashboard = dashboard_client.get("/dashboard")
        self.assertEqual(dashboard.status_code, 200)
        self.assertIn(b"dashboard-weather", dashboard.data)


if __name__ == "__main__":
    unittest.main()
