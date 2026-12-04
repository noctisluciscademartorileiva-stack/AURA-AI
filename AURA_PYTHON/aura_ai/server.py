"""Local HTTP API for AURA AI."""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from .catalog import list_models
from .model_manager import list_local_gguf
from .providers import ProviderError
from .engine import AURA_ENGINE
from .search import search
from .settings import apply_chat_command, current_limits, save_limits, save_provider_config
from .agent import run_agent, workspace_path
from .AURA_LEARN import AURA_LEARN
from .AURA_DATASET import DATASETS
from .AURA_EVALUATION import EVALUATION
from .AURA_KNOWLEDGE_GRAPH import GRAPH
from .AURA_MULTIMODAL import MULTIMODAL
from .adult_mode import adult_mode_prompt, require_adult_confirmation
from .identity import AURA_IDENTITY_PROMPT
from pathlib import Path
import re


def _limit(name, default=0):
    try:
        value = int(os.getenv(name, str(default)))
    except (TypeError, ValueError):
        value = default
    return max(0, value)


class Handler(BaseHTTPRequestHandler):
    server_version = "AURA-AI-Core/0.2"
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
        if length < 0:
            raise ValueError("Invalid request body length.")
        cap = _limit("AURA_MAX_HTTP_BODY_BYTES")
        if cap and length > cap:
            raise ValueError("Request body exceeds AURA_MAX_HTTP_BODY_BYTES.")
        return json.loads(self.rfile.read(length).decode("utf-8"))
    def do_GET(self):
        if self.path == "/health":
            return self._json(200, {"app": "AURA AI Python Core", "status": "ok", "version": "0.2.0"})
        if self.path == "/v1/engine/status":
            return self._json(200, AURA_ENGINE.status())
        if self.path == "/v1/models":
            return self._json(200, {"data": list_models()})
        if self.path == "/v1/models/local":
            return self._json(200, list_local_gguf())
        if self.path == "/v1/models/available":
            return self._json(200, {"schema": "aura-model-discovery-v1",
                                    "catalog": list_models(),
                                    "local_gguf": list_local_gguf(),
                                    "engine": AURA_ENGINE.status()})
        if self.path == "/v1/config":
            return self._json(200, {"limits": current_limits()})
        if self.path == "/v1/learning/status":
            return self._json(200, AURA_LEARN.status())
        if self.path == "/v1/agent/status":
            return self._json(200, {"agent": "AURA Python Agent", "available": True,
                                    "workspace": str(workspace_path()),
                                    "tools": ["list_files", "read_file", "write_file", "create_extension", "run_extension", "list_extensions", "build_app", "run_python", "install_package", "remember", "recall_memory", "run_python_tests", "learning_status", "learn_text", "search_knowledge", "semantic_search", "add_dataset", "evaluate_model", "training_capabilities", "register_model", "propose_evolution", "register_multimodal_asset", "add_knowledge_node", "add_knowledge_relation", "search_knowledge_graph", "research_url", "research_query", "ingest_learning_file", "image_caption", "transcribe_audio", "text_to_speech", "text_to_audio", "extract_video_frames", "save_generated_video", "train_mlp_classifier", "train_reinforcement_agent", "train_transformer_lora", "fit_sklearn_builtin", "generate_image", "generate_video", "analyze_video"], "self_development": True, "streaming": True})
        return self._json(404, {"error": "Not found"})
    def do_POST(self):
        try:
            data = self._body()
            if self.path == "/v1/learning/graph/nodes":
                return self._json(200, GRAPH.add_node(data.get("node_id"), data.get("label"), data.get("kind", "concept"), data.get("source", "api")))
            if self.path == "/v1/learning/graph/edges":
                return self._json(200, GRAPH.add_edge(data.get("source_id"), data.get("relation"), data.get("target_id"), data.get("source_ref", "api")))
            if self.path == "/v1/learning/graph/search":
                return self._json(200, GRAPH.neighborhood(data.get("node_id"), data.get("depth", 1), data.get("limit", 100)))
            if self.path == "/v1/learning/research":
                return self._json(200, AURA_LEARN.research_query(data.get("query", ""), data.get("pages", 1), data.get("per_page", 10), data.get("domain", "general")))
            if self.path == "/v1/learning/research-url":
                return self._json(200, AURA_LEARN.research_url(data.get("url", ""), data.get("domain", "general")))
            if self.path == "/v1/learning/ingest":
                return self._json(200, AURA_LEARN.learn_text(data.get("text", ""), data.get("source", "user-provided"), data.get("domain", "general")))
            if self.path == "/v1/learning/semantic-search":
                return self._json(200, {"results": AURA_LEARN.semantic_search(data.get("query", ""), data.get("model_path"), data.get("limit", 8))})
            if self.path == "/v1/learning/search":
                return self._json(200, {"results": AURA_LEARN.search_knowledge(data.get("query", ""), data.get("limit", 8), data.get("domain"))})
            if self.path == "/v1/learning/datasets":
                return self._json(200, DATASETS.add(data.get("name", "training"), data.get("records", [])))
            if self.path == "/v1/learning/evaluate":
                return self._json(200, EVALUATION.record(data.get("name", "evaluation"), data.get("metrics", {}), data.get("notes", ""), data.get("baseline")))
            if self.path in ("/v1/agent/run", "/v1/agent/self-develop"):
                result = run_agent(data.get("goal", ""), data.get("max_steps", 12),
                                   self_develop=(self.path == "/v1/agent/self-develop" or bool(data.get("self_develop", False))),
                                   context_memory=data.get("context_memory", []))
                return self._json(200, result)
            if self.path == "/v1/config":
                if "command" in data:
                    answer = apply_chat_command(data.get("command", ""))
                    if answer is None:
                        return self._json(200, {"configured": False, "matched": False, "limits": current_limits()})
                    return self._json(200, {"configured": True, "matched": True, "message": answer, "limits": current_limits()})
                mode = str(data.get("mode", "openai")).lower()
                model = str(data.get("model", "")).strip()
                if not model or len(model) > 256:
                    return self._json(400, {"error": "A valid model name is required."})
                if mode == "ollama":
                    base = str(data.get("base_url", "http://127.0.0.1:11434")).rstrip("/")
                elif mode == "openai":
                    base = str(data.get("base_url", "")).rstrip("/")
                else:
                    return self._json(400, {"error": "Unsupported provider mode."})
                if not base.startswith(("http://", "https://")):
                    return self._json(400, {"error": "Invalid provider URL."})
                # Validate before replacing the active provider, so a bad request
                # cannot erase a working configuration.
                save_provider_config(mode, base, model)
                for key in ("AURA_OLLAMA_URL", "AURA_OLLAMA_MODEL", "AURA_OPENAI_BASE_URL", "AURA_OPENAI_MODEL", "AURA_OPENAI_API_KEY"):
                    os.environ.pop(key, None)
                if mode == "ollama":
                    os.environ["AURA_OLLAMA_URL"] = base
                    os.environ["AURA_OLLAMA_MODEL"] = model
                else:
                    os.environ["AURA_OPENAI_BASE_URL"] = base
                    os.environ["AURA_OPENAI_MODEL"] = model
                    key = str(data.get("api_key", ""))
                    if key:
                        os.environ["AURA_OPENAI_API_KEY"] = key
                limits = data.get("limits", {})
                if isinstance(limits, dict):
                    save_limits(limits)
                return self._json(200, {"configured": True, "mode": mode, "model": model,
                                        "limits": current_limits()})
            if self.path == "/v1/search":
                return self._json(200, search(data.get("query", ""), data.get("pages", 1), data.get("per_page", 20)))
            if self.path in ("/v1/images/generations", "/v1/videos/generations"):
                model = str(data.get("model", "")).strip()
                prompt = str(data.get("prompt", "")).strip()
                if not model or len(model) > 512:
                    return self._json(400, {"error": "A valid local model identifier/path is required."})
                if not prompt or len(prompt) > 20000:
                    return self._json(400, {"error": "Prompt must contain 1-20000 characters."})
                output_name = str(data.get("output_name", "aura_generation")).strip()
                if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}", output_name):
                    return self._json(400, {"error": "output_name must be a safe filename without directories."})
                media_root = Path(os.getenv("AURA_MEDIA_DIR") or (Path.home() / ".aura-ai" / "media")).expanduser().resolve()
                media_root.mkdir(parents=True, exist_ok=True)
                local_only = bool(data.get("local_files_only", True))
                if self.path == "/v1/images/generations":
                    output = media_root / (output_name + ".png")
                    result = MULTIMODAL.generate_image(model, prompt + "\nNon-explicit, safe-for-work visual content.", output, local_only)
                else:
                    output = media_root / (output_name + ".mp4")
                    result = MULTIMODAL.generate_video(model, prompt + "\nNon-explicit visual content; no sexual nudity.", output,
                                                       int(data.get("fps", 8)), local_only)
                return self._json(200, {"created": True, "modality": "image" if output.suffix == ".png" else "video",
                                        "result": result, "note": "Generation ran locally using the selected model; hardware, model compatibility and model license apply."})
            if self.path == "/v1/chat/completions":
                messages = data.get("messages")
                if not isinstance(messages, list) or not messages:
                    return self._json(400, {"error": "messages must be a non-empty array"})
                requested_tokens = data.get("max_tokens")
                max_tokens = max(1, int(requested_tokens)) if requested_tokens not in (None, 0, "0", "") else None
                cap = _limit("AURA_MAX_TOKENS")
                if cap and max_tokens is not None:
                    max_tokens = min(max_tokens, cap)
                # Adult mode is opt-in per request and requires explicit 18+ self-attestation.
                adult_enabled = bool(data.get("adult_mode", False))
                if adult_enabled:
                    require_adult_confirmation(data.get("age_confirmed") is True)
                system_prompt = AURA_IDENTITY_PROMPT
                if adult_enabled:
                    system_prompt += "\n" + adult_mode_prompt()
                messages = [{"role": "system", "content": system_prompt}] + messages
                if data.get("stream") is True:
                    self.send_response(200)
                    self.send_header("Content-Type", "text/event-stream; charset=utf-8")
                    self.send_header("Cache-Control", "no-cache, no-transform")
                    self.send_header("Connection", "keep-alive")
                    self.end_headers()
                    try:
                        for fragment in AURA_ENGINE.stream_chat(messages, data.get("model", "auto"),
                                                    float(data.get("temperature", 0.7)), max_tokens):
                            chunk = {"object": "chat.completion.chunk",
                                     "choices": [{"index": 0, "delta": {"content": fragment},
                                                  "finish_reason": None}]}
                            raw = ("data: " + json.dumps(chunk, ensure_ascii=False) + "\n\n").encode("utf-8")
                            self.wfile.write(raw)
                            self.wfile.flush()
                        self.wfile.write(b"data: [DONE]\n\n")
                        self.wfile.flush()
                    except (ProviderError, BrokenPipeError, ConnectionResetError) as exc:
                        if isinstance(exc, ProviderError):
                            error = ("data: " + json.dumps({"error": str(exc)}) + "\n\n").encode("utf-8")
                            try:
                                self.wfile.write(error)
                                self.wfile.flush()
                            except (BrokenPipeError, ConnectionResetError):
                                pass
                    return
                return self._json(200, AURA_ENGINE.chat(messages, data.get("model", "auto"),
                                            float(data.get("temperature", 0.7)), max_tokens))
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
