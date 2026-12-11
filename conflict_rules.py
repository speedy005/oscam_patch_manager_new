"""Verification and matching of signed, data-only source-merge recipes."""

from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import tempfile
import os

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

RULES = "oscam_patch_addons/conflict-rules.json"
SIGNATURE = RULES + ".sig"
DRAFT = "oscam_patch_addons/conflict-rules.source"
DOMAIN = b"OSCam Patch Manager conflict rules v1\0"
HEX40 = r"[0-9a-f]{40}"
PATH = r"[a-zA-Z0-9_.-]+(?:/[a-zA-Z0-9_.-]+)*"
STAGE = re.compile(rf"(100644|100755) ({HEX40}) ([123])\t({PATH})")


def validated_rules(content, read_patch, *, signature=None, public_key=None):
    if len(content) > 1024 * 1024:
        raise ValueError("Oversized conflict rule archive")
    if public_key is not None:
        if signature is None or len(signature) != 64:
            raise ValueError("Missing or invalid conflict rule signature")
        Ed25519PublicKey.from_public_bytes(public_key).verify(signature, DOMAIN + content)
    catalog = json.loads(content)
    if type(catalog["version"]) is not int or catalog["version"] < 1:
        raise ValueError("Invalid conflict rule version")
    identifiers = set()
    signatures = set()
    for rule in catalog["rules"]:
        identity = rule["id"]
        stages = tuple(rule["stages"])
        if not re.fullmatch(r"[a-z0-9-]+", identity) or identity in identifiers or stages in signatures:
            raise ValueError("Duplicate or invalid conflict rule")
        identifiers.add(identity)
        signatures.add(stages)
        grouped = {}
        for stage in stages:
            match = STAGE.fullmatch(stage)
            if not match:
                raise ValueError("Invalid conflict stage")
            mode, blob, number, name = match.groups()
            if any(part.startswith(".") for part in name.split("/")):
                raise ValueError("Unsafe conflict path")
            members = grouped.setdefault(name, {})
            if number in members:
                raise ValueError("Duplicate conflict stage")
            members[number] = (mode, blob)
        if not grouped or set(grouped) != set(rule["results"]):
            raise ValueError("Conflict paths differ from reviewed results")
        for name, members in grouped.items():
            output = rule["results"][name]
            if set(members) != {"1", "2", "3"} or not re.fullmatch(rf"100(?:644|755) {HEX40}", output):
                raise ValueError("Missing conflict stage or invalid result")
        if rule["patch"] != "oscam_patch_addons/" + identity + ".patch":
            raise ValueError("Invalid conflict patch path")
        data = read_patch(rule["patch"])
        if len(data) > 1024 * 1024 or sha256(data).hexdigest() != rule["sha256"]:
            raise ValueError("Conflict patch SHA256 mismatch")
    return catalog


def resolve_signed_conflict(merge, repo, git, root, public_key, match_tree):
    manifest = root / RULES
    signature = root / SIGNATURE
    if not manifest.exists() and not signature.exists():
        return None
    if public_key is None:
        raise ValueError("Conflict rule verification key is missing")

    def read(name):
        return (root / name).read_bytes()

    rules = validated_rules(read(RULES), read, signature=read(SIGNATURE), public_key=public_key)
    for rule in rules["rules"]:
        tree = match_tree(merge, tuple(rule["stages"]))
        if tree is None:
            continue
        with tempfile.TemporaryDirectory(prefix="oscam-signed-merge-") as directory:
            env = dict(os.environ, GIT_INDEX_FILE=str(Path(directory) / "index"))

            def run(*args, data=None):
                outcome = subprocess.run([git, *args], cwd=repo, env=env, input=data,
                                         capture_output=True, check=True, timeout=60)
                return outcome.stdout.decode("utf-8").strip()

            run("read-tree", tree)
            for stage in rule["stages"]:
                mode, blob, number, name = STAGE.fullmatch(stage).groups()
                if number == "3":
                    run("update-index", "--cacheinfo", f"{mode},{blob},{name}")
            changed_paths = [f"--include={name}" for name in rule["results"]]
            patch = read(rule["patch"])
            if sha256(patch).hexdigest() != rule["sha256"]:
                raise ValueError("Conflict patch changed during verification")
            run("apply", "--cached", *changed_paths, "-", data=patch)
            for name, output in rule["results"].items():
                if run("ls-files", "--stage", "--", name) != f"{output} 0\t{name}":
                    raise ValueError(f"Unexpected result of signed conflict rule: {name}")
            return run("write-tree")
    return None


def verify_update_rules(project, archive, prefix, deletions, public_key):
    """Reject replacement, removal or downgrade of installed reviewed rules."""
    payload = {name.removeprefix(prefix) for name in archive.namelist()
               if name.startswith(prefix)}
    old = None

    def installed(name):
        return (project / name).read_bytes()

    if any((project / name).exists() for name in (RULES, SIGNATURE)):
        old = validated_rules(installed(RULES), installed,
                              signature=installed(SIGNATURE), public_key=public_key)
        protected = {RULES, SIGNATURE, *(rule["patch"] for rule in old["rules"])}
        if protected.intersection(deletions):
            raise ValueError("Update would remove a reviewed conflict rule")
        if not payload.intersection(protected):
            return

    if old is None and not payload.intersection({RULES, SIGNATURE}):
        return

    def incoming(name):
        return archive.read(prefix + name)

    content = incoming(RULES)
    new = validated_rules(content, incoming, signature=incoming(SIGNATURE), public_key=public_key)
    if old is not None:
        known = {rule["id"]: rule for rule in new["rules"]}
        if any(known.get(rule["id"]) != rule for rule in old["rules"]):
            raise ValueError("Update would replace a reviewed conflict rule")
        if new["version"] < old["version"] or (
            content != installed(RULES) and new["version"] <= old["version"]
        ):
            raise ValueError("Update would downgrade the conflict rule archive")
