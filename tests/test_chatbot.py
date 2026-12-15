from __future__ import annotations

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from types import SimpleNamespace

from app import create_app
from backend.chatbot_service import GroqChatService, SYSTEM_INSTRUCTIONS


class FakeCompletions:
    def __init__(self) -> None:
        self.calls: list[dict] = []
        self.fail = False
        self.empty_response = False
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
        if self.empty_response:
            content = None
        elif kwargs["messages"][-1]["content"] == "What is organic farming?":
            content = "Organic farming uses ecological practices and avoids synthetic inputs."
        elif kwargs["messages"][0]["content"] == SYSTEM_INSTRUCTIONS["te"]:
            content = "తెలుగు సమాధానం"
        else:
            content = "English answer"
        return SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content=content))]
        )


class FakeClient:
    def __init__(self) -> None:
        self.chat = SimpleNamespace(
            completions=FakeCompletions(),
        )


class ChatbotApiTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        root = Path(self.temp_dir.name)
        self.app = create_app(
            {
                "TESTING": True,
                "SECRET_KEY": "test-only-session-key",
                "GROQ_API_KEY": "test-secret-not-for-browser",
                "GROQ_MODEL": "openai/gpt-oss-120b",
                "DATABASE_PATH": root / "chat.sqlite3",
                "UPLOAD_FOLDER": root / "uploads",
            }
        )
        self.client = self.app.test_client()
        self.fake_client = FakeClient()
        self.app.extensions["chatbot_service"] = GroqChatService(
            "test-secret-not-for-browser",
            client_factory=lambda **_: self.fake_client,
        )

    def test_organic_farming_question_reaches_groq_and_returns_answer(self) -> None:
        response = self.client.post(
            "/api/chat",
            json={"message": "What is organic farming?", "language": "en"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("Organic farming", response.json["reply"])
        request = self.fake_client.chat.completions.calls[0]
        self.assertEqual(request["model"], "openai/gpt-oss-120b")
        self.assertEqual(request["messages"][0]["content"], SYSTEM_INSTRUCTIONS["en"])
        self.assertEqual(request["messages"][-1]["content"], "What is organic farming?")
        self.assertEqual(len(self.client.get("/api/chat/history").json["messages"]), 2)

    def test_english_and_telugu_context_are_sent_and_saved(self) -> None:
        english = self.client.post(
            "/api/chat",
            json={"message": "How can I prevent leaf spots?", "language": "en"},
        )
        telugu_question = "ఆకు మచ్చలను ఎలా నివారించాలి?"
        telugu = self.client.post(
            "/api/chat",
            json={"message": telugu_question, "language": "te"},
        )

        self.assertEqual(english.status_code, 200)
        self.assertEqual(english.json["reply"], "English answer")
        self.assertEqual(telugu.status_code, 200)
        self.assertEqual(telugu.json["reply"], "తెలుగు సమాధానం")
        second_call = self.fake_client.chat.completions.calls[1]
        self.assertEqual(
            second_call["messages"][0]["content"],
            SYSTEM_INSTRUCTIONS["te"],
        )
        self.assertEqual(
            [message["content"] for message in second_call["messages"][1:]],
            [
                "How can I prevent leaf spots?",
                "English answer",
                telugu_question,
            ],
        )
        self.assertEqual(
            [message["role"] for message in second_call["messages"][1:]],
            ["user", "assistant", "user"],
        )
        self.assertEqual(len(self.client.get("/api/chat/history").json["messages"]), 4)

    def test_history_is_session_scoped_and_can_be_cleared(self) -> None:
        self.client.post(
            "/api/chat",
            json={"message": "How should I water tomatoes?", "language": "en"},
        )
        other_client = self.app.test_client()

        self.assertEqual(other_client.get("/api/chat/history").json["messages"], [])
        self.assertEqual(self.client.post("/api/chat/clear").status_code, 200)
        self.assertEqual(self.client.get("/api/chat/history").json["messages"], [])

    def test_invalid_requests_are_rejected(self) -> None:
        invalid_requests = (
            ({"message": "", "language": "en"}, 400),
            ({"message": "x" * 1501, "language": "en"}, 400),
            ({"message": "Hello", "language": "fr"}, 400),
        )
        for payload, expected_status in invalid_requests:
            with self.subTest(payload=payload):
                response = self.client.post("/api/chat", json=payload)
                self.assertEqual(response.status_code, expected_status)

        response = self.client.post(
            "/api/chat",
            data="not json",
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)

    def test_provider_and_empty_response_failures_are_not_saved(self) -> None:
        completions = self.fake_client.chat.completions
        completions.fail = True
        with self.assertLogs("app", level="ERROR"):
            failed = self.client.post(
                "/api/chat",
                json={"message": "What can I do about leaf spots?", "language": "en"},
            )
        self.assertEqual(failed.status_code, 502)
        self.assertEqual(self.client.get("/api/chat/history").json["messages"], [])

        completions.fail = False
        completions.empty_response = True
        with self.assertLogs("app", level="ERROR"):
            empty = self.client.post(
                "/api/chat",
                json={"message": "How can I improve soil?", "language": "en"},
            )
        self.assertEqual(empty.status_code, 502)
        self.assertEqual(self.client.get("/api/chat/history").json["messages"], [])

    def test_rate_limit_returns_429_and_does_not_save_exchange(self) -> None:
        self.fake_client.chat.completions.rate_limited = True
        response = self.client.post(
            "/api/chat",
            json={"message": "What is organic farming?", "language": "en"},
        )
        self.assertEqual(response.status_code, 429)
        self.assertEqual(response.json["code"], "chatbot_rate_limited")
        self.assertEqual(self.client.get("/api/chat/history").json["messages"], [])

    def test_invalid_api_key_returns_safe_configuration_error(self) -> None:
        self.fake_client.chat.completions.authentication_failed = True
        response = self.client.post(
            "/api/chat",
            json={"message": "What is organic farming?", "language": "en"},
        )

        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json["code"], "chatbot_auth_error")
        self.assertIn("restart Flask", response.json["error"])
        self.assertNotIn("test-secret-not-for-browser", response.get_data(as_text=True))
        self.assertEqual(self.client.get("/api/chat/history").json["messages"], [])

    def test_missing_key_returns_service_unavailable_and_page_hides_key(self) -> None:
        page = self.client.get("/chatbot")
        self.assertEqual(page.status_code, 200)
        self.assertNotIn(b"test-secret-not-for-browser", page.data)
        self.assertNotIn(b"GROQ_API_KEY", page.data)

        root = Path(self.temp_dir.name)
        missing_key_app = create_app(
            {
                "TESTING": True,
                "SECRET_KEY": "test-only-session-key",
                "GROQ_API_KEY": "",
                "GROQ_MODEL": "openai/gpt-oss-120b",
                "DATABASE_PATH": root / "missing-key.sqlite3",
                "UPLOAD_FOLDER": root / "uploads-missing-key",
            }
        )
        response = missing_key_app.test_client().post(
            "/api/chat",
            json={"message": "What causes leaf spots?", "language": "en"},
        )
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json["code"], "chatbot_not_configured")


if __name__ == "__main__":
    unittest.main()
