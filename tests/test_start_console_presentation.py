"""Regression tests for console presentation; no audio device or Qt required."""
import ast
from contextlib import redirect_stdout
import io
from pathlib import Path
from types import SimpleNamespace
import unittest

ROOT = Path(__file__).resolve().parents[1]


class StartConsolePresentationTests(unittest.TestCase):
    def test_only_requested_normal_sound_messages_hidden(self):
        tree = ast.parse((ROOT / "ui_sound.py").read_text(encoding="utf-8"))
        method = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)
                      and n.name == "_report")
        namespace = {}
        exec(compile(ast.Module(body=[method], type_ignores=[]),
                     "<sound-report>", "exec"), namespace)
        signals = []
        owner = SimpleNamespace(_reported=set(), playback_report=SimpleNamespace(
            emit=lambda *args: signals.append(args)))
        report = namespace["_report"]
        with redirect_stdout(io.StringIO()) as output:
            for name in ("info", "login", "start", "success"):
                report(owner, name, "Qt Multimedia")
            report(owner, "revision", "Qt Multimedia")
            report(owner, "revision", "Qt Multimedia")
            report(owner, "success", "Windows audio unavailable")
        self.assertEqual(len(signals), 7)
        self.assertEqual(signals[-1], ("success", "Windows audio unavailable"))
        self.assertEqual(output.getvalue().splitlines(), [
            "[SOUND] revision: Qt Multimedia",
            "[SOUND] success: Windows audio unavailable",
        ])

    def test_copyright_uses_explicit_qt_paragraph_alignment(self):
        source = (ROOT / "system_check.py").read_text(encoding="utf-8")
        header = source.split('header = f"""', 1)[1].split('"""', 1)[0]
        paragraph = header.split('<p align="center"', 1)[1].split('</p>', 1)[0]
        self.assertIn("© 2026 speedy005", paragraph)
        self.assertIn("{copyright_text}", paragraph)

    def test_completion_uses_explicit_qt_paragraph_alignment(self):
        source = (ROOT / "system_check.py").read_text(encoding="utf-8")
        footer = source.split('footer = f"""', 1)[1].split('"""', 1)[0]
        paragraph = footer.split('<p align="center"', 1)[1].split('</p>', 1)[0]
        self.assertIn("System-Check OK.", paragraph)
        self.assertIn("Bereit.", paragraph)
        self.assertIn("Ready.", paragraph)
