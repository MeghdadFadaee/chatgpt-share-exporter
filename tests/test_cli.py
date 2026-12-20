"""Offline checks for the same entry points used by the console scripts."""

import io
import json
import tempfile
import unittest
from contextlib import ExitStack, redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from chatgpt_pdf_converter import main as pdf_main
from chatgpt_share_exporter import main


class CliTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.page = self.root / "page.html"
        data = {
            "conversation": {
                "sharedSource": {"id": "test-id"},
                "title": "Sample",
                "messages": [
                    {"id": "1", "role": "user", "content": "Hello"},
                    {"id": "2", "role": "assistant", "source": {"markdown": "**Welcome**"}},
                ],
            }
        }
        self.page.write_text(
            f'<script id="__WEB_MOBILE_DATA__">{json.dumps(data)}</script>', encoding="utf-8"
        )
        self.args = [
            "https://chatgpt.com/share/test-id",
            "--html-file",
            str(self.page),
            "-o",
            str(self.root),
        ]
        self.stdout = io.StringIO()
        self.stderr = io.StringIO()
        stack = ExitStack()
        self.addCleanup(stack.close)
        stack.enter_context(redirect_stdout(self.stdout))
        stack.enter_context(redirect_stderr(self.stderr))

    def test_export_and_convert_without_overwriting(self):
        for _ in range(2):
            self.assertEqual(main(self.args), 0)
        files = sorted(self.root.glob("*.md"))
        self.assertEqual(len(files), 2)
        self.assertIn("**Welcome**", files[0].read_text(encoding="utf-8"))
        args = [str(files[0]), "-o", str(self.root), "--font-family", "Helvetica", "--ltr"]
        self.assertEqual(main(["pdf", *args]), 0)
        self.assertEqual(pdf_main(args), 0)
        self.assertEqual(len(list(self.root.glob("*.pdf"))), 2)

    def test_stdout_only(self):
        self.assertEqual(main([*self.args, "--stdout"]), 0)
        self.assertIn("message_count: 2", self.stdout.getvalue())
        self.assertFalse(list(self.root.glob("*.md")))

    def test_challenge_does_not_create_output(self):
        self.page.write_text("Enable JavaScript and cookies", encoding="utf-8")
        self.assertEqual(main(self.args), 1)
        self.assertIn("browser challenge", self.stderr.getvalue())
        self.assertFalse(list(self.root.glob("*.md")))

    def test_bad_timezone_fails_before_download(self):
        with patch("chatgpt_share_exporter.fetch_html") as fetch:
            self.assertEqual(main([self.args[0], "--timezone", "../invalid"]), 1)
            fetch.assert_not_called()
        self.assertIn("Unknown timezone", self.stderr.getvalue())

    def test_invalid_pdf_dimensions(self):
        path = self.root / "example.md"
        path.write_text("# Title", encoding="utf-8")
        for flag, value in [("--margin-mm", "150"), ("--font-size", "nan"), ("--font-size", "0")]:
            with self.subTest(flag=flag, value=value):
                self.assertEqual(pdf_main([str(path), flag, value]), 1)
        self.assertNotIn("Traceback", self.stderr.getvalue())
