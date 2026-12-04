import json
import os
import unittest
import tempfile
from unittest.mock import patch
from aura_ai.catalog import list_models
from aura_ai.search import search
from aura_ai.settings import (apply_chat_command, current_limits, set_config_dir, save_provider_config, load_provider_config)

class ProviderPersistenceTests(unittest.TestCase):
    def test_provider_settings_persist_without_api_key(self):
        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, {}, clear=True):
            set_config_dir(directory)
            saved = save_provider_config("openai", "http://127.0.0.1:8080/v1", "local-model")
            self.assertFalse(saved["api_key_persisted"])
            self.assertTrue(load_provider_config())
            self.assertEqual(os.environ["AURA_OPENAI_BASE_URL"], "http://127.0.0.1:8080/v1")
            self.assertEqual(os.environ["AURA_OPENAI_MODEL"], "local-model")
            with open(os.path.join(directory, "provider.json"), encoding="utf-8") as handle:
                stored = json.load(handle)
            self.assertNotIn("api_key", stored)

    def test_environment_provider_configuration_overrides_saved_settings(self):
        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, {}, clear=True):
            set_config_dir(directory)
            save_provider_config("ollama", "http://localhost:11434", "saved-model")
            os.environ["AURA_OPENAI_BASE_URL"] = "http://env-provider/v1"
            self.assertFalse(load_provider_config())
            self.assertNotIn("AURA_OLLAMA_URL", os.environ)


class AndroidBridgeTests(unittest.TestCase):
    def test_android_bridge_persists_endpoint_without_api_key(self):
        from aura_ai.android_bridge import configure
        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, {}, clear=True):
            set_config_dir(directory)
            result = configure("http://127.0.0.1:8080", "mobile-model", "temporary-secret")
            self.assertEqual(result["mode"], "openai")
            self.assertFalse(result["api_key_persisted"])
            self.assertEqual(os.environ["AURA_OPENAI_BASE_URL"], "http://127.0.0.1:8080/v1")
            with open(os.path.join(directory, "provider.json"), encoding="utf-8") as handle:
                stored = json.load(handle)
            self.assertNotIn("temporary-secret", json.dumps(stored))
            self.assertNotIn("api_key", stored)

    def test_android_bridge_supports_explicit_ollama_mode(self):
        from aura_ai.android_bridge import configure
        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, {}, clear=True):
            set_config_dir(directory)
            result = configure("http://10.0.2.2:11434", "qwen-local", mode="ollama")
            self.assertEqual(result["mode"], "ollama")
            self.assertEqual(os.environ["AURA_OLLAMA_MODEL"], "qwen-local")

    def test_android_start_restores_saved_provider_without_overwriting_it(self):
        from aura_ai.android_bridge import start
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, {}, clear=True), \
             patch("aura_ai.android_bridge.ThreadingHTTPServer"), \
             patch("aura_ai.android_bridge.threading.Thread"), \
             patch("aura_ai.android_bridge._server", None):
            set_config_dir(directory)
            from aura_ai.settings import save_provider_config
            save_provider_config("ollama", "http://10.0.2.2:11434", "qwen-mobile")
            result = start(config_dir=directory)
            self.assertEqual(result["status"], "ok")
            self.assertEqual(os.environ["AURA_OLLAMA_URL"], "http://10.0.2.2:11434")
            self.assertEqual(os.environ["AURA_OLLAMA_MODEL"], "qwen-mobile")
            self.assertNotIn("AURA_OPENAI_BASE_URL", os.environ)


class CoreTests(unittest.TestCase):
    def test_catalog_is_transparent_and_nonempty(self):
        models = list_models()
        self.assertGreaterEqual(len(models), 3)
        self.assertTrue(all("license" in model and "status" in model for model in models))
    def test_search_rejects_empty_query(self):
        with self.assertRaises(ValueError):
            search("")
    def test_search_uses_configured_searxng(self):
        with patch.dict(os.environ, {"AURA_SEARXNG_URL": "https://searx.example"}), \
             patch("aura_ai.search._searxng", return_value=[{"title":"test","url":"https://example.org","snippet":"ok"}]):
            result = search("hello", pages=1)
        self.assertEqual(result["providers"], ["searxng"])
        self.assertEqual(result["results"][0]["title"], "test")
    def test_search_deduplicates_results(self):
        with patch.dict(os.environ, {}, clear=True), \
             patch("aura_ai.search._ddg", return_value=[
                 {"title":"one","url":"https://example.org","snippet":"a"},
                 {"title":"duplicate","url":"https://example.org","snippet":"b"}]):
            result = search("hello")
        self.assertEqual(len(result["results"]), 1)
    def test_pages_are_not_artificially_bounded_by_default(self):
        with patch.dict(os.environ, {}, clear=True), patch("aura_ai.search._ddg", return_value=[]) as fetch:
            search("hello", pages=999)
        self.assertEqual(fetch.call_count, 999)
    def test_chat_can_set_independent_search_and_token_limits(self):
        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, {}, clear=True):
            set_config_dir(directory)
            answer = apply_chat_command("AURA, busca en 50 páginas y trae 100 resultados por página; usa 16.000 tokens")
            self.assertIn("actualizada", answer)
            limits = current_limits()
            self.assertEqual(limits["AURA_MAX_SEARCH_PAGES"], 50)
            self.assertEqual(limits["AURA_MAX_RESULTS_PER_PAGE"], 100)
            self.assertEqual(limits["AURA_MAX_TOKENS"], 16000)

    def test_chat_can_enable_unlimited_search_without_changing_token_limit(self):
        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, {}, clear=True):
            set_config_dir(directory)
            apply_chat_command("AURA activa el modo ahorro de memoria")
            answer = apply_chat_command("AURA activa el modo de búsqueda ilimitado")
            self.assertIn("Activé el Modo de búsqueda ilimitado", answer)
            limits = current_limits()
            for key in ("AURA_MAX_SEARCH_PAGES", "AURA_MAX_RESULTS_PER_PAGE",
                        "AURA_MAX_RESPONSE_BYTES", "AURA_MAX_QUERY_CHARS"):
                self.assertEqual(limits[key], 0)
            self.assertEqual(limits["AURA_MAX_TOKENS"], 2048)

    def test_chat_can_enable_memory_saver_and_remove_caps(self):
        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, {}, clear=True):
            set_config_dir(directory)
            apply_chat_command("AURA activa el modo ahorro de memoria")
            self.assertEqual(current_limits()["AURA_MAX_TOKENS"], 2048)
            answer = apply_chat_command("AURA quita los límites propios")
            self.assertIn("Quité", answer)
            self.assertTrue(all(value == 0 for value in current_limits().values()))

if __name__ == "__main__":
    unittest.main()


class AgentTests(unittest.TestCase):
    def test_agent_workspace_tools_and_path_guard(self):
        from aura_ai.agent import _tool
        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, {"AURA_AGENT_WORKSPACE": directory}):
            result = _tool("write_file", {"path": "src/hello.py", "content": "print('hello')"})
            self.assertEqual(result["written"].replace("\\", "/"), "src/hello.py")
            self.assertIn("hello", _tool("read_file", {"path": "src/hello.py"})["content"])
            self.assertEqual(len(_tool("list_files", {"path": "src"})["files"]), 1)
            with self.assertRaises(ValueError):
                _tool("read_file", {"path": "../outside.txt"})

    def test_agent_can_create_and_run_python_extension(self):
        from aura_ai.agent import _tool
        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, {"AURA_AGENT_WORKSPACE": directory}):
            _tool("create_extension", {"name": "math_helper", "code": "def double(value):\n    return value * 2\n"})
            result = _tool("run_extension", {"name": "math_helper", "function": "double", "args": {"value": 21}})
            self.assertEqual(result["result"], 42)

    def test_agent_can_create_python_extension_with_backup(self):
        from aura_ai.agent import _tool
        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, {"AURA_AGENT_WORKSPACE": directory}):
            result = _tool("create_extension", {"name": "hello_world", "code": "def hello():\n    return 'hello'\n"})
            self.assertEqual(result["created"].replace("\\", "/"), "extensions/hello_world.py")
            with open(os.path.join(directory, "extensions", "hello_world.py"), encoding="utf-8") as handle:
                self.assertIn("def hello", handle.read())

    def test_agent_runs_model_tool_loop(self):
        from aura_ai.agent import run_agent
        from unittest.mock import patch
        first = {"choices": [{"message": {"content": json.dumps({
            "action": "tool", "tool": "write_file",
            "args": {"path": "answer.txt", "content": "AURA works"}
        })}}]}
        second = {"choices": [{"message": {"content": json.dumps({
            "action": "finish", "response": "Creé answer.txt y verifiqué el resultado."
        })}}]}
        with tempfile.TemporaryDirectory() as directory:
            with patch.dict(os.environ, {"AURA_AGENT_WORKSPACE": directory}), patch("aura_ai.agent.chat", side_effect=[first, second]):
                result = run_agent("Crea un archivo de prueba", max_steps=3)
                self.assertEqual(result["status"], "completed")
                self.assertTrue(os.path.isfile(os.path.join(directory, "answer.txt")))
                self.assertEqual(len(result["steps"]), 1)


class AgentMemoryTests(unittest.TestCase):
    def test_agent_memory_persists_and_can_be_recalled(self):
        from aura_ai.agent_memory import remember, recall
        with tempfile.TemporaryDirectory() as directory:
            saved = remember(directory, "The user prefers open local models.", "preference")
            self.assertTrue(saved["saved"])
            self.assertEqual(saved["count"], 1)
            self.assertEqual(recall(directory, "local models")[0]["category"], "preference")
            self.assertEqual(len(recall(directory, "missing")), 0)

    def test_agent_memory_rejects_empty_and_oversized_notes(self):
        from aura_ai.agent_memory import remember
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                remember(directory, "")
            with self.assertRaises(ValueError):
                remember(directory, "x" * 4001)


class AdultModeTests(unittest.TestCase):
    def test_adult_mode_requires_explicit_confirmation(self):
        from aura_ai.adult_mode import require_adult_confirmation, adult_mode_prompt
        with self.assertRaises(ValueError):
            require_adult_confirmation(False)
        self.assertTrue(require_adult_confirmation(True))
        self.assertIn("18", adult_mode_prompt())


class GGUFModelManagerTests(unittest.TestCase):
    def test_inspect_gguf_reads_valid_header(self):
        import struct
        from aura_ai.model_manager import inspect_gguf
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "tiny.gguf")
            with open(path, "wb") as handle:
                handle.write(b"GGUF" + struct.pack("<IQQ", 3, 12, 4))
            info = inspect_gguf(path)
            self.assertEqual(info["format"], "gguf")
            self.assertEqual(info["version"], 3)
            self.assertEqual(info["tensor_count"], 12)
            self.assertEqual(info["metadata_count"], 4)

    def test_inspect_gguf_rejects_bad_magic_and_short_files(self):
        from aura_ai.model_manager import inspect_gguf
        with tempfile.TemporaryDirectory() as directory:
            bad_magic = os.path.join(directory, "bad.gguf")
            short = os.path.join(directory, "short.gguf")
            with open(bad_magic, "wb") as handle:
                handle.write(b"NOPE" + b"\\x00" * 20)
            with open(short, "wb") as handle:
                handle.write(b"GGUF")
            with self.assertRaises(ValueError):
                inspect_gguf(bad_magic)
            with self.assertRaises(ValueError):
                inspect_gguf(short)

    def test_local_model_listing_discovers_only_valid_gguf(self):
        import struct
        from aura_ai.model_manager import list_local_gguf
        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, {"AURA_MODEL_DIRS": directory}):
            with open(os.path.join(directory, "model.gguf"), "wb") as handle:
                handle.write(b"GGUF" + struct.pack("<IQQ", 3, 1, 1))
            with open(os.path.join(directory, "not-a-model.gguf"), "wb") as handle:
                handle.write(b"bad")
            result = list_local_gguf()
            self.assertEqual(result["count"], 1)
            self.assertEqual(result["data"][0]["name"], "model")
            self.assertEqual(len(result["invalid_files"]), 1)
