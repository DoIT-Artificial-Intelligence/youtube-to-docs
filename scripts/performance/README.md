# Performance Scripts

This directory contains scripts for benchmarking the performance of various models and processes in the `youtube-to-docs` project.

## Scripts

### `time_to_summary.py`

This script benchmarks the time it takes for different LLM models to generate a summary for a specific YouTube video transcript.

#### Usage

To run the script, use `uv run`:

```bash
uv run --extra all scripts/performance/time_to_summary.py
```

#### What it does:
1.  Fetches the transcript for a hardcoded video ID (`atmGAHYpf_c`).
2.  Iterates through a predefined list of models (Bedrock, including OpenAI GPT models on Bedrock, Gemini, Vertex, Foundry).
3.  Measures the time taken by `generate_summary` for each model.
4.  If a model fails, returns an error message (e.g. a retired model) or returns no output tokens, the time is set to `999`.
5.  Outputs the results to a CSV file named `time_to_summarize.csv`.

#### Output
The output CSV `time_to_summarize.csv` contains the following columns:
- `model`: The name of the LLM model.
- `time (seconds)`: The duration of the summarization task.
- `input_tokens`: The number of input tokens used.
- `output_tokens`: The number of output tokens generated.
- `input_price_per_1m`: The price per 1 million input tokens.
- `output_price_per_1m`: The price per 1 million output tokens.
- `total_cost`: The calculated cost of the summarization task.
- `date (today)`: The date the benchmark was run.

The results are sorted by `time (seconds)` in ascending order.

### `time_to_infographic.py`

This script benchmarks the time it takes for each image model to generate an infographic from the same summary.

#### Usage

```bash
uv run --extra all --with pillow scripts/performance/time_to_infographic.py
```

To re-run only some models and keep the other rows, name them:

```bash
uv run --extra all --with pillow scripts/performance/time_to_infographic.py mai-image-2.7
```

#### What it does:
1.  Fetches the transcript for the same video ID (`atmGAHYpf_c`) and summarizes it with `gemini-3.5-flash-lite`.
2.  Generates one infographic per image model (Gemini, Azure Foundry and MAI-Image) at the default settings.
3.  Measures the time taken by `generate_infographic` for each model. If a model fails or returns no image, the time is set to `999`.
4.  Writes `docs/assets/time_to_infographic.csv` and `.md`, and a 1600-pixel-wide WebP preview of each image to `docs/assets/infographics/`.

#### Output
The output CSV has the columns `model`, `time (seconds)`, `total_cost`, `size` (width x height in pixels), `input_tokens`, `output_tokens` and `date (today)`, sorted by `time (seconds)`.

### `asr_wer.py`

This script benchmarks speech-to-text (ASR) models for Word Error Rate (WER), speed (RTFx), and cost on the [`distil-whisper/tedlium-long-form`](https://huggingface.co/datasets/distil-whisper/tedlium-long-form) test split (11 full TED talks, ~2.47 hours).

#### Usage

```bash
uv run --extra all --with jiwer --with whisper-normalizer scripts/performance/asr_wer.py
```

To re-run or add specific models and upsert into `docs/assets/asr_wer.csv`:

```bash
uv run --extra all --with jiwer --with whisper-normalizer scripts/performance/asr_wer.py --models cohere-transcribe-2.0
```

#### Output
Writes `docs/assets/asr_wer.csv` and `docs/assets/asr_wer.md` with columns `model`, `wer`, `time (seconds)`, `rtfx`, `total_cost`, `audio_seconds`, `clips`, and `date (today)`, sorted by `wer` ascending.

### `tables.py`

Both scripts use `tables.py` to write the CSV results as the readable Markdown tables shown on the Performance page (formatted times, costs, token counts and image sizes). To rebuild the tables from the CSVs without re-running the benchmarks:

```bash
uv run scripts/performance/tables.py
```
