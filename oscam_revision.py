"""Read-only comparison of local and verified upstream OSCam source commits."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import os
import re
import subprocess
import tempfile

from paths import STREAMBOARD_OSCAM_URL, SPEEDY_OSCAM_URL
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from mirror_status_preview import MirrorPreview

from patch_automation_text import _LANGS, _MESSAGES, message

# The two status readers use the same fixed public endpoints as the GUI.
SYNC_UPSTREAMS = ("https://git.streamboard.info/common/oscam.git", SPEEDY_OSCAM_URL.removesuffix(".git") + ".git")
UPSTREAMS = (STREAMBOARD_OSCAM_URL, SPEEDY_OSCAM_URL.removesuffix(".git") + ".git")


@dataclass(frozen=True)
class RevisionResult:
    state: str
    local_rev: str = ""
    remote_rev: str = ""
    local: str = ""
    remote: str = ""
    heads: tuple[str, ...] = ()
    # Informational only. A single mirror is never a verified remote pair.
    mirror_preview: MirrorPreview | None = None
    lag_revisions: tuple[str, ...] = ()

    def display(self):
        def label(rev, commit):
            return f"r{rev} · {commit[:10]}" if rev and commit else "?"
        before = label(self.local_rev, self.local)
        after = label(self.remote_rev, self.remote)
        return before if self.state == "current" else f"{before} → {after}"


_ONLINE_ONLY = {
    "es": ("Base OSCam en línea verificada", "Sin copia local de OSCam"),
    "pt": ("Base OSCam online verificada", "Sem cópia local de OSCam"),
    "de": ("OSCam-Online-Basis geprüft", "Lokale OSCam-Basis nicht ausgecheckt"),
    "en": ("Online OSCam base verified", "Local OSCam base not checked out"),
    "it": ("Base OSCam online verificata", "Base OSCam locale non estratta"),
    "pl": ("Zweryfikowano bazę OSCam online", "Brak lokalnej kopii roboczej bazy OSCam"),
    "tr": ("Çevrimiçi OSCam tabanı doğrulandı", "Yerel OSCam tabanı alınmadı"),
    "gr": ("Η online βάση OSCam επαληθεύτηκε", "Δεν υπάρχει τοπικό checkout της βάσης OSCam"),
}


def online_only_status(result, lang):
    """Display-only: never equate a verified remote with an existing local HEAD."""
    if (result.state != "local" or result.local or result.local_rev
            or not re.fullmatch(r"[0-9a-f]{40}", result.remote)
            or not re.fullmatch(r"[0-9]{1,10}", result.remote_rev)
            or result.heads != (result.remote, result.remote)):
        return None
    language = str(lang).lower()[:2]
    title, note = _ONLINE_ONLY.get("gr" if language == "el" else language, _ONLINE_ONLY["en"])
    return f"{title} · r{result.remote_rev} · {result.remote[:10]} · {note}"


# Compact status captions; details stay in the tooltip and the system log.
_BADGE_TITLES = {
    "es": ("Revisión OSCam actualizada", "Revisión OSCam en línea actualizada"),
    "pt": ("Revisão OSCam atualizada", "Revisão OSCam online atualizada"),
    "de": ("OSCam-Revision ist aktuell:", "OSCam Online-Revision ist aktuell:"),
    "en": ("OSCam revision is current:", "OSCam online revision is current:"),
    "it": ("Revisione OSCam aggiornata:", "Revisione OSCam online aggiornata:"),
    "pl": ("Rewizja OSCam jest aktualna:", "Rewizja OSCam online jest aktualna:"),
    "tr": ("OSCam revizyonu güncel:", "OSCam çevrimiçi revizyonu güncel:"),
    "gr": ("Η έκδοση OSCam είναι ενημερωμένη:", "Η online έκδοση OSCam είναι ενημερωμένη:"),
}


def _revision_badge(revision, lang, online=False):
    from html import escape
    language = str(lang).lower()[:2]
    title = _BADGE_TITLES.get("gr" if language == "el" else language, _BADGE_TITLES["en"])[int(online)]
    return (f'<span style="color:#00FF00;font-size:26px;font-weight:bold">✓ {escape(title)}</span> '
            f'<span style="color:#F70606;font-size:26px;font-weight:bold">(r{escape(revision)})</span>')


def online_only_badge(result, lang):
    """Only show online success when both observed upstream HEADs agree."""
    if online_only_status(result, lang) is None:
        return None
    return _revision_badge(result.remote_rev, lang, online=True)


def online_only_info_html(result, lang, timestamp, scale=100):
    """Restore the original rich log layout without claiming a local checkout."""
    from html import escape
    if online_only_status(result, lang) is None:
        return None
    language = str(lang).lower()[:2]
    language = "gr" if language == "el" else language
    title = _BADGE_TITLES.get(language, _BADGE_TITLES["en"])[1]
    note = _ONLINE_ONLY.get(language, _ONLINE_ONLY["en"])[1]
    return (
        '<div style="width:100%;text-align:left;">'
        '<span style="font-size:26px;font-weight:bold;color:#00FF00;">'
        f'✅ [{escape(str(timestamp))}] {escape(title)} </span>'
        '<span style="font-size:26px;font-weight:bold;color:#F70606;">'
        f'(r{result.remote_rev})</span><br>'
        f'<span style="font-size:{36 * scale / 100:g}px;font-weight:bold;color:#FF0000;">'
        f'{escape(message(language, "source"))} · </span>'
        f'<span style="font-size:{36 * scale / 100:g}px;font-weight:bold;color:#00FF00;">'
        f'{escape(UPSTREAMS[1])}</span><br>'
        '<span style="font-size:26px;font-weight:bold;color:#ffaa00;">'
        f'{escape(note)} · {result.remote[:10]}</span></div>'
    )


def current_revision_badge(result, lang):
    """Use the local-success caption only after an exact matching local read."""
    if (result is None or result.state != "current"
            or not re.fullmatch(r"[0-9a-f]{40}", result.local)
            or not re.fullmatch(r"[0-9]{1,10}", result.local_rev)
            or result.local != result.remote or result.local_rev != result.remote_rev
            or result.heads != (result.remote, result.remote)):
        return None
    return _revision_badge(result.local_rev, lang)


def matched_online_sources(result):
    """The online badge compares upstreams, independently of local checkout age."""
    return bool(result and result.state in ("current", "local", "update", "history")
                and isinstance(result.remote, str) and isinstance(result.remote_rev, str)
                and re.fullmatch(r"[a-f0-9]{40}", result.remote)
                and re.fullmatch(r"[0-9]{1,10}", result.remote_rev)
                and result.heads == (result.remote, result.remote)
                and (result.state != "history" or (result.local and result.local_rev)))


_WAIT = {
    "de": "Warte auf Synchronisierung.",
    "en": "Waiting for synchronization.",
    "it": "In attesa della sincronizzazione.",
    "es": "Esperando la sincronización.",
    "pt": "A aguardar a sincronização.",
    "pl": "Oczekiwanie na synchronizację.",
    "tr": "Eşitleme bekleniyor.",
    "gr": "Αναμονή συγχρονισμού.",
}


def lag_notice(result, lang):
    revisions = getattr(result, "lag_revisions", ())
    if (len(revisions) != 2 or result.state != "sync_pending"
            or len(result.heads) != 2 or result.heads[0] == result.heads[1]
            or not all(isinstance(h, str) and re.fullmatch(r"[a-f0-9]{40}", h) for h in result.heads)
            or not all(isinstance(r, str) and re.fullmatch(r"[0-9]{1,10}", r) for r in revisions)
            or int(revisions[0]) <= int(revisions[1])):
        return ""
    wait = _WAIT.get("gr" if lang == "el" else lang, _WAIT["en"])
    return f"Streamboard r{revisions[0]} – speedy OSCam Git r{revisions[1]}. {wait}"


def comparison_reason(result, lang):
    """Only verified, distinct upstream commits justify the sync warning."""
    if result.state in ("sync_pending", "history"):
        heads = result.heads
        if (len(heads) == 2 and heads[0] != heads[1]
                and all(isinstance(h, str) and re.fullmatch(r"[a-f0-9]{40}", h) for h in heads)):
            return lag_notice(result, lang) or message(lang, "sync_pending")
        if result.state == "sync_pending":
            return message(lang, "invalid")
    return message(lang, result.state)


def mirror_status(result, lang):
    from mirror_status_preview import NETWORK_STATES, preview_labels
    if result is None or result.state not in NETWORK_STATES:
        return None
    return preview_labels(getattr(result, "mirror_preview", None), lang, failed=True)


def source_badge(result, lang):
    """Keep the revision in the last span for the synchronized blink timer."""
    from html import escape
    if matched_online_sources(result):
        return _revision_badge(result.remote_rev, lang)
    preview = mirror_status(result, lang)
    if preview:
        revision = result.mirror_preview.revision
        title = preview[0].removesuffix(f" (r{revision})")
        return (f'<span style="color:#ffaa00;font-size:26px;font-weight:bold">{escape(title)}</span> '
                f'<span style="color:#ffaa00;font-size:26px;font-weight:bold">(r{escape(revision)})</span>')
    return None


def error_kind(exc):
    text = str(exc).lower()
    if isinstance(exc, subprocess.TimeoutExpired) or "timed out" in text or "timeout" in text:
        return "timeout"
    if any(v in text for v in ("could not resolve", "name resolution", "name or service not known", "getaddrinfo", "no such host")):
        return "dns"
    if any(v in text for v in ("couldn't connect", "failed to connect", "connection refused", "connection reset", "network is unreachable", "no route to host", "ssl", "tls")):
        return "network"
    if "oscam upstream sync pending:" in text:
        pair = re.search(r"oscam upstream sync pending: ([0-9a-f]{40}) / ([0-9a-f]{40})(?![0-9a-f])",text)
        return "sync_pending" if pair and pair[1]!=pair[2] else "invalid"
    if "diverged" in text:
        return "history"
    if isinstance(exc, ValueError) or "no unique" in text or "no verifiable" in text or "invalid oscam" in text:
        return "invalid"
    return "fetch"


class _StatusError(RuntimeError):
    def __init__(self, state, lag_revisions=()):
        self.lag_revisions = lag_revisions
        super().__init__(state)
        self.state = state


def revision_at(run, commit, *, sync=False):
    """Use one unambiguous version from the committed header, never the worktree."""
    if not re.fullmatch(r"[a-f0-9]{40}", commit):
        raise ValueError("commit")
    header = run("show", commit + ":globals.h")
    for macro in ("CS_VERSION", "OSCAM_VERSION", "VERSION"):
        definitions = re.findall(r'(?m)^[ \t]*#[ \t]*define[ \t]+' + macro + r'\b(.*)$', header)
        if not definitions:
            continue
        if len(definitions) != 1:
            raise ValueError("globals.h")
        revision = re.fullmatch(r'[ \t]+"[^"\s]+-([0-9]{1,10})"[ \t]*(?:(?://.*)|(?:/\*.*\*/))?', definitions[0])
        if not revision:
            raise ValueError("globals.h")
        if sync:
            # Keep the existing stricter CS_VERSION requirement of the sync workflow.
            strict = re.search(r'(?m)^#define\s+CS_VERSION\s+"[^"]*-(\d+)"', header)
            if macro != "CS_VERSION" or not strict or strict[1] != revision[1]:
                raise ValueError("CS_VERSION")
        return revision[1]
    raise ValueError("globals.h")


def _git(git, path, *args, check=True, anonymous=False):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_TERMINAL_PROMPT="0", GIT_NO_REPLACE_OBJECTS="1", LC_ALL="C")
    if anonymous:
        env.pop("SSH_ASKPASS", None)
        env.update(HOME=str(path), USERPROFILE=str(path), XDG_CONFIG_HOME=str(path),
                   GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
                   GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="credential.helper", GIT_CONFIG_VALUE_0="")
    return subprocess.run([git, "-C", str(path), *args], env=env, capture_output=True,
                          text=True, errors="replace", timeout=60 if args[0]=="fetch" else 30,
                          stdin=subprocess.DEVNULL, check=check)


def _local_head(repo, git):
    if not repo or not (Path(repo) / ".git").exists():
        return ""
    top = _git(git, repo, "rev-parse", "--show-toplevel").stdout.strip()
    if not top or not Path(top).samefile(repo):
        raise ValueError("root")
    return _git(git, repo, "rev-parse", "--verify", "HEAD^{commit}").stdout.strip()


def local_revision(repo, git, selected=None):
    """For local controls only. Never fetch, change HEAD or fall back to a cache."""
    head = _local_head(repo, git)
    if not head:
        return ""
    def run(*args):
        return _git(git, repo, *args).stdout
    return revision_at(run, selected or head)


def _heads(run, require_master=False, *, sync=False):
    """The manual commit dialog also promises to inspect master explicitly."""
    wanted = ("HEAD", "refs/heads/master") if require_master else ("HEAD",)
    result = []
    for url in (SYNC_UPSTREAMS if sync else UPSTREAMS):
        reply = run("ls-remote", "--exit-code", url, *wanted)
        refs = {}
        for line in reply.splitlines():
            oid, sep, name = line.partition("\t")
            if (not sep or name not in wanted or name in refs
                    or not re.fullmatch(r"[a-f0-9]{40}", oid)):
                raise ValueError("HEAD")
            refs[name] = oid
        if refs.keys() != set(wanted) or len(set(refs.values())) != 1:
            raise ValueError("HEAD/master")
        result.append(refs["HEAD"])
    return tuple(result)


def _ancestor(git, repo, older, newer):
    rc = _git(git, repo, "merge-base", "--is-ancestor", older, newer, check=False).returncode
    if rc not in (0, 1):
        raise _StatusError("fetch")
    return rc == 0


def _tip_revision(git, tmp, run, left, sync):
    for filename in ("globals.h", "module-webif.c"):
        obj = _git(git, tmp, "cat-file", "-t", left + ":" + filename, check=False)
        if obj.returncode or obj.stdout.strip() != "blob":
            raise ValueError(filename)
    return revision_at(run, left, sync=sync)


def _remote(git, tmp, run, heads, sync, require_master):
    # Status never selects a winner from a pair of different tips.
    for url, sha in zip(SYNC_UPSTREAMS if sync else UPSTREAMS, heads, strict=True):
        if _git(git, tmp, "cat-file", "-e", sha + "^{commit}", check=False).returncode:
            run("fetch", "--no-tags", "--no-recurse-submodules", url, sha)
        if run("rev-parse", "--verify", sha + "^{commit}").strip() != sha:
            raise ValueError("commit")
    left, right = heads
    if left != right:
        if _ancestor(git, tmp, left, right):
            newer = right
        elif _ancestor(git, tmp, right, left):
            newer = left
        else:
            raise _StatusError("history")
        # Only the read-only status check may observe a mirror catching up.
        # The sync workflow still rejects any initial disagreement.
        if sync:
            raise _StatusError("sync_pending")
        observed = _heads(run, require_master, sync=sync)
        if observed == heads:
            lag = ()
            if newer == left:
                try:
                    revisions = tuple(_tip_revision(git, tmp, run, tip, False) for tip in heads)
                    if int(revisions[0]) > int(revisions[1]):
                        lag = revisions
                except (ValueError, OSError, subprocess.SubprocessError):
                    pass  # Keep the generic mismatch warning without guessing a revision.
            raise _StatusError("sync_pending", lag)
        if observed != (newer, newer):
            raise _StatusError("changed")
        # Both objects were verified above. Require a second matching pair
        # after checking the version and mandatory files, just as on a clean start.
        heads = observed
        left = newer
    # Reject an incomplete tip rather than displaying a previous commit as current.
    revision = _tip_revision(git, tmp, run, left, sync)
    if _heads(run, require_master, sync=sync) != heads:
        raise _StatusError("changed")
    return left, revision, heads


def inspect_revision(repo, git, *, sync=False, require_master=False):
    """Observe Git only. This result never grants permission to build or publish."""
    local = local_rev = remote = remote_rev = ""
    heads = ()
    if not git:
        return RevisionResult("invalid")
    try:
        with tempfile.TemporaryDirectory(prefix="oscam-revision-") as tmp:
            def run(*args):
                if sync and args[0] in ("ls-remote", "fetch"):
                    return _git(git, tmp, *args, anonymous=True).stdout
                return _git(git, tmp, *args).stdout

            run("init", "--bare", "--quiet", "--template=", "--object-format=sha1")
            local = _local_head(repo, git)
            if local:
                obj = _git(git, repo, "rev-parse", "--path-format=absolute", "--git-path", "objects").stdout.strip()
                if not Path(obj).is_absolute() or not Path(obj).is_dir() or any(c in obj for c in "\r\n"):
                    raise ValueError("objects")
                Path(tmp, "objects/info/alternates").write_bytes((Path(obj).as_posix()+"\n").encode())
                local_rev = revision_at(run, local)
            heads = _heads(run, require_master, sync=sync)
            remote, remote_rev, heads = _remote(git, tmp, run, heads, sync, require_master)
            if not local:
                state = "local"
            elif local == remote:
                state = "current"
            elif int(remote_rev) < int(local_rev) or not _ancestor(git, tmp, local, remote):
                state = "history"
            else:
                state = "update"
            if local != _local_head(repo, git):
                return RevisionResult("changed", heads=heads)
    except _StatusError as exc:
        if exc.lag_revisions:
            return RevisionResult(exc.state, local_rev, local=local, heads=heads, lag_revisions=exc.lag_revisions)
        state = exc.state
        if state == "changed":
            return RevisionResult(state, heads=heads)
    except subprocess.CalledProcessError as exc:
        state = error_kind(exc.stderr or exc)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        state = error_kind(exc)
    return RevisionResult(state, local_rev, remote_rev, local, remote, heads)
