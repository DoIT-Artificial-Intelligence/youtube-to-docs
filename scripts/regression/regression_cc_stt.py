"""
Regression test for --corrected-captions (Gemini Transcribe STT source).

Transcribes with Gemini 3.5 Transcribe (`-t gemini-3.5-transcribe`) and
corrects that SRT in the same run with `-cc {model}-gemini-3.5-transcribe`,
using the YouTube captions as the second transcript.

Requires:
    GEMINI_API_KEY        — for transcription and correction

Run with:
    uv run --extra all python scripts/regression/regression_cc_stt.py

To force a specific correction model:
    CC_MODEL=gemini-3.5-flash-lite uv run --extra all python \
        scripts/regression/regression_cc_stt.py
"""

import os
import sys

from regression_core import (
    ARTIFACTS_DIR,
    check_cloud_stack,
    clear_artifacts,
    get_default_model,
    run_regression,
    verify_corrected_captions,
)


def main() -> None:
    print("=== Regression: --corrected-captions (Gemini Transcribe source) ===\n")

    if "GEMINI_API_KEY" not in os.environ:
        print("ERROR: GEMINI_API_KEY is required.")
        sys.exit(1)

    clear_artifacts()

    available_models = check_cloud_stack()
    if not available_models:
        print("No models available. Check your environment variables.")
        sys.exit(1)
    model = os.environ.get("CC_MODEL") or get_default_model(available_models)
    print(f"Correction model: {model}")

    out = os.path.join(ARTIFACTS_DIR, "regression_cc_stt.csv")
    run_regression(
        model=None,
        transcript_model="gemini-3.5-transcribe",
        infographic_model=None,
        tts_model=None,
        no_youtube_summary=True,
        output_target=out,
        corrected_captions=f"{model}-gemini-3.5-transcribe",
    )
    verify_corrected_captions(
        out, f"Corrected Captions File {model} from gemini-3.5-transcribe"
    )
    print("\n=== SUCCESS ===")


if __name__ == "__main__":
    main()
