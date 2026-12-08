# Running Cohere Transcribe 2.0

`-t cohere-transcribe-2.0` uses [Cohere Transcribe 2.0](https://huggingface.co/CohereLabs/cohere-transcribe-2.0-vllm), an open-weight 2B speech-to-text model (Apache 2.0). It runs on your own NVIDIA GPU behind a vLLM server, and `youtube-to-docs` sends the audio to that server's OpenAI-compatible `/v1/audio/transcriptions` endpoint.

It gives word-level timestamps in 14 languages (Arabic, Chinese, Dutch, English, French, German, Greek, Italian, Japanese, Korean, Polish, Portuguese, Spanish, Vietnamese). It does not label speakers.

## What you need

One NVIDIA GPU on Linux or WSL2 with at least 12 GB of memory and compute capability 8.0+ (e.g. RTX 3060/4070, L4, A10G, A100, H100), plus Docker with the [NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html).

`youtube-to-docs` checks the GPU before it starts, unless `COHERE_TRANSCRIBE_URL` points at a server on another machine.

## Set up the server

These steps were tested on a Google Cloud `a2-highgpu-1g` (1x A100 40GB) with the `common-cu129-ubuntu-2404-nvidia-580` Deep Learning VM image and a 100 GB disk.

```bash
# Install Docker and the NVIDIA Container Toolkit (if not already installed).
sudo apt-get update && sudo apt-get install -y docker.io curl gnupg
curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey | \
  sudo gpg --batch --yes --dearmor -o /usr/share/keyrings/nvidia-container-toolkit-keyring.gpg
curl -s -L https://nvidia.github.io/libnvidia-container/stable/deb/nvidia-container-toolkit.list | \
  sed 's#deb https://#deb [signed-by=/usr/share/keyrings/nvidia-container-toolkit-keyring.gpg] https://#g' | \
  sudo tee /etc/apt/sources.list.d/nvidia-container-toolkit.list > /dev/null
sudo apt-get update && sudo apt-get install -y nvidia-container-toolkit
sudo nvidia-ctk runtime configure --runtime=docker
sudo systemctl restart docker
```

Start the server (downloads the `vllm/vllm-openai:cohere-asr-v2` image and ~4 GB of weights on first start):

```bash
nohup ./serve.sh > ~/cohere-serve.log 2>&1 &
curl -s localhost:8000/v1/models   # Answers once it's ready.
```

If you are already running another vLLM server on port `8000`, set `PORT=8001` when launching `serve.sh` and export `COHERE_TRANSCRIBE_URL=http://127.0.0.1:8001/v1`.

## Transcribe

On the same machine:

```bash
uvx --with "youtube-to-docs[all]" youtube-to-docs B0x2I_doX9o -t cohere-transcribe-2.0
```

From another machine, point `COHERE_TRANSCRIBE_URL` at the server, for example through an SSH tunnel:

```bash
gcloud compute ssh my-gpu-vm -- -N -L 8000:127.0.0.1:8000 &
export COHERE_TRANSCRIBE_URL=http://127.0.0.1:8000/v1
```

The server has no authentication, so don't expose port 8000 to the internet.

Recordings over 60 minutes are sent in 60-minute chunks.
