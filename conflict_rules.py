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
SOURCE_SCOPE_KEYS = {
    "emu_commit", "stream_commit", "merge_base", "emu_commit_tree",
    "stream_commit_tree", "merge_base_tree", "integrated_tree",
}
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
        scope = rule.get("source_scope")
        if "source_scope" in rule and (
            not isinstance(scope, dict) or set(scope) != SOURCE_SCOPE_KEYS
            or any(not isinstance(value, str) or not re.fullmatch(HEX40, value) for value in scope.values())
        ):
            raise ValueError("Invalid source scope")
        addon = rule.get("addon")
        if addon is not None and (
            not re.fullmatch(r"oscam-[a-z0-9-]+\.patch", addon)
            or not re.fullmatch(r"[a-f0-9]{64}", rule.get("addon_sha256", ""))
        ):
            raise ValueError("Invalid conflict add-on scope")
        states = rule.get("integrated_states")
        if states is not None and (
            addon is None or scope is not None or not isinstance(states, dict)
            or set(states) != {"802", "803"}
            or any(not re.fullmatch(r"[a-f0-9]{64}", digest) for digest in states.values())
        ):
            raise ValueError("Invalid reviewed add-on state")
        data = read_patch(rule["patch"])
        if len(data) > 1024 * 1024 or sha256(data).hexdigest() != rule["sha256"]:
            raise ValueError("Conflict patch SHA256 mismatch")
    return catalog


def _read_signed_rules(root, public_key):
    manifest = root / RULES
    signature = root / SIGNATURE
    if not manifest.exists() and not signature.exists():
        return ()

    if public_key is None:
        raise ValueError("Conflict rule verification key is missing")

    def read(name):
        return (root / name).read_bytes()

    return validated_rules(read(RULES), read, signature=read(SIGNATURE), public_key=public_key)["rules"]


def _apply_rule(run, root, rule, *, verified_data=None):
    for stage in rule["stages"]:
        mode, blob, number, name = STAGE.fullmatch(stage).groups()
        if number == "3":
            run("update-index", "--cacheinfo", f"{mode},{blob},{name}")
    changed_paths = [f"--include={name}" for name in rule["results"]]
    data = (root / rule["patch"]).read_bytes() if verified_data is None else verified_data
    if sha256(data).hexdigest() != rule["sha256"]:
        raise ValueError("Conflict patch changed during verification")
    run("apply", "--cached", *changed_paths, "-", data=data)
    for name, output in rule["results"].items():
        if run("ls-files", "--stage", "--", name) != f"{output} 0\t{name}":
            raise ValueError(f"Unexpected result of signed conflict rule: {name}")
    if run("ls-files", "--unmerged"):
        raise ValueError("Unresolved paths remain after applying a signed conflict rule")


def _matches_source_scope(rule, repo, git, source_commits, integrated_tree=None):
    scope = rule.get("source_scope")
    if scope is None:
        return True
    if source_commits != (scope["emu_commit"], scope["stream_commit"]):
        return False
    if integrated_tree is not None and integrated_tree != scope["integrated_tree"]:
        return False

    env = dict(os.environ, GIT_NO_REPLACE_OBJECTS="1")

    def read_git(*args):
        result = subprocess.run([git, *args], cwd=repo, env=env, capture_output=True,
                                text=True, timeout=60, check=False)
        return result.stdout.strip() if result.returncode == 0 else None

    for key in ("emu_commit", "stream_commit", "merge_base"):
        commit = scope[key]
        if (read_git("rev-parse", "--verify", commit + "^{commit}") != commit
                or read_git("rev-parse", "--verify", commit + "^{tree}") != scope[key + "_tree"]):
            return False
    return read_git("merge-base", "--all", *source_commits) == scope["merge_base"]


def _merge_recipes(root, public_key):
    # The embedded catalog always has priority. Keep add-on readers and their
    # source approvals independent of the supplemental general text catalog.
    for rule in _read_signed_rules(root, public_key):
        yield rule, None
    from paths import APP_PATHS
    from signed_updates import RELEASE_PUBLIC_KEY
    if public_key == RELEASE_PUBLIC_KEY and Path(root).resolve() == APP_PATHS.install_dir.resolve():
        from rule_updates import RuleUpdates
        snapshot = RuleUpdates(APP_PATHS).active()
        for rule in snapshot.entries:
            yield rule, snapshot.patches[rule["patch"]]


def resolve_signed_conflict(merge, repo, git, root, public_key, match_tree, *, source_commits=None, origin=None):
    # Only Git exit 1 denotes an actual merge conflict. Success and errors
    # must never cause a rule lookup, even for direct callers of this service.
    if merge.returncode != 1:
        return None
    for rule, data in _merge_recipes(root, public_key):
        if rule.get("addon") is not None:
            continue
        tree = match_tree(merge, tuple(rule["stages"]))
        if tree is None or not _matches_source_scope(rule, repo, git, source_commits):
            continue
        if rule["id"] == "oscam-r12049-mirror-to-r12076-webif":
            from oscam_mirror import check_merge
            check_merge(repo, git, source_commits, origin, merge)
        with tempfile.TemporaryDirectory(prefix="oscam-signed-merge-") as directory:
            env = dict(os.environ, GIT_INDEX_FILE=str(Path(directory) / "index"),
                       GIT_NO_REPLACE_OBJECTS="1")

            def run(*args, data=None):
                outcome = subprocess.run([git, *args], cwd=repo, env=env, input=data,
                                         capture_output=True, check=True, timeout=60)
                return outcome.stdout.decode("utf-8").rstrip("\n")

            run("read-tree", tree)
            _apply_rule(run, root, rule, verified_data=data)
            resolved = run("write-tree")
            if data is not None:
                changed = run("diff-tree", "--no-commit-id", "--no-renames", "-r",
                              "--name-only", "-z", tree, resolved)
                if set(changed.rstrip("\0").split("\0")) != set(rule["results"]):
                    raise ValueError("Unexpected paths after general conflict resolution")
            if rule.get("source_scope") and resolved != rule["source_scope"]["integrated_tree"]:
                raise ValueError("Unexpected integrated tree for scoped conflict rule")
            return resolved
    return None


def verified_signed_addon_state(root, public_key, version, digest):
    return any(rule.get("integrated_states", {}).get(str(version)) == digest
               for rule in _read_signed_rules(root, public_key))


def resolve_signed_addon_conflict(run, root, public_key, addon, addon_data, *,
                                  repo=None, git="git", source_commits=None, integrated_tree=None, origin=None):
    stages = run("ls-files", "--unmerged").splitlines()
    if not stages:
        return False
    for rule in _read_signed_rules(root, public_key):
        if (rule.get("addon") == addon and rule["stages"] == stages
                and rule["addon_sha256"] == sha256(addon_data).hexdigest()
                and ("source_scope" not in rule or (
                    repo is not None and integrated_tree is not None
                    and _matches_source_scope(rule, repo, git, source_commits, integrated_tree)
                ))):
            if rule["id"].startswith("oscam-r12076-mirror-"):
                from oscam_mirror import validate_origin
                validate_origin(repo, git, source_commits, origin)
            _apply_rule(run, root, rule)
            return True
    return False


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
