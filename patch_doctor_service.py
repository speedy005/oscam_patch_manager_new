"""Read-only source/provenance inspector for Git patch files.

This module never checks out, applies, resolves, commits, pushes, or updates refs.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import os
from pathlib import Path, PurePosixPath
import re
import shlex
import stat
import subprocess
from urllib.parse import urlsplit, urlunsplit

MAX_PATCH_BYTES = 32 * 1024 * 1024
MAX_PATCH_FILES = 1000
MAX_HUNKS = 10000
MAX_PREVIEW_CHARS_PER_FILE = 12000
_FULL_OID = re.compile(r"^(?:[0-9a-f]{40}|[0-9a-f]{64})$")
_INDEX_RE = re.compile(r"^index ([0-9a-f]{7,64})\.\.([0-9a-f]{7,64})(?: ([0-7]{6}))?$")
_HUNK_RE = re.compile(r"^@@ -([0-9]+)(?:,([0-9]+))? \+([0-9]+)(?:,([0-9]+))? @@")


class PatchDoctorError(ValueError):
    """The selected inputs cannot be inspected safely."""


@dataclass(frozen=True)
class FileFinding:
    path: str
    base_path: str
    index_old: str | None
    index_new: str | None
    base_blob: str | None
    target_blob: str | None
    base_match: str
    target_match: str
    comparison_changed: bool
    overlap_hunks: tuple[str, ...]
    hunk_headers: tuple[str, ...]
    hunk_preview: str


@dataclass(frozen=True)
class PatchDoctorReport:
    repository: str
    source: str
    patch_path: str
    patch_sha256: str
    base_commit: str
    base_tree: str
    target_commit: str | None
    target_tree: str | None
    comparison_commit: str | None
    comparison_tree: str | None
    files: tuple[FileFinding, ...]
    warnings: tuple[str, ...]

    def as_dict(self):
        return asdict(self)


def _git(repo: Path, *args: str, allow_missing=False) -> str:
    env = os.environ.copy()
    env.update({
        "GIT_OPTIONAL_LOCKS": "0",
        "GIT_NO_REPLACE_OBJECTS": "1",
        "GIT_TERMINAL_PROMPT": "0",
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_PAGER": "cat",
        "GIT_TERMINAL_PROMPT": "0",
    })
    try:
        result = subprocess.run(
            ["git", "-C", str(repo), *args],
            capture_output=True, timeout=30, check=False, env=env,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise PatchDoctorError(f"Git read-only inspection failed: {exc}") from exc
    if result.returncode:
        if allow_missing:
            return ""
        detail = result.stderr.decode("utf-8", "replace").strip()
        raise PatchDoctorError(detail or "Git read-only inspection failed.")
    try:
        return result.stdout.decode("utf-8", "strict")
    except UnicodeDecodeError as exc:
        raise PatchDoctorError("Git returned non-UTF-8 metadata; inspection stopped.") from exc


def _commit(repo: Path, oid: str, label: str) -> tuple[str, str]:
    if not isinstance(oid, str) or not _FULL_OID.fullmatch(oid):
        raise PatchDoctorError(f"{label} must be a full 40- or 64-character commit ID.")
    resolved = _git(repo, "rev-parse", "--verify", f"{oid}^{{commit}}").strip().lower()
    if resolved != oid:
        raise PatchDoctorError(f"{label} did not resolve to the exact supplied commit ID.")
    tree = _git(repo, "rev-parse", "--verify", f"{oid}^{{tree}}").strip().lower()
    if not _FULL_OID.fullmatch(tree):
        raise PatchDoctorError(f"{label} has an invalid tree ID.")
    return resolved, tree


def _tree_blobs(repo: Path, commit: str) -> dict[str, tuple[str, str]]:
    env = os.environ.copy()
    env.update({"GIT_OPTIONAL_LOCKS": "0", "GIT_NO_REPLACE_OBJECTS": "1",
                "GIT_TERMINAL_PROMPT": "0", "GIT_CONFIG_NOSYSTEM": "1",
                "GIT_CONFIG_GLOBAL": os.devnull})
    try:
        result = subprocess.run(
            ["git", "-C", str(repo), "-c", "core.quotepath=false",
             "ls-tree", "-r", "-z", "--full-tree", commit],
            capture_output=True, timeout=60, check=False, env=env,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise PatchDoctorError(f"Could not inspect commit tree read-only: {exc}") from exc
    if result.returncode:
        raise PatchDoctorError(result.stderr.decode("utf-8", "replace").strip()
                               or "Could not inspect commit tree.")
    tree: dict[str, tuple[str, str]] = {}
    for record in result.stdout.split(b"\0"):
        if not record:
            continue
        try:
            metadata, raw_path = record.split(b"\t", 1)
            mode, kind, oid = metadata.decode("ascii").split(" ")
            path = raw_path.decode("utf-8", "strict")
        except (ValueError, UnicodeDecodeError) as exc:
            raise PatchDoctorError("Commit tree contains unsupported path metadata.") from exc
        if kind == "blob":
            tree[path] = (oid.lower(), mode)
    return tree


def _read_patch_nofollow(path: Path) -> bytes:
    try:
        link_stat = path.lstat()
        if stat.S_ISLNK(link_stat.st_mode):
            raise PatchDoctorError("Patch file symlinks are not accepted.")
        flags = os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0)
        fd = os.open(path, flags)
        try:
            before = os.fstat(fd)
            if not stat.S_ISREG(before.st_mode):
                raise PatchDoctorError("Patch input must be a regular file.")
            if (link_stat.st_dev, link_stat.st_ino) != (before.st_dev, before.st_ino):
                raise PatchDoctorError("Patch path changed while it was opened.")
            if before.st_size > MAX_PATCH_BYTES:
                raise PatchDoctorError("Patch exceeds the 32 MiB inspection limit.")
            chunks = []
            total = 0
            while True:
                chunk = os.read(fd, min(1024 * 1024, MAX_PATCH_BYTES + 1 - total))
                if not chunk:
                    break
                chunks.append(chunk)
                total += len(chunk)
                if total > MAX_PATCH_BYTES:
                    raise PatchDoctorError("Patch exceeds the 32 MiB inspection limit.")
            after = os.fstat(fd)
            if (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns) != (
                    after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns):
                raise PatchDoctorError("Patch changed while it was being read.")
            return b"".join(chunks)
        finally:
            os.close(fd)
    except PatchDoctorError:
        raise
    except OSError as exc:
        raise PatchDoctorError(f"Patch file is unsafe or unreadable: {exc}") from exc


def _safe_patch_path(value: str, prefix: str) -> str:
    if value.startswith(prefix):
        value = value[len(prefix):]
    if (not value or "\x00" in value or "\\" in value or value.startswith("/")
            or re.match(r"^[A-Za-z]:", value)):
        raise PatchDoctorError("Patch contains an unsafe or unsupported file path.")
    raw_parts = value.split("/")
    if any(part in ("", ".", "..") for part in raw_parts):
        raise PatchDoctorError("Patch path traversal or ambiguous path was rejected.")
    pure = PurePosixPath(value)
    return pure.as_posix()


def _parse_patch(payload: bytes) -> list[dict]:
    try:
        text = payload.decode("utf-8", "strict")
    except UnicodeDecodeError as exc:
        raise PatchDoctorError("Patch must be UTF-8 to inspect its path metadata safely.") from exc
    if "\x00" in text:
        raise PatchDoctorError("Patch contains a NUL byte.")
    files: list[dict] = []
    current = None
    hunk = None
    hunk_count = 0
    for line in text.splitlines():
        if line.startswith("diff --git "):
            if current is not None:
                files.append(current)
            if '"' in line or "\\" in line:
                raise PatchDoctorError("Quoted Git paths are not supported by this read-only preview.")
            try:
                parts = shlex.split(line, posix=True)
            except ValueError as exc:
                raise PatchDoctorError("Malformed diff header.") from exc
            if len(parts) != 4 or parts[:2] != ["diff", "--git"]:
                raise PatchDoctorError("Malformed diff header.")
            old = _safe_patch_path(parts[2], "a/")
            new = _safe_patch_path(parts[3], "b/")
            current = {"path": new, "base_path": old, "index_old": None,
                       "index_new": None, "hunk_headers": [], "preview": []}
            hunk = None
            if len(files) >= MAX_PATCH_FILES:
                raise PatchDoctorError("Patch contains too many file sections.")
            continue
        if current is None:
            continue
        if line.startswith("rename from "):
            current["base_path"] = _safe_patch_path(line[len("rename from "):], "")
        elif line.startswith("rename to "):
            current["path"] = _safe_patch_path(line[len("rename to "):], "")
        match = _INDEX_RE.fullmatch(line)
        if match:
            if current["index_old"] is not None:
                raise PatchDoctorError("Duplicate index metadata in a patch section.")
            current["index_old"], current["index_new"] = match.group(1), match.group(2)
            continue
        hmatch = _HUNK_RE.match(line)
        if hmatch:
            hunk_count += 1
            if hunk_count > MAX_HUNKS:
                raise PatchDoctorError("Patch contains too many hunks.")
            hunk = line
            current["hunk_headers"].append(line)
            current["preview"].append(line)
            continue
        if hunk is not None and (line.startswith(("+", "-", " ", "\\"))):
            current["preview"].append(line)
            if sum(len(x) + 1 for x in current["preview"]) > MAX_PREVIEW_CHARS_PER_FILE:
                current["preview"] = current["preview"][:]
                current["preview"].append("[preview truncated]")
                hunk = None
    if current is not None:
        files.append(current)
    if not files:
        raise PatchDoctorError("No Git diff file sections were found.")
    paths = [entry["path"] for entry in files]
    if len(paths) != len(set(paths)):
        raise PatchDoctorError("Duplicate patch paths are ambiguous and were rejected.")
    return files



def _hunk_ranges(diff_text: str) -> list[tuple[int, int, str]]:
    ranges = []
    for line in diff_text.splitlines():
        match = _HUNK_RE.match(line)
        if match:
            start = int(match.group(1))
            count = int(match.group(2) or 1)
            ranges.append((start, count, line))
    return ranges


def _ranges_overlap(a_start: int, a_count: int, b_start: int, b_count: int) -> bool:
    # Insertions occupy a boundary; count zero is not an empty range for overlap review.
    if a_count == 0 and b_count == 0:
        return a_start == b_start
    if a_count == 0:
        return b_start <= a_start <= b_start + b_count
    if b_count == 0:
        return a_start <= b_start <= a_start + a_count
    return max(a_start, b_start) < min(a_start + a_count, b_start + b_count)


def _blob_match(index_oid: str | None, tree_entry) -> str:
    if index_oid is None:
        return "no-index"
    if set(index_oid) == {"0"}:
        return "expected-absent" if tree_entry is None else "mismatch"
    if tree_entry is None:
        return "missing"
    oid = tree_entry[0]
    if oid == index_oid:
        return "exact"
    if oid.startswith(index_oid):
        return "prefix"
    return "mismatch"


def _safe_source(value: str) -> str:
    value = value.strip()
    if not value:
        return "(no origin configured)"
    if "://" not in value and "@" in value:
        value = value.split("@", 1)[1]
        return "ssh://" + value
    parsed = urlsplit(value)
    if parsed.scheme and parsed.netloc:
        host = parsed.hostname or ""
        if parsed.port:
            host += f":{parsed.port}"
        return urlunsplit((parsed.scheme, host, parsed.path, "", ""))
    return value


def inspect_patch(patch_path, repository, base_commit: str, target_commit: str | None = None, comparison_commit: str | None = None) -> PatchDoctorReport:
    """Inspect Git diff index and hunks against immutable commit trees.

    Only Git object/metadata reads are issued. No refs or worktree are updated.
    """
    repo_input = Path(repository)
    if repo_input.is_symlink() or not repo_input.is_dir():
        raise PatchDoctorError("Repository path must be an existing, non-symlink directory.")
    repo = repo_input.resolve(strict=True)
    is_bare = _git(repo, "rev-parse", "--is-bare-repository").strip()
    if is_bare == "true":
        # Bare repositories are useful for offline provenance checks; do not create a worktree.
        pass
    elif is_bare == "false":
        top = Path(_git(repo, "rev-parse", "--show-toplevel").strip()).resolve(strict=True)
        if top != repo:
            repo = top
    else:
        raise PatchDoctorError("Git repository type could not be established safely.")
    patch_input = Path(patch_path)
    payload = _read_patch_nofollow(patch_input)
    sections = _parse_patch(payload)
    base_oid, base_tree = _commit(repo, base_commit, "Base commit")
    base_blobs = _tree_blobs(repo, base_oid)
    if target_commit:
        target_oid, target_tree = _commit(repo, target_commit, "Patch target commit")
        target_blobs = _tree_blobs(repo, target_oid)
    else:
        target_oid = target_tree = None
        target_blobs = {}
    if comparison_commit:
        comparison_oid, comparison_tree = _commit(repo, comparison_commit, "Comparison commit")
    else:
        comparison_oid = comparison_tree = None
    source = _git(repo, "config", "--local", "--get", "remote.origin.url", allow_missing=True).strip()
    findings = []
    warnings = ["Read-only report: no patch application, merge resolution, checkout, commit, or push was performed."]
    if not target_commit:
        warnings.append("No patch target commit was supplied; new index blobs were not compared to a target tree.")
    if comparison_oid:
        warnings.append("Hunk overlap is a review signal only; it does not prove a merge conflict or resolve one.")
    else:
        warnings.append("No comparison commit was supplied; concurrent path/hunk changes were not analyzed.")
    for entry in sections:
        base_entry = base_blobs.get(entry["base_path"])
        target_entry = target_blobs.get(entry["path"]) if target_commit else None
        base_match = _blob_match(entry["index_old"], base_entry)
        target_match = _blob_match(entry["index_new"], target_entry) if target_commit else "not-checked"
        comparison_ranges = []
        if comparison_oid:
            diff_text = _git(repo, "diff", "--no-ext-diff", "--no-textconv", "--no-color",
                             "--unified=0", base_oid, comparison_oid, "--", entry["path"])
            comparison_ranges = _hunk_ranges(diff_text)
        patch_ranges = []
        for header in entry["hunk_headers"]:
            match = _HUNK_RE.match(header)
            if match:
                patch_ranges.append((int(match.group(1)), int(match.group(2) or 1), header))
        overlaps = tuple(
            f"patch {p_header} overlaps comparison {c_header}"
            for p_start, p_count, p_header in patch_ranges
            for c_start, c_count, c_header in comparison_ranges
            if _ranges_overlap(p_start, p_count, c_start, c_count)
        )
        if base_match in ("mismatch", "missing"):
            warnings.append(f"Base provenance mismatch: {entry['base_path']}")
        if target_commit and target_match in ("mismatch", "missing"):
            warnings.append(f"Target blob differs from patch index: {entry['path']}")
        findings.append(FileFinding(
            path=entry["path"], base_path=entry["base_path"],
            index_old=entry["index_old"], index_new=entry["index_new"],
            base_blob=base_entry[0] if base_entry else None,
            target_blob=target_entry[0] if target_entry else None,
            base_match=base_match, target_match=target_match,
            comparison_changed=bool(comparison_ranges), overlap_hunks=overlaps,
            hunk_headers=tuple(entry["hunk_headers"]),
            hunk_preview="\n".join(entry["preview"]),
        ))
    return PatchDoctorReport(
        repository=str(repo), source=_safe_source(source), patch_path=str(patch_input.resolve()),
        patch_sha256=hashlib.sha256(payload).hexdigest(),
        base_commit=base_oid, base_tree=base_tree,
        target_commit=target_oid, target_tree=target_tree,
        comparison_commit=comparison_oid, comparison_tree=comparison_tree,
        files=tuple(findings), warnings=tuple(warnings),
    )
