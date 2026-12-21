"""Reapply reviewed upstream changes after a genuine signed r12073 merge.

No rule substitution. The original conflict, historical merge, add-ons and
independently reconstructed destination trees must all match exactly.
"""
from hashlib import sha256
import json
import os
import re
import subprocess
import tempfile

import oscam_mirror as mirror
import oscam_r12076 as current
from git_compat import PATCH_DIFF, machine_git_env
from oscam_replay_pins import PINS, R12081

MASTER = "905026e497b22ea2c3639d7e84d5fe9c1ffd4a0e"
MASTER_TREE = "2425dddb2af448ccbe31c139972fc4d0d2056c70"
COMMON = "e714abfaa5eaff491d77d6a3c3653f1286337175"
COMMON_TREE = "8d6e87ee1890171cfcd2dfaa48782c3e153eb1a8"
BETWEEN = frozenset(base for base, spec in PINS.items() if "mirror" in spec)
OLD = current.ANCESTOR


def require(condition, label):
    if not condition:
        raise ValueError("OSCam / " + label)


def applicable(emu, base):
    return ((emu == MASTER and base in PINS) or
            (emu == mirror.EMU and base in BETWEEN))


def version_source(base, version):
    """Bind the reviewed branch commit and its actual common OSCam ancestor."""
    spec = PINS.get(base, {})
    if "sources" in spec:
        return (*spec["sources"][version], base if base == R12081 else spec["previous"])
    return (*current.SOURCES[version], OLD)


def validate(repo, git, commits, origin):
    from oscam_source_integration import OSCAM_UPSTREAMS

    emu, base = commits
    require(base in PINS and origin and len(origin) == 4, "origin")
    is_mirror = emu == mirror.EMU
    branch = "master"
    common, common_tree = COMMON, COMMON_TREE
    source_tree = MASTER_TREE
    if is_mirror:
        common, common_tree = mirror.MERGE_BASE, mirror.SCOPE["merge_base_tree"]
        source_tree = mirror.SCOPE["emu_commit_tree"]
    elif emu != MASTER:
        version, = [v for v in (802, 803) if version_source(base, v)[0] == emu]
        branch = "emu-" + str(version)
        _, source_tree, common = version_source(base, version)
        common_tree = current.ANCESTOR_TREE if common == OLD else PINS[common]["tree"]
    url = mirror.URL.removesuffix(".git") if is_mirror else current.REPOSITORY
    require(origin[0] in OSCAM_UPSTREAMS and origin[1] in (url, url + ".git")
            and origin[2:] == (branch, emu), "URL / branch / SHA")

    def read(*args):
        return subprocess.check_output(
            [git, *args], cwd=repo, timeout=60, stderr=subprocess.PIPE, text=True,
            env=dict(os.environ, GIT_NO_REPLACE_OBJECTS="1")).splitlines()

    for remote, expected in (("origin", origin[1]), ("streamboard-current", origin[0])):
        require(read("config", "--get-all", f"remote.{remote}.url") == [expected] and
                read("remote", "get-url", "--all", remote) == [expected], "remote")
    for ref in ("HEAD", "refs/remotes/origin/" + branch):
        require(read("rev-parse", "--verify", ref+"^{commit}") == [emu], ref)
    require(read("merge-base", "--all", emu, base) == [common], "merge base")
    parent = PINS[base].get("parent")
    if parent:
        require(read("show", "-s", "--format=%P", base) == [parent], "upstream parent")
        if "previous" in PINS[base]:
            previous = PINS[base]["previous"]
            require(read("show", "-s", "--format=%P", parent) == [previous], "upstream history")
            require(read("rev-parse", previous+"^{tree}") == [PINS[previous]["tree"]], "previous tree")
            parent_tree = PINS[base]["parent_tree"]
        else:
            parent_tree = PINS[parent]["tree"]
        require(read("rev-parse", parent+"^{tree}") == [parent_tree], "parent tree")
    for ref, tree in ((emu, source_tree), (base, PINS[base]["tree"]),
                      (common, common_tree), (OLD, current.ANCESTOR_TREE)):
        require(read("rev-parse", "--verify", ref+"^{tree}") == [tree], "tree")
    return PINS[base]["mirror" if is_mirror else "speedy"]


def resources(folder):
    from conflict_rules import _read_signed_rules
    from signed_updates import RELEASE_PUBLIC_KEY

    signed = _read_signed_rules(folder.parent, RELEASE_PUBLIC_KEY)
    hashes = {r["id"]: sha256(json.dumps(r, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
              for r in signed}
    require(all(hashes.get(k) == v for k, v in mirror.RULES.items()), "Ed25519 / rules")
    paths = set()
    for name, digest in {**current.ADDONS, "preimages.pack": mirror.PREIMAGES}.items():
        file = folder / name
        require(file.is_file() and not file.is_symlink(), name)
        data = file.read_bytes()
        require(sha256(data).hexdigest() == digest, name)
        if name in current.ADDONS:
            paths.update(p.decode() for p in re.findall(rb"(?m)^diff --git a/(\S+) b/\1\r?$", data))
    require(len(paths) == 25, "paths")
    return sorted(paths)


def _reader_reload_hook(run, *, restore):
    """Move the EMU hook across the upstream replacement of reload_readerdb."""
    path = "oscam-config-reader.c"
    data = run("show", ":" + path)
    hook = b"\tecmbin_reload();\n"
    start = b"\tinit_cardreader(); // start the readers\n"
    anchor = start if restore else hook + start
    require(data.count(anchor) == 1 and data.count(hook) == int(not restore), "reader reload")
    if restore:
        # Keep every upstream failure/rollback path intact. Only the successful
        # list swap reaches init_cardreader, after retiring the old readers.
        tail = b"void reload_readerdb(void)\n"
        upstream = run("show", R12081 + ":" + path)
        require(data.count(tail) == 1 and data.split(tail)[1:] == upstream.split(tail)[1:],
                "upstream reload_readerdb")
    updated = data.replace(anchor, hook + start if restore else start)
    blob = run("hash-object", "-w", "--stdin", data=updated).decode().strip()
    run("update-index", "--cacheinfo", "100644," + blob + "," + path)


def advance(repo, git, initial, base, expected):
    with tempfile.TemporaryDirectory(prefix="oscam-replay-") as work:
        env = machine_git_env(GIT_INDEX_FILE=os.path.join(work, "index"))

        def run(*args, data=None):
            return subprocess.run([git, *args], input=data, capture_output=True, check=True,
                                  cwd=repo, env=env, timeout=120).stdout

        run("read-tree", initial)
        # The raw mirror merge has no add-on hook yet.
        move_hook = base == R12081 and initial != MIRROR_PRIOR
        if move_hook:
            _reader_reload_hook(run, restore=False)
        delta = run(*PATCH_DIFF, OLD, base)
        run("apply", "--cached", "--3way", "--whitespace=nowarn", "-", data=delta)
        if move_hook:
            _reader_reload_hook(run, restore=True)
        require(not run("ls-files", "-u") and run("write-tree").decode().strip() == expected, "replay")
        return expected


def resolve(repo, git, commits, origin, merged, folder):
    from oscam_source_integration import R12073_STAGES, _conflict_tree
    from conflict_rules import resolve_signed_conflict
    from signed_updates import RELEASE_PUBLIC_KEY

    emu, base = commits
    require(applicable(emu, base), "commit")
    pin = validate(repo, git, commits, origin)
    resources(folder)
    is_mirror = emu == mirror.EMU
    stages = list(mirror.STAGES if is_mirror else R12073_STAGES)
    webif = PINS[base].get("upstream_webif", current.UPSTREAM_WEBIF)
    stages[2] = "100644 " + webif + " 3\tmodule-webif.c"
    stages = tuple(stages) if is_mirror else PINS[base].get("stages", tuple(stages))
    require(_conflict_tree(merged, stages) == pin["conflict"], "conflict tree / stages")
    require(sum(line.startswith("CONFLICT ") for line in merged.stdout.splitlines()) ==
            len(stages) // 3, "conflict count")
    old_merge = subprocess.run(
        [git, "-c", "merge.conflictStyle=merge", "merge-tree", "--write-tree", emu, OLD],
        cwd=repo, capture_output=True, text=True, timeout=120,
        env=machine_git_env())
    require(old_merge.returncode == 1 and old_merge.stdout.splitlines()[0] ==
            ("7b0260a607d6f9218bba652cb11196c58e7321e8" if is_mirror else
             "e579dea538afcab8a4156f264fda77df649ecc49"), "r12073 conflict")
    prior = resolve_signed_conflict(old_merge, repo, git, folder.parent, RELEASE_PUBLIC_KEY,
                                    _conflict_tree, source_commits=(emu, OLD), origin=origin)
    require(prior == (MIRROR_PRIOR if is_mirror else current.SOURCES[803][1]), "signed r12073")
    return advance(repo, git, prior, base, pin["integrated"])


MIRROR_PRIOR = "ea1017b2b868e54183a84dea900cc16cac4c8dae"


def addons(repo, git, commits, origin, tree, source, version, folder, auto_fix, run):
    from oscam_source_integration import integrate_addons
    emu, base = commits
    pin = validate(repo, git, commits, origin)
    paths = resources(folder)
    require(version in (802, 803) and run("write-tree").stdout.decode().strip() == tree, "index")
    if applicable(emu, base):
        require(auto_fix and tree == pin["integrated"], "auto-fix / merge")
        if emu == mirror.EMU:
            require(source == 802, "mirror EMU")
            prior = integrate_addons(repo, MIRROR_PRIOR, git=git, emu_version=version,
                                     source_commits=(emu, OLD), origin=origin, auto_fix=auto_fix)
            require(prior == mirror.TARGET[OLD, version][0], "mirror r12073")
            target = advance(repo, git, prior, base, pin["addon"][version])
            run("read-tree", target)
        else:
            require(source == 803, "Speedy master")
            if version == 802:
                header = "module-emulator-osemu.h"
                original = run("show", ":" + header).stdout
                data, n = re.subn(rb"(?m)^#define EMU_VERSION 803$", b"#define EMU_VERSION 802", original)
                require(n == 1, "EMU_VERSION")
                blob = run("hash-object", "-w", "--stdin", data=data).stdout.decode().strip()
                run("update-index", "--cacheinfo", "100644," + blob + "," + header)
    else:
        require(base in BETWEEN and source == version and emu == version_source(base, version)[0],
                "EMU / branch")
    result = run("write-tree").stdout.decode().strip()
    require(result == pin["addon"][version], "target")
    entries = run("ls-files", "--stage", "-z", "--", *paths).stdout
    require(entries.count(b"\0") == 25 and sha256(entries).hexdigest() == pin["index"][version], "inventory")
    require(sha256(run("show", ":globals.h").stdout).hexdigest() == pin["globals"], "globals.h")
    expected = mirror.WEBIF[base] if emu == mirror.EMU else pin.get("webif", current.MERGED_WEBIF)
    require(run("rev-parse", ":module-webif.c").stdout.decode().strip() == expected, "WebIF")
    if "cacheex" in PINS[base]:
        require(sha256(run("show", ":module-cacheex.c").stdout).hexdigest() ==
                PINS[base]["cacheex"], "module-cacheex.c")
    return result


def selected_branch(url, explicit, saved):
    """Never import a branch from a different source or silently switch commits."""
    if explicit and str(explicit).strip():
        return str(explicit).strip()
    def canonical(value):
        return str(value or "").strip().rstrip("/").removesuffix(".git")
    if url and canonical(url) == canonical(saved.get("emu_repo_url")):
        return str(saved.get("emu_branch") or "").strip() or "master"
    return "master"


def fetch_emu_branch(run, url, branch, *, language, track=False, expected=None, commit=None):
    """Fetch one advertised ref. Never trust a cached object or a previous origin."""
    from patch_automation_text import message

    def reject(key="invalid"):
        raise RuntimeError(message(language, key))

    if not url or url.startswith("-") or any(c in url for c in "\r\n\0"):
        reject()
    if not branch or branch.startswith("-") or branch == "HEAD":
        reject()
    head = "refs/heads/" + branch
    run(["check-ref-format", head])
    ref = "refs/remotes/origin/" + branch if track else "refs/remotes/revision-picker/emu"
    source = "origin" if track else url

    def advertised():
        if track and (run(["config", "--get-all", "remote.origin.url"]) != url or
                      run(["remote", "get-url", "--all", "origin"]) != url):
            reject()
        result = run(["ls-remote", "--exit-code", "--refs", source, head]).split()
        if len(result) != 2 or result[1] != head or not re.fullmatch("[0-9a-f]{40}", result[0]):
            reject()
        return result[0]

    tip = advertised()
    if expected is not None and tip != expected:
        reject("changed")
    # Explicit, remote-tracking ref only. No local branch, tag or push is forced.
    run(["fetch", "--no-tags", "--no-recurse-submodules", "--refmap=", source, "+" + head + ":" + ref])
    if run(["rev-parse", "--verify", ref+"^{commit}"]) != tip or advertised() != tip:
        reject("changed")
    if commit is not None:
        if not re.fullmatch("[0-9a-f]{40}", commit):
            reject()
        try:
            run(["--no-replace-objects", "merge-base", "--is-ancestor", commit, tip])
        except RuntimeError as err:
            raise RuntimeError(message(language, "origin")) from err
    return tip
