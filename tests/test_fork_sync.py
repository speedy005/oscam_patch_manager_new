"""Offline checks for the owner-only, read-only browser handoff."""
import io
import json
import unittest
from unittest.mock import Mock
from urllib.error import HTTPError, URLError

from github_actions_service import (
    ActionsError, ForkStatusUnavailable, GitHubActionsService, PublicGitHubActionsService,
    FORK_WEB_URL, FORK_COMPARE_URL, FORK_METADATA_API, FORK_COMPARE_API, is_fork_target,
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
        self.assertEqual(FORK_COMPARE_URL, "https://github.com/speedy005/oscam-emu-new/compare/master...MOHAMED19OS:oscam-emu:master")

    def metadata(self, **overrides):
        data = {"full_name":"speedy005/oscam-emu-new", "fork":True,
                "default_branch":"master",
                "parent":{"full_name":"MOHAMED19OS/oscam-emu","default_branch":"master"}}
        data.update(overrides)
        return Response(data)

    def test_upstream_direction_and_no_token_on_public_reads(self):
        client, opener = self.client(
            Response({"login":"speedy005"}), self.metadata(),
            Response({"ahead_by":3,"behind_by":7,"status":"diverged"}))
        result = client.read_fork_status("master")
        self.assertEqual((result.upstream_new,result.own_commits,result.state),(3,7,"diverged"))
        reqs = [x.args[0] for x in opener.call_args_list]
        self.assertEqual([x.get_method() for x in reqs], ["GET","GET","GET"])
        self.assertEqual([x.full_url for x in reqs], ["https://api.github.com/user",
            FORK_METADATA_API, "https://api.github.com/repos/speedy005/oscam-emu-new/compare/speedy005:master...MOHAMED19OS:master?per_page=1"])
        self.assertEqual(reqs[0].get_header("Authorization"),"Bearer test-secret")
        self.assertIsNone(reqs[1].get_header("Authorization"))
        self.assertIsNone(reqs[2].get_header("Authorization"))
        self.assertTrue(all(x.data is None for x in reqs))

    def test_all_commit_states(self):
        for ahead,behind,api_status,local_state in (
            (0,0,"identical","identical"), (0,7,"behind","ahead"),
            (3,0,"ahead","behind"), (3,7,"diverged","diverged")):
            with self.subTest(ahead=ahead,behind=behind):
                client,_=self.client(Response({"login":"speedy005"}),self.metadata(),
                    Response({"ahead_by":ahead,"behind_by":behind,"status":api_status}))
                self.assertEqual(client.read_fork_status("master").state,local_state)

    def test_non_owner_and_wrong_branch_do_not_read_fork(self):
        client,opener=self.client(Response({"login":"other"}))
        self.assertIsNone(client.read_fork_status("master"))
        self.assertEqual(opener.call_count,1)
        client,opener=self.client()
        self.assertIsNone(client.read_fork_status("emu-802"))
        opener.assert_not_called()

    def test_unexpected_parent_or_branch_rejected(self):
        for metadata in (self.metadata(fork=False),
                         self.metadata(default_branch="main"),
                         self.metadata(parent={"full_name":"other/repo","default_branch":"master"}),
                         self.metadata(parent={"full_name":"MOHAMED19OS/oscam-emu","default_branch":"main"}),
                         self.metadata(parent=None)):
            client,opener=self.client(Response({"login":"speedy005"}),metadata)
            with self.assertRaises(ActionsError):
                client.read_fork_status("master")
            self.assertEqual(opener.call_count,2)

    def test_invalid_or_inconsistent_counts_not_reported_as_current(self):
        for data in ({}, {"ahead_by":True,"behind_by":0,"status":"ahead"},
                     {"ahead_by":-1,"behind_by":0,"status":"ahead"},
                     {"ahead_by":0,"behind_by":"0","status":"identical"},
                     {"ahead_by":3,"behind_by":7,"status":"identical"}):
            with self.subTest(data=data):
                client,_=self.client(Response({"login":"speedy005"}),self.metadata(),Response(data))
                with self.assertRaises(ActionsError):
                    client.read_fork_status("master")

    def test_public_read_error_is_not_zero(self):
        client,opener=self.client(Response({"login":"speedy005"}),self.metadata(),
             HTTPError(FORK_COMPARE_API,403,"test-secret",{},io.BytesIO(b"test-secret")))
        with self.assertRaises(ForkStatusUnavailable) as err:
            client.read_fork_status("master")
        self.assertNotIn("test-secret",str(err.exception))
        self.assertEqual(opener.call_count,3)

    def test_new_endpoints_cannot_send_authenticated_requests(self):
        client,opener=self.client()
        for url in (FORK_COMPARE_API,FORK_METADATA_API):
            with self.assertRaises(ActionsError):
                client._request_url("GET",url)
        opener.assert_not_called()
        public=PublicGitHubActionsService("speedy005/oscam-emu-new",opener=opener)
        self.assertFalse(hasattr(public,"read_fork_status"))
        with self.assertRaises(ActionsError):
            public._request_url("POST",FORK_COMPARE_API)
        opener.assert_not_called()
