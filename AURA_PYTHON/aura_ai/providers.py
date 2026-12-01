"""Local and OpenAI-compatible model adapters using only Python's standard library."""
import json
import os
import urllib.request
import urllib.error

class ProviderError(RuntimeError):
    pass

def _post_json(url, payload, timeout=180, headers=None):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json", **(headers or {})}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        raise ProviderError(f"Model provider request failed: {exc}") from exc

def chat(messages, model="auto", temperature=0.7, max_tokens=1024):
    ollama_url = os.getenv("AURA_OLLAMA_URL", "").rstrip("/")
    ollama_model = os.getenv("AURA_OLLAMA_MODEL", "")
    openai_url = os.getenv("AURA_OPENAI_BASE_URL", "").rstrip("/")
    openai_model = os.getenv("AURA_OPENAI_MODEL", "")
    if ollama_url and ollama_model:
        prompt = "\n".join(f"{m.get('role','user')}: {m.get('content','')}" for m in messages)
        result = _post_json(ollama_url + "/api/chat", {
            "model": ollama_model, "messages": messages, "stream": False,
            "options": {"temperature": temperature, "num_predict": max_tokens}
        })
        text = result.get("message", {}).get("content", "")
        return {"id": "aura-local", "object": "chat.completion", "model": ollama_model,
                "choices": [{"index": 0, "message": {"role": "assistant", "content": text}, "finish_reason": "stop"}]}
    if openai_url and openai_model:
        result = _post_json(openai_url + "/chat/completions", {
            "model": openai_model if model == "auto" else model,
            "messages": messages, "temperature": temperature, "max_tokens": max_tokens
        }, headers={"Authorization": "Bearer " + os.getenv("AURA_OPENAI_API_KEY", "")} if os.getenv("AURA_OPENAI_API_KEY") else None)
        return result
    raise ProviderError("No model configured. Set AURA_OLLAMA_URL and AURA_OLLAMA_MODEL, or AURA_OPENAI_BASE_URL and AURA_OPENAI_MODEL.")
