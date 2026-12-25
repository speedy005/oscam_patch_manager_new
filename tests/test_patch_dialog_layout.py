"""Presentation regression: no horizontal message-box button row."""
import ast
from pathlib import Path
import unittest


class PatchDialogLayoutTests(unittest.TestCase):
    def test_stacked_dialog_keeps_existing_selection_callbacks(self):
        source = (Path(__file__).resolve().parents[1] / "gui_layout.py").read_text(encoding="utf-8-sig")
        tree = ast.parse(source)
        method = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)
                      and n.name == "_choose_patch_create_mode")
        code = ast.unparse(method)
        self.assertIn("box = QDialog(self)", code)
        self.assertIn("layout = QVBoxLayout(box)", code)
        self.assertIn("layout.addWidget(button)", code)
        self.assertIn("button.setMinimumWidth", code)
        self.assertIn("details.setWordWrap(True)", code)
        self.assertNotIn("QMessageBox", code)
        for choice in ("standard", "workflow", "refresh", "diagnostics"):
            self.assertIn(f"{choice} = add_choice(", code)
            self.assertIn(f"if clicked is {choice}:", code)
        self.assertIn("refresh.setEnabled(not pending)", code)
        self.assertIn("cancel.clicked.connect(box.reject)", code)
