"""Android bridge: runs the shared AURA Python API inside the app process."""
import os
import threading
from http.server import ThreadingHTTPServer
from .server import Handler
from .settings import set_config_dir

_server = None
_lock = threading.Lock()


def configure(endpoint="", model="local-model", api_key=""):
    endpoint = str(endpoint or "").strip().rstrip("/")
    model = str(model or "local-model").strip()
    if not endpoint.startswith(("http://", "https://")):
        raise ValueError("El endpoint debe comenzar con http:// o https://")
    for key in ("AURA_OLLAMA_URL", "AURA_OLLAMA_MODEL", "AURA_OPENAI_BASE_URL", "AURA_OPENAI_MODEL", "AURA_OPENAI_API_KEY"):
        os.environ.pop(key, None)
    if ":11434" in endpoint:
        os.environ["AURA_OLLAMA_URL"] = endpoint
        os.environ["AURA_OLLAMA_MODEL"] = model
    else:
        os.environ["AURA_OPENAI_BASE_URL"] = endpoint if endpoint.endswith("/v1") else endpoint + "/v1"
        os.environ["AURA_OPENAI_MODEL"] = model
        if api_key:
            os.environ["AURA_OPENAI_API_KEY"] = str(api_key)
    return {"configured": True, "model": model}


def start(endpoint="http://127.0.0.1:8080", model="local-model", config_dir=""):
    global _server
    with _lock:
        if config_dir:
            set_config_dir(config_dir)
        configure(endpoint, model)
        if _server is None:
            _server = ThreadingHTTPServer(("127.0.0.1", 8765), Handler)
            threading.Thread(target=_server.serve_forever, name="AURA-Python-Core", daemon=True).start()
    return {"status": "ok", "port": 8765}
