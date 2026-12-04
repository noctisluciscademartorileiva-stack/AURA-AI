import unittest

from aura_ai.desktop import available_model_choices


class DesktopModelChoiceTests(unittest.TestCase):
    def test_only_auto_and_valid_local_models_are_selectable(self):
        discovery = {
            "catalog": [{"id": "candidate-only"}],
            "local_gguf": {"data": [
                {"path": "/models/good.gguf", "valid": True},
                {"path": "/models/bad.gguf", "valid": False},
                {"path": "", "valid": True},
                {"path": "/models/good.gguf", "valid": True},
            ]},
        }
        self.assertEqual(available_model_choices(discovery), ["auto", "/models/good.gguf"])

    def test_empty_inventory_keeps_auto_option(self):
        self.assertEqual(available_model_choices({"local_gguf": {"data": []}}), ["auto"])


if __name__ == "__main__":
    unittest.main()
