import json
from pathlib import Path, PureWindowsPath
import tempfile
import unittest
from unittest.mock import patch

import platform_services as ps


class RelocatedMigrationTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        home = Path(temp.name).resolve()
        self.old = ps.AppPaths.discover(home / "old", home=home, environ={})
        self.new = ps.AppPaths.discover(home / "new", home=home, environ={})
        self.old.install_dir.mkdir()
        for source, _ in self.old.legacy_file_targets():
            source.parent.mkdir(parents=True, exist_ok=True)
            source.write_bytes(b"{}")
        self.old.ensure_user_dirs()
        self.old.config_file.write_bytes(b"existing")
        ps.migrate_legacy_files(self.old)
        self.journal = ps._migration_journal_path(self.old)
        self.original = self.journal.read_bytes()
        self.old.install_dir.rename(self.new.install_dir)

    def test_completed_move_is_read_only_even_after_repeated_starts(self):
        self.new.config_file.write_bytes(b"my settings")
        with patch.object(ps, "_resume_legacy_journal", side_effect=AssertionError):
            for _ in range(2):
                self.assertEqual(len(ps.migrate_legacy_files(self.new)), 6)
        self.assertEqual(self.original, self.journal.read_bytes())
        self.assertEqual(self.new.config_file.read_bytes(), b"my settings")
        self.assertFalse(self.old.install_dir.exists())

    def test_recovery_requires_original_installation(self):
        for action in ("resume", "rollback"):
            with self.assertRaises(ps.PlatformServiceError):
                ps.recover_legacy_migration(self.new, action=action)
        self.assertEqual(self.original, self.journal.read_bytes())
        self.assertEqual((self.new.data_dir / "oscam-emu.patch").read_bytes(), b"{}")

    def test_rejects_mixed_roots_traversal_wrong_target_and_active_move(self):
        for field, value in (("source", str(self.new.install_dir / "config.json")),
                             ("source", str(self.old.install_dir / ".." / "config.json")),
                             ("source", str(self.old.install_dir / "other.json")),
                             ("target", str(self.new.data_dir / "other.json")),
                             ("status", "pending"), ("sha256", "bad"), ("state", "active")):
            with self.subTest(field=field, value=value):
                data = json.loads(self.original)
                entry = data if field == "state" else data["items"][0]
                entry[field] = value
                raw = json.dumps(data).encode()
                self.journal.write_bytes(raw)
                with self.assertRaises(ps.PlatformServiceError):
                    ps.migrate_legacy_files(self.new)
                self.assertEqual(self.journal.read_bytes(), raw)

    def test_windows_drive_change_and_invalid_paths(self):
        rel = PureWindowsPath("config.json")
        old = PureWindowsPath(r"C:\Users\Example\Downloads\Old Manager")
        self.assertEqual(ps._completed_source_root(str(old / rel), rel), old)
        for source in (r"C:config.json", r"C:\old\..\config.json", r"C:\old:stream\config.json",
                       r"\\server\share\config.json", r"\\?\C:\old\config.json", "config.json"):
            self.assertIsNone(ps._completed_source_root(source, rel))

    def test_original_root_still_resumes_active_journal(self):
        data = json.loads(self.original)
        data["state"] = "active"
        self.journal.write_text(json.dumps(data))
        self.new.install_dir.rename(self.old.install_dir)
        ps.migrate_legacy_files(self.old)
        self.assertEqual(json.loads(self.journal.read_bytes())["state"], "completed")
