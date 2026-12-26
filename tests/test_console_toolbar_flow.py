"""Regression tests for the console toolbar's existing flow algorithm."""
import ast
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Size:
    def __init__(self, width, height):
        self._width, self._height = width, height

    def width(self):
        return self._width

    def height(self):
        return self._height


class Point:
    def __init__(self, x, y):
        self.x, self.y = x, y


class Rect:
    def __init__(self, x, y, width=None, height=None):
        if isinstance(x, Point):
            self._x, self._y = x.x, x.y
            self._width, self._height = y.width(), y.height()
        else:
            self._x, self._y, self._width, self._height = x, y, width, height

    def x(self):
        return self._x

    def y(self):
        return self._y

    def right(self):
        return self._x + self._width - 1


class Item:
    def __init__(self, width):
        self.size = Size(width, 32)
        self.geometry = None

    def sizeHint(self):
        return self.size

    def widget(self):
        return self

    def setGeometry(self, geometry):
        self.geometry = geometry


class ToolbarFlowTests(unittest.TestCase):
    def make_layout(self, widths):
        tree = ast.parse((ROOT / "ui_components.py").read_text(encoding="utf-8"))
        cls = next(n for n in tree.body if isinstance(n, ast.ClassDef)
                   and n.name == "FlowLayout")
        method = next(n for n in cls.body if isinstance(n, ast.FunctionDef)
                      and n.name == "do_layout")
        namespace = {"QSize": Size, "QPoint": Point, "QRect": Rect}
        exec(compile(ast.Module(body=[method], type_ignores=[]),
                     "<toolbar-flow>", "exec"), namespace)
        layout_class = type("FakeFlow", (), {
            "do_layout": namespace["do_layout"],
            "spacing": lambda self: 8,
        })
        layout = layout_class()
        layout.item_list = [Item(width) for width in widths]
        return layout

    def test_wide_console_all_tools_in_same_row(self):
        layout = self.make_layout([170, 230, 225, 230, 200, 765])
        height = layout.do_layout(Rect(0, 0, 2000, 100), False)
        self.assertEqual(height, 32)
        self.assertTrue(all(item.geometry.y() == 0 for item in layout.item_list))

    def test_smaller_console_wraps_group_together(self):
        layout = self.make_layout([170, 230, 225, 230, 200, 765])
        height = layout.do_layout(Rect(0, 0, 1220, 100), False)
        self.assertEqual(height, 72)
        self.assertEqual(layout.item_list[-1].geometry.y(), 40)
        self.assertTrue(all(item.geometry.y() == 0 for item in layout.item_list[:-1]))

    def test_height_calculation_does_not_move_widgets(self):
        layout = self.make_layout([170, 230, 225, 230, 200, 765])
        self.assertEqual(layout.do_layout(Rect(0, 0, 1220, 100), True), 72)
        self.assertTrue(all(item.geometry is None for item in layout.item_list))

    def test_group_order_starts_with_control_center(self):
        tree = ast.parse((ROOT / "gui.py").read_text(encoding="utf-8"))
        assignment = next(node for node in ast.walk(tree)
                          if isinstance(node, ast.Assign)
                          and any(isinstance(target, ast.Name)
                                  and target.id == "tool_buttons" for target in node.targets)
                          and isinstance(node.value, ast.Tuple))
        self.assertEqual([ast.unparse(n) for n in assignment.value.elts[5:]],
                         ["cyber_center_button", "patch_diff_button",
                          "achievement_button", "self.help_button"])

    def test_exact_width_and_surplus_use_whole_row(self):
        for width in (316, 349, 720):
            layout = self.make_layout([100, 100, 100])
            self.assertEqual(layout.do_layout(Rect(11, 0, width, 80), False), 32)
            rects = [item.geometry for item in layout.item_list]
            self.assertEqual(rects[-1].right(), 11 + width - 1)
            self.assertEqual([b.x() - a.right() - 1 for a, b in zip(rects, rects[1:])], [8, 8])
            widths = [r.right() - r.x() + 1 for r in rects]
            self.assertLessEqual(max(widths) - min(widths), 1)

    def test_group_receives_four_shares_and_wrap_uses_full_width(self):
        layout = self.make_layout([100, 100, 424])
        layout.item_list[-1]._flow_weight = 4
        layout.do_layout(Rect(0, 0, 700, 80), False)
        self.assertEqual([item.geometry.x() for item in layout.item_list], [0, 118, 236])
        self.assertEqual(layout.item_list[-1].geometry.right(), 699)
        layout.do_layout(Rect(0, 0, 500, 80), False)
        self.assertEqual(layout.item_list[1].geometry.right(), 499)
        self.assertEqual(layout.item_list[-1].geometry.right(), 499)
