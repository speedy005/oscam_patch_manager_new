"""Offline checks for the owner-only, read-only browser handoff."""
import io
import json
import unittest
from unittest.mock import Mock
from urllib.error import HTTPError, URLError

from github_actions_service import (
    ActionsError, GitHubActionsService, PublicGitHubActionsService,
    FORK_WEB_URL, FORK_COMPARE_URL, is_fork_target,
)


class Response(io.BytesIO):
    def __init__(self, value=None, status=200):
        super().__init__(json.dumps(value).encode())
        self.status = status

    def getcode(self):
        return self.status


class ForkSyncTests(unittest.TestCase):
    def client(self, *responses, repo="speedy005/oscam-emu-new"):
        opener = Mock(side_effect=responses)
        return GitHubActionsService(repo, "test-secret", opener=opener), opener

    def test_owner_identity_get_only(self):
        client, opener = self.client(Response({"login": "Speedy005"}))
        self.assertTrue(client.can_open_fork_sync("master"))
        req = opener.call_args.args[0]
        self.assertEqual(req.full_url, "https://api.github.com/user")
        self.assertEqual(req.get_method(), "GET")
        self.assertEqual(req.get_header("Authorization"), "Bearer test-secret")
        self.assertIsNone(req.data)
        self.assertEqual(opener.call_count, 1)

    def test_other_accounts_and_invalid_identity(self):
        for payload in ({"login": "other"}, {"login": "speedy005-other"}, {},
                        {"login": 1}, {"login": ["speedy005"]}):
            with self.subTest(payload=payload):
                client, _ = self.client(Response(payload))
                self.assertFalse(client.can_open_fork_sync("master"))

    def test_repo_and_branch_restricted(self):
        for repo, ref in (("speedy005/Oscam-emu", "master"),
                          ("another/oscam-emu-new", "master"),
                          ("speedy005/oscam-emu-new", "emu-802"),
                          ("speedy005/oscam-emu-new", "Master")):
            with self.subTest(repo=repo, ref=ref):
                client, opener = self.client(repo=repo)
                self.assertFalse(client.can_open_fork_sync(ref))
                opener.assert_not_called()
        self.assertTrue(is_fork_target("https://github.com/SPEEDY005/OSCAM-EMU-NEW.git", "master"))

    def test_identity_errors_redacted(self):
        for failure in (HTTPError("https://api.github.com/user", 401, "test-secret", {}, io.BytesIO(b"test-secret")),
                        URLError("test-secret")):
            client, opener = self.client(failure)
            with self.assertRaises(ActionsError) as err:
                client.can_open_fork_sync("master")
            self.assertNotIn("test-secret", str(err.exception))
            self.assertEqual(opener.call_count, 1)

    def test_no_cached_identity(self):
        client, opener = self.client(Response({"login": "speedy005"}), Response({"login": "different"}))
        self.assertTrue(client.can_open_fork_sync("master"))
        self.assertFalse(client.can_open_fork_sync("master"))
        self.assertEqual(opener.call_count, 2)

    def test_public_no_identity_endpoint(self):
        opener = Mock()
        public = PublicGitHubActionsService("speedy005/oscam-emu-new", opener=opener)
        self.assertFalse(hasattr(public, "can_open_fork_sync"))
        with self.assertRaises(ActionsError):
            public._request_url("GET", "https://api.github.com/user")
        opener.assert_not_called()

    def test_identity_endpoint_write_and_other_hosts_disallowed(self):
        client, opener = self.client()
        for method, url in (("POST", "https://api.github.com/user"),
                            ("GET", "https://example.invalid/user"),
                            ("POST", "https://api.github.com/repos/speedy005/oscam-emu-new/merge-upstream")):
            with self.assertRaises(ActionsError):
                client._request_url(method, url)
        opener.assert_not_called()

    def test_fixed_browser_links_without_tokens(self):
        self.assertEqual(FORK_WEB_URL, "https://github.com/speedy005/oscam-emu-new/tree/master")
        self.assertEqual(FORK_COMPARE_URL, "https://github.com/speedy005/oscam-emu-new/compare")
