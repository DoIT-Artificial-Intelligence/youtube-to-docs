"""
Cohere Transcribe 2.0 (`-t cohere-transcribe-2.0`).

Cohere publishes the model as open weights under Apache 2.0
(https://huggingface.co/CohereLabs/cohere-transcribe-2.0-vllm), served on the
user's own GPU behind a vLLM server (see scripts/cohere_transcribe/README.md).
This module checks that the machine has a GPU that can run it and transcribes
through the OpenAI-compatible `/v1/audio/transcriptions` endpoint with
word-level timestamps.
"""

import math
import os
import subprocess
import sys
import tempfile
from typing import Any, Dict, List, Optional, Tuple

import requests
from rich import print as rprint

from youtube_to_docs.nemotron_transcribe import GpuInfo, detect_gpus
from youtube_to_docs.providers import BaseProvider, STTProvider

COHERE_TRANSCRIBE_MODEL = "cohere-transcribe-2.0"
COHERE_TRANSCRIBE_HF_ID = "CohereLabs/cohere-transcribe-2.0-vllm"

# Served model IDs accepted from GET /v1/models: our serve.sh uses the HF ID,
# while the official Hugging Face README uses `cohere`.
COHERE_TRANSCRIBE_SERVED_NAMES: Tuple[str, ...] = (
    COHERE_TRANSCRIBE_HF_ID,
    COHERE_TRANSCRIBE_MODEL,
    "cohere",
)

# The vLLM server's OpenAI-compatible API. Set COHERE_TRANSCRIBE_URL to use a
# server on another machine; otherwise this machine runs it and must have a GPU.
COHERE_TRANSCRIBE_URL_ENV = "COHERE_TRANSCRIBE_URL"
COHERE_TRANSCRIBE_DEFAULT_URL = "http://127.0.0.1:8000/v1"

# The vLLM Docker image sets VLLM_MAX_AUDIO_DECODE_DURATION_S=4000 (~66 min).
# Chunking at 60 minutes keeps every request comfortably under that limit.
COHERE_CHUNK_SECONDS = 60 * 60

# Seconds to connect, and to wait for one chunk's transcript.
COHERE_TIMEOUT_SECONDS = (30, 30 * 60)

# The 14 languages supported by Cohere Transcribe 2.0.
COHERE_SUPPORTED_LANGUAGES = frozenset(
    {
        "ar",
        "de",
        "el",
        "en",
        "es",
        "fr",
        "it",
        "ja",
        "ko",
        "nl",
        "pl",
        "pt",
        "vi",
        "zh",
    }
)

# Model weights are ~4 GiB in BF16 plus ~4.6 GiB peak activations (~9 GiB total).
# nvidia-smi reports slightly under marketing size (a 12 GB card shows ~11.7 GiB),
# so the limit leaves some room.
COHERE_REQUIREMENTS: Tuple[Tuple[str, float, int, str, str], ...] = (
    ("BF16", 8.0, 11_000, "12 GB", "RTX 3060/4070, L4, A10G, A100, H100"),
)


class CohereSetupError(RuntimeError):
    """This machine or its Cohere Transcribe server can't run the transcription."""


def best_cohere_precision(gpu: GpuInfo) -> Optional[str]:
    """The highest-precision checkpoint the GPU can run, or None."""
    for precision, min_cc, min_mib, _, _ in COHERE_REQUIREMENTS:
        if gpu.compute_capability >= min_cc and gpu.memory_mib >= min_mib:
            return precision
    return None


def _requirements_text() -> str:
    lines = [
        f"- {precision}: {size}, compute capability {min_cc}+ (e.g. {examples})"
        for precision, min_cc, _, size, examples in COHERE_REQUIREMENTS
    ]
    return (
        f"{COHERE_TRANSCRIBE_MODEL} runs on your own NVIDIA GPU. "
        "It needs one GPU with:\n" + "\n".join(lines)
    )


def check_cohere_hardware(
    gpus: Optional[List[GpuInfo]] = None, platform: str = sys.platform
) -> Tuple[bool, str]:
    """
    Checks whether this machine can run Cohere Transcribe 2.0.

    Returns (ok, message). The message names the GPU and precision to use,
    or explains what's missing.
    """
    if not platform.startswith("linux"):
        return False, (
            f"{COHERE_TRANSCRIBE_MODEL} needs Linux (or WSL2 on Windows); "
            f"this machine runs {platform}.\n{_requirements_text()}"
        )

    if gpus is None:
        gpus = detect_gpus()
    if gpus is None:
        return False, (
            "No NVIDIA driver found (nvidia-smi isn't installed).\n"
            f"{_requirements_text()}"
        )
    if not gpus:
        return False, f"nvidia-smi found no GPUs.\n{_requirements_text()}"

    usable = [(gpu, best_cohere_precision(gpu)) for gpu in gpus]
    usable = [(gpu, precision) for gpu, precision in usable if precision]
    if not usable:
        found = ", ".join(
            f"{gpu.name} ({gpu.memory_mib / 1024:.0f} GB, compute capability "
            f"{gpu.compute_capability})"
            for gpu in gpus
        )
        return False, f"Found {found}, which is too small.\n{_requirements_text()}"

    order = [precision for precision, *_ in COHERE_REQUIREMENTS]
    gpu, precision = min(
        usable, key=lambda item: (order.index(item[1]), -item[0].memory_mib)
    )
    return True, (
        f"{gpu.name} ({gpu.memory_mib / 1024:.0f} GB) can run "
        f"{COHERE_TRANSCRIBE_HF_ID} in {precision}."
    )


def cohere_server_url() -> str:
    """The vLLM server's base URL, without a trailing slash."""
    url = os.environ.get(COHERE_TRANSCRIBE_URL_ENV) or COHERE_TRANSCRIBE_DEFAULT_URL
    return url.rstrip("/")


def uses_local_cohere_server() -> bool:
    """True when the server runs on this machine, so its GPU must be checked."""
    return not os.environ.get(COHERE_TRANSCRIBE_URL_ENV)


def _server_hint() -> str:
    return (
        "Start the vLLM server (see scripts/cohere_transcribe/README.md), or "
        f"set {COHERE_TRANSCRIBE_URL_ENV} to a server on another machine."
    )


def _matching_served_model(served: List[Any]) -> Optional[str]:
    for candidate in COHERE_TRANSCRIBE_SERVED_NAMES:
        if candidate in served:
            return candidate
    return None


def check_cohere_server() -> Tuple[bool, str]:
    """Checks that the vLLM server is up and serving Cohere Transcribe 2.0."""
    url = cohere_server_url()
    try:
        response = requests.get(f"{url}/models", timeout=10)
        response.raise_for_status()
        served = [model.get("id") for model in response.json().get("data", [])]
    except Exception as e:
        return False, f"No Cohere Transcribe server at {url} ({e}).\n{_server_hint()}"
    if _matching_served_model(served) is None:
        return False, (
            f"The server at {url} serves {', '.join(map(str, served)) or 'nothing'}, "
            f"not {COHERE_TRANSCRIBE_HF_ID}.\n{_server_hint()}"
        )
    return True, f"Using the Cohere Transcribe server at {url}."


def _resolve_served_model() -> str:
    """Returns the served model ID from /v1/models, defaulting to the HF ID."""
    url = cohere_server_url()
    try:
        response = requests.get(f"{url}/models", timeout=10)
        response.raise_for_status()
        served = [model.get("id") for model in response.json().get("data", [])]
        matched = _matching_served_model(served)
        if matched:
            return matched
    except Exception:
        pass
    return COHERE_TRANSCRIBE_HF_ID


def _normalize_language(language: Optional[str]) -> Optional[str]:
    """Maps a locale like 'en-US' to a supported 2-letter code, or None for auto."""
    if not language:
        return None
    code = language.strip().lower().split("-")[0].split("_")[0]
    return code if code in COHERE_SUPPORTED_LANGUAGES else None


def _cohere_entries(
    response: Dict[str, Any], offset_seconds: float, srt_counter: int
) -> Tuple[str, List[str], int]:
    """Turns one /v1/audio/transcriptions verbose_json response into text and SRT."""
    from youtube_to_docs.llms import _words_to_srt_entries

    text = (response.get("text") or "").strip()
    words = [
        (
            word["word"],
            float(word["start"]) + offset_seconds,
            float(word["end"]) + offset_seconds,
        )
        for word in response.get("words") or []
        if word.get("word")
    ]
    if not words and text:
        duration = float(response.get("duration") or 0.0)
        words = [(text, offset_seconds, offset_seconds + duration)]
    entries, srt_counter = _words_to_srt_entries(words, srt_counter)
    return text, entries, srt_counter


def _transcribe_chunk(
    audio_path: str, language: Optional[str], served_model: str
) -> Dict[str, Any]:
    """Sends one FLAC file to /v1/audio/transcriptions and returns its JSON."""
    data: Dict[str, str] = {
        "model": served_model,
        "response_format": "verbose_json",
        "timestamp_granularities[]": "word",
    }
    lang = _normalize_language(language)
    if lang:
        data["language"] = lang
    with open(audio_path, "rb") as f:
        response = requests.post(
            f"{cohere_server_url()}/audio/transcriptions",
            data=data,
            files={"file": (os.path.basename(audio_path), f, "audio/flac")},
            timeout=COHERE_TIMEOUT_SECONDS,
        )
    response.raise_for_status()
    return response.json()


def transcribe_cohere(
    audio_path: str,
    url: str,
    language: Optional[str] = "en",
    duration_seconds: Optional[float] = None,
) -> Tuple[str, str, int, int]:
    """
    Transcribes audio with Cohere Transcribe 2.0 on a vLLM server, with word
    timestamps.

    Returns (transcript_text, srt_content, input_tokens, output_tokens).
    """
    try:
        import static_ffmpeg

        static_ffmpeg.add_paths()
    except ImportError:
        pass  # Fall back to an ffmpeg already on the PATH.

    served_model = _resolve_served_model()
    chunk_count = max(1, math.ceil((duration_seconds or 0) / COHERE_CHUNK_SECONDS))
    if chunk_count > 1:
        rprint(
            f"[cyan]Audio is long ({duration_seconds:.0f}s). Transcribing in "
            f"{chunk_count} chunks...[/cyan]"
        )

    text_parts: List[str] = []
    srt_entries: List[str] = []
    srt_counter = 1
    with tempfile.TemporaryDirectory() as temp_dir:
        for i in range(chunk_count):
            offset = i * COHERE_CHUNK_SECONDS
            chunk_path = os.path.join(temp_dir, f"chunk_{i:03d}.flac")
            command = ["ffmpeg", "-y", "-loglevel", "error"]
            if chunk_count > 1:
                command += ["-ss", str(offset), "-t", str(COHERE_CHUNK_SECONDS)]
            command += ["-i", audio_path, "-vn", "-ac", "1", "-ar", "16000"]
            command += ["-c:a", "flac", chunk_path]
            try:
                subprocess.run(command, check=True)
            except (subprocess.CalledProcessError, FileNotFoundError) as e:
                return f"Error: converting audio with ffmpeg failed: {e}", "", 0, 0

            if chunk_count > 1:
                rprint(f"  Transcribing chunk {i + 1}/{chunk_count}...")
            try:
                response = _transcribe_chunk(chunk_path, language, served_model)
            except requests.HTTPError as e:
                detail = e.response.text[:500] if e.response is not None else ""
                return f"Error: Cohere Transcribe server failed: {e} {detail}", "", 0, 0
            except Exception as e:
                return f"Error: Cohere Transcribe server failed: {e}", "", 0, 0

            text, entries, srt_counter = _cohere_entries(response, offset, srt_counter)
            if text:
                text_parts.append(text)
            srt_entries.extend(entries)

    transcript_text = " ".join(text_parts)
    if not transcript_text:
        return (
            f"Error: {COHERE_TRANSCRIBE_MODEL} returned no transcript for {url}",
            "",
            0,
            0,
        )
    return transcript_text, "\n".join(srt_entries), 0, 0


class CohereTranscribeProvider(BaseProvider, STTProvider):
    def transcribe(
        self,
        audio_path: str,
        url: str,
        language: str = "en",
        duration_seconds: Optional[float] = None,
        **kwargs,
    ) -> Tuple[str, str, int, int]:
        return transcribe_cohere(audio_path, url, language, duration_seconds)
