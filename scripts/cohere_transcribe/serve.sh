#!/usr/bin/env bash
# Serves Cohere Transcribe 2.0 for `-t cohere-transcribe-2.0`.
# Uses Cohere's official vLLM Docker image. See README.md for setup.
set -euo pipefail

IMAGE=${IMAGE:-vllm/vllm-openai:cohere-asr-v2}
MODEL=${MODEL:-CohereLabs/cohere-transcribe-2.0-vllm}
PORT=${PORT:-8000}
CONTAINER_NAME=${CONTAINER_NAME:-cohere-asr}

exec docker run --rm --name "$CONTAINER_NAME" --gpus all --ipc host \
  -p "127.0.0.1:${PORT}:8000" \
  -v "${HOME}/.cache/huggingface:/root/.cache/huggingface" \
  -e VLLM_USE_V2_MODEL_RUNNER=1 \
  -e VLLM_MAX_AUDIO_PREPROCESS_WORKERS=3 \
  -e VLLM_MAX_AUDIO_DECODE_DURATION_S=4000 \
  -e VLLM_MAX_AUDIO_CLIP_FILESIZE_MB=700 \
  -e VLLM_MAX_AUDIO_DECODE_BYTES=536870912 \
  "$IMAGE" "$MODEL" \
  --served-model-name "$MODEL" \
  --trust-remote-code \
  --max-num-seqs 1024 \
  --max-num-batched-tokens 16384 \
  --gpu-memory-utilization 0.9 \
  --kernel-config '{"ir_op_priority":{"rms_norm":["vllm_c","native"],"fused_add_rms_norm":["vllm_c","native"]}}' \
  --compilation-config '{"custom_ops":["none","+rotary_embedding","+silu_and_mul"],"max_cudagraph_capture_size":1024,"decode_cudagraph_capture_request_sizes":[1,2,4,8,16,24,32,48,64,96,128,192,256,384,512,768,1024]}'
