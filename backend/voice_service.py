"""Orchestration for translated agriculture chat and spoken responses."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from backend.chatbot_service import ChatMessage, GroqChatService
from backend.translation_service import GroqTranslationService


@dataclass(frozen=True)
class VoiceReply:
    translated_message: str
    reply: str


class VoiceAssistantService:
    def __init__(
        self,
        translator: GroqTranslationService,
        chatbot: GroqChatService,
    ) -> None:
        self._translator = translator
        self._chatbot = chatbot

    def reply(
        self,
        message: str,
        history: Sequence[ChatMessage | dict[str, str]],
        input_language: str,
        output_language: str,
    ) -> VoiceReply:
        translated_message = self._translator.translate(
            message,
            input_language,
            "en",
        )
        english_reply = self._chatbot.reply(translated_message, history, "en")
        localized_reply = self._translator.translate(
            english_reply,
            "en",
            output_language,
        )
        return VoiceReply(translated_message, localized_reply)
