"""Offline regression checks for HTML editing and input errors."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import _files
import ingest


class LocalFilesTests(unittest.TestCase):
    def test_failures_keep_the_original(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "report.html"
            target.write_text("before")
            with patch.object(os, "replace", side_effect=OSError("disk full")):
                with self.assertRaisesRegex(SystemExit, "写入失败"):
                    _files.write_text(target, "after")
            self.assertEqual(target.read_text(), "before")
            self.assertEqual(list(target.parent.iterdir()), [target])

    def test_cli_preserves_link_and_mode(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "report.html"
            target.write_text("<html><head><title>old</title></head><body>text</body></html>")
            target.chmod(0o640)
            link = target.with_name("alias.html")
            link.symlink_to(target)
            subprocess.run([sys.executable, SCRIPTS / "set_meta.py", link, "--title", "New"],
                           capture_output=True, check=True)
            self.assertTrue(link.is_symlink())
            self.assertIn("<title>New</title>", _files.read_text(target))
            self.assertEqual(target.stat().st_mode & 0o777, 0o640)

    def test_input_errors_are_actionable(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(SystemExit, "读取失败"):
                _files.read_text(Path(directory) / "missing.html")
            source = Path(directory) / "in.md"
            source.mkdir()
            self.assertFalse(ingest.ingest_file(str(source))["ok"])
