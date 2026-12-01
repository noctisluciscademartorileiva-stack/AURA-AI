"""AURA Base Model: the project's portable cognitive profile.

This is a model definition/orchestration layer, not a claim of newly trained
neural weights. Language generation is supplied by a configured local or
OpenAI-compatible backend (for example Ollama or llama.cpp server).
"""
import os

MODEL_ID = "aura-base-0.1"
MODEL_CARD = {
    "id": MODEL_ID,
    "name": "AURA Base",
    "version": "0.1.0",
    "kind": "orchestration-model",
    "weights_included": False,
    "license": "MIT",
    "description": (
        "AURA's portable identity, instruction hierarchy and conversation "
        "profile. Uses separately installed model weights for text generation."
    ),
    "capabilities": [
        "chat", "reasoning-through-configured-backend", "tool-orchestration",
        "search-assistance", "app-development-assistance", "multilingual"
    ],
    "backend_env": [
        "AURA_OLLAMA_URL", "AURA_OLLAMA_MODEL",
        "AURA_OPENAI_BASE_URL", "AURA_OPENAI_MODEL"
    ],
}


class AURABaseModel:
    """Build consistent AURA prompts around any compatible model backend."""

    def __init__(self, identity_prompt, profile=None):
        self.identity_prompt = str(identity_prompt or "").strip()
        self.profile = profile or os.getenv("AURA_MODEL_PROFILE", MODEL_ID)

    def prepare_messages(self, messages, context=None):
        if not isinstance(messages, list) or not messages:
            raise ValueError("messages must be a non-empty list")
        prepared = []
        for item in messages:
            if not isinstance(item, dict):
                raise ValueError("each message must be an object")
            role = item.get("role")
            content = item.get("content")
            if role not in ("system", "user", "assistant", "tool") or not isinstance(content, str):
                raise ValueError("each message needs a supported role and text content")
            prepared.append({"role": role, "content": content})
        system_parts = [self.identity_prompt] if self.identity_prompt else []
        system_parts.append(
            "AURA Base model profile: be useful, truthful, curious and transparent. "
            "Distinguish verified facts from assumptions. Prefer interoperable "
            "Open Source software and Open Weights models with individually "
            "verified licenses. Never claim a tool, model, build or action ran "
            "unless its result confirms it. Respect user privacy and consent."
        )
        if context:
            if not isinstance(context, str):
                raise ValueError("context must be text")
            system_parts.append("Additional user-provided context:\n" + context)
        system = {"role": "system", "content": "\n\n".join(system_parts)}
        # Keep a single leading system message to avoid losing provider consistency.
        prepared = [m for m in prepared if m["role"] != "system"]
        return [system] + prepared
