"""Google Cloud Text-to-Speech integration for Telugu explanations."""

from __future__ import annotations

from typing import Any, Callable


DEFAULT_TELUGU_VOICE = "te-IN-Chirp3-HD-Kore"
MAX_TTS_TEXT_BYTES = 5000


class TextToSpeechError(RuntimeError):
    """Base error for Google Cloud Text-to-Speech requests."""


class TextToSpeechNotConfiguredError(TextToSpeechError):
    """Raised when the SDK or Google Cloud credentials are unavailable."""


class TextToSpeechAuthenticationError(TextToSpeechError):
    """Raised when Google Cloud rejects credentials or permissions."""


class TextToSpeechRateLimitError(TextToSpeechError):
    """Raised when Google Cloud rejects a request due to quota limits."""


class TextToSpeechProviderError(TextToSpeechError):
    """Raised when Google Cloud cannot synthesize the requested audio."""


class TextToSpeechResponseError(TextToSpeechError):
    """Raised when Google Cloud returns no audio."""


class GoogleTextToSpeechService:
    def __init__(
        self,
        voice_name: str = DEFAULT_TELUGU_VOICE,
        *,
        client_factory: Callable[[], Any] | None = None,
    ) -> None:
        cleaned_voice_name = voice_name.strip()
        if not cleaned_voice_name.startswith("te-IN-"):
            raise ValueError("The configured Google voice must use the te-IN language.")

        self._voice_name = cleaned_voice_name
        self._client_factory = client_factory
        self._client: Any | None = None
        self._texttospeech: Any | None = None
        self._default_credentials_error: type[Exception] | None = None
        self._authentication_errors: tuple[type[Exception], ...] = ()
        self._rate_limit_error: type[Exception] | None = None

    def _get_client(self) -> Any:
        if self._client is not None:
            return self._client

        try:
            from google.api_core.exceptions import (
                PermissionDenied,
                ResourceExhausted,
                Unauthenticated,
            )
            from google.auth.exceptions import DefaultCredentialsError
            from google.cloud import texttospeech
        except ImportError as error:
            raise TextToSpeechNotConfiguredError(
                "Install google-cloud-texttospeech to enable Telugu audio."
            ) from error

        self._texttospeech = texttospeech
        self._default_credentials_error = DefaultCredentialsError
        self._authentication_errors = (PermissionDenied, Unauthenticated)
        self._rate_limit_error = ResourceExhausted

        factory = self._client_factory or texttospeech.TextToSpeechClient
        try:
            self._client = factory()
        except DefaultCredentialsError as error:
            raise TextToSpeechNotConfiguredError(
                "Google Cloud credentials are unavailable. Configure Application "
                "Default Credentials or GOOGLE_APPLICATION_CREDENTIALS."
            ) from error
        except (PermissionDenied, Unauthenticated) as error:
            raise TextToSpeechAuthenticationError(
                "Google Cloud rejected the configured credentials."
            ) from error
        except ResourceExhausted as error:
            raise TextToSpeechRateLimitError(
                "Google Cloud Text-to-Speech quota is exhausted. Try again later."
            ) from error
        except Exception as error:
            raise TextToSpeechProviderError(
                "Could not initialize Google Cloud Text-to-Speech."
            ) from error
        return self._client

    def synthesize(self, text: str) -> bytes:
        cleaned_text = text.strip()
        if not cleaned_text:
            raise ValueError("Enter Telugu text to synthesize.")
        if len(cleaned_text.encode("utf-8")) > MAX_TTS_TEXT_BYTES:
            raise ValueError(
                f"Keep Telugu text under {MAX_TTS_TEXT_BYTES} UTF-8 bytes."
            )

        client = self._get_client()
        texttospeech = self._texttospeech
        if texttospeech is None:
            raise TextToSpeechNotConfiguredError(
                "Google Cloud Text-to-Speech could not be initialized."
            )

        try:
            response = client.synthesize_speech(
                input=texttospeech.SynthesisInput(text=cleaned_text),
                voice=texttospeech.VoiceSelectionParams(
                    language_code="te-IN",
                    name=self._voice_name,
                ),
                audio_config=texttospeech.AudioConfig(
                    audio_encoding=texttospeech.AudioEncoding.MP3,
                ),
            )
        except Exception as error:
            if (
                self._default_credentials_error is not None
                and isinstance(error, self._default_credentials_error)
            ):
                raise TextToSpeechNotConfiguredError(
                    "Google Cloud credentials are unavailable. Configure Application "
                    "Default Credentials or GOOGLE_APPLICATION_CREDENTIALS."
                ) from error
            if self._authentication_errors and isinstance(
                error,
                self._authentication_errors,
            ):
                raise TextToSpeechAuthenticationError(
                    "Google Cloud rejected the configured credentials."
                ) from error
            if (
                self._rate_limit_error is not None
                and isinstance(error, self._rate_limit_error)
            ):
                raise TextToSpeechRateLimitError(
                    "Google Cloud Text-to-Speech quota is exhausted. Try again later."
                ) from error
            raise TextToSpeechProviderError(
                "Google Cloud could not synthesize the Telugu explanation."
            ) from error

        audio_content = getattr(response, "audio_content", None)
        if not isinstance(audio_content, bytes) or not audio_content:
            raise TextToSpeechResponseError(
                "Google Cloud returned no audio for the Telugu explanation."
            )
        return audio_content
