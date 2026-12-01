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

def stream_chat(messages, model="auto", temperature=0.7, max_tokens=None):
    """Yield generated text fragments from Ollama or OpenAI-compatible streaming APIs."""
    import urllib.request
    import urllib.error
    ollama_url = os.getenv("AURA_OLLAMA_URL", "").rstrip("/")
    ollama_model = os.getenv("AURA_OLLAMA_MODEL", "")
    openai_url = os.getenv("AURA_OPENAI_BASE_URL", "").rstrip("/")
    openai_model = os.getenv("AURA_OPENAI_MODEL", "")
    if ollama_url and ollama_model:
        payload = {"model": ollama_model, "messages": messages, "stream": True, "options": {"temperature": temperature, "num_predict": -1 if max_tokens is None else int(max_tokens)}}
        url = ollama_url + "/api/chat"
        headers = {"Content-Type": "application/json"}
    elif openai_url and openai_model:
        payload = {"model": openai_model if model == "auto" else model, "messages": messages, "temperature": temperature, "stream": True}\n        if max_tokens is not None:\n            payload["max_tokens"] = int(max_tokens)
        url = openai_url + "/chat/completions"
        headers = {"Content-Type": "application/json"}
        if os.getenv("AURA_OPENAI_API_KEY"):
            headers["Authorization"] = "Bearer " + os.getenv("AURA_OPENAI_API_KEY")
    else:
        raise ProviderError("No model configured. Configure Ollama or an OpenAI-compatible provider.")
    request = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=180) as response:
            for raw_line in response:
                line = raw_line.decode("utf-8", "replace").strip()
                if not line:
                    continue
                if line.startswith("data:"):
                    line = line[5:].strip()
                    if line == "[DONE]":
                        break
                try:
                    item = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if "error" in item:
                    raise ProviderError(str(item["error"]))
                fragment = item.get("message", {}).get("content", "") or item.get("choices", [{}])[0].get("delta", {}).get("content", "")
                if fragment:
                    yield fragment
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        raise ProviderError(f"Streaming model request failed: {exc}") from exc


def chat(messages, model="auto", temperature=0.7, max_tokens=None):
    ollama_url = os.getenv("AURA_OLLAMA_URL", "").rstrip("/")
    ollama_model = os.getenv("AURA_OLLAMA_MODEL", "")
    openai_url = os.getenv("AURA_OPENAI_BASE_URL", "").rstrip("/")
    openai_model = os.getenv("AURA_OPENAI_MODEL", "")
    if ollama_url and ollama_model:
        prompt = "\n".join(f"{m.get('role','user')}: {m.get('content','')}" for m in messages)
        result = _post_json(ollama_url + "/api/chat", {
            "model": ollama_model, "messages": messages, "stream": False,
            "options": {"temperature": temperature, "num_predict": -1 if max_tokens is None else int(max_tokens)}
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
