import os
import shutil
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from application_services import ProjectBackupService, ProjectRestoreService
from paths import (AppPaths, checkout_exact, checkout_snapshot, patch_selection_start,
                   patch_target_directory, workspace_git_env)
from portable_patch_files import copy_patch, remove_output, zip_patch_file


class PortableFiles(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        home = Path(temp.name).resolve()
        env = patch.dict(os.environ, {k: str(home / k) for k in (
            "HOME", "XDG_DATA_HOME", "XDG_CONFIG_HOME", "XDG_CACHE_HOME", "APPDATA", "LOCALAPPDATA")})
        env.start()
        self.addCleanup(env.stop)
        self.root = home / "Program files"
        self.root.mkdir()
        self.p = AppPaths.discover(self.root)
        self.p.ensure_user_dirs()
        self.owner = SimpleNamespace(selected_streamboard_commit="a"*40, selected_emu_commit="b"*40)
        self.data = ("patch version: 2.26.12-12100-802 (90a6f65a)\npatch base commit: " + "a"*40 + "\npatch target commit: " + "b"*40 +
                     "\ndiff --git a/test b/test\n").encode()
        self.p.patch_file.write_bytes(self.data)

    def test_targets_and_archives(self):
        cfg = {"s3_patch_path": "one", "s3_speedy_patch_path": "two",
               "ncam_patch_path": str(self.root / "three"), "s4_patch_path": "four"}
        for target, name in zip(("s3", "s3-speedy", "ncam", "s4"), ("one", "two", "three", "four")):
            folder = self.root / name
            folder.mkdir()
            path = folder / self.p.patch_file.name
            path.write_bytes(b"old")
            previous = path.with_name(path.name + (".alt" if target.startswith("s3") else ".bak"))
            previous.write_bytes(b"keep")
            dest, saved, _ = copy_patch(cfg, target, self.p, owner=self.owner, confirm=lambda *args:True)
            self.assertEqual(dest, path)
            self.assertEqual(dest.read_bytes(), self.data)
            self.assertEqual(saved.read_bytes(), b"old")
            self.assertEqual(previous.read_bytes(), b"keep")
        cfg["s3_repository_name"] = "S3-Speedy"
        self.assertEqual(patch_target_directory(cfg, "s3", self.p), self.root / "two")
        with zipfile.ZipFile(zip_patch_file(self.p, owner=self.owner)) as archive:
            self.assertEqual(archive.namelist(), [self.p.patch_file.name])
            self.assertEqual(archive.read(self.p.patch_file.name), self.data)

    def test_profiles(self):
        for system, env in (("Windows", {}), ("Linux", {}), ("Linux", {"WSL_DISTRO_NAME": "Test"})):
            profile = AppPaths.discover(self.root, system=system, environ=env, home=self.root.parent)
            self.assertEqual(profile.output_dir, self.root / "portable" / "output")
            self.assertEqual(patch_selection_start(profile.data_dir, profile), str(profile.output_dir))
            self.assertEqual(patch_target_directory({"s3_patch_path": "mine"}, "s3", profile),
                             self.root / "mine")

    def test_stale_patch(self):
        for attr in vars(self.owner):
            with patch.object(self.owner, attr, "c"*40):
                with self.assertRaises(ValueError):
                    copy_patch({}, "s3", self.p, owner=self.owner)
                with self.assertRaises(ValueError):
                    zip_patch_file(self.p, owner=self.owner)
        self.assertFalse(self.p.patch_zip.exists())

    def test_only_outputs(self):
        zip_patch_file(self.p)
        for path in (self.p.output_dir / "my.patch", self.p.output_dir / "oscam-emu.patch.alt",
                     self.p.workspace_dir / ".git" / "HEAD", self.p.backup_dir / self.p.patch_file.name,
                     self.p.github_config_file, self.root / "main.py"):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"keep")
            with self.assertRaises(PermissionError):
                remove_output(path, self.p)
            self.assertEqual(path.read_bytes(), b"keep")
        for path in (self.p.patch_file, self.p.patch_zip):
            remove_output(path, self.p)
            self.assertFalse(path.exists())

    def test_links(self):
        os.link(self.p.patch_file, self.root / "protected")
        with self.assertRaises(PermissionError):
            remove_output(self.p.patch_file, self.p)
        self.assertEqual(self.p.patch_file.read_bytes(), self.data)

    def test_symlinks(self):
        try:
            self.p.patch_zip.symlink_to(self.p.patch_file)
        except OSError as exc:
            self.skipTest(str(exc))
        with self.assertRaises(PermissionError):
            remove_output(self.p.patch_zip, self.p)
        with self.assertRaises(PermissionError):
            zip_patch_file(self.p)
        self.assertTrue(self.p.patch_zip.is_symlink())

    def test_backup_restore(self):
        sample = self.root / "sample.txt"
        sample.write_bytes(b"original")
        backup = ProjectBackupService()
        plan = backup.preview(self.root)
        backup.create(self.root, plan["confirmation_token"])
        archive = Path(plan["destination"])
        with zipfile.ZipFile(archive) as z:
            self.assertFalse(any(n.startswith("portable/") for n in z.namelist()))
        sample.write_bytes(b"new")
        restore = ProjectRestoreService()
        names = [sample.name]
        token = restore.preview(self.root, archive, names)["confirmation_token"]
        restore.apply(self.root, archive, names, token)
        self.assertEqual(sample.read_bytes(), b"original")
        self.assertEqual(self.p.patch_file.read_bytes(), self.data)

    @unittest.skipUnless(shutil.which("git"), "git")
    def test_real_revision_switch(self):
        folder = self.p.workspace_dir

        def run(args, timeout=30):
            return subprocess.check_output(["git", "-c", "user.name=Test", "-c",
                                            "user.email=test@example.invalid", *args],
                                           cwd=folder, env=workspace_git_env(), timeout=timeout,
                                           stderr=subprocess.PIPE, text=True).strip()

        run(["init", "-q"])
        file = folder / "tracked"
        file.write_bytes(b"one")
        run(["add", "."])
        run(["commit", "-qm", "one"])
        first = checkout_snapshot(run, folder)
        file.write_bytes(b"two")
        extra = folder / "second"
        extra.write_bytes(b"two")
        run(["add", "."])
        run(["commit", "-qm", "two"])
        second = checkout_snapshot(run, folder)
        checkout_exact(run, folder, second, first)
        self.assertFalse(extra.exists())
        self.assertEqual(file.read_bytes(), b"one")
        with self.assertRaises(RuntimeError):
            checkout_exact(run, folder, second, second)
        extra.write_bytes(b"mine")
        with self.assertRaises(RuntimeError):
            checkout_exact(run, folder, first, second)
        self.assertEqual(extra.read_bytes(), b"mine")
        extra.rename(folder.parent / "saved")
        checkout_exact(run, folder, first, second)
        self.assertEqual(file.read_bytes(), b"two")
        file.write_bytes(b"edited")
        with self.assertRaises(RuntimeError):
            checkout_exact(run, folder, second, first)
        self.assertEqual(file.read_bytes(), b"edited")
