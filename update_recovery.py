"""Crash-persistent rollback journal for authenticated update installations.

An interrupted update is always rolled back to its verified pre-update files.
Journal and preimages are private, project-bound, checksummed, and validated
before any recovery write. Unknown or unsafe state fails closed.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import stat
import tempfile
import uuid
from pathlib import Path, PurePosixPath

SCHEMA = 1
STORE_NAME = ".update-transactions"
JOURNAL_NAME = "journal.json"
LOCK_NAME = ".update-transaction.lock"
TX_RE = re.compile(r"[0-9a-f]{32}\Z")
MAX_JOURNAL = 8 * 1024 * 1024


class UpdateRecoveryError(RuntimeError):
    """Recovery data is invalid, unsafe, or cannot be restored completely."""


def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def _digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _lstat(path):
    try:
        return path.lstat()
    except FileNotFoundError:
        return None


def _owned(info, what):
    if hasattr(os, "getuid") and info.st_uid != os.getuid():
        raise UpdateRecoveryError(f"{what} has a different owner")


def _private_dir(path, *, create=False):
    if not path.exists() and create:
        path.mkdir(mode=0o700)
    info = _lstat(path)
    if info is None or not stat.S_ISDIR(info.st_mode) or stat.S_ISLNK(info.st_mode):
        raise UpdateRecoveryError(f"Unsafe update-recovery directory: {path}")
    _owned(info, "Update-recovery directory")
    if os.name != "nt" and stat.S_IMODE(info.st_mode) != 0o700:
        raise UpdateRecoveryError("Update-recovery directory permissions are not 0700")
    return path


def transaction_store(project, *, create=False):
    project = Path(project).resolve(strict=True)
    if not project.is_dir() or project.is_symlink():
        raise UpdateRecoveryError("Update project is not a safe directory")
    backup = project / "backup"
    if not backup.exists() and create:
        backup.mkdir(mode=0o700)
    bi = _lstat(backup)
    if bi is None:
        if create:
            raise UpdateRecoveryError("Update backup directory could not be created")
        return backup / STORE_NAME
    if not stat.S_ISDIR(bi.st_mode) or stat.S_ISLNK(bi.st_mode):
        raise UpdateRecoveryError("Update backup directory is unsafe")
    _owned(bi, "Update backup directory")
    store = backup / STORE_NAME
    if not store.exists() and create:
        store.mkdir(mode=0o700)
    if store.exists() or create:
        return _private_dir(store)
    return store


def transaction_lock_path(project):
    store = transaction_store(project, create=True)
    return store / LOCK_NAME


def _safe_relative(name):
    if not isinstance(name, str) or not name or "\\" in name or "\x00" in name:
        raise UpdateRecoveryError("Invalid journal path")
    rel = PurePosixPath(name)
    if (rel.is_absolute() or not rel.parts or ":" in name or any(part.casefold().rstrip(" .") in
            {"", "cam-verwaltung", "receiver-praxis"} for part in rel.parts)):
        raise UpdateRecoveryError("Unsafe journal path")
    if rel.parts[0] == "backup" and len(rel.parts) > 1 and rel.parts[1] == STORE_NAME:
        raise UpdateRecoveryError("Journal cannot target its own recovery store")
    return rel


def _check_parent_chain(project, target, *, create=False):
    project = Path(project).resolve(strict=True)
    target = project.joinpath(*_safe_relative(target).parts)
    cursor = project
    for part in _safe_relative(target.relative_to(project).as_posix()).parts[:-1]:
        cursor = cursor / part
        info = _lstat(cursor)
        if info is None and create:
            cursor.mkdir(mode=0o700)
            info = _lstat(cursor)
        if info is not None and (stat.S_ISLNK(info.st_mode) or not stat.S_ISDIR(info.st_mode)):
            raise UpdateRecoveryError(f"Unsafe update target parent: {cursor}")
    try:
        target.resolve(strict=False).relative_to(project)
    except ValueError as exc:
        raise UpdateRecoveryError("Update target escapes project") from exc
    return target


def _atomic_journal(tx_dir, payload):
    body = {"payload": payload, "sha256": hashlib.sha256(_canonical(payload)).hexdigest()}
    data = _canonical(body)
    fd, temp_name = tempfile.mkstemp(prefix=".journal-", suffix=".tmp", dir=tx_dir)
    temp = Path(temp_name)
    try:
        if os.name != "nt":
            os.fchmod(fd, 0o600)
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp, tx_dir / JOURNAL_NAME)
        if os.name != "nt":
            dfd = os.open(tx_dir, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
            try:
                os.fsync(dfd)
            finally:
                os.close(dfd)
    finally:
        try:
            temp.unlink(missing_ok=True)
        except OSError:
            pass


def prepare_update_transaction(project, targets):
    project = Path(project).resolve(strict=True)
    store = transaction_store(project, create=True)
    txid = uuid.uuid4().hex
    tx_dir = store / txid
    tx_dir.mkdir(mode=0o700)
    files_dir = tx_dir / "files"
    files_dir.mkdir(mode=0o700)
    entries = []
    seen = set()
    try:
        for raw in targets:
            target = Path(raw)
            try:
                relative = target.relative_to(project).as_posix()
            except ValueError as exc:
                raise UpdateRecoveryError("Update target escapes project") from exc
            rel = _safe_relative(relative)
            relative = rel.as_posix()
            if relative in seen:
                continue
            seen.add(relative)
            target = _check_parent_chain(project, relative)
            info = _lstat(target)
            if info is not None and (stat.S_ISLNK(info.st_mode) or not stat.S_ISREG(info.st_mode)):
                raise UpdateRecoveryError(f"Unsafe update target type: {relative}")
            if info is None:
                entries.append({"path": relative, "existed": False, "mode": None, "sha256": None})
                continue
            backup = files_dir.joinpath(*rel.parts)
            backup.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            # Refuse symlinks at the open boundary as well as at lstat.
            flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_CLOEXEC", 0)
            fd = os.open(target, flags)
            try:
                opened = os.fstat(fd)
                if not stat.S_ISREG(opened.st_mode) or opened.st_ino != info.st_ino or opened.st_dev != info.st_dev:
                    raise UpdateRecoveryError(f"Update target changed during snapshot: {relative}")
                out_flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
                out = os.open(backup, out_flags, 0o600)
                digest = hashlib.sha256()
                try:
                    with os.fdopen(fd, "rb", closefd=False) as src, os.fdopen(out, "wb", closefd=False) as dst:
                        for chunk in iter(lambda: src.read(1024 * 1024), b""):
                            digest.update(chunk)
                            dst.write(chunk)
                        dst.flush()
                        os.fsync(dst.fileno())
                    if os.name != "nt":
                        os.chmod(backup, 0o600)
                finally:
                    os.close(out)
            finally:
                os.close(fd)
            entries.append({"path": relative, "existed": True,
                            "mode": stat.S_IMODE(info.st_mode), "sha256": digest.hexdigest()})
        payload = {"schema": SCHEMA, "transaction_id": txid, "project": str(project),
                   "state": "installing", "entries": entries}
        _atomic_journal(tx_dir, payload)
        return tx_dir, payload
    except BaseException:
        # No project files have been changed before prepare returns.
        shutil.rmtree(tx_dir, ignore_errors=True)
        raise


def mark_update_committed(tx_dir, payload):
    payload = dict(payload)
    payload["state"] = "committed"
    _atomic_journal(Path(tx_dir), payload)
    return payload


def _read_journal(project, tx_dir):
    project = Path(project).resolve(strict=True)
    info = _lstat(tx_dir)
    if info is None or not stat.S_ISDIR(info.st_mode) or stat.S_ISLNK(info.st_mode):
        raise UpdateRecoveryError("Unsafe update transaction directory")
    _owned(info, "Update transaction directory")
    if os.name != "nt" and stat.S_IMODE(info.st_mode) != 0o700:
        raise UpdateRecoveryError("Update transaction permissions are not 0700")
    if not TX_RE.fullmatch(tx_dir.name):
        raise UpdateRecoveryError("Invalid update transaction identifier")
    path = tx_dir / JOURNAL_NAME
    ji = _lstat(path)
    if ji is None or not stat.S_ISREG(ji.st_mode) or stat.S_ISLNK(ji.st_mode):
        raise UpdateRecoveryError("Update recovery journal is missing or unsafe")
    _owned(ji, "Update recovery journal")
    if os.name != "nt" and stat.S_IMODE(ji.st_mode) != 0o600:
        raise UpdateRecoveryError("Update recovery journal permissions are not 0600")
    if ji.st_size > MAX_JOURNAL:
        raise UpdateRecoveryError("Update recovery journal is too large")
    try:
        envelope = json.loads(path.read_text(encoding="utf-8"))
        payload = envelope["payload"]
        if not isinstance(payload, dict) or envelope["sha256"] != hashlib.sha256(_canonical(payload)).hexdigest():
            raise ValueError("journal digest mismatch")
        if (payload.get("schema") != SCHEMA or payload.get("transaction_id") != tx_dir.name
                or payload.get("project") != str(project)
                or payload.get("state") not in ("installing", "committed")
                or not isinstance(payload.get("entries"), list)):
            raise ValueError("journal binding mismatch")
        seen = set()
        for entry in payload["entries"]:
            if not isinstance(entry, dict):
                raise ValueError("invalid entry")
            rel = _safe_relative(entry.get("path"))
            if rel.as_posix() in seen:
                raise ValueError("duplicate target")
            seen.add(rel.as_posix())
            existed = entry.get("existed")
            if not isinstance(existed, bool):
                raise ValueError("invalid existed flag")
            if existed:
                if not isinstance(entry.get("mode"), int) or not 0 <= entry["mode"] <= 0o7777:
                    raise ValueError("invalid mode")
                if not isinstance(entry.get("sha256"), str) or not re.fullmatch(r"[0-9a-f]{64}", entry["sha256"]):
                    raise ValueError("invalid file hash")
            elif entry.get("mode") is not None or entry.get("sha256") is not None:
                raise ValueError("unexpected absent-file metadata")
    except (OSError, ValueError, TypeError, KeyError, json.JSONDecodeError) as exc:
        raise UpdateRecoveryError("Update recovery journal failed integrity validation") from exc
    return payload


def _validate_preimages(tx_dir, payload):
    files_dir = tx_dir / "files"
    if not files_dir.exists() and any(e["existed"] for e in payload["entries"]):
        raise UpdateRecoveryError("Update preimage directory is missing")
    if files_dir.exists():
        fi = _lstat(files_dir)
        if fi is None or not stat.S_ISDIR(fi.st_mode) or stat.S_ISLNK(fi.st_mode):
            raise UpdateRecoveryError("Unsafe update preimage directory")
        _owned(fi, "Update preimage directory")
    expected = {e["path"] for e in payload["entries"] if e["existed"]}
    found = set()
    if files_dir.exists():
        for root, dirs, names in os.walk(files_dir, followlinks=False):
            rootp = Path(root)
            for name in list(dirs):
                child = rootp / name
                info = _lstat(child)
                if info is None or stat.S_ISLNK(info.st_mode) or not stat.S_ISDIR(info.st_mode):
                    raise UpdateRecoveryError("Unsafe object in update preimages")
            for name in names:
                child = rootp / name
                info = _lstat(child)
                if info is None or stat.S_ISLNK(info.st_mode) or not stat.S_ISREG(info.st_mode):
                    raise UpdateRecoveryError("Unsafe object in update preimages")
                _owned(info, "Update preimage")
                if os.name != "nt" and stat.S_IMODE(info.st_mode) != 0o600:
                    raise UpdateRecoveryError("Update preimage permissions are not 0600")
                found.add(child.relative_to(files_dir).as_posix())
    if found != expected:
        raise UpdateRecoveryError("Update preimage inventory differs from journal")
    for entry in payload["entries"]:
        if entry["existed"]:
            backup = files_dir.joinpath(*_safe_relative(entry["path"]).parts)
            if _digest(backup) != entry["sha256"]:
                raise UpdateRecoveryError(f"Update preimage hash mismatch: {entry['path']}")


def _restore_entry(project, tx_dir, entry):
    target = _check_parent_chain(project, entry["path"], create=True)
    current = _lstat(target)
    if current is not None and (stat.S_ISLNK(current.st_mode) or not stat.S_ISREG(current.st_mode)):
        raise UpdateRecoveryError(f"Unsafe current update target: {entry['path']}")
    if not entry["existed"]:
        if current is not None:
            target.unlink()
        return
    backup = tx_dir / "files" / Path(*_safe_relative(entry["path"]).parts)
    if _digest(backup) != entry["sha256"]:
        raise UpdateRecoveryError(f"Update preimage changed during recovery: {entry['path']}")
    fd, temp_name = tempfile.mkstemp(prefix=".update-recover-", suffix=".tmp", dir=target.parent)
    temp = Path(temp_name)
    try:
        with os.fdopen(fd, "wb") as out, backup.open("rb") as src:
            shutil.copyfileobj(src, out, length=1024 * 1024)
            out.flush()
            os.fsync(out.fileno())
        if os.name != "nt":
            os.chmod(temp, entry["mode"])
        os.replace(temp, target)
        if os.name == "posix":
            dfd = os.open(target.parent, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
            try:
                os.fsync(dfd)
            finally:
                os.close(dfd)
    finally:
        temp.unlink(missing_ok=True)


def inspect_update_transactions(project):
    """Read and validate pending journals without changing project files."""
    project = Path(project).resolve(strict=True)
    store = transaction_store(project, create=False)
    if not store.exists():
        return []
    _private_dir(store)
    transactions = []
    for item in sorted(store.iterdir(), key=lambda p: p.name):
        if item.name == LOCK_NAME:
            info = _lstat(item)
            if info is None or not stat.S_ISREG(info.st_mode) or stat.S_ISLNK(info.st_mode):
                raise UpdateRecoveryError("Unsafe update transaction lock")
            _owned(info, "Update transaction lock")
            if os.name != "nt" and stat.S_IMODE(info.st_mode) != 0o600:
                raise UpdateRecoveryError("Update transaction lock permissions are not 0600")
            continue
        payload = _read_journal(project, item)
        _validate_preimages(item, payload)
        transactions.append({"path": item, "payload": payload,
                             "transaction_id": payload["transaction_id"],
                             "state": payload["state"], "files": len(payload["entries"])})
    return transactions


def rollback_update_transaction(project, tx_dir):
    """Safely roll back one active transaction and retain evidence on failure."""
    project = Path(project).resolve(strict=True)
    tx_dir = Path(tx_dir)
    payload = _read_journal(project, tx_dir)
    _validate_preimages(tx_dir, payload)
    if payload["state"] != "installing":
        raise UpdateRecoveryError("Only an incomplete update may be rolled back")
    for entry in reversed(payload["entries"]):
        _restore_entry(project, tx_dir, entry)
    shutil.rmtree(tx_dir)
    return {"status": "ok", "transaction_id": payload["transaction_id"],
            "files": len(payload["entries"])}


def recover_update_transactions(project):
    """Rollback incomplete updates; clean committed transactions; fail closed."""
    project = Path(project).resolve(strict=True)
    transactions = [(item["path"], item["payload"]) for item in inspect_update_transactions(project)]
    recovered = cleaned = 0
    for tx_dir, payload in transactions:
        if payload["state"] == "committed":
            shutil.rmtree(tx_dir)
            cleaned += 1
            continue
        for entry in reversed(payload["entries"]):
            _restore_entry(project, tx_dir, entry)
        # Journal remains until every restore is durable; retries are idempotent.
        shutil.rmtree(tx_dir)
        recovered += 1
    return {"status": "ok", "recovered": recovered, "committed_cleaned": cleaned}
