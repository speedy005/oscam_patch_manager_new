"""Offline regression tests; never contact GitHub."""
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
from urllib.error import HTTPError, URLError

from github_actions_service import (
    API_VERSION, ActionsError, GitHubActionsService, PublicGitHubActionsService, MAX_RESPONSE,
    normalize_repository, validate_inputs, validate_ref, _NoRedirect,
)
from build_service import OSCamBuildService
from application_services import ServiceError


class Response(io.BytesIO):
    def __init__(self, value=None, status=200, raw=None):
        super().__init__(raw if raw is not None else json.dumps(value).encode())
        self.status = status

    def getcode(self):
        return self.status


class ActionsTests(unittest.TestCase):
    def client(self, *responses):
        mock = Mock(side_effect=responses)
        return GitHubActionsService("example/project", "test-token", opener=mock), mock

    def test_normalize_repo(self):
        self.assertEqual(normalize_repository("https://github.com/example/project.git"), "example/project")
        self.assertEqual(normalize_repository("example/project"), "example/project")

    def test_reject_unsafe_repository(self):
        for value in ("http://github.com/a/b", "https://evil.example/a/b", "https://user@github.com/a/b",
                      "a/..", "a/b?secret=x", "https://github.com/a/b#x", "a/b/c",
                      "https://github.com:443/a/b"):
            with self.subTest(value=value), self.assertRaises(ActionsError):
                normalize_repository(value)

    def test_ref_and_input_validation(self):
        self.assertEqual(validate_ref("release/v1"), "release/v1")
        for value in ("", "-option", "main\nother"):
            with self.assertRaises(ActionsError):
                validate_ref(value)
        for value in ([], {"a": {}}, {"": "x"}, {"a": float("nan")}, {str(i): i for i in range(26)}):
            with self.assertRaises(ActionsError):
                validate_inputs(value)

    def test_token_validation(self):
        for token in ("", "a\nb", "bad token"):
            with self.assertRaises(ActionsError):
                GitHubActionsService("example/project", token)

    def test_list_workflows_and_headers(self):
        client, opener = self.client(Response({"total_count": 1, "workflows": [
            {"id": 13, "name": "CI", "path": ".github/workflows/ci.yml", "state": "active"}
        ]}))
        workflows = client.list_workflows()
        self.assertEqual((workflows[0].id, workflows[0].name), (13, "CI"))
        request = opener.call_args.args[0]
        self.assertEqual(request.get_method(), "GET")
        self.assertEqual(request.full_url, "https://api.github.com/repos/example/project/actions/workflows?per_page=100&page=1")
        self.assertEqual(request.get_header("Authorization"), "Bearer test-token")
        self.assertEqual(request.get_header("X-github-api-version"), API_VERSION)

    def test_pagination(self):
        row = {"name": "CI", "path": "ci.yml", "state": "active"}
        client, opener = self.client(
            Response({"total_count": 101, "workflows": [dict(row, id=i) for i in range(1, 101)]}),
            Response({"total_count": 101, "workflows": [dict(row, id=101)]}),
        )
        self.assertEqual(len(client.list_workflows()), 101)
        self.assertEqual(opener.call_count, 2)

    def test_dispatch_and_exact_run(self):
        client, opener = self.client(
            Response({"workflow_run_id": 88, "html_url": "https://untrusted.invalid"}),
            Response({"id": 88, "status": "in_progress", "conclusion": None}),
            Response({"id": 88, "status": "completed", "conclusion": "success"}),
        )
        result = client.dispatch(13, "master", {"mode": "test"})
        self.assertEqual(result.run_id, 88)
        self.assertEqual(result.url, "https://github.com/example/project/actions/runs/88")
        request = opener.call_args.args[0]
        self.assertEqual(request.get_method(), "POST")
        self.assertEqual(request.full_url, "https://api.github.com/repos/example/project/actions/workflows/13/dispatches")
        self.assertEqual(json.loads(request.data), {"ref": "master", "inputs": {"mode": "test"}})
        self.assertEqual(client.get_run(88).status, "in_progress")
        self.assertEqual(client.get_run(88).conclusion, "success")
        self.assertEqual(opener.call_count, 3)

    def test_dispatch_default_inputs_omitted(self):
        client, opener = self.client(Response({"workflow_run_id": 12}))
        client.dispatch(1, "master", {})
        self.assertEqual(json.loads(opener.call_args.args[0].data), {"ref": "master"})

    def test_legacy_dispatch_without_run_id(self):
        client, opener = self.client(Response(status=204, raw=b""))
        result = client.dispatch(13, "master")
        self.assertIsNone(result.run_id)
        self.assertEqual(result.url, client.web_url)
        self.assertEqual(opener.call_count, 1)

    def test_failure_is_not_success(self):
        client, _ = self.client(Response({"id": 1, "status": "completed", "conclusion": "failure"}))
        self.assertEqual(client.get_run(1).conclusion, "failure")

    def test_mismatched_run_rejected(self):
        client, _ = self.client(Response({"id": 2, "status": "completed", "conclusion": "success"}))
        with self.assertRaises(ActionsError):
            client.get_run(1)

    def test_http_errors_redacted_and_no_retry(self):
        for code in (301, 401, 403, 404, 422, 429, 500):
            with self.subTest(code=code):
                client, opener = self.client(HTTPError("https://api.github.com", code,
                    "test-token", {}, io.BytesIO(b"test-token")))
                with self.assertRaises(ActionsError) as err:
                    client.dispatch(1, "master")
                self.assertIn(str(code), str(err.exception))
                self.assertNotIn("test-token", str(err.exception))
                self.assertEqual(opener.call_count, 1)

    def test_no_redirect(self):
        self.assertIsNone(_NoRedirect().redirect_request(None, None, 302, "", {}, "https://evil.invalid"))

    def test_network_error_no_retry(self):
        client, opener = self.client(URLError("test-token"))
        with self.assertRaises(ActionsError) as err:
            client.dispatch(1, "master")
        self.assertNotIn("test-token", str(err.exception))
        self.assertEqual(opener.call_count, 1)

    def test_invalid_or_oversized_response(self):
        for raw in (b"not-json", b"[]", b"x" * (MAX_RESPONSE + 1), b"{}"):
            with self.subTest(size=len(raw)):
                client, _ = self.client(Response(raw=raw))
                with self.assertRaises(ActionsError):
                    client.list_workflows()

    def test_invalid_workflow_id(self):
        client, opener = self.client()
        with self.assertRaises(ActionsError):
            client.dispatch(-1, "master")
        opener.assert_not_called()


class PublicActionsTests(unittest.TestCase):
    def public_client(self, *responses):
        mock = Mock(side_effect=responses)
        return PublicGitHubActionsService("example/project", opener=mock), mock

    def test_public_status_does_not_read_environment_token(self):
        with patch.dict(os.environ, {"GITHUB_ACTIONS_TOKEN": "private-token", "GITHUB_TOKEN": "another-token"}):
            client, opener = self.public_client(Response({"workflow_runs": [
                {"id": 88, "status": "completed", "conclusion": "success",
                 "html_url": "https://untrusted.invalid"}
            ]}))
            run = client.latest_run("ci.yml", "main")
        request = opener.call_args.args[0]
        self.assertEqual(request.get_method(), "GET")
        self.assertIsNone(request.get_header("Authorization"))
        self.assertIsNone(request.data)
        self.assertEqual(request.full_url,
                         "https://api.github.com/repos/example/project/actions/workflows/ci.yml/runs?branch=main&per_page=1")
        self.assertEqual(run.url, "https://github.com/example/project/actions/runs/88")
        self.assertEqual(run.conclusion, "success")

    def test_public_service_has_no_dispatch(self):
        client, opener = self.public_client()
        self.assertFalse(hasattr(client, "dispatch"))
        with self.assertRaises(ActionsError):
            client._request("POST", "/workflows/1/dispatches", {"ref": "main"})
        opener.assert_not_called()

    def test_public_get_cannot_send_body(self):
        client, opener = self.public_client()
        with self.assertRaises(ActionsError):
            client._request("GET", "/workflows", {"secret": "no"})
        opener.assert_not_called()

    def test_public_no_runs_is_not_success(self):
        client, _ = self.public_client(Response({"workflow_runs": []}))
        self.assertIsNone(client.latest_run("ci.yml", "main"))

    def test_public_in_progress_and_failure_preserved(self):
        for status, conclusion in (("in_progress", None), ("completed", "failure")):
            with self.subTest(status=status, conclusion=conclusion):
                client, _ = self.public_client(Response({"workflow_runs": [
                    {"id": 12, "status": status, "conclusion": conclusion}]}))
                run = client.latest_run("ci.yaml", "main")
                self.assertEqual((run.status, run.conclusion), (status, conclusion))

    def test_public_invalid_workflow_path(self):
        client, opener = self.public_client()
        for value in ("../ci.yml", ".github/workflows/ci.yml", "ci.yml?x=y", "ci.json"):
            with self.subTest(value=value), self.assertRaises(ActionsError):
                client.latest_run(value, "main")
        opener.assert_not_called()

    def test_public_branch_is_encoded(self):
        client, opener = self.public_client(Response({"workflow_runs": []}))
        client.latest_run("ci.yml", "release/v1")
        self.assertIn("branch=release%2Fv1", opener.call_args.args[0].full_url)

    def test_public_malformed_response_rejected(self):
        for payload in ({}, {"workflow_runs": [None]},
                        {"workflow_runs": [{"id": 0, "status": "completed"}]},
                        {"workflow_runs": [{"id": 1, "status": 7}]},
                        {"workflow_runs": [{"id": 1, "status": "completed", "conclusion": {}}]}):
            with self.subTest(payload=payload):
                client, _ = self.public_client(Response(payload))
                with self.assertRaises(ActionsError):
                    client.latest_run("ci.yml", "main")

    def test_public_rate_limit_does_not_fall_back_to_credentials(self):
        client, opener = self.public_client(HTTPError("https://api.github.com", 429,
                      "rate limit", {}, io.BytesIO(b"private-token")))
        with patch.dict(os.environ, {"GITHUB_ACTIONS_TOKEN": "private-token"}):
            with self.assertRaises(ActionsError) as err:
                client.latest_run("ci.yml", "main")
        self.assertNotIn("private-token", str(err.exception))
        self.assertEqual(opener.call_count, 1)
        self.assertIsNone(opener.call_args.args[0].get_header("Authorization"))

    def test_developer_rejects_missing_token(self):
        with self.assertRaises(ActionsError):
            GitHubActionsService("example/project", None)


class LocalBuildRegression(unittest.TestCase):
    def test_local_service_remains_confirmed_disposable(self):
        digest = "f" * 64
        trial = Mock(return_value=digest)
        service = OSCamBuildService(trial=trial)
        with tempfile.TemporaryDirectory(dir=".") as location:
            repo = Path(location).resolve()
            args = (repo, "git", "a" * 40, "b" * 40, b"example patch", 802)
            plan = service.preview(*args)
            with self.assertRaises(ServiceError):
                service.run(*args, "wrong")
            trial.assert_not_called()
            self.assertEqual(service.run(*args, plan["confirmation_token"])["binary_sha256"], digest)
            self.assertFalse(service.run_gui_confirmed(*args, approved=True)["activated"])
            self.assertEqual(trial.call_count, 2)
            with self.assertRaises(ServiceError):
                service.run_gui_confirmed(*args)
            self.assertEqual(trial.call_count, 2)


if __name__ == "__main__":
    unittest.main()
