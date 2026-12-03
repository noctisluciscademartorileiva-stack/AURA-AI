import os
import tempfile
import unittest
from unittest.mock import patch

from aura_ai.base_model import AURABaseModel, MODEL_CARD
from aura_ai.engine import AURAEngine


class AURABaseModelTests(unittest.TestCase):
    def test_model_card_is_transparent_about_weights(self):
        self.assertEqual(MODEL_CARD["kind"], "orchestration-model")
        self.assertFalse(MODEL_CARD["weights_included"])

    def test_prepare_messages_adds_one_shared_system_identity(self):
        model = AURABaseModel("AURA identity")
        messages = model.prepare_messages([
            {"role": "system", "content": "old system"},
            {"role": "user", "content": "Hola"},
        ])
        self.assertEqual(messages[0]["role"], "system")
        self.assertIn("AURA identity", messages[0]["content"])
        self.assertEqual(sum(m["role"] == "system" for m in messages), 1)
        self.assertEqual(messages[1]["content"], "Hola")

    def test_prepare_messages_validates_input(self):
        model = AURABaseModel("identity")
        with self.assertRaises(ValueError):
            model.prepare_messages([])
        with self.assertRaises(ValueError):
            model.prepare_messages([{"role": "unknown", "content": "x"}])


class AURAEngineTests(unittest.TestCase):
    def test_status_reports_configured_ollama_backend(self):
        with patch.dict(os.environ, {
            "AURA_OLLAMA_URL": "http://127.0.0.1:11434",
            "AURA_OLLAMA_MODEL": "qwen2.5"
        }, clear=True):
            status = AURAEngine().status()
        self.assertTrue(status["ready"])
        self.assertEqual(status["backend"]["type"], "ollama")

    def test_status_reports_unconfigured_backend_without_claiming_readiness(self):
        with patch.dict(os.environ, {}, clear=True):
            status = AURAEngine().status()
        self.assertFalse(status["ready"])
        self.assertIsNone(status["backend"]["type"])
        self.assertIsNone(status["backend"]["model"])
        self.assertIn("limits_note", status)

    def test_ollama_chat_honors_explicit_model_override(self):
        from aura_ai.providers import chat
        response = {"message": {"content": "hello"}}
        with patch.dict(os.environ, {
            "AURA_OLLAMA_URL": "http://127.0.0.1:11434",
            "AURA_OLLAMA_MODEL": "default-model"
        }, clear=True), patch("aura_ai.providers._post_json", return_value=response) as request:
            result = chat([{"role": "user", "content": "hi"}], model="alternate-model")
        self.assertEqual(request.call_args.args[1]["model"], "alternate-model")
        self.assertEqual(result["model"], "alternate-model")

    def test_ollama_chat_uses_configured_model_for_auto(self):
        from aura_ai.providers import chat
        response = {"message": {"content": "hello"}}
        with patch.dict(os.environ, {
            "AURA_OLLAMA_URL": "http://127.0.0.1:11434",
            "AURA_OLLAMA_MODEL": "default-model"
        }, clear=True), patch("aura_ai.providers._post_json", return_value=response) as request:
            result = chat([{"role": "user", "content": "hi"}], model="auto")
        self.assertEqual(request.call_args.args[1]["model"], "default-model")
        self.assertEqual(result["model"], "default-model")

    def test_chat_routes_through_configured_provider(self):
        engine = AURAEngine(AURABaseModel("identity"))
        expected = {"choices": [{"message": {"content": "ok"}}]}
        with patch("aura_ai.engine.providers.chat", return_value=expected) as call:
            result = engine.chat([{"role": "user", "content": "hello"}], max_tokens=100)
        self.assertEqual(result, expected)
        self.assertIn("identity", call.call_args.args[0][0]["content"])

    def test_streaming_routes_through_configured_provider(self):
        engine = AURAEngine(AURABaseModel("identity"))
        with patch("aura_ai.engine.providers.stream_chat", return_value=iter(["a", "b"])) as call:
            self.assertEqual(list(engine.stream_chat([{"role": "user", "content": "hello"}])), ["a", "b"])
        self.assertIn("identity", call.call_args.args[0][0]["content"])


if __name__ == "__main__":
    unittest.main()


class GGUFInferenceRoutingTests(unittest.TestCase):
    def test_chat_routes_explicit_gguf_path_to_local_runtime(self):
        from aura_ai import providers
        expected = {"choices": [{"message": {"content": "local response"}}]}
        with patch("aura_ai.model_manager.gguf_chat", return_value=expected) as runtime:
            result = providers.chat([{"role": "user", "content": "hello"}],
                                    model="/models/example.gguf", max_tokens=64)
        self.assertEqual(result, expected)
        runtime.assert_called_once()

    def test_stream_routes_explicit_gguf_path_to_local_runtime(self):
        from aura_ai import providers
        with patch("aura_ai.model_manager.gguf_stream_chat", return_value=iter(["local", " stream"])) as runtime:
            result = list(providers.stream_chat([{"role": "user", "content": "hello"}],
                                                model="/models/example.gguf"))
        self.assertEqual(result, ["local", " stream"])
        runtime.assert_called_once()


class GGUFRuntimeSafetyTests(unittest.TestCase):
    def _model(self, directory):
        import struct
        path = os.path.join(directory, "tiny.gguf")
        with open(path, "wb") as handle:
            handle.write(b"GGUF" + struct.pack("<IQQ", 3, 1, 1))
        return path

    def test_invalid_runtime_tuning_values_fall_back_safely(self):
        from aura_ai.model_manager import _positive_env_int
        with patch.dict(os.environ, {"AURA_TEST_NUMBER": "not-a-number"}, clear=False):
            self.assertEqual(_positive_env_int("AURA_TEST_NUMBER", 4096, 512), 4096)
        with patch.dict(os.environ, {"AURA_TEST_NUMBER": "2"}, clear=False):
            self.assertEqual(_positive_env_int("AURA_TEST_NUMBER", 4096, 512), 512)

    def test_model_must_exist_and_be_registered(self):
        from aura_ai.model_manager import _resolve_registered_model
        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, {"AURA_MODEL_DIRS": directory}):
            path = self._model(directory)
            self.assertEqual(str(_resolve_registered_model(path)), path)
            with self.assertRaises(ValueError):
                _resolve_registered_model(os.path.join(directory, "missing.gguf"))

    def test_runtime_load_uses_safe_tuning_and_reuses_single_model(self):
        import sys
        from types import ModuleType
        from aura_ai import model_manager
        created = []
        class FakeLlama:
            def __init__(self, **kwargs):
                self.kwargs = kwargs
                self.closed = False
                created.append(self)
            def close(self):
                self.closed = True
        fake = ModuleType("llama_cpp")
        fake.Llama = FakeLlama
        with (
            tempfile.TemporaryDirectory() as directory,
            patch.dict(os.environ, {"AURA_MODEL_DIRS": directory, "AURA_GGUF_CONTEXT": "bad", "AURA_GGUF_THREADS": "0"}),
            patch.dict(sys.modules, {"llama_cpp": fake}),
        ):
            first_path = self._model(directory)
            first = model_manager._load_llama(first_path)
            self.assertIs(model_manager._load_llama(first_path), first)
            self.assertEqual(first.kwargs["n_ctx"], 4096)
            self.assertEqual(first.kwargs["n_threads"], 1)
            second_path = os.path.join(directory, "second.gguf")
            with open(second_path, "wb") as handle:
                import struct
                handle.write(b"GGUF" + struct.pack("<IQQ", 3, 1, 1))
            second = model_manager._load_llama(second_path)
            self.assertIsNot(first, second)
            self.assertTrue(first.closed)
            self.assertEqual(len(created), 2)
        model_manager._load_llama._cache = {}
