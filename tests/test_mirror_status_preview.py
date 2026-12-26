import ast
from pathlib import Path
import threading
import unittest
from unittest.mock import patch
from types import SimpleNamespace
import subprocess

from mirror_status_preview import (MirrorPreview, parallel_status, preview_labels,
                                   inspect_mirror_preview, valid_preview)
from oscam_revision import RevisionResult

ROOT = Path(__file__).resolve().parents[1]
PREVIEW = MirrorPreview("12091", "a" * 40)


class MirrorPreviewTests(unittest.TestCase):
    def test_slow_full_check_keeps_preview_separate(self):
        release = threading.Event()
        seen = []

        def full():
            if not release.wait(2):
                raise AssertionError("preview was not delivered")
            return RevisionResult("current")

        def preview(value):
            seen.append(("preview", value))
            release.set()

        parallel_status(full, lambda: PREVIEW, preview,
                        lambda result: seen.append(("final", result)), delay=0.01)
        self.assertEqual(seen, [("preview", PREVIEW), ("final", RevisionResult("current"))])

    def test_fast_full_check_has_no_preview(self):
        seen = []
        parallel_status(lambda: RevisionResult("local"), lambda: PREVIEW,
                        lambda value: seen.append(("preview", value)),
                        lambda result: seen.append(("final", result)))
        self.assertEqual(seen, [("final", RevisionResult("local"))])

    def test_network_failure_keeps_mirror_information_separate(self):
        seen = []
        parallel_status(lambda: RevisionResult("timeout"), lambda: PREVIEW,
                        lambda value: seen.append(value), lambda result: seen.append(result))
        self.assertEqual(seen, [PREVIEW, RevisionResult("timeout")])
        self.assertIn("Streamboard-Vergleich nicht verfügbar", preview_labels(PREVIEW, "de", failed=True)[0])

    def test_conflicting_full_result_not_replaced(self):
        seen = []
        parallel_status(lambda: RevisionResult("history"), lambda: PREVIEW,
                        lambda value: seen.append(value), lambda result: seen.append(result))
        self.assertEqual(seen, [RevisionResult("history")])

    def test_invalid_preview(self):
        self.assertFalse(valid_preview(MirrorPreview("bad", "a"*40)))
        self.assertIsNone(preview_labels(RevisionResult("current"), "de"))

    def test_readonly_mirror_validation_with_mock_git(self):
        head = PREVIEW.commit
        replies = ["", head + "\tHEAD\n", "", head + "\n",
                   '#define CS_VERSION "2.0.0-12091"\n', head + "\tHEAD\n"]
        with patch("mirror_status_preview.subprocess.run", side_effect=[
                SimpleNamespace(stdout=reply) for reply in replies]) as run:
            self.assertEqual(inspect_mirror_preview("git"), PREVIEW)
            for call in run.call_args_list:
                self.assertIn("timeout", call.kwargs)
                self.assertEqual(call.kwargs["env"]["GIT_TERMINAL_PROMPT"], "0")
            self.assertNotIn("checkout", [call.args[0][3] for call in run.call_args_list])
        replies[-1] = "b"*40 + "\tHEAD\n"
        with patch("mirror_status_preview.subprocess.run", side_effect=[
                SimpleNamespace(stdout=reply) for reply in replies]):
            self.assertIsNone(inspect_mirror_preview("git"))

    def test_timeout_does_not_claim_success(self):
        with patch("mirror_status_preview.subprocess.run", side_effect=subprocess.TimeoutExpired("git", 1)):
            self.assertIsNone(inspect_mirror_preview("git"))

    def test_preview_handler_is_presentation_only(self):
        tree = ast.parse((ROOT / "gui_git.py").read_text(encoding="utf-8-sig"))
        handlers = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)
                    and n.name in ("_receive_mirror_status_preview", "_show_mirror_status_preview")]
        self.assertEqual(len(handlers), 2)
        text = "\n".join(ast.unparse(n) for n in handlers)
        for marker in ("_oscam_revision_result", "current_rev", "last_remote_rev",
                       "_oscam_update_available", "save_local_revision", "_start_patch_create"):
            self.assertNotIn(marker, text)
