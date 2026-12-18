"""Read-only comparison of local and verified upstream OSCam source commits."""
from dataclasses import dataclass
from pathlib import Path
import os
import re
import subprocess
import tempfile

from oscam_source_integration import IntegrationError, resolve_current_oscam_base

from patch_automation_text import _LANGS, _MESSAGES, message

@dataclass(frozen=True)
class RevisionResult:
    state: str
    local_rev: str = ""
    remote_rev: str = ""
    local: str = ""
    remote: str = ""

    def display(self):
        def label(rev, commit):
            return f"r{rev} · {commit[:10]}" if rev and commit else "?"
        before = label(self.local_rev, self.local)
        after = label(self.remote_rev, self.remote)
        return before if self.state == "current" else f"{before} → {after}"


def error_kind(exc):
    text = str(exc).lower()
    if isinstance(exc, subprocess.TimeoutExpired) or "timed out" in text or "timeout" in text:
        return "timeout"
    if any(v in text for v in ("could not resolve", "name resolution", "name or service not known", "getaddrinfo", "no such host")):
        return "dns"
    if any(v in text for v in ("couldn't connect", "failed to connect", "connection refused", "connection reset", "network is unreachable", "no route to host", "ssl", "tls")):
        return "network"
    if "oscam upstream sync pending:" in text:
        return "sync_pending"
    if "diverged" in text:
        return "history"
    if isinstance(exc, ValueError) or "no unique" in text or "no verifiable" in text or "invalid oscam" in text:
        return "invalid"
    return "fetch"


def revision_at(run, commit):
    if not re.fullmatch(r"[a-f0-9]{40}", commit):
        raise ValueError("commit")
    header = run("show", commit + ":globals.h")
    for macro in ("CS_VERSION", "OSCAM_VERSION", "VERSION"):
        values = re.findall(r'(?m)^[ \t]*#[ \t]*define[ \t]+' + macro + r'[ \t]+"([^"]+)"', header)
        if values:
            revision = re.fullmatch(r'[^"\s]+-([0-9]{1,10})', values[0])
            if len(values) != 1 or not revision:
                raise ValueError("globals.h")
            return revision[1]
    raise ValueError("globals.h")


def inspect_revision(repo, git):
    """Fetch only into a disposable object store. Do not change the user's checkout."""
    local = local_rev = remote = remote_rev = ""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_TERMINAL_PROMPT="0", GIT_NO_REPLACE_OBJECTS="1", LC_ALL="C")
    try:
        with tempfile.TemporaryDirectory(prefix="oscam-revision-") as tmp:
            def call(path, *args, check=True):
                return subprocess.run([git, "-C", str(path), *args], env=env, capture_output=True,
                                      text=True, errors="replace", timeout=30, check=check)

            def run(*args):
                return call(tmp, *args).stdout.strip()

            run("init", "--bare", "--quiet", "--template=", "--object-format=sha1")
            if (Path(repo) / ".git").exists():
                local = call(repo, "rev-parse", "--verify", "HEAD^{commit}").stdout.strip()
                obj = call(repo, "rev-parse", "--path-format=absolute", "--git-path", "objects").stdout.strip()
                if not Path(obj).is_dir() or any(c in obj for c in "\r\n"):
                    raise ValueError("objects")
                Path(tmp, "objects/info/alternates").write_bytes((Path(obj).as_posix()+"\n").encode())
                local_rev = revision_at(run, local)
            remote, _ = resolve_current_oscam_base(tmp, git=git, environment=env)
            remote_rev = revision_at(run, remote)
            if not local:
                state = "local"
            elif local == remote:
                state = "current"
            elif int(remote_rev) < int(local_rev) or call(tmp, "merge-base", "--is-ancestor", local, remote, check=False).returncode:
                state = "history"
            else:
                state = "update"
    except (OSError, ValueError, IntegrationError, subprocess.SubprocessError) as exc:
        state = error_kind(exc)
    return RevisionResult(state, local_rev, remote_rev, local, remote)
