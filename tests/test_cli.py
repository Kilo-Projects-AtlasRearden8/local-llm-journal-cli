"""Offline tests for the CLI (mocked LLM, temp journal dir, no keys)."""

from __future__ import annotations

import io
import tempfile
import unittest
from unittest.mock import patch

from journal.cli import main


class CLITest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def _run(self, *args: str) -> str:
        stdout = io.StringIO()
        with patch("sys.stdout", stdout), patch("sys.stderr", io.StringIO()):
            try:
                main(["--dir", self.tmp.name, *args])
            except SystemExit as exc:
                if exc.code not in (0, None):
                    raise
        return stdout.getvalue()

    def test_add_and_list(self) -> None:
        out = self._run("add", "--title", "Shift notes", "--content", "A busy day.")
        self.assertIn("Saved entry", out)
        out = self._run("list")
        self.assertIn("Shift notes", out)

    def test_show_returns_markdown(self) -> None:
        add_out = self._run("add", "--title", "Memo", "--content", "Remember the milk")
        entry_id = add_out.split("Saved entry ")[1].strip()
        out = self._run("show", entry_id)
        self.assertIn("# Memo", out)
        self.assertIn("Remember the milk", out)

    def test_summarize_uses_mock_llm(self) -> None:
        add_out = self._run("add", "--title", "Day", "--content", "I worked a 12-hour shift.")
        entry_id = add_out.split("Saved entry ")[1].strip()
        with patch("journal.cli.LLMClient") as fake_client_cls:
            fake_client = fake_client_cls.return_value
            fake_client.summarize.return_value = "A long shift summary."
            out = self._run("summarize", entry_id)
        self.assertIn("A long shift summary.", out)

    def test_export_writes_markdown_file(self) -> None:
        add_out = self._run("add", "--title", "Export me", "--content", "content here")
        entry_id = add_out.split("Saved entry ")[1].strip()
        out_path = f"{self.tmp.name}/exported.md"
        out = self._run("export", entry_id, "--output", out_path)
        self.assertIn("Exported to", out)
        import os
        self.assertTrue(os.path.exists(out_path))
        self.assertIn("# Export me", open(out_path, encoding="utf-8").read())

    def test_missing_entry_errors(self) -> None:
        stderr = io.StringIO()
        with patch("sys.stdout", io.StringIO()), patch("sys.stderr", stderr):
            code = main(["--dir", self.tmp.name, "show", "nonexistent-id"])
        self.assertEqual(code, 1)
        self.assertIn("not found", stderr.getvalue())

    def test_config_show(self) -> None:
        out = self._run("config", "show")
        self.assertIn("base_url = http://localhost:11434/v1", out)
        self.assertIn("model = llama3.2", out)


if __name__ == "__main__":
    unittest.main()
