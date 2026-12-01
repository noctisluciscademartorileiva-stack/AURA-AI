"""Local HTTP API for AURA AI."""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from .catalog import list_models
from .providers import chat, ProviderError
from .search import search

class Handler(BaseHTTPRequestHandler):
    server_version = "AURA-AI-Core/0.1"
    def _json(self, status, payload):
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)
    def _body(self):
        length = int(self.headers.get("Content-Length", "0"))
        if length < 0 or length > 1_000_000:
            raise ValueError("Request body too large.")
        return json.loads(self.rfile.read(length).decode("utf-8"))
    def do_GET(self):
        if self.path == "/health":
            return self._json(200, {"app": "AURA AI Python Core", "status": "ok", "version": "0.1.0"})
        if self.path == "/v1/models":
            return self._json(200, {"data": list_models()})
        return self._json(404, {"error": "Not found"})
    def do_POST(self):
        try:
            data = self._body()
            if self.path == "/v1/search":
                return self._json(200, search(data.get("query", ""), data.get("pages", 1), data.get("per_page", 20)))
            if self.path == "/v1/chat/completions":
                messages = data.get("messages")
                if not isinstance(messages, list) or not messages:
                    return self._json(400, {"error": "messages must be a non-empty array"})
                return self._json(200, chat(messages, data.get("model", "auto"),
                                            float(data.get("temperature", 0.7)),
                                            min(4096, max(1, int(data.get("max_tokens", 1024))))))
            return self._json(404, {"error": "Not found"})
        except ProviderError as exc:
            return self._json(503, {"error": str(exc)})
        except (ValueError, TypeError, KeyError, json.JSONDecodeError) as exc:
            return self._json(400, {"error": str(exc)})
    def log_message(self, fmt, *args):
        if os.getenv("AURA_LOG", "0") == "1":
            super().log_message(fmt, *args)

def serve(host="127.0.0.1", port=8765):
    if host not in ("127.0.0.1", "localhost", "::1") and os.getenv("AURA_ALLOW_REMOTE", "0") != "1":
        raise RuntimeError("Remote binding disabled. Set AURA_ALLOW_REMOTE=1 only on a trusted protected network.")
    server = ThreadingHTTPServer((host, port), Handler)
    print(f"AURA Python Core listening at http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
