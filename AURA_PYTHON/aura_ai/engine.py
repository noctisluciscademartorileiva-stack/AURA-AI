"""AURA Engine: backend-neutral inference engine for AURA Base.

No engine can provide literally unlimited intelligence or context. This layer
removes AURA-specific fixed model/vendor coupling and delegates resource limits
to the selected runtime and hardware.
"""
import os
from . import providers
from .base_model import AURABaseModel, MODEL_CARD
from .identity import AURA_IDENTITY_PROMPT


class AURAEngine:
    def __init__(self, model=None):
        self.model = model or AURABaseModel(AURA_IDENTITY_PROMPT)

    def status(self):
        ollama_ready = bool(os.getenv("AURA_OLLAMA_URL") and os.getenv("AURA_OLLAMA_MODEL"))
        compatible_ready = bool(os.getenv("AURA_OPENAI_BASE_URL") and os.getenv("AURA_OPENAI_MODEL"))
        if ollama_ready:
            backend = {"type": "ollama", "model": os.getenv("AURA_OLLAMA_MODEL")}
        elif compatible_ready:
            backend = {"type": "openai-compatible", "model": os.getenv("AURA_OPENAI_MODEL")}
        else:
            backend = {"type": None, "model": None}
        return {
            "engine": "AURA Python Engine",
            "version": "0.1.0",
            "model": MODEL_CARD,
            "backend": backend,
            "ready": ollama_ready or compatible_ready,
            "streaming": True,
            "limits_note": (
                "No artificial AURA context ceiling is imposed here; actual "
                "context, output, memory and speed depend on backend settings "
                "and available hardware."
            ),
        }

    def prepare_messages(self, messages, context=None):
        return self.model.prepare_messages(messages, context=context)

    def chat(self, messages, model="auto", temperature=0.7, max_tokens=None):
        prepared = self.prepare_messages(messages)
        return providers.chat(prepared, model=model, temperature=temperature, max_tokens=max_tokens)

    def stream_chat(self, messages, model="auto", temperature=0.7, max_tokens=8192):
        prepared = self.prepare_messages(messages)
        yield from providers.stream_chat(prepared, model=model, temperature=temperature, max_tokens=max_tokens)


AURA_ENGINE = AURAEngine()
