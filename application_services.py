"""Qt-free application services shared by presentation adapters."""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import ast
import json
import os
import re
import stat
from pathlib import Path, PurePosixPath
import threading
import tempfile
import zipfile
import uuid

from platform_services import (AppPaths, FileChangedError, FileLock, PlatformServiceError, ProcessRunner,
                               atomic_write_bytes, default_build_paths, read_regular_file_nofollow)


class ServiceError(RuntimeError):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = str(code)


class ConfigurationError(ServiceError):
    def __init__(self, message):
        super().__init__("configuration", message)


@dataclass(frozen=True)
class ProgressEvent:
    operation: str
    percent: int | None = None
    message: str = ""
    completed: int | None = None
    total: int | None = None


class OperationContext:
    """Neutral cancellation/progress contract; does not depend on Qt."""
    def __init__(self, *, cancel_event=None, progress=None):
        self.cancel_event = cancel_event or threading.Event()
        self.progress_callback = progress

    def checkpoint(self):
        if self.cancel_event.is_set():
            raise ServiceError("cancelled", "Operation cancelled.")

    def report(self, event: ProgressEvent):
        self.checkpoint()
        if self.progress_callback is not None:
            self.progress_callback(event)


class ConfigStore:
    """Atomic private JSON configuration store shared by GUI and CLI."""
    def __init__(self, path, *, lock_timeout=0.0):
        self.path = Path(path)
        self.lock_timeout = lock_timeout

    def read(self, *, default=None):
        try:
            payload = read_regular_file_nofollow(self.path, max_size=4 * 1024 * 1024)
        except FileNotFoundError:
            return {} if default is None else dict(default)
        except FileChangedError as exc:
            raise ServiceError("conflict", "Configuration changed during read. Preview again.") from exc
        except (OSError, ValueError) as exc:
            raise ConfigurationError(f"Configuration path is unsafe or unreadable: {exc}") from exc
        try:
            value = json.loads(payload.decode("utf-8-sig"))
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            raise ConfigurationError(f"Configuration file is invalid: {exc}") from exc
        if not isinstance(value, dict):
            raise ConfigurationError("Configuration must contain a JSON object.")
        return value

    def write(self, config, *, preserve_keys=("webif_styles",)):
        if not isinstance(config, dict):
            raise TypeError("Configuration must be a dict")
        lock = self.path.with_name(self.path.name + ".lock")
        with FileLock(lock, timeout=self.lock_timeout):
            current = self.read(default={})
            output = dict(config)
            for key in preserve_keys:
                if key in current:
                    output[key] = current[key]
            payload = json.dumps(output, indent=4, ensure_ascii=False).encode("utf-8")
            try:
                atomic_write_bytes(self.path, payload, mode=0o600)
            except (OSError, ValueError) as exc:
                raise ConfigurationError(f"Could not save configuration: {exc}") from exc
        return output

    def update(self, updates, *, preserve_keys=("webif_styles",), default=None):
        if not isinstance(updates, dict):
            raise TypeError("Configuration updates must be a dict")
        lock = self.path.with_name(self.path.name + ".lock")
        with FileLock(lock, timeout=self.lock_timeout):
            previous = self.read(default=default)
            current = dict(previous)
            current.update(updates)
            for key in preserve_keys:
                if key in previous:
                    # Protected GUI-owned sections survive unrelated service updates.
                    current[key] = previous[key]
            # Avoid nested locking by performing the atomic write directly here.
            payload = json.dumps(current, indent=4, ensure_ascii=False).encode("utf-8")
            try:
                atomic_write_bytes(self.path, payload, mode=0o600)
            except (OSError, ValueError) as exc:
                raise ConfigurationError(f"Could not save configuration: {exc}") from exc
            return current

    def update_if_fingerprint(self, updates, expected_fingerprint, *, removals=(), preserve_keys=("webif_styles",)):
        """Atomically compare the planned base and commit a config update."""
        lock = self.path.with_name(self.path.name + ".lock")
        with FileLock(lock, timeout=self.lock_timeout):
            previous = self.read(default=default_build_paths())
            actual = self.fingerprint_of(previous)
            if not __import__("hmac").compare_digest(actual, str(expected_fingerprint)):
                raise ServiceError("conflict", "Configuration changed after preview; preview again.")
            current = dict(previous)
            current.update(updates)
            for key in removals:
                current.pop(key, None)
            for key in preserve_keys:
                if key in previous:
                    current[key] = previous[key]
            data = json.dumps(current, indent=4, ensure_ascii=False).encode("utf-8")
            try:
                atomic_write_bytes(self.path, data, mode=0o600)
            except (OSError, ValueError) as exc:
                raise ConfigurationError(f"Could not save configuration: {exc}") from exc
            return current

    AUTOMATION_KEYS = ("patch_auto_fix", "developer_oscam_git_sync")

    def commit_automation(self, original, updates):
        """Check the dialog fields, then guard the final read/write under the config lock."""
        if set(updates) != set(self.AUTOMATION_KEYS) or any(type(v) is not bool for v in updates.values()):
            raise ConfigurationError("Invalid automation preferences.")

        def fields(config):
            # Preserve the distinction between absent, false, zero and malformed values.
            return self.fingerprint_of({k: config[k] for k in self.AUTOMATION_KEYS if k in config})

        current = self.read(default=default_build_paths())
        if fields(original) != fields(current):
            raise ServiceError("conflict", "Automation preferences changed while the dialog was open.")
        return self.update_if_fingerprint(updates, self.fingerprint_of(current))

    def fingerprint(self):
        """Return a stable digest of the saved config or the fresh profile defaults."""
        return self.fingerprint_of(self.read(default=default_build_paths()))

    @staticmethod
    def fingerprint_of(current):
        payload = json.dumps(current, sort_keys=True, ensure_ascii=False,
                             separators=(",", ":")).encode("utf-8")
        return hashlib.sha256(payload).hexdigest()


class ConfigurationService:
    """Validated configuration mutations shared by terminal and GUI adapters."""
    MUTABLE_KEYS = {
        "language": str,
        "theme_mode": str,
        "color": str,
        "blink_speed": int,
        "led_enabled": bool,
        "allow_telemetry": bool,
        "weather_city": str,
        "commit_count": int,
        "oscam_source": str,
        "patch_modifier": str,
    }
    LANGUAGE_VALUES = {"de", "en", "it", "pl", "tr", "gr", "el"}

    def __init__(self, store, *, themes_path=None):
        self.store = store
        self.theme_names = self._read_theme_names(themes_path) if themes_path else frozenset()

    @staticmethod
    def _read_theme_names(path):
        if path is None:
            return frozenset()
        try:
            source = read_regular_file_nofollow(path, max_size=2 * 1024 * 1024).decode("utf-8")
            tree = ast.parse(source, filename=str(path), mode="exec")
            for node in tree.body:
                if isinstance(node, ast.Assign) and any(
                        isinstance(target, ast.Name) and target.id == "DIFF_COLORS"
                        for target in node.targets):
                    catalog = ast.literal_eval(node.value)
                    if isinstance(catalog, dict) and len(catalog) == 80 and all(
                            isinstance(key, str) for key in catalog):
                        return frozenset(catalog)
                    break
        except (OSError, UnicodeError, SyntaxError, ValueError, TypeError):
            pass
        return frozenset()

    def validate(self, updates):
        if not isinstance(updates, dict):
            raise ConfigurationError("Configuration updates must be an object.")
        for key, value in updates.items():
            expected = self.MUTABLE_KEYS.get(key)
            if expected is None:
                raise ConfigurationError(f"Configuration key is not writable through this interface: {key}")
            if expected is int and isinstance(value, bool):
                raise ConfigurationError(f"Invalid value type for configuration key: {key}")
            if not isinstance(value, expected):
                raise ConfigurationError(f"Invalid value type for configuration key: {key}")
            if key == "language" and value.lower() not in self.LANGUAGE_VALUES:
                raise ConfigurationError("Unsupported language value.")
            if key == "theme_mode" and (not value.strip() or len(value) > 64):
                raise ConfigurationError("Invalid theme mode.")
            if key == "theme_mode" and value not in {"standard", "matrix"}:
                raise ConfigurationError("theme_mode must be standard or matrix.")
            if key == "blink_speed" and not 50 <= value <= 10000:
                raise ConfigurationError("blink_speed must be between 50 and 10000 milliseconds.")
            if key == "commit_count" and not 1 <= value <= 100:
                raise ConfigurationError("commit_count must be between 1 and 100.")
            if key in {"weather_city", "oscam_source", "patch_modifier"} and (
                    not value.strip() or len(value) > 255 or "\x00" in value):
                raise ConfigurationError(f"Invalid value for configuration key: {key}")
        if "color" in updates and updates["color"] not in self.theme_names:
            raise ConfigurationError("Color must match one of the verified 80 built-in themes.")
        return dict(updates)

    def preview(self, updates=None, *, removals=()):
        updates = {} if updates is None else updates
        updates = self.validate(updates)
        removals = tuple(removals)
        if not updates and not removals:
            raise ConfigurationError("A configuration update or removal is required.")
        if any(key not in self.MUTABLE_KEYS for key in removals):
            raise ConfigurationError("A protected or unsupported configuration key cannot be removed.")
        # Bind the preview and confirmation to one validated read.
        current = self.store.read(default=default_build_paths())
        fingerprint = self.store.fingerprint_of(current)
        plan = {"config_path": str(self.store.path.absolute()),
                "config_fingerprint": fingerprint, "updates": updates,
                "removals": sorted(removals)}
        token = hashlib.sha256(json.dumps(plan, sort_keys=True, ensure_ascii=False,
                                          separators=(",", ":")).encode("utf-8")).hexdigest()
        affected = set(updates) | set(removals)
        return {"operation": "config.mutate",
                "config_fingerprint": fingerprint,
                "current": {key: current.get(key) for key in sorted(affected)},
                "proposed": updates, "remove": sorted(removals),
                "confirmation_token": token}

    def apply(self, updates, confirmation_token, *, removals=()):
        updates = self.validate(updates)
        removals = tuple(removals)
        preview = self.preview(updates, removals=removals)
        if not self.token_matches(preview, confirmation_token):
            raise ServiceError("conflict", "Configuration changed or confirmation token is invalid; preview again.")
        return self.store.update_if_fingerprint(updates, preview["config_fingerprint"],
                                               removals=removals)

    @staticmethod
    def token_matches(preview, confirmation_token):
        return isinstance(confirmation_token, str) and __import__("hmac").compare_digest(
            preview["confirmation_token"], confirmation_token)


def check_update_paths(content):
    """Reject private CAM paths in both the payload and the deletion manifest."""
    from io import BytesIO
    from signed_updates import UpdateVerificationError, read_deletions
    with zipfile.ZipFile(BytesIO(content)) as archive:
        def check(name):
            if any(part.casefold().rstrip(' .') in {'cam-verwaltung','receiver-praxis'}
                   for part in name.split('/')):
                raise UpdateVerificationError("Update targets private receiver data.")
        for name in archive.namelist():
            check(name)
        for name in read_deletions(archive):
            check(name)


class SignedUpdateService:
    """Adapter to the existing signed updater; signature policy remains authoritative there."""
    def download_verified_update(self, current_version, latest_version, *, allow_delta=False,
                                 progress=None, checkpoint=None):
        try:
            from signed_updates import UpdateVerificationError, download_verified_update
        except ImportError as exc:
            raise ServiceError("prerequisite", "Signed update dependencies are unavailable.") from exc
        try:
            content = download_verified_update(
                current_version, latest_version, allow_delta=allow_delta,
                progress=progress, checkpoint=checkpoint,
            )
            check_update_paths(content)
            return content
        except UpdateVerificationError as exc:
            raise ServiceError("integrity", "Signed update verification failed.") from exc
        except Exception as exc:
            raise ServiceError("system", "Signed update download failed.") from exc


class UpdateStagingService:
    """Stage only a release already verified by the existing signed updater."""
    _VERSION = __import__("re").compile(r"(?:0|[1-9][0-9]{0,5})\.(?:0|[1-9][0-9]{0,5})\.(?:0|[1-9][0-9]{0,5})\Z")

    def __init__(self, paths, downloader):
        self.paths = paths
        self.downloader = downloader

    def preview(self, current_version, latest_version=None, *, allow_delta=True):
        current = str(current_version).removeprefix("v")
        latest = None if latest_version is None else str(latest_version).removeprefix("v")
        if not self._VERSION.fullmatch(current) or (latest is not None and not self._VERSION.fullmatch(latest)):
            raise ConfigurationError("Invalid update version.")
        target = latest or "latest"
        destination = Path(self.paths.cache_dir) / "verified-updates" / f"update-{target}.zip"
        plan = {"operation": "update.stage", "current_version": current,
                "latest_version": latest, "allow_delta": bool(allow_delta),
                "destination": str(destination.absolute())}
        token = hashlib.sha256(json.dumps(plan, sort_keys=True, separators=(",", ":"))
                               .encode("utf-8")).hexdigest()
        return {**plan, "confirmation_token": token}

    def download(self, current_version, latest_version=None, *, confirmation_token,
                 allow_delta=True, progress=None, checkpoint=None):
        plan = self.preview(current_version, latest_version, allow_delta=allow_delta)
        if not ConfigurationService.token_matches(plan, confirmation_token):
            raise ServiceError("conflict", "Update preview or confirmation token is stale.")
        destination = Path(plan["destination"])
        if destination.exists() or destination.is_symlink():
            raise ServiceError("conflict", "Verified update already exists; refusing to overwrite it.")
        try:
            content = self.downloader.download_verified_update(
                plan["current_version"], plan["latest_version"], allow_delta=allow_delta,
                progress=progress, checkpoint=checkpoint,
            )
        except ServiceError:
            raise
        except Exception as exc:
            raise ServiceError("system", "Signed update could not be retrieved safely.") from exc
        directory = self.paths.ensure_cache_dir() / "verified-updates"
        directory.mkdir(mode=0o700, exist_ok=True)
        if directory.is_symlink() or not directory.is_dir():
            raise ServiceError("integrity", "Unsafe verified-update staging directory.")
        if hasattr(os, "getuid") and directory.stat().st_uid != os.getuid():
            raise ServiceError("integrity", "Verified-update staging directory has a different owner.")
        if os.name != "nt" and stat.S_IMODE(directory.stat().st_mode) != 0o700:
            os.chmod(directory, 0o700)
        try:
            atomic_write_bytes(destination, content, mode=0o600, overwrite=False)
        except (OSError, ValueError) as exc:
            raise ServiceError("system", f"Verified update could not be staged: {exc}") from exc
        return {"status": "ok", "operation": "update.stage", "path": str(destination),
                "bytes": len(content), "sha256": hashlib.sha256(content).hexdigest(),
                "installed": False}


class UpdateInstallationService:
    """Shared, Qt-free authenticated update installation use case.

    The installer remains the established signed GUI transaction engine, now
    called through the same token-checked service API by GUI and CLI.
    """
    _VERSION = re.compile(r"(?:0|[1-9][0-9]{0,5})\.(?:0|[1-9][0-9]{0,5})\.(?:0|[1-9][0-9]{0,5})\Z")

    def preview(self, project_dir, current_version, latest_version=None):
        raw_project = Path(project_dir).expanduser()
        absolute = Path(os.path.abspath(os.fspath(raw_project)))
        cursor = Path(absolute.anchor)
        for part in absolute.parts[1:]:
            cursor /= part
            if cursor.is_symlink():
                raise ServiceError("integrity", "Update project path traverses a symbolic link.")
        project = absolute.resolve(strict=True)
        if not project.is_dir():
            raise ServiceError("integrity", "Update project path is not a directory.")
        current = str(current_version).removeprefix("v")
        latest = None if latest_version is None else str(latest_version).removeprefix("v")
        if not self._VERSION.fullmatch(current) or (latest is not None and not self._VERSION.fullmatch(latest)):
            raise ServiceError("configuration", "Invalid update version.")
        plan = {"operation": "update.install", "project": str(project),
                "current_version": current, "latest_version": latest}
        token = hashlib.sha256(json.dumps(plan, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        return {**plan, "confirmation_token": token, "authenticated_download_required": True}

    def install(self, project_dir, current_version, latest_version, confirmation_token, *,
                language="en", protected_dirs=(), protected_files=(), custom_keys=(),
                update_progress=None, report_failure=None, report_log=None, checkpoint=None, text=None):
        plan = self.preview(project_dir, current_version, latest_version)
        if not ConfigurationService.token_matches(plan, confirmation_token):
            raise ServiceError("conflict", "Update preview or confirmation token is stale.")
        from update_installation import install_verified_release
        noop = lambda *args, **kwargs: None
        try:
            return install_verified_release(
                Path(plan["project"]), plan["latest_version"], plan["current_version"], language,
                set(protected_dirs), set(protected_files), tuple(custom_keys),
                update_progress or noop, report_failure or noop, report_log or noop,
                checkpoint or noop, text=text,
            )
        except ServiceError:
            raise
        except Exception as exc:
            raise ServiceError("system", "Authenticated update transaction failed.") from exc


class ConflictPolicyService:
    """Thin Qt-free delegation to the existing signed conflict-rule validator."""
    def verify_update_rules(self, project, archive, prefix, deletions, public_key):
        from conflict_rules import verify_update_rules
        return verify_update_rules(project, archive, prefix, deletions, public_key)

    def validate_rules(self, content, read_patch, *, signature=None, public_key=None):
        from conflict_rules import validated_rules
        return validated_rules(content, read_patch, signature=signature, public_key=public_key)


class SourceService:
    """Read-only Git queries through the argument-vector process adapter."""
    def __init__(self, runner=None):
        self.runner = runner or ProcessRunner(output_limit=256 * 1024)

    @staticmethod
    def _safe_git_env():
        env = {k: v for k, v in os.environ.items()
               if not k.startswith("GIT_") or k in ("GIT_ALLOW_PROTOCOL", "GIT_PROTOCOL_FROM_USER")}
        env.update({"GIT_NO_REPLACE_OBJECTS": "1", "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull,
                    "GIT_TERMINAL_PROMPT": "0", "GIT_OPTIONAL_LOCKS": "0",
                    "GIT_ATTR_NOSYSTEM": "1"})
        return env

    def head(self, repository):
        result = self.runner.run(("git", "-c", "core.fsmonitor=false", "-C", str(Path(repository)),
                                  "rev-parse", "--verify", "HEAD"),
                                 env=self._safe_git_env(), timeout=15)
        if result.returncode:
            raise ServiceError("source", result.stderr.decode("utf-8", "replace").strip() or "Git HEAD query failed")
        value = result.stdout.decode("ascii", "strict").strip()
        if len(value) not in (40, 64) or any(c not in "0123456789abcdef" for c in value.lower()):
            raise ServiceError("integrity", "Git returned an invalid object id")
        return value.lower()

    def status(self, repository):
        repository = Path(repository)
        env = self._safe_git_env()
        base = ("git", "-c", "core.fsmonitor=false", "-C", str(repository))
        configured = self.runner.run((*base, "config", "--local", "--name-only", "--get-regexp",
                                      r"^filter\..*\.(clean|process|smudge)$"),
                                     env=env, timeout=10)
        if configured.returncode not in (0, 1):
            raise ServiceError("source", configured.stderr.decode("utf-8", "replace").strip()
                               or "Could not inspect local Git filter configuration")
        filter_names = set()
        for raw_key in configured.stdout.decode("utf-8", "strict").splitlines():
            parts = raw_key.split(".")
            if len(parts) < 3 or parts[0] != "filter" or parts[-1] not in {"clean", "process", "smudge"}:
                raise ServiceError("integrity", "Malformed local Git filter key")
            name = ".".join(parts[1:-1])
            if not name or len(name) > 128 or any(c not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_.-" for c in name):
                raise ServiceError("integrity", "Unsupported local Git filter name")
            filter_names.add(name)
            if len(filter_names) > 128:
                raise ServiceError("integrity", "Too many local Git filters to inspect safely")
        overrides = tuple(arg for name in sorted(filter_names)
                          for arg in ("-c", f"filter.{name}.clean=", "-c", f"filter.{name}.process=",
                                      "-c", f"filter.{name}.smudge="))
        result = self.runner.run((*base, "-c", "core.untrackedCache=false", "-c",
                                  "core.hooksPath=" + os.devnull, *overrides,
                                  "status", "--porcelain=v1", "-z", "--untracked-files=all",
                                  "--ignore-submodules=all"), env=env, timeout=30)
        if result.returncode:
            raise ServiceError("source", result.stderr.decode("utf-8", "replace").strip() or "Git status query failed")
        return result.stdout


class PatchApplicationError(ServiceError):
    """Distinguish a rejected preview from an unverified write in both clients."""
    def __init__(self, code, reason, detail=""):
        self.reason = reason
        self.detail = detail
        super().__init__(code, detail or self.localized("en"))

    def localized(self, language):
        from patch_automation_text import message
        return message(language, self.reason)


class PatchApplicationService:
    """Shared, Qt-free preview/apply path for Git patches used by GUI and CLI."""
    def __init__(self, runtime_dir, *, runner=None):
        self.paths = runtime_dir if hasattr(runtime_dir, "ensure_runtime_dir") else None
        self.runtime_dir = Path(runtime_dir.runtime_dir if self.paths else runtime_dir)
        self.runner = runner or ProcessRunner(output_limit=512 * 1024)
        self.sources = SourceService(self.runner)

    @staticmethod
    def _git_environment():
        env = SourceService._safe_git_env()
        env.update({"GIT_ATTR_NOSYSTEM": "1", "GIT_OPTIONAL_LOCKS": "0"})
        return env

    def _target(self, target):
        target = Path(target).expanduser().absolute()
        try:
            mode = target.lstat().st_mode
        except OSError as exc:
            raise ServiceError("prerequisite", f"Patch target is unavailable: {target}") from exc
        if stat.S_ISLNK(mode) or not stat.S_ISDIR(mode):
            raise ServiceError("integrity", "Patch target must be a real directory, not a symlink.")
        canonical = target.resolve(strict=True)
        result = self.runner.run(("git", "-c", "core.fsmonitor=false", "-C", str(canonical),
                                  "rev-parse", "--show-toplevel"),
                                 env=self._git_environment(), timeout=15)
        if result.returncode:
            raise ServiceError("prerequisite", "Patch target is not a valid Git worktree.")
        root = Path(result.stdout.decode("utf-8", "strict").strip()).resolve(strict=True)
        if root != canonical:
            raise ServiceError("integrity", "Patch target must be the Git worktree root.")
        return canonical

    def _gitlinks(self, target):
        result = self.runner.run(("git", "-c", "core.fsmonitor=false", "-C", str(target),
                                  "ls-files", "--stage", "-z"),
                                 env=self._git_environment(), timeout=30)
        if result.returncode:
            raise ServiceError("source", "Could not inspect Git submodule entries.")
        links = set()
        for entry in result.stdout.split(b"\0"):
            if entry.startswith(b"160000 ") and b"\t" in entry:
                links.add(entry.split(b"\t", 1)[1])
        self._complete(result.stdout)
        return links, hashlib.sha256(result.stdout).hexdigest()

    def _complete(self, output):
        # ProcessRunner retains only the tail on overflow. A partial manifest is unsafe.
        if len(output) >= getattr(self.runner, "output_limit", 512 * 1024):
            raise PatchApplicationError("integrity", "apply_snapshot")

    def _paths(self, target, normalized):
        paths = set()
        # Git reports the destination of a rename/copy. The reverse listing also
        # binds its source, without parsing quoted filenames from diff headers.
        directions = [()]
        if re.search(rb"(?m)^(?:rename|copy) from ", normalized):
            directions.append(("--reverse",))
        for direction in directions:
            result = self.runner.run(
                ("git", "-c", "core.fsmonitor=false", "-C", str(target), "apply", "--binary",
                 "--numstat", "-z", *direction, "-"),
                env=self._git_environment(), timeout=120, input_bytes=normalized)
            self._complete(result.stdout)
            if result.returncode or not result.stdout.endswith(b"\0"):
                raise PatchApplicationError("integrity", "apply_snapshot")
            for row in result.stdout[:-1].split(b"\0"):
                parts = row.split(b"\t", 2)
                if len(parts) != 3:
                    raise PatchApplicationError("integrity", "apply_snapshot")
                name = os.fsdecode(parts[2])
                if (Path(name).anchor or any(part in ("", ".", "..") or part.casefold() == ".git"
                                             for part in name.split("/"))
                        or (os.name == "nt" and ("\\" in name or ":" in name))):
                    raise PatchApplicationError("integrity", "apply_snapshot")
                paths.add(name)
        return sorted(paths)

    @staticmethod
    def _snapshot(folder, names, copy_to=None):
        state = {}
        for name in names:
            path = folder / name
            for parent in path.parents:
                if parent == folder:
                    break
                if parent.is_symlink() or getattr(parent, "is_junction", lambda: False)():
                    raise PatchApplicationError("integrity", "apply_snapshot")
            try:
                mode = path.lstat().st_mode
            except FileNotFoundError:
                state[name] = None
                continue
            if stat.S_ISLNK(mode):
                link = os.readlink(path)
                state[name] = ("link", link)
            elif stat.S_ISREG(mode):
                data = read_regular_file_nofollow(path, owner_only=False, max_size=path.lstat().st_size)
                state[name] = ("file", bool(mode & stat.S_IXUSR), hashlib.sha256(data).hexdigest())
            else:
                raise PatchApplicationError("integrity", "apply_snapshot")
            if copy_to is not None:
                out = copy_to / name
                out.parent.mkdir(parents=True, exist_ok=True)
                if stat.S_ISLNK(mode):
                    out.symlink_to(link)
                else:
                    with out.open("xb") as stream:
                        stream.write(data)
                    out.chmod(0o700 if mode & stat.S_IXUSR else 0o600)
        return state

    @staticmethod
    def _fingerprint(state):
        return hashlib.sha256(json.dumps(state, sort_keys=True, separators=(",", ":")).encode()).hexdigest()

    def _trial(self, target, normalized, names):
        # Work only on private copies. Preserve uncommitted contents and leave
        # the user's index, branch and object database alone.
        with tempfile.TemporaryDirectory(prefix="opm-apply-") as directory:
            scratch = Path(directory)
            before = self._snapshot(target, names, scratch)
            env = self._git_environment()
            env["GIT_CEILING_DIRECTORIES"] = str(scratch.parent.resolve())
            trial = ProcessRunner().run(("git", "-C", directory, "apply", "--binary", "-"),
                                        env=env, input_bytes=normalized, timeout=120)
            if trial.returncode:
                raise PatchApplicationError("integrity", "apply_snapshot",
                                            trial.stderr.decode("utf-8", "replace")[-4096:].strip())
            after = self._snapshot(scratch, names)
            return {"input_sha256": self._fingerprint(before),
                    "result_sha256": self._fingerprint(after),
                    "affected_paths": names,
                    "removed_paths": [n for n in names if before[n] is not None and after[n] is None]}

    def _prepare(self, patch_path, target, *, checked=None):
        from patch_gitlinks import source_patch

        target = self._target(target)
        try:
            patch_data = read_regular_file_nofollow(Path(patch_path).expanduser(),
                                                    max_size=32 * 1024 * 1024)
        except (OSError, ValueError, PlatformServiceError) as exc:
            raise ServiceError("integrity", f"Patch input is not a safe regular file: {exc}") from exc
        try:
            links, index_hash = self._gitlinks(target)
            normalized, excluded = source_patch(patch_data, gitlinks=links)
        except ValueError as exc:
            raise ServiceError("integrity", f"Patch content is invalid: {exc}") from exc
        head = self.sources.head(target)
        status = self.sources.status(target)
        self._complete(status)
        status_hash = hashlib.sha256(status).hexdigest()
        check = self.runner.run(("git", "-c", "core.fsmonitor=false", "-C", str(target),
                                 "apply", "--check", "--binary", "-"),
                                env=self._git_environment(), timeout=120, input_bytes=normalized)
        if check.returncode:
            detail = check.stderr.decode("utf-8", "replace")[-4096:].strip()
            raise PatchApplicationError("conflict", "apply_conflict", detail)
        try:
            names = self._paths(target, normalized)
            if checked is None:
                trial = self._trial(target, normalized, names)
            else:
                # The result of this call's own private trial can be reused only
                # for identical input. Re-read all paths and compare the entire
                # plan under the lock. Never accept a plan supplied by the UI.
                before = self._fingerprint(self._snapshot(target, names))
                if before != checked["input_sha256"] or names != checked["affected_paths"]:
                    raise PatchApplicationError("conflict", "apply_stale")
                trial = {"input_sha256": before, "affected_paths": names,
                         "result_sha256": checked["result_sha256"],
                         "removed_paths": checked["removed_paths"]}
        except (OSError, PlatformServiceError, ValueError) as exc:
            raise PatchApplicationError("integrity", "apply_snapshot") from exc
        plan = {"operation": "patch.apply", "target": str(target), "head": head,
                **trial, "index_sha256": index_hash,
                "status_sha256": status_hash,
                "patch_sha256": hashlib.sha256(patch_data).hexdigest(),
                "filtered_gitlinks": excluded}
        token = hashlib.sha256(json.dumps(plan, sort_keys=True, separators=(",", ":"))
                               .encode("utf-8")).hexdigest()
        return plan, token, normalized

    def preview(self, patch_path, target):
        plan, token, _ = self._prepare(patch_path, target)
        return {**plan, "confirmation_token": token}

    def apply(self, patch_path, target, confirmation_token):
        plan, token, payload = self._prepare(patch_path, target)
        if not isinstance(confirmation_token, str) or not __import__("hmac").compare_digest(token, confirmation_token):
            raise PatchApplicationError("conflict", "apply_stale")
        safe_runtime = self.paths.ensure_runtime_dir() if self.paths else self.runtime_dir
        try:
            if self.paths is None and not safe_runtime.exists():
                safe_runtime.mkdir(parents=True, mode=0o700)
            runtime_info = safe_runtime.lstat()
            if stat.S_ISLNK(runtime_info.st_mode) or not stat.S_ISDIR(runtime_info.st_mode):
                raise ServiceError("integrity", "Unsafe runtime lock directory.")
            if hasattr(os, "getuid") and runtime_info.st_uid != os.getuid():
                raise ServiceError("integrity", "Runtime lock directory has a different owner.")
            if hasattr(os, "chmod") and os.name != "nt" and stat.S_IMODE(runtime_info.st_mode) != 0o700:
                os.chmod(safe_runtime, 0o700)
            lock_name = "patch-apply-" + hashlib.sha256(plan["target"].encode()).hexdigest() + ".lock"
            with FileLock(safe_runtime / lock_name, timeout=0):
                plan_now, token_now, normalized = self._prepare(patch_path, target, checked=plan)
                if (normalized != payload or plan_now != plan
                        or not __import__("hmac").compare_digest(token_now, confirmation_token)):
                    raise PatchApplicationError("conflict", "apply_stale")
                folder = Path(plan["target"])
                names = plan["affected_paths"]
                if (self.sources.head(folder) != plan["head"]
                        or self._gitlinks(folder)[1] != plan["index_sha256"]
                        or self._fingerprint(self._snapshot(folder, names)) != plan["input_sha256"]):
                    raise PatchApplicationError("conflict", "apply_stale")
                result = self.runner.run(("git", "-c", "core.fsmonitor=false", "-C", plan["target"],
                                          "apply", "--binary", "-"),
                                         env=self._git_environment(), timeout=180,
                                         input_bytes=normalized)
                if result.returncode:
                    detail = result.stderr.decode("utf-8", "replace")[-4096:].strip()
                    raise PatchApplicationError("conflict", "apply_conflict", detail)
                # Git has written the working tree. Verify the inverse without applying
                # it. Never overwrite concurrent edits to perform an automatic rollback.
                try:
                    inverse = self.runner.run(
                        ("git", "-c", "core.fsmonitor=false", "-C", plan["target"],
                         "apply", "--reverse", "--check", "--binary", "-"),
                        env=self._git_environment(), timeout=120, input_bytes=normalized)
                    if inverse.returncode:
                        raise PatchApplicationError("integrity", "apply_unverified",
                                                    inverse.stderr.decode("utf-8", "replace")[-4096:].strip())
                    if self.sources.head(plan["target"]) != plan["head"]:
                        raise PatchApplicationError("integrity", "apply_unverified", "Git HEAD changed.")
                    actual = self._fingerprint(self._snapshot(folder, names))
                    if actual != plan["result_sha256"] or self._gitlinks(folder)[1] != plan["index_sha256"]:
                        raise PatchApplicationError("integrity", "apply_unverified")
                except (ServiceError, OSError, TimeoutError, PlatformServiceError, ValueError) as exc:
                    if isinstance(exc, PatchApplicationError) and exc.reason == "apply_unverified":
                        raise
                    raise PatchApplicationError("integrity", "apply_unverified") from exc
                return {"status": "ok", "operation": plan["operation"],
                        "target": plan["target"], "head": plan["head"],
                        "patch_sha256": plan["patch_sha256"], "result_sha256": actual,
                        "filtered_gitlinks": plan["filtered_gitlinks"]}
        except ServiceError:
            raise
        except (OSError, TimeoutError, PlatformServiceError) as exc:
            raise ServiceError("system", f"Patch application failed safely: {exc}") from exc


class PatchInspectionService:
    """Read-only bounded patch inspection shared by CLI and GUI adapters."""
    def inspect(self, path, *, max_size=32 * 1024 * 1024):
        path = Path(path).expanduser()
        try:
            payload = read_regular_file_nofollow(path, max_size=max_size)
        except (OSError, PlatformServiceError) as exc:
            raise ServiceError("integrity", f"{path}: {exc}") from exc
        return {"path": str(path), "bytes": len(payload),
                "sha256": hashlib.sha256(payload).hexdigest(),
                "diff_headers": sum(line.startswith((b"--- ", b"+++ ")) for line in payload.splitlines()),
                "is_git_patch": b"diff --git " in payload}


class BackupCatalogService:
    """List regular backup files without following symlinks or reading their contents."""
    def list_regular_files(self, directory):
        path = Path(directory).expanduser()
        try:
            root_info = path.lstat()
        except FileNotFoundError:
            return {"path": str(path), "entries": []}
        if stat.S_ISLNK(root_info.st_mode) or not stat.S_ISDIR(root_info.st_mode):
            raise ServiceError("integrity", f"Unsafe backup directory: {path}")
        entries = []
        for item in sorted(path.iterdir(), key=lambda value: value.name.casefold()):
            try:
                info = item.lstat()
            except OSError:
                continue
            if stat.S_ISREG(info.st_mode):
                entries.append({"name": item.name, "bytes": info.st_size})
        return {"path": str(path), "entries": entries}


def _unsafe_project_link(info):
    # Windows directory junctions can otherwise escape the selected project.
    return stat.S_ISLNK(info.st_mode) or bool(
        getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    )


def _project_temp(directory, prefix, suffix):
    """Exclusive new file. Windows inherits the checked directory's ACL."""
    info = directory.lstat()
    if _unsafe_project_link(info) or not stat.S_ISDIR(info.st_mode):
        raise ServiceError("integrity", "Unsafe staging directory.")
    fd, name = tempfile.mkstemp(prefix=prefix, suffix=suffix, dir=directory)
    path = Path(name)
    try:
        if os.name == "posix":
            os.fchmod(fd, 0o600)
        created = os.fstat(fd)
        if (not stat.S_ISREG(created.st_mode) or created.st_nlink != 1
                or not os.path.samestat(created, path.lstat())):
            raise ServiceError("integrity", "Staging file changed during creation.")
        return path, os.fdopen(fd, "w+b")
    except BaseException:
        try:
            os.close(fd)
        finally:
            path.unlink(missing_ok=True)
        raise


class ProjectBackupService:
    """Shared, Qt-free GUI/CLI project backup creation and integrity verifier."""
    EXCLUDED_DIRS = {"cam-verwaltung", "receiver-praxis", "speedy_oscam_build", "speedy_bootstrap", "portable", "backup", ".git",
                     "oscam-emu-git", "streamboard-git", "__pycache__", ".venv", "venv"}
    MAX_ARCHIVE_BYTES = 4 * 1024 * 1024 * 1024
    MAX_ENTRIES = 100_000
    MAX_UNCOMPRESSED_BYTES = 4 * 1024 * 1024 * 1024

    @staticmethod
    def _inside(path, parent):
        try:
            return os.path.commonpath((os.path.normcase(str(path)),
                                       os.path.normcase(str(parent)))) == os.path.normcase(str(parent))
        except (ValueError, OSError):
            return False

    def _paths(self, project_dir):
        project = Path(project_dir).expanduser().absolute()
        try:
            info = project.lstat()
        except OSError as exc:
            raise ServiceError("prerequisite", "Project directory is unavailable.") from exc
        if _unsafe_project_link(info) or not stat.S_ISDIR(info.st_mode):
            raise ServiceError("integrity", "Project root must be a real directory.")
        project = project.resolve(strict=True)
        from paths import project_backup_dir, checked_patch_path
        profile = AppPaths.discover(project)
        custom = []
        # Respect both layouts. Never treat a missing legacy config as permission
        # to include private folders from a newer profile.
        for config_path in (project / "config.json", profile.config_file):
            try:
                checked_patch_path(config_path)
                payload = read_regular_file_nofollow(config_path, max_size=4 * 1024 * 1024)
                config = json.loads(payload.decode("utf-8-sig"))
            except FileNotFoundError:
                continue
            except (OSError, ValueError, PlatformServiceError) as exc:
                raise ServiceError("integrity", f"Invalid backup configuration: {config_path}") from exc
            if not isinstance(config, dict):
                raise ServiceError("integrity", f"Invalid backup configuration: {config_path}")
            roots = []
            for key, default in default_build_paths().items():
                value = config.get(key, default)
                if not isinstance(value, str) or not value.strip():
                    raise ServiceError("integrity", f"{config_path}: {key}")
                resolved = (project / Path(value.strip()).expanduser()).resolve()
                if self._inside(project, resolved) or any(
                        self._inside(other, resolved) or self._inside(resolved, other) for other in roots):
                    raise ServiceError("integrity", f"Invalid protected path: {resolved}")
                roots.append(resolved)
            for key in ("s3_patch_path", "s3_speedy_patch_path", "ncam_patch_path",
                        "s4_patch_path", "old_patch_dir", "work_dir"):
                value = config.get(key)
                if isinstance(value, str) and value.strip():
                    resolved = (project / Path(os.path.expandvars(value)).expanduser()).resolve()
                    if self._inside(project, resolved):
                        raise ServiceError("integrity", f"Invalid protected path: {resolved}")
                    roots.append(resolved)
            custom.extend(roots)
        custom.extend((profile.config_dir, profile.data_dir, profile.cache_dir))
        backup_dir = project_backup_dir(project)
        backup_file = backup_dir / "backup_git.zip"
        return project, tuple(custom), backup_dir, backup_file

    def _inventory(self, project, custom, backup_file):
        entries = []
        total_bytes = 0
        for root, dirs, files in os.walk(project, topdown=True, followlinks=False):
            root_path = Path(root)
            keep = []
            for name in sorted(dirs):
                path = root_path / name
                folded = name.casefold().rstrip(" .")
                if (folded in self.EXCLUDED_DIRS or folded.startswith(".speedy-provision-")
                        or "s3" in folded or "s4" in folded or _unsafe_project_link(path.lstat())
                        or any(path == item or self._inside(path, item) for item in custom)):
                    continue
                mode = path.lstat().st_mode
                if not stat.S_ISDIR(mode):
                    continue
                keep.append(name)
                rel = path.relative_to(project).as_posix() + "/"
                entries.append({"name": rel, "kind": "dir", "mode": stat.S_IMODE(mode)})
            dirs[:] = keep
            for name in sorted(files):
                path = root_path / name
                if name.casefold().rstrip(" .") in {"config.json", "settings.json", "github_config.json",
                                                        "github_upload_config.json", "github_upload_config_old.json",
                                                        "config_old.json"}:
                    continue
                if path == backup_file or _unsafe_project_link(path.lstat()) or any(self._inside(path, item) for item in custom):
                    continue
                try:
                    # Hash and archive the same bytes, including CRLF and Ctrl-Z on Windows.
                    flags = os.O_RDONLY | getattr(os, "O_CLOEXEC", 0) | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_BINARY", 0)
                    fd = os.open(path, flags)
                    try:
                        before = os.fstat(fd)
                        if not stat.S_ISREG(before.st_mode):
                            continue
                        digest = hashlib.sha256()
                        while True:
                            block = os.read(fd, 1024 * 1024)
                            if not block:
                                break
                            digest.update(block)
                        after = os.fstat(fd)
                    finally:
                        os.close(fd)
                except FileNotFoundError:
                    raise ServiceError("conflict", f"Project changed during backup preview: {path.name}")
                except OSError as exc:
                    raise ServiceError("integrity", f"Unsafe backup source: {path.name}") from exc
                if (before.st_size, before.st_mtime_ns, before.st_ino) != (after.st_size, after.st_mtime_ns, after.st_ino):
                    raise ServiceError("conflict", f"Project file changed while hashing: {path.name}")
                rel = path.relative_to(project).as_posix()
                entries.append({"name": rel, "kind": "file", "mode": stat.S_IMODE(before.st_mode),
                                "size": before.st_size, "sha256": digest.hexdigest(),
                                "mtime_ns": before.st_mtime_ns, "inode": before.st_ino})
                total_bytes += before.st_size
                if len(entries) > self.MAX_ENTRIES or total_bytes > self.MAX_UNCOMPRESSED_BYTES:
                    raise ServiceError("integrity", "Project backup exceeds configured safety limits.")
        entries.sort(key=lambda item: item["name"].casefold())
        return entries, total_bytes

    def preview(self, project_dir):
        project, custom, backup_dir, backup_file = self._paths(project_dir)
        entries, total = self._inventory(project, custom, backup_file)
        inventory_hash = hashlib.sha256(json.dumps(entries, sort_keys=True, separators=(",", ":"))
                                        .encode("utf-8")).hexdigest()
        files_count = sum(entry["kind"] == "file" for entry in entries)
        directories_count = len(entries) - files_count
        plan = {"operation": "backup.create", "project": str(project),
                "destination": str(backup_file), "inventory_sha256": inventory_hash,
                "entries": len(entries), "files": files_count,
                "directories": directories_count, "bytes": total}
        token = hashlib.sha256(json.dumps(plan, sort_keys=True, separators=(",", ":"))
                               .encode("utf-8")).hexdigest()
        return {**plan, "confirmation_token": token}

    def _verify_archive(self, archive_path):
        path = Path(archive_path).expanduser()
        try:
            fd = os.open(path, os.O_RDONLY | getattr(os, "O_CLOEXEC", 0) | getattr(os, "O_NOFOLLOW", 0))
            stream = os.fdopen(fd, "rb")
        except OSError as exc:
            raise ServiceError("integrity", "Backup must be a readable regular file without a symlink.") from exc
        with stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_size > self.MAX_ARCHIVE_BYTES:
                raise ServiceError("integrity", "Backup archive is not a regular file or exceeds the size limit.")
            digest = hashlib.sha256()
            stream.seek(0)
            while True:
                block = stream.read(1024 * 1024)
                if not block:
                    break
                digest.update(block)
            stream.seek(0)
            try:
                with zipfile.ZipFile(stream, "r") as archive:
                    members = archive.infolist()
                    if not members or len(members) > self.MAX_ENTRIES:
                        raise ServiceError("integrity", "Backup archive has an invalid entry count.")
                    expanded = 0
                    seen = set()
                    for member in members:
                        name = member.filename
                        pure = PurePosixPath(name)
                        mode = (member.external_attr >> 16) & 0xFFFF
                        kind = stat.S_IFMT(mode)
                        normalized = name.rstrip("/").casefold()
                        parts = pure.parts
                        if (not name or "\x00" in name or name.startswith(("/", "\\")) or "\\" in name
                                or ".." in parts or pure.is_absolute()
                                or any(":" in part or part.endswith((" ", ".")) for part in parts)
                                or any(re.fullmatch(
                                    r"(?i)(?:CON|PRN|AUX|NUL|COM[1-9¹²³]|LPT[1-9¹²³])(?:\\..*)?", part
                                ) for part in parts)
                                or member.create_system != 3
                                or (kind not in (stat.S_IFREG, stat.S_IFDIR))
                                or (kind == stat.S_IFDIR) != member.is_dir()
                                or normalized in seen):
                            raise ServiceError("integrity", "Backup contains an unsafe archive path or file type.")
                        seen.add(normalized)
                        expanded += member.file_size
                        if member.file_size > self.MAX_UNCOMPRESSED_BYTES or expanded > self.MAX_UNCOMPRESSED_BYTES:
                            raise ServiceError("integrity", "Backup expands beyond the safety limit.")
                    bad = archive.testzip()
                    if bad is not None:
                        raise ServiceError("integrity", f"Backup CRC check failed: {bad}")
            except (zipfile.BadZipFile, OSError, RuntimeError) as exc:
                raise ServiceError("integrity", f"Backup archive is corrupt: {exc}") from exc
        return {"path": str(path.absolute()), "sha256": digest.hexdigest(),
                "entries": len(members), "uncompressed_bytes": expanded, "status": "ok"}

    def verify(self, archive_path):
        return self._verify_archive(archive_path)

    def create(self, project_dir, confirmation_token):
        preview = self.preview(project_dir)
        if not ConfigurationService.token_matches(preview, confirmation_token):
            raise ServiceError("conflict", "Project changed after backup preview; preview again.")
        project, custom, backup_dir, backup_file = self._paths(project_dir)
        backup_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
        dir_info = backup_dir.lstat()
        if _unsafe_project_link(dir_info) or not stat.S_ISDIR(dir_info.st_mode):
            raise ServiceError("integrity", "Backup directory must be a real directory.")
        if hasattr(os, "getuid") and dir_info.st_uid != os.getuid():
            raise ServiceError("integrity", "Backup directory is owned by a different user.")
        if os.name != "nt" and stat.S_IMODE(dir_info.st_mode) != 0o700:
            os.chmod(backup_dir, 0o700)
        with FileLock(backup_dir / ".backup_git.lock", timeout=0):
            current = self.preview(project)
            if current["confirmation_token"] != confirmation_token:
                raise ServiceError("conflict", "Project changed after backup preview; preview again.")
            entries, _ = self._inventory(project, custom, backup_file)
            temporary, stream = _project_temp(backup_dir, "backup_git.", ".tmp.zip")
            try:
                with stream, zipfile.ZipFile(stream, "w", compression=zipfile.ZIP_DEFLATED) as archive:
                    for entry in entries:
                        name = entry["name"]
                        mode = entry["mode"]
                        info = zipfile.ZipInfo(name)
                        info.create_system = 3
                        file_type = stat.S_IFDIR if entry["kind"] == "dir" else stat.S_IFREG
                        info.external_attr = ((file_type | mode) & 0xFFFF) << 16
                        if entry["kind"] == "dir":
                            info.external_attr |= 0x10
                            archive.writestr(info, b"")
                            continue
                        source = project / name
                        flags = os.O_RDONLY | getattr(os, "O_CLOEXEC", 0) | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_BINARY", 0)
                        source_fd = os.open(source, flags)
                        try:
                            before = os.fstat(source_fd)
                            if not stat.S_ISREG(before.st_mode):
                                raise ServiceError("integrity", "Backup source changed type during archive creation.")
                            digest = hashlib.sha256()
                            with os.fdopen(os.dup(source_fd), "rb") as src, archive.open(info, "w") as dst:
                                while True:
                                    block = src.read(1024 * 1024)
                                    if not block:
                                        break
                                    digest.update(block)
                                    dst.write(block)
                            after = os.fstat(source_fd)
                        finally:
                            os.close(source_fd)
                        if (digest.hexdigest() != entry["sha256"] or before.st_size != entry["size"]
                                or (before.st_mtime_ns, before.st_ino) != (after.st_mtime_ns, after.st_ino)):
                            raise ServiceError("conflict", f"Backup source changed while archiving: {name}")
                verified = self._verify_archive(temporary)
                try:
                    target_info = backup_file.lstat()
                except FileNotFoundError:
                    target_info = None
                if target_info is not None and (_unsafe_project_link(target_info)
                                                or not stat.S_ISREG(target_info.st_mode)):
                    raise ServiceError("integrity", "Refusing to replace non-regular backup target.")
                if target_info is not None and hasattr(os, "getuid") and target_info.st_uid != os.getuid():
                    raise ServiceError("integrity", "Refusing to replace backup owned by another user.")
                os.replace(temporary, backup_file)
                return {"status": "ok", "operation": "backup.create", "path": str(backup_file),
                        "sha256": verified["sha256"], "entries": verified["entries"],
                        "files": current["files"], "directories": current["directories"],
                        "uncompressed_bytes": verified["uncompressed_bytes"]}
            finally:
                temporary.unlink(missing_ok=True)


class ProjectRestoreService:
    """Shared, Qt-free selective restore with preimage archive and crash journal."""
    MAX_ARCHIVE_BYTES = 4 * 1024 * 1024 * 1024
    MAX_EXPANDED_BYTES = 4 * 1024 * 1024 * 1024
    MAX_MEMBER_BYTES = 512 * 1024 * 1024
    MAX_ENTRIES = 100_000
    JOURNAL_NAME = ".restore-transaction.json"
    LOCK_NAME = ".restore-transaction.lock"
    PROTECTED_DIRS = {
        "cam-verwaltung", "receiver-praxis",
        "speedy_oscam_build", "speedy_bootstrap", "portable", "backup", ".git",
        "oscam-emu-git", "streamboard-git", "__pycache__", ".venv", "venv",
    }
    PROTECTED_FILES = {
        "noto_color_emoji.zip", "oscam_emu_toolkit2.png", "oscam-patch-generator.png",
        "speedy_oscam_managert.png", "final-oscam-emu-patch-maker.png", "final-englisch.png",
        "speedy_banner.png", "readme.md", "version.txt", "config.json", "settings.json",
        "github_config.json", "github_upload_config.json", "github_upload_config_old.json",
        "config_old.json", "install_counter.txt", "oscam_rev.txt",
    }

    @staticmethod
    def _canonical(value):
        return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")

    @staticmethod
    def _hash_stream(stream, limit):
        digest = hashlib.sha256()
        size = 0
        while True:
            block = stream.read(1024 * 1024)
            if not block:
                break
            size += len(block)
            if size > limit:
                raise ServiceError("integrity", "Restore file exceeds the configured size limit.")
            digest.update(block)
        return size, digest.hexdigest()

    def _project_paths(self, project_dir):
        project, custom, backup_dir, _ = ProjectBackupService()._paths(project_dir)
        return project, custom, backup_dir

    @staticmethod
    def _check_backup_dir(backup_dir):
        try:
            info = backup_dir.lstat()
        except FileNotFoundError:
            return
        if _unsafe_project_link(info) or not stat.S_ISDIR(info.st_mode):
            raise ServiceError("integrity", "Restore transaction directory is unsafe.")
        if hasattr(os, "getuid") and info.st_uid != os.getuid():
            raise ServiceError("integrity", "Restore transaction directory has a different owner.")

    def _journal_path(self, backup_dir):
        return backup_dir / self.JOURNAL_NAME

    def _archive_records(self, archive_path, *, allow_empty=False):
        path = Path(archive_path).expanduser().absolute()
        try:
            fd = os.open(path, os.O_RDONLY | getattr(os, "O_CLOEXEC", 0) | getattr(os, "O_NOFOLLOW", 0))
            stream = os.fdopen(fd, "rb")
        except OSError as exc:
            raise ServiceError("integrity", "Restore archive must be a readable regular file without a symlink.") from exc
        with stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_size > self.MAX_ARCHIVE_BYTES:
                raise ServiceError("integrity", "Restore archive is not regular or exceeds the size limit.")
            archive_hash = hashlib.sha256()
            while True:
                chunk = stream.read(1024 * 1024)
                if not chunk:
                    break
                archive_hash.update(chunk)
            stream.seek(0)
            try:
                with zipfile.ZipFile(stream, "r") as archive:
                    members = archive.infolist()
                    if (not members and not allow_empty) or len(members) > self.MAX_ENTRIES:
                        raise ServiceError("integrity", "Restore archive has an invalid entry count.")
                    records = {}
                    expanded = 0
                    for member in members:
                        name = member.filename
                        rel = PurePosixPath(name)
                        raw_parts = name.rstrip("/").split("/")
                        mode = (member.external_attr >> 16) & 0xFFFF
                        kind = stat.S_IFMT(mode)
                        parts = rel.parts
                        normalized = name.rstrip("/").casefold()
                        if (not name or "\x00" in name or name.startswith(("/", "\\"))
                                or "\\" in name or rel.is_absolute() or ".." in parts
                                or any(part in ("", ".") for part in raw_parts)
                                or any(":" in part or part.endswith((" ", ".")) for part in parts)
                                or any(re.fullmatch(r"(?i)(?:CON|PRN|AUX|NUL|COM[1-9¹²³]|LPT[1-9¹²³])(?:\\..*)?", part)
                                       for part in parts)
                                or (kind not in (0, stat.S_IFREG, stat.S_IFDIR))
                                or (kind != 0 and ((kind == stat.S_IFDIR) != member.is_dir()))
                                or normalized in records):
                            raise ServiceError("integrity", "Restore archive contains an unsafe or duplicate path/type.")
                        if not member.is_dir() and member.file_size > self.MAX_MEMBER_BYTES:
                            raise ServiceError("integrity", "Restore archive contains an oversized file.")
                        expanded += member.file_size
                        if expanded > self.MAX_EXPANDED_BYTES:
                            raise ServiceError("integrity", "Restore archive exceeds the expanded-size limit.")
                        records[normalized] = member
                    # Reject file/directory prefix collisions before any destination is touched.
                    kinds = {key: member.is_dir() for key, member in records.items()}
                    for key in kinds:
                        parts = key.split("/")
                        if any(kinds.get("/".join(parts[:index])) is False for index in range(1, len(parts))):
                            raise ServiceError("integrity", "Restore archive has conflicting file and directory paths.")
                    bad = archive.testzip()
                    if bad is not None:
                        raise ServiceError("integrity", f"Restore archive CRC validation failed: {bad}")
            except (zipfile.BadZipFile, OSError, RuntimeError) as exc:
                raise ServiceError("integrity", f"Restore archive is corrupt: {exc}") from exc
        return path, archive_hash.hexdigest(), records

    def _destination(self, project, custom, name):
        rel = PurePosixPath(str(name))
        parts = rel.parts
        if (not parts or rel.is_absolute() or ".." in parts or "\\" in str(name)
                or "\x00" in str(name) or ":" in parts[0]):
            raise ServiceError("integrity", "Restore selection contains an unsafe path.")
        folded = [part.casefold().rstrip(" .") for part in parts]
        if any(part in {"speedy_oscam_build", "speedy_bootstrap"}
               or part.startswith(".speedy-provision-") for part in folded):
            raise ServiceError("integrity", "Restore selection targets protected SpeedyNitro data.")
        if any(part in self.PROTECTED_DIRS or "s3" in part or "s4" in part for part in folded[:-1]):
            raise ServiceError("integrity", "Restore selection targets a protected directory.")
        if folded[-1] in self.PROTECTED_FILES or PurePosixPath(parts[-1]).suffix.casefold() == ".ini":
            raise ServiceError("integrity", "Restore selection targets a protected file.")
        destination = project.joinpath(*parts)
        if any(destination == item or item in destination.parents for item in custom):
            raise ServiceError("integrity", "Restore selection targets a configured protected path.")
        try:
            destination.absolute().relative_to(project)
            destination.resolve(strict=False).relative_to(project)
        except (ValueError, OSError, RuntimeError) as exc:
            raise ServiceError("integrity", "Restore destination escapes the project.") from exc
        cursor = project
        for component in parts[:-1]:
            cursor = cursor / component
            try:
                info = cursor.lstat()
            except FileNotFoundError:
                continue
            if _unsafe_project_link(info) or not stat.S_ISDIR(info.st_mode):
                raise ServiceError("integrity", "Restore destination has a symlink or non-directory parent.")
        try:
            info = destination.lstat()
        except FileNotFoundError:
            return destination, {"exists": False, "sha256": None, "mode": None}
        if _unsafe_project_link(info) or not stat.S_ISREG(info.st_mode):
            raise ServiceError("integrity", "Restore destination is not a regular file.")
        if hasattr(os, "getuid") and info.st_uid != os.getuid():
            raise ServiceError("integrity", "Refusing to overwrite a file owned by another user.")
        flags = os.O_RDONLY | getattr(os, "O_CLOEXEC", 0) | getattr(os, "O_NOFOLLOW", 0)
        fd = os.open(destination, flags)
        try:
            before = os.fstat(fd)
            with os.fdopen(os.dup(fd), "rb") as target_stream:
                size, digest = self._hash_stream(target_stream, self.MAX_MEMBER_BYTES)
            after = os.fstat(fd)
        finally:
            os.close(fd)
        if (before.st_ino, before.st_size, before.st_mtime_ns) != (after.st_ino, after.st_size, after.st_mtime_ns):
            raise ServiceError("conflict", "Restore destination changed while being inspected.")
        return destination, {"exists": True, "sha256": digest, "mode": stat.S_IMODE(before.st_mode), "size": size}

    def _read_journal(self, project, backup_dir):
        self._check_backup_dir(backup_dir)
        path = self._journal_path(backup_dir)
        try:
            data = read_regular_file_nofollow(path, max_size=2 * 1024 * 1024)
        except FileNotFoundError:
            return None
        except (OSError, ValueError) as exc:
            raise ServiceError("integrity", "Restore recovery journal is unsafe or unreadable.") from exc
        if os.name != "nt" and stat.S_IMODE(backup_dir.lstat().st_mode) != 0o700:
            raise ServiceError("integrity", "Restore transaction directory permissions are not private.")
        journal_info = path.lstat()
        if (not stat.S_ISREG(journal_info.st_mode)
                or (hasattr(os, "getuid") and journal_info.st_uid != os.getuid())
                or (os.name != "nt" and stat.S_IMODE(journal_info.st_mode) != 0o600)):
            raise ServiceError("integrity", "Restore recovery journal owner or permissions are unsafe.")
        try:
            envelope = json.loads(data.decode("utf-8"))
            payload = envelope["payload"]
            digest = hashlib.sha256(self._canonical(payload)).hexdigest()
            if (not isinstance(payload, dict) or envelope.get("sha256") != digest
                    or payload.get("schema") != 1 or payload.get("project") != str(project)
                    or not isinstance(payload.get("entries"), list)
                    or len(payload["entries"]) > self.MAX_ENTRIES):
                raise ValueError("invalid journal binding")
            safety = Path(payload["safety_archive"])
            safety.relative_to(backup_dir)
            if safety.is_symlink() or not safety.is_file():
                raise ValueError("missing safety archive")
            safety_info = safety.lstat()
            if (not stat.S_ISREG(safety_info.st_mode)
                    or (hasattr(os, "getuid") and safety_info.st_uid != os.getuid())
                    or (os.name != "nt" and stat.S_IMODE(safety_info.st_mode) != 0o600)):
                raise ValueError("unsafe safety archive permissions")
            if not isinstance(payload.get("safety_sha256"), str):
                raise ValueError("missing safety archive digest")
            _, safety_sha256, _ = self._archive_records(safety, allow_empty=True)
            if safety_sha256 != payload["safety_sha256"]:
                raise ValueError("safety archive digest mismatch")
            for entry in payload["entries"]:
                if (not isinstance(entry, dict) or not isinstance(entry.get("name"), str)
                        or not isinstance(entry.get("new_sha256"), str)
                        or (entry.get("existed") and not isinstance(entry.get("old_sha256"), str))):
                    raise ValueError("invalid journal entry")
            protected = payload.get("protected_paths")
            if not isinstance(protected, list) or len(protected) != 3:
                raise ValueError("invalid protected-path binding")
            for item in protected:
                Path(item).relative_to(project)
            return payload, hashlib.sha256(data).hexdigest()
        except (KeyError, TypeError, ValueError, OSError) as exc:
            raise ServiceError("integrity", "Restore recovery journal failed its integrity checks.") from exc

    def _write_journal(self, project, backup_dir, payload):
        envelope = {"payload": payload, "sha256": hashlib.sha256(self._canonical(payload)).hexdigest()}
        atomic_write_bytes(self._journal_path(backup_dir), self._canonical(envelope), mode=0o600)

    def preview(self, project_dir, archive_path, selected_names):
        project, custom, backup_dir = self._project_paths(project_dir)
        if self._read_journal(project, backup_dir) is not None:
            raise ServiceError("recovery_required", "A previous restore needs recovery before another restore.")
        archive, archive_sha256, records = self._archive_records(archive_path)
        names = [str(name) for name in selected_names]
        if not names or len(names) != len(set(names)):
            raise ServiceError("configuration", "Select one or more distinct files to restore.")
        items = []
        for name in names:
            member = records.get(name.rstrip("/").casefold())
            if member is None or member.is_dir():
                raise ServiceError("integrity", "Restore selection is missing or is not a file.")
            if name != member.filename:
                raise ServiceError("integrity", "Restore path must match the archive entry exactly.")
            destination, current = self._destination(project, custom, name)
            with zipfile.ZipFile(archive, "r") as source, source.open(member, "r") as reader:
                size, source_sha = self._hash_stream(reader, self.MAX_MEMBER_BYTES)
            items.append({"name": member.filename, "size": size, "source_sha256": source_sha,
                          "target": "/".join(PurePosixPath(name).parts),
                          "existed": current["exists"], "old_sha256": current["sha256"],
                          "old_mode": current["mode"]})
        items.sort(key=lambda item: item["name"].casefold())
        plan = {"operation": "backup.restore", "project": str(project),
                "archive": str(archive), "archive_sha256": archive_sha256,
                "entries": items, "files": len(items),
                "overwrite": sum(item["existed"] for item in items)}
        token = hashlib.sha256(self._canonical(plan)).hexdigest()
        return {**plan, "confirmation_token": token}

    def _make_safety_archive(self, project, backup_dir, entries):
        backup_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
        info = backup_dir.lstat()
        if _unsafe_project_link(info) or not stat.S_ISDIR(info.st_mode):
            raise ServiceError("integrity", "Restore safety directory must be a real directory.")
        if hasattr(os, "getuid") and info.st_uid != os.getuid():
            raise ServiceError("integrity", "Restore safety directory has a different owner.")
        if os.name != "nt" and stat.S_IMODE(info.st_mode) != 0o700:
            os.chmod(backup_dir, 0o700)
        transaction_id = uuid.uuid4().hex
        safety_path = backup_dir / f"restore_safety_{transaction_id}.zip"
        temporary, stream = _project_temp(backup_dir, ".restore-safety-", ".tmp")
        try:
            with stream, zipfile.ZipFile(stream, "w", zipfile.ZIP_DEFLATED, compresslevel=1) as archive:
                for entry in entries:
                    if not entry["existed"]:
                        continue
                    source = project.joinpath(*PurePosixPath(entry["target"]).parts)
                    flags = os.O_RDONLY | getattr(os, "O_CLOEXEC", 0) | getattr(os, "O_NOFOLLOW", 0)
                    src_fd = os.open(source, flags)
                    try:
                        before = os.fstat(src_fd)
                        if not stat.S_ISREG(before.st_mode):
                            raise ServiceError("integrity", "Restore preimage changed type before backup.")
                        zip_info = zipfile.ZipInfo(entry["target"])
                        zip_info.create_system = 3
                        zip_info.external_attr = (stat.S_IFREG | stat.S_IMODE(before.st_mode)) << 16
                        digest = hashlib.sha256()
                        with os.fdopen(os.dup(src_fd), "rb") as src, archive.open(zip_info, "w") as dst:
                            while True:
                                block = src.read(1024 * 1024)
                                if not block:
                                    break
                                digest.update(block)
                                dst.write(block)
                        after = os.fstat(src_fd)
                    finally:
                        os.close(src_fd)
                    if (digest.hexdigest() != entry["old_sha256"] or before.st_ino != after.st_ino
                            or before.st_size != after.st_size or before.st_mtime_ns != after.st_mtime_ns):
                        raise ServiceError("conflict", "Restore target changed while saving its preimage.")
            with zipfile.ZipFile(temporary, "r") as archive:
                if archive.testzip() is not None:
                    raise ServiceError("integrity", "Restore safety archive failed CRC verification.")
            os.link(temporary, safety_path, follow_symlinks=False)
            return transaction_id, safety_path
        finally:
            temporary.unlink(missing_ok=True)

    def _ensure_parent(self, project, relative):
        created = []
        cursor = project
        for part in PurePosixPath(relative).parts[:-1]:
            cursor = cursor / part
            try:
                info = cursor.lstat()
            except FileNotFoundError:
                cursor.mkdir(mode=0o755)
                created.append(cursor)
                info = cursor.lstat()
            if _unsafe_project_link(info) or not stat.S_ISDIR(info.st_mode):
                raise ServiceError("integrity", "Restore parent became a symlink or non-directory.")
        return cursor, created

    def _write_stream_atomic(self, project, custom, relative, reader, expected_sha, expected_exists, expected_old_sha):
        destination = project.joinpath(*PurePosixPath(relative).parts)
        parent, created = self._ensure_parent(project, relative)
        # Recheck the resolved path and each parent immediately before staging.
        destination, current = self._destination(project, custom, relative)
        if current["exists"] != expected_exists or current["sha256"] != expected_old_sha:
            raise ServiceError("conflict", "Restore destination changed after confirmation.")
        digest = hashlib.sha256()
        total = 0
        temporary = None
        try:
            temporary, output = _project_temp(parent, ".restore-", ".tmp")
            with output:
                while True:
                    block = reader.read(1024 * 1024)
                    if not block:
                        break
                    total += len(block)
                    if total > self.MAX_MEMBER_BYTES:
                        raise ServiceError("integrity", "Restore file exceeds the configured size limit.")
                    digest.update(block)
                    output.write(block)
                output.flush()
                os.fsync(output.fileno())
            if digest.hexdigest() != expected_sha:
                raise ServiceError("integrity", "Restore member hash changed while staging.")
            destination, current = self._destination(project, custom, relative)
            if current["exists"] != expected_exists or current["sha256"] != expected_old_sha:
                raise ServiceError("conflict", "Restore destination changed before atomic exchange.")
            os.replace(temporary, destination)
            if os.name != "nt":
                dir_fd = os.open(parent, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | getattr(os, "O_NOFOLLOW", 0))
                try:
                    os.fsync(dir_fd)
                finally:
                    os.close(dir_fd)
        except BaseException:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
            for directory in reversed(created):
                try:
                    directory.rmdir()
                except OSError:
                    pass
            raise
        return created

    def _journal_state(self, project_dir):
        project, custom, backup_dir = self._project_paths(project_dir)
        result = self._read_journal(project, backup_dir)
        return None if result is None else (project, custom, backup_dir, result[0], result[1])

    def recovery_preview(self, project_dir):
        state = self._journal_state(project_dir)
        if state is None:
            raise ServiceError("prerequisite", "No interrupted restore requires recovery.")
        project, current_custom, backup_dir, payload, journal_sha = state
        journal_custom = tuple(Path(item) for item in payload.get("protected_paths", ()))
        custom = tuple(set(current_custom) | set(journal_custom))
        actions = []
        for entry in payload["entries"]:
            _, current = self._destination(project, custom, entry["target"])
            if entry["existed"]:
                if current["exists"] and current["sha256"] == entry["old_sha256"]:
                    actions.append({"name": entry["target"], "action": "already-restored"})
                elif current["exists"] and current["sha256"] == entry["new_sha256"]:
                    actions.append({"name": entry["target"], "action": "restore-preimage"})
                else:
                    raise ServiceError("conflict", "Restore recovery found a changed target; refusing to overwrite it.")
            elif not current["exists"]:
                actions.append({"name": entry["target"], "action": "already-absent"})
            elif current["sha256"] == entry["new_sha256"]:
                actions.append({"name": entry["target"], "action": "remove-created-file"})
            else:
                raise ServiceError("conflict", "Restore recovery found an unexpected new file; refusing to delete it.")
        plan = {"operation": "backup.recover", "project": str(project),
                "transaction_id": payload["transaction_id"], "journal_sha256": journal_sha,
                "safety_archive": payload["safety_archive"], "actions": actions}
        token = hashlib.sha256(self._canonical(plan)).hexdigest()
        return {**plan, "confirmation_token": token}

    def recover(self, project_dir, confirmation_token, *, _lock_held=False):
        preview = self.recovery_preview(project_dir)
        if not ConfigurationService.token_matches(preview, confirmation_token):
            raise ServiceError("conflict", "Restore recovery state changed; preview again.")
        project, custom, backup_dir = self._project_paths(project_dir)
        if not _lock_held:
            with FileLock(backup_dir / self.LOCK_NAME, timeout=0):
                return self.recover(project, confirmation_token, _lock_held=True)
        else:
            current = self.recovery_preview(project)
            if not ConfigurationService.token_matches(current, confirmation_token):
                raise ServiceError("conflict", "Restore recovery changed while waiting for the lock.")
            payload, _ = self._read_journal(project, backup_dir)
            _, _, safety_records = self._archive_records(payload["safety_archive"], allow_empty=True)
            custom = tuple(set(custom) | {Path(item) for item in payload.get("protected_paths", ())})
            actions = {item["name"]: item["action"] for item in current["actions"]}
            for entry in reversed(payload["entries"]):
                action = actions[entry["target"]]
                target = project.joinpath(*PurePosixPath(entry["target"]).parts)
                if action == "restore-preimage":
                    member = safety_records.get(entry["target"].casefold())
                    if member is None:
                        raise ServiceError("integrity", "Restore preimage is missing from its safety archive.")
                    with zipfile.ZipFile(payload["safety_archive"], "r") as safety:
                        with safety.open(member, "r") as source:
                            self._write_stream_atomic(project, custom, entry["target"], source,
                                                      entry["old_sha256"], True, entry["new_sha256"])
                elif action == "remove-created-file":
                    _, current_target = self._destination(project, custom, entry["target"])
                    if not current_target["exists"] or current_target["sha256"] != entry["new_sha256"]:
                        raise ServiceError("conflict", "Created restore target changed before recovery.")
                    target.unlink()
            self._journal_path(backup_dir).unlink()
            return {"status": "ok", "operation": "backup.recover", "transaction_id": payload["transaction_id"],
                    "recovered_files": len(payload["entries"]), "safety_archive": payload["safety_archive"]}

    def apply(self, project_dir, archive_path, selected_names, confirmation_token):
        preview = self.preview(project_dir, archive_path, selected_names)
        if not ConfigurationService.token_matches(preview, confirmation_token):
            raise ServiceError("conflict", "Restore preview is stale; preview again.")
        project, custom, backup_dir = self._project_paths(project_dir)
        backup_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
        if _unsafe_project_link(backup_dir.lstat()) or not backup_dir.is_dir():
            raise ServiceError("integrity", "Restore transaction directory is unsafe.")
        if hasattr(os, "getuid") and backup_dir.stat().st_uid != os.getuid():
            raise ServiceError("integrity", "Restore transaction directory has a different owner.")
        with FileLock(backup_dir / self.LOCK_NAME, timeout=0):
            preview = self.preview(project, archive_path, selected_names)
            if not ConfigurationService.token_matches(preview, confirmation_token):
                raise ServiceError("conflict", "Restore state changed while waiting for the transaction lock.")
            _, _, records = self._archive_records(archive_path)
            transaction_id, safety_path = self._make_safety_archive(project, backup_dir, preview["entries"])
            _, safety_sha256, _ = self._archive_records(safety_path, allow_empty=True)
            payload = {"schema": 1, "transaction_id": transaction_id, "project": str(project),
                       "archive": preview["archive"], "archive_sha256": preview["archive_sha256"],
                       "protected_paths": [str(item) for item in custom],
                       "safety_archive": str(safety_path), "safety_sha256": safety_sha256, "entries": [
                           {**entry, "new_sha256": entry["source_sha256"]} for entry in preview["entries"]
                       ], "applied": []}
            self._write_journal(project, backup_dir, payload)
            created_dirs = []
            try:
                with zipfile.ZipFile(preview["archive"], "r") as source:
                    for entry in payload["entries"]:
                        member = records.get(entry["name"].casefold())
                        if member is None:
                            raise ServiceError("integrity", "Restore archive changed after preview.")
                        with source.open(member, "r") as reader:
                            created_dirs.extend(self._write_stream_atomic(
                                project, custom, entry["target"], reader, entry["new_sha256"],
                                entry["existed"], entry["old_sha256"],
                            ))
                        payload["applied"].append(entry["target"])
                        self._write_journal(project, backup_dir, payload)
                self._journal_path(backup_dir).unlink()
            except Exception as exc:
                try:
                    recovery = self.recovery_preview(project)
                    self.recover(project, recovery["confirmation_token"], _lock_held=True)
                except Exception as recovery_error:
                    raise ServiceError("recovery_required", f"Restore failed and automatic rollback needs recovery: {recovery_error}") from exc
                raise ServiceError("system", f"Restore failed; original files were rolled back: {exc}") from exc
            return {"status": "ok", "operation": "backup.restore", "transaction_id": transaction_id,
                    "files": len(payload["entries"]), "overwritten": preview["overwrite"],
                    "safety_archive": str(safety_path)}


class ApplicationServices:
    """Composition root for shared, presentation-independent use cases."""
    def __init__(self, paths: AppPaths, *, runner=None):
        self.paths = paths
        self.config = ConfigStore(paths.config_file)
        self.configuration = ConfigurationService(self.config, themes_path=paths.install_dir / "themes.py")
        self.updates = SignedUpdateService()
        self.update_staging = UpdateStagingService(paths, self.updates)
        self.update_installation = UpdateInstallationService()
        self.conflicts = ConflictPolicyService()
        from rule_updates import RuleUpdates
        self.rule_updates = RuleUpdates(paths)
        self.sources = SourceService(runner)
        self.patches = PatchInspectionService()
        self.patch_application = PatchApplicationService(paths, runner=runner)
        self.backups = BackupCatalogService()
        self.project_backups = ProjectBackupService()
        self.project_restore = ProjectRestoreService()
        from build_service import OSCamBuildService
        from github_upload_service import GitHubUploadService
        self.oscam_build = OSCamBuildService()
        self.github_upload = GitHubUploadService(runner=runner)
        self.runner = runner or ProcessRunner()
