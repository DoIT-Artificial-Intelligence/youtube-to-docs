# Performance

## Speech-to-text (ASR)

Word Error Rate (WER), speed, and cost across the speech-to-text models supported by `-t`. The test uses the [`distil-whisper/tedlium-long-form`](https://huggingface.co/datasets/distil-whisper/tedlium-long-form) test split on Hugging Face: 11 full TED talks totaling 2.47 hours (8,905 seconds) of audio.

- **WER** is corpus-level Word Error Rate across all 11 talks using Open ASR Leaderboard normalization (`whisper-normalizer` + `jiwer`). Lower is better.
- **Time** is total wall-clock time across all 11 talks (including local FLAC conversion and API upload/polling). *failed* means the call failed or the provider wasn't configured (e.g. expired AWS SSO token).
- **Speed (RTFx)** is total audio duration divided by wall-clock time. Higher is faster.
- **Cost** is in USD, from the token/minute counts and the prices on the [Pricing](pricing.md) page. Self-hosted models show `$0.000` (hourly GPU VM cost rather than per-minute API pricing): `cohere-transcribe-2.0` was measured via vLLM on 1× NVIDIA A100 40 GB (GCP `a2-highgpu-1g`) and `nvidia-nemotron-3.5-transcribe` on 1× NVIDIA RTX PRO 6000 Blackwell 96 GB (GCP `g4-standard-48`). `nvidia-parakeet-tdt-0.6b-v2` is hosted free on `build.nvidia.com`.

To re-run it, see [`scripts/performance`](https://github.com/DoIT-Artificial-Intelligence/youtube-to-docs/tree/main/scripts/performance).

<div class="ytd-perf" markdown>

--8<-- "docs/assets/asr_wer.md"

</div>

## Summaries

How long each model takes to summarize the same transcript, and what it costs. The test uses the YouTube transcript of [atmGAHYpf_c](https://www.youtube.com/watch?v=atmGAHYpf_c), about 38,000 input tokens. Claude models count tokens differently, so they report more input tokens for the same text.

- **Time** is the wall-clock time for one `generate_summary` call. *failed* means the call failed or the provider wasn't configured.
- **Cost** is in USD, from the token counts and the prices on the [Pricing](pricing.md) page. Self-hosted `nvidia-nemotron-3.5-*` models were measured via vLLM on 1× NVIDIA RTX PRO 6000 Blackwell (96 GB, GCP `g4-standard-48`) and show `$0.000` (hourly GPU VM cost rather than per-token pricing).

To re-run it, see [`scripts/performance`](https://github.com/DoIT-Artificial-Intelligence/youtube-to-docs/tree/main/scripts/performance).

<div class="ytd-perf" markdown>

--8<-- "docs/assets/time_to_summarize.md"

</div>

## Infographics

How long each image model takes to draw an infographic from the same summary, and what it costs. The summary is of the same video, written by `gemini-3.5-flash-lite` (the default `-m` model). Each model runs at its default: 16:9 landscape at the highest resolution it supports, with high thinking for Gemini.

- **Time** is the wall-clock time for one `generate_infographic` call. *failed* means the call failed or the provider wasn't configured.
- **Cost** is in USD, from the token counts and the prices on the [Pricing](pricing.md) page.
- **Size** is the width and height of the image in pixels. `gemini-3.1-flash-lite-image` only supports 1K.

<div class="ytd-perf" markdown>

--8<-- "docs/assets/time_to_infographic.md"

</div>

`foundry-gpt-image-2.5-sunburst` is the default for `-i`. `gemini-3-pro-image` was the only model with no text errors on both videos we compared (this one and a 3h49m hearing). Image models can still misspell words, so check the text before you publish an infographic. Select an image to open the preview at full width.

<div class="ytd-gallery" markdown>

<figure markdown>
<a href="../assets/infographics/gemini-3-pro-image.webp"><img src="../assets/infographics/gemini-3-pro-image.webp" alt="Infographic titled MJM Committee Session Summary: AI in Maryland State Government (10/1/2025 #1), naming co-chairs Senator Katie Fry Hester and Delegate Ann Kaiser. Panels cover the federal overview from NCSL, a Maryland DoIT update (responsible AI policy, 1 in 4 employees using enterprise AI, 100+ agency use cases), state agency chatbots, national best practices from Denver, Oregon and Google Public Sector, and committee Q&A themes on data, bias and cost savings." loading="lazy" /></a>
<figcaption><code>gemini-3-pro-image</code>: Clear 16:9 layout with no text errors found.</figcaption>
</figure>

<figure markdown>
<a href="../assets/infographics/gemini-nano-banana-3.webp"><img src="../assets/infographics/gemini-nano-banana-3.webp" alt="Infographic titled Joint Committee on Cybersecurity, IT, and Biotechnology: Maryland AI Governance and Implementation Summary (MJM Committee Session, October 1, 2025, Co-Chairs Senator Katie Fry Hester and Delegate Ann Kaiser). Four panels cover the Federal AI Landscape (NCSL), Maryland's AI Roadmap and SB 818 (4-tier risk matrix, ~100 agency AI use cases, 1 in 4 state workforce using Gemini, 1.6M+ Maryland Benefits chatbot users, +300% Community of Practice growth to ~700 members), Maryland Agency Spotlight (DBM, MHBE 1.3M+ queries, DSCI), and Out-of-State Best Practices and Tech (Denver Sunny 311 Bot with 72 languages, 40% of 311 volume and ~90% satisfaction; Oregon Eligibot; Google Public Sector)." loading="lazy" /></a>
<figcaption><code>gemini-nano-banana-3</code>: Crisp 4-column layout at 5440 × 3060 with no garbled text or spelling errors found.</figcaption>
</figure>

<figure markdown>
<a href="../assets/infographics/gemini-nano-banana-2.1.webp"><img src="../assets/infographics/gemini-nano-banana-2.1.webp" alt="Infographic titled MJM Committee Session, 10/1/2025 #1: Artificial Intelligence (AI) in Maryland State Government, on a dark teal background. Large figures read 1 in 4 state employees using enterprise AI, 100+ agency use cases and 700+ community of practice members, alongside panels on the federal AI action plan, Maryland agencies, national best practices and committee Q&A." loading="lazy" /></a>
<figcaption><code>gemini-nano-banana-2.1</code>: Bold, large headline numbers that stay readable as a thumbnail.</figcaption>
</figure>

<figure markdown>
<a href="../assets/infographics/gemini-3.1-flash-lite-image.webp"><img src="../assets/infographics/gemini-3.1-flash-lite-image.webp" alt="Infographic titled MJM Committee Session Summary, styled as a dark blue dashboard, covering the federal overview, Maryland DoIT progress, state agency implementations, national best practices and committee Q&A. Some labels are garbled and the risk classification panel is repeated." loading="lazy" /></a>
<figcaption><code>gemini-3.1-flash-lite-image</code>: Fastest and cheapest, but 1K only, with some garbled and repeated text.</figcaption>
</figure>

<figure markdown>
<a href="../assets/infographics/foundry-gpt-image-2.5-flare.webp"><img src="../assets/infographics/foundry-gpt-image-2.5-flare.webp" alt="Infographic titled MJM Committee Session, 10/1/2025 #1, Joint Committee on Cybersecurity, IT, and Biotechnology. Four numbered columns list key takeaways from the federal overview, the Maryland DoIT update, state agency implementations and national best practices, naming each speaker, with committee Q&A highlights and a Big Picture panel along the bottom." loading="lazy" /></a>
<figcaption><code>foundry-gpt-image-2.5-flare</code>: The most detail, including speakers and their roles, in a dense layout.</figcaption>
</figure>

<figure markdown>
<a href="../assets/infographics/foundry-gpt-image-2.5-sunburst.webp"><img src="../assets/infographics/foundry-gpt-image-2.5-sunburst.webp" alt="Infographic titled MJM Committee Session, 10/1/2025 #1, with a Maryland flag and State House banner. Colored columns cover the federal overview, Maryland DoIT update, state agency implementations and other states' examples, with call-out figures such as 40% of 311 interactions, 90% customer satisfaction and 26 FTE saved per month, and a closing panel reading Smarter tools. Stronger services. A brighter Maryland." loading="lazy" /></a>
<figcaption><code>foundry-gpt-image-2.5-sunburst</code>: Default for <code>-i</code>. The most polished, poster-like design, but with several misspellings.</figcaption>
</figure>

<figure markdown>
<a href="../assets/infographics/mai-image-2.7.webp"><img src="../assets/infographics/mai-image-2.7.webp" alt="Infographic titled MJM Committee Session, 10/1/2025 #1: AI in Maryland Government: Better Service, Stronger Guardrails, Smarter Future. Panels cover the meeting overview, Maryland's AI strategy with 25% of employees using AI, upskilling, the federal perspective from NCSL, agency deep dives (DBM, MHBE, DSCI), national best practices from Denver and Oregon, Google Public Sector, results such as 1.3M+ MHBE queries and 125,000+ Medicaid documents verified, committee Q&amp;A themes and a statewide 311 vision." loading="lazy" /></a>
<figcaption><code>mai-image-2.7</code>: The most panels and figures, and fast and cheap, but some small text is garbled.</figcaption>
</figure>

</div>
