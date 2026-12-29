import ast
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from patch_repository import PRESETS, active_source, save_source, source_labels


class SourcePreferenceTests(unittest.TestCase):
    def test_previous_sources_and_custom_url(self):
        self.assertEqual(PRESETS, ("https://github.com/oscam-mirror/oscam-emu.git",
                                   "https://github.com/speedy005/Oscam-emu.git",
                                   "https://github.com/speedy005/oscam-emu-new.git",
                                   "https://github.com/speedy005/oscam-emu-803.git"))
        self.assertEqual(active_source(SimpleNamespace(), {}), PRESETS[0])
        for url in (*PRESETS, "https://example.invalid/custom.git"):
            self.assertEqual(active_source(SimpleNamespace(), {"emu_repo_url":url}), url)

    def test_save_reload_and_clear_old_revision_without_git(self):
        owner = SimpleNamespace(selected_emu_commit="a"*40, selected_emu_repo_branch="other")
        settings = {}
        def save(changes, **kwargs):
            settings.update(changes)
            return True
        old = {"emu_repo_url":PRESETS[1], "emu_branch":"other"}
        with patch.dict(sys.modules, {"config_manager": SimpleNamespace(save_config=save)}), \
                patch("subprocess.Popen", side_effect=AssertionError):
            self.assertTrue(save_source(owner, PRESETS[2], old))
        self.assertIsNone(owner.selected_emu_commit)
        self.assertEqual(owner.selected_emu_repo_branch, "master")
        self.assertEqual(active_source(SimpleNamespace(current_config=settings), old), PRESETS[2])

    def test_failed_save_keeps_selection(self):
        owner = SimpleNamespace(selected_emu_repo_url=PRESETS[0], selected_emu_commit="a"*40)
        with patch.dict(sys.modules, {"config_manager": SimpleNamespace(save_config=Mock(return_value=False))}):
            self.assertFalse(save_source(owner, PRESETS[2], {}))
        self.assertEqual(owner.selected_emu_repo_url, PRESETS[0])
        self.assertEqual(owner.selected_emu_commit, "a"*40)

    def test_eight_languages_and_both_dialogs(self):
        self.assertEqual(len({source_labels(lang) for lang in ("de","en","it","pl","tr","gr","es","pt")}), 8)
        self.assertEqual(source_labels("el"), source_labels("gr"))
        for file in ("gui_layout.py","renew_status_dialog.py"):
            code = ast.parse((Path(__file__).resolve().parents[1] / file).read_bytes())
            self.assertTrue(any(isinstance(n, ast.Call) and ast.unparse(n.func) == "add_source_selector"
                                for n in ast.walk(code)))
