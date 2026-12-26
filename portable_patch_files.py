"""Portable patch I/O shared by the GUI actions and offline regression tests."""
import hashlib
import io
import os
import re
import zipfile

from build_service import MAX_PATCH_BYTES
from patch_gitlinks import source_patch
from paths import APP_PATHS, checked_patch_path, patch_outputs, patch_target_directory
from platform_services import atomic_write_bytes, read_regular_file_nofollow


def _read(path):
    return read_regular_file_nofollow(checked_patch_path(path), max_size=MAX_PATCH_BYTES)


def _previous(path):
    try:
        return _read(path)
    except FileNotFoundError:
        return None


def selected_patch(source, owner):
    data = _read(source)
    header = data.split(b"\ndiff --git ", 1)[0].decode("utf-8", "replace")
    for field, attr in (("base", "selected_streamboard_commit"), ("target", "selected_emu_commit")):
        selected = getattr(owner, attr, None)
        if selected:
            commits = re.findall(rf"(?im)^patch {field} commit:[ \t]*([a-f0-9]{{40}})[ \t]*\r?$", header)
            if [c.lower() for c in commits] != [selected.lower()]:
                raise ValueError(f"{source} – patch {field} commit ≠ {selected}")
    return data


def copy_patch(config, target, profile=APP_PATHS, *, backup=True, owner=None):
    source = profile.patch_file
    payload = selected_patch(source, owner)
    if not payload:
        raise ValueError(str(source))
    skipped = 0
    if target in ("ncam", "s4"):
        payload, skipped = source_patch(payload)
    folder = patch_target_directory(config, target, profile)
    destination = checked_patch_path(folder / source.name)
    suffix = ".bak" if target in ("ncam", "s4") else ".alt"
    saved = destination.with_name(destination.name + suffix)
    if destination == source:
        return destination, None, skipped
    previous = _previous(destination)
    if previous == payload:
        return destination, None, skipped
    if previous is not None and backup:
        # Never destroy an older backup to save the next one.
        existing = _previous(saved)
        if existing is not None and existing != previous:
            saved = saved.with_name(saved.name + "." + hashlib.sha256(previous).hexdigest())
            existing = _previous(saved)
        if existing is None:
            atomic_write_bytes(saved, previous, overwrite=False)
        if _read(saved) != previous:
            raise OSError(str(saved))
    else:
        saved = None
    if _previous(destination) != previous:
        raise OSError(str(destination))
    atomic_write_bytes(destination, payload, overwrite=previous is not None)
    if _read(destination) != payload:
        raise OSError(str(destination))
    return destination, saved, skipped


def zip_patch_file(profile=APP_PATHS, *, owner=None):
    source, target = patch_outputs(profile)
    data = selected_patch(source, owner)
    if not data:
        raise ValueError(str(source))
    archive = io.BytesIO()
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as output:
        output.writestr(source.name, data)
    if _read(source) != data:
        raise OSError(str(source))
    atomic_write_bytes(checked_patch_path(target), archive.getvalue())
    return target


def remove_output(path, profile=APP_PATHS):
    """Only the two canonical outputs are eligible. No directory recursion."""
    if path not in patch_outputs(profile):
        raise PermissionError(str(path))
    checked_patch_path(path)
    original = path.lstat()
    if os.name == "posix" and os.unlink in os.supports_dir_fd:
        flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
        fd = os.open(profile.install_dir, flags)
        try:
            for part in profile.output_dir.relative_to(profile.install_dir).parts:
                child = os.open(part, flags, dir_fd=fd)
                os.close(fd)
                fd = child
            current = os.stat(path.name, dir_fd=fd, follow_symlinks=False)
            if not os.path.samestat(original, current) or current.st_nlink != 1:
                raise PermissionError(str(path))
            os.unlink(path.name, dir_fd=fd)
        finally:
            os.close(fd)
    else:
        if not os.path.samestat(original, checked_patch_path(path).lstat()):
            raise PermissionError(str(path))
        path.unlink()
