import ast
from pathlib import Path
from types import SimpleNamespace
import unittest

from renew_status_dialog import renew_dialog_text, renew_status_text
from oscam_revision import RevisionResult

ROOT = Path(__file__).resolve().parents[1]


class RenewStatusTests(unittest.TestCase):
    def test_renew_opens_verified_chooser(self):
        tree = ast.parse((ROOT / "gui_layout.py").read_text(encoding="utf-8-sig"))
        callback = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)
                        and n.name == "callback_patch_renew")
        calls = {ast.unparse(n.func) for n in ast.walk(callback) if isinstance(n, ast.Call)}
        self.assertEqual(calls, {"self._choose_patch_create_mode"})
        self.assertIn("renewal=True", ast.unparse(callback))

    def test_status_uses_cached_result_only(self):
        sha = "a" * 40
        result = RevisionResult("local", remote=sha, remote_rev="12091", heads=(sha, sha))
        owner = SimpleNamespace(LANG="de", _oscam_revision_result=result)
        self.assertIn("r12091", renew_status_text(owner))
        self.assertIn("keine neue Online-Prüfung", renew_status_text(owner))
        owner._oscam_revision_refresh_pending = True
        self.assertNotIn("r12091", renew_status_text(owner))

    def test_languages(self):
        for lang in ("de", "en", "it", "pl", "tr", "el", "gr"):
            self.assertTrue(all(renew_dialog_text(lang)))

    def test_classic_disabled(self):
        tree = ast.parse((ROOT / "renew_status_dialog.py").read_text(encoding="utf-8-sig"))
        disabled = [n for n in ast.walk(tree) if isinstance(n, ast.Call)
                    and ast.unparse(n.func) == "classic_button.setEnabled"]
        self.assertEqual(len(disabled), 1)
        self.assertIs(disabled[0].args[0].value, False)
