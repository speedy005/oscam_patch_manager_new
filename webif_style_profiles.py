"""Persistent receiver profiles. Credentials are stored separately in the OS vault."""

from contextlib import contextmanager, suppress
from dataclasses import asdict, replace
import json
from uuid import uuid4

from platform_services import FileLock, default_build_paths

from webif_style_transfer import Receiver, StyleError, Vault, remote_path, write_local


class ReceiverProfiles:
    KEY = "webif_styles"

    def __init__(self, path, vault_factory=Vault, *, legacy_path=None):
        self.path = path
        self.vault_factory = vault_factory
        self.legacy_path = legacy_path

    @staticmethod
    def _read(path):
        return json.loads(path.read_text(encoding="utf-8-sig")) if path.is_file() else {}

    def _read_config(self):
        config = self._read(self.path)
        if not isinstance(config, dict):
            raise ValueError("configuration must be a JSON object")
        return config

    @staticmethod
    def _decode(data):
        if isinstance(data, list):
            rows, last = data, None
        else:
            rows, last = data.get("profiles", []), data.get("last_profile")
        if not isinstance(rows, list) or (last is not None and not isinstance(last, str)):
            raise ValueError("invalid receiver profile list")
        profiles = {}
        for row in rows:
            profile = Receiver(**row)
            if profile.id in profiles:
                raise ValueError("duplicate receiver profile")
            profiles[profile.id] = profile
        return profiles, last if last in profiles else next(iter(profiles), None)

    def _section(self, config):
        data = config.get(self.KEY, {})
        if not isinstance(data, dict):
            raise ValueError("invalid WebIF Styles settings")
        return data

    def load(self):
        try:
            if self.legacy_path is None:
                return self._decode(self._read(self.path))
            config = self._read_config()
            if "profiles" not in self._section(config) and self.legacy_path.is_file():
                with self._locked():
                    config = self._read_config()
                    if "profiles" not in self._section(config):
                        profiles, last = self._decode(self._read(self.legacy_path))
                        self._write(profiles, last, config)
            return self._decode(self._section(config))
        except (OSError, KeyError, TypeError, ValueError, StyleError) as error:
            if isinstance(error, StyleError) and str(error) == "profile_busy":
                raise
            raise StyleError("profile_invalid") from error

    def settings(self):
        try:
            settings = self._section(self._read_config()).get("settings", {})
            if not isinstance(settings, dict):
                raise ValueError("invalid WebIF Styles settings")
            return settings
        except (OSError, TypeError, ValueError) as error:
            raise StyleError("profile_invalid") from error

    def set_setting(self, key, value, *, identifier=None):
        valid = (
            (identifier is None and (
                (key in ("activate", "patch_design") and isinstance(value, bool))
                or (key == "style" and isinstance(value, dict) and (
                    value == {"kind": "original"}
                    or (set(value) == {"kind", "path"} and value["kind"] in ("github", "local")
                        and isinstance(value["path"], str))
                ))
            ))
            or (key == "targets" and isinstance(identifier, str) and isinstance(value, str))
        )
        if not valid:
            raise StyleError("profile_invalid")
        if key == "targets" and value:
            value = remote_path(value)
        with self._locked():
            config = self._read_config()
            section = self._section(config)
            settings = section.setdefault("settings", {})
            if identifier is None:
                settings[key] = value
            else:
                settings.setdefault(key, {})[identifier] = value
            config[self.KEY] = section
            self._write_config(config)

    @contextmanager
    def _locked(self):
        self.path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        # Use the same OS-backed lock protocol as ConfigStore. QLockFile treats
        # FileLock's intentionally persistent lock file as an active lock even
        # after the OS lock has been released.
        lock = FileLock(self.path.with_name(self.path.name + ".lock"), timeout=0)
        try:
            lock.acquire()
        except TimeoutError as error:
            raise StyleError("profile_busy") from error
        try:
            yield
        finally:
            lock.release()

    def _write_config(self, config):
        # Only the shared profile needs build paths. Never repair existing
        # settings implicitly or put application keys in standalone profiles.
        if self.legacy_path is not None:
            try:
                self.path.lstat()
            except FileNotFoundError:
                config = {**default_build_paths(), **config}
        write_local(self.path, (json.dumps(config, ensure_ascii=False, indent=4) + "\n").encode("utf-8"))

    def _write(self, profiles, last, config=None):
        data = {"profiles": [asdict(item) for item in profiles.values()], "last_profile": last}
        if self.legacy_path is None:
            self._write_config(data)
            return
        if config is None:
            config = self._read_config()
        section = self._section(config)
        section.update(data)
        settings = section.get("settings", {})
        targets = settings.get("targets") if isinstance(settings, dict) else None
        if isinstance(targets, dict):
            settings["targets"] = {key: value for key, value in targets.items() if key in profiles}
        config[self.KEY] = section
        self._write_config(config)

    def select(self, identifier):
        self.load()
        with self._locked():
            profiles, last = self.load()
            if identifier not in profiles:
                raise StyleError("profile_invalid")
            if identifier != last:
                self._write(profiles, identifier)

    def password_saved(self, identifier):
        return bool(self.vault_factory().get(identifier))

    def save(self, profile, password, expected):
        self.load()
        with self._locked():
            profiles, _ = self.load()
            old = profiles.get(profile.id)
            if old != expected:
                raise StyleError("profile_changed")
            if not password and (old is None or old.endpoint()[:4] != profile.endpoint()[:4]):
                raise StyleError("password_missing")
            profiles[profile.id] = profile
            if password:
                vault = self.vault_factory()
                previous = vault.get(profile.id)
                vault.put(profile.id, password)
                try:
                    self._write(profiles, profile.id)
                except Exception:
                    with suppress(StyleError):
                        if previous is None:
                            vault.delete(profile.id)
                        else:
                            vault.put(profile.id, previous)
                    raise
            else:
                self._write(profiles, profile.id)
            return profile.id

    def duplicate(self, identifier, name):
        self.load()
        with self._locked():
            profiles, _ = self.load()
            original = profiles.get(identifier)
            if original is None:
                raise StyleError("profile_changed")
            copy = replace(original, id=uuid4().hex, name=name)
            profiles[copy.id] = copy
            vault = self.vault_factory()
            password = vault.get(original.id)
            if password is not None:
                vault.put(copy.id, password)
            try:
                self._write(profiles, copy.id)
            except Exception:
                if password is not None:
                    with suppress(StyleError):
                        vault.delete(copy.id)
                raise
            return copy.id

    def delete(self, identifier):
        self.load()
        with self._locked():
            profiles, last = self.load()
            if identifier not in profiles:
                raise StyleError("profile_changed")
            del profiles[identifier]
            vault = self.vault_factory()
            password = vault.get(identifier)
            vault.delete(identifier)
            selected = last if last in profiles else next(iter(profiles), None)
            try:
                self._write(profiles, selected)
            except Exception:
                if password is not None:
                    with suppress(StyleError):
                        vault.put(identifier, password)
                raise
            return selected
