"""Presentation and availability regressions, without network or profile writes."""
from subprocess import TimeoutExpired
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from patch_status import display_author, method_label, overview, status_label, ui_labels
from renew_status_dialog import renew_dialog_text
from startup_status_checks import network_result, probe_repository, status_text
from patch_plan import PATCH_CHOICES, select_variant


class StatusChecks(unittest.TestCase):
    def test_partial_connectivity(self):
        for result in ("timeout", "denied", "unverified", "git"):
            self.assertEqual(network_result([result, "online"]), "online")
            self.assertEqual(network_result([result]), "unverified")
        self.assertEqual(network_result([]), "unverified")

    @patch("subprocess.run")
    def test_git_head_requires_success(self, run):
        for code, output, error, expected in (
            (0, b"a"*40+b"\tHEAD\n", b"", "online"),
            (0, b"welcome", b"", "unverified"),
            (0, b"", b"", "unverified"),
            (1, b"", b"403", "denied"),
            (1, b"", b"SSL certificate error", "unverified"),
        ):
            run.return_value = SimpleNamespace(returncode=code, stdout=output, stderr=error)
            self.assertEqual(probe_repository("git", "https://example.invalid", 1), expected)
        run.side_effect = TimeoutExpired("git", 1)
        self.assertEqual(probe_repository("git", "test", 1), "timeout")
        run.side_effect = FileNotFoundError()
        self.assertEqual(probe_repository("git", "test", 1), "git")
        self.assertEqual(probe_repository(None, "test", 1), "git")

    def test_six_languages_and_author(self):
        languages = ("de", "en", "gr", "it", "pl", "tr")
        for lang in languages:
            for blank in (None, "", "   "):
                self.assertEqual(display_author(blank, lang), ui_labels(lang)[2])
            self.assertEqual(display_author("A & B", lang), "A & B")
            self.assertEqual(renew_dialog_text(lang)[0], ui_labels(lang)[1])
            self.assertIn("[RENEW-STATUS]", status_label(lang))
            for result in ("online", "git", "timeout", "denied", "unverified"):
                self.assertTrue(status_text(lang, result))
            for flags, tag in [((True, False, False), "CLASSIC"), ((True, True, False), "GITHUB"),
                               ((False, False, True), "AUTOMATION")]:
                self.assertTrue(method_label(lang, *flags).startswith("["+tag+"]"))
            title, rows = overview(lang)
            self.assertTrue(title)
            self.assertEqual(len(rows), 11)
            self.assertTrue(all(k and v for k,v in rows))
        self.assertEqual(len({ui_labels(lang)[0] for lang in languages}), 6)
        self.assertEqual(overview("el"), overview("gr"))

    def test_no_additional_variant_permissions(self):
        self.assertEqual(PATCH_CHOICES, ("standard",))
        for version in (802, 803):
            with self.assertRaises(ValueError):
                select_variant(f"speedy-{version}", version)
