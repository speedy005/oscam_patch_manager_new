"""Offline credential storage and repair flag tests; no real token or keyring access."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
from github_actions_preferences import ActionsPreferences, ActionsVault, SERVICE
from github_actions_service import ActionsError

class PreferencesTests(unittest.TestCase):
    def setUp(self):
        self.store = Mock()
        self.prefs = ActionsPreferences(self.store)

    def test_only_allowed_fields_written(self):
        self.prefs.save("https://github.com/Test/Repo.git", "master", 42)
        self.store.write.assert_called_once_with(
            {"repository": "Test/Repo", "ref": "master", "workflow_id": 42}, preserve_keys=())

    def test_load_ignores_unknown_fields(self):
        self.store.read.return_value = {"repository": "Test/Repo", "ref": "master",
                                        "workflow_id": 42, "token": "not-used", "inputs": {}}
        self.assertEqual(self.prefs.load(), {"repository": "Test/Repo", "ref": "master", "workflow_id": 42})

    def test_reject_invalid(self):
        for args in [("https://evil.example/a/b", "master", 1), ("a/b", "-x", 1), ("a/b", "master", True)]:
            with self.assertRaises(ActionsError):
                self.prefs.save(*args)
        self.store.write.assert_not_called()

    def test_clear(self):
        self.prefs.clear()
        self.store.write.assert_called_once_with({}, preserve_keys=())

    def test_no_secret_in_error(self):
        self.store.read.side_effect = ValueError("SECRET")
        with self.assertRaisesRegex(ActionsError, "^Saved Actions settings could not be read.$"):
            self.prefs.load()

class VaultTests(unittest.TestCase):
    def setUp(self):
        self.vault = ActionsVault.__new__(ActionsVault)
        self.vault.backend = Mock()

    def test_repository_binding(self):
        self.vault.put("Test/Repo", "fake-token")
        self.vault.backend.set_password.assert_called_once_with(SERVICE, "test/repo", "fake-token")
        self.vault.get("test/other")
        self.vault.backend.get_password.assert_called_once_with(SERVICE, "test/other")

    def test_removal_bound_to_repository(self):
        self.vault.backend.get_password.return_value = "fake-token"
        self.vault.delete("Test/Repo")
        self.vault.backend.delete_password.assert_called_once_with(SERVICE, "test/repo")

    def test_invalid_token_not_saved(self):
        with self.assertRaises(ActionsError):
            self.vault.put("test/repo", "invalid token")
        self.vault.backend.set_password.assert_not_called()

    def test_error_redaction(self):
        self.vault.backend.set_password.side_effect = RuntimeError("fake-token")
        with self.assertRaisesRegex(ActionsError, "^Actions token could not be stored securely.$"):
            self.vault.put("test/repo", "fake-token")

    def test_no_non_windows_backend(self):
        with patch("github_actions_preferences.sys.platform", "linux"):
            with self.assertRaises(ActionsError):
                ActionsVault()

class RuntimeRepairTests(unittest.TestCase):
    def test_force_reinstall_only_on_repair(self):
        import first_start
        for repair in (False, True):
            with patch("installer_runtime._strict_lock_path", return_value=Path("requirements-lock.txt")), patch.object(
                    first_start.subprocess, "run", return_value=Mock(returncode=0)) as run:
                # The actual OS/temp directory is used; subprocess calls are mocked.
                with tempfile.TemporaryDirectory() as temp:
                    managed = Path(temp) / "runtime"
                    self.assertTrue(first_start.install_requirements(managed, [], True, repair=repair))
                command = run.call_args_list[0].args[0]
                self.assertIn("--require-hashes", command)
                self.assertIn("--only-binary=:all:", command)
                self.assertEqual("--force-reinstall" in command, repair)
                self.assertEqual(run.call_args_list[1].args[0][-1], "check")

if __name__ == "__main__":
    unittest.main()
