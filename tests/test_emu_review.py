"""Local GitHub metadata responses only. No outbound requests or writes."""
import io
import json
import unittest
from unittest.mock import Mock

from emu_review import check_access, choices, labels, result_text


class ReadOnlyReviewTests(unittest.TestCase):
    def test_saved_urls_keep_distinct_branches(self):
        config = dict(emu_repo_url="https://github.com/Test/Emu.git", emu_branch="feature/one",
                      repo_url="test/emu", branch="release")
        profile = dict(EMUREPO="Test/Emu", patch_emu_repo_url="test/new")
        actions = dict(repository="test/emu", ref="release")
        self.assertEqual(choices(config, profile, actions, "Test/New"),
                         [("Test/Emu", "feature/one"), ("test/emu", "release"),
                          ("test/new", "master")])
        self.assertEqual(config["branch"], "release")

    def test_unsafe_targets_never_displayed_or_requested(self):
        for bad in ("https://user:password@github.com/org/repo", "org/..",
                    "https://example.test/a/b", "file:///a/b", "org/repo?secret=x"):
            self.assertEqual(choices({"repo_url": bad}, {}, {}, "org/good"),
                             [("org/good", "master")])
            read, fetch = Mock(), Mock()
            self.assertIsNone(check_access(bad, "main", read_token=read, opener=fetch))
            read.assert_not_called()
            fetch.assert_not_called()
        for ref in ("-wrong", "../bad", "x//y", "x.lock", "x\ny"):
            self.assertEqual(choices({"repo_url":"org/repo", "branch":ref}, {}, {}, "org/good"),
                             [("org/good", "master")])

    def check(self, metadata=None, branch=None, **options):
        replies = [metadata or {"full_name":"Org/Repo", "archived":False, "disabled":False,
                               "permissions":{"push":True}},
                   branch or {"name":"feature/test", "protected":True}]
        self.requests = []

        def fetch(req, timeout):
            self.requests.append(req)
            response = io.BytesIO(json.dumps(replies.pop(0)).encode())
            response.status = options.get("status", 200)
            response.geturl = lambda: options.get("url", req.full_url)
            return response

        return check_access("org/repo", "feature/test", read_token=lambda:"fixture", opener=fetch)

    def test_role_and_protection_are_separate(self):
        self.assertEqual(self.check(), (True, True))
        self.assertEqual([r.get_method() for r in self.requests], ["GET", "GET"])
        self.assertEqual(self.requests[1].full_url,
                         "https://api.github.com/repos/org/repo/branches/feature%2Ftest")
        self.assertTrue(all(r.data is None for r in self.requests))
        self.assertEqual(self.check(dict(full_name="Org/Repo", archived=False, disabled=False,
                                         permissions={"push":False})), (False, True))

    def test_unknown_does_not_grant_permissions(self):
        for status in (301, 401, 403, 404, 429, 500):
            self.assertIsNone(self.check(status=status))
        self.assertIsNone(self.check(url="https://example.test/other"))
        self.assertIsNone(self.check(branch={"name":"main","protected":False}))
        self.assertIsNone(self.check(branch={"name":"feature/test"}))
        for key, value in (("archived", True), ("disabled", True), ("full_name", "other/repo"),
                           ("permissions", {"push":"true"}), ("permissions", {})):
            data = dict(full_name="Org/Repo", archived=False, disabled=False, permissions={"push":True})
            data[key] = value
            self.assertIsNone(self.check(data))
            self.assertEqual(len(self.requests), 1)

    def test_missing_token_and_transport_failure(self):
        transport = Mock(side_effect=OSError("private diagnostic"))
        self.assertEqual(check_access("a/b", "main", read_token=lambda:"", opener=transport), "missing")
        transport.assert_not_called()
        self.assertIsNone(check_access("a/b", "main", read_token=lambda:"fixture", opener=transport))

    def test_six_locales(self):
        codes = ("de", "en", "gr", "it", "pl", "tr")
        self.assertEqual(len({labels(code)[2] for code in codes}), 6)
        for code in codes:
            self.assertTrue(all(labels(code)))
            self.assertEqual(len(labels(code)), 12)
            self.assertEqual(len({result_text(code, x) for x in
                                  (None, "missing", (True, True), (False, True), (True, False))}), 5)
        self.assertEqual(labels("el"), labels("gr"))

    def test_profile_read_keeps_credentials_out_of_choices(self):
        import tempfile
        from pathlib import Path
        from types import SimpleNamespace
        from unittest.mock import patch
        import paths
        from emu_review import saved_targets
        with tempfile.TemporaryDirectory() as d:
            config = Path(d) / "github.json"
            actions = Path(d) / "github_actions_preferences.json"
            config.write_text(json.dumps(dict(token="fixture-private", emu_repo_url="sample/emu",
                                               emu_branch="develop", repo_url="sample/p", branch="work")))
            actions.write_text(json.dumps(dict(repository="sample/actions", ref="main")))
            before = (config.read_bytes(), actions.read_bytes())
            with patch.object(paths, "GITHUB_CONF_FILE", config), \
                    patch.object(paths, "APP_PATHS", SimpleNamespace(config_dir=Path(d))):
                targets = saved_targets(SimpleNamespace(current_config={}), "sample/emu")
            self.assertEqual(targets, [("sample/emu","develop"), ("sample/p","work"),
                                       ("sample/actions","main")])
            self.assertEqual((config.read_bytes(), actions.read_bytes()), before)
