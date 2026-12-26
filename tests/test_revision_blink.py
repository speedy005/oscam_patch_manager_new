"""Offline checks for the presentation-only revision animation."""
import ast
from dataclasses import replace
from pathlib import Path
import re
from types import SimpleNamespace
import unittest

from oscam_revision import RevisionResult, online_only_badge, current_revision_badge, online_only_info_html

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
    names = {"_paint_console_revision", "_maybe_start_revision_blink", "_start_revision_blink", "_stop_revision_blink"}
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

    def test_three_red_green_cycles_one_timer_in_each_language(self):
        from oscam_revision import source_badge
        for lang in ("de", "en", "gr", "it", "pl", "tr"):
            with self.subTest(lang=lang):
                badge = source_badge(self.result, lang)
                win = self.window(self.result, badge)
                win.LANG = lang
                win._maybe_start_revision_blink()
                timer = win._revision_blink_timer
                for tick in range(6):
                    win._maybe_start_revision_blink()
                    self.assertIs(timer, win._revision_blink_timer)
                    timer.timeout.callback()
                    red = tick % 2 == 0 or tick == 5
                    self.assertEqual("#F70606" in win.status_label.text(), red)
                    self.assertEqual("transparent" in win.final_label.styleSheet(), tick % 2 == 0)
                    self.assertEqual(win.status_label.text().count("#00FF00"), 1 if red else 2)
                win._maybe_start_revision_blink()
                self.assertIsNone(win._revision_blink_timer)
                self.assertEqual(win.status_label.text(), badge)

    def test_hidden_banner_keeps_revision_timer(self):
        from oscam_revision import source_badge
        win = self.window(self.result, source_badge(self.result, "de"))
        win._banner_suppressed = True
        win.final_label.visible = False
        win._maybe_start_revision_blink()
        timer = win._revision_blink_timer
        for tick in range(6):
            self.assertIs(timer, win._revision_blink_timer)
            timer.timeout.callback()
            self.assertFalse(win.final_label.visible)
        self.assertIsNone(win._revision_blink_timer)
        self.assertIn("#F70606", win.status_label.text())

    def test_badge_format(self):
        badge = online_only_badge(self.result, "de")
        self.assertIn("OSCam Online-Revision ist aktuell:", badge)
        self.assertTrue(badge.endswith("(r12091)</span>"))
        self.assertEqual(badge.count("color:#00FF00"), 1)
        self.assertIn("color:#F70606", badge)
        self.assertEqual(badge.count("font-weight:bold"), 2)
        self.assertNotIn(self.sha[:10], badge)
        self.assertIsNone(online_only_badge(replace(self.result, heads=()), "de"))

    def test_online_blinks_and_restores_both_labels(self):
        badge = online_only_badge(self.result, "de")
        win = self.window(self.result, badge)
        original_style = win.final_label.styleSheet()
        win._maybe_start_revision_blink()
        timer = win._revision_blink_timer
        self.assertEqual(timer.interval, 300)
        timer.timeout.callback()
        self.assertIn("color: #F70606", win.status_label.text())
        self.assertIn("Online-Revision ist aktuell", win.status_label.text())
        self.assertIn("color: transparent", win.final_label.styleSheet())
        for i in range(2, 7):
            timer.timeout.callback()
            self.assertIn("color:#00FF00", win.status_label.text())
            self.assertEqual("#F70606" in win.status_label.text(), i % 2 == 1 or i == 6)
            if i in (2, 4):
                self.assertEqual(win.status_label.text().count("#00FF00"), 2)
            self.assertEqual("color: transparent" in win.final_label.styleSheet(), i % 2 == 1)
        self.assertTrue(timer.stopped)
        self.assertIsNone(win._revision_blink_timer)
        self.assertEqual(win.status_label.text(), badge)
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
        badge = current_revision_badge(result, "de")
        self.assertIn("OSCam-Revision ist aktuell:", badge)
        self.assertEqual(badge.count("color:#00FF00"), 1)
        self.assertIn("color:#F70606", badge)
        self.assertEqual(badge.count("font-weight:bold"), 2)
        win = self.window(result, badge)
        win._maybe_start_revision_blink()
        timer = win._revision_blink_timer
        for _ in range(6):
            timer.timeout.callback()
        self.assertEqual(win.status_label.text(), badge)
        self.assertEqual(win._oscam_revision_result.state, "current")

    def test_compact_captions_distinguish_local_and_online(self):
        for lang in ("de", "en", "it", "pl", "tr", "gr", "el"):
            checked = replace(self.result, state="current", local=self.sha, local_rev="12091")
            self.assertIsNotNone(current_revision_badge(checked, lang))
            self.assertIsNone(current_revision_badge(self.result, lang))
            self.assertIsNone(current_revision_badge(replace(checked, local="a"*40), lang))
            self.assertIsNone(current_revision_badge(replace(checked, heads=()), lang))
            self.assertNotEqual(current_revision_badge(checked, lang), online_only_badge(self.result, lang))

    def test_console_restores_original_colors_and_separate_local_note(self):
        rich = online_only_info_html(self.result, "de", "16:04:48")
        self.assertIn("[16:04:48]", rich)
        self.assertIn("color:#00FF00", rich)
        self.assertIn("color:#FF0000", rich)
        self.assertIn("OSCam Online-Revision ist aktuell:", rich)
        self.assertIn('color:#F70606;">(r12091)</span><br>', rich)
        self.assertIn("Git-Quelle", rich)
        self.assertIn("Lokale OSCam-Basis nicht ausgecheckt", rich)
        self.assertIn('<span style="font-size:26px;font-weight:bold;color:#ffaa00;">'
                      'Lokale OSCam-Basis nicht ausgecheckt', rich)
        self.assertIsNone(online_only_info_html(replace(self.result, heads=()), "de", "16:04:48"))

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

    def test_mirror_revision_and_question_blink_three_times_together(self):
        from mirror_status_preview import MirrorPreview
        from oscam_revision import source_badge
        result = RevisionResult("timeout", mirror_preview=MirrorPreview("12091", self.sha))
        badge = source_badge(result, "de")
        win = self.window(result, badge)
        win._maybe_start_revision_blink()
        timer = win._revision_blink_timer
        for tick in range(6):
            timer.timeout.callback()
            self.assertEqual("#F70606" in win.status_label.text(), tick % 2 == 0)
            self.assertEqual("transparent" in win.final_label.styleSheet(), tick % 2 == 0)
            self.assertEqual(win.final_label.text(), "Was bauen wir heute?")
        self.assertTrue(timer.stopped)
        self.assertEqual(win.status_label.text(), badge)
        self.assertIn("Streamboard-Vergleich nicht verfügbar", badge)
        self.assertNotIn("#00FF00", badge)

    def test_unverified_success_never_falls_back_to_green(self):
        import sys
        from unittest.mock import Mock, patch
        tree = ast.parse((ROOT / "gui_actions.py").read_text(encoding="utf-8-sig"))
        fn = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)
                  and n.name == "on_update_check_finished")
        namespace = {}
        exec(compile(ast.Module(body=[fn], type_ignores=[]), "<status>", "exec"), namespace)
        helpers = SimpleNamespace(fit_revision_label=lambda label, value: label.setText(value))
        with patch.dict(sys.modules, {"gui_helpers": helpers, "translations": SimpleNamespace(TEXTS={"de": {}})}):
            for result in (None, replace(self.result, state="current", heads=()),
                           replace(self.result, state="update", heads=("a"*40, self.sha))):
                label = Mock()
                owner = SimpleNamespace(LANG="de", status_label=label, _oscam_revision_result=result)
                namespace[fn.name](owner, refresh_only=True)
                self.assertIn("#ffaa00", label.setText.call_args.args[0])
                self.assertNotIn("#00FF00", label.setText.call_args.args[0])

    def test_verified_revision_finishes_red_after_relayout(self):
        badge = online_only_badge(self.result, "de")
        start, span = badge.rsplit("<span", 1)
        win = self.window(self.result, start + "<span" + span.replace("#F70606", "#00FF00"))
        win._maybe_start_revision_blink()
        self.assertEqual(win.status_label.text().count("#00FF00"), 2)
        timer = win._revision_blink_timer
        for cycle in range(3):
            timer.timeout.callback()
            self.assertIn("#F70606", win.status_label.text())
            timer.timeout.callback()
            self.assertEqual("#F70606" in win.status_label.text(), cycle == 2)
        self.assertEqual(win.status_label.text(), badge)
        self.assertTrue(timer.stopped)
