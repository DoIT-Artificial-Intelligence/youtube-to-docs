from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, Tuple


class BaseProvider(ABC):
    """Base class for all providers."""

    def __init__(self, model_name: str):
        self.model_name = model_name


class LLMProvider(ABC):
    """Interface for Large Language Model services."""

    @abstractmethod
    def generate_content(self, prompt: str, **kwargs) -> Tuple[str, int, int]:
        """Returns (response_text, input_tokens, output_tokens)."""
        pass


class STTProvider(ABC):
    """Interface for Speech-to-Text services."""

    @abstractmethod
    def transcribe(
        self,
        audio_path: str,
        url: str,
        language: str = "en",
        duration_seconds: Optional[float] = None,
        **kwargs,
    ) -> Tuple[str, str, int, int]:
        """Returns (transcript_text, srt_content, input_tokens, output_tokens)."""
        pass


class TTSProvider(ABC):
    """Interface for Text-to-Speech services."""

    @abstractmethod
    def generate_speech(
        self, text: str, voice: str, language_code: Optional[str] = None, **kwargs
    ) -> Tuple[bytes, int]:
        """Returns (raw_audio_bytes, sample_rate_hertz)."""
        pass


class TranslationProvider(ABC):
    """Interface for Translation services."""

    @abstractmethod
    def translate(self, text: str, target_lang: str, **kwargs) -> str:
        """Returns translated text."""
        pass


class MultimodalProvider(ABC):
    """Interface for Multimodal (Vision) services."""

    @abstractmethod
    def generate_alt_text(
        self, image_bytes: bytes, language: str = "en", **kwargs
    ) -> Tuple[str, int, int]:
        """Returns (alt_text, input_tokens, output_tokens)."""
        pass


_registry: Dict[str, Any] = {}


def register_provider(name: str, provider_class: Any):
    _registry[name] = provider_class


def get_provider(model_name: str) -> BaseProvider:
    """Factory to get the appropriate provider instance for a model name."""
    if model_name in _registry:
        return _registry[model_name](model_name)
    for prefix, provider_cls in _registry.items():
        if model_name.startswith(prefix):
            return provider_cls(model_name)

    if model_name.startswith("gemini") or model_name.startswith("gemma"):
        from youtube_to_docs.llms import GeminiProvider

        return GeminiProvider(model_name)
    elif model_name.startswith("vertex"):
        from youtube_to_docs.llms import VertexProvider

        return VertexProvider(model_name)
    elif (
        model_name.startswith("bedrock")
        or model_name.startswith("nova")
        or model_name.startswith("claude")
    ):
        from youtube_to_docs.llms import BedrockProvider

        return BedrockProvider(model_name)
    elif model_name.startswith("gcp-"):
        from youtube_to_docs.llms import GCPProvider

        return GCPProvider(model_name)
    elif model_name.startswith("aws-"):
        from youtube_to_docs.llms import AWSProvider

        return AWSProvider(model_name)
    elif model_name.startswith("foundry"):
        from youtube_to_docs.llms import AzureFoundryProvider

        return AzureFoundryProvider(model_name)
    elif model_name.startswith("mai-transcribe"):
        # Microsoft MAI-Transcribe on the Azure Speech fast transcription API.
        from youtube_to_docs.mai_transcribe import MaiTranscribeProvider

        return MaiTranscribeProvider(model_name)
    elif model_name == "cohere-transcribe-2.0":
        # Runs on the user's own GPU behind a vLLM server.
        from youtube_to_docs.cohere_transcribe import CohereTranscribeProvider

        return CohereTranscribeProvider(model_name)
    elif model_name == "nvidia-nemotron-3.5-transcribe":
        # Runs on the user's own GPU, not NVIDIA's hosted API.
        from youtube_to_docs.nemotron_transcribe import NemotronTranscribeProvider

        return NemotronTranscribeProvider(model_name)
    elif model_name.startswith("nvidia-"):
        from youtube_to_docs.nemotron_llm import (
            NemotronLlmProvider,
            is_nemotron_llm_model,
        )

        if is_nemotron_llm_model(model_name):
            return NemotronLlmProvider(model_name)

        from youtube_to_docs.llms import NvidiaProvider

        return NvidiaProvider(model_name)

    raise ValueError(f"Unknown provider for model: {model_name}")
