"""Optional GitHub Actions client. No local build, repository or file mutations."""
from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

API = "https://api.github.com"
API_VERSION = "2026-03-10"
MAX_RESPONSE = 2 * 1024 * 1024
FORK_OWNER = "speedy005"
FORK_REPOSITORY = "speedy005/oscam-emu-new"
FORK_BRANCH = "master"
FORK_WEB_URL = "https://github.com/" + FORK_REPOSITORY + "/tree/" + FORK_BRANCH
UPSTREAM_REPOSITORY = "MOHAMED19OS/oscam-emu"
FORK_COMPARE_URL = ("https://github.com/" + FORK_REPOSITORY
                    + "/compare/master...MOHAMED19OS:oscam-emu:master")
FORK_METADATA_API = API + "/repos/" + FORK_REPOSITORY
# GitHub reports ahead/behind relative to HEAD: upstream is HEAD here.
FORK_COMPARE_API = (FORK_METADATA_API
                    + "/compare/speedy005:master...MOHAMED19OS:master?per_page=1")



def is_fork_target(repository, ref):
    try:
        return (normalize_repository(repository).casefold() == FORK_REPOSITORY
                and validate_ref(ref) == FORK_BRANCH)
    except ActionsError:
        return False


class ActionsError(Exception):
    """Safe-to-display error; never contains credentials or remote response bodies."""


class ForkStatusUnavailable(ActionsError):
    """The owner was verified, but a public comparison could not be read."""


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def normalize_repository(value: str) -> str:
    """Accept owner/repo or a plain HTTPS github.com repository URL."""
    value = value.strip()
    if "://" in value:
        try:
            url = urlsplit(value)
        except ValueError:
            raise ActionsError("Invalid GitHub repository URL.") from None
        if (url.scheme != "https" or url.netloc.lower() != "github.com"
                or url.query or url.fragment):
            raise ActionsError("Use an HTTPS github.com repository URL.")
        value = url.path.strip("/")
    value = value.removesuffix(".git")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]{0,38}/[A-Za-z0-9_.-]{1,100}", value):
        raise ActionsError("Use a repository in owner/name format.")
    if value.split("/")[1] in (".", ".."):
        raise ActionsError("Invalid repository name.")
    return value


def validate_ref(value: str) -> str:
    value = value.strip()
    if (not value or len(value) > 250 or value.startswith("-")
            or any(ord(c) < 33 or ord(c) == 127 for c in value)):
        raise ActionsError("Enter a valid branch or tag name.")
    return value


def validate_inputs(inputs):
    if (not isinstance(inputs, dict) or len(inputs) > 25
            or any(not isinstance(k, str) or not k or type(v) not in
                   (str, bool, int, float) or
                   (type(v) is float and not math.isfinite(v))
                   for k, v in inputs.items())):
        raise ActionsError("Workflow inputs must be an object with up to 25 scalar values.")
    return inputs


def _positive_id(value):
    if type(value) is not int or value <= 0:
        raise ActionsError("GitHub did not provide a valid numeric ID.")
    return value


@dataclass(frozen=True)
class ForkStatus:
    upstream_new: int
    own_commits: int

    @property
    def state(self):
        if self.upstream_new and self.own_commits:
            return "diverged"
        if self.upstream_new:
            return "behind"
        if self.own_commits:
            return "ahead"
        return "identical"


@dataclass(frozen=True)
class Workflow:
    id: int
    name: str
    path: str
    state: str


@dataclass(frozen=True)
class DispatchResult:
    run_id: int | None
    url: str


@dataclass(frozen=True)
class RunStatus:
    id: int
    status: str
    conclusion: str | None
    url: str


class _GitHubActionsTransport:
    def __init__(self, repository: str, token: str | None, *, opener=None, timeout=15):
        self.repository = normalize_repository(repository)
        self._token = token.strip() if token is not None else None
        if self._token is not None and (not self._token or not self._token.isascii() or any(
            ord(c) < 33 or ord(c) > 126 for c in self._token
        )):
            raise ActionsError("Provide a valid GitHub access token.")
        self._open = opener if opener is not None else build_opener(_NoRedirect()).open
        self._timeout = timeout
        self._root = f"{API}/repos/{self.repository}/actions"
        self.web_url = f"https://github.com/{self.repository}/actions"

    def _request(self, method, path, body=None):
        return self._request_url(method, self._root + path, body)

    def _request_url(self, method, url, body=None):
        # Extra endpoints: fixed identity read and credential-free fork reads.
        if not (url.startswith(self._root + "/") or
                (url == API + "/user" and method == "GET" and
                 self._token is not None and body is None) or
                (url in (FORK_METADATA_API, FORK_COMPARE_API) and method == "GET"
                 and self._token is None and body is None)):
            raise ActionsError("Unsupported GitHub API endpoint.")
        if self._token is None and (method != "GET" or body is not None):
            raise ActionsError("Public mode is read-only.")
        data = json.dumps(body).encode("utf-8") if body is not None else None
        headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": API_VERSION,
            "Content-Type": "application/json",
            "User-Agent": "PatchManager-GitHubActions",
        }
        if self._token is not None:
            headers["Authorization"] = "Bearer " + self._token
        request = Request(url, data=data, method=method, headers=headers)
        try:
            with self._open(request, timeout=self._timeout) as response:
                status = response.getcode()
                raw = response.read(MAX_RESPONSE + 1)
        except HTTPError as exc:
            code = exc.code
            exc.close()
            message = {
                401: "Token invalid or expired (401).",
                403: "Access denied or rate limit reached (403). Check Actions permissions.",
                404: "Repository, workflow or run not found (404). Check access and selection.",
                422: "GitHub rejected the request (422). Check branch, inputs and workflow_dispatch.",
                429: "GitHub rate limit reached (429). Try again later.",
            }.get(code, f"GitHub returned HTTP {code}.")
            raise ActionsError(message) from None
        except (URLError, OSError, ValueError):
            raise ActionsError("GitHub connection failed or timed out.") from None
        if len(raw) > MAX_RESPONSE:
            raise ActionsError("GitHub response exceeds the size limit.")
        if status == 204:
            return status, {}
        if status != 200:
            raise ActionsError(f"Unexpected GitHub response (HTTP {status}).")
        try:
            payload = json.loads(raw)
        except (ValueError, UnicodeError):
            raise ActionsError("Invalid GitHub JSON response.") from None
        if not isinstance(payload, dict):
            raise ActionsError("Unexpected GitHub response format.")
        return status, payload

class PublicGitHubActionsService(_GitHubActionsTransport):
    """Unauthenticated, read-only view of publicly visible workflow results.

    Never accesses environment credentials or legacy token configuration.
    No dispatch method is exposed.
    """

    def __init__(self, repository: str, *, opener=None, timeout=15):
        super().__init__(repository, None, opener=opener, timeout=timeout)

    def latest_run(self, workflow_file: str, branch: str):
        if not re.fullmatch(r"[A-Za-z0-9_.-]+\.ya?ml", workflow_file):
            raise ActionsError("Invalid workflow filename.")
        query = urlencode({"branch": validate_ref(branch), "per_page": 1})
        _, payload = self._request("GET", f"/workflows/{quote(workflow_file, safe='')}/runs?{query}")
        rows = payload.get("workflow_runs")
        if not isinstance(rows, list) or len(rows) > 1:
            raise ActionsError("Invalid public workflow run list.")
        if not rows:
            return None
        row = rows[0]
        if not isinstance(row, dict):
            raise ActionsError("Invalid public workflow run.")
        run_id = _positive_id(row.get("id"))
        status, conclusion = row.get("status"), row.get("conclusion")
        if not isinstance(status, str) or (conclusion is not None and not isinstance(conclusion, str)):
            raise ActionsError("Invalid public workflow run status.")
        return RunStatus(run_id, status, conclusion, f"{self.web_url}/runs/{run_id}")


class GitHubActionsService(_GitHubActionsTransport):
    """Authenticated, explicit workflow dispatch for developer mode."""

    def __init__(self, repository: str, token: str, *, opener=None, timeout=15):
        if not isinstance(token, str):
            raise ActionsError("Provide a valid GitHub access token.")
        super().__init__(repository, token, opener=opener, timeout=timeout)

    def can_open_fork_sync(self, ref):
        """Read identity only; no synchronization or repository write."""
        if not is_fork_target(self.repository, ref):
            return False
        status, payload = self._request_url("GET", API + "/user")
        login = payload.get("login")
        return (status == 200 and isinstance(login, str)
                and login.casefold() == FORK_OWNER)

    def read_fork_status(self, ref):
        """Check owner freshly, then read the public comparison without credentials.

        None denotes a non-owner or wrong target. An error never becomes zero commits.
        """
        if not self.can_open_fork_sync(ref):
            return None
        try:
            return self._read_public_fork_status()
        except ActionsError:
            # This path is reached only after a successful authenticated check.
            raise ForkStatusUnavailable("Public fork comparison unavailable. Retry later or review GitHub manually.") from None

    def _read_public_fork_status(self):
        public = _GitHubActionsTransport(FORK_REPOSITORY, None, opener=self._open,
                                         timeout=self._timeout)
        status, metadata = public._request_url("GET", FORK_METADATA_API)
        parent = metadata.get("parent")
        if (status != 200 or metadata.get("fork") is not True
                or str(metadata.get("full_name", "")).casefold() != FORK_REPOSITORY
                or metadata.get("default_branch") != FORK_BRANCH
                or not isinstance(parent, dict)
                or str(parent.get("full_name", "")).casefold() != UPSTREAM_REPOSITORY.casefold()
                or parent.get("default_branch") != FORK_BRANCH):
            raise ActionsError("Unexpected fork parent or default branch. Review GitHub manually.")
        status, comparison = public._request_url("GET", FORK_COMPARE_API)
        ahead, behind = comparison.get("ahead_by"), comparison.get("behind_by")
        if (status != 200 or type(ahead) is not int or type(behind) is not int
                or ahead < 0 or behind < 0):
            raise ActionsError("GitHub did not return valid fork commit counts.")
        expected = "diverged" if ahead and behind else "ahead" if ahead else "behind" if behind else "identical"
        if comparison.get("status") != expected:
            raise ActionsError("GitHub returned inconsistent fork comparison data.")
        return ForkStatus(upstream_new=ahead, own_commits=behind)

    def list_workflows(self):
        workflows = []
        # Explicit bound prevents an indefinitely long network operation.
        for page in range(1, 11):
            _, payload = self._request("GET", f"/workflows?per_page=100&page={page}")
            rows = payload.get("workflows")
            if not isinstance(rows, list):
                raise ActionsError("Invalid workflow list returned by GitHub.")
            for row in rows:
                if not isinstance(row, dict):
                    raise ActionsError("Invalid workflow entry returned by GitHub.")
                workflows.append(Workflow(_positive_id(row.get("id")),
                    str(row.get("name", "")), str(row.get("path", "")),
                    str(row.get("state", ""))))
            if len(rows) < 100 or (
                type(payload.get("total_count")) is int
                and len(workflows) >= payload["total_count"]
            ):
                return workflows
        raise ActionsError("Repository contains more than 1000 workflows.")

    def dispatch(self, workflow_id, ref, inputs=None):
        """One explicit dispatch; never retry a POST automatically."""
        workflow_id = _positive_id(workflow_id)
        body = {"ref": validate_ref(ref)}
        if inputs is not None:
            validate_inputs(inputs)
            if inputs:
                body["inputs"] = inputs
        status, payload = self._request("POST", f"/workflows/{workflow_id}/dispatches", body)
        if status == 204:
            # Older API responses have no run identifier. Do not guess from the
            # latest run, which could belong to another user or push.
            return DispatchResult(None, self.web_url)
        run_id = _positive_id(payload.get("workflow_run_id"))
        return DispatchResult(run_id, f"{self.web_url}/runs/{run_id}")

    def get_run(self, run_id):
        run_id = _positive_id(run_id)
        _, payload = self._request("GET", f"/runs/{run_id}")
        if payload.get("id") != run_id or not isinstance(payload.get("status"), str):
            raise ActionsError("GitHub returned an unexpected workflow run.")
        conclusion = payload.get("conclusion")
        if conclusion is not None and not isinstance(conclusion, str):
            raise ActionsError("GitHub returned an invalid run conclusion.")
        return RunStatus(run_id, payload["status"], conclusion,
                         f"{self.web_url}/runs/{run_id}")
