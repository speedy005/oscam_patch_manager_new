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
from oscam_patch_qa import checked_archive, check_features, check_selected_header
from oscam_source_integration import (ADDON_DIR, EMU_VERSIONS, OSCAM_UPSTREAMS,
                                      R12073_ADDON_STATE, integrate_addons, tvcas_delta)
from patch_format import published_patch_version
from webif_style_transfer import MAX_FILE

HEADER = "module-emulator-osemu.h"


def _require(ok, label):
    if not ok:
        raise ValueError(label)


def _contract(header, base, version, *, variant=None, changes=None, git=None):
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

    if variant in ("standard", "speedy-802"):
        integrated = mirror.variant_reference(variant, version, None, base,
                                              mirror.EMU if is_mirror else None).integration
    if changes:
        # The integration is before CSS selection and banner exclusion.
        # Its reader changes must reverse exactly to the reviewed parent.
        actual = field("patch integration tree")
        _require(re.fullmatch("[0-9a-f]{40}", actual), "integration tree")
        _require(replay.transfer_tree(git, actual, changes, reverse=True) == integrated, "integration tree")
        integrated = actual
    _require(field("patch integration base") == common, "merge base")
    _require(field("patch integration tree") == integrated, "integration tree")
    # The temporary commit includes a local timestamp. Its ID is not a trust anchor.
    _require(re.fullmatch("[0-9a-f]{40}", field("patch integration commit")), "integration commit")
    return is_mirror, targets, indexes


def _variant_pair(git, base, tree, header, body, variant, version):
    """Keep the selected tree intact. Validate the other branch independently."""
    anchor = replay.R12081
    changes = replay.reader_update(git, base) if base != anchor else None
    _require(git("rev-parse", anchor+"^{tree}").decode().strip() == replay.PINS[anchor]["tree"], "base tree")
    paths = replay.resources(ADDON_DIR)
    fields = re.findall(rb"(?m)^patch validated tree: ([0-9a-f]{40})\r?$", header)
    _require(fields == [tree.encode("ascii")], "validated tree")
    git("read-tree", base)
    git("apply", "--cached", "--binary", "--whitespace=nowarn", "-", data=body)
    _require(git("write-tree").decode().strip() == tree, "patch body")
    git("apply", "--cached", "--binary", "--reverse", "--whitespace=nowarn", "-", data=body)
    _require(git("write-tree").strip() == git("rev-parse", base+"^{tree}").strip(), "reverse tree")
    style = git("show", tree+":"+CSS)
    _require(0 < len(style) <= MAX_FILE and b"\0" not in style, "CSS")
    css = style if b"patch webif design: custom" in header.splitlines() else None
    check_selected_header(header, variant, version, css, base, git("show", base+":globals.h"))

    def write_tree():
        return git("write-tree").decode().strip()

    def set_style(ref):
        blob = git("rev-parse", ref+":"+CSS).decode().strip()
        git("update-index", "--cacheinfo", "100644,"+blob+","+CSS)

    # Reconstruct the *pre*-export tree without applying any add-on. The
    # published patch excludes the repository banner and may replace CSS.
    git("read-tree", tree)
    set_style(base)
    if b"patch target commit: " + mirror.EMU.encode() not in header.splitlines():
        banner = "oscam-emu-banner.png"
        ref = replay.version_source(anchor, version)[0]
        blob = git("rev-parse", ref+":"+banner).decode().strip()
        git("update-index", "--add", "--cacheinfo", "100644,"+blob+","+banner)
    integration = write_tree()
    _require(b"patch integration tree: "+integration.encode() in header.splitlines(), "integration tree")
    is_mirror, _, _ = _contract(header, anchor, version, variant=variant, changes=changes, git=git)

    other = 803 if version == 802 else 802
    commit, pinned, _ = replay.version_source(anchor, other)
    _require(git("rev-parse", commit+"^{tree}").decode().strip() == pinned, "companion source")
    git("read-tree", pinned)
    entries = git("ls-files", "--stage", "-z", "--", *paths)
    _require(entries.count(b"\0") == len(paths) and sha256(entries).hexdigest() ==
             replay.PINS[anchor]["speedy"]["index"][other], "add-on inventory")
    if other == 802:
        # Only the historical companion contains TVCAS on 802. Never touch
        # the user's tree or replay the complete extension set.
        git("apply", "--cached", "--reverse", "--whitespace=nowarn", "-",
            data=tvcas_delta(ADDON_DIR / "oscam-emu-803.patch"))
        _require(write_tree() == mirror.VARIANTS["speedy-802"].integration, "Speedy EMU 802")
    git("update-index", "--index-info", data=b"0 " + b"0"*40 + b"\toscam-emu-banner.png\n")
    if css is not None:
        set_style(tree)
    companion = write_tree()
    if changes:
        companion = replay.transfer_tree(git, companion, changes)
    results = {version: tree, other: companion}
    for v, result in results.items():
        profile = variant if v == version else f"speedy-{v}"
        source = mirror.EMU if v == version and is_mirror else None
        reviewed = replay.transfer_tree(git, result, changes, reverse=True) if changes else result
        if v == 802:
            mirror.check_variant_output(git, reviewed, profile, v, css, anchor, source)
        elif source:
            mirror.check_output(git, reviewed, v, css, anchor)
        else:
            current.check_output(git, reviewed, v, css, anchor)
        check_features(lambda name: git("show", result+":"+name), v, css, variant=profile)
        checked_archive(git, result, v, css, base=base, mirror_source=source, variant=profile)
    return results


def prepare_pair(repo, base, tree, patch):
    """No fallback from a failed pinned contract. Older bases retain their original checks."""
    from patch_plan import PATCH_CHOICES
    _require({"speedy-802", "speedy-803"}.issubset(PATCH_CHOICES), "Folder upload requires approval for both variants (speedy-802 and speedy-803).")
    header, separator, body = patch.partition(b"diff --git ")
    variants = [line for line in header.splitlines() if line.startswith(b"patch variant:")]
    legacy_base = base not in replay.PINS and base != current.ANCESTOR
    if legacy_base and not patch:
        return {v: integrate_addons(repo, tree, emu_version=v) for v in EMU_VERSIONS}
    release, version = published_patch_version(header)
    _require(separator and version in EMU_VERSIONS, "patch version")
    with tempfile.TemporaryDirectory(prefix="oscam-upload-index-") as work:
        env = dict(os.environ, GIT_INDEX_FILE=os.path.join(work, "index"), GIT_NO_REPLACE_OBJECTS="1")

        def git(*args, data=None):
            p = subprocess.run(["git", *args], input=data, capture_output=True,
                               cwd=repo, env=env, timeout=120)
            if p.returncode:
                raise ValueError(p.stderr.decode("utf-8", "replace")[-1200:])
            return p.stdout

        if variants or any(line.startswith(b"patch webif design:") for line in header.splitlines()):
            _require(len(variants) == 1, "patch variant")
            variant = variants[0].removeprefix(b"patch variant: ").decode("ascii")
            return _variant_pair(git, base, tree, header, separator+body, variant, version)
        if legacy_base:
            # Never mistake an incomplete reader-update header for a legacy job.
            _require(replay.R12081.encode() not in git("show", "-s", "--format=%P", base).split(),
                     "patch variant")
            return {v: integrate_addons(repo, tree, emu_version=v) for v in EMU_VERSIONS}
        is_mirror, targets, indexes = _contract(header, base, version)
        paths = replay.resources(ADDON_DIR)
        original_base = (current.ANCESTOR_TREE if base == current.ANCESTOR
                         else replay.PINS[base]["tree"])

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
