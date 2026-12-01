"""Shared paths and validation for AURA's modular learning system."""
import json, os, re
from pathlib import Path

def data_root():
    root = Path(os.getenv("AURA_LEARNING_HOME", Path.home() / ".aura" / "learning")).expanduser()
    root.mkdir(parents=True, exist_ok=True)
    return root.resolve()

def safe_name(value):
    raw = str(value or "").strip()
    if (not raw or len(raw) > 80 or raw in (".", "..")
            or "/" in raw or "\\\\" in raw or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*", raw)):
        raise ValueError("Invalid name (1-80 safe characters required; path separators are forbidden).")
    return raw

def write_json(path, value):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)

def read_json(path, default):
    path = Path(path)
    if not path.exists(): return default
    return json.loads(path.read_text(encoding="utf-8"))
