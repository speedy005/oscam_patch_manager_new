import ast
import unittest
from pathlib import Path
from sound_routing import (set_active_sound_manager, get_active_sound_manager,
                           safe_play, legacy_sound_name, effect_volume, linux_players)

ROOT = Path(__file__).resolve().parents[1]


class SoundRoutingTests(unittest.TestCase):
    def tearDown(self):
        set_active_sound_manager(None)

    def test_no_manager_is_silent(self):
        set_active_sound_manager(None)
        self.assertFalse(safe_play("complete.oga"))

    def test_shared_manager_receives_legacy_caller(self):
        class Manager:
            def __init__(self): self.events = []
            def play_legacy_name(self, name):
                self.events.append(name)
                return True
        manager = Manager()
        set_active_sound_manager(manager)
        self.assertIs(get_active_sound_manager(), manager)
        self.assertTrue(safe_play("complete.oga"))
        self.assertEqual(manager.events, ["complete.oga"])

    def test_name_mapping(self):
        expected = {"complete.oga": "success", "service-login.oga": "login",
                    "service-logout.oga": "logout", "dialog-error.oga": "error",
                    "dialog-warning.oga": "warning", "button-pressed.oga": "click",
                    "revision": "revision", "unknown": "info",
                    r"C:\\sounds\\complete.oga": "success"}
        for name, result in expected.items():
            self.assertEqual(legacy_sound_name(name), result)

    def test_click_gain_and_mute(self):
        self.assertAlmostEqual(effect_volume(.45, "click"), .9)
        self.assertEqual(effect_volume(.8, "click"), 1)
        self.assertEqual(effect_volume(0, "click"), 0)
        self.assertEqual(effect_volume(.45, "success"), .45)

    def test_fallback_only_local_known_players(self):
        calls = []
        def available(name):
            calls.append(name)
            return "/usr/bin/" + name if name != "pw-play" else None
        self.assertEqual(linux_players(available), ["/usr/bin/paplay", "/usr/bin/aplay"])
        self.assertEqual(calls, ["paplay", "pw-play", "aplay"])

    def test_shared_imports_and_registration(self):
        for file in ("gui.py", "gui_support.py", "workers.py"):
            tree = ast.parse((ROOT / file).read_text(encoding="utf-8"))
            self.assertTrue(any(isinstance(node, ast.ImportFrom)
                and node.module == "sound_routing"
                and any(alias.name == "safe_play" for alias in node.names)
                for node in ast.walk(tree)), file)
        tree = ast.parse((ROOT / "gui.py").read_text(encoding="utf-8"))
        self.assertTrue(any(isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "set_active_sound_manager"
            for node in ast.walk(tree)))

    def test_old_sound_manager_classes_are_not_duplicated(self):
        for file in ("gui_helpers.py", "gui_support.py"):
            tree = ast.parse((ROOT / file).read_text(encoding="utf-8"))
            self.assertFalse(any(isinstance(node, ast.ClassDef)
                and node.name == "SystemSoundManager" for node in ast.walk(tree)), file)
