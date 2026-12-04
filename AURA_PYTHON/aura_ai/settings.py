"""Conversational, persistent resource-limit settings for AURA."""
import json
import os
import re
from pathlib import Path

LIMIT_KEYS = (
    "AURA_MAX_SEARCH_PAGES",
    "AURA_MAX_RESULTS_PER_PAGE",
    "AURA_MAX_RESPONSE_BYTES",
    "AURA_MAX_HTTP_BODY_BYTES",
    "AURA_MAX_TOKENS",
    "AURA_MAX_QUERY_CHARS",
)

def _config_path():
    root = Path(os.getenv("AURA_CONFIG_DIR") or (Path.home() / ".aura-ai"))
    root.mkdir(parents=True, exist_ok=True)
    return root / "limits.json"

def set_config_dir(path):
    os.environ['AURA_CONFIG_DIR'] = str(path)
    load_limits()

def load_limits():
    try:
        data = json.loads(_config_path().read_text(encoding="utf-8"))
        if isinstance(data, dict):
            for key in LIMIT_KEYS:
                value = data.get(key)
                if isinstance(value, int) and value > 0:
                    os.environ[key] = str(value)
                else:
                    os.environ.pop(key, None)
    except (OSError, ValueError, TypeError):
        pass

def current_limits():
    result = {}
    for key in LIMIT_KEYS:
        try:
            result[key] = max(0, int(os.getenv(key, "0")))
        except ValueError:
            result[key] = 0
    return result

def save_limits(values):
    clean = {}
    for key in LIMIT_KEYS:
        try:
            value = max(0, int(values.get(key, 0)))
        except (TypeError, ValueError):
            value = 0
        clean[key] = value
        if value:
            os.environ[key] = str(value)
        else:
            os.environ.pop(key, None)
    path = _config_path()
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(clean, indent=2), encoding="utf-8")
    temporary.replace(path)
    return clean

def _number_before(text, pattern):
    match = re.search(r"(\d[\d.,]*)\s*" + pattern, text)
    if not match:
        return None
    return int(re.sub(r"[.,]", "", match.group(1)))

def apply_chat_command(command):
    """Apply only explicit resource-setting intents. Return None for ordinary chat."""
    q = str(command or "").strip().lower()
    if not q:
        return None
    current = current_limits()
    changes = []
    if re.search(r"\b(modo de búsqueda ilimitado|modo de busqueda ilimitado|búsqueda ilimitada|busqueda ilimitada|busca sin límites|busca sin limites|búsqueda sin límites|busqueda sin limites)\b", q):
        values = dict(current)
        for key in ("AURA_MAX_SEARCH_PAGES", "AURA_MAX_RESULTS_PER_PAGE",
                    "AURA_MAX_RESPONSE_BYTES", "AURA_MAX_QUERY_CHARS"):
            values[key] = 0
        save_limits(values)
        return ("Activé el Modo de búsqueda ilimitado de AURA: sin topes propios para páginas, "
                "resultados por página, tamaño de respuesta ni longitud de consulta. "
                "Se mantienen los límites del buscador externo, la red y el dispositivo.")
    if re.search(r"\b(desactiva|apaga|salir del) modo de búsqueda ilimitado\b", q):
        values = dict(current)
        values.update({"AURA_MAX_SEARCH_PAGES": 3, "AURA_MAX_RESULTS_PER_PAGE": 20,
                       "AURA_MAX_RESPONSE_BYTES": 4 * 1024 * 1024,
                       "AURA_MAX_QUERY_CHARS": 10000})
        save_limits(values)
        return "Desactivé el Modo de búsqueda ilimitado y restauré límites moderados de búsqueda."
    if re.search(r"\b(ahorro|ahorrar|ahorra|bajo consumo|poca memoria|memoria limitada)\b", q):
        values = {
            "AURA_MAX_SEARCH_PAGES": 3,
            "AURA_MAX_RESULTS_PER_PAGE": 20,
            "AURA_MAX_RESPONSE_BYTES": 4 * 1024 * 1024,
            "AURA_MAX_HTTP_BODY_BYTES": 4 * 1024 * 1024,
            "AURA_MAX_TOKENS": 2048,
            "AURA_MAX_QUERY_CHARS": 10000,
        }
        save_limits(values)
        return ("Activé el modo ahorro de recursos. Límites locales: 3 páginas, 20 resultados por página, "
                "2.048 tokens por respuesta, y 4 MB para cada cuerpo/respuesta HTTP. "
                "Puedes cambiarlos cuando quieras escribiéndome.")
    if re.search(r"\b(restaura|restablece|vuelve a|configuración)\b", q) and re.search(r"\b(predeterminad|por defecto|original|inicial)\b", q):
        save_limits({})
        return "Restablecí los límites propios de AURA a sin tope. Siguen aplicándose los límites reales del buscador, el modelo y el dispositivo."
    if re.search(r"\b(sin límites|sin limites|quita los límites|quita los limites|elimina los límites|elimina los limites|sin tope|ilimitad[oa]s?)\b", q):
        save_limits({})
        return "Quité los topes configurables propios de AURA. Los servicios externos y el hardware todavía pueden imponer límites."
    mappings = [
        (r"(?:páginas|paginas)", "AURA_MAX_SEARCH_PAGES"),
        (r"(?:resultados)(?: por página| por pagina| en cada página| en cada pagina)?", "AURA_MAX_RESULTS_PER_PAGE"),
        (r"(?:tokens|fichas)", "AURA_MAX_TOKENS"),
    ]
    values = dict(current)
    for pattern, key in mappings:
        if re.search(pattern, q):
            number = _number_before(q, pattern)
            if number is not None:
                values[key] = number
                label = {"AURA_MAX_SEARCH_PAGES":"páginas de búsqueda", "AURA_MAX_RESULTS_PER_PAGE":"resultados por página", "AURA_MAX_TOKENS":"tokens máximos por respuesta"}[key]
                changes.append(f"{label}: {number:,}".replace(",", "."))
    if changes:
        save_limits(values)
        return "Configuración actualizada y guardada: " + "; ".join(changes) + ". Si el buscador o modelo no admite esa cantidad, te informaré del límite externo."
    if re.search(r"\b(límites|limites|configuración actual|configuracion actual|cuánto puedo|cuanto puedo)\b", q):
        return ("Tus límites actuales (0 significa sin tope propio de AURA): " +
                ", ".join(f"{k.replace('AURA_MAX_', '').lower()}={v}" for k, v in current.items()))
    return None

def _provider_config_path():
    root = Path(os.getenv("AURA_CONFIG_DIR") or (Path.home() / ".aura-ai"))
    root.mkdir(parents=True, exist_ok=True)
    return root / "provider.json"


def save_provider_config(mode, base_url, model):
    """Persist non-secret provider settings. API keys are deliberately never written."""
    mode = str(mode or "").lower().strip()
    base_url = str(base_url or "").strip().rstrip("/")
    model = str(model or "").strip()
    if mode not in ("ollama", "openai"):
        raise ValueError("Unsupported provider mode.")
    if not base_url.startswith(("http://", "https://")):
        raise ValueError("Provider URL must use HTTP or HTTPS.")
    if not model or len(model) > 256:
        raise ValueError("A valid model name is required.")
    data = {"mode": mode, "base_url": base_url, "model": model}
    path = _provider_config_path()
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, indent=2), encoding="utf-8")
    try:
        temporary.chmod(0o600)
    except OSError:
        pass
    temporary.replace(path)
    return {"mode": mode, "base_url": base_url, "model": model,
            "api_key_persisted": False}


def load_provider_config(force=False):
    """Restore saved non-secret settings unless provider environment variables override them.

    force=True is intended for an app selecting its private config directory at startup.
    """
    provider_keys = ("AURA_OLLAMA_URL", "AURA_OLLAMA_MODEL",
                     "AURA_OPENAI_BASE_URL", "AURA_OPENAI_MODEL")
    if not force and any(os.getenv(key) for key in provider_keys):
        return False
    if force:
        for key in provider_keys:
            os.environ.pop(key, None)
    try:
        data = json.loads(_provider_config_path().read_text(encoding="utf-8"))
        mode = data.get("mode")
        base_url = str(data.get("base_url", "")).strip().rstrip("/")
        model = str(data.get("model", "")).strip()
        if mode not in ("ollama", "openai") or not base_url.startswith(("http://", "https://")) or not model or len(model) > 256:
            return False
        if mode == "ollama":
            os.environ["AURA_OLLAMA_URL"] = base_url
            os.environ["AURA_OLLAMA_MODEL"] = model
        else:
            os.environ["AURA_OPENAI_BASE_URL"] = base_url
            os.environ["AURA_OPENAI_MODEL"] = model
        return True
    except (OSError, ValueError, TypeError, AttributeError):
        return False


load_limits()
load_provider_config()
