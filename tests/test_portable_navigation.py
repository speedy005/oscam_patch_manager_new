import ast
from dataclasses import replace
from pathlib import Path
import tempfile
import unittest

from local_git_diagnostics import LocalGitResult, program_head_comparison
from oscam_revision import RevisionResult
from portable_navigation import existing_directory, navigation_text


ROOT = Path(__file__).resolve().parents[1]


class PortableNavigationTests(unittest.TestCase):
    def test_existing_directory_no_creation_or_cwd_fallback(self):
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            self.assertEqual(existing_directory(folder), folder.resolve())
            self.assertIsNone(existing_directory(folder / "missing"))
            self.assertFalse((folder / "missing").exists())
            (folder / "file.txt").write_text("example")
            self.assertIsNone(existing_directory(folder / "file.txt"))
            self.assertIsNone(existing_directory("."))
            self.assertIsNone(existing_directory(None))

    def test_independent_comparison(self):
        sha = "a" * 40
        local = LocalGitResult("readable", sha, "b" * 40)
        online = RevisionResult("local", remote=sha, remote_rev="12091", heads=(sha, sha))
        self.assertIn("Commit stimmt überein", program_head_comparison(local, online, "de"))
        self.assertIn("Commit unterscheidet sich", program_head_comparison(replace(local, head="b"*40), online, "de"))
        self.assertIn("nicht möglich", program_head_comparison(local, online, "de", pending=True))
        self.assertIn("nicht möglich", program_head_comparison(local, replace(online, heads=()), "de"))
        self.assertIn("nicht möglich", program_head_comparison(local, replace(online, state="network"), "de"))
        self.assertIn("nicht möglich", program_head_comparison(LocalGitResult("missing"), online, "de"))

    def test_language_labels(self):
        for lang in ("de", "en", "it", "pl", "tr", "gr", "el"):
            self.assertTrue(all(navigation_text(lang)))

    def test_program_navigation_calls_do_not_reconfigure_work_directory(self):
        tree = ast.parse((ROOT / "gui_actions.py").read_text(encoding="utf-8-sig"))
        method = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)
                      and n.name == "init_button_signals")
        portable = next(n for n in ast.walk(method) if isinstance(n, ast.FunctionDef)
                        and n.name == "show_portable_folder")
        calls = {ast.unparse(n.func) for n in ast.walk(portable) if isinstance(n, ast.Call)}
        self.assertNotIn("save_config", calls)
        self.assertIn("open_existing_directory", calls)
        self.assertIn("self.app_paths.workspace_dir / folder", ast.unparse(portable))
