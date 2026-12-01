import json
import os
import unittest
import tempfile
from unittest.mock import patch
from aura_ai.catalog import list_models
from aura_ai.search import search
from aura_ai.settings import apply_chat_command, current_limits, set_config_dir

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
