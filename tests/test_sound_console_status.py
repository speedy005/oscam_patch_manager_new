"""Test ordering, buffering and routing without a Qt display or audio device."""
import ast
from contextlib import redirect_stdout
import io
from pathlib import Path
from types import SimpleNamespace
import unittest

from sound_console import FOOTER_MARKER, PALETTE, STATUS_FONT_PT, SoundConsoleStatus

ROOT = Path(__file__).resolve().parents[1]


class Block:
    def __init__(self, value):
        self.value = value
        self.valid = True

    def text(self):
        return self.value

    def isValid(self):
        return self.valid


class FakeConsole(SoundConsoleStatus):
    def __init__(self):
        super().__init__(None)
        self.footer = Block("System-Check OK. Bereit.")
        self.other = Block("Update check")
        self.blocks = [self.footer, self.other]

    def _insert(self, name, anchor):
        block = Block(name)
        if self._valid(anchor):
            self.blocks.insert(self.blocks.index(anchor[0]) + 1, block)
        else:
            self.blocks.append(block)
        return block, block.text()

    def mark(self):
        self.mark_footer(SimpleNamespace(block=lambda: self.footer))

    def lines(self):
        return [block.text() for block in self.blocks]


class SoundConsoleTests(unittest.TestCase):
    def test_early_click_waits_until_footer(self):
        console = FakeConsole()
        self.assertTrue(console.receive("click", "Qt Multimedia"))
        self.assertNotIn("click", console.lines())
        console.mark()
        self.assertEqual(console.lines(), ["System-Check OK. Bereit.", "click", "Update check"])

    def test_late_revision_inserted_before_click_and_other_logs(self):
        console = FakeConsole()
        console.mark()
        console.receive("click", "Qt Multimedia")
        console.receive("revision", "Qt Multimedia")
        console.receive("click", "Qt Multimedia")
        self.assertEqual(console.lines(),
                         ["System-Check OK. Bereit.", "revision", "click", "Update check"])

    def test_both_early_reports_flushed_in_order(self):
        console = FakeConsole()
        console.receive("click", "Qt Multimedia")
        console.receive("revision", "Qt Multimedia")
        console.mark()
        self.assertEqual(console.lines(),
                         ["System-Check OK. Bereit.", "revision", "click", "Update check"])

    def test_no_footer_on_error_or_cancellation(self):
        console = FakeConsole()
        self.assertFalse(console.receive("click", "audio unavailable"))
        self.assertFalse(console.receive("error", "Qt Multimedia"))
        console.receive("revision", "Qt Multimedia")
        console.finish_check()
        self.assertEqual(console.lines()[-1], "revision")

    def test_cleared_log_does_not_restore_removed_footer(self):
        console = FakeConsole()
        console.mark()
        console.footer.valid = False
        console.blocks = [console.other]
        console.receive("click", "Qt Multimedia")
        self.assertEqual(console.lines(), ["Update check", "click"])

    def test_report_routing_keeps_audio_errors_and_other_output(self):
        tree = ast.parse((ROOT / "ui_sound.py").read_text(encoding="utf-8"))
        method = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)
                      and n.name == "_report")
        namespace = {}
        exec(compile(ast.Module(body=[method], type_ignores=[]),
                     "<sound-report>", "exec"), namespace)
        calls = []
        reports = []
        owner = SimpleNamespace(playback_report=SimpleNamespace(emit=lambda *args: reports.append(args)),
                                _reported=set(), console_status_callback=lambda *args: calls.append(args) or True)
        with redirect_stdout(io.StringIO()) as output:
            for name in ("info", "login", "start", "success", "revision", "click"):
                namespace["_report"](owner, name, "Qt Multimedia")
            namespace["_report"](owner, "click", "Qt Multimedia")
            namespace["_report"](owner, "revision", "no local audio backend available")
        self.assertEqual(reports.count(("click", "Qt Multimedia")), 2)
        self.assertEqual(calls, [("revision", "Qt Multimedia"), ("click", "Qt Multimedia")])
        self.assertEqual(output.getvalue().splitlines(),
                         ["[SOUND] revision: no local audio backend available"])

    def test_windows_backend_label(self):
        console = FakeConsole()
        self.assertTrue(console.receive("click", "Windows WAV"))
        self.assertEqual(console.backends["click"], "Windows WAV")
        self.assertFalse(console.receive("click", "Windows WAV failed, retrying via Qt"))

    def test_marker_and_gui_connections(self):
        source = (ROOT / "system_check.py").read_text(encoding="utf-8")
        footer = source.split('footer = f"""', 1)[1].split('"""', 1)[0]
        self.assertIn(FOOTER_MARKER, footer)
        gui = (ROOT / "gui.py").read_text(encoding="utf-8")
        for line in ("self.sound_manager.console_status_callback = self._sound_console_status.receive",
                     "FOOTER_MARKER in fragment", "sound_status.mark_footer(cursor)",
                     "sound_status.begin_check()", "sound_status.finish_check()"):
            self.assertIn(line, gui)
        self.assertEqual(STATUS_FONT_PT, 14)
        self.assertNotEqual(PALETTE["revision"][0], PALETTE["click"][0])
