import os
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from patch_names import NAMES, CHOICE, LEGACY, active
from paths import patch_target_directory
from portable_patch_files import copy_patch, zip_patch_file
from workflow_comparison import publish_active


def payload(v):
    return (f"patch version: 2.26.12-12099-{v} (abcdef12)\n\n"
            "diff --git a/test b/test\n--- a/test\n+++ b/test\n@@ -1 +1 @@\n-a\n+b\n").encode()


class Outputs(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        out = self.root / "output"
        out.mkdir()
        self.profile = SimpleNamespace(install_dir=self.root, output_dir=out, patch_file=out/LEGACY,
            patch_zip=out/"oscam-emu.zip", backup_dir=self.root/"backup", data_dir=self.root/"portable")
        self.owner = SimpleNamespace(active_patch_name=NAMES[802])
        for version in NAMES:
            publish_active(self.profile, payload(version), emu=version)

    def test_isolated_backups_and_zip(self):
        p = self.profile
        self.assertFalse(p.patch_file.exists())
        with self.assertRaises(ValueError):
            active(p, None)
        for v in NAMES:
            self.owner.active_patch_name = NAMES[v]
            with ZipFile(zip_patch_file(p, owner=self.owner)) as z:
                self.assertEqual(z.namelist(), [NAMES[v]])
                self.assertEqual(z.read(NAMES[v]), payload(v))
            target, saved = publish_active(p, payload(v)+b"\n", emu=v)
            self.assertEqual(saved.read_bytes(), payload(v))
            self.assertEqual(target.name, NAMES[v])
        for v in NAMES:
            self.assertEqual((p.output_dir/NAMES[v]).read_bytes(), payload(v)+b"\n")
        self.assertEqual(len(list(p.output_dir.glob("*.patch.auto.*.bak"))), 2)

    def test_targets(self):
        for tool, key, folder in (
            ("S3_speedy","s3_speedy_custom_path","support/patches"),
            ("S3_gorgone","s3_custom_path","s3/support/patches"),
            ("S3_NCamBonecrew","ncam_custom_path","s3_ncam_bonecrew/support/patches"),
            ("S4","s4_custom_path","simplebuild4/data/patches")):
            root = self.root / tool
            dest = root / folder
            cfg = {key:tool}
            with self.assertRaises(FileNotFoundError):
                copy_patch(cfg,tool,self.profile,owner=self.owner)
            self.assertFalse(root.exists())
            dest.mkdir(parents=True)
            self.assertEqual(patch_target_directory({key:str(dest.parent.parent)},tool,self.profile),dest)
            old = dest/LEGACY
            old.write_bytes(b"old")
            path, saved, _ = copy_patch(cfg,tool,self.profile,owner=self.owner,backup=False,confirm=lambda *a:True)
            self.assertEqual(path,old)
            self.assertEqual(saved.read_bytes(),b"old")
            self.assertEqual(path.read_bytes(),payload(802))
            old.unlink()
            (dest/NAMES[803]).write_bytes(b"keep")
            with self.assertRaises(FileExistsError):
                copy_patch(cfg,tool,self.profile,owner=self.owner)
            self.assertFalse((dest/NAMES[802]).exists())
            self.assertFalse(old.exists())
            self.assertEqual((dest/NAMES[803]).read_bytes(),b"keep")

    def test_unsafe_and_ambiguous(self):
        for v in (803,804,"../802"):
            with self.assertRaises(ValueError):
                publish_active(self.profile,payload(802),emu=v)
        for path in ("s3/support/patches","support/patches"):
            (self.root/path).mkdir(parents=True)
        for cfg in ({},{"s3_custom_path":"."},{"s3_custom_path":"../missing"}):
            with self.assertRaises(ValueError):
                copy_patch(cfg,"s3",self.profile,owner=self.owner)
        with self.assertRaises(ValueError):
            copy_patch({"s3_custom_path":"s3"},"s3",self.profile,
                       owner=SimpleNamespace(active_patch_name="../test.patch"))

    def test_failed_backup(self):
        dest=self.root/"support/patches"
        dest.mkdir(parents=True)
        old=dest/LEGACY
        old.write_bytes(b"original")
        with patch("portable_patch_files.atomic_write_bytes",side_effect=OSError("backup")):
            with self.assertRaises(OSError):
                copy_patch({"s3_custom_path":"."},"s3",self.profile,owner=self.owner,confirm=lambda *a:True)
        self.assertEqual(old.read_bytes(),b"original")

    def test_symlink(self):
        old=self.root/LEGACY
        try:
            old.symlink_to(self.profile.output_dir/NAMES[802])
        except OSError as exc:
            self.skipTest(str(exc))
        with self.assertRaises(PermissionError):
            copy_patch({"s3_patch_path":"."},"s3",self.profile,owner=self.owner)

    def test_languages(self):
        from renew_status_dialog import create_dialog_text
        from patch_rotation import notice
        self.assertEqual(set(CHOICE),set("de en tr gr es pt it pl".split()))
        for lang,title in CHOICE.items():
            self.assertTrue(title)
            for name in NAMES.values():
                self.assertIn(name,create_dialog_text(lang)[7])
                self.assertIn(name,notice(lang,"saved",name))
