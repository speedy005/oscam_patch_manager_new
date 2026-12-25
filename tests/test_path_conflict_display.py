import tempfile
import unittest
from pathlib import Path

from local_git_diagnostics import LocalGitResult, path_conflict_summary, same_display_path


class PathConflictDisplayTests(unittest.TestCase):
    def test_conflict_is_explicit_and_never_creates_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            active = Path(tmp) / "managed"
            program = Path(tmp) / "portable"
            program.mkdir()
            result = path_conflict_summary(active, program,
                                           LocalGitResult("missing"),
                                           LocalGitResult("readable"), "de")
            self.assertIn("Pfadkonflikt", result)
            self.assertIn(str(active), result)
            self.assertIn(str(program), result)
            self.assertFalse(active.exists())
            self.assertEqual(list(program.iterdir()), [])

    def test_not_repository_and_unreadable(self):
        for state in ("not_repository", "not_directory", "unreadable"):
            self.assertIn("Pfadkonflikt", path_conflict_summary(
                "/active", "/portable", LocalGitResult(state),
                LocalGitResult("readable"), "de"))

    def test_same_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            self.assertTrue(same_display_path(path, path / "."))
            self.assertIn("denselben Pfad", path_conflict_summary(
                path, path / ".", LocalGitResult("readable"),
                LocalGitResult("readable"), "de"))

    def test_two_usable_paths_and_unknown_state(self):
        for lang in ("de", "en", "it", "pl", "tr", "el", "gr"):
            result = path_conflict_summary("/active", "/portable",
                                           LocalGitResult("readable"),
                                           LocalGitResult("readable"), lang)
            self.assertIn("/active", result)
            self.assertIn("/portable", result)
        self.assertIn("unterscheiden", path_conflict_summary(
            "/active", "/portable", LocalGitResult("no_git"),
            LocalGitResult("no_git"), "de"))
