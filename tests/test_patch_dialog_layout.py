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
        self.assertIn("box = AdaptiveDialog(self)", code)
        self.assertIn("layout = box.make_content()", code)
        self.assertIn("layout.addWidget(button)", code)
        self.assertIn("fit_dialog_button(button)", code)
        self.assertIn("fit_dialog_button(cancel)", code)
        self.assertIn("details.setWordWrap(True)", code)
        self.assertNotIn("QMessageBox", code)
        for choice in ("standard", "workflow", "refresh", "diagnostics"):
            self.assertIn(f"{choice} = add_choice(", code)
            self.assertIn(f"if clicked is {choice}:", code)
        self.assertIn("refresh.setEnabled(not pending)", code)
        self.assertIn("cancel.clicked.connect(box.reject)", code)

    def test_localized_labels_and_descriptions(self):
        from renew_status_dialog import create_dialog_text, renew_dialog_text
        self.assertEqual(create_dialog_text("de")[2:7], (
            "Klassische Patch-Erstellung", "Patch erstellen – GitHub-Vergleich",
            "Online-Revision prüfen", "Lokalen Git-Stand prüfen", "Abbrechen",
        ))
        languages = ("de", "en", "it", "pl", "tr", "gr")
        self.assertEqual(len({create_dialog_text(lang)[0] for lang in languages}), 6)
        for lang in languages:
            create = create_dialog_text(lang)
            renew = renew_dialog_text(lang)
            self.assertEqual(create[2], renew[2])
            self.assertEqual(create[6], renew[3])
            self.assertIn("GitHub", renew[1])
            self.assertIn("oscam-emu-802.patch", create[7])
            self.assertIn("oscam-emu-803.patch", create[7])
            self.assertIn("speedy005/oscam-emu-new", create[7])
        self.assertEqual(create_dialog_text("el"), create_dialog_text("gr"))

    def test_button_size_uses_the_rendered_caption(self):
        from unittest.mock import Mock
        from renew_status_dialog import fit_dialog_button, renew_dialog_text
        button = Mock()
        button.text.return_value = renew_dialog_text("gr")[1]
        button.fontMetrics.return_value.horizontalAdvance.return_value = 720
        button.fontMetrics.return_value.height.return_value = 55
        button.sizeHint.return_value.width.return_value = 200
        button.sizeHint.return_value.height.return_value = 24
        fit_dialog_button(button)
        button.fontMetrics.return_value.horizontalAdvance.assert_called_with(button.text())
        self.assertGreater(button.setMinimumWidth.call_args.args[0], 720)
        self.assertGreater(button.setMinimumHeight.call_args.args[0], 55)
