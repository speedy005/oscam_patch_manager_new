"""Verify the visual exit sequence independently of a native Qt display."""
import ast
from pathlib import Path
from types import SimpleNamespace
import unittest

from exit_animation import animate_exit, exit_caption, EXIT_DURATION_MS, EXIT_HOLD_MS

ROOT = Path(__file__).resolve().parents[1]


class Signal:
    def connect(self, callback):
        self.callback = callback

    def emit(self, *args):
        self.callback(*args)


class Animation:
    def __init__(self, owner):
        self.owner = owner
        self.valueChanged = Signal()
        self.finished = Signal()
        self.started = False

    def setStartValue(self, value):
        self.first = value

    def setEndValue(self, value):
        self.last = value

    def setDuration(self, value):
        self.duration = value

    def start(self):
        self.started = True


class FakeBar:
    def __init__(self):
        self.calls = []
        self.values = []

    def setValue(self, value):
        self.values.append(value)

    def __getattr__(self, name):
        return lambda *args: self.calls.append((name, args))


class ExitAnimationTests(unittest.TestCase):
    def test_sweep_finishes_before_quit(self):
        bar = FakeBar()
        stopped = []
        owner = SimpleNamespace(
            LANG="de", progress_bar=bar,
            hide_final_label=lambda: stopped.append("label"),
            idle_blink_timer=SimpleNamespace(stop=lambda: stopped.append("blink")))
        scheduled = []
        quit_calls = []
        animate_exit(owner, lambda: quit_calls.append(True),
                     animation_factory=Animation,
                     schedule=lambda ms, cb: scheduled.append((ms, cb)))
        animation = owner._exit_animation
        self.assertTrue(animation.started)
        self.assertEqual((animation.first, animation.last), (0, 100))
        self.assertEqual(animation.duration, EXIT_DURATION_MS)
        self.assertEqual(bar.values, [0])
        self.assertEqual(stopped, ["label", "blink"])
        self.assertIn(("setInvertedAppearance", (False,)), bar.calls)
        self.assertFalse(scheduled)
        animation.valueChanged.emit(40)
        animation.valueChanged.emit(80)
        animation.finished.emit()
        self.assertEqual(bar.values, [0, 40, 80, 100])
        self.assertEqual(scheduled[0][0], EXIT_HOLD_MS)
        self.assertFalse(quit_calls)
        scheduled[0][1]()
        self.assertEqual(quit_calls, [True])

    def test_no_bar_still_quits_asynchronously(self):
        scheduled = []
        animate_exit(SimpleNamespace(), lambda: None, animation_factory=Animation,
                     schedule=lambda ms, cb: scheduled.append((ms, cb)))
        self.assertEqual(scheduled[0][0], EXIT_DURATION_MS)

    def test_duplicate_sweeps_are_ignored(self):
        owner = SimpleNamespace(progress_bar=FakeBar())
        animate_exit(owner, lambda: None, animation_factory=Animation, schedule=lambda *_: None)
        first = owner._exit_animation
        animate_exit(owner, lambda: None, animation_factory=Animation, schedule=lambda *_: None)
        self.assertIs(owner._exit_animation, first)

    def test_captions_all_six_languages(self):
        self.assertEqual(len({exit_caption(lang) for lang in ("de", "en", "it", "gr", "pl", "tr")}), 6)
        self.assertEqual(exit_caption("el"), exit_caption("gr"))

    def test_confirmed_exit_uses_existing_idle_guard_even_with_sound_disabled(self):
        tree = ast.parse((ROOT / "gui_actions.py").read_text(encoding="utf-8"))
        methods = {n.name: ast.unparse(n) for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)
                   and n.name in ("close_with_confirm", "_confirmed_exit")}
        confirm = methods["close_with_confirm"]
        self.assertLess(confirm.index("if msg.clickedButton() != yes_button"),
                        confirm.index("return when_idle(self, self._confirmed_exit)"))
        confirmed = methods["_confirmed_exit"]
        self.assertLess(confirmed.index("save_config("),
                        confirmed.index("animate_exit(self, QApplication.quit)"))
        self.assertIn("if sound_manager and sound_manager.enabled", confirmed)
        # The animation call is outside the optional sound branch.
        method = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)
                      and n.name == "_confirmed_exit")
        self.assertTrue(any(isinstance(n, ast.Try) and any(
            isinstance(child, ast.Expr) and isinstance(child.value, ast.Call)
            and isinstance(child.value.func, ast.Name) and child.value.func.id == "animate_exit"
            for child in n.body) for n in method.body))
