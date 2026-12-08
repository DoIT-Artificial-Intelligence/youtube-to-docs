"""Benchmarks speech-to-text (ASR) models on TEDLIUM long-form (test split).

Downloads the 11 full TED talks (~2.6 hours) from
`distil-whisper/tedlium-long-form` on Hugging Face (cached locally), runs each
STT model through `youtube-to-docs`'s provider interface, and computes corpus
Word Error Rate (WER) using Open ASR Leaderboard normalization
(`whisper-normalizer` + `jiwer`), wall-clock time, RTFx, and cost.

Usage:
    uv run --extra all --with jiwer --with whisper-normalizer \\
        scripts/performance/asr_wer.py

To run or refresh a subset of models and upsert into `docs/assets/asr_wer.csv`:
    uv run --extra all --with jiwer --with whisper-normalizer \\
        scripts/performance/asr_wer.py --models mai-transcribe-2.5,cohere-transcribe-2.0
"""

import argparse
import json
import os
import re
import time
import wave
from datetime import date

import jiwer
import polars as pl
from dotenv import load_dotenv
from tables import FAILED_TIME, write_asr_table
from whisper_normalizer.english import EnglishTextNormalizer

from youtube_to_docs.llms import get_model_pricing
from youtube_to_docs.providers import STTProvider, get_provider

DATASET_ID = "distil-whisper/tedlium-long-form"
PARQUET_URL = (
    f"https://huggingface.co/api/datasets/{DATASET_ID}/parquet/default/test/0.parquet"
)
CACHE_DIR = os.path.expanduser("~/.cache/youtube-to-docs/tedlium-long-form-test")

MODELS = [
    "mai-transcribe-2.5",
    "mai-transcribe-2",
    "cohere-transcribe-2.0",
    "nvidia-nemotron-3.5-transcribe",
    "gemini-3.5-transcribe",
    "gemini-3.5-flash-lite",
    "gemini-4-carbon",
    "aws-transcribe",
    "nvidia-parakeet-tdt-0.6b-v2",
]

COLUMNS = [
    "model",
    "wer",
    "time (seconds)",
    "rtfx",
    "total_cost",
    "audio_seconds",
    "clips",
    "date (today)",
]

_SPEAKER_LABEL_RE = re.compile(r"\[Speaker\s+\d+\]\s*", re.IGNORECASE)


def _extract_text_from_srt(srt_content: str) -> str:
    text_blocks = []
    for line in srt_content.strip().splitlines():
        line = line.strip()
        if not line or re.match(r"^\d+$", line) or "-->" in line:
            continue
        line = re.sub(r"<[^>]+>", "", line)
        if line:
            text_blocks.append(line)
    return " ".join(text_blocks)


def _wav_duration(path: str) -> float:
    with wave.open(path, "rb") as w:
        return w.getnframes() / float(w.getframerate())


def load_tedlium_test() -> list[dict]:
    """Downloads (if needed) and returns the 11 TEDLIUM long-form test talks."""
    manifest_path = os.path.join(CACHE_DIR, "manifest.json")
    if os.path.exists(manifest_path):
        with open(manifest_path) as f:
            items = json.load(f)
        if items and all(os.path.exists(item["audio_path"]) for item in items):
            return items

    os.makedirs(CACHE_DIR, exist_ok=True)
    print(f"Downloading {DATASET_ID} (test split) from Hugging Face...")
    df = pl.read_parquet(PARQUET_URL)
    items = []
    for idx, row in enumerate(df.iter_rows(named=True)):
        speaker_id = row["speaker_id"]
        audio_info = row["audio"]
        filename = f"{idx:02d}_{speaker_id}.wav"
        audio_path = os.path.join(CACHE_DIR, filename)
        with open(audio_path, "wb") as f:
            f.write(audio_info["bytes"])
        duration = _wav_duration(audio_path)
        items.append(
            {
                "id": speaker_id,
                "audio_path": audio_path,
                "duration_seconds": round(duration, 2),
                "reference": row["text"].strip(),
            }
        )
    with open(manifest_path, "w") as f:
        json.dump(items, f, indent=2)
    return items


def benchmark_model(
    model: str, items: list[dict], normalizer: EnglishTextNormalizer
) -> dict:
    provider = get_provider(model)
    if not isinstance(provider, STTProvider):
        raise ValueError(f"{model} is not an STTProvider")

    total_audio_s = sum(item["duration_seconds"] for item in items)
    refs: list[str] = []
    hyps: list[str] = []
    per_clip: list[dict] = []
    total_in_tok = 0
    total_out_tok = 0
    start_time = time.time()

    for i, item in enumerate(items, 1):
        clip_start = time.time()
        text, srt_content, in_tok, out_tok = provider.transcribe(
            item["audio_path"],
            f"tedlium://{item['id']}",
            language="en",
            duration_seconds=item["duration_seconds"],
            srt=True,
        )
        clip_elapsed = round(time.time() - clip_start, 2)
        if not text and srt_content:
            text = _extract_text_from_srt(srt_content)
        if not text:
            text, _, fb_in, fb_out = provider.transcribe(
                item["audio_path"],
                f"tedlium://{item['id']}",
                language="en",
                duration_seconds=item["duration_seconds"],
                srt=False,
            )
            in_tok = (in_tok or 0) + (fb_in or 0)
            out_tok = (out_tok or 0) + (fb_out or 0)
        if not text or text.startswith("Error:") or "API Error" in text[:100]:
            raise RuntimeError(f"Clip {item['id']} failed: {text[:300]}")

        clean_hyp = _SPEAKER_LABEL_RE.sub("", text).strip()
        norm_ref = normalizer(item["reference"])
        norm_hyp = normalizer(clean_hyp)
        clip_wer = jiwer.wer(norm_ref, norm_hyp)
        print(
            f"  [{i}/{len(items)}] {item['id']} ({item['duration_seconds']:.0f}s): "
            f"WER={clip_wer * 100:.2f}% in {clip_elapsed:.1f}s"
        )
        refs.append(norm_ref)
        hyps.append(norm_hyp)
        total_in_tok += in_tok or 0
        total_out_tok += out_tok or 0
        per_clip.append(
            {
                "id": item["id"],
                "duration_seconds": item["duration_seconds"],
                "time_seconds": clip_elapsed,
                "wer": round(clip_wer, 6),
                "hypothesis": clean_hyp,
            }
        )

    elapsed = round(time.time() - start_time, 2)
    corpus_wer = round(jiwer.wer(refs, hyps), 6)
    rtfx = round(total_audio_s / elapsed, 2) if elapsed > 0 else 0.0

    cost = 0.0
    input_price, output_price = get_model_pricing(model)
    if input_price is not None and output_price is not None:
        cost = round(
            (total_in_tok * input_price + total_out_tok * output_price) / 1_000_000,
            4,
        )

    runs_dir = os.path.join(CACHE_DIR, "runs")
    os.makedirs(runs_dir, exist_ok=True)
    with open(os.path.join(runs_dir, f"{model}.json"), "w") as f:
        json.dump(
            {
                "model": model,
                "wer": corpus_wer,
                "time_seconds": elapsed,
                "rtfx": rtfx,
                "total_cost": cost,
                "clips": per_clip,
            },
            f,
            indent=2,
        )

    return {
        "model": model,
        "wer": corpus_wer,
        "time (seconds)": elapsed,
        "rtfx": rtfx,
        "total_cost": cost,
        "audio_seconds": round(total_audio_s, 1),
        "clips": len(items),
        "date (today)": date.today(),
    }


def main():
    load_dotenv()
    parser = argparse.ArgumentParser(
        description=(
            "Benchmark ASR models for WER, speed, and cost on TEDLIUM long-form."
        )
    )
    parser.add_argument(
        "--models",
        help=(
            "Comma-separated list of models to benchmark and upsert into "
            "docs/assets/asr_wer.csv (instead of running all models)."
        ),
    )
    args = parser.parse_args()
    models_to_run = (
        [m.strip() for m in args.models.split(",") if m.strip()]
        if args.models
        else MODELS
    )
    upsert = bool(args.models)

    items = load_tedlium_test()
    total_audio_s = sum(item["duration_seconds"] for item in items)
    print(
        f"Loaded {len(items)} TED talks ({total_audio_s / 3600:.2f} hours, "
        f"{total_audio_s:.0f}s total)."
    )

    normalizer = EnglishTextNormalizer()
    script_dir = os.path.dirname(os.path.abspath(__file__))
    docs_assets_dir = os.path.abspath(os.path.join(script_dir, "../../docs/assets"))
    os.makedirs(docs_assets_dir, exist_ok=True)

    output_path = os.path.join(docs_assets_dir, "asr_wer.csv")
    md_output_path = os.path.join(docs_assets_dir, "asr_wer.md")

    if upsert and os.path.exists(output_path):
        existing = pl.read_csv(output_path, try_parse_dates=True)
        existing_rows = {r["model"]: r for r in existing.iter_rows(named=True)}
    else:
        existing_rows = {}

    for model in models_to_run:
        print(f"\n=== Benchmarking {model} ===")
        try:
            row = benchmark_model(model, items, normalizer)
            print(
                f"=> {model}: WER={row['wer'] * 100:.2f}%, "
                f"time={row['time (seconds)']:.1f}s ({row['rtfx']:.1f}x), "
                f"cost=${row['total_cost']:.3f}"
            )
        except Exception as e:
            print(f"=> {model} FAILED: {e}")
            row = {
                "model": model,
                "wer": FAILED_TIME,
                "time (seconds)": FAILED_TIME,
                "rtfx": 0.0,
                "total_cost": 0.0,
                "audio_seconds": round(total_audio_s, 1),
                "clips": len(items),
                "date (today)": date.today(),
            }
        existing_rows[model] = row

        # Save after each model so partial progress is preserved.
        df = (
            pl.DataFrame(list(existing_rows.values()))
            .select(COLUMNS)
            .sort(["wer", "time (seconds)"])
        )
        df.write_csv(output_path)
        write_asr_table(df, md_output_path)

    print(f"\nSaved results to {output_path} and {md_output_path}")


if __name__ == "__main__":
    main()
