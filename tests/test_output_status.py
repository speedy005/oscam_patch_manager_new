"""Release 3.1.3 – exercise the GUI callback without a display or network."""
import ast
from dataclasses import replace
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch
import zipfile

from oscam_revision import RevisionResult
from portable_patch_files import output_details, show_output_details


class StatusTests(unittest.TestCase):
    def setUp(self):
        tree = ast.parse((Path(__file__).resolve().parents[1] / "gui_actions.py").read_text("utf-8-sig"))
        fn = next(node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)
                  and node.name == "on_update_check_finished")
        scope = {"get_selected_stream_repo_url": lambda: "https://example.invalid",
                 "_gui_action_text": lambda owner, key: key}
        exec(compile(ast.Module(body=[fn], type_ignores=[]), "<status>", "exec"), scope)
        self.callback = scope[fn.name]
        self.gui = SimpleNamespace(LANG="de", status_label=Mock(), info_text=object(),
                                   _system_check_display_finished=True, append_info=Mock())
        helpers = SimpleNamespace(fit_revision_label=Mock())
        texts = SimpleNamespace(TEXTS={"de": {"oscam_uptodate": "aktuell"}})
        modules = patch.dict(sys.modules, {"gui_helpers": helpers, "translations": texts})
        modules.start()
        self.addCleanup(modules.stop)
        self.fit = helpers.fit_revision_label
        sha = "a"*40
        self.current = RevisionResult("current", "122", "122", sha, sha, (sha, sha))

    def deliver(self, result, refresh=False):
        self.gui._oscam_revision_result = result
        self.callback(self.gui, result.state == "update", result.remote_rev, refresh_only=refresh)

    def test_equal_checks_still_refresh_status(self):
        for result in (self.current, replace(self.current), RevisionResult("invalid"),
                       RevisionResult("invalid"), self.current):
            self.deliver(result)
        self.assertEqual(self.fit.call_count, 5)
        self.assertEqual(self.gui.append_info.call_count, 3)

    def test_changed_commit_and_refresh(self):
        self.deliver(self.current, refresh=True)
        self.assertFalse(self.gui.append_info.called)
        self.deliver(self.current)
        for sha in ("b"*40, "b"*40, "c"*40):
            self.deliver(replace(self.current, state="update", remote_rev="123",
                                 remote=sha, heads=(sha, sha)))
        self.assertEqual(self.gui.append_info.call_count, 3)

    def test_startup_keeps_only_latest_pending_status(self):
        self.gui._system_check_display_finished = False
        self.deliver(self.current)
        self.deliver(replace(self.current))
        self.assertIn("r122", self.gui._pending_oscam_info_html)
        sha = "b"*40
        self.deliver(replace(self.current, state="update", remote_rev="123",
                             remote=sha, heads=(sha, sha)))
        self.assertIsNone(self.gui._pending_oscam_info_html)
        self.assertIn("123", self.gui._pending_revision_update_line)
        self.assertFalse(self.gui.append_info.called)


class FileDetails(unittest.TestCase):
    def test_dynamic_values_and_translations(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder).resolve() / "a & b.patch"
            path.write_bytes(b"\xef\xbb\xbfpatch version: 2.26.07-11966-802 (5905109e)\r\n" + b"x"*2048)
            labels = set()
            for lang in ("de", "en", "gr", "it", "pl", "tr"):
                text = output_details(path, lang)
                labels.add(text.split("</b>")[0])
                self.assertIn("2.26.07-11966-802 (5905109e)", text)
                amount = f"{path.stat().st_size / 1024:.2f}"
                self.assertIn((amount if lang == "en" else amount.replace(".", ",")) + " KiB", text)
                self.assertEqual(text.count("</span></b>"), 4)
                self.assertIn(str(path).replace("&", "&amp;"), text)
                self.assertEqual(text.count("a &amp; b.patch"), 2)
                self.assertEqual(text.count("color:"), 4)
            self.assertEqual(len(labels), 6)
            self.assertEqual(output_details(path, "el"), output_details(path, "gr"))
            path.write_bytes(b"no version")
            self.assertIn("Unbekannt", output_details(path, "de"))
            self.assertIn("0,01 KiB", output_details(path, "de"))

    def test_localized_kib_and_bold_values(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder).resolve() / "test.patch"
            path.write_bytes(b"patch version: 2.26.07-11966-802\n".ljust(1536))
            for lang in ("de", "en", "gr", "it", "pl", "tr"):
                rows = output_details(path, lang).split("<br>")
                self.assertIn("1.50 KiB" if lang == "en" else "1,50 KiB", rows[1])
                self.assertTrue(all(r.startswith("<b>") and r.endswith("</span></b>") for r in rows))
                self.assertEqual(len({r.split("color:")[1][:7] for r in rows}), 4)

    def test_zip_uses_archived_revision_and_actual_zip_size(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder).resolve() / "archive.zip"
            with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
                z.writestr("emu.patch", b"patch version: 2.26.07-11967-803\n"+b"x"*4096)
            gui = SimpleNamespace(LANG="en", append_info=Mock())
            show_output_details(gui, None, path, member="emu.patch")
            _, html, level = gui.append_info.call_args.args
            self.assertEqual(level, "html")
            self.assertIn("2.26.07-11967-803", html)
            self.assertIn(f"{path.stat().st_size / 1024:.2f} KiB", html)
            self.assertIn("archive.zip", html)
            show_output_details(gui, None, path.parent / "missing.patch")
            self.assertEqual(gui.append_info.call_args.args[-1], "warning")
