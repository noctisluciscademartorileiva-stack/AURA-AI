"""Local GGUF model discovery and lightweight header validation.

This module indexes files only. It does not claim that a model can be loaded or
run; inference requires a compatible llama.cpp runtime and sufficient hardware.
"""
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
    unique = []
    seen = set()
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
    """Return safe header metadata, or raise ValueError for an invalid GGUF file."""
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
    return {
        "format": "gguf",
        "version": version,
        "tensor_count": tensor_count,
        "metadata_count": metadata_count,
        "size_bytes": size,
    }


def list_local_gguf():
    """Find valid GGUF files in configured model roots."""
    models = []
    errors = []
    for root in _model_roots():
        if not root.is_dir():
            continue
        try:
            candidates = root.rglob("*.gguf")
            for path in candidates:
                if len(models) >= MAX_MODELS:
                    break
                try:
                    details = inspect_gguf(path)
                    resolved = path.resolve()
                    models.append({
                        "id": str(resolved),
                        "name": path.stem,
                        "path": str(resolved),
                        **details,
                        "runtime": "llama-cpp-python" if importlib.util.find_spec("llama_cpp") else None,
                        "loadable": bool(importlib.util.find_spec("llama_cpp")),
                    })
                except (OSError, ValueError) as exc:
                    errors.append({"path": str(path), "error": str(exc)})
        except OSError:
            continue
    return {"data": models, "count": len(models), "invalid_files": errors[:100],
            "runtime_available": bool(importlib.util.find_spec("llama_cpp"))}
