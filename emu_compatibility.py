"""Resolve a selected EMU patch against committed OSCam sources only."""
from dataclasses import dataclass, replace
from pathlib import Path
import os
import re
import subprocess
import tempfile

from patch_names import LEGACY, NAMES, check_header, online_version, published_patch_version

PATCH_REMOTE = "https://github.com/speedy005/oscam-emu-patch.git"
OID = r"[0-9a-f]{40}"


@dataclass(frozen=True)
class Patch:
    version: str
    emu: int
    base: str
    tree: str
    url: str
    prefix: str = ""

    @property
    def revision(self):
        return self.version.rsplit("-", 2)[1]


def metadata(data, name):
    from oscam_source_integration import OSCAM_UPSTREAMS
    check_header(name, data)
    version, emu = published_patch_version(data)
    header, separator, _ = data.partition(b"\ndiff --git ")
    if not version or not separator:
        raise ValueError("EMU patch version / diff")
    lines = header.decode("utf-8-sig").splitlines()

    def field(key, pattern, default=None):
        prefix = "patch " + key + ":"
        values = [s[len(prefix):].strip() for s in lines if s.lower().startswith(prefix)]
        if any(s.lower().strip().startswith("patch " + key) and
               not s.lower().startswith(prefix) for s in lines):
            raise ValueError(prefix)
        if not values and default is not None:
            return default
        if len(values) != 1 or not re.fullmatch(pattern, values[0]):
            raise ValueError(prefix)
        return values[0]

    first = field("version", r".+")
    base = field("base commit", OID, "")
    short = re.search(r"\(([0-9a-f]{7,40})\)$", first, re.I)
    if base and short and not base.startswith(short[1].lower()):
        raise ValueError("OSCam short commit")
    field("target commit", OID, "")
    url = field("streamboard url", r"https://\S+", OSCAM_UPSTREAMS[0]).removesuffix(".git") + ".git"
    if url not in OSCAM_UPSTREAMS:
        raise ValueError("OSCam upstream")
    return Patch(version, emu, base, field("validated tree", OID, ""), url,
                 short[1].lower() if short else "")


def indexes(data):
    """Read only diff metadata. Payload bytes need not be UTF-8."""
    from patch_doctor_service import _parse_patch
    from patch_gitlinks import source_patch
    raw = source_patch(data)[0]
    rows = []
    for line in raw.splitlines():
        if line.startswith((b"diff --git ", b"index ", b"rename from ", b"rename to ")):
            rows.append(line)
    files = _parse_patch(b"\n".join(rows))
    if any(not f["index_old"] for f in files):
        raise ValueError("Missing patch index")
    return [(f["base_path"], f["path"], f["index_old"], f["index_new"])
            for f in files if f["index_old"]]


def matches(entries, tree, *, target=False):
    for old, new, before, after in entries:
        path, expected = (new, after) if target else (old, before)
        if not expected.strip("0"):
            if path in tree:
                return False
        elif not tree.get(path, "").startswith(expected):
            return False
    return True


def resolve_legacy(patch, data, version, tree, expand):
    """Never infer a commit from a revision, date or matching files alone."""
    if patch.base and patch.tree:
        return patch
    if not patch.base and not patch.prefix:
        raise ValueError("Missing OSCam commit ID")
    candidate = patch.base or expand(patch.prefix)
    if (not re.fullmatch(OID, candidate) or not candidate.startswith(patch.prefix)
            or version(candidate) != patch.version.rsplit("-", 1)[0]):
        raise ValueError("OSCam commit prefix / CS_VERSION")
    entries = indexes(data)
    if not any(before.strip("0") for _, _, before, _ in entries):
        raise ValueError("Missing OSCam source blob hashes")
    if not matches(entries, tree(candidate)):
        raise ValueError("OSCam source blob mismatch")
    return replace(patch, base=candidate)


def git_tree(read, commit):
    result = {}
    for line in read("ls-tree", "-r", commit).splitlines():
        meta, name = line.split("\t", 1)
        result[name] = meta.split()[2]
    return result


def git_legacy(patch, data, read):
    def version(commit):
        header = read("show", commit + ":globals.h")
        value, = re.findall(r'(?m)^#define[ \t]+CS_VERSION[ \t]+"([^"]+)"', header)
        return value

    def expand(prefix):
        ids = read("rev-parse", "--disambiguate=" + prefix).splitlines()
        if len(ids) != 1 or read("cat-file", "-t", ids[0]) != "commit":
            raise ValueError(f"OSCam {prefix}: no unique commit")
        return ids[0]

    return resolve_legacy(patch, data, version, lambda commit: git_tree(read, commit), expand)


def checked_result(patch, data, read):
    """Bind the locally staged tree to the postimage IDs in an older patch."""
    if patch.tree:
        return patch
    tree = read("write-tree")
    entries = indexes(data)
    if not re.fullmatch(OID, tree) or not entries or not matches(entries, git_tree(read, tree), target=True):
        raise ValueError("EMU target blob mismatch")
    return replace(patch, tree=tree)


def online_label(version, url):
    """The range request provides a display hint only."""
    match = re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+-([0-9]{1,10})-(802|803)", version)
    if not match:
        return version
    expected = online_version(url)
    if expected and expected != int(match[2]):
        return f"EMU {expected} ≠ {version}"
    return f"Patch r{match[1]} · EMU {match[2]} · {version}"


def local_status(folder):
    """Show declared local revisions without treating a header as approval."""
    from paths import checked_patch_path
    from build_service import OSCamBuildService
    rows = {v: [] for v in NAMES}
    for name in (*NAMES.values(), LEGACY):
        try:
            path = folder / name
            if not os.path.lexists(path):
                continue
            data = OSCamBuildService.read_patch(checked_patch_path(path))
            check_header(name, data)
            version, emu = published_patch_version(data)
            if version:
                rows[emu].append("r" + version.rsplit("-", 2)[1])
        except (OSError, ValueError, RuntimeError):
            continue
    return "\n".join(f"EMU {v} · Patch ({' / '.join(dict.fromkeys(items)) or '—'})"
                     for v, items in rows.items())


def published_commit(git, patch, data):
    """Bind the effective patch bytes to this variant's published master blob."""
    from build_service import MAX_PATCH_BYTES
    from patch_gitlinks import source_patch
    filename = {802: LEGACY, 803: NAMES[803]}[patch.emu]
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_NO_REPLACE_OBJECTS="1")
    for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR",
                "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES"):
        env.pop(key, None)
    with tempfile.TemporaryDirectory(prefix="opm-published-") as tmp:
        def run(*args):
            return subprocess.check_output(
                [git, *args], cwd=tmp, stdin=subprocess.DEVNULL, stderr=subprocess.PIPE,
                timeout=60, env=env)
        run("init", "--bare", "--quiet")
        ref = "refs/heads/master"
        run("fetch", "--no-tags", "--depth=1", "--no-recurse-submodules", PATCH_REMOTE, ref)
        commit = run("rev-parse", "--verify", "FETCH_HEAD^{commit}").decode().strip()
        if (not re.fullmatch(OID, commit) or
                run("ls-remote", "--refs", PATCH_REMOTE, ref).decode().split() != [commit, ref]):
            raise ValueError("EMU master")
        obj = commit + ":" + filename
        if not 0 < int(run("cat-file", "-s", obj)) <= MAX_PATCH_BYTES:
            raise ValueError(filename)
        raw = run("cat-file", "blob", obj)
        published = metadata(raw, filename)
        if (replace(published, base=published.base or patch.base,
                    tree=published.tree or patch.tree) != patch
                or data not in (raw, source_patch(raw)[0])):
            raise ValueError(f"EMU {patch.emu} ≠ {filename} @ {commit}")
        return commit


class PublicationUnconfirmed(ValueError):
    """The staged patch passed local validation but lacks a publication match."""


def verify(patch, current, read, data, git, *, local_only=False):
    """Require the actual staged result, matching headers and a reachable base."""
    from oscam_revision import revision_at
    if (read("rev-parse", "--verify", "HEAD") != patch.base or
            read("write-tree") != patch.tree or
            read("merge-base", "--all", current, patch.base) != patch.base):
        raise ValueError("OSCam master / patch base / tree")
    now = revision_at(read, current)
    rev = revision_at(read, patch.base)
    header = read("show", patch.base + ":globals.h")
    versions = re.findall(r'(?m)^#define[ \t]+CS_VERSION[ \t]+"([^"]+)"', header)
    emu = read("show", patch.tree + ":module-emulator-osemu.h")
    if (versions != [patch.version.rsplit("-", 1)[0]] or rev != patch.revision
            or int(rev) > int(now) or re.findall(
                r"(?m)^[ \t]*#[ \t]*define[ \t]+EMU_VERSION[ \t]+(\d+)[ \t]*\r?$",
                emu) != [str(patch.emu)]):
        raise ValueError("CS_VERSION / EMU_VERSION")
    if local_only:
        return now, None
    if current == patch.base:
        declared = metadata(data, NAMES[patch.emu])
        if declared.base and declared.tree:
            return now, None
    try:
        return now, published_commit(git, patch, data)
    except (OSError, subprocess.SubprocessError, ValueError, RuntimeError) as exc:
        raise PublicationUnconfirmed(f"EMU {patch.emu} · {type(exc).__name__}") from exc
