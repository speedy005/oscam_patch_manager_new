import ast
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from local_git_diagnostics import inspect_local_git, describe, button_label, online_details
from oscam_revision import RevisionResult


class LocalGitDiagnosticsTests(unittest.TestCase):
    def test_missing_and_non_repository_paths(self):
        with tempfile.TemporaryDirectory() as path:
            root = Path(path)
            absent = root / "not_here"
            self.assertEqual(inspect_local_git("git", absent).state, "missing")
            self.assertFalse(absent.exists())
            self.assertEqual(inspect_local_git("git", root).state, "not_repository")
            (root / "plain.txt").write_text("example")
            self.assertEqual(inspect_local_git("git", root / "plain.txt").state, "not_directory")
            self.assertEqual(inspect_local_git("git", root).state, "not_repository")

    def test_git_missing_or_error(self):
        with tempfile.TemporaryDirectory() as path:
            root = Path(path)
            (root / ".git").mkdir()
            self.assertEqual(inspect_local_git(None, root).state, "no_git")
            with patch("local_git_diagnostics.local_revision", side_effect=ValueError("error")):
                self.assertEqual(inspect_local_git("git", root).state, "unreadable")

    @unittest.skipUnless(shutil.which("git"), "Git not installed")
    def test_valid_head_and_no_modification(self):
        with tempfile.TemporaryDirectory() as path:
            root = Path(path)
            def run(*args):
                return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()
            run("init", "--quiet")
            self.assertEqual(inspect_local_git(shutil.which("git"), root).state, "unreadable")
            (root / "example.txt").write_text("first")
            run("add", "example.txt")
            run("-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                "-c", "commit.gpgsign=false", "commit", "-qm", "test")
            expected = run("rev-parse", "HEAD")
            (root / "example.txt").write_text("modified")
            before = (root / ".git" / "index").read_bytes()
            result = inspect_local_git(shutil.which("git"), root)
            self.assertEqual(result.state, "readable")
            self.assertEqual(result.head, expected)
            self.assertEqual(result.tree, run("rev-parse", "HEAD^{tree}"))
            self.assertEqual((root / ".git" / "index").read_bytes(), before)
            self.assertEqual((root / "example.txt").read_text(), "modified")
            self.assertEqual(run("rev-parse", "HEAD"), expected)

    def test_localizations(self):
        for lang in ("de", "en", "it", "pl", "tr", "gr", "el"):
            with tempfile.TemporaryDirectory() as path:
                absent = Path(path) / "missing"
                result = inspect_local_git("git", absent)
                self.assertIn(str(absent), describe(result, absent, lang))
                self.assertTrue(button_label(lang))

    def test_online_heads_and_pending_status(self):
        a, b = "a"*40, "b"*40
        result = RevisionResult("local", remote_rev="12091", remote=a, heads=(a, a))
        text = online_details(result, "de")
        self.assertIn("Streamboard: " + a, text)
        self.assertIn("Speedy OSCam Git: " + a, text)
        self.assertIn("Online-Basis: r12091", text)
        self.assertNotIn(a, online_details(result, "de", pending=True))
        self.assertNotIn("12091", online_details(result, "de", pending=True))
        mismatch = RevisionResult("sync_pending", heads=(a, b))
        text = online_details(mismatch, "de")
        self.assertIn("Streamboard: " + a, text)
        self.assertIn("Speedy OSCam Git: " + b, text)
        self.assertIn("Online-Basis: Nicht geprüft", text)
        self.assertNotIn("Streamboard:", online_details(RevisionResult("invalid", heads=("bad", b)), "de"))

    def test_diagnostics_button_only_inspects(self):
        tree = ast.parse((Path(__file__).resolve().parents[1] / "gui_layout.py").read_text(encoding="utf-8-sig"))
        method = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)
                      and n.name == "_choose_patch_create_mode")
        block = next(n for n in ast.walk(method) if isinstance(n, ast.If)
                     and ast.unparse(n.test) == "clicked is diagnostics")
        calls = {ast.unparse(n.func) for n in ast.walk(block) if isinstance(n, ast.Call)}
        self.assertEqual(calls, {"closing", "show_local_git_diagnostics"})
        self.assertIsInstance(block.body[-1], ast.Return)
