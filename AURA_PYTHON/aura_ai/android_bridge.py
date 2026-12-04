"""Android bridge: runs the shared AURA Python API inside the app process."""
import os
import threading
from http.server import ThreadingHTTPServer
from .server import Handler
from .settings import set_config_dir, save_provider_config, load_provider_config

_server = None
_lock = threading.Lock()


def configure(endpoint="", model="local-model", api_key="", mode=None):
    endpoint = str(endpoint or "").strip().rstrip("/")
    model = str(model or "local-model").strip()
    if not endpoint.startswith(("http://", "https://")):
        raise ValueError("El endpoint debe comenzar con http:// o https://")
    selected_mode = str(mode or ("ollama" if ":11434" in endpoint else "openai")).lower()
    if selected_mode not in ("ollama", "openai"):
        raise ValueError("Modo de proveedor no compatible.")
    base_url = endpoint if selected_mode == "ollama" or endpoint.endswith("/v1") else endpoint + "/v1"
    # Persist only the non-secret endpoint/model settings. Never store API keys.
    save_provider_config(selected_mode, base_url, model)
    for key in ("AURA_OLLAMA_URL", "AURA_OLLAMA_MODEL", "AURA_OPENAI_BASE_URL",
                "AURA_OPENAI_MODEL", "AURA_OPENAI_API_KEY"):
        os.environ.pop(key, None)
    if selected_mode == "ollama":
        os.environ["AURA_OLLAMA_URL"] = base_url
        os.environ["AURA_OLLAMA_MODEL"] = model
    else:
        os.environ["AURA_OPENAI_BASE_URL"] = base_url
        os.environ["AURA_OPENAI_MODEL"] = model
        if api_key:
            os.environ["AURA_OPENAI_API_KEY"] = str(api_key)
    return {"configured": True, "mode": selected_mode, "model": model,
            "api_key_persisted": False}


def start(endpoint=None, model="local-model", config_dir=""):
    """Start the local API without overwriting a previously saved provider.

    Pass endpoint explicitly to replace the saved provider configuration.
    """
    global _server
    with _lock:
        if config_dir:
            set_config_dir(config_dir)
            load_provider_config(force=True)
        if endpoint:
            configure(endpoint, model)
        if _server is None:
            _server = ThreadingHTTPServer(("127.0.0.1", 8765), Handler)
            threading.Thread(target=_server.serve_forever, name="AURA-Python-Core", daemon=True).start()
    return {"status": "ok", "port": 8765}
