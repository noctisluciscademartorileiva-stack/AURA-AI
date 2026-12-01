"""Transparent registry of model candidates; metadata only, no weights bundled."""
import json
from pathlib import Path

CATALOG = [
    {
        "id": "qwen2.5-1.5b-instruct",
        "name": "Qwen2.5 1.5B Instruct",
        "kind": "chat",
        "license": "Apache-2.0",
        "weights": "Open weights available; verify exact repository revision",
        "url": "https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct",
        "gguf_url": "https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF",
        "runtime": ["Ollama", "llama.cpp", "Transformers"],
        "status": "candidate_not_bundled",
        "notes": "Small chat candidate; quantization and device memory affect performance."
    },
    {
        "id": "flux.1-schnell",
        "name": "FLUX.1 schnell",
        "kind": "image",
        "license": "Apache-2.0 (verify current model card and artifacts)",
        "weights": "Available from upstream",
        "url": "https://huggingface.co/black-forest-labs/FLUX.1-schnell",
        "runtime": ["Diffusers"],
        "status": "catalog_only",
        "notes": "Large image model; requires capable desktop hardware."
    },
    {
        "id": "cogvideox-2b",
        "name": "CogVideoX-2B",
        "kind": "video",
        "license": "Verify exact model card and revision before use",
        "weights": "Available from upstream",
        "url": "https://huggingface.co/zai-org/CogVideoX-2b",
        "runtime": ["Diffusers"],
        "status": "catalog_only",
        "notes": "Substantial storage and GPU memory requirements."
    }
]

def list_models():
    return json.loads(json.dumps(CATALOG))
