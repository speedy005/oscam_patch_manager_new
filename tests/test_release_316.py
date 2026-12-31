"""Small screens, monitor ordering and audio dispatch without external services."""
import ast
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import Mock

from sound_routing import SOUND_NAMES, sound_text

ROOT = Path(__file__).resolve().parents[1]


def source(name):
    return ast.parse((ROOT / name).read_text(encoding="utf-8"))


class Release316Tests(unittest.TestCase):
    def test_monitor_order_and_endpoint(self):
        node = next(n for n in ast.walk(source("system_check.py"))
                    if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "repo_list")
        names = [entry.elts[1].value for entry in node.value.elts]
        idx = names.index("speedy OSCam Emu") + 1
        self.assertEqual(names[idx], "speedy OSCam Emu New")
        self.assertEqual(names.count(names[idx]), 1)
        self.assertEqual(node.value.elts[idx].elts[2].value,
                         "https://github.com/speedy005/oscam-emu-new")

    def test_six_sound_dialogs(self):
        titles = set()
        for lang in ("de", "en", "gr", "it", "pl", "tr"):
            labels = sound_text(lang)
            titles.add(labels[0])
            self.assertEqual(len(labels), 5 + len(SOUND_NAMES))
            self.assertTrue(all(labels))
        self.assertEqual(len(titles), 6)

    def test_no_direct_player_in_legacy_callers(self):
        for file in ("starter.py", "startup.py", "github_patch_upload.py",
                     "patch_operations.py", "gui_logs.py"):
            code = (ROOT / file).read_text(encoding="utf-8")
            self.assertNotIn("winsound.", code, file)
            self.assertNotIn('"paplay"', code, file)

    def test_auto_and_saved_scale(self):
        tree = source("gui_scaling.py")
        tree.body = [n for n in tree.body if getattr(n, "name", "") in
                     ("scale_percent", "initial_percent") or
                     (isinstance(n, ast.Assign) and isinstance(n.value, ast.Constant))]
        ns = {}
        exec(compile(tree, "gui_scaling.py", "exec"), ns)
        scale = ns["initial_percent"]
        screen = Mock()
        area = screen.availableGeometry.return_value
        for width, height in ((1366, 768), (1280, 720), (1920, 1080)):
            area.width.return_value = width
            area.height.return_value = height
            for dpi in (96, 120, 144):
                screen.logicalDotsPerInch.return_value = dpi
                auto = scale(screen, None)
                self.assertGreaterEqual(auto, 50)
                self.assertLessEqual(auto, 100)
                if width < 1400 or dpi > 96:
                    self.assertLess(auto, 100)
                for saved in (50, 55, 75, 100, 125, 150, 200):
                    self.assertEqual(scale(screen, saved), saved)
        screen.devicePixelRatio.assert_not_called()

    def test_muting_invalidates_queued_and_pending_audio(self):
        tree = source("ui_sound.py")
        methods = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)
                   and n.name in ("_deliver", "_submit", "_stop_all", "_loading_timeout")]
        ns = {}
        exec(compile(ast.Module(methods, []), "ui_sound.py", "exec"), ns)
        manager = SimpleNamespace(_generation=0, _effects={"click": Mock()},
                                  _processes={}, _windows_fallback=False,
                                  _waiting={"login": 8}, _pending={"click": 7}, _play_on_gui=Mock(), _fallback=Mock())
        manager._submit = lambda name: ns["_submit"](manager, name)
        ns["_stop_all"](manager)
        self.assertEqual(manager._waiting, {})
        ns["_loading_timeout"](manager, "click", 7)
        ns["_deliver"](manager, "click", 0)
        manager._fallback.assert_not_called()
        manager._play_on_gui.assert_not_called()
        ns["_deliver"](manager, "exit", 1)
        manager._play_on_gui.assert_called_once_with("exit")

    def test_resetting_height_does_not_multiply_width(self):
        tree = source("gui_scaling.py")
        update = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)
                      and n.name == "update")
        ns = {"self": SimpleNamespace(metrics={})}
        exec(compile(ast.Module([update], []), "gui_scaling.py", "exec"), ns)
        scale = ns["update"]
        widget = object()
        width = 250
        for _ in range(10):
            for axis, value in enumerate((width, 34)):
                result = scale(widget, ("minimum", axis), value, None, lambda x: round(x * 1.5))
                if axis == 0:
                    width = result
            self.assertEqual(width, 375)

    def test_wrapped_rows_and_small_screen_limits(self):
        tree = source("gui_scaling.py")
        tree.body = [n for n in tree.body if getattr(n, "name", "") in
                     ("scale_percent", "initial_percent", "fit_percent") or
                     (isinstance(n, ast.Assign) and isinstance(n.value, ast.Constant))]
        ns = {}
        exec(compile(tree, "gui_scaling.py", "exec"), ns)
        scale, fit = ns["initial_percent"], ns["fit_percent"]
        self.assertEqual((ns["MIN_PERCENT"], ns["MAX_PERCENT"]), (50, 200))
        for w, h in ((1280, 720), (1366, 768)):
            area = SimpleNamespace(width=lambda: w, height=lambda: h)
            screen = SimpleNamespace(availableGeometry=lambda: area, logicalDotsPerInch=lambda: 96)
            current = scale(screen, None)
            self.assertTrue(50 < current < 75)
            self.assertEqual(fit(current, area, area), current)
            wrapped = SimpleNamespace(width=lambda: w, height=lambda: h + 40)
            self.assertLess(fit(current, area, wrapped), current)
            self.assertEqual(fit(50, area, wrapped), 50)
            screen.logicalDotsPerInch = lambda: 120
            self.assertLess(scale(screen, None), current)
            self.assertEqual(scale(screen, 75), 75)
            self.assertEqual(scale(screen, 25), 50)
            self.assertEqual(scale(screen, 250), 200)

    def test_saved_scale_skips_automatic_adjustment(self):
        tree = source("gui_scaling.py")
        method = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)
                      and n.name == "fit_initial_layout")
        ns = {}
        exec(compile(ast.Module([method], []), "gui_scaling.py", "exec"), ns)
        for saved in (50, 60, 75, 100, 200):
            state = SimpleNamespace(automatic=False, percent=saved, window=Mock())
            ns["fit_initial_layout"](state)
            self.assertEqual(state.percent, saved)
            state.window._fit_all_button_texts.assert_not_called()

    def test_large_translated_buttons_do_not_grow_grid(self):
        method = next(n for n in ast.walk(source("gui_support.py"))
                      if isinstance(n, ast.FunctionDef) and n.name == "reflow")
        ns = {}
        exec(compile(ast.Module([method], []), "gui_support.py", "exec"), ns)
        grid = Mock()
        grid.adjacent_pair = None
        grid.min_item_width, grid._last_columns = 400, 0
        grid.parent.return_value.interface_scale.percent = 200
        grid.layout.horizontalSpacing.return_value = 12
        margins = grid.layout.contentsMargins.return_value
        margins.left.return_value = margins.right.return_value = 20
        grid.container.contentsRect.return_value.width.return_value = 2420
        item = grid.layout.takeAt.return_value.widget.return_value
        item.property.return_value = False
        item.sizeHint.return_value.width.return_value = 820
        item.minimumWidth.return_value = 440
        for _ in range(3):
            grid.layout.count.side_effect = [6, 5, 4, 3, 2, 1, 0]
            ns["reflow"](grid)
            self.assertEqual(grid._last_columns, 2)
