"""Reviewed r12076 source and output contracts, independently replayed from r12073.

Only identifies clean, fully integrated source trees. Never resolves a merge,
accepts a failed Git operation, or writes the signed conflict rule archive.
"""
from hashlib import sha256
import re

BASE = "63dc4e0bd11c0e31e5f8886db809a383aa9f7ca3"
BASE_TREE = "4d13b006ed1ea5946c7274556b68189eb8f6cb36"
ANCESTOR = "a58b3800edc342b9982127b678c325cbde5b0d2f"
ANCESTOR_TREE = "9d8bf10adac16ec5abec95ffa7f8d03eef31b4f1"
REPOSITORY = "https://github.com/speedy005/Oscam-emu"
WEBIF = "a9aa4f511bf2f26936893bd4d136e6f6d5d9b5b405a9a7646e256e2fb7dbb692"
GLOBALS = "382cb6bc2d62b61605d7cc73fac9d136e7ffccb162e66b184f466301561fe27e"
UPSTREAM_WEBIF = "81744513710aa6a168d9924878a1483ee1276f3d"
MERGED_WEBIF = "6f5146e3af0bff8633ee439473dbe167fa16ce88"
ADDONS = {
    "oscam-emu-803.patch": "647e2b7da04adbbd2ac57d9f70d576f46ea62a2c271330dd05b16b1d22d8e33d",
    "oscam-cccam-emu.patch": "60844515d8f6720d30264520337c3df7d8549dfb53191561624fc0903837eabb",
    "oscam-cccam-webif.patch": "3656bab26afd6a815337f1724233d6ca1be797ee1fe76b58bae191eb58d5e823",
    "oscam-cccam-ecm-logging.patch": "dfd818f4e29b1afa92756c6406b96651241329ce09a52b0057a9b1533893811c",
    "oscam-cccam-webif-icon.patch": "70abfb7fc38f22918b4aaffc30a5d7e0cde836a2e025f8335dd7057fb6044a92",
}
SOURCES = {
    802: ("22ccbf7d8b9f1a5c576d1940d0baeb74a4445bac", "eb8af165f0e7fefd6791b863b32f5aa3b7a5be81"),
    803: ("916db3e586fd3ead3f9995602aca60abbffffea9", "902cf2a1a1cbf18a3de77f399bc304a03d01206b"),
}
MERGED = {802: "72c65bddbbf4e172a49662b4f7fd334a116bbfb5", 803: "474943049b09394fad73a0b5e333965ae61f4dfd"}
INDEX = {
    802: "0c96d1d91189dc08e6001c7ed14c5c7464887df7d5551eb1b7a8e1d499a1d129",
    803: "b97f7a4cefac8654be92d4921526a03b894a45968bbf30eadaab1c81d55b4e0f",
}
LAYOUT = {
    802: "6eae792691aec23c8e77bb7e7579763df0b928d6830373ca70c815569c52789b",
    803: "af51a21de23a117fcd72d7009b5230b8cc962a7f53ebc3545a3de90b78909d62",
}
TARGET = {
    802: ("37db5a6fb862f2d7b83359c809d70091e7b86059", "aa44a30ddd0c7d8ea9ccde37126e3788e9de2388"),
    803: ("aeb9b8dfb3820033ead1fe1737e229bbc09c9cb5", "80b95d06b52f2d723d35d52c7d496daea88152a1"),
}
TEST_CSS = b"body { color: #aabbcc; }\n"


def require(ok, field):
    if not ok:
        raise ValueError("r12076 / " + field)


def check_source(run, tree, version, selected, commits, origin, folder):
    from conflict_rules import _read_signed_rules
    from signed_updates import RELEASE_PUBLIC_KEY
    from oscam_source_integration import OSCAM_UPSTREAMS

    emu, emu_tree = SOURCES[version]
    require(selected == version and tree == MERGED[version], "EMU / merge tree")
    require(commits == (emu, BASE), "commit")
    require(origin and len(origin) == 4 and origin[0] in OSCAM_UPSTREAMS and
            origin[1].removesuffix(".git") == REPOSITORY and
            origin[2:] == ("emu-" + str(version), emu), "URL / branch / selected commit")
    for commit, expected in ((BASE, BASE_TREE), (emu, emu_tree), (ANCESTOR, ANCESTOR_TREE)):
        actual = run("rev-parse", "--verify", commit + "^{tree}").stdout.decode().strip()
        require(actual == expected, "source tree")
    require(run("merge-base", "--all", emu, BASE).stdout.decode().splitlines() == [ANCESTOR], "merge base")
    require(run("write-tree").stdout.decode().strip() == tree, "index")
    require(_read_signed_rules(folder.parent, RELEASE_PUBLIC_KEY), "Ed25519")
    paths = set()
    for name, digest in ADDONS.items():
        path = folder / name
        require(not path.is_symlink() and path.is_file(), name)
        data = path.read_bytes()
        require(sha256(data).hexdigest() == digest, name)
        paths.update(p.decode() for p in re.findall(rb"(?m)^diff --git a/(\S+) b/\1\r?$", data))
    entries = run("ls-files", "--stage", "-z", "--", *sorted(paths)).stdout
    require(len(paths) == entries.count(b"\0") == 25 and sha256(entries).hexdigest() == INDEX[version],
            "add-on inventory")
    for path, digest in (("module-webif.c", WEBIF), ("globals.h", GLOBALS)):
        require(sha256(run("show", ":" + path).stdout).hexdigest() == digest, path)


def check_output(run, tree, version, css, base=BASE):
    """Match the whole file list. Only a selected stylesheet may vary."""
    from oscam_replay_pins import PINS
    layout, target = LAYOUT, TARGET
    if base != BASE:
        pins = PINS[base]["speedy"]
        layout, target = pins["layout"], pins["target"]
    entries = run("ls-tree", "-rz", tree).split(b"\0")
    styles = [e for e in entries if e.endswith(b"\twebif/include/css.css")]
    require(len(styles) == 1 and styles[0].startswith(b"100644 blob "), "CSS mode")
    entries.remove(styles[0])
    require(sha256(b"\0".join(entries)).hexdigest() == layout[version], "target entries")
    if css is not None:
        require(run("show", tree + ":webif/include/css.css") == css, "CSS")
    if css is None or css == TEST_CSS:
        require(tree == target[version][int(css is not None)], "target tree")
