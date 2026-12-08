"""Verification and selection of OSCam Patch Manager release assets."""

import ast
from hashlib import sha256
from io import BytesIO
import json
import re
import stat
from time import monotonic
from zipfile import ZipFile

import requests
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

RELEASE_URL = "https://github.com/speedy005/oscam_patch_manager_new/releases/download"
VERSION_URL = "https://raw.githubusercontent.com/speedy005/oscam_patch_manager_new/master/version.txt"

# Set to the 32-byte public key once it is obtained from the release owner.
RELEASE_PUBLIC_KEY = bytes.fromhex("e0a898872a06e34df2b3eeb5513ff2a1082e0078bc698ded108bcf0d51a9afda")

PACKAGE_ROOT = "oscam_patch_manager_new-master"
DELETION_MEMBER = f"{PACKAGE_ROOT}/.update-deletions.json"
PACKAGE_LIMIT = 256 * 1024 * 1024
EXTRACTED_LIMIT = 1024 * 1024 * 1024
VERSION_PATTERN = re.compile(r"v?(0|[1-9][0-9]{0,5})\.(0|[1-9][0-9]{0,5})\.(0|[1-9][0-9]{0,5})")
CHECKSUM_LINE = re.compile(r"([0-9a-f]{64})  ([A-Za-z0-9._-]+)")
WINDOWS_DEVICE = re.compile(r"(?i)(?:CON|PRN|AUX|NUL|COM[1-9¹²³]|LPT[1-9¹²³])(?:\..*)?")


class UpdateVerificationError(RuntimeError):
    """The release cannot be safely installed."""


def _version(value):
    match = VERSION_PATTERN.fullmatch(str(value).strip())
    if not match:
        raise UpdateVerificationError("Invalid update version.")
    parts = match.groups()
    return ".".join(parts), tuple(map(int, parts))


def _download(url, limit, *, optional=False, progress=None, checkpoint=None):
    deadline = monotonic() + (20 if limit <= 65536 else 180)

    def check_deadline():
        if checkpoint is not None:
            checkpoint()
        if monotonic() >= deadline:
            raise UpdateVerificationError("Update download exceeded its time limit.")

    check_deadline()
    with requests.get(url, timeout=(5, 10), stream=True) as response:
        check_deadline()
        if optional and response.status_code == 404:
            return None
        response.raise_for_status()
        content = bytearray()
        length = response.headers.get("Content-Length", "")
        total = int(length) if length.isascii() and len(length) <= 10 and length.isdecimal() else 0
        # A partial read allows the deadline and interruption to be checked
        # without waiting for a full block from a slow sender.
        read_partial = getattr(response.raw, "read1", None)
        chunks = (
            iter(lambda: read_partial(65536, decode_content=True), b"")
            if callable(read_partial) else response.iter_content(chunk_size=65536)
        )
        for chunk in chunks:
            check_deadline()
            if len(chunk) > limit - len(content):
                raise UpdateVerificationError("Update asset exceeds its size limit.")
            content.extend(chunk)
            if progress is not None:
                progress(len(content), total)
        check_deadline()
        return bytes(content)


def _verify(key, signature, data, name):
    try:
        key.verify(signature, data)
    except InvalidSignature as exc:
        raise UpdateVerificationError(f"Invalid Ed25519 signature for {name}.") from exc


def _checksums(manifest):
    try:
        lines = manifest.decode("ascii").splitlines()
    except UnicodeError as exc:
        raise UpdateVerificationError("Invalid SHA256 manifest encoding.") from exc
    entries = {}
    for line in lines:
        match = CHECKSUM_LINE.fullmatch(line)
        if not match or match[2] in entries:
            raise UpdateVerificationError("Invalid or duplicate SHA256 manifest entry.")
        entries[match[2]] = match[1]
    return entries


def _check_version_files(version_file, paths_file, version):
    versions = [
        node.value
        for node in ast.parse(paths_file).body
        if isinstance(node, ast.Assign)
        and any(isinstance(target, ast.Name) and target.id == "APP_VERSION"
                for target in node.targets)
    ]
    if (version_file.strip() != version or len(versions) != 1
            or not isinstance(versions[0], ast.Constant) or versions[0].value != version):
        raise UpdateVerificationError("Update archive version does not match the release.")


def _unsafe_part(part):
    return (
        not part or part in {".", ".."} or part.endswith((" ", "."))
        or any(char in '<>:"\\|?*' or ord(char) < 32 for char in part)
        or WINDOWS_DEVICE.fullmatch(part)
    )


def _unique_json(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise UpdateVerificationError("Duplicate deletion list entry.")
        result[key] = value
    return result


def read_deletions(archive, *, target_version=None, installed_version=None):
    """Read the deletion list embedded in an already authenticated archive."""
    try:
        member = archive.getinfo(DELETION_MEMBER)
    except KeyError:
        # Releases before deletion lists remain valid overlay updates.
        return {}
    if member.file_size > 1024 * 1024:
        raise UpdateVerificationError("Deletion list exceeds its size limit.")
    try:
        metadata = json.loads(archive.read(member), object_pairs_hook=_unique_json)
    except (ValueError, UnicodeError) as exc:
        raise UpdateVerificationError("Invalid deletion list.") from exc
    if (not isinstance(metadata, dict)
            or metadata.keys() != {"base_version", "target_version", "files"}
            or not isinstance(metadata["files"], dict)
            or len(metadata["files"]) > 10000):
        raise UpdateVerificationError("Invalid deletion list structure.")
    base, base_parts = _version(metadata["base_version"])
    target, target_parts = _version(metadata["target_version"])
    if base_parts >= target_parts or (target_version is not None and target != target_version):
        raise UpdateVerificationError("Deletion list does not match the release.")

    prefix = PACKAGE_ROOT + "/"
    payload = {name[len(prefix):].rstrip("/").casefold()
               for name in archive.namelist() if name.startswith(prefix)
               and name != DELETION_MEMBER and not name.endswith("/")}
    payload_parents = {path[:index] for path in payload
                       for index, char in enumerate(path) if char == "/"}
    paths = {}
    for name, digest in metadata["files"].items():
        parts = name.split("/")
        if (any(_unsafe_part(part) or part.startswith(".") for part in parts)
                or not isinstance(digest, str) or not re.fullmatch(r"[a-f0-9]{64}", digest)):
            raise UpdateVerificationError("Unsafe deletion list entry.")
        folded = name.casefold()
        if folded in paths:
            raise UpdateVerificationError("Duplicate deletion path.")
        paths[folded] = name
    for folded in paths:
        parts = folded.split("/")
        parents = {"/".join(parts[:index]) for index in range(1, len(parts))}
        if (folded in payload or folded in payload_parents
                or parents.intersection(paths) or parents.intersection(payload)):
            raise UpdateVerificationError("Deletion path conflicts with the update.")
    if installed_version is not None and _version(installed_version)[0] != base:
        return {}
    return metadata["files"]


def matching_deletion(project, name, digest, is_protected):
    """Return a regular, unchanged file eligible for removal."""
    parts = name.split("/")
    target = project.joinpath(*parts)
    if is_protected(target) or name.casefold() in {"paths.py", "gui_actions.py", "signed_updates.py"}:
        raise UpdateVerificationError(f"Deletion targets a protected path: {name}")
    current = project
    for index, part in enumerate(parts):
        current /= part
        try:
            info = current.lstat()
        except FileNotFoundError:
            return None
        mode = info.st_mode
        expected = stat.S_ISREG if index == len(parts) - 1 else stat.S_ISDIR
        if (not expected(mode) or getattr(info, "st_file_attributes", 0) & 0x400):
            raise UpdateVerificationError(f"Deletion targets an unsafe path: {name}")
    checksum = sha256()
    with target.open("rb") as source:
        for chunk in iter(lambda: source.read(65536), b""):
            checksum.update(chunk)
    return target if checksum.hexdigest() == digest else None


def _check_archive(content, version):
    with ZipFile(BytesIO(content)) as archive:
        members = archive.infolist()
        if len(members) > 10000 or sum(item.file_size for item in members) > EXTRACTED_LIMIT:
            raise UpdateVerificationError("Update archive exceeds its extraction limits.")
        seen = {}
        for member in members:
            parts = member.orig_filename.rstrip("/").split("/")
            unsafe = any(_unsafe_part(part) for part in parts)
            kind = stat.S_IFMT(member.external_attr >> 16)
            if (unsafe or parts[0] != PACKAGE_ROOT or
                    (len(parts) == 1 and not member.is_dir()) or
                    kind not in (0, stat.S_IFDIR if member.is_dir() else stat.S_IFREG)):
                raise UpdateVerificationError("Unsafe update archive entry.")
            path = tuple(part.casefold() for part in parts)
            if path in seen:
                raise UpdateVerificationError("Duplicate update archive entry.")
            seen[path] = member.is_dir()
        for path in seen:
            if any(seen.get(path[:i]) is False for i in range(1, len(path))):
                raise UpdateVerificationError("Conflicting update archive paths.")

        version_files = {}
        for relative in ("version.txt", "paths.py"):
            member = archive.getinfo(f"{PACKAGE_ROOT}/{relative}")
            if member.is_dir() or member.file_size > 1024 * 1024:
                raise UpdateVerificationError("Invalid release version file.")
            version_files[relative] = archive.read(member).decode("utf-8")
        _check_version_files(version_files["version.txt"], version_files["paths.py"], version)
        read_deletions(archive, target_version=version)


def download_verified_update(current_version, latest_version, *, allow_delta, progress=None, checkpoint=None):
    """Return a version-bound ZIP only after checking both signatures and SHA256."""
    if RELEASE_PUBLIC_KEY is None:
        raise UpdateVerificationError("No trusted OSCam Patch Manager release key installed.")
    key = Ed25519PublicKey.from_public_bytes(RELEASE_PUBLIC_KEY)
    if latest_version is None:
        latest_version = _download(VERSION_URL, 128, checkpoint=checkpoint).decode("ascii")
    current, installed = _version(current_version)
    latest, target = _version(latest_version)
    if target <= installed:
        raise UpdateVerificationError("The update must be newer than the installed version.")

    release = f"{RELEASE_URL}/v{latest}"
    manifest = _download(f"{release}/SHA256SUMS", 65536, checkpoint=checkpoint)
    manifest_signature = _download(f"{release}/SHA256SUMS.sig", 64, checkpoint=checkpoint)
    _verify(key, manifest_signature, manifest, "SHA256SUMS")
    entries = _checksums(manifest)

    full = f"oscam_patch_manager_new-{latest}-full.zip"
    delta = f"oscam_patch_manager_new-{current}-to-{latest}-delta.zip"
    if full not in entries:
        raise UpdateVerificationError("The signed manifest does not describe this release.")

    name = delta if allow_delta and delta in entries else full
    content = _download(f"{release}/{name}", PACKAGE_LIMIT, optional=name == delta,
                        progress=progress, checkpoint=checkpoint)
    if content is None:
        name = full
        content = _download(f"{release}/{name}", PACKAGE_LIMIT, progress=progress, checkpoint=checkpoint)

    if sha256(content).hexdigest() != entries[name]:
        raise UpdateVerificationError(f"SHA256 mismatch for {name}.")
    signature = _download(f"{release}/{name}.sig", 64, checkpoint=checkpoint)
    _verify(key, signature, content, name)
    _check_archive(content, latest)
    if checkpoint is not None:
        checkpoint()
    return content
