"""Regression coverage for exit confirmation and scale-dialog signal wiring.

The UI callbacks are exercised without requiring a native Qt display.
"""
import ast
from pathlib import Path
from types import SimpleNamespace
import unittest

ROOT = Path(__file__).resolve().parents[1]


def load_function(file, name, namespace):
    tree = ast.parse((ROOT / file).read_text(encoding="utf-8"))
    node = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == name)
    exec(compile(ast.Module(body=[node], type_ignores=[]), file, "exec"), namespace)
    return namespace[name]


class Signal:
    def __init__(self):
        self.callback = None

    def connect(self, callback):
        self.callback = callback

    def emit(self, *args):
        if self.callback:
            self.callback(*args)


class Widget:
    def __init__(self, *args, **kwargs):
        self.clicked = Signal()
        self.toggled = Signal()

    def __getattr__(self, name):
        return lambda *args: None

    def setChecked(self, checked):
        self.checked = checked
        self.toggled.emit(checked)

    def isChecked(self):
        return self.checked

    def setText(self, text):
        self.text = text


class Dialog(Widget):
    DialogCode = SimpleNamespace(Accepted=1, Rejected=0)

    def __init__(self, state, script):
        super().__init__()
        self.state = state
        self.script = script
        self.result = 0

    def make_content(self):
        return Widget()

    def sizeHint(self):
        return SimpleNamespace(expandedTo=lambda size: size)

    def accept(self):
        self.result = 1

    def reject(self):
        self.result = 0

    def exec(self):
        self.script(self.state)
        return self.result


class Slider(Widget):
    def __init__(self):
        super().__init__()
        self.sliderMoved = Signal()
        self.valueChanged = Signal()
        self.current = None
        self.tracking = True

    def setTracking(self, value):
        self.tracking = value

    def setRange(self, minimum, maximum):
        self.bounds = minimum, maximum

    def setValue(self, value):
        if self.current != value:
            self.current = value
            self.valueChanged.emit(value)

    def value(self):
        return self.current

    def drag(self, value):
        self.sliderMoved.emit(value)
        if self.tracking:
            self.setValue(value)

    def release(self, value):
        self.setValue(value)


class ExitAndScalingTests(unittest.TestCase):
    def test_exit_confirmation_bypasses_activity_only_for_exit(self):
        for key in ("exit", "other"):
            calls = []
            namespace = {
                "action_key": key, "self": object(),
                "callback": lambda: calls.append("callback") or "result",
                "btn": SimpleNamespace(text=lambda: "title"),
                "visible_action": lambda owner, callback, title: calls.append(title) or callback(),
            }
            handler = load_function("gui_layout.py", "enhanced_callback", namespace)
            self.assertEqual(handler(), "result")
            self.assertEqual(calls, ["callback"] if key == "exit" else ["title", "callback"])

    def exercise(self, script, save_success=True):
        state = SimpleNamespace(banner=Widget(), slider=Slider(), label=Widget(), reset=Widget(),
                                saved=[], previews=[], warnings=[])
        scaling = SimpleNamespace(percent=93, automatic=False)

        def apply(value):
            scaling.percent = value
            state.previews.append(value)

        scaling.apply = apply
        window = SimpleNamespace(interface_scale=scaling, current_config={}, cfg={}, TEXT={
            "show_build_banner": "Banner", "ui_scale_title": "Scale", "ui_scale_button": "Scale",
            "ui_scale_preview": "{percent} %", "ui_scale_reset": "Reset",
            "save": "Save", "cancel": "Cancel", "ui_scale_save_error": "Error",
        })
        window._set_build_banner_visible = lambda value: setattr(state, "visible", value)
        dialog = Dialog(state, script)
        box = SimpleNamespace(accepted=Signal(), rejected=Signal(), button=lambda _: Widget())
        state.buttons = box
        state.scaling = scaling

        def save_config(values, silent):
            state.saved.append(values)
            return save_success

        namespace = {
            "QDialog": type("DialogFactory", (), {
                "DialogCode": Dialog.DialogCode, "__new__": lambda cls, parent: dialog,
            }),
            "QVBoxLayout": Widget, "QLabel": lambda _: state.label,
            "QCheckBox": lambda *args: state.banner,
            "QSlider": lambda *args: state.slider,
            "QPushButton": lambda *args: state.reset,
            "QDialogButtonBox": type("BoxFactory", (), {
                "StandardButton": SimpleNamespace(Save=1, Cancel=2),
                "__new__": lambda cls, *args, **kwargs: box,
            }),
            "QSize": lambda w, h: (w, h),
            "Qt": SimpleNamespace(Orientation=SimpleNamespace(Horizontal=0),
                                  CursorShape=SimpleNamespace(PointingHandCursor=0)),
            "AdaptiveDialog": lambda parent, controls: dialog,
            "MIN_PERCENT": 50, "MAX_PERCENT": 200, "DEFAULT_PERCENT": 100,
            "QMessageBox": SimpleNamespace(warning=lambda *args: state.warnings.append(True)),
            "save_config": save_config,
        }
        load_function("gui_scaling.py", "show_scaling_settings", namespace)(window)
        return state, window

    def test_banner_only_preserves_automatic_scaling(self):
        def script(state):
            state.scaling.automatic = True
            self.assertTrue(state.banner.isChecked())
            state.banner.setChecked(False)
            self.assertFalse(state.visible)
            state.buttons.accepted.emit()
        state, window = self.exercise(script)
        self.assertEqual(state.saved, [{"show_build_banner": False}])
        self.assertTrue(state.scaling.automatic)
        self.assertFalse(window.current_config["show_build_banner"])
        self.assertFalse(state.visible)

    def test_drag_updates_label_and_preview_on_release_then_save(self):
        def script(state):
            self.assertEqual(state.slider.bounds, (50, 200))
            self.assertFalse(state.slider.tracking)
            state.slider.drag(110)
            state.slider.drag(125)
            self.assertEqual(state.label.text, "125 %")
            self.assertEqual(state.previews, [])
            state.slider.release(125)
            self.assertEqual(state.previews, [125])
            state.buttons.accepted.emit()

        state, window = self.exercise(script)
        self.assertEqual(state.previews, [125])
        self.assertEqual(state.saved, [{"ui_scale_percent": 125}])
        self.assertEqual(window.current_config, window.cfg)
        self.assertEqual(window.cfg["ui_scale_percent"], 125)

    def test_reset_and_cancel_restore_previous_scale(self):
        def script(state):
            state.slider.release(150)
            state.reset.clicked.emit()
            self.assertEqual(state.scaling.percent, 100)
            state.buttons.rejected.emit()

        state, window = self.exercise(script)
        self.assertEqual(state.previews, [150, 100, 93])
        self.assertEqual(state.saved, [])
        self.assertEqual(window.cfg, {})

    def test_save_failure_does_not_store_preview(self):
        def script(state):
            state.slider.release(125)
            state.buttons.accepted.emit()
            self.assertEqual(state.warnings, [True])
            state.buttons.rejected.emit()

        state, window = self.exercise(script, save_success=False)
        self.assertEqual(state.previews, [125, 93])
        self.assertEqual(window.cfg, {})

    def test_explicit_save_at_automatic_value_locks_selection(self):
        def script(state):
            state.scaling.automatic = True
            state.buttons.accepted.emit()

        state, window = self.exercise(script)
        self.assertFalse(state.scaling.automatic)
        self.assertEqual(window.cfg["ui_scale_percent"], 93)

    def test_smallest_scale_can_be_saved(self):
        def script(state):
            state.slider.release(50)
            state.buttons.accepted.emit()

        state, window = self.exercise(script)
        self.assertEqual(state.saved, [{"ui_scale_percent": 50}])
        self.assertEqual(window.cfg["ui_scale_percent"], 50)
