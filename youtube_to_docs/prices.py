# Taken from https://www.llm-prices.com/
# Moving to here until PRs are review e.g. https://github.com/simonw/llm-prices/pull/48
PRICES = {
    "updated_at": "2026-10-19",
    "prices": [
        {
            "id": "amazon-nova-micro",
            "vendor": "amazon",
            "name": "Amazon Nova Micro",
            "input": 0.035,
            "output": 0.14,
            "input_cached": None,
        },
        {
            "id": "amazon-nova-2-omni-preview",
            "vendor": "amazon",
            "name": "Amazon Nova 2 Omni (Preview)",
            "input": 0.3,
            "output": 2.5,
            "input_cached": None,
        },
        {
            "id": "amazon-nova-2-pro-preview",
            "vendor": "amazon",
            "name": "Amazon Nova 2 Pro (Preview)",
            "input": 1.25,
            "output": 10.0,
            "input_cached": None,
        },
        {
            "id": "amazon-nova-2-lite",
            "vendor": "amazon",
            "name": "Amazon Nova 2 Lite",
            "input": 0.3,
            "output": 2.5,
            "input_cached": None,
        },
        {
            "id": "claude-haiku-5.5",
            "vendor": "anthropic",
            "name": "Claude Haiku 5.5",
            # Prompts <=100k tokens. Prompts >100k are billed at 0.5 / 2.5.
            "note": "Prompts over 100k tokens are billed at $0.50 / $2.50.",
            "input": 0.1,
            "output": 0.5,
            "input_cached": 0.01,
        },
        {
            "id": "claude-sonnet-5.5",
            "vendor": "anthropic",
            "name": "Claude Sonnet 5.5",
            "input": 2,
            "output": 10,
            "input_cached": 0.2,
        },
        {
            "id": "claude-opus-5.5",
            "vendor": "anthropic",
            "name": "Claude Opus 5.5",
            "input": 4,
            "output": 20,
            "input_cached": 0.2,
        },
        {
            "id": "claude-fable-5.2",
            "vendor": "anthropic",
            "name": "Claude Fable 5.2",
            "input": 8.0,
            "output": 40.0,
            "input_cached": 0.2,
        },
        {
            "id": "gemini-4-carbon",
            "vendor": "google",
            "name": "Gemini 4 Carbon",
            "input": 2,
            "output": 10,
            "input_cached": 0.1,
        },
        {
            "id": "gemini-4-hydrogen",
            "vendor": "google",
            "name": "Gemini 4 Hydrogen",
            "input": 1.5,
            "output": 7.5,
            "input_cached": 0.075,
        },
        {
            "id": "gemini-3.5-flash-lite",
            "vendor": "google",
            "name": "Gemini 3.5 Flash-Lite",
            "input": 0.3,
            "output": 2.5,
            "input_cached": 0.03,
        },
        {
            "id": "gemini-transcribe-1",
            "vendor": "google",
            "name": "Gemini Transcribe 1 (STT)",
            "input": 1.25,
            "output": 7.5,
            "input_cached": None,
        },
        {
            "id": "gemini-3.5-transcribe",
            "vendor": "google",
            "name": "Gemini 3.5 Transcribe (STT)",
            "input": 2.0,
            "output": 12.0,
            "input_cached": None,
        },
        {
            "id": "gemini-3.8-flash-tts",
            "vendor": "google",
            "name": "Gemini 3.8 Flash TTS",
            # Standard price from 2027-01-01 (0.5 / 9 until 2026-12-31).
            "note": "Standard price from 2027-01-01 ($0.50 / $9 until 2026-12-31).",
            "input": 1.0,
            "output": 18.0,
            "input_cached": None,
        },
        {
            "id": "gemini-3.8-flash-lite-tts",
            "vendor": "google",
            "name": "Gemini 3.8 Flash-Lite TTS",
            # Standard price from 2027-01-01 (0.5 / 6 until 2026-12-31).
            "note": "Standard price from 2027-01-01 ($0.50 / $6 until 2026-12-31).",
            "input": 1.0,
            "output": 12.0,
            "input_cached": None,
        },
        {
            "id": "gpt-6.2-astra",
            "vendor": "openai",
            "name": "GPT-6.2 Astra",
            # Prompts <=272k tokens. Prompts >272k are billed at 16 / 60.
            "note": "Prompts over 272k tokens are billed at $16 / $60.",
            "input": 8.0,
            "output": 40.0,
            "input_cached": 0.4,
        },
        {
            "id": "gpt-6.2-sol",
            "vendor": "openai",
            "name": "GPT-6.2 Sol",
            # Prompts <=272k tokens. Prompts >272k are billed at 4 / 15.
            "note": "Prompts over 272k tokens are billed at $4 / $15.",
            "input": 2.0,
            "output": 10.0,
            "input_cached": 0.1,
        },
        {
            "id": "gpt-6.1-terra",
            "vendor": "openai",
            "name": "GPT-6.1 Terra",
            # Prompts <=272k tokens. Prompts >272k are billed at 2 / 7.5.
            "note": "Prompts over 272k tokens are billed at $2 / $7.50.",
            "input": 1.0,
            "output": 5.0,
            "input_cached": 0.05,
        },
        {
            "id": "gpt-6-luna",
            "vendor": "openai",
            "name": "GPT-6 Luna",
            # Prompts <=272k tokens. Prompts >272k are billed at 0.2 / 0.75.
            "note": "Prompts over 272k tokens are billed at $0.20 / $0.75.",
            "input": 0.1,
            "output": 0.5,
            "input_cached": 0.01,
        },
        {
            "id": "gpt-image-2.5-sunburst",
            "vendor": "openai",
            "name": "GPT Image 2.5 Sunburst (image gen)",
            # Azure Foundry Global prices: text input and image output.
            "input": 5.0,
            "output": 30.0,
            "input_cached": 1.25,
        },
        {
            "id": "gpt-image-2.5-flare",
            "vendor": "openai",
            "name": "GPT Image 2.5 Flare (image gen)",
            # Azure Foundry Global prices: text input and image output.
            "input": 5.0,
            "output": 30.0,
            "input_cached": 1.25,
        },
        {
            "id": "mai-image-2.7",
            "vendor": "microsoft",
            "name": "Microsoft MAI-Image-2.7 (image gen)",
            # Not on the Azure pricing page yet (Nov 2026): MAI-Image-2's
            # Global prices, text input and image output.
            "input": 5.0,
            "output": 33.0,
            "input_cached": None,
        },
        {
            "id": "gemini-3-pro-image",
            "vendor": "google",
            "name": "Gemini 3 Pro Image (Nano Banana Pro)",
            "input": 2.0,
            "output": 120.0,
            "input_cached": None,
        },
        {
            "id": "gemini-nano-banana-3",
            "vendor": "google",
            "name": "Gemini Nano Banana 3",
            "input": 1.5,
            "output": 30.0,
            "input_cached": None,
        },
        {
            "id": "gemini-nano-banana-2.1",
            "vendor": "google",
            "name": "Gemini Nano Banana 2.1",
            "input": 1.5,
            "output": 30.0,
            "input_cached": None,
        },
        {
            "id": "gemini-3.1-flash-lite-image",
            "vendor": "google",
            "name": "Gemini 3.1 Flash-Lite Image (Nano Banana 2 Lite)",
            "input": 0.25,
            "output": 30.0,
            "input_cached": None,
        },
        {
            "id": "aws-polly",
            "vendor": "amazon",
            "name": "AWS Polly*",
            # $16.00 per 1 million characters.
            # 1M tokens ≈ 4M characters => $64.00
            # Splitting cost 50/50 between input and output tokens for comparison.
            "input": 32.0,
            "output": 32.0,
            "input_cached": None,
        },
        {
            "id": "aws-transcribe",
            "vendor": "amazon",
            "name": "AWS Transcribe*",
            # $0.024 per minute => $1.44 per hour.
            # 1M tokens ≈ 5000 minutes => $120.00
            # Splitting cost 50/50 between input and output tokens for comparison.
            "input": 60.0,
            "output": 60.0,
            "input_cached": None,
        },
        {
            "id": "mai-transcribe-2.5",
            "vendor": "microsoft",
            "name": "Microsoft MAI-Transcribe-2.5 (STT)*",
            # $0.10 per hour => ~$0.001667 per minute (Azure Speech, Dec 2026).
            # 1M tokens ≈ 5000 minutes => $8.333333
            # Splitting cost 50/50 between input and output tokens for comparison.
            "input": 4.166667,
            "output": 4.166667,
            "input_cached": None,
        },
        {
            "id": "mai-transcribe-2",
            "vendor": "microsoft",
            "name": "Microsoft MAI-Transcribe-2 (STT)*",
            # $0.54 per hour => $0.009 per minute (Azure Speech, Nov 2026).
            # 1M tokens ≈ 5000 minutes => $45.00
            # Splitting cost 50/50 between input and output tokens for comparison.
            "input": 22.5,
            "output": 22.5,
            "input_cached": None,
        },
        {
            "id": "gcp-chirp3-tts",
            "vendor": "google",
            "name": "GCP Chirp 3 (TTS)*",
            # $16.00 per 1 million characters.
            # 1M tokens ≈ 4M characters => $64.00
            # Splitting cost 50/50 between input and output tokens for comparison.
            "input": 32.0,
            "output": 32.0,
            "input_cached": None,
        },
        {
            "id": "aws-translate",
            "vendor": "amazon",
            "name": "AWS Translate*",
            # $15.00 per 1 million characters (standard translation).
            # 1M tokens ≈ 4M characters => $60.00
            # Splitting cost 50/50 between input and output tokens for comparison.
            "input": 30.0,
            "output": 30.0,
            "input_cached": None,
        },
        {
            "id": "gemma-4-26b-a4b-it",
            "vendor": "google",
            "name": "Gemma 4 26B (open source)",
            "input": 0,
            "output": 0,
            "input_cached": None,
        },
        {
            "id": "gemma-4-31b-it",
            "vendor": "google",
            "name": "Gemma 4 31B (open source)",
            "input": 0,
            "output": 0,
            "input_cached": None,
        },
        {
            # NVIDIA API catalog (build.nvidia.com): free, rate limited. Every
            # `nvidia-` model costs 0; this one is listed as the example.
            "id": "nemotron-3-ultra-550b-a55b",
            "vendor": "nvidia",
            "name": "Nemotron 3 Ultra (open source)",
            "input": 0,
            "output": 0,
            "input_cached": None,
        },
        {
            "id": "cohere-transcribe-2.0",
            "vendor": "cohere",
            "name": "Cohere Transcribe 2.0 (STT, open source)",
            "input": 0,
            "output": 0,
            "input_cached": None,
        },
        {
            "id": "gcp-translate",
            "vendor": "google",
            "name": "GCP Cloud Translation*",
            # $20.00 per 1 million characters (Basic/Advanced NMT).
            # 1M tokens ≈ 4M characters => $80.00
            # Splitting cost 50/50 between input and output tokens for comparison.
            "input": 40.0,
            "output": 40.0,
            "input_cached": None,
        },
    ],
    "aliases": {
        "claude-opus": "claude-opus-5.5",
        "claude-opus-latest": "claude-opus-5.5",
        "claude-opus-5-5": "claude-opus-5.5",
        "claude-sonnet-5-5": "claude-sonnet-5.5",
        "claude-haiku-5-5": "claude-haiku-5.5",
        "claude-opus-4.8": "claude-opus-5.5",
        "claude-sonnet-5": "claude-sonnet-5.5",
        "claude-4.5-haiku": "claude-haiku-5.5",
        "claude-haiku-4-5": "claude-haiku-5.5",
        "nova-2-lite": "amazon-nova-2-lite",
        "nova-micro": "amazon-nova-micro",
        "aws-translate": "aws-translate",
        "gcp-translate": "gcp-translate",
        "claude-fable-5-2": "claude-fable-5.2",
        "claude-fable-5-1": "claude-fable-5.2",
        "claude-fable-5.1": "claude-fable-5.2",
        "claude-fable-5": "claude-fable-5.2",
        "anthropic-5-fable": "claude-fable-5.2",
        "anthrophic-5-fable": "claude-fable-5.2",
        "nano-banana-2-lite": "gemini-3.1-flash-lite-image",
        "nano-banana-3": "gemini-nano-banana-3",
        "nano-banana-2.1": "gemini-nano-banana-2.1",
        "gemini-3.1-flash-image": "gemini-nano-banana-2.1",
        "gemini-3.1-flash-lite": "gemini-3.5-flash-lite",
        "gemini-3.5-flash": "gemini-4-hydrogen",
        "gemini-3.6-flash": "gemini-4-hydrogen",
        "gemini-3.8-flash": "gemini-4-hydrogen",
        "gemini-3.1-pro-preview": "gemini-4-carbon",
        "gemini-4-argon": "gemini-4-carbon",
        "gemini-3.1-flash-tts-preview": "gemini-3.8-flash-lite-tts",
        "gpt-5.5": "gpt-6.2-astra",
        "gpt-6-astra": "gpt-6.2-astra",
        "gpt-5.4": "gpt-6.2-sol",
        "gpt-6.1-sol": "gpt-6.2-sol",
        "gpt-5.4-mini": "gpt-6-luna",
    },
}
