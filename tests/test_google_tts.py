from __future__ import annotations

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from types import SimpleNamespace

from google.api_core.exceptions import PermissionDenied
from google.auth.exceptions import DefaultCredentialsError
from google.cloud import texttospeech

from app import create_app
from backend.google_tts_service import (
    DEFAULT_TELUGU_VOICE,
    GoogleTextToSpeechService,
    TextToSpeechAuthenticationError,
    TextToSpeechNotConfiguredError,
)


class FakeTTSClient:
    def __init__(self) -> None:
        self.request: dict | None = None
        self.audio_content = b"fake-mp3-audio"
        self.error: Exception | None = None

    def synthesize_speech(self, **request):
        self.request = request
        if self.error is not None:
            raise self.error
        return SimpleNamespace(audio_content=self.audio_content)


class GoogleTextToSpeechServiceTests(unittest.TestCase):
    def test_synthesis_uses_telugu_chirp_voice_and_mp3(self) -> None:
        client = FakeTTSClient()
        service = GoogleTextToSpeechService(
            client_factory=lambda: client,
        )

        audio_content = service.synthesize("టమాటా మొక్కను జాగ్రత్తగా పరిశీలించండి.")

        self.assertEqual(audio_content, b"fake-mp3-audio")
        self.assertEqual(
            client.request["input"].text,
            "టమాటా మొక్కను జాగ్రత్తగా పరిశీలించండి.",
        )
        self.assertEqual(client.request["voice"].language_code, "te-IN")
        self.assertEqual(client.request["voice"].name, DEFAULT_TELUGU_VOICE)
        self.assertEqual(
            client.request["audio_config"].audio_encoding,
            texttospeech.AudioEncoding.MP3,
        )

    def test_missing_application_credentials_are_reported(self) -> None:
        def missing_credentials():
            raise DefaultCredentialsError("credentials not found")

        service = GoogleTextToSpeechService(client_factory=missing_credentials)

        with self.assertRaises(TextToSpeechNotConfiguredError):
            service.synthesize("మొక్కను పరిశీలించండి.")

    def test_cloud_permission_errors_are_reported_as_authentication_errors(self) -> None:
        client = FakeTTSClient()
        client.error = PermissionDenied("permission denied")
        service = GoogleTextToSpeechService(client_factory=lambda: client)

        with self.assertRaises(TextToSpeechAuthenticationError):
            service.synthesize("మొక్కను పరిశీలించండి.")

    def test_empty_and_oversized_text_are_rejected(self) -> None:
        service = GoogleTextToSpeechService(client_factory=FakeTTSClient)

        with self.assertRaises(ValueError):
            service.synthesize("   ")
        with self.assertRaises(ValueError):
            service.synthesize("త" * 1667)


class TeluguSpeechRouteTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        root = Path(self.temp_dir.name)
        self.app = create_app(
            {
                "TESTING": True,
                "SECRET_KEY": "test-only-google-tts-key",
                "DATABASE_PATH": root / "tts.sqlite3",
                "UPLOAD_FOLDER": root / "uploads",
                "MODEL_PATH": root / "missing-model.keras",
                "CLASS_NAMES_PATH": root / "missing-classes.json",
            }
        )
        self.client = self.app.test_client()

    def sign_in(self) -> None:
        self.client.post(
            "/register",
            data={
                "full_name": "Test Farmer",
                "email": "tts@example.com",
                "mobile_number": "+15551234567",
                "password": "secure-password-123",
                "confirm_password": "secure-password-123",
            },
        )
        self.client.post(
            "/login",
            data={
                "email": "tts@example.com",
                "password": "secure-password-123",
            },
        )

    def test_speech_route_requires_login(self) -> None:
        response = self.client.post(
            "/api/speech/telugu",
            json={"text": "మొక్కను పరిశీలించండి."},
        )

        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json["code"], "login_required")

    def test_speech_route_returns_private_mp3_audio(self) -> None:
        self.sign_in()
        client = FakeTTSClient()
        self.app.extensions["google_tts_service"] = GoogleTextToSpeechService(
            client_factory=lambda: client,
        )

        response = self.client.post(
            "/api/speech/telugu",
            json={"text": "మొక్కను పరిశీలించండి."},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, "audio/mpeg")
        self.assertEqual(response.data, b"fake-mp3-audio")
        self.assertEqual(response.headers["Cache-Control"], "no-store")
        self.assertNotIn(b"test-only-google-tts-key", response.data)

    def test_speech_route_reports_unconfigured_credentials(self) -> None:
        self.sign_in()

        class MissingCredentialsService:
            def synthesize(self, text: str) -> bytes:
                raise TextToSpeechNotConfiguredError(
                    "Google Cloud credentials are unavailable."
                )

        self.app.extensions["google_tts_service"] = MissingCredentialsService()
        response = self.client.post(
            "/api/speech/telugu",
            json={"text": "మొక్కను పరిశీలించండి."},
        )

        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json["code"], "tts_not_configured")
        self.assertNotIn("test-only-google-tts-key", response.get_data(as_text=True))

    def test_speech_route_validates_payload_before_synthesis(self) -> None:
        self.sign_in()
        response = self.client.post("/api/speech/telugu", json={"text": " "})
        oversized = self.client.post(
            "/api/speech/telugu",
            json={"text": "త" * 1667},
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json["code"], "empty_text")
        self.assertEqual(oversized.status_code, 400)
        self.assertEqual(oversized.json["code"], "text_too_long")


if __name__ == "__main__":
    unittest.main()
