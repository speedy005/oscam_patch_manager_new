import ast
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class BuildToolButtonRemovalTests(unittest.TestCase):
    def setUp(self):
        self.module = ast.parse((ROOT / "gui_layout.py").read_text(encoding="utf-8-sig"))
        self.method = next(n for n in ast.walk(self.module)
                           if isinstance(n, ast.FunctionDef) and n.name == "setup_option_buttons")

    def test_removed_button_and_its_initialization(self):
        source = ast.unparse(self.method)
        for marker in ("speedy_oscam_build", "SpeedyUpdateButton", "speedy_operation", "adjacent_pair"):
            self.assertNotIn(marker, source)

    def test_remaining_option_buttons(self):
        definitions = next(n.value for n in ast.walk(self.method)
                           if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "button_defs" for t in n.targets))
        keys = [item.elts[0].value for item in definitions.elts]
        self.assertIn("webif_styles", keys)
        self.assertIn("seasonal", keys)
        self.assertIn("git_status", keys)
        self.assertIn("plugin_update", keys)
        self.assertEqual(len(keys), len(set(keys)))
