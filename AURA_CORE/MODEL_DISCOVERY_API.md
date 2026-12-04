# AURA model discovery API

The Python core exposes a single read-only model discovery contract for Windows and Android.

## GET /v1/models/available

Returns JSON with schema `aura-model-discovery-v1`:

- `catalog`: curated metadata candidates from `aura_ai.catalog`. These are not bundled weights and `status` must not be interpreted as proof that a model is installed or runnable.
- `local_gguf`: locally discovered GGUF files under `AURA_MODEL_DIRS` and the default AURA model directory. Includes validation errors, file sizes, and whether the optional llama-cpp-python runtime is present.
- `engine`: current provider/backend status from the shared AURA engine.

Existing focused endpoints remain available: `GET /v1/models`, `GET /v1/models/local`, and `GET /v1/engine/status`.

## Client behavior

Both desktop and Android clients should consume this same endpoint rather than maintaining independent model inventories. Render catalog candidates separately from installed local models. Never show a candidate as ready until a runtime confirms it can load the exact file. Keep model license and weight availability as separate metadata, and verify the upstream model card and artifact license before redistribution.

The endpoint is read-only: it does not silently download large model files. Model downloads should require explicit user action, a pinned source revision, integrity verification, and enough available storage.
