"""Qt-free, confirmation-bound GitHub fast-forward upload service."""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import re
import stat
import tempfile
from pathlib import Path
from urllib.parse import urlsplit

from application_services import ServiceError
from platform_services import ProcessRunner

_SHA = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})\Z")
_BRANCH = re.compile(r"[A-Za-z0-9][A-Za-z0-9._/-]{0,199}\Z")


def verified_upload(result, remote, commits):
    """Match the service receipt to the approved branch tips and target."""
    return (isinstance(result, dict) and result.get("verified") is True
            and result.get("remote") == remote and result.get("commits") == commits)


class GitHubUploadService:
    """Plan and push reviewed commits without force or credential-bearing URLs."""
    def __init__(self, *, runner=None, git=None):
        self.runner = runner or ProcessRunner(output_limit=256 * 1024)
        self.git = git

    def _git_path(self):
        if self.git:
            return self.git
        from git_compat import select_git
        candidate, rejected = select_git()
        if candidate is None:
            raise ServiceError("prerequisite", "No compatible Git executable is available.")
        return candidate.path

    @staticmethod
    def _remote(remote_url):
        if not isinstance(remote_url, str) or "\0" in remote_url:
            raise ServiceError("configuration", "Invalid GitHub remote URL.")
        parsed = urlsplit(remote_url)
        parts = parsed.path.strip("/").split("/")
        if (parsed.scheme != "https" or parsed.hostname != "github.com" or parsed.port is not None
                or parsed.username is not None or parsed.password is not None or parsed.query or parsed.fragment
                or len(parts) != 2 or any(not re.fullmatch(r"[A-Za-z0-9_.-]+", p) for p in parts)):
            raise ServiceError("security", "Upload target must be a credential-free HTTPS GitHub repository URL.")
        return f"https://github.com/{parts[0]}/{parts[1].removesuffix('.git')}.git"

    def _run(self, git, args, *, cwd=None, env=None, timeout=30, check=True, cancel=None):
        result = self.runner.run([git, *args], cwd=cwd, env=env, timeout=timeout, cancel=cancel)
        stdout = result.stdout.decode("utf-8", "replace") if isinstance(result.stdout, bytes) else str(result.stdout or "")
        stderr = result.stderr.decode("utf-8", "replace") if isinstance(result.stderr, bytes) else str(result.stderr or "")
        if check and result.returncode:
            raise ServiceError("system", (stderr or stdout or "Git command failed.")[-4000:])
        return result.returncode, stdout, stderr

    @staticmethod
    def _refs(refs):
        if not isinstance(refs, dict) or not refs or len(refs) > 8:
            raise ServiceError("configuration", "Upload must contain one to eight branch commits.")
        clean = {}
        for branch, commit in refs.items():
            if (not isinstance(branch, str) or not _BRANCH.fullmatch(branch)
                    or branch.startswith("-") or ".." in branch or "//" in branch
                    or branch.endswith((".", ".lock", "/")) or "@{" in branch):
                raise ServiceError("security", "Invalid Git branch name.")
            if not isinstance(commit, str) or not _SHA.fullmatch(commit):
                raise ServiceError("integrity", "Upload commit must be a full Git object ID.")
            clean[branch] = commit
        return dict(sorted(clean.items()))

    def _remote_heads(self, git, remote_url, branches, *, env=None, cancel=None):
        args = ["ls-remote", "--heads", remote_url, *(f"refs/heads/{b}" for b in branches)]
        _, output, _ = self._run(git, args, env=env, timeout=45, cancel=cancel)
        result = {}
        for line in output.splitlines():
            fields = line.split("\t")
            if len(fields) != 2 or not _SHA.fullmatch(fields[0]) or not fields[1].startswith("refs/heads/"):
                raise ServiceError("integrity", "GitHub returned an invalid branch listing.")
            branch = fields[1][len("refs/heads/"):]
            if branch in result:
                raise ServiceError("integrity", "GitHub returned duplicate branch entries.")
            result[branch] = fields[0]
        return result

    def preview(self, repo, remote_url, refs):
        project = Path(repo).expanduser()
        absolute = Path(os.path.abspath(os.fspath(project)))
        cursor = Path(absolute.anchor)
        for part in absolute.parts[1:]:
            cursor /= part
            if cursor.is_symlink():
                raise ServiceError("integrity", "Upload repository path traverses a symbolic link.")
        project = absolute.resolve(strict=True)
        if not project.is_dir():
            raise ServiceError("configuration", "Upload source is not a directory.")
        remote = self._remote(remote_url)
        refs = self._refs(refs)
        git = self._git_path()
        _, top, _ = self._run(git, ["rev-parse", "--show-toplevel"], cwd=project)
        if Path(top.strip()).resolve() != project:
            raise ServiceError("integrity", "Upload source must be the exact Git repository root.")
        _, head, _ = self._run(git, ["rev-parse", "--verify", "HEAD"], cwd=project)
        head = head.strip()
        if not _SHA.fullmatch(head):
            raise ServiceError("integrity", "Upload source HEAD is invalid.")
        _, status, _ = self._run(git, ["status", "--porcelain=v2", "--untracked-files=all"], cwd=project)
        _, remote_out, _ = self._run(git, ["remote", "get-url", "origin"], cwd=project, check=False)
        if remote_out.strip():
            configured = self._remote(remote_out.strip())
            if configured != remote:
                raise ServiceError("security", "Configured Git origin does not match the confirmed GitHub target.")
        heads = self._remote_heads(git, remote, refs)
        if set(heads) != set(refs):
            raise ServiceError("conflict", "Every upload branch must already exist on GitHub.")
        plan = {"operation": "github.upload", "repo": str(project), "remote": remote,
                "head": head, "status_sha256": hashlib.sha256(status.encode()).hexdigest(),
                "expected_remote_heads": heads, "commits": refs}
        token = hashlib.sha256(json.dumps(plan, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        return {**plan, "confirmation_token": token}

    def upload(self, repo, remote_url, refs, confirmation_token, *, username, token,
               progress=None, cancel=None):
        plan = self.preview(repo, remote_url, refs)
        if not isinstance(confirmation_token, str) or not hmac.compare_digest(
                plan["confirmation_token"], confirmation_token):
            raise ServiceError("conflict", "Upload preview is stale or confirmation token is invalid.")
        if (not isinstance(username, str) or not username.strip() or "\n" in username or "\0" in username
                or not isinstance(token, str) or not token or "\n" in token or "\0" in token):
            raise ServiceError("prerequisite", "GitHub credentials are missing or invalid.")
        git = self._git_path()
        repo = Path(plan["repo"])
        # Re-read source state immediately before push and bind it to the preview.
        check = self.preview(repo, plan["remote"], plan["commits"])
        if not hmac.compare_digest(check["confirmation_token"], confirmation_token):
            raise ServiceError("conflict", "Source or GitHub changed after upload preview.")
        for branch, commit in plan["commits"].items():
            _, _, _ = self._run(git, ["cat-file", "-e", f"{commit}^{{commit}}"], cwd=repo, cancel=cancel)
            code, _, _ = self._run(git, ["merge-base", "--is-ancestor", plan["expected_remote_heads"][branch], commit],
                                  cwd=repo, check=False, cancel=cancel)
            if code != 0:
                raise ServiceError("conflict", "Upload is not a fast-forward from the confirmed GitHub head.")
        if progress:
            progress("push")
        with tempfile.TemporaryDirectory(prefix="opm-github-askpass-") as temp:
            askdir = Path(temp)
            if os.name != "nt":
                os.chmod(askdir, 0o700)
            script = askdir / "askpass.py"
            script.write_text(
                "import os,sys\np=' '.join(sys.argv[1:]).lower()\n"
                "print(os.environ.get('OPM_GITHUB_USERNAME','') if ('username' in p or 'user' in p) "
                "else os.environ.get('OPM_GITHUB_TOKEN',''),end='')\n", encoding="utf-8")
            env = os.environ.copy()
            env.update({"OPM_GITHUB_USERNAME": username, "OPM_GITHUB_TOKEN": token,
                        "GIT_TERMINAL_PROMPT": "0", "GIT_ASKPASS_REQUIRE": "force",
                        "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull})
            if os.name == "nt":
                launcher = askdir / "askpass.cmd"
                launcher.write_text(f'@echo off\r\n"{os.sys.executable}" "{script}" %*\r\n', encoding="utf-8")
            else:
                launcher = askdir / "askpass.sh"
                launcher.write_text(f'#!/bin/sh\nexec "{os.sys.executable}" "{script}" "$@"\n', encoding="utf-8")
                os.chmod(launcher, 0o700)
            hooks = askdir / "empty-hooks"
            hooks.mkdir(mode=0o700)
            env["GIT_ASKPASS"] = str(launcher)
            before = self._remote_heads(git, plan["remote"], plan["commits"], env=env)
            if before != plan["expected_remote_heads"]:
                raise ServiceError("conflict", "GitHub branch changed after upload preview.")
            specs = [f"{commit}:refs/heads/{branch}" for branch, commit in plan["commits"].items()]
            command = ["-c", f"core.hooksPath={hooks}", "-c", "credential.helper=", "push"]
            if len(specs) > 1:
                command.append("--atomic")
            command.extend([plan["remote"], *specs])
            try:
                self._run(git, command, cwd=repo, env=env, timeout=600, cancel=cancel)
                after = self._remote_heads(git, plan["remote"], plan["commits"], env=env)
                if after != plan["commits"]:
                    raise ServiceError("integrity", "GitHub upload did not verify to the requested commit IDs.")
            except ServiceError as exc:
                message = str(exc).replace(token, "[redacted]").replace(f"{username}:{token}", f"{username}:[redacted]")
                raise ServiceError(exc.code, message) from exc
        if progress:
            progress("verified")
        return {"status": "ok", "operation": "github.upload", "remote": plan["remote"],
                "commits": plan["commits"], "verified": True}
