import tempfile
import unittest
from pathlib import Path
from envcheck import check_env_sync, check_gitignore, scan_for_secrets


class TestEnvCheck(unittest.TestCase):
    def test_missing_env_variable(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".env.example").write_text("API_KEY=123\nDB_URL=localhost\n")
            (root / ".env").write_text("API_KEY=123\n")
            issues = check_env_sync(root)
            self.assertEqual(issues, ["Missing required variable in .env: DB_URL"])

    def test_gitignore_warning(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".env").write_text("SECRET=abc\n")
            (root / ".gitignore").write_text("node_modules/\n")
            issues = check_gitignore(root)
            self.assertEqual(issues, [".env is not listed in .gitignore"])

    def test_secret_detection(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "config.py").write_text('API_KEY = "sk-ant-api03-1234567890abcdefghij"\n')
            findings = scan_for_secrets(root)
            self.assertTrue(any("Anthropic API key" in f for f in findings))


if __name__ == "__main__":
    unittest.main()
