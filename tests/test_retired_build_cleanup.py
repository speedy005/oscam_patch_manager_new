"""Regression tests for the protected 3.0.8 build tool directory."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import update_installation
from platform_services import AppPaths


class RetiredBuildCleanupTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.folder = self.root / "speedy_oscam_build"
        self.folder.mkdir()
        self.runner = self.folder / "run_speedy.py"
        self.archive = self.folder / "speedy-installer.pyz"
        self.paths = AppPaths.discover(self.root, environ={}, home=self.root)
        for override in (
            patch.object(update_installation, "__file__", str(self.root / "update_installation.py")),
            patch.object(AppPaths, "discover", return_value=self.paths),
        ):
            override.start()
            self.addCleanup(override.stop)

    def test_modified_files_and_user_data_survive_repeated_starts(self):
        files = (self.runner, self.archive, self.folder / "notes.txt")
        for path in files:
            path.write_bytes(b"custom")
        for _ in range(2):
            update_installation.remove_retired_build_files()
        for path in files:
            self.assertEqual(path.read_bytes(), b"custom")

    def test_configured_build_directories_are_skipped_before_hashing(self):
        self.runner.write_bytes(b"custom")
        for key in ("s3_custom_path", "s4_custom_path", "ncam_custom_path"):
            with self.subTest(key=key):
                (self.root / "config.json").write_text(json.dumps({key: str(self.folder)}))
                with patch.object(hashlib, "sha256") as digest:
                    update_installation.remove_retired_build_files()
                    digest.assert_not_called()
                self.assertTrue(self.runner.exists())

    def test_links_are_skipped_before_hashing(self):
        external = self.root / "external"
        external.write_bytes(b"private")
        try:
            self.runner.symlink_to(external)
        except OSError as exc:
            self.skipTest(str(exc))
        with patch.object(hashlib, "sha256") as digest:
            update_installation.remove_retired_build_files()
            digest.assert_not_called()
        self.assertTrue(self.runner.is_symlink())
        self.assertEqual(external.read_bytes(), b"private")
