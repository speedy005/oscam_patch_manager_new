"""Independent, signed, append-only updates for general Git text conflicts."""
from __future__ import annotations

import base64
from dataclasses import dataclass
from hashlib import sha256
import hmac
import json
import os
from pathlib import Path
import re
import stat

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

import conflict_rules as rules
from platform_services import (FileLock, PlatformServiceError, atomic_write_bytes,
                               read_regular_file_nofollow)
import signed_updates

# Stable data contract, independent of both application and repository versions.
CHANNEL = "opm-general-merge-v1"
URL = "https://raw.githubusercontent.com/speedy005/oscam_patch_manager_new/master/rules/general-v1.opmr"
REVIEW = b"OSCam Patch Manager general rule review v1\0"
RELEASE = b"OSCam Patch Manager general rule release v1\0"
LIMIT = 8 * 1024 * 1024
LEDGER = re.compile(r"release-([0-9]{10})-([a-f0-9]{64})\.json")


class RuleError(ValueError):
    def __init__(self, reason="invalid"):
        super().__init__(reason)
        self.reason = reason


def require(condition, reason="invalid"):
    if not condition:
        raise RuleError(reason)


def digest(raw):
    return sha256(raw).hexdigest()


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                      allow_nan=False).encode("ascii")


def decode(raw):
    def unique(pairs):
        obj = dict(pairs)
        require(len(obj) == len(pairs))
        return obj

    require(isinstance(raw, bytes) and 0 < len(raw) <= LIMIT)
    obj = json.loads(raw.decode("ascii"), object_pairs_hook=unique)
    require(isinstance(obj, dict) and canonical(obj) == raw)
    return obj


def fields(obj, *names):
    require(isinstance(obj, dict) and set(obj) == set(names))


def hexbytes(value, size):
    require(isinstance(value, str) and re.fullmatch("[0-9a-f]{%d}" % (size * 2), value))
    return bytes.fromhex(value)


def reviewed_metadata(meta, release_key):
    fields(meta, "channel", "generation", "catalog_sha256", "report_sha256", "reviewer", "decision")
    require(meta["channel"] == CHANNEL, "schema")
    require(meta["decision"] == "approved")
    require(type(meta["generation"]) is int and 0 < meta["generation"] < 10**10)
    reviewer = hexbytes(meta["reviewer"], 32)
    require(reviewer != release_key)
    hexbytes(meta["catalog_sha256"], 32)
    hexbytes(meta["report_sha256"], 32)
    return Ed25519PublicKey.from_public_bytes(reviewer)


def verify_approval(approval, key):
    fields(approval, "metadata", "review_signature", "catalog_signature")
    meta = approval["metadata"]
    reviewer = reviewed_metadata(meta, key)
    reviewer.verify(hexbytes(approval["review_signature"], 64), REVIEW + canonical(meta))
    hexbytes(approval["catalog_signature"], 64)
    return meta


def verify_receipt(receipt, key):
    fields(receipt, "approval", "release_signature")
    approval = receipt["approval"]
    Ed25519PublicKey.from_public_bytes(key).verify(
        hexbytes(receipt["release_signature"], 64), RELEASE + canonical(approval))
    return verify_approval(approval, key)


def validate_content(catalog, encoded, reserved, *, signature=None, key=None):
    """Reuse the shipped validator. No supplemental add-ons, executables or scoped overrides."""
    fields(catalog, "version", "rules")
    entries = catalog["rules"]
    require(isinstance(entries, list) and 0 < len(entries) <= 1024)
    require(isinstance(encoded, dict) and len(encoded) == len(entries))
    protected = {name.casefold() for item in reserved for name in item["results"]}
    used = {item["id"].casefold() for item in reserved}
    patches = {}
    for entry in entries:
        fields(entry, "id", "stages", "results", "patch", "sha256")
        ident = entry["id"]
        require(isinstance(ident, str) and re.fullmatch(r"general-[a-z0-9-]{1,80}", ident))
        require(ident not in used, "scope")
        used.add(ident)
        path = entry["patch"]
        require(path == "oscam_patch_addons/" + ident + ".patch" and path in encoded)
        require(isinstance(entry["stages"], list) and isinstance(entry["results"], dict))
        names = entry["results"]
        require(0 < len(names) <= 64 and len(entry["stages"]) == len(names) * 3)
        require(len(set(n.casefold() for n in names)) == len(names))
        for name, result in names.items():
            require(name.casefold() not in protected, "scope")
            parts = name.split("/")
            require(len(name) <= 240 and all(part and not part.startswith(".")
                    and not part.endswith(".") and not signed_updates.WINDOWS_DEVICE.fullmatch(part)
                    for part in parts))
            require(isinstance(result, str) and result.startswith("100644 "))
        require(all(isinstance(line, str) and line.startswith("100644 ") for line in entry["stages"]))
        payload = encoded[path]
        require(isinstance(payload, str))
        data = base64.b64decode(payload, validate=True)
        require(base64.b64encode(data).decode("ascii") == payload)
        data.decode("utf-8")
        require(b"\0" not in data and data.startswith(b"diff --git ") and data.endswith(b"\n"))
        require(not re.search(rb"(?m)^(?:GIT binary patch|Binary files |old mode |new mode |"
                              rb"rename |copy |new file mode |deleted file mode )", data))
        headers = [line for line in data.split(b"\n") if line.startswith(b"diff --git ")]
        require(sorted(headers) == sorted(f"diff --git a/{n} b/{n}".encode("ascii") for n in names))
        patches[path] = data
    rules.validated_rules(canonical(catalog), patches.__getitem__, signature=signature, public_key=key)
    return patches


@dataclass(frozen=True)
class Snapshot:
    generation: int
    sha256: str
    receipt: dict
    entries: tuple
    patches: dict

    def summary(self):
        return {"generation": self.generation, "rules": len(self.entries), "sha256": self.sha256}


def verify(raw, reserved):
    try:
        bundle = decode(raw)
        fields(bundle, "receipt", "catalog", "patches")
        key = signed_updates.RELEASE_PUBLIC_KEY
        receipt = bundle["receipt"]
        meta = verify_receipt(receipt, key)
        catalog = bundle["catalog"]
        require(digest(canonical(catalog)) == meta["catalog_sha256"])
        patches = validate_content(catalog, bundle["patches"], reserved,
                                   signature=hexbytes(receipt["approval"]["catalog_signature"], 64),
                                   key=key)
        require(meta["generation"] == catalog["version"])
        return Snapshot(meta["generation"], digest(raw), receipt, tuple(catalog["rules"]), patches)
    except RuleError:
        raise
    except (InvalidSignature, ValueError, TypeError, KeyError, RecursionError, OverflowError) as exc:
        raise RuleError() from exc


def check_extension(previous, catalog):
    """The release desk and client enforce the same immutable rule history."""
    require(catalog["version"] > previous.generation, "rollback")
    incoming = {item["id"]: item for item in catalog["rules"]}
    require(all(incoming.get(item["id"]) == item for item in previous.entries), "rollback")


def _directory(path):
    info = path.lstat()
    require(stat.S_ISDIR(info.st_mode) and not stat.S_ISLNK(info.st_mode)
            and not (getattr(info, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0))
            and (not hasattr(os, "getuid") or info.st_uid == os.getuid()), "storage")


def candidate(path=None):
    if path is not None:
        try:
            return read_regular_file_nofollow(path, max_size=LIMIT)
        except (OSError, PlatformServiceError) as exc:
            raise RuleError("storage") from exc
    return _download_channel()


def _download_channel():
    """Fetch only the fixed public data asset. Never follow a redirect or use netrc."""
    from time import monotonic
    import requests
    from urllib3.exceptions import HTTPError

    deadline = monotonic() + 45
    try:
        with requests.get(URL, auth=lambda request: request, stream=True, timeout=(5, 10),
                          headers={"Accept-Encoding": "identity", "Cache-Control": "no-cache"},
                          allow_redirects=False) as response:
            if response.status_code == 404:
                return None
            require(response.status_code == 200 and "Content-Range" not in response.headers, "network")
            require(response.headers.get("Content-Encoding", "identity").lower() == "identity", "network")
            length = response.headers.get("Content-Length")
            if length is not None:
                require(re.fullmatch(r"[0-9]{1,10}", length) and 0 < int(length) <= LIMIT, "network")
            payload = bytearray()
            while True:
                block = response.raw.read1(65536, decode_content=False)
                require(monotonic() < deadline and len(block) <= LIMIT - len(payload), "network")
                if not block:
                    break
                payload.extend(block)
            require(payload and (length is None or len(payload) == int(length)), "network")
            return bytes(payload)
    except (requests.RequestException, HTTPError, OSError) as exc:
        raise RuleError("network") from exc


class RuleUpdates:
    """Immutable data objects. A signed receipt is the single atomic activation point."""
    def __init__(self, paths):
        self.paths = paths
        self.folder = paths.config_dir / "general-rules-v1"

    def reserved(self):
        try:
            entries = rules._read_signed_rules(self.paths.install_dir, signed_updates.RELEASE_PUBLIC_KEY)
            require(entries, "baseline")
            return entries
        except (OSError, ValueError, KeyError, InvalidSignature, TypeError, RecursionError) as exc:
            raise RuleError("baseline") from exc

    def _latest(self):
        try:
            _directory(self.paths.config_dir)
            _directory(self.folder)
        except FileNotFoundError:
            require(not os.path.lexists(self.paths.config_dir / "general-rules.floor"), "storage")
            return None
        latest = None
        seen = set()
        for item in self.folder.iterdir():
            if not item.name.startswith("release-"):
                continue
            match = LEDGER.fullmatch(item.name)
            require(match and match[1] not in seen, "storage")
            seen.add(match[1])
            if latest is None or item.name > latest.name:
                latest = item
        floor = self.paths.config_dir / "general-rules.floor"
        if os.path.lexists(floor):
            witness = read_regular_file_nofollow(floor, max_size=128).decode("ascii")
            bound = LEDGER.fullmatch(witness)
            require(bound and latest is not None and
                    (latest.name == witness or LEDGER.fullmatch(latest.name)[1] > bound[1]), "storage")
        if latest is None:
            return None
        match = LEDGER.fullmatch(latest.name)
        receipt = decode(read_regular_file_nofollow(latest, max_size=8192))
        meta = verify_receipt(receipt, signed_updates.RELEASE_PUBLIC_KEY)
        require(meta["generation"] == int(match[1]), "storage")
        return meta["generation"], match[2], receipt

    def _object(self, checksum):
        return self.folder / (checksum + ".opmr")

    def _load(self, latest, reserved):
        if latest is None:
            return Snapshot(0, "", {}, (), {})
        generation, checksum, receipt = latest
        raw = read_regular_file_nofollow(self._object(checksum), max_size=LIMIT)
        require(digest(raw) == checksum, "storage")
        current = verify(raw, reserved)
        require(current.generation == generation and current.receipt == receipt, "storage")
        return current

    def active(self):
        try:
            return self._load(self._latest(), self.reserved())
        except RuleError:
            raise
        except (OSError, PlatformServiceError, InvalidSignature, ValueError, TypeError, RecursionError) as exc:
            raise RuleError("storage") from exc

    def _plan(self, raw):
        reserved = self.reserved()
        new = verify(raw, reserved)
        latest = self._latest()
        generation, checksum, receipt = latest or (0, "", {})
        if new.generation == generation:
            require(new.sha256 == checksum and new.receipt == receipt, "rollback")
            try:
                self._load(latest, reserved)
                floor = self.paths.config_dir / "general-rules.floor"
                witness = f"release-{generation:010d}-{checksum}.json".encode("ascii")
                operation = ("current" if read_regular_file_nofollow(floor, max_size=128) == witness
                             else "repair")
            except (OSError, PlatformServiceError, RuleError):
                operation = "repair"
        else:
            require(new.generation > generation, "rollback")
            old = self._load(latest, reserved)
            check_extension(old, {"version": new.generation, "rules": new.entries})
            operation = "install"
        meta = new.receipt["approval"]["metadata"]
        plan = dict(new.summary(), operation=operation, previous=generation,
                    previous_sha256=checksum, reviewer=meta["reviewer"], report_sha256=meta["report_sha256"])
        plan["confirmation_token"] = digest(canonical(plan))
        return plan, new

    def transact(self, raw, token=None):
        try:
            if token is None:
                return self._plan(raw)[0]
            self.paths.ensure_config_dir()
            self.folder.mkdir(mode=0o700, exist_ok=True)
            _directory(self.folder)
            with FileLock(self.folder / "update.lock", timeout=1):
                plan, new = self._plan(raw)
                require(isinstance(token, str) and token.isascii()
                        and hmac.compare_digest(token, plan.pop("confirmation_token")), "stale")
                if plan["operation"] == "current":
                    return plan
                obj = self._object(new.sha256)
                atomic_write_bytes(obj, raw)
                require(read_regular_file_nofollow(obj, max_size=LIMIT) == raw, "storage")
                if plan["operation"] == "install":
                    name = f"release-{new.generation:010d}-{new.sha256}.json"
                    atomic_write_bytes(self.folder / name, canonical(new.receipt), overwrite=False)
                require(self.active().sha256 == new.sha256, "storage")
                # An independent witness detects a missing or rolled-back ledger.
                witness = f"release-{new.generation:010d}-{new.sha256}.json"
                atomic_write_bytes(self.paths.config_dir / "general-rules.floor", witness.encode("ascii"))
                return {**plan, "status": "ok"}
        except RuleError:
            raise
        except (OSError, PlatformServiceError, InvalidSignature, ValueError, TypeError, RecursionError) as exc:
            raise RuleError("storage") from exc
