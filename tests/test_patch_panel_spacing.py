"""Static regression checks for the patch panel's vertical title clearance."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class PatchPanelSpacingTests(unittest.TestCase):
    def test_patch_panel_title_clearance(self):
        code = (ROOT / "gui.py").read_text(encoding="utf-8")
        self.assertRegex(code, r"QGroupBox#patchBuildPanel\s*\{\s*margin-top: 13px;")
        self.assertIn("self.layout_grid_buttons.setContentsMargins(8, 16, 8, 8)", code)

    def test_setup_preserves_top_margin(self):
        code = (ROOT / "gui_layout.py").read_text(encoding="utf-8")
        setup = code.split("    def setup_grid_buttons(self):", 1)[1]
        self.assertIn("grid_layout.setContentsMargins(8, 16, 8, 8)", setup)
        self.assertNotIn("grid_layout.setContentsMargins(8, 8, 8, 8)", setup)
