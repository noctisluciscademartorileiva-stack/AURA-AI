import unittest
from tools.aura_project_audit import audit, validate_path

class ProjectAuditTests(unittest.TestCase):
    def test_accepts_safe_project(self):
        self.assertEqual(audit({"name":"demo","files":[{"path":"src/main.py","content":"print('hello')"}]}), [])
    def test_rejects_parent_traversal(self):
        self.assertIn("parent path", validate_path("../outside.txt"))
    def test_rejects_windows_executable(self):
        self.assertIn("not allowed", validate_path("bin/app.exe"))
    def test_rejects_case_insensitive_duplicate(self):
        issues = audit({"name":"demo","files":[{"path":"Readme.md","content":"a"},{"path":"README.md","content":"b"}]})
        self.assertTrue(any("duplicate path" in issue for issue in issues))
    def test_flags_possible_secret(self):
        issues = audit({"name":"demo","files":[{"path":"config.py","content":'api_key = "sk_example_secret_12345"'}]})
        self.assertTrue(any("API key" in issue for issue in issues))
    def test_rejects_reserved_windows_filename(self):
        self.assertIn("reserved", validate_path("src/CON.txt"))

if __name__ == "__main__":
    unittest.main()
