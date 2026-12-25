import ast
from pathlib import Path
import threading
import unittest

from startup_status_checks import collect_status_checks
from mirror_status_preview import PREVIEW_DELAY
from test_revision_blink import fake_gui

ROOT = Path(__file__).resolve().parents[1]


class StartupStatusTests(unittest.TestCase):
    def test_concurrent_checks_keep_original_row_order(self):
        items = tuple(range(5))
        barrier = threading.Barrier(len(items), timeout=3)
        seen = []

        def check(item):
            barrier.wait()
            return item % 2 == 0

        self.assertEqual(collect_status_checks(items, check, lambda: False, seen.append),
                         [True, False, True, False, True])
        self.assertCountEqual(seen, items)

    def test_cancelled_before_start(self):
        def forbidden(_):
            self.fail("cancelled startup must not start another check")
        self.assertIsNone(collect_status_checks([1, 2], forbidden, lambda: True, forbidden))
        self.assertEqual(collect_status_checks([], forbidden, lambda: False, forbidden), [])

    def test_cancellation_does_not_emit_success_for_remaining_results(self):
        cancelled = threading.Event()
        seen = []
        def completed(item):
            seen.append(item)
            cancelled.set()
        result = collect_status_checks(range(5), lambda _: True,
                                       cancelled.is_set, completed)
        self.assertIsNone(result)
        self.assertEqual(len(seen), 1)

    def test_initial_start_after_initialization_no_fixed_delay(self):
        source = (ROOT / "gui.py").read_text(encoding="utf-8")
        self.assertIn("QTimer.singleShot(0, self._start_initial_status_checks)", source)
        self.assertNotIn("QTimer.singleShot(1500, self.start_oscam_update_check)", source)
        self.assertNotIn("QTimer.singleShot(2000, lambda: self.run_full_system_check", source)
        tree = ast.parse(source)
        method = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)
                      and n.name == "_start_initial_status_checks")
        ns = {"closing": lambda owner: owner.closed}
        exec(compile(ast.Module(body=[method], type_ignores=[]), "<startup>", "exec"), ns)
        calls = []
        class Owner:
            closed = False
            def run_full_system_check(self, *, clear_log):
                calls.append(("system", clear_log))
            def start_oscam_update_check(self):
                calls.append("revision")
        owner = Owner()
        ns[method.name](owner)
        self.assertEqual(calls, [("system", False), "revision"])
        owner.closed = True
        ns[method.name](owner)
        self.assertEqual(len(calls), 2)
        owner.closed = False
        owner._oscam_revision_worker = object()
        ns[method.name](owner)
        self.assertEqual(calls[-1], ("system", False))

    def test_preview_earlier_without_shortening_blink_or_validation(self):
        self.assertEqual(PREVIEW_DELAY, 1.0)
        source = (ROOT / "gui.py").read_text(encoding="utf-8")
        tree = ast.parse(source)
        fn = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)
                  and n.name == "_system_check_finished")
        code = ast.unparse(fn)
        self.assertLess(code.index("self._maybe_start_revision_blink()"),
                        code.index("self.check_for_update_on_start()"))
        animation = fake_gui()
        self.assertTrue(hasattr(animation, "_start_revision_blink"))

    def test_system_worker_uses_existing_checks_and_real_results(self):
        code = (ROOT / "system_check.py").read_text(encoding="utf-8")
        ast.parse(code)
        self.assertIn("collect_status_checks(repo_list, probe, cancelled, progress_completed)", code)
        self.assertIn("zip(repo_list, statuses)", code)
        self.assertIn("if statuses is None:", code)
