import ast
import unittest
from pathlib import Path
from module_view_preferences import (module_font, store_module_font, font_key,
                                     scaled_inline_style, module_font_rules)

ROOT = Path(__file__).resolve().parents[1]
MODULES = ("system_dashboard", "cyber_terminal", "update_timemachine", "build_statistics",
           "smart_notifications", "backup_explorer", "startup_settings",
           "patch_compatibility_scanner", "patch_radar", "patch_doctor_dialog")


class Settings:
    def __init__(self):
        self.data = {}
        self.synced = False

    def value(self, key, default):
        return self.data.get(key, default)

    def setValue(self, key, value):
        self.data[key] = value

    def sync(self):
        self.synced = True


class ModuleViewTests(unittest.TestCase):
    def test_module_defaults_inherit_center_and_store_independently(self):
        settings = Settings()
        self.assertEqual(module_font(settings, "Dashboard"), 16)
        self.assertEqual(module_font(settings, "Dashboard", 19), 19)
        store_module_font(settings, "Dashboard", 21)
        self.assertEqual(module_font(settings, "Dashboard", 19), 21)
        self.assertEqual(module_font(settings, "Backup", 18), 18)
        self.assertTrue(settings.synced)
        self.assertTrue(font_key("Dashboard").startswith("cyber_center/modules/"))

    def test_font_range_and_invalid_values(self):
        settings = Settings()
        store_module_font(settings, "One", 90)
        self.assertEqual(module_font(settings, "One"), 24)
        settings.data[font_key("One")] = "invalid"
        self.assertEqual(module_font(settings, "One"), 16)
        store_module_font(settings, "One", -3)
        self.assertEqual(module_font(settings, "One"), 12)

    def test_legacy_inline_styles_preserve_colors_and_heading(self):
        self.assertEqual(scaled_inline_style("font-size: 11px; color: red;", 16),
                         "font-size: 16pt; color: red;")
        self.assertEqual(scaled_inline_style("font-size: 24px; font-weight: bold;", 16),
                         "font-size: 22pt; font-weight: bold;")
        self.assertEqual(scaled_inline_style("font-family: monospace;", 16),
                         "font-family: monospace;")

    def test_rules_include_table_header_combo_and_text(self):
        css = module_font_rules(20)
        for selector in ("QHeaderView::section", "QAbstractItemView", "QComboBox", "QTextEdit"):
            self.assertIn(selector, css)
        self.assertIn("font-size: 20pt", css)

    def test_all_ten_module_windows_use_scrollable_view(self):
        for name in MODULES:
            with self.subTest(module=name):
                source = (ROOT / (name + ".py")).read_text(encoding="utf-8")
                tree = ast.parse(source)
                classes = [node for node in tree.body if isinstance(node, ast.ClassDef)
                           and any(isinstance(base, ast.Name) and base.id == "ModuleViewDialog"
                                   for base in node.bases)]
                self.assertEqual(len(classes), 1)
                self.assertIn("self.make_content()", source)

    def test_module_view_uses_local_controls_and_screen_fit(self):
        source = (ROOT / "module_view_dialog.py").read_text(encoding="utf-8")
        ast.parse(source)
        for marker in ("class ModuleViewDialog(ScreenDialog)",
                       "self._module_minus.clicked.connect", "self._module_plus.clicked.connect",
                       "store_module_font", "self.body.setStyleSheet", "super().showEvent(event)",
                       "setDefaultSectionSize", "setDefaultFont"):
            self.assertIn(marker, source)
        self.assertNotIn("QApplication.setFont", source)
