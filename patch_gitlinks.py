"""Keep submodule pointers out of standalone OSCam source patches."""

import ast
from contextlib import contextmanager, suppress
import os
from pathlib import Path
import re
import subprocess
from tempfile import NamedTemporaryFile

_BLOCK = re.compile(rb"(?m)^diff --git ")
_MODE = re.compile(rb"(?:(?:old|new|new file|deleted file) mode |index [0-9a-f]+\.\.[0-9a-f]+ )([0-7]{6})")


def indexed_gitlinks(repository, executable):
    """Read Gitlink paths from the current index without touching the checkout."""
    repository = Path(repository)
    if not (repository / ".git").exists():
        return set()
    output = subprocess.check_output(
        [executable, "ls-files", "--stage", "-z"], cwd=repository, timeout=60,
    )
    return {entry.split(b"\t", 1)[1]
            for entry in output.split(b"\0") if entry.startswith(b"160000 ")}


def _git_path(raw):
    if raw.startswith(b'"'):
        return ast.literal_eval(raw.decode("latin1")).encode("latin1")
    return raw


def filter_gitlinks(data, *, gitlinks=()):
    """Return original bytes minus Gitlink blocks and the number removed."""
    starts = [match.start() for match in _BLOCK.finditer(data)]
    if not starts:
        return data, 0
    kept = [data[:starts[0]]]
    excluded = set()
    regular = set()
    count = 0
    for start, end in zip(starts, starts[1:] + [len(data)]):
        block = data[start:end]
        lines = block.split(b"\n")
        header = lines[0].removesuffix(b"\r")
        modes = set()
        renamed = {}
        for line in lines[1:]:
            if line.startswith((b"@@", b"--- ", b"GIT binary patch", b"Binary files ")):
                break
            line = line.removesuffix(b"\r")
            match = _MODE.fullmatch(line)
            for verb in (b"rename from ", b"rename to ", b"copy from ", b"copy to "):
                if gitlinks and line.startswith(verb):
                    renamed[verb.split()[1]] = _git_path(line[len(verb):])
            if match:
                modes.add(match[1])
        if not modes and renamed.get(b"from") in gitlinks:
            excluded.add(header)
            count += 1
            continue
        if not modes and renamed.get(b"to") in gitlinks:
            raise ValueError("A source move cannot replace a Git submodule.")
        if b"160000" not in modes:
            regular.add(header)
            kept.append(block)
            continue
        if modes != {b"160000"}:
            raise ValueError("A patch cannot convert a file to or from a Git submodule.")
        excluded.add(header)
        count += 1
    if regular & excluded:
        raise ValueError("A patch cannot replace a Git submodule with a source file or vice versa.")
    return b"".join(kept), count


def source_patch(data, *, gitlinks=()):
    """Prepare a source patch and reject Gitlink-only input before applying."""
    result, count = filter_gitlinks(data, gitlinks=gitlinks)
    if not result.strip() or (count and not _BLOCK.search(result)):
        raise ValueError("The patch has no source changes after excluding Git submodules.")
    return result, count


@contextmanager
def temporary_source_patch(path, *, gitlinks=()):
    payload, count = source_patch(Path(path).read_bytes(), gitlinks=gitlinks)
    with NamedTemporaryFile(suffix=".patch", delete=False) as output:
        temporary = output.name
        try:
            output.write(payload)
            output.close()
            yield temporary, count
        finally:
            output.close()
            with suppress(FileNotFoundError):
                os.unlink(temporary)


def import_source_patch(source, destination, *, backup=False, gitlinks=()):
    """Validate and atomically save a normalized patch beside its destination."""
    payload, count = source_patch(Path(source).read_bytes(), gitlinks=gitlinks)
    destination = Path(destination)
    with NamedTemporaryFile(dir=destination.parent, suffix=".patch", delete=False) as output:
        temporary = output.name
        try:
            output.write(payload)
            output.close()
            if backup and destination.is_file():
                from shutil import copy2
                copy2(destination, str(destination) + ".bak")
            os.replace(temporary, destination)
        finally:
            output.close()
            with suppress(FileNotFoundError):
                os.unlink(temporary)
    return count
