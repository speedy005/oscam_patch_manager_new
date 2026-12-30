"""Offline regression checks for the four local comparison choices."""
import ast
from pathlib import Path
import unittest
from workflow_comparison import TARGETS, verify_emu, format_export

ROOT = Path(__file__).resolve().parents[1]


class ComparisonTests(unittest.TestCase):
    def test_exact_target(self):
        for version in (802, 803):
            source = f"#define EMU_VERSION {version}\r\n".encode()
            verify_emu(source, version)
            for raw in (b"", source * 2, source.replace(b"\r", b"0"), b"#define EMU_VERSION 0"):
                with self.assertRaises(ValueError):
                    verify_emu(raw, version)
            with self.assertRaises(ValueError):
                verify_emu(source, 1605 - version)

    def test_export_target_and_version(self):
        for emu, name in [(802, "oscam-emu-new"), (803, "oscam-emu-803")]:
            base = "a" * 40
            header = (f"patch version: 1.2.3-456-{emu} (aaaaaaaa)\n"
                      "patch date: 2026-01-02\npatch modified by Test (01/01/2026)\n"
                      f"patch base commit: {base}\n")
            data = format_export(header, base, "b"*40, "c"*40, b"content", emu=emu)
            self.assertEqual(TARGETS[emu], "https://github.com/speedy005/" + name)
            self.assertIn(TARGETS[emu].encode(), data)
            self.assertIn(header.encode(), data)

    def test_dialog_dispatch(self):
        tree = ast.parse((ROOT / "gui_layout.py").read_bytes())
        calls = [node for node in ast.walk(tree) if isinstance(node, ast.Call)
                 and getattr(node.func, "attr", "") == "_start_patch_create"]
        options = [dict((k.arg, ast.literal_eval(k.value)) for k in c.keywords)
                   for c in calls if any(k.arg == "requested_emu" for k in c.keywords)]
        self.assertCountEqual([(o["git_patch"], o.get("workflow_patch", False), o["requested_emu"])
                               for o in options], [(True, w, e) for w in (False, True) for e in (802, 803)])

    def test_verification_before_export(self):
        for filename, method in (("git_patch.py", "_build"), ("workflow_comparison.py", "create_workflow_comparison")):
            tree = ast.parse((ROOT / filename).read_bytes())
            code = ast.unparse(next(n for n in tree.body if getattr(n, "name", "") == method))
            self.assertLess(code.index("verify_emu("), code.index("payload ="))


class UpdateCallbacks(unittest.TestCase):
    def test_installation_progress_log_and_restart(self):
        from types import SimpleNamespace
        from unittest.mock import Mock, patch
        import sys
        tree = ast.parse((ROOT / "gui_actions.py").read_bytes())
        methods = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)
                   and n.name in {"plugin_update_action", "_update_log"}]
        ns = dict(__file__=str(ROOT / "gui_actions.py"), closing=lambda owner: False,
                  QTime=Mock(), _gui_action_text=Mock())
        exec(compile(ast.Module(body=methods, type_ignores=[]), "gui_actions.py", "exec"), ns)
        for success, error in [(True, None), (False, None), (None, ValueError())]:
            window = Mock()
            owner = SimpleNamespace(_has_project_write_access=lambda path: True,
                                    update_in_progress=lambda: False, LANG="de",
                                    _offer_update_restart=Mock(), _update_failure=Mock())
            owner._update_log = lambda *a: ns["_update_log"](owner, *a)

            def task(action, complete, progress):
                progress(35, "Backup")
                complete(success, error)
                return True

            owner._start_update_task = task
            with patch.dict(sys.modules, update_changelog=SimpleNamespace(installation_window=lambda *a: window)):
                self.assertTrue(ns["plugin_update_action"](owner, "3.2.9"))
            window.advance.assert_called_once_with(35)
            self.assertIn("Backup", window.append_event.call_args.args[0])
            if success:
                window.close.assert_called_once()
            else:
                window.close.assert_not_called()
                window.show.assert_called_once()
            self.assertEqual(owner._offer_update_restart.called, bool(success))
            self.assertEqual(owner._update_failure.called, error is not None)
