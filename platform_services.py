"""Qt-free platform, path, process, lock, and atomic-file services."""
from __future__ import annotations

from dataclasses import dataclass
import errno
import hashlib
import os
from pathlib import Path, PureWindowsPath
import platform
import signal
import shutil
import stat
import subprocess
import tempfile
import threading
import json
import time
import uuid
from typing import Callable, Mapping, Sequence


def default_build_paths():
    """Fresh-profile defaults shared by GUI and Qt-free update validation."""
    windows = platform.system() == "Windows"
    return {
        "s3_custom_path": r"C:\s3" if windows else "/opt/s3",
        "ncam_custom_path": r"C:\opt\ncam" if windows else "/opt/s3_ncam_bonecrew",
        "s4_custom_path": r"C:\opt\simplebuild4" if windows else "/opt/simplebuild4",
    }


class PlatformServiceError(RuntimeError):
    """A platform operation failed closed."""


class FileChangedError(PlatformServiceError):
    """A regular file was concurrently replaced or modified while reading."""


class ProcessCancelled(PlatformServiceError):
    pass


class ProcessTimeout(PlatformServiceError):
    def __init__(self, argv, timeout, stdout=b"", stderr=b""):
        super().__init__(f"Process exceeded {timeout} seconds: {argv[0]}")
        self.argv = tuple(argv)
        self.timeout = timeout
        self.stdout = stdout
        self.stderr = stderr


@dataclass(frozen=True)
class PlatformInfo:
    system: str
    distribution: str
    architecture: str
    python_implementation: str
    python_version: tuple[int, int, int]
    is_wsl: bool
    has_wslg: bool
    has_display: bool
    elevated: bool | None
    executables: Mapping[str, str | None]

    @classmethod
    def detect(cls, *, environ=None, system=None, machine=None, os_release=None, which=None):
        env = dict(os.environ if environ is None else environ)
        system = system or platform.system()
        machine = machine or platform.machine()
        which = which or shutil.which
        release = platform.release().lower() if system == "Linux" else ""
        is_wsl = system == "Linux" and (
            bool(env.get("WSL_DISTRO_NAME")) or bool(env.get("WSL_INTEROP")) or "microsoft" in release
        )
        has_wslg = is_wsl and bool(env.get("WAYLAND_DISPLAY") or env.get("WSLG_PATH"))
        has_display = system == "Windows" or bool(env.get("DISPLAY") or env.get("WAYLAND_DISPLAY"))
        arch_map = {"amd64": "x86_64", "x64": "x86_64", "arm64": "aarch64"}
        architecture = arch_map.get(machine.lower(), machine.lower())
        distribution = ""
        if system == "Linux":
            if os_release is None:
                try:
                    os_release = Path("/etc/os-release").read_text(encoding="utf-8", errors="replace")
                except OSError:
                    os_release = ""
            for line in os_release.splitlines():
                if line.startswith("ID="):
                    distribution = line[3:].strip().strip('"').lower()
                    break
        try:
            elevated = os.geteuid() == 0 if hasattr(os, "geteuid") else None
        except OSError:
            elevated = None
        tools = {name: which(name) for name in ("git", "patch", "make", "tar", "python3")}
        return cls(
            system=system,
            distribution=distribution,
            architecture=architecture,
            python_implementation=platform.python_implementation(),
            python_version=(__import__("sys").version_info.major, __import__("sys").version_info.minor,
                            __import__("sys").version_info.micro),
            is_wsl=is_wsl,
            has_wslg=has_wslg,
            has_display=has_display,
            elevated=elevated,
            executables=tools,
        )


@dataclass(frozen=True)
class AppPaths:
    install_dir: Path
    config_dir: Path
    data_dir: Path
    cache_dir: Path
    log_dir: Path
    backup_dir: Path
    workspace_dir: Path
    runtime_dir: Path
    system: str

    @classmethod
    def discover(cls, install_dir, *, environ=None, system=None, home=None):
        env = dict(os.environ if environ is None else environ)
        system = system or platform.system()
        home = Path(home or env.get("HOME") or Path.home()).expanduser()
        if not home.is_absolute():
            home = Path.home()
        if system == "Windows":
            roaming = Path(env.get("APPDATA") or home / "AppData" / "Roaming")
            local = Path(env.get("LOCALAPPDATA") or home / "AppData" / "Local")
            if not roaming.is_absolute():
                roaming = home / "AppData" / "Roaming"
            if not local.is_absolute():
                local = home / "AppData" / "Local"
            config_root = roaming
            data_root = local
            cache_root = local / "Cache"
        else:
            def xdg(key, fallback):
                value = env.get(key)
                candidate = Path(value).expanduser() if value else fallback
                return candidate if candidate.is_absolute() else fallback
            config_root = xdg("XDG_CONFIG_HOME", home / ".config")
            data_root = xdg("XDG_DATA_HOME", home / ".local" / "share")
            cache_root = xdg("XDG_CACHE_HOME", home / ".cache")
        name = "OSCamPatchManager"
        identity = "wsl" if system == "Linux" and (
            env.get("WSL_DISTRO_NAME") or env.get("WSL_INTEROP")
        ) else system.lower()
        install_dir = Path(install_dir).resolve()
        data_dir = data_root / name
        return cls(
            install_dir=install_dir,
            config_dir=config_root / name,
            data_dir=data_dir,
            cache_dir=cache_root / name,
            log_dir=data_dir / "logs",
            backup_dir=install_dir / "portable" / "backups",
            workspace_dir=install_dir / "portable" / "workspaces",
            runtime_dir=data_root / name / "runtime" / identity,
            system=system,
        )

    @property
    def config_file(self):
        return self.config_dir / "config.json"

    @property
    def github_config_file(self):
        return self.config_dir / "github_upload_config.json"

    @property
    def output_dir(self):
        return self.install_dir / "portable" / "output"

    @property
    def patch_file(self):
        return self.output_dir / "oscam-emu.patch"

    @property
    def patch_zip(self):
        return self.output_dir / "oscam-emu.zip"

    def ensure_user_dirs(self):
        if hasattr(os, "geteuid") and os.geteuid() == 0:
            raise PermissionError("Application user-data paths must not be initialized as root.")
        for path in (self.config_dir, self.data_dir, self.cache_dir, self.log_dir,
                     self.runtime_dir):
            _ensure_private_directory(path)
        # Keep legacy journal destinations private and stable across upgrades.
        _ensure_private_directory(self.data_dir / "backups")
        for path in (self.install_dir / "portable", self.workspace_dir,
                     self.output_dir, self.backup_dir):
            path.mkdir(mode=0o700, exist_ok=True, parents=True)
            info = path.lstat()
            if (not stat.S_ISDIR(info.st_mode)
                    or getattr(info, "st_file_attributes", 0) & 0x400
                    or (hasattr(os, "getuid") and info.st_uid != os.getuid())):
                raise PermissionError(f"Invalid portable directory: {path}")
        return self

    def ensure_config_dir(self):
        """Initialize only the private configuration directory for an approved write."""
        if hasattr(os, "geteuid") and os.geteuid() == 0:
            raise PermissionError("Application user-data paths must not be initialized as root.")
        return _ensure_private_directory(self.config_dir)

    def ensure_runtime_dir(self):
        """Initialize only the private runtime directory for an approved operation."""
        if hasattr(os, "geteuid") and os.geteuid() == 0:
            raise PermissionError("Application runtime paths must not be initialized as root.")
        return _ensure_private_directory(self.runtime_dir)

    def ensure_cache_dir(self):
        """Initialize only the private cache directory for a verified staged download."""
        if hasattr(os, "geteuid") and os.geteuid() == 0:
            raise PermissionError("Application cache paths must not be initialized as root.")
        return _ensure_private_directory(self.cache_dir)

    def legacy_file_targets(self):
        old_backup = self.install_dir / "backup"
        return (
            (self.install_dir / "config.json", self.config_file),
            (self.install_dir / "github_upload_config.json", self.github_config_file),
            (self.install_dir / "oscam-emu.patch", self.data_dir / "oscam-emu.patch"),
            (self.install_dir / "oscam-emu.zip", self.data_dir / "oscam-emu.zip"),
            (old_backup / "oscam-emu.patch", self.data_dir / "backups" / "oscam-emu.patch"),
            (old_backup / "oscam-emu.altpatch", self.data_dir / "backups" / "oscam-emu.altpatch"),
        )


def _ensure_private_directory(path: Path):
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True, mode=0o700)
    info = path.lstat()
    if not stat.S_ISDIR(info.st_mode) or stat.S_ISLNK(info.st_mode):
        raise PermissionError(f"Not a real directory: {path}")
    if hasattr(os, "getuid"):
        if info.st_uid != os.getuid():
            raise PermissionError(f"User directory is owned by another account: {path}")
        # App-owned leaves contain configuration, credentials, and runtime state.
        if stat.S_IMODE(info.st_mode) != 0o700:
            os.chmod(path, 0o700)
            if stat.S_IMODE(path.stat().st_mode) != 0o700:
                raise PermissionError(f"Could not make user directory private: {path}")
    return path


def _set_open_mtime(fd, ns):
    """Set last-write time on the exclusively created file, never via a pathname."""
    if os.name != "nt":
        os.utime(fd, ns=(os.fstat(fd).st_atime_ns, ns))
        return
    import ctypes
    from ctypes import wintypes
    import msvcrt
    # Windows FILETIME counts 100 ns ticks since 1601-01-01 UTC.
    ticks, remainder = divmod(ns + 11644473600000000000, 100)
    if remainder or not 0 <= ticks < (1 << 64) - 1:
        raise ValueError("Unrepresentable Windows file timestamp")
    stamp = wintypes.FILETIME(ticks & 0xffffffff, ticks >> 32)
    set_time = ctypes.WinDLL("kernel32", use_last_error=True).SetFileTime
    filetime_ptr = ctypes.POINTER(wintypes.FILETIME)
    set_time.argtypes = [wintypes.HANDLE, filetime_ptr, filetime_ptr, filetime_ptr]
    set_time.restype = wintypes.BOOL
    if not set_time(msvcrt.get_osfhandle(fd), None, None, ctypes.byref(stamp)):
        raise ctypes.WinError(ctypes.get_last_error())


def atomic_write_bytes(path, data: bytes, *, mode=0o600, overwrite=True, mtime_ns=None):
    """Atomically replace a regular file using a temp file on the same filesystem."""
    target = Path(path)
    if not isinstance(data, (bytes, bytearray, memoryview)):
        raise TypeError("atomic_write_bytes accepts bytes only")
    if not target.parent.is_dir() or target.parent.is_symlink():
        raise PlatformServiceError(f"Unsafe or missing parent directory: {target.parent}")
    try:
        existing = target.lstat()
    except FileNotFoundError:
        existing = None
    if existing is not None:
        if stat.S_ISLNK(existing.st_mode) or not stat.S_ISREG(existing.st_mode):
            raise PlatformServiceError(f"Refusing to replace non-regular file: {target}")
        if not overwrite:
            raise FileExistsError(target)
        if hasattr(os, "getuid") and existing.st_uid != os.getuid():
            raise PermissionError(f"Refusing to replace a file owned by another account: {target}")
    temp = None
    try:
        if os.name != "nt" and os.open in getattr(os, "supports_dir_fd", set()):
            flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | getattr(os, "O_NOFOLLOW", 0)
            parent_fd = os.open(target.parent, flags)
            try:
                temp_name = f".{target.name}.{os.getpid()}.{threading.get_ident()}.tmp"
                temp_flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_CLOEXEC", 0) | getattr(os, "O_NOFOLLOW", 0)
                fd = os.open(temp_name, temp_flags, mode, dir_fd=parent_fd)
                temp = target.parent / temp_name
                try:
                    os.fchmod(fd, mode)
                    with os.fdopen(fd, "wb", closefd=True) as stream:
                        stream.write(data)
                        stream.flush()
                        os.fsync(stream.fileno())
                        if mtime_ns is not None:
                            _set_open_mtime(stream.fileno(), mtime_ns)
                    if mtime_ns is not None and os.stat(temp_name, dir_fd=parent_fd, follow_symlinks=False).st_mtime_ns != mtime_ns:
                        raise OSError("Temporary file timestamp mismatch")
                    try:
                        existing_at_commit = os.stat(target.name, dir_fd=parent_fd, follow_symlinks=False)
                    except FileNotFoundError:
                        existing_at_commit = None
                    if existing_at_commit is not None:
                        if stat.S_ISLNK(existing_at_commit.st_mode) or not stat.S_ISREG(existing_at_commit.st_mode):
                            raise PlatformServiceError(f"Refusing to replace non-regular file: {target}")
                        if hasattr(os, "getuid") and existing_at_commit.st_uid != os.getuid():
                            raise PermissionError(f"Refusing to replace a file owned by another account: {target}")
                    if not overwrite:
                        # linkat is atomic and fails if a concurrent writer created the name.
                        os.link(temp_name, target.name, src_dir_fd=parent_fd, dst_dir_fd=parent_fd,
                                follow_symlinks=False)
                        os.unlink(temp_name, dir_fd=parent_fd)
                    else:
                        os.replace(temp_name, target.name, src_dir_fd=parent_fd, dst_dir_fd=parent_fd)
                    os.fsync(parent_fd)
                except BaseException:
                    try:
                        os.close(fd)
                    except OSError:
                        pass
                    try:
                        os.unlink(temp_name, dir_fd=parent_fd)
                    except OSError:
                        pass
                    raise
            finally:
                os.close(parent_fd)
        else:
            # A temporary name must fit even when the final encrypted name is long.
            # Keep exclusive creation on the destination volume.
            prefix = ".opm-" if os.name == "nt" and target.drive.startswith("\\\\?") else f".{target.name}."
            fd, temp_name = tempfile.mkstemp(prefix=prefix, suffix=".tmp", dir=target.parent)
            temp = Path(temp_name)
            if hasattr(os, "fchmod"):
                os.fchmod(fd, mode)
            with os.fdopen(fd, "wb", closefd=True) as stream:
                stream.write(data)
                stream.flush()
                os.fsync(stream.fileno())
                if mtime_ns is not None:
                    _set_open_mtime(stream.fileno(), mtime_ns)
            if mtime_ns is not None and temp.lstat().st_mtime_ns != mtime_ns:
                raise OSError("Temporary file timestamp mismatch")
            # Recheck the leaf immediately before replacement; never follow a symlink.
            try:
                current = target.lstat()
            except FileNotFoundError:
                current = None
            if current is not None and (stat.S_ISLNK(current.st_mode) or not stat.S_ISREG(current.st_mode)):
                raise PlatformServiceError(f"Refusing to replace non-regular file: {target}")
            if not overwrite:
                # Atomic no-overwrite creation: a concurrent file appearing after
                # the lstat must never be replaced. If hard links are unavailable,
                # fail closed rather than fall back to a racy replace.
                os.link(temp, target, follow_symlinks=False)
                temp.unlink()
            else:
                os.replace(temp, target)
            if os.name != "nt":
                dir_fd = os.open(target.parent, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
                try:
                    os.fsync(dir_fd)
                finally:
                    os.close(dir_fd)
    except BaseException:
        if temp is not None:
            try:
                temp.unlink(missing_ok=True)
            except OSError:
                pass
        raise
    return target


class FileLock:
    """Advisory cross-process lock. Lock files are never removed as stale state."""
    def __init__(self, path, *, timeout=5.0, poll_interval=0.05):
        self.path = Path(path)
        self.timeout = max(0.0, float(timeout))
        self.poll_interval = max(0.005, float(poll_interval))
        self._fd = None

    def acquire(self):
        if not self.path.parent.is_dir() or self.path.parent.is_symlink():
            raise PlatformServiceError(f"Unsafe lock parent: {self.path.parent}")
        flags = os.O_CREAT | os.O_RDWR | getattr(os, "O_CLOEXEC", 0) | getattr(os, "O_NOFOLLOW", 0)
        fd = os.open(self.path, flags, 0o600)
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or (hasattr(os, "getuid") and info.st_uid != os.getuid()):
            os.close(fd)
            raise PermissionError(f"Unsafe lock file: {self.path}")
        if hasattr(os, "fchmod"):
            os.fchmod(fd, 0o600)
        deadline = time.monotonic() + self.timeout
        while True:
            try:
                if os.name == "nt":
                    import msvcrt
                    os.lseek(fd, 0, os.SEEK_SET)
                    if os.fstat(fd).st_size == 0:
                        os.write(fd, b"\0")
                        os.lseek(fd, 0, os.SEEK_SET)
                    msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                self._fd = fd
                return self
            except (OSError, BlockingIOError):
                if time.monotonic() >= deadline:
                    # Windows rejects LK_UNLCK on a byte we never locked.
                    os.close(fd)
                    raise TimeoutError(f"Timed out acquiring lock: {self.path}")
                time.sleep(self.poll_interval)

    def release(self):
        fd, self._fd = self._fd, None
        if fd is None:
            return
        try:
            if os.name == "nt":
                import msvcrt
                os.lseek(fd, 0, os.SEEK_SET)
                msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
            else:
                import fcntl
                fcntl.flock(fd, fcntl.LOCK_UN)
        finally:
            os.close(fd)

    def __enter__(self):
        return self.acquire()

    def __exit__(self, exc_type, exc, tb):
        self.release()
        return False


@dataclass(frozen=True)
class ProcessResult:
    argv: tuple[str, ...]
    returncode: int
    stdout: bytes
    stderr: bytes


class ProcessRunner:
    """Runs argument vectors without a shell and retains only bounded output tails."""
    def __init__(self, *, output_limit=1024 * 1024, termination_grace=1.5):
        self.output_limit = max(1024, int(output_limit))
        self.termination_grace = max(0.1, float(termination_grace))

    def run(self, argv: Sequence[str], *, cwd=None, env: Mapping[str, str] | None = None,
            timeout=30.0, cancel=None, input_bytes=None):
        if isinstance(argv, (str, bytes)) or not argv:
            raise ValueError("ProcessRunner requires a non-empty argument sequence")
        args = tuple(os.fspath(arg) for arg in argv)
        if any("\0" in arg for arg in args):
            raise ValueError("NUL in process argument")
        workdir = Path(cwd).resolve() if cwd is not None else None
        if workdir is not None and not workdir.is_dir():
            raise NotADirectoryError(workdir)
        creationflags = getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0) if os.name == "nt" else 0
        proc = subprocess.Popen(
            args, cwd=workdir, env=dict(env) if env is not None else None,
            stdin=subprocess.PIPE if input_bytes is not None else subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, shell=False,
            close_fds=True, start_new_session=(os.name != "nt"), creationflags=creationflags,
        )
        outputs = {"stdout": bytearray(), "stderr": bytearray()}
        def drain(name, stream):
            while True:
                # Use the raw descriptor so a short live chunk is delivered at once;
                # BufferedReader.read(size) may wait for the full size and hide output
                # from timeout/cancellation diagnostics until EOF.
                chunk = os.read(stream.fileno(), 65536)
                if not chunk:
                    return
                target = outputs[name]
                target.extend(chunk)
                excess = len(target) - self.output_limit
                if excess > 0:
                    del target[:excess]
        readers = [threading.Thread(target=drain, args=(key, pipe), daemon=True)
                   for key, pipe in (("stdout", proc.stdout), ("stderr", proc.stderr))]
        for reader in readers:
            reader.start()
        if input_bytes is not None:
            try:
                proc.stdin.write(input_bytes)
                proc.stdin.close()
            except BrokenPipeError:
                pass
        deadline = time.monotonic() + max(0.01, float(timeout))
        failure = None
        while proc.poll() is None:
            cancelled = cancel.is_set() if hasattr(cancel, "is_set") else bool(cancel and cancel())
            if cancelled:
                failure = ProcessCancelled(f"Process cancelled: {args[0]}")
                break
            if time.monotonic() >= deadline:
                failure = ProcessTimeout(args, timeout)
                break
            time.sleep(0.025)
        if failure is not None:
            _terminate_process(proc, self.termination_grace)
        proc.wait()
        for reader in readers:
            reader.join(timeout=2.0)
        if any(reader.is_alive() for reader in readers):
            raise PlatformServiceError(f"Output reader did not stop for process: {args[0]}")
        stdout, stderr = bytes(outputs["stdout"]), bytes(outputs["stderr"])
        if isinstance(failure, ProcessTimeout):
            failure.stdout, failure.stderr = stdout, stderr
        if failure is not None:
            raise failure
        return ProcessResult(args, proc.returncode, stdout, stderr)


def _terminate_process(proc, grace):
    try:
        if os.name == "nt":
            proc.terminate()
        else:
            os.killpg(proc.pid, signal.SIGTERM)
        proc.wait(timeout=grace)
    except (OSError, subprocess.TimeoutExpired):
        try:
            if os.name == "nt":
                proc.kill()
            else:
                os.killpg(proc.pid, signal.SIGKILL)
        except OSError:
            pass
        try:
            proc.wait(timeout=grace)
        except subprocess.TimeoutExpired:
            pass


def read_regular_file_nofollow(path, *, max_size=16 * 1024 * 1024, owner_only=True):
    """Read a bounded regular file without following its final symlink."""
    path = Path(path)
    try:
        before = path.lstat()
    except FileNotFoundError:
        raise
    reparse = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)
    if (stat.S_ISLNK(before.st_mode) or not stat.S_ISREG(before.st_mode)
            or (reparse and getattr(before, "st_file_attributes", 0) & reparse)):
        raise PlatformServiceError(f"Unsafe or non-regular file: {path}")
    # os.read must return the original CRLF and Ctrl-Z bytes on Windows.
    flags = os.O_RDONLY | getattr(os, "O_CLOEXEC", 0) | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_BINARY", 0)
    fd = os.open(path, flags)
    try:
        info = os.fstat(fd)
        if (before.st_dev, before.st_ino) != (info.st_dev, info.st_ino):
            raise FileChangedError(f"File identity changed while opening: {path}")
        if not stat.S_ISREG(info.st_mode) or info.st_size > max_size:
            raise PlatformServiceError(f"Unsafe or oversized regular file: {path}")
        if owner_only and hasattr(os, "getuid") and info.st_uid != os.getuid():
            raise PermissionError(f"File is owned by another account: {path}")
        chunks = []
        remaining = max_size + 1
        while remaining:
            chunk = os.read(fd, min(65536, remaining))
            if not chunk:
                break
            chunks.append(chunk)
            remaining -= len(chunk)
        payload = b"".join(chunks)
        if len(payload) > max_size:
            raise PlatformServiceError(f"File exceeded read limit: {path}")
        after = os.fstat(fd)
        try:
            path_after = path.lstat()
        except FileNotFoundError as exc:
            raise FileChangedError(f"File was replaced while being read: {path}") from exc
        if (stat.S_ISLNK(path_after.st_mode) or not stat.S_ISREG(path_after.st_mode)
                or (reparse and getattr(path_after, "st_file_attributes", 0) & reparse)):
            raise PlatformServiceError(f"File became unsafe while being read: {path}")
        if ((info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns)
                != (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns)
                or (after.st_dev, after.st_ino) != (path_after.st_dev, path_after.st_ino)):
            raise FileChangedError(f"File changed while being read: {path}")
        return payload
    finally:
        os.close(fd)


_LEGACY_MIGRATION_JOURNAL = ".legacy-migration-v1.json"
_LEGACY_MIGRATION_LOCK = ".legacy-migration.lock"
_MIGRATION_STATES = {"active", "completed", "rolled_back", "rollback_incomplete"}
_ITEM_STATES = {"pending", "copied", "destination-exists", "ambiguous", "rolled-back", "preserved-modified"}

def _migration_journal_path(paths):
    return paths.data_dir / _LEGACY_MIGRATION_JOURNAL

def _write_migration_journal(path, journal):
    encoded = (json.dumps(journal, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
    atomic_write_bytes(path, encoded, mode=0o600)

def _completed_source_root(source, relative):
    """Parse historical paths lexically. Never open or resolve a recorded root."""
    path_type = PureWindowsPath if isinstance(relative, PureWindowsPath) else Path
    recorded = path_type(source)
    if (not recorded.is_absolute() or ".." in recorded.parts or "\x00" in source
            or len(recorded.parts) <= len(relative.parts)):
        return None
    if isinstance(recorded, PureWindowsPath):
        if (len(recorded.drive) != 2 or not recorded.drive[0].isascii()
                or not recorded.drive[0].isalpha()
                or any(part.endswith((" ", ".")) or any(c in '<>:"|?*' or ord(c) < 32 for c in part)
                       for part in recorded.parts[1:])):
            return None
    root = recorded.parents[len(relative.parts) - 1]
    if str(root / relative) != source:
        return None
    return root


def _load_migration_journal(paths, *, max_bytes=1024 * 1024, read_only_history=False):
    path = _migration_journal_path(paths)
    payload = read_regular_file_nofollow(path, max_size=max_bytes)
    try:
        value = json.loads(payload.decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise PlatformServiceError("Legacy migration journal is invalid") from exc
    if not isinstance(value, dict) or set(value) != {"format", "transaction_id", "state", "items"}:
        raise PlatformServiceError("Legacy migration journal schema is invalid")
    if value["format"] != 1 or value["state"] not in _MIGRATION_STATES or not isinstance(value["items"], list):
        raise PlatformServiceError("Legacy migration journal version or state is invalid")
    if not isinstance(value["transaction_id"], str) or not value["transaction_id"].isascii() or len(value["transaction_id"]) != 32:
        raise PlatformServiceError("Legacy migration transaction id is invalid")
    try:
        if uuid.UUID(hex=value["transaction_id"]).hex != value["transaction_id"]:
            raise ValueError
    except ValueError as exc:
        raise PlatformServiceError("Legacy migration transaction id is invalid") from exc
    allowed = {str(dst.absolute()): src.absolute() for src, dst in paths.legacy_file_targets()}
    history = read_only_history and value["state"] == "completed"
    recorded_root = None
    seen = set()
    for item in value["items"]:
        allowed_item_keys = {"source", "target", "sha256", "status", "dev", "ino"}
        if not isinstance(item, dict) or not {"source", "target", "sha256", "status"} <= set(item) or not set(item) <= allowed_item_keys:
            raise PlatformServiceError("Legacy migration journal item is invalid")
        source, target = item["source"], item["target"]
        if (not isinstance(source, str) or not isinstance(target, str)
                or target not in allowed or target in seen):
            raise PlatformServiceError("Legacy migration journal contains an unrecognized path")
        seen.add(target)
        expected = allowed[target]
        if source == str(expected):
            root = paths.install_dir
        elif history and item["status"] in ("copied", "destination-exists", "ambiguous", "preserved-modified"):
            root = _completed_source_root(source, expected.relative_to(paths.install_dir))
        else:
            root = None
        if root is None or (recorded_root is not None and root != recorded_root):
            raise PlatformServiceError("Legacy migration journal contains an unrecognized path")
        recorded_root = root
        if not isinstance(item["sha256"], str) or len(item["sha256"]) != 64 or any(c not in "0123456789abcdef" for c in item["sha256"]):
            raise PlatformServiceError("Legacy migration journal hash is invalid")
        if item["status"] not in _ITEM_STATES:
            raise PlatformServiceError("Legacy migration journal status is invalid")
        has_identity = "dev" in item or "ino" in item
        if item["status"] == "copied" and (not isinstance(item.get("dev"), int) or not isinstance(item.get("ino"), int)):
            raise PlatformServiceError("Legacy migration journal lacks copied-file identity")
        if item["status"] != "copied" and has_identity:
            raise PlatformServiceError("Legacy migration journal has unexpected file identity")
    return value

def _journal_item_paths(item):
    return Path(item["source"]), Path(item["target"])

def _target_info(target):
    try:
        info = target.lstat()
    except FileNotFoundError:
        return None
    if stat.S_ISLNK(info.st_mode) or not stat.S_ISREG(info.st_mode):
        raise PlatformServiceError(f"Refusing unsafe migration destination: {target}")
    if hasattr(os, "getuid") and info.st_uid != os.getuid():
        raise PermissionError(f"Migration destination is owned by another account: {target}")
    return info

def _digest_file(path, *, max_file_size):
    return hashlib.sha256(read_regular_file_nofollow(path, max_size=max_file_size)).hexdigest()

def _migration_result(item, *, terminal_status=None):
    source, target = _journal_item_paths(item)
    if terminal_status is not None:
        status = terminal_status
    elif item["status"] == "copied":
        status = item["sha256"]
    elif item["status"] in {"destination-exists", "ambiguous"}:
        status = "destination-exists"
    elif item["status"] == "rolled-back":
        status = "rolled-back"
    elif item["status"] == "preserved-modified":
        status = "destination-preserved"
    else:
        status = item["status"]
    return source, target, status

def _resume_legacy_journal(paths, journal, *, max_file_size):
    journal_path = _migration_journal_path(paths)
    journal["state"] = "active"
    _write_migration_journal(journal_path, journal)
    try:
        for item in journal["items"]:
            if item["status"] in {"destination-exists", "ambiguous", "preserved-modified"}:
                continue
            source, target = _journal_item_paths(item)
            info = _target_info(target)
            if item["status"] == "copied":
                if info is not None and info.st_dev == item["dev"] and info.st_ino == item["ino"] and _digest_file(target, max_file_size=max_file_size) == item["sha256"]:
                    continue
                # Never overwrite a destination that was removed or changed after a copy.
                item.pop("dev", None); item.pop("ino", None)
                item["status"] = "destination-exists" if info is not None else "pending"
                _write_migration_journal(journal_path, journal)
                if item["status"] != "pending":
                    continue
            if item["status"] != "pending":
                continue
            if info is not None:
                # A crash can happen after atomic publication but before the journal
                # records the inode. Preserve that ambiguous file; never guess ownership.
                source_hash = _digest_file(source, max_file_size=max_file_size)
                item["status"] = "ambiguous" if _digest_file(target, max_file_size=max_file_size) == source_hash == item["sha256"] else "destination-exists"
                _write_migration_journal(journal_path, journal)
                continue
            payload = read_regular_file_nofollow(source, max_size=max_file_size)
            if hashlib.sha256(payload).hexdigest() != item["sha256"]:
                raise PlatformServiceError(f"Legacy source changed since migration was staged: {source}")
            try:
                atomic_write_bytes(target, payload, mode=0o600, overwrite=False)
            except FileExistsError:
                info = _target_info(target)
                if info is None:
                    raise
                item["status"] = "ambiguous" if _digest_file(target, max_file_size=max_file_size) == item["sha256"] else "destination-exists"
                _write_migration_journal(journal_path, journal)
                continue
            info = _target_info(target)
            if info is None or _digest_file(target, max_file_size=max_file_size) != item["sha256"]:
                raise PlatformServiceError(f"Legacy migration destination failed verification: {target}")
            item.update(status="copied", dev=int(info.st_dev), ino=int(info.st_ino))
            _write_migration_journal(journal_path, journal)
        journal["state"] = "completed"
        _write_migration_journal(journal_path, journal)
        return tuple(_migration_result(item) for item in journal["items"])
    except BaseException:
        try:
            _rollback_legacy_journal(paths, journal, max_file_size=max_file_size)
        except BaseException:
            # Keep the durable journal for the next explicit recovery attempt.
            journal["state"] = "rollback_incomplete"
            try:
                _write_migration_journal(journal_path, journal)
            except BaseException:
                pass
        raise

def _rollback_legacy_journal(paths, journal, *, max_file_size):
    journal_path = _migration_journal_path(paths)
    failures = []
    for item in reversed(journal["items"]):
        if item["status"] != "copied":
            continue
        _, target = _journal_item_paths(item)
        info = _target_info(target)
        if info is None:
            item.pop("dev", None); item.pop("ino", None); item["status"] = "rolled-back"
            _write_migration_journal(journal_path, journal)
            continue
        if (info.st_dev, info.st_ino) != (item["dev"], item["ino"]) or _digest_file(target, max_file_size=max_file_size) != item["sha256"]:
            item.pop("dev", None); item.pop("ino", None); item["status"] = "preserved-modified"
            failures.append(str(target))
            _write_migration_journal(journal_path, journal)
            continue
        # The destination tree is private to this user. Recheck the leaf without
        # following symlinks immediately before unlinking the transaction-owned copy.
        current = _target_info(target)
        if current is None or (current.st_dev, current.st_ino) != (item["dev"], item["ino"]):
            item.pop("dev", None); item.pop("ino", None); item["status"] = "preserved-modified"
            failures.append(str(target))
        else:
            target.unlink()
            item.pop("dev", None); item.pop("ino", None); item["status"] = "rolled-back"
        _write_migration_journal(journal_path, journal)
    journal["state"] = "rollback_incomplete" if failures else "rolled_back"
    _write_migration_journal(journal_path, journal)
    if failures:
        raise PlatformServiceError("Rollback preserved changed destinations: " + ", ".join(failures))
    return tuple(_migration_result(item) for item in journal["items"])

def _preflight_legacy_items(paths, *, max_file_size):
    items = []
    for source, target in paths.legacy_file_targets():
        try:
            info = source.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(info.st_mode) or not stat.S_ISREG(info.st_mode):
            raise PlatformServiceError(f"Refusing unsafe legacy data source: {source}")
        if info.st_size > max_file_size:
            raise PlatformServiceError(f"Legacy data file exceeds migration limit: {source}")
        if hasattr(os, "getuid") and info.st_uid != os.getuid():
            raise PermissionError(f"Legacy file is owned by another account: {source}")
        payload = read_regular_file_nofollow(source, max_size=max_file_size)
        target_info = _target_info(target)
        items.append({
            "source": str(source.absolute()), "target": str(target.absolute()),
            "sha256": hashlib.sha256(payload).hexdigest(),
            "status": "destination-exists" if target_info is not None else "pending",
        })
    return items

def migrate_legacy_files(paths: AppPaths, *, max_file_size=16 * 1024 * 1024):
    """Transactionally copy known legacy files; sources are never removed or overwritten.

    A persistent journal supports resume after process death. Normal exceptions roll back
    only copies whose inode and digest were durably recorded; ambiguous post-crash files
    are preserved and treated as already present.
    """
    paths.ensure_user_dirs()
    lock_path = paths.data_dir / _LEGACY_MIGRATION_LOCK
    journal_path = _migration_journal_path(paths)
    with FileLock(lock_path, timeout=5.0):
        if journal_path.exists() or journal_path.is_symlink():
            journal = _load_migration_journal(paths, read_only_history=True)
            if journal["state"] == "active":
                return _resume_legacy_journal(paths, journal, max_file_size=max_file_size)
            return tuple(_migration_result(item, terminal_status="destination-exists" if journal["state"] == "completed" else None) for item in journal["items"])
        items = _preflight_legacy_items(paths, max_file_size=max_file_size)
        if not items:
            return ()
        journal = {"format": 1, "transaction_id": uuid.uuid4().hex, "state": "active", "items": items}
        _write_migration_journal(journal_path, journal)
        return _resume_legacy_journal(paths, journal, max_file_size=max_file_size)

def recover_legacy_migration(paths: AppPaths, *, action, max_file_size=16 * 1024 * 1024):
    """Explicitly resume or roll back the last journaled legacy-data migration."""
    if action not in {"resume", "rollback"}:
        raise ValueError("action must be 'resume' or 'rollback'")
    paths.ensure_user_dirs()
    with FileLock(paths.data_dir / _LEGACY_MIGRATION_LOCK, timeout=5.0):
        journal = _load_migration_journal(paths)
        if action == "rollback":
            return _rollback_legacy_journal(paths, journal, max_file_size=max_file_size)
        if journal["state"] in {"rolled_back", "rollback_incomplete"}:
            for item in journal["items"]:
                if item["status"] == "rolled-back":
                    item["status"] = "pending"
            journal["state"] = "active"
            _write_migration_journal(_migration_journal_path(paths), journal)
        return _resume_legacy_journal(paths, journal, max_file_size=max_file_size)


def repair_owner_permissions(root, on_error, progress):
    """Restore owner write access without widening group/other access or following links."""
    excluded = {".git", ".github", "__pycache__", ".opm337", "backup", "auto-backup",
                "sicherung", "backups", "cam-verwaltung", "receiver-praxis"}
    changed = scanned = 0

    def safe(info):
        return not (stat.S_ISLNK(info.st_mode) or
                    getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT)

    def visit(directory):
        nonlocal changed, scanned
        try:
            with os.scandir(directory) as entries:
                names = [entry.name for entry in entries]
        except OSError as exc:
            on_error(exc)
            return
        for name in names:
            scanned += 1
            progress(scanned)
            if name.casefold().rstrip(" .") in excluded:
                continue
            try:
                if os.name == "nt":
                    path = directory / name
                    info = path.lstat()
                else:
                    info = os.stat(name, dir_fd=directory, follow_symlinks=False)
                if not safe(info):
                    continue
                folder = stat.S_ISDIR(info.st_mode)
                if not folder and (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1):
                    continue
                if os.name == "nt":
                    if folder:
                        visit(path)
                    elif not info.st_mode & stat.S_IWRITE:
                        os.chmod(path, stat.S_IWRITE)
                        changed += 1
                    continue
                if info.st_uid != os.getuid() or info.st_mode & (stat.S_ISUID | stat.S_ISGID):
                    continue
                needed = stat.S_IWUSR | (stat.S_IXUSR if folder else 0)
                if not folder and info.st_mode & needed == needed:
                    continue
                flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
                fd = os.open(name, flags | (os.O_DIRECTORY if folder else 0), dir_fd=directory)
                try:
                    current = os.fstat(fd)
                    if (not os.path.samestat(info, current) or current.st_uid != info.st_uid
                            or current.st_mode != info.st_mode or current.st_nlink != info.st_nlink):
                        raise PermissionError(name)
                    if current.st_mode & needed != needed:
                        os.fchmod(fd, stat.S_IMODE(current.st_mode) | needed)
                        changed += 1
                    if folder:
                        visit(fd)
                finally:
                    os.close(fd)
            except OSError as exc:
                on_error(exc)

    root = Path(root)
    try:
        if not safe(root.lstat()):
            raise PermissionError(str(root))
        if os.name == "nt":
            visit(root)
        else:
            fd = os.open(root, os.O_DIRECTORY | os.O_RDONLY | os.O_NOFOLLOW)
            try:
                visit(fd)
            finally:
                os.close(fd)
    except OSError as exc:
        on_error(exc)
    return changed
