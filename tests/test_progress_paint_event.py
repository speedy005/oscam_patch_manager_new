"""Exercise the actual progress-bar paint method without requiring a display."""
import ast
from pathlib import Path
from types import SimpleNamespace
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ProgressPaintEventTests(unittest.TestCase):
    def make_bar(self):
        tree = ast.parse((ROOT / "gui.py").read_text(encoding="utf-8"))
        cls = next(node for node in tree.body if isinstance(node, ast.ClassDef)
                   and node.name == "RainbowProgressBar")
        method = next(node for node in cls.body if isinstance(node, ast.FunctionDef)
                      and node.name == "paintEvent")
        cls.body = [method]
        events = []

        class FakeBase:
            def paintEvent(self, event):
                events.append(("native", event))

            def isTextVisible(self):
                return self.visible

            def rect(self):
                return self

            def adjusted(self, *args):
                return self

            def width(self):
                return 200

            def height(self):
                return 26

            def fontMetrics(self):
                return SimpleNamespace(elidedText=lambda text, *_: text)

        class FakePainter:
            RenderHint = SimpleNamespace(Antialiasing=1)

            def __init__(self, _owner):
                events.append("begin")

            def __getattr__(self, name):
                return lambda *args: events.append((name, args))

            def end(self):
                events.append("end")

        class FakeGradient:
            def __init__(self, *_args):
                pass

            def setColorAt(self, *_args):
                pass

        namespace = {
            "QProgressBar": FakeBase,
            "QPainter": FakePainter,
            "QLinearGradient": FakeGradient,
            "QColor": lambda color: color,
            "Qt": SimpleNamespace(
                PenStyle=SimpleNamespace(NoPen=0),
                TextElideMode=SimpleNamespace(ElideRight=1),
                AlignmentFlag=SimpleNamespace(AlignCenter=1)),
        }
        exec(compile(ast.Module(body=[cls], type_ignores=[]),
                     "<progress-paint>", "exec"), namespace)
        bar = namespace["RainbowProgressBar"]()
        bar._activity = SimpleNamespace(caption="", busy=False)
        bar._activity_phase = 12
        bar._error_caption = None
        bar.visible = True
        return bar, events

    def test_running_activity_paints_and_releases_painter(self):
        bar, events = self.make_bar()
        bar._activity.caption = "Program folder"
        bar._activity.busy = True
        bar.paintEvent(None)
        self.assertEqual(events[0], "begin")
        self.assertEqual(events[-1], "end")
        self.assertTrue(any(isinstance(e, tuple) and e[0] == "drawRect" for e in events))

    def test_settled_activity_paints_without_moving_accent(self):
        bar, events = self.make_bar()
        bar._activity.caption = "See log"
        bar.paintEvent(None)
        self.assertEqual(events[-1], "end")
        self.assertFalse(any(isinstance(e, tuple) and e[0] == "drawRect" for e in events))

    def test_error_paints_and_releases_painter(self):
        bar, events = self.make_bar()
        bar._error_caption = "Error"
        bar.paintEvent(None)
        self.assertEqual(events[0], "begin")
        self.assertEqual(events[-1], "end")

    def test_native_fallback_remains_available(self):
        bar, events = self.make_bar()
        bar.paintEvent("event")
        self.assertEqual(events, [("native", "event")])
        bar.visible = False
        bar._activity.caption = "Task"
        bar.paintEvent("hidden")
        self.assertEqual(events[-1], ("native", "hidden"))
