import ast
import unittest
from pathlib import Path
from control_center_view import (font_roles, columns_for_width, fitted_dimensions,
                                 preferred_dimensions)
from help_content import TOPICS

ROOT = Path(__file__).resolve().parents[1]


class ControlCenterViewTests(unittest.TestCase):
    def test_default_and_zoom(self):
        for size in (12, 16, 24):
            roles = font_roles(size)
            self.assertEqual(roles["body"], size)
            self.assertTrue(all(v >= size for v in roles.values()))
        self.assertEqual(font_roles(None)["body"], 16)
        self.assertEqual(font_roles(999)["body"], 24)

    def test_fit_and_restore(self):
        self.assertEqual(preferred_dimensions(None, -1), (1120, 820))
        self.assertEqual(preferred_dimensions(1600, 900), (1600, 900))
        self.assertEqual(fitted_dimensions(1600, 900, 1024, 600), (992, 528))
        self.assertEqual(fitted_dimensions(1600, 900, 1920, 1080), (1600, 900))

    def test_columns_adapt(self):
        self.assertEqual(columns_for_width(500, 24), (1, 1))
        self.assertEqual(columns_for_width(1800, 16), (3, 4))
        for width in (750, 1050, 1400):
            self.assertTrue(all(x >= y for x, y in zip(columns_for_width(width, 12),
                                                       columns_for_width(width, 24))))

    def test_settings_and_controls_wired(self):
        code = (ROOT / "cyber_center.py").read_text(encoding="utf-8")
        ast.parse(code)
        for snippet in ('"cyber_center/window_size"', '"cyber_center/font_pt"',
                        '"cyber_center/maximized"', 'self.finished.connect(self._save_view_preferences)',
                        'self.font_smaller.clicked.connect', 'self.font_larger.clicked.connect',
                        'self.font_reset.clicked.connect', 'columns_for_width(width, self._font_pt)',
                        'self.body.setStyleSheet', 'self.resize(*size)'):
            self.assertIn(snippet, code)
        self.assertNotRegex(code, r"font-size: \d+(?:px|pt)")

    def test_toolbar_and_translations(self):
        code = (ROOT / "gui.py").read_text(encoding="utf-8")
        ast.parse(code)
        self.assertNotIn("ai_assistant", code)
        self.assertIn("            patch_diff_button,\n            achievement_button,\n            self.help_button,", code)
        self.assertIn("console_tools = FlowLayout(margin=0, spacing=8)", code)
        self.assertIn("for tool_button in tool_buttons[:5]:", code)
        self.assertIn("for tool_button in tool_buttons[5:]:", code)
        self.assertIn("console_tools.addWidget(console_group)", code)
        self.assertNotIn("ai_assistant_button", (ROOT / "translations.py").read_text(encoding="utf-8"))

    def test_help_updated_in_all_locales(self):
        for lang, entries in TOPICS.items():
            body = entries[-1][1]
            # The relevant extra-features article is located by its new zoom controls.
            self.assertTrue(any("A−" in text and "A+" in text for _, text in entries), lang)
            for _, text in entries:
                self.assertNotIn("AI assistant", text)
                self.assertNotIn("KI-Assistent", text)
