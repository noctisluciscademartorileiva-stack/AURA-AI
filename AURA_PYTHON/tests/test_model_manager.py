import os
import struct
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from aura_ai.model_manager import _resolve_registered_model, list_local_gguf


def write_gguf(path):
    path.write_bytes(b"GGUF" + struct.pack("<IQQ", 3, 1, 1))
    return path


class GGUFDiscoveryTests(unittest.TestCase):
    def test_discovers_uppercase_extension(self):
        with tempfile.TemporaryDirectory() as directory:
            model = write_gguf(Path(directory) / "UPPER.GGUF")
            with patch.dict(os.environ, {"AURA_MODEL_DIRS": directory}):
                result = list_local_gguf()
            self.assertEqual(result["count"], 1)
            self.assertEqual(result["data"][0]["path"], str(model.resolve()))

    def test_registered_model_is_checked_without_catalog_scan(self):
        with tempfile.TemporaryDirectory() as directory:
            model = write_gguf(Path(directory) / "model.gguf")
            with patch.dict(os.environ, {"AURA_MODEL_DIRS": directory}):
                self.assertEqual(_resolve_registered_model(model), model.resolve())

    def test_rejects_model_outside_configured_roots(self):
        with tempfile.TemporaryDirectory() as allowed, tempfile.TemporaryDirectory() as outside:
            model = write_gguf(Path(outside) / "outside.gguf")
            with patch.dict(os.environ, {"AURA_MODEL_DIRS": allowed}):
                with self.assertRaises(ValueError):
                    _resolve_registered_model(model)

    def test_rejects_invalid_gguf_inside_configured_root(self):
        with tempfile.TemporaryDirectory() as directory:
            model = Path(directory) / "broken.gguf"
            model.write_bytes(b"not a model")
            with patch.dict(os.environ, {"AURA_MODEL_DIRS": directory}):
                with self.assertRaises(ValueError):
                    _resolve_registered_model(model)


if __name__ == "__main__":
    unittest.main()
