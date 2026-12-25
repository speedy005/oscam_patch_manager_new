import ast
import unittest
from pathlib import Path
from help_view_settings import (DEFAULT_FONT_PT, MIN_FONT_PT, MAX_FONT_PT,
                                FONT_LABELS, HelpViewPreferences, font_size,
                                read_preferences, write_preferences, fitted_size, screen_limits)

ROOT = Path(__file__).resolve().parents[1]


class FakeSettings:
    def __init__(self, values=None):
        self.values = dict(values or {})
        self.synced = False

    def value(self, key, default=None):
        return self.values.get(key, default)

    def setValue(self, key, value):
        self.values[key] = value

    def sync(self):
        self.synced = True


class HelpViewSettingsTests(unittest.TestCase):
    def test_new_defaults_are_larger(self):
        self.assertEqual(read_preferences(FakeSettings()), HelpViewPreferences())
        self.assertEqual(DEFAULT_FONT_PT, 16)

    def test_round_trip_persists_size_maximize_and_font(self):
        settings = FakeSettings({"window/width": 777})
        saved = HelpViewPreferences(1500, 900, True, 21)
        write_preferences(settings, saved)
        self.assertTrue(settings.synced)
        self.assertEqual(read_preferences(settings), saved)
        self.assertEqual(settings.values["window/width"], 777)

    def test_native_string_values(self):
        settings = FakeSettings({"help_center/width": "1400",
                                 "help_center/height": "850",
                                 "help_center/maximized": "false",
                                 "help_center/font_pt": "19"})
        self.assertEqual(read_preferences(settings), HelpViewPreferences(1400, 850, False, 19))
        settings.values["help_center/maximized"] = "true"
        self.assertTrue(read_preferences(settings).maximized)

    def test_invalid_values_safe(self):
        settings = FakeSettings({"help_center/width": "oops",
                                 "help_center/height": -300,
                                 "help_center/maximized": "maybe",
                                 "help_center/font_pt": [3]})
        self.assertEqual(read_preferences(settings), HelpViewPreferences())

    def test_font_range(self):
        for value, expected in ((-100, MIN_FONT_PT), (100, MAX_FONT_PT),
                                (None, DEFAULT_FONT_PT), (18, 18),
                                (True, DEFAULT_FONT_PT)):
            self.assertEqual(font_size(value), expected)

    def test_restore_normal_window(self):
        self.assertEqual(fitted_size(HelpViewPreferences(1450, 900), 1920, 1080), (1450, 900))

    def test_restore_on_small_screen(self):
        preferred = HelpViewPreferences(1800, 1000)
        self.assertEqual(fitted_size(preferred, 1024, 600), screen_limits(1024, 600))
        self.assertEqual(preferred.width, 1800)
        self.assertEqual(preferred.height, 1000)

    def test_tiny_screen_never_exceeds_available(self):
        self.assertEqual(fitted_size(HelpViewPreferences(), 320, 240), (288, 168))

    def test_zoom_labels_in_all_six_languages(self):
        self.assertEqual(set(FONT_LABELS), {"de","en","gr","it","pl","tr"})
        self.assertTrue(all(len(item) == 4 and all(item) for item in FONT_LABELS.values()))

    def test_dialog_wiring(self):
        code = (ROOT / "help_center.py").read_text(encoding="utf-8")
        ast.parse(code)
        for snippet in ("self.finished.connect(self._save_view_preferences)",
                        "Qt.WindowType.WindowMaximizeButtonHint",
                        "Qt.WindowState.WindowMaximized",
                        "self.font_larger.clicked.connect",
                        "self.font_smaller.clicked.connect",
                        "self.font_reset.clicked.connect",
                        "read_preferences(self._view_settings)",
                        "write_preferences(self._view_settings",
                        "self.body.setReadOnly(True)"):
            self.assertIn(snippet, code)
