"""Derive the two upload trees from a *finished* reviewed patch, never a merge."""
from hashlib import sha256
import os
import re
import subprocess
import tempfile

import oscam_mirror as mirror
import oscam_r12076 as current
import oscam_upstream_replay as replay
from oscam_feature_guard import CSS, reference
from oscam_patch_qa import checked_archive, check_features
from oscam_source_integration import (ADDON_DIR, EMU_VERSIONS, OSCAM_UPSTREAMS,
                                      R12073_ADDON_STATE, integrate_addons)
from patch_format import published_patch_version
from webif_style_transfer import MAX_FILE

HEADER = "module-emulator-osemu.h"


def _require(ok, label):
    if not ok:
        raise ValueError(label)


def _contract(header, base, version):
    def field(name):
        values = [line[len(name)+2:] for line in header.decode("utf-8-sig").splitlines()
                  if line.startswith(name + ": ")]
        _require(len(values) == 1, name)
        return values[0]

    source = field("patch target commit")
    branch = field("patch emu branch")
    url = field("patch emu repository url").removesuffix(".git")
    _require(field("patch streamboard url") in OSCAM_UPSTREAMS, "OSCam URL")
    old = base == current.ANCESTOR
    is_mirror = source == mirror.EMU
    if is_mirror:
        _require((base, version) in mirror.TARGET, "Mirror base")
        _require(url == mirror.URL.removesuffix(".git") and branch == "master", "Mirror")
        common = mirror.MERGE_BASE
        targets = {v: mirror.TARGET[base, v][0] for v in EMU_VERSIONS}
        indexes = ({v: mirror.INDEX[base, v] for v in EMU_VERSIONS}
                   if old or base == current.BASE else replay.PINS[base]["mirror"]["index"])
        integrated = targets[version]
    else:
        _require(url == current.REPOSITORY, "Speedy URL")
        if source == replay.MASTER:
            _require(branch == "master", "master")
            common = replay.COMMON
        else:
            expected, _, common = replay.version_source(base, version)
            _require((branch, source) == (f"emu-{version}", expected), "EMU branch")
        if old:
            anchors = reference()["trees"]
            targets = {v: anchors[str(v)] for v in EMU_VERSIONS}
            indexes = R12073_ADDON_STATE
            integrated = current.SOURCES[version][1]
        else:
            pin = replay.PINS[base]["speedy"]
            targets = {v: pin["target"][v][0] for v in EMU_VERSIONS}
            indexes, integrated = pin["index"], pin["addon"][version]

    _require(field("patch integration base") == common, "merge base")
    _require(field("patch integration tree") == integrated, "integration tree")
    # The temporary commit includes a local timestamp. Its ID is not a trust anchor.
    _require(re.fullmatch("[0-9a-f]{40}", field("patch integration commit")), "integration commit")
    return is_mirror, targets, indexes


def prepare_pair(repo, base, tree, patch):
    """No fallback from a failed pinned contract. Older bases retain their original checks."""
    if base not in replay.PINS and base != current.ANCESTOR:
        return {v: integrate_addons(repo, tree, emu_version=v) for v in EMU_VERSIONS}
    header, separator, body = patch.partition(b"diff --git ")
    release, version = published_patch_version(header)
    _require(separator and version in EMU_VERSIONS, "patch version")
    is_mirror, targets, indexes = _contract(header, base, version)
    paths = replay.resources(ADDON_DIR)
    original_base = (current.ANCESTOR_TREE if base == current.ANCESTOR
                     else replay.PINS[base]["tree"])

    with tempfile.TemporaryDirectory(prefix="oscam-upload-index-") as work:
        env = dict(os.environ, GIT_INDEX_FILE=os.path.join(work, "index"), GIT_NO_REPLACE_OBJECTS="1")

        def git(*args, data=None):
            p = subprocess.run(["git", *args], input=data, capture_output=True,
                               cwd=repo, env=env, timeout=120)
            if p.returncode:
                raise ValueError(p.stderr.decode("utf-8", "replace")[-1200:])
            return p.stdout

        def oid(*args, data=None):
            return git(*args, data=data).decode("ascii").strip()

        def set_blob(path, blob):
            git("update-index", "--cacheinfo", "100644," + blob + "," + path)

        _require(oid("rev-parse", base+"^{tree}") == original_base, "base tree")
        git("read-tree", base)
        git("apply", "--cached", "--binary", "--whitespace=nowarn", "-", data=separator+body)
        _require(oid("write-tree") == tree, "patch body")
        versions = re.findall(rb'(?m)^#define CS_VERSION[ \t]+"([^"]+)"', git("show", tree+":globals.h"))
        _require(versions == [release.rsplit("-", 1)[0].encode("ascii")], "CS_VERSION")
        css_oid = oid("rev-parse", base+":"+CSS)
        style = git("show", tree+":"+CSS)
        _require(0 < len(style) <= MAX_FILE and b"\0" not in style, "CSS")
        original = git("show", tree+":"+HEADER)
        results = {}
        for v in EMU_VERSIONS:
            git("read-tree", tree)
            if v != version:
                updated, count = re.subn(rb"(?m)^#define EMU_VERSION " + str(version).encode() + rb"$",
                                         f"#define EMU_VERSION {v}".encode(), original)
                _require(count == 1, "EMU_VERSION")
                set_blob(HEADER, oid("hash-object", "-w", "--stdin", data=updated))
            result = oid("write-tree")
            entries = git("ls-files", "--stage", "-z", "--", *paths)
            _require(entries.count(b"\0") == len(paths) and sha256(entries).hexdigest() == indexes[v],
                     "add-on inventory")
            # A user style may only replace the content of this one ordinary file.
            _require(git("ls-files", "--stage", "--", CSS).startswith(b"100644 "), "CSS mode")
            set_blob(CSS, css_oid)
            _require(oid("write-tree") == targets[v], "final tree")
            check_features(lambda name: git("show", result+":"+name), v, style)
            checked_archive(git, result, v, style, base=base, mirror_source=mirror.EMU if is_mirror else None)
            results[v] = result
        return results
