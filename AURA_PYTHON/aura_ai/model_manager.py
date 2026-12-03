"""Local GGUF discovery and optional llama-cpp-python inference."""
import importlib.util
import os
import struct
from pathlib import Path

GGUF_MAGIC = b"GGUF"
SUPPORTED_VERSIONS = (2, 3)
HEADER_SIZE = 24
MAX_MODELS = 5000


def _model_roots():
    configured = os.getenv("AURA_MODEL_DIRS", "")
    roots = [Path(item).expanduser() for item in configured.split(os.pathsep) if item.strip()]
    roots.append(Path(os.getenv("AURA_CONFIG_DIR") or (Path.home() / ".aura-ai")) / "models")
    unique, seen = [], set()
    for root in roots:
        try:
            resolved = root.resolve()
        except OSError:
            continue
        if resolved not in seen:
            seen.add(resolved)
            unique.append(resolved)
    return unique


def inspect_gguf(path):
    file_path = Path(path)
    try:
        if not file_path.is_file() or file_path.suffix.lower() != ".gguf":
            raise ValueError("Not a GGUF file.")
        size = file_path.stat().st_size
        if size < HEADER_SIZE:
            raise ValueError("GGUF file is shorter than its minimum header.")
        with file_path.open("rb") as handle:
            header = handle.read(HEADER_SIZE)
    except OSError as exc:
        raise ValueError("GGUF file cannot be read.") from exc
    if header[:4] != GGUF_MAGIC:
        raise ValueError("Invalid GGUF magic bytes.")
    version, tensor_count, metadata_count = struct.unpack("<IQQ", header[4:HEADER_SIZE])
    if version not in SUPPORTED_VERSIONS:
        raise ValueError("Unsupported GGUF header version.")
    if tensor_count > 10_000_000 or metadata_count > 1_000_000:
        raise ValueError("GGUF header contains unreasonable counts.")
    return {"format": "gguf", "version": version, "tensor_count": tensor_count,
            "metadata_count": metadata_count, "size_bytes": size}


def list_local_gguf():
    models, errors = [], []
    for root in _model_roots():
        if not root.is_dir():
            continue
        try:
            for path in root.rglob("*.gguf"):
                if len(models) >= MAX_MODELS:
                    break
                try:
                    details = inspect_gguf(path)
                    resolved = path.resolve()
                    models.append({"id": str(resolved), "name": path.stem,
                                   "path": str(resolved), **details})
                except (OSError, ValueError) as exc:
                    errors.append({"path": str(path), "error": str(exc)})
        except OSError:
            continue
    runtime = importlib.util.find_spec("llama_cpp") is not None
    return {"data": models, "count": len(models), "invalid_files": errors[:100],
            "runtime_available": runtime, "inference_available": runtime}


def _resolve_registered_model(model_path):
    requested = Path(model_path).expanduser().resolve()
    for item in list_local_gguf()["data"]:
        if Path(item["path"]) == requested:
            return requested
    raise ValueError("GGUF model is not in AURA_MODEL_DIRS or the default AURA models directory.")


def _load_llama(model_path):
    path = _resolve_registered_model(model_path)
    try:
        from llama_cpp import Llama
    except ImportError as exc:
        raise RuntimeError("GGUF inference requires the optional llama-cpp-python package.") from exc
    # A small bounded cache avoids repeatedly loading multi-GB model files.
    cache = getattr(_load_llama, "_cache", {})
    key = str(path)
    if key not in cache:
        cache.clear()
        cache[key] = Llama(
            model_path=key,
            n_ctx=max(512, int(os.getenv("AURA_GGUF_CONTEXT", "4096"))),
            n_threads=max(1, int(os.getenv("AURA_GGUF_THREADS", str(os.cpu_count() or 4)))),
            verbose=False,
        )
        _load_llama._cache = cache
    return cache[key]


def gguf_chat(messages, model_path, temperature=0.7, max_tokens=None):
    llama = _load_llama(model_path)
    result = llama.create_chat_completion(
        messages=messages, temperature=float(temperature),
        max_tokens=None if max_tokens is None else int(max_tokens), stream=False,
    )
    return result


def gguf_stream_chat(messages, model_path, temperature=0.7, max_tokens=None):
    llama = _load_llama(model_path)
    stream = llama.create_chat_completion(
        messages=messages, temperature=float(temperature),
        max_tokens=None if max_tokens is None else int(max_tokens), stream=True,
    )
    for chunk in stream:
        fragment = chunk.get("choices", [{}])[0].get("delta", {}).get("content", "")
        if fragment:
            yield fragment
