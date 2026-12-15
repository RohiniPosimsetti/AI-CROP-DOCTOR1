from __future__ import annotations

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from types import SimpleNamespace

from app import create_app
from backend.chatbot_service import GroqChatService
from backend.translation_service import GroqTranslationService
from backend.voice_service import VoiceAssistantService


class FakeCompletions:
    def __init__(self) -> None:
        self.calls: list[dict] = []
        self.fail = False
        self.rate_limited = False
        self.authentication_failed = False

    def create(self, **kwargs):
        self.calls.append(kwargs)
        if self.authentication_failed:
            error = RuntimeError("authentication failed")
            error.status_code = 401
            raise error
        if self.rate_limited:
            error = RuntimeError("rate limited")
            error.status_code = 429
            raise error
        if self.fail:
            raise RuntimeError("provider unavailable")
        prompt = kwargs["messages"][-1]["content"]
        if prompt.startswith("Translate the following text"):
            if "from Telugu to English" in prompt:
                translated = "How do I prevent leaf spots?"
            elif "from English to Telugu" in prompt:
                translated = "ఆకు మచ్చలను ఎలా నివారించాలి?"
            else:
                raise AssertionError(f"Unexpected translation prompt: {prompt}")
        else:
            translated = "Use clean tools and monitor the leaves."
        return SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content=translated))]
        )


class FakeClient:
    def __init__(self, completions: FakeCompletions) -> None:
        self.chat = SimpleNamespace(completions=completions)


class VoiceApiTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.root = Path(self.temp_dir.name)
        self.completions = FakeCompletions()
        self.app = create_app(
            {
                "TESTING": True,
                "SECRET_KEY": "test-only-session-key",
                "GROQ_API_KEY": "test-secret-not-for-browser",
                "GROQ_MODEL": "openai/gpt-oss-120b",
                "DATABASE_PATH": self.root / "voice.sqlite3",
                "UPLOAD_FOLDER": self.root / "uploads",
            }
        )
        factory = lambda **_: FakeClient(self.completions)
        translator = GroqTranslationService(
            "test-secret-not-for-browser",
            client_factory=factory,
        )
        chatbot = GroqChatService(
            "test-secret-not-for-browser",
            client_factory=factory,
        )
        self.app.extensions["translation_service"] = translator
        self.app.extensions["voice_service"] = VoiceAssistantService(translator, chatbot)
        self.client = self.app.test_client()

    def test_telugu_voice_text_translates_to_english_and_answer_back_to_telugu(self) -> None:
        original_question = "ఆకు మచ్చలను ఎలా నివారించాలి?"
        response = self.client.post(
            "/api/voice/chat",
            json={
                "message": original_question,
                "input_language": "te",
                "output_language": "te",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json["translated_message"],
            "How do I prevent leaf spots?",
        )
        self.assertEqual(
            response.json["reply"],
            "ఆకు మచ్చలను ఎలా నివారించాలి?",
        )
        self.assertIn(
            "How do I prevent leaf spots?",
            self.completions.calls[1]["messages"][-1]["content"],
        )
        self.assertIn(
            "You are AI Crop Doctor",
            self.completions.calls[1]["messages"][0]["content"],
        )
        history = response.json["messages"]
        self.assertEqual(history[0]["content"], original_question)
        self.assertEqual(history[0]["language"], "te")
        self.assertEqual(history[1]["content"], "ఆకు మచ్చలను ఎలా నివారించాలి?")
        self.assertEqual(history[1]["language"], "te")

    def test_translation_endpoint_supports_both_directions(self) -> None:
        english_to_telugu = self.client.post(
            "/api/translate",
            json={
                "text": "How do I prevent leaf spots?",
                "source_language": "en",
                "target_language": "te",
            },
        )
        telugu_to_english = self.client.post(
            "/api/translate",
            json={
                "text": "ఆకు మచ్చలను ఎలా నివారించాలి?",
                "source_language": "te",
                "target_language": "en",
            },
        )

        self.assertEqual(english_to_telugu.status_code, 200)
        self.assertEqual(
            english_to_telugu.json["translation"],
            "ఆకు మచ్చలను ఎలా నివారించాలి?",
        )
        self.assertEqual(telugu_to_english.status_code, 200)
        self.assertEqual(
            telugu_to_english.json["translation"],
            "How do I prevent leaf spots?",
        )

    def test_english_question_can_receive_telugu_answer(self) -> None:
        response = self.client.post(
            "/api/voice/chat",
            json={
                "message": "How do I prevent leaf spots?",
                "input_language": "en",
                "output_language": "te",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json["translated_message"],
            "How do I prevent leaf spots?",
        )
        self.assertEqual(response.json["reply"], "ఆకు మచ్చలను ఎలా నివారించాలి?")

    def test_voice_and_translation_inputs_are_validated(self) -> None:
        invalid_voice_requests = (
            {"message": "", "input_language": "te", "output_language": "te"},
            {"message": "x" * 1501, "input_language": "en", "output_language": "en"},
            {"message": "Hello", "input_language": [], "output_language": "te"},
        )
        for payload in invalid_voice_requests:
            with self.subTest(payload=payload):
                self.assertEqual(
                    self.client.post("/api/voice/chat", json=payload).status_code,
                    400,
                )

        invalid_translation = self.client.post(
            "/api/translate",
            json={
                "text": "Hello",
                "source_language": "en",
                "target_language": [],
            },
        )
        self.assertEqual(invalid_translation.status_code, 400)

    def test_provider_failure_returns_error_without_saving_history(self) -> None:
        self.completions.fail = True
        with self.assertLogs("app", level="ERROR"):
            response = self.client.post(
                "/api/voice/chat",
                json={
                    "message": "ఆకు మచ్చలను ఎలా నివారించాలి?",
                    "input_language": "te",
                    "output_language": "te",
                },
            )
        self.assertEqual(response.status_code, 502)
        self.assertEqual(self.client.get("/api/chat/history").json["messages"], [])

    def test_translation_rate_limit_returns_429(self) -> None:
        self.completions.rate_limited = True
        response = self.client.post(
            "/api/translate",
            json={
                "text": "What is organic farming?",
                "source_language": "en",
                "target_language": "te",
            },
        )
        self.assertEqual(response.status_code, 429)
        self.assertEqual(response.json["code"], "translation_rate_limited")

    def test_translation_invalid_api_key_returns_safe_error(self) -> None:
        self.completions.authentication_failed = True
        response = self.client.post(
            "/api/translate",
            json={
                "text": "What is organic farming?",
                "source_language": "en",
                "target_language": "te",
            },
        )

        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json["code"], "translation_auth_error")
        self.assertNotIn("test-secret-not-for-browser", response.get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
