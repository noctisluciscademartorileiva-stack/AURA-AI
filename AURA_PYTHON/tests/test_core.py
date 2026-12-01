import json
import os
import unittest
from unittest.mock import patch
from aura_ai.catalog import list_models
from aura_ai.search import search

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

if __name__ == "__main__":
    unittest.main()
