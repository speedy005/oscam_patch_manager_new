"""Offline regression tests for managed checkout paths."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import paths
from platform_services import AppPaths

GIT = shutil.which("git")


class PlatformWorkspaces(unittest.TestCase):
    def test_profile_roots(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td).resolve()
            for system, env, data in (
                ("Windows", {"LOCALAPPDATA": str(root / "Local"), "APPDATA": str(root / "Roaming")}, "Local"),
                ("Linux", {"XDG_DATA_HOME": str(root / "Linux")}, "Linux"),
                ("Linux", {"WSL_DISTRO_NAME": "Ubuntu", "XDG_DATA_HOME": str(root / "WSL")}, "WSL"),
            ):
                profile = AppPaths.discover(root / "program", system=system, environ=env, home=root)
                self.assertEqual(profile.workspace_dir, root / data / "OSCamPatchManager" / "workspaces")
                self.assertFalse(profile.workspace_dir.exists())

    def test_foreign_paths_not_created_relative_to_program(self):
        invalid = ["/mnt/d/checkouts/test", "C:checkout"] if os.name == "nt" else [r"D:\old\checkout", r"\\server\share"]
        for value in invalid:
            with self.assertRaises(ValueError):
                paths.workspace_path(value)


@unittest.skipUnless(GIT, "Git required")
class ManagedWorkspaces(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="git project ")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.remote = self.root / "source"
        self.remote.mkdir()
        self.target = self.root / "managed" / "älterer Checkout"
        git = patch.object(paths, "find_git_executable", return_value=GIT)
        git.start()
        self.addCleanup(git.stop)
        self.git("init", "-q", "--template=")
        (self.remote / "tracked").write_bytes(b"old")
        self.git("add", "tracked")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "base")

    def git(self, *args):
        return subprocess.check_output([GIT, *args], cwd=self.remote, env=paths.workspace_git_env())

    def ensure(self):
        return paths.ensure_git_repository(self.target, str(self.remote), log=lambda *_: None)

    def test_missing_empty_and_dirty_existing(self):
        for name in ("missing", "empty"):
            self.target = self.root / "Folder with spaces" / name
            if name == "empty":
                self.target.mkdir(parents=True)
            with patch.dict(os.environ, {"GIT_DIR": str(self.remote / ".git"), "GIT_WORK_TREE": str(self.remote)}):
                self.ensure()
            self.assertEqual((self.target / "tracked").read_bytes(), b"old")
            (self.target / "tracked").write_bytes(b"changed")
            (self.target / "mine").write_bytes(b"local")
            self.ensure()
            self.assertEqual((self.target / "tracked").read_bytes(), b"changed")
            self.assertEqual((self.target / "mine").read_bytes(), b"local")

    def test_linked_worktree_and_older_checkout(self):
        self.target.parent.mkdir()
        self.git("worktree", "add", "-q", "--detach", str(self.target), "HEAD")
        gitfile = self.target / ".git"
        previous = gitfile.read_bytes()
        self.ensure()
        self.assertEqual(gitfile.read_bytes(), previous)

    def test_failed_or_concurrent_clone_preserves_user_files(self):
        self.target.mkdir(parents=True)
        mine = self.target / "mine"
        with self.assertRaises(RuntimeError):
            with paths.staged_git_clone(self.target):
                mine.write_bytes(b"local")
                raise RuntimeError("interrupted")
        with self.assertRaises(RuntimeError):
            self.ensure()
        self.assertEqual(mine.read_bytes(), b"local")

    def test_new_file_during_successful_clone_blocks_install(self):
        self.target.mkdir(parents=True)
        mine = self.target / "mine"
        with self.assertRaises(OSError):
            with paths.staged_git_clone(self.target) as clone:
                self.git("clone", "-q", "--", str(self.remote), clone)
                mine.write_bytes(b"keep")
        self.assertEqual(mine.read_bytes(), b"keep")

    def test_directory_link_is_not_a_clone_target(self):
        self.target.parent.mkdir()
        try:
            self.target.symlink_to(self.remote, target_is_directory=True)
        except OSError as exc:
            self.skipTest(str(exc))
        with self.assertRaises(RuntimeError):
            self.ensure()
        self.assertTrue(self.target.is_symlink())
