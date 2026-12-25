"""Offline checks for the presentation-only revision animation."""
import ast
from dataclasses import replace
from pathlib import Path
import re
from types import SimpleNamespace
import unittest

from oscam_revision import RevisionResult, online_only_badge

ROOT = Path(__file__).resolve().parents[1]


class Signal:
    def connect(self, callback):
        self.callback = callback


class Timer:
    def __init__(self, _parent):
        self.timeout = Signal()
        self.stopped = False

    def setTimerType(self, _kind):
        pass

    def setInterval(self, value):
        self.interval = value

    def start(self):
        pass

    def stop(self):
        self.stopped = True

    def deleteLater(self):
        pass


class Label:
    def __init__(self, text, style="QLabel { color: cyan; }"):
        self._text, self._style = text, style
        self.visible = True

    def text(self):
        return self._text

    def setText(self, value):
        self._text = value

    def styleSheet(self):
        return self._style

    def setStyleSheet(self, value):
        self._style = value

    def isVisible(self):
        return self.visible

    def isHidden(self):
        return not self.visible


def fake_gui():
    names = {"_maybe_start_revision_blink", "_start_revision_blink", "_stop_revision_blink"}
    tree = ast.parse((ROOT / "gui.py").read_text(encoding="utf-8-sig"))
    methods = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name in names]
    assert {n.name for n in methods} == names
    ns = {"re": re, "closing": lambda _self: False, "QTimer": Timer,
          "Qt": SimpleNamespace(TimerType=SimpleNamespace(PreciseTimer=1))}
    exec(compile(ast.Module(body=methods, type_ignores=[]), "<animation tests>", "exec"), ns)
    return type("Window", (), {**{k: ns[k] for k in names},
                             "isVisible": lambda self: True,
                             "isMinimized": lambda self: False})


class RevisionBlinkTests(unittest.TestCase):
    def setUp(self):
        self.sha = 'e' * 40
        self.result = RevisionResult("local", remote_rev="12091", remote=self.sha,
                                     heads=(self.sha, self.sha))

    def window(self, result, text):
        win = fake_gui()()
        win.LANG = "de"
        win._system_check_display_finished = True
        win._oscam_check_completed = True
        win._oscam_revision_result = result
        win.status_label = Label(text)
        win.final_label = Label("Was bauen wir heute?")
        return win

    def test_badge_format(self):
        badge = online_only_badge(self.result, "de")
        self.assertIn("Lokale OSCam-Basis nicht ausgecheckt", badge)
        self.assertTrue(badge.endswith("(r12091 · eeeeeeeeee)</span>"))
        self.assertNotIn("aktuell", badge)
        self.assertIsNone(online_only_badge(replace(self.result, heads=()), "de"))

    def test_online_blinks_and_restores_both_labels(self):
        badge = online_only_badge(self.result, "de")
        win = self.window(self.result, badge)
        original_style = win.final_label.styleSheet()
        win._maybe_start_revision_blink()
        timer = win._revision_blink_timer
        self.assertEqual(timer.interval, 300)
        timer.timeout.callback()
        self.assertIn("color: transparent", win.status_label.text())
        self.assertIn("nicht ausgecheckt", win.status_label.text())
        self.assertIn("color: transparent", win.final_label.styleSheet())
        for _ in range(5):
            timer.timeout.callback()
        self.assertTrue(timer.stopped)
        self.assertIsNone(win._revision_blink_timer)
        self.assertIn("color: #63b3ed", win.status_label.text())
        self.assertEqual(win.final_label.styleSheet(), original_style)
        self.assertEqual(win._oscam_revision_result, self.result)

    def test_no_blink_on_errors_or_inconsistent_heads(self):
        for result in (replace(self.result, state="network"),
                       replace(self.result, state="history"),
                       replace(self.result, heads=("a"*40, self.sha)),
                       replace(self.result, remote_rev="bad")):
            win = self.window(result, "")
            win._maybe_start_revision_blink()
            self.assertIsNone(getattr(win, "_revision_blink_timer", None))

    def test_stop_if_new_error_arrives(self):
        win = self.window(self.result, online_only_badge(self.result, "de"))
        win._maybe_start_revision_blink()
        timer = win._revision_blink_timer
        timer.timeout.callback()
        win.status_label.setText("Network error")
        win._oscam_revision_result = replace(self.result, state="network")
        timer.timeout.callback()
        self.assertTrue(timer.stopped)
        self.assertEqual(win.status_label.text(), "Network error")
        self.assertIn("color: cyan", win.final_label.styleSheet())

    def test_current_still_uses_original_animation(self):
        result = replace(self.result, state="current", local=self.sha, local_rev="12091")
        win = self.window(result, '✓ <span style="color:#00FF00">(r12091)</span>')
        win._maybe_start_revision_blink()
        timer = win._revision_blink_timer
        for _ in range(6):
            timer.timeout.callback()
        self.assertIn("color: #F70606", win.status_label.text())
        self.assertEqual(win._oscam_revision_result.state, "current")

    def test_no_animation_over_active_or_hidden_ui(self):
        for change in ({"_checking_active": True}, {"_block_language_change": True},
                       {"_system_check_display_finished": False},
                       {"_startup_animation_done": True}):
            win = self.window(self.result, online_only_badge(self.result, "de"))
            win.__dict__.update(change)
            win._maybe_start_revision_blink()
            self.assertIsNone(getattr(win, "_revision_blink_timer", None))
        win = self.window(self.result, online_only_badge(self.result, "de"))
        win.final_label.visible = False
        win._maybe_start_revision_blink()
        self.assertIsNone(getattr(win, "_revision_blink_timer", None))
