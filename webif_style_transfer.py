"""GitHub CSS catalogue and transactional WebIF file transfers."""

from base64 import b64decode
from contextlib import contextmanager, suppress
from dataclasses import dataclass, field
from datetime import datetime, timezone
from errno import EACCES, ENOENT, ENOTDIR, EPERM
from ftplib import FTP, FTP_TLS, all_errors, error_perm
from hashlib import sha1, sha256
from io import BytesIO
import json
from pathlib import PurePosixPath
import posixpath
import re
import ssl
import stat
from tempfile import NamedTemporaryFile
from uuid import uuid4

import requests
from cryptography.fernet import Fernet

API = "https://api.github.com/repos/speedy005/speedy_neon_oscam_style-css"
MAX_FILE = 2 * 1024 * 1024
TRANSPORTS = {"FTP": 21, "FTPS": 21, "SFTP": 22}
RECEIVER_CONFIG_DIRS = (
    "/etc/tuxbox/config/oscam-icam",
    "/etc/tuxbox/config/oscam",
    "/etc/tuxbox/config/oscam-emu",
    "/etc/tuxbox/config/oscam-emu-icam",
)
SERVICE = "OSCam Patch Manager WebIF Styles"
SHA = re.compile(r"[0-9a-f]{40}")


class StyleError(Exception):
    """User-facing error key without connection details or secrets."""


def read_css(path):
    if path.stat().st_size > MAX_FILE:
        raise StyleError("css_invalid")
    content = path.read_bytes()
    if not content or len(content) > MAX_FILE or b"\0" in content:
        raise StyleError("css_invalid")
    return content


@dataclass(frozen=True)
class Receiver:
    id: str
    name: str
    protocol: str
    host: str
    port: int
    username: str
    config_dir: str
    webif_port: int = 0
    webif_tls: bool = False

    def __post_init__(self):
        if (not re.fullmatch(r"[a-f0-9]{32}", self.id) or not self.name.strip()
                or self.protocol not in TRANSPORTS or not re.fullmatch(r"[A-Za-z0-9.:-]+", self.host)
                or not 1 <= self.port <= 65535 or not self.username.strip()
                or re.search(r"[\x00-\x1f\x7f]", self.username)
                or not 0 <= self.webif_port <= 65535):
            raise StyleError("profile_invalid")
        object.__setattr__(self, "config_dir", remote_path(self.config_dir))

    def endpoint(self):
        return [self.protocol, self.host, self.port, self.username, self.config_dir]

    def restart_page(self):
        host = f"[{self.host}]" if ":" in self.host else self.host
        scheme = "https" if self.webif_tls else "http"
        return f"{scheme}://{host}:{self.webif_port}/shutdown.html"


@dataclass(frozen=True)
class StyleAsset:
    path: str
    sha: str
    size: int


@dataclass(frozen=True)
class Style:
    path: str
    sha: str
    size: int
    assets: tuple[StyleAsset, ...] = field(default=(), compare=False, repr=False)

    @property
    def name(self):
        return PurePosixPath(self.path).name


def remote_path(path):
    if (not isinstance(path, str) or not path.startswith("/") or path.startswith("//")
            or ".." in path.split("/")
            or any(ord(char) < 32 or ord(char) == 127 for char in path)
            or any(char in path for char in "\\#;=")):
        raise StyleError("path_invalid")
    return posixpath.normpath(path)


def receiver_file_path(folder, name):
    if not name or name in {".", ".."} or "/" in name:
        raise StyleError("path_invalid")
    return remote_path(posixpath.join(remote_path(folder), name))


def receiver_directory_entries(files, folder):
    try:
        return files.entries(remote_path(folder))
    except error_perm as error:
        # FTP 550 covers both missing and inaccessible directories.
        if str(error)[:3] != "550":
            raise
    except OSError as error:
        if not isinstance(error, (FileNotFoundError, NotADirectoryError, PermissionError)) and (
                error.errno not in {ENOENT, ENOTDIR, EACCES, EPERM}):
            raise
    return None


def receiver_directories(files, folder, configuration=None):
    """Offer readable receiver folders without creating or changing any of them."""
    folder = remote_path(folder)
    config = remote_path(configuration) if configuration is not None else folder
    candidates = dict.fromkeys((folder, config, *RECEIVER_CONFIG_DIRS, posixpath.dirname(folder)))
    verified = {candidate: receiver_directory_entries(files, candidate) for candidate in candidates}
    choices = [candidate for candidate, entries in verified.items() if entries is not None]
    for name, kind in sorted((verified[folder] or {}).items()):
        if kind != "dir" or name in {"", ".", ".."} or "/" in name:
            continue
        try:
            child = receiver_file_path(folder, name)
        except StyleError:
            continue
        if child not in verified and receiver_directory_entries(files, child) is not None:
            choices.append(child)
    return choices


def css_name(name):
    if (not re.fullmatch(r"[\w][\w .-]{0,126}\.css", name, re.I)
            or name.split(".", 1)[0].upper() in
            {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(10)), *(f"LPT{i}" for i in range(10))}):
        raise StyleError("css_invalid")
    return name


def _github(endpoint, limit):
    try:
        with requests.get(API + endpoint, timeout=(5, 15), stream=True, allow_redirects=False,
                          headers={"Accept": "application/vnd.github+json"}) as response:
            if response.status_code != 200:
                raise StyleError("catalog_error")
            content = bytearray()
            for chunk in response.iter_content(65536):
                content.extend(chunk)
                if len(content) > limit:
                    raise StyleError("catalog_error")
        return json.loads(content)
    except (requests.RequestException, ValueError, UnicodeError) as error:
        raise StyleError("catalog_error") from error


def catalogue():
    from urllib.parse import quote

    repo = _github("", 128 * 1024)
    branch = repo.get("default_branch")
    if not isinstance(branch, str) or not branch:
        raise StyleError("catalog_error")
    tree = _github(f"/git/trees/{quote(branch, safe='')}?recursive=1", 8 * MAX_FILE)
    if tree.get("truncated") or not isinstance(tree.get("tree"), list):
        raise StyleError("catalog_error")
    result, assets = [], []
    for item in tree["tree"]:
        path, digest, size = item.get("path"), item.get("sha"), item.get("size")
        if (item.get("type") != "blob" or item.get("mode") not in {"100644", "100755"}
                or not isinstance(path, str) or not isinstance(digest, str) or not SHA.fullmatch(digest)
                or not isinstance(size, int) or not 0 < size <= MAX_FILE):
            continue
        if PurePosixPath(path).suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".avif", ".ico"}:
            assets.append(StyleAsset(path, digest, size))
            continue
        try:
            css_name(PurePosixPath(path).name)
        except StyleError:
            continue
        result.append(Style(path, digest, size))
    if not result:
        raise StyleError("catalog_empty")
    assets = tuple(assets)
    return sorted((Style(style.path, style.sha, style.size, assets) for style in result),
                  key=lambda style: style.path.casefold())


def download_blob(entry):
    if not SHA.fullmatch(entry.sha) or not 0 < entry.size <= MAX_FILE:
        raise StyleError("css_invalid")
    blob = _github(f"/git/blobs/{entry.sha}", 2 * MAX_FILE)
    try:
        data = b64decode("".join(blob["content"].split()), validate=True)
    except (ValueError, KeyError, TypeError) as error:
        raise StyleError("css_invalid") from error
    header = f"blob {len(data)}\0".encode("ascii")
    if len(data) != entry.size or sha1(header + data).hexdigest() != entry.sha:
        raise StyleError("css_invalid")
    return data


def download(style):
    css_name(style.name)
    data = download_blob(style)
    if b"\0" in data:
        raise StyleError("css_invalid")
    return data


def write_local(path, data, mode=None):
    temporary = None
    try:
        with NamedTemporaryFile(dir=path.parent, delete=False) as handle:
            from os import fsync
            temporary = type(path)(handle.name)
            handle.write(data)
            handle.flush()
            fsync(handle.fileno())
        if mode is not None:
            temporary.chmod(mode)
        temporary.replace(path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


class Vault:
    """Use only the operating system's credential stores."""

    def __init__(self):
        try:
            import keyring
            allowed = {"keyring.backends.Windows", "keyring.backends.SecretService",
                       "keyring.backends.kwallet"}
            self.backend = keyring.get_keyring()
            if type(self.backend).__module__ == "keyring.backends.chainer":
                self.backend = next(backend for backend in self.backend.backends
                                    if type(backend).__module__ in allowed)
            if type(self.backend).__module__ not in allowed:
                raise StyleError("vault")
        except Exception as error:
            raise StyleError("vault") from error

    def get(self, name):
        try:
            return self.backend.get_password(SERVICE, name)
        except Exception as error:
            raise StyleError("vault") from error

    def put(self, name, value):
        try:
            self.backend.set_password(SERVICE, name, value)
        except Exception as error:
            raise StyleError("vault") from error

    def delete(self, name):
        if self.get(name) is not None:
            try:
                self.backend.delete_password(SERVICE, name)
            except Exception as error:
                raise StyleError("vault") from error


class FTPFiles:
    # LIST fallback for receivers without RFC 3659 directory listings.
    _unix_listing = re.compile(
        r"^([dlsbcp-])[rwxstST-]{9}[+@.]?\s+\d+\s+\S+\s+\S+\s+\d+\s+"
        r"\S+\s+\d+\s+(?:\d{1,2}:\d{2}|\d{4})[ \t](.+)$"
    )
    _dos_listing = re.compile(
        r"^\d{2}-\d{2}-\d{2,4}\s+\d{1,2}:\d{2}\s*(?:AM|PM)\s+(<DIR>|\d+)\s+(.+)$", re.I
    )

    def __init__(self, client):
        self.client = client
        self.use_mlsd = True

    def entries(self, folder):
        folder = remote_path(folder)
        if self.use_mlsd:
            try:
                return {name: facts.get("type") for name, facts in self.client.mlsd(folder)
                        if name not in {".", ".."}}
            except error_perm as error:
                if str(error)[:3] not in {"500", "501", "502", "504", "550"}:
                    raise StyleError("ftp_list") from error
                if str(error)[:3] != "550":
                    self.use_mlsd = False
                # A 550 may refer to this path only. Verify it by CWD before LIST.
            except all_errors as error:
                raise StyleError("ftp_list") from error

        try:
            previous = self.client.pwd()
            self.client.cwd(folder)
        except error_perm as error:
            if str(error)[:3] == "550":
                raise
            raise StyleError("ftp_list") from error
        except all_errors as error:
            raise StyleError("ftp_list") from error
        lines = []
        try:
            self.client.retrlines("LIST", lines.append)
        except all_errors as error:
            raise StyleError("ftp_list") from error
        finally:
            # Subsequent requests use absolute paths even if the server refuses CWD back.
            with suppress(*all_errors):
                self.client.cwd(previous)
        entries = {}
        for line in lines:
            if not line.strip() or re.fullmatch(r"total\s+\d+", line.strip(), re.I):
                continue
            unix = self._unix_listing.fullmatch(line)
            dos = self._dos_listing.fullmatch(line)
            if unix:
                mode, name = unix.groups()
                if mode == "l":
                    name = name.split(" -> ", 1)[0]
                kind = {"d": "dir", "-": "file"}.get(mode)
            elif dos:
                mode, name = dos.groups()
                kind = "dir" if mode.upper() == "<DIR>" else "file"
            else:
                raise StyleError("ftp_list_format")
            if name in {".", ".."}:
                continue
            if "/" in name or name in entries:
                raise StyleError("ftp_list_format")
            entries[name] = kind
        return entries

    def read(self, path):
        folder, name = posixpath.split(path)
        entries = receiver_directory_entries(self, folder)
        if entries is None:
            raise StyleError("folder_unavailable")
        if name not in entries:
            return None
        if entries[name] != "file":
            raise StyleError("file_type")
        sink = BytesIO()
        def receive(chunk):
            if sink.tell() + len(chunk) > MAX_FILE:
                raise StyleError("file_size")
            sink.write(chunk)
        try:
            self.client.retrbinary("RETR " + path, receive)
        except all_errors as error:
            raise StyleError("ftp_read") from error
        return sink.getvalue()

    def _mode(self, path, mode):
        try:
            self.client.sendcmd(f"SITE CHMOD {mode} {path}")
        except all_errors as error:
            raise StyleError("ftp_permissions") from error

    def _store(self, path, data):
        try:
            self.client.storbinary("STOR " + path, BytesIO(data))
        except all_errors as error:
            raise StyleError("ftp_write") from error

    def write(self, path, temporary, data, exists):
        is_config = posixpath.basename(path).startswith(("oscam.", "ncam.")) and not path.endswith(".css")
        mode = None
        if is_config and exists:
            with suppress(*all_errors):
                current = self.client.sendcmd("MLST " + path)
                match = re.search(r"(?i)unix\.mode=0?([0-7]{3});", current)
                if match is not None:
                    mode = match[1]
        if is_config:
            self._store(temporary, b"")
            self._mode(temporary, "600")
        self._store(temporary, data)
        if mode and mode != "600":
            self._mode(temporary, mode)
        try:
            self.client.rename(temporary, path)
        except all_errors as error:
            raise StyleError("ftp_rename") from error

    def remove(self, path):
        try:
            self.client.delete(path)
        except all_errors as error:
            raise StyleError("ftp_delete") from error


class SFTPFiles:
    def __init__(self, client):
        self.client = client

    def entries(self, folder):
        folder = remote_path(folder)
        return {info.filename: "dir" if stat.S_ISDIR(info.st_mode) else "file"
                if stat.S_ISREG(info.st_mode) else None for info in self.client.listdir_attr(folder)}

    def read(self, path):
        try:
            info = self.client.lstat(path)
        except FileNotFoundError:
            return None
        if not stat.S_ISREG(info.st_mode):
            raise StyleError("file_type")
        if info.st_size > MAX_FILE:
            raise StyleError("file_size")
        with self.client.open(path, "rb") as handle:
            data = handle.read(MAX_FILE + 1)
        if len(data) > MAX_FILE:
            raise StyleError("file_size")
        return data

    def write(self, path, temporary, data, exists):
        is_config = posixpath.basename(path).startswith(("oscam.", "ncam.")) and not path.endswith(".css")
        mode = self.client.lstat(path).st_mode & 0o777 if is_config and exists else None
        with self.client.open(temporary, "wx") as handle:
            if is_config:
                self.client.chmod(temporary, 0o600)
            handle.write(data)
        if mode is not None and mode != 0o600:
            self.client.chmod(temporary, mode)
        if exists:
            self.client.posix_rename(temporary, path)
        else:
            self.client.rename(temporary, path)

    def remove(self, path):
        self.client.remove(path)


@contextmanager
def receiver_files(profile, password):
    if profile.protocol == "SFTP":
        try:
            import paramiko
        except ImportError as error:
            raise StyleError("sftp_dependency") from error
        with paramiko.SSHClient() as ssh:
            import receiver_host_keys
            try:
                image=getattr(profile,'image_scope',None)
                if image:
                    receiver_host_keys.configure_image(ssh,profile.host,profile.port,paramiko,image)
                else:
                    receiver_host_keys.configure(ssh,profile.host,profile.port,paramiko)
            except paramiko.BadHostKeyException:
                raise StyleError('key_changed') from None
            except (OSError,ValueError,paramiko.SSHException) as error:
                raise StyleError("key_file") from error
            try:
                ssh.connect(profile.host, port=profile.port, username=profile.username,
                            password=password, allow_agent=False, look_for_keys=False,
                            timeout=8, banner_timeout=8, auth_timeout=8)
            except paramiko.BadHostKeyException as error:
                raise StyleError("key_changed") from error
            except paramiko.SSHException as error:
                if "known_hosts" in str(error):
                    raise StyleError("host_key") from error
                raise
            with ssh.open_sftp() as sftp:
                sftp.get_channel().settimeout(12)
                yield SFTPFiles(sftp)
    else:
        client = FTP_TLS(context=ssl.create_default_context()) if profile.protocol == "FTPS" else FTP()
        try:
            try:
                client.connect(profile.host, profile.port, timeout=12)
            except all_errors as error:
                raise StyleError("ftp_connect") from error
            try:
                client.login(profile.username, password)
                if profile.protocol == "FTPS":
                    client.prot_p()
            except ssl.SSLError as error:
                raise StyleError("ftp_tls") from error
            except error_perm as error:
                raise StyleError("ftp_login") from error
            except all_errors as error:
                raise StyleError("ftp_connect") from error
            yield FTPFiles(client)
        finally:
            client.close()



def set_httpcss(data, css_path):
    """Edit a single WebIF key while preserving all unrelated bytes."""
    if css_path:
        css_path = remote_path(css_path)
    if not data or b"\0" in data or b"\r" in data.replace(b"\r\n", b""):
        raise StyleError("conf_invalid")
    lines = data.splitlines(keepends=True)
    sections = [index for index, line in enumerate(lines) if line.lstrip().startswith(b"[")]
    webif = [index for index in sections
             if re.fullmatch(rb"\s*\[webif]\s*(?:[#;][^\r\n]*)?", lines[index], re.I)]
    if len(webif) != 1:
        raise StyleError("conf_invalid")
    start = webif[0]
    end = next((index for index in sections if index > start), len(lines))
    keys = [index for index in range(start + 1, end)
            if re.match(rb"\s*httpcss\s*=", lines[index], re.I)]
    if len(keys) > 1:
        raise StyleError("conf_invalid")
    newline = b"\r\n" if lines[start].endswith(b"\r\n") else b"\n"
    entry = b"httpcss = " + (css_path or "").encode("utf-8")
    if keys:
        line = lines[keys[0]]
        ending = b"\r\n" if line.endswith(b"\r\n") else b"\n" if line.endswith(b"\n") else b""
        comment = re.search(rb"([ \t]+[#;][^\r\n]*)", line)
        lines[keys[0]] = entry + (comment[1] if comment else b"") + ending
    elif lines[start].endswith(b"\n"):
        lines.insert(start + 1, entry + newline)
    else:
        lines[start] += newline + entry + newline
    return b"".join(lines)


def _paths_valid(profile, paths):
    for path in paths:
        if remote_path(path) != path:
            raise StyleError("path_invalid")
        if path != receiver_file_path(profile.config_dir, "oscam.conf"):
            css_name(posixpath.basename(path))


class Backups:
    def __init__(self, directory, vault):
        self.directory = directory
        self.vault = vault

    def _cipher(self, create=False):
        key = self.vault.get("backup-key")
        if key is None:
            if not create:
                raise StyleError("backup_invalid")
            key = Fernet.generate_key().decode("ascii")
            self.vault.put("backup-key", key)
        return Fernet(key.encode("ascii"))

    def save(self, profile, files):
        self.directory.mkdir(mode=0o700, parents=True, exist_ok=True)
        from base64 import b64encode
        entries = {path: None if data is None else [sha256(data).hexdigest(), b64encode(data).decode()]
                   for path, data in files.items()}
        token = self._cipher(create=True).encrypt(json.dumps([profile.endpoint(), entries]).encode())
        date = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%SZ")
        path = self.directory / f"{profile.id}-{date}-{uuid4().hex[:8]}.enc"
        write_local(path, token)
        return path

    def list(self, profile):
        return sorted(self.directory.glob(f"{profile.id}-*.enc"), reverse=True)

    def load(self, profile, path):
        try:
            if path not in self.list(profile) or path.stat().st_size > 10 * MAX_FILE:
                raise ValueError
            endpoint, entries = json.loads(self._cipher().decrypt(path.read_bytes()))
            current = profile.endpoint()
            if (not isinstance(endpoint, list) or len(endpoint) != len(current)
                    or endpoint[:-1] != current[:-1] or remote_path(endpoint[-1]) != current[-1]
                    or not 1 <= len(entries) <= 2):
                raise ValueError
            _paths_valid(profile, entries)
            files = {}
            for name, entry in entries.items():
                if entry is None:
                    files[name] = None
                else:
                    digest, encoded = entry
                    data = b64decode(encoded, validate=True)
                    if len(data) > MAX_FILE or sha256(data).hexdigest() != digest:
                        raise ValueError
                    files[name] = data
            return files
        except Exception as error:
            raise StyleError("backup_invalid") from error


def _replace(files, path, previous, desired):
    if files.read(path) != previous:
        raise StyleError("changed")
    if desired is None:
        files.remove(path)
    else:
        temporary = receiver_file_path(posixpath.dirname(path), f".oscam-webif-{uuid4().hex}.tmp")
        try:
            files.write(path, temporary, desired, previous is not None)
        except Exception:
            with suppress(Exception):
                files.remove(temporary)
            raise
    if files.read(path) != desired:
        raise StyleError("verify")


def apply_files(files, profile, backups, before, desired):
    _paths_valid(profile, desired)
    changed = {path: data for path, data in desired.items() if before[path] != data}
    if not changed:
        return None
    try:
        backup = backups.save(profile, {path: before[path] for path in changed})
    except OSError as error:
        raise StyleError("backup_write") from error
    attempted = []
    try:
        for path, data in changed.items():
            attempted.append(path)
            _replace(files, path, before[path], data)
    except Exception as error:
        rollback_failed = False
        for path in reversed(attempted):
            try:
                current = files.read(path)
                if current == changed[path] and current != before[path]:
                    _replace(files, path, current, before[path])
                elif current != before[path]:
                    rollback_failed = True
            except Exception:
                rollback_failed = True
        if rollback_failed:
            raise StyleError("rollback_failed") from error
        if isinstance(error, StyleError) and str(error).startswith("ftp_"):
            raise
        raise StyleError("rolled_back") from error
    return backup


def install_style(files, profile, backups, folder, name, data, activate):
    target = receiver_file_path(folder, css_name(name)) if name else None
    before = {target: files.read(target)} if target else {}
    desired = {target: data} if target else {}
    if activate:
        config = receiver_file_path(profile.config_dir, "oscam.conf")
        before[config] = files.read(config)
        desired[config] = set_httpcss(before[config], target)
    return apply_files(files, profile, backups, before, desired)


def restore_backup(files, profile, backups, path):
    desired = backups.load(profile, path)
    before = {remote: files.read(remote) for remote in desired}
    return apply_files(files, profile, backups, before, desired)
