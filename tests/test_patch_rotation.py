import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import platform_services
from patch_rotation import publish_named
from oscam_patch_qa import replace_candidate, snapshot


class Rotation(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.log = []
        self.target, _ = self.save(b"old")
        _, self.old = self.save(b"current")

    def save(self, data):
        return publish_named(self.root, data, lang="de",
                             log=lambda text, level: self.log.append(text))

    def test_change_and_repeat(self):
        extra = ["other.patch", "oscam-emu.patch.alt", "oscam-emu.zip", "manual.bak",
                 "oscam-emu.patch." + "a"*64 + ".bak",
                 "oscam-emu.patch." + hashlib.sha256(b"mine").hexdigest() + ".bak"]
        for name in extra:
            (self.root / name).write_bytes(b"mine")
        _, new = self.save(b"next")
        self.assertEqual(new.read_bytes(), b"current")
        self.assertFalse(self.old.exists())
        self.assertIn(hashlib.sha256(b"current").hexdigest(), new.name)
        self.assertIsNone(self.save(b"next")[1])
        self.assertEqual(list(self.root.glob("*.auto.*.bak")), [new])
        for name in extra:
            self.assertEqual((self.root / name).read_bytes(), b"mine")
        self.assertIn("Alte Sicherung entfernt · " + str(self.old), self.log)

    def test_legacy(self):
        data = (b"patch version: 2.26.12-12096-802 (aaaaaaaa)\npatch date: 2026-12-27\n"
                b"patch modified by TEST (27/12/2026)\npatch base commit: " + b"a"*40 +
                b"\npatch target commit: " + b"b"*40 + b"\npatch streamboard url: test\n"
                b"patch emu repository url: test\npatch emu branch: master\n\ndiff --git a/x b/x\n")
        old = self.root / ("oscam-emu.patch." + hashlib.sha256(data).hexdigest() + ".bak")
        old.write_bytes(data)
        self.save(b"new")
        self.assertFalse(old.exists())

    def test_corrupt_backup(self):
        def corrupt(path, data, **kw):
            path.write_bytes(b"corrupt")
        with patch("platform_services.atomic_write_bytes", corrupt), self.assertRaises(OSError):
            self.save(b"new")
        self.assertEqual(self.old.read_bytes(), b"old")
        self.assertEqual(self.target.read_bytes(), b"current")

    def test_failed_publication(self):
        write = platform_services.atomic_write_bytes

        def fail(path, data, **kw):
            if path == self.target:
                raise PermissionError(path)
            write(path, data, **kw)
        with patch("platform_services.atomic_write_bytes", fail), self.assertRaises(OSError):
            self.save(b"new")
        self.assertEqual(self.old.read_bytes(), b"old")
        self.assertEqual(self.target.read_bytes(), b"current")
        self.save(b"next")
        self.assertFalse(self.old.exists())

    def test_locked_backup(self):
        original = Path.unlink

        def locked(path, *args, **kwargs):
            if path == self.old:
                raise PermissionError(path)
            return original(path, *args, **kwargs)
        with patch.object(Path, "unlink", locked):
            _, new = self.save(b"new")
        self.assertEqual(self.old.read_bytes(), b"old")
        self.assertEqual(new.read_bytes(), b"current")
        self.assertTrue(any("Beibehalten" in line for line in self.log))
        self.save(b"last")
        self.assertFalse(self.old.exists())

    def test_hardlink(self):
        other = self.root / "manual"
        try:
            other.hardlink_to(self.old)
        except OSError:
            self.skipTest("hard links unavailable")
        self.save(b"new")
        self.assertEqual(self.old.read_bytes(), other.read_bytes())

    def test_qa_guard(self):
        staged = self.root / "trial"
        staged.write_bytes(b"new")
        alt = self.root / "oscam-emu.patch.alt"
        alt.write_bytes(b"manual")
        args = (self.target, staged, b"new", snapshot(self.target), snapshot(alt), "de")
        self.target.write_bytes(b"changed")
        with self.assertRaises(RuntimeError):
            replace_candidate(*args)
        self.assertTrue(self.old.exists())
        self.target.write_bytes(b"current")
        _, new = replace_candidate(*args)
        self.assertEqual(new.read_bytes(), b"current")
        self.assertEqual(alt.read_bytes(), b"manual")
