import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from PIL import Image

import chatgpt_project as projects
from chatgpt_share_exporter import ExportError, main


class ProjectTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.url = "https://chatgpt.com/share/sample?ogimg=plain"
        self.page = self.base / "saved.html"
        self.files = self.base / "files"
        self.files.mkdir()
        data = {
            "conversation": {
                "sharedSource": {"id": "sample"},
                "messages": [
                    {"id": "a", "role": "user", "content": "سلام"},
                    {
                        "id": "b",
                        "role": "assistant",
                        "content": "",
                        "publicGeneratedImages": [
                            {"file": {"fileId": "file_one"}},
                            {"file": {"fileId": "file_two"}},
                        ],
                    },
                    {
                        "id": "c",
                        "role": "assistant",
                        "content": "[zip](sandbox:/mnt/data/art.zip)",
                        "source": {"dil": {"code": 'const prompt="ENV_002";GenUI.copy(prompt)'}},
                    },
                ],
            }
        }
        self.page.write_text(
            f'<script id="__WEB_MOBILE_DATA__">{json.dumps(data)}</script>', encoding="utf-8"
        )
        Image.new("RGB", (2, 3)).save(self.files / "file_one.png")

    def export(self):
        return projects.project(self.url, self.base, self.page, self.files, browser=False)

    def test_project_keeps_image_only_messages_and_links(self):
        with zipfile.ZipFile(self.files / "art.zip", "w") as archive:
            archive.writestr("a.txt", "test")
        root = self.export()
        data = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(data["messages"], 3)
        self.assertEqual([x["status"] for x in data["assets"]], ["saved", "missing", "saved"])
        self.assertEqual((root / "prompts/M0003.md").read_text().strip(), "ENV_002")
        with zipfile.ZipFile(projects.pack(root)) as z:
            self.assertIsNone(z.testzip())
            self.assertIn("sample/" + data["assets"][0]["path"], z.namelist())
        self.assertNotEqual(root, self.export())

    def test_live_downloads_requested_by_default(self):
        with patch.object(projects, "download_files") as download:
            projects.project(self.url, self.base, self.page)
        self.assertEqual(download.call_args.args[1], {"file_one", "file_two"})
        self.assertEqual(download.call_args.args[2], {"sandbox:/mnt/data/art.zip"})
        self.assertIsNone(download.call_args.args[4])

    def test_detects_invalid_files(self):
        (self.files / "art.zip").write_text("Access denied")
        root = self.export()
        self.assertIn("invalid", (root / "manifest.json").read_text(encoding="utf-8"))

    def test_scan_checks_hashes_and_writes_handoff(self):
        root = self.export()
        next((root / "assets").iterdir()).write_bytes(b"changed")
        with patch.object(
            projects, "ask_codex", return_value="Summary\n<!-- CONTEXT -->\nContext"
        ) as ask:
            self.assertEqual(main(["scan", str(self.base)]), 0)
            self.assertIn("missing or changed", ask.call_args.args[0])
            self.assertIn("ENV_002", ask.call_args.args[0])
        self.assertEqual((root / "SUMMARY.md").read_text(), "Summary\n")
        self.assertEqual((root / "CONTEXT.md").read_text(), "Context\n")

    def test_failed_scan_preserves_previous_handoff(self):
        root = self.export()
        (root / "SUMMARY.md").write_text("previous")
        with (
            patch.object(projects, "ask_codex", return_value="partial"),
            self.assertRaises(ExportError),
        ):
            projects.scan(root)
        self.assertEqual((root / "SUMMARY.md").read_text(), "previous")

    def test_mismatched_page_rejected(self):
        with self.assertRaises(ExportError):
            projects.project(self.url.replace("sample", "other"), self.base, self.page)
