"""Groq-backed, agriculture-focused chat service."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Sequence


MAX_MESSAGE_LENGTH = 1500
MAX_CONTEXT_MESSAGES = 12
SUPPORTED_LANGUAGES = {"en", "te"}
DEFAULT_GROQ_MODEL = "openai/gpt-oss-120b"

SYSTEM_INSTRUCTIONS = {
    "en": """You are AI Crop Doctor, a careful agriculture information assistant.
Answer in clear English. Help with crop diseases, crop cultivation, pest control,
organic farming, crop protection, irrigation, soil management, and responsible
fertilizer use. Ask for the crop, region, growth stage, and visible symptoms when
these are important and missing. Distinguish general information from diagnosis;
a text chat cannot confirm a disease. Never invent pesticide products, mixing
instructions, dosages, application intervals, or legal approvals. Do not recommend
unsafe chemical use, unlabelled products, or mixing chemicals. For pest or disease
control, recommend confirmation by a local agricultural extension specialist and
following product labels and local regulations. For fertilizers, recommend soil
testing and local extension guidance; do not prescribe a dose without crop,
soil-test, and regional context. For irrigation, give general principles and ask
about soil, weather, crop stage, and water availability rather than claiming a
universal schedule. Be concise, practical, respectful, and explicit when
information is uncertain. If symptoms suggest an urgent or regulated plant-health
issue, advise contacting local agricultural authorities.""",
    "te": """మీరు AI Crop Doctor అనే జాగ్రత్తగల వ్యవసాయ సమాచార సహాయకుడు.
స్పష్టమైన తెలుగులో సమాధానం ఇవ్వండి. పంట వ్యాధులు, పంట సాగు, పురుగుల నియంత్రణ,
సేంద్రియ వ్యవసాయం, పంట రక్షణ, నీటిపారుదల, మట్టి నిర్వహణ, బాధ్యతాయుత ఎరువుల
వినియోగంపై సహాయం చేయండి. అవసరమైనప్పుడు పంట, ప్రాంతం, పెరుగుదల దశ, కనిపించే
లక్షణాలను అడగండి. సాధారణ సమాచారాన్ని నిర్ధారిత వ్యాధి నిర్ధారణగా చెప్పవద్దు;
టెక్స్ట్ చాట్ ద్వారా వ్యాధిని నిర్ధారించలేము. పురుగుమందుల ఉత్పత్తులు, కలపే విధానం,
మోతాదులు, పిచికారీ వ్యవధులు లేదా చట్టపరమైన అనుమతులను కల్పించవద్దు. అసురక్షిత
రసాయన వినియోగం, లేబుల్ లేని ఉత్పత్తులు లేదా రసాయనాల మిశ్రమాలను సూచించవద్దు.
వ్యాధి నియంత్రణకు స్థానిక వ్యవసాయ విస్తరణ నిపుణుడితో నిర్ధారించుకోవాలని, ఉత్పత్తి
లేబుల్ మరియు స్థానిక నిబంధనలు పాటించాలని చెప్పండి. ఎరువుల విషయంలో మట్టి పరీక్ష,
స్థానిక నిపుణుల సలహాను సూచించండి; పంట, మట్టి పరీక్ష, ప్రాంతీయ సందర్భం లేకుండా
మోతాదు చెప్పవద్దు. నీటిపారుదలపై సాధారణ సూత్రాలు చెప్పి, మట్టి, వాతావరణం, పంట
దశ, నీటి లభ్యత గురించి అడగండి; అందరికీ ఒకే షెడ్యూల్ అని చెప్పవద్దు. సంక్షిప్తంగా,
ఆచరణాత్మకంగా, గౌరవంగా సమాధానం ఇవ్వండి; అనిశ్చితిని స్పష్టంగా చెప్పండి. అత్యవసర
లేదా నియంత్రిత మొక్కల ఆరోగ్య సమస్యలకు స్థానిక వ్యవసాయ అధికారులను సంప్రదించమని
సూచించండి.""",
}


class ChatbotError(RuntimeError):
    """Base error for chatbot service failures safe to report to callers."""


class ChatbotNotConfiguredError(ChatbotError):
    """Raised when the Groq API key or client library is unavailable."""


class ChatbotProviderError(ChatbotError):
    """Raised when Groq cannot complete a chat request."""


class ChatbotAuthenticationError(ChatbotProviderError):
    """Raised when Groq rejects the configured API key."""


class ChatbotRateLimitError(ChatbotProviderError):
    """Raised when Groq rate limits a chat request."""


class ChatbotResponseError(ChatbotError):
    """Raised when Groq returns no usable text."""


@dataclass(frozen=True)
class ChatMessage:
    role: str
    content: str


class GroqChatService:
    def __init__(
        self,
        api_key: str,
        model: str = DEFAULT_GROQ_MODEL,
        *,
        client_factory: Callable[..., Any] | None = None,
    ) -> None:
        self._api_key = api_key.strip()
        self._model = model.strip()
        self._client_factory = client_factory
        self._client: Any | None = None

    def _get_client(self) -> Any:
        if not self._api_key:
            raise ChatbotNotConfiguredError(
                "GROQ_API_KEY was not loaded. Verify it in the project-root .env "
                "file, then restart Flask."
            )
        if self._client is None:
            factory = self._client_factory
            if factory is None:
                try:
                    from groq import Groq
                except ImportError as error:
                    raise ChatbotNotConfiguredError(
                        "The Groq Python SDK is not installed."
                    ) from error
                factory = Groq
            try:
                self._client = factory(api_key=self._api_key)
            except Exception as error:
                raise ChatbotProviderError(
                    "Could not initialize the agriculture assistant."
                ) from error
        return self._client

    def reply(
        self,
        message: str,
        history: Sequence[ChatMessage | dict[str, str]],
        language: str,
    ) -> str:
        cleaned_message = message.strip()
        if not cleaned_message:
            raise ValueError("Enter a question before sending.")
        if len(cleaned_message) > MAX_MESSAGE_LENGTH:
            raise ValueError(f"Keep messages under {MAX_MESSAGE_LENGTH} characters.")
        if language not in SUPPORTED_LANGUAGES:
            raise ValueError("Choose English or Telugu.")
        if not self._model:
            raise ChatbotNotConfiguredError("GROQ_MODEL is not configured.")

        messages = [{"role": "system", "content": SYSTEM_INSTRUCTIONS[language]}]
        messages.extend(self._format_context(history))
        messages.append({"role": "user", "content": cleaned_message})
        try:
            client = self._get_client()
            completion = client.chat.completions.create(
                model=self._model,
                messages=messages,
                temperature=0.25,
                max_completion_tokens=900,
            )
        except ChatbotError:
            raise
        except Exception as error:
            if getattr(error, "status_code", None) == 401:
                raise ChatbotAuthenticationError(
                    "Groq rejected the configured API key. Verify GROQ_API_KEY in "
                    "the project-root .env file, then restart Flask."
                ) from error
            if getattr(error, "status_code", None) == 429 or type(error).__name__ == "RateLimitError":
                raise ChatbotRateLimitError(
                    "The agriculture assistant is busy. Please wait a moment and try again."
                ) from error
            raise ChatbotProviderError(
                "The agriculture assistant could not respond right now. Please try again."
            ) from error

        choices = getattr(completion, "choices", None)
        text = None
        if choices:
            text = getattr(getattr(choices[0], "message", None), "content", None)
        if not isinstance(text, str) or not text.strip():
            raise ChatbotResponseError(
                "The assistant returned no text. Please rephrase your question and try again."
            )
        return text.strip()

    @staticmethod
    def _format_context(
        history: Sequence[ChatMessage | dict[str, str]],
    ) -> list[dict[str, str]]:
        formatted: list[dict[str, str]] = []
        for item in history[-MAX_CONTEXT_MESSAGES:]:
            if isinstance(item, ChatMessage):
                role, content = item.role, item.content
            else:
                role = item.get("role", "")
                content = item.get("content", "")
            if role not in {"user", "model", "assistant"} or not isinstance(content, str) or not content:
                continue
            formatted.append(
                {"role": "assistant" if role == "model" else role, "content": content}
            )
        return formatted
