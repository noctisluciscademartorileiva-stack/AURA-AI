import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.request import urlopen
from unittest.mock import patch

from aura_ai.server import Handler


class ModelDiscoveryEndpointTests(unittest.TestCase):
    def test_available_endpoint_returns_shared_discovery_schema(self):
        local = {"data": [], "count": 0, "invalid_files": [],
                 "runtime_available": False, "inference_available": False}
        engine = {"engine": "AURA Python Engine", "ready": False,
                  "backend": {"type": None, "model": None}}
        with patch("aura_ai.server.list_local_gguf", return_value=local), \
             patch("aura_ai.server.AURA_ENGINE.status", return_value=engine):
            server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                with urlopen("http://127.0.0.1:%d/v1/models/available" % server.server_port,
                             timeout=3) as response:
                    payload = json.loads(response.read().decode("utf-8"))
                self.assertEqual(payload["schema"], "aura-model-discovery-v1")
                self.assertIn("catalog", payload)
                self.assertEqual(payload["local_gguf"], local)
                self.assertEqual(payload["engine"], engine)
            finally:
                server.shutdown()
                server.server_close()
                thread.join(timeout=3)


if __name__ == "__main__":
    unittest.main()
