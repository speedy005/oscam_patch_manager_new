"""Fixed reference values for the reviewed oscam-mirror/master source only."""
import json
import os
import subprocess
from hashlib import sha256
import re

URL = 'https://github.com/oscam-mirror/oscam-emu.git'
EMU = 'bcce1a42dc589f5abec2f1433cc1a771ce6131e6'
BASE = '63dc4e0bd11c0e31e5f8886db809a383aa9f7ca3'
OLD = 'a58b3800edc342b9982127b678c325cbde5b0d2f'
MERGE_BASE = 'ce8f25bbe374bdec027a716546fdb95b9bfc8ec3'
CONFLICT = 'ed90a2cb0f7cb0693c48eb14f6ea5acc73fd9f99'
STAGES = ['100644 a400a5ee8dc9da832eb8f05f9c89db4251bc96d3 1\tmodule-webif.c',
 '100644 02504d2f388a0f063e2036780955cc572f796461 2\tmodule-webif.c',
 '100644 81744513710aa6a168d9924878a1483ee1276f3d 3\tmodule-webif.c']
SCOPE = {'emu_commit': 'bcce1a42dc589f5abec2f1433cc1a771ce6131e6',
 'stream_commit': '63dc4e0bd11c0e31e5f8886db809a383aa9f7ca3',
 'merge_base': 'ce8f25bbe374bdec027a716546fdb95b9bfc8ec3',
 'emu_commit_tree': '3bca7a36a58515edf27a95de68a3cb41e48446af',
 'stream_commit_tree': '4d13b006ed1ea5946c7274556b68189eb8f6cb36',
 'merge_base_tree': 'b8b9d1097c8fdbbac3cb48d8d00e70a2e40b7f65',
 'integrated_tree': '0f64bbc76cc10d7d2d927631cbc19ebf5a1ad9d1'}
STEPS = {'oscam-emu-803.patch': '49acac71aac4b8f8204d228fcbf365f22e354ff6',
 'oscam-cccam-emu.patch': '6132125d49f5401ea8b9e5da1e3c8972a7df5915',
 'oscam-cccam-webif.patch': '4e95e999678faa4e05efac0ed4ce068259bb46a5',
 'oscam-cccam-ecm-logging.patch': '330005b5df47c30b54b9573e80546964ad0e3f54',
 'oscam-cccam-webif-icon.patch': 'd12f67cf12a6de5e2352c8fd1f55ab38c107c6bf'}
INPUT_INDEX = '20c6fb3275400feaa541553cfa2069a64258f8dea545cff877556a52412dc39d'
PREIMAGES = '171adede29eb43cb3892dcefea65013789c6a646b084602dfd1cbc0f4b5cefa1'
RULES = {'oscam-r12049-index-resolution': '5bc7ab582955513e556850a2a07b71e040ee52a1b5815476ee8f4d6e40b4b822',
 'oscam-r12064-webif-resolution': 'f0b1295d82dcb14c876ec09e5d41a215df720ce03bfdc8329bd090b6b04410f8',
 'oscam-r12073-resolution': '2debeef33c5b1c8ed7f74ef06e483978752b55053f302658c643a652643b9a39',
 'oscam-r12033-to-r12073-webif-resolution': '86056ce9b2882e99330e6ff5c54b2a714a598bc01af676f4e0f7b447fcd1fe3d',
 'oscam-r12034-to-r12073-webif-resolution': '5247b290d9a0fcc72d8314a69b4954e3d39695f9a40ac403040b4149c85e256e',
 'oscam-r12073-historical-cccam-emu-addon': 'f373e5753f0642e2fa5d16e3da31bfdb6e3a4039ffd0e5f022bd50d9a5fedbd9',
 'oscam-r12073-historical-cccam-webif-addon': '133b74e28f1f5f4d2a1daad384061f735f9cc7a42879b328f55533e3742139d2',
 'oscam-r12073-historical-cccam-ecm-logging-addon': '8dbd3bc56ad50eaeed52faf6760c5c277a5bac2efb1fc271c9514d90e81d7a21',
 'oscam-r12049-mirror-to-r12073-webif': '99d93d275654f5b5e8537c23e9132dd3b822d9e0bdc3bb51b165d93962102cae',
 'oscam-r12073-mirror-cccam-webif-addon': '6c0eb39028bdfb2c228b789c5571f4f16821ee2038eec7d198183df34deab702',
 'oscam-r12073-mirror-ecm-logging-addon': '7dee20fb1830827e21c1a8648c0bb2118095ccdcb8f7a1304eede7609d2a69a1',
 'oscam-r12049-mirror-to-r12076-webif': 'f3b9e80136251157b904a4f42684f165aa635d0942d7a17a0691ea961544b81f',
 'oscam-r12076-mirror-cccam-webif-addon': 'f3cb545c1cc9976da334f33ce1f99092ffcafb397335d1340b2267e88b8ae463',
 'oscam-r12076-mirror-ecm-logging-addon': 'a06b915615a7550a583554c223fa7b5e75c6d9cda18a30713a78f973d3d751d5'}
TARGET = {('63dc4e0bd11c0e31e5f8886db809a383aa9f7ca3', 802): ('d12f67cf12a6de5e2352c8fd1f55ab38c107c6bf',
                                                     '13f9278b64fb5cf027c1dd5b9b2a85990ca7d576'),
 ('63dc4e0bd11c0e31e5f8886db809a383aa9f7ca3', 803): ('926df9b72b2dfdd384b7295914856156e5e77245',
                                                     '0ef7ecb830f47d24b9625517dedc830d8911d963'),
 ('a58b3800edc342b9982127b678c325cbde5b0d2f', 802): ('674960379416f4f474236190c10e81a0058d7e48',
                                                     'd42886b389cf56b581bcd7c9bf71feecfa5b5b81'),
 ('a58b3800edc342b9982127b678c325cbde5b0d2f', 803): ('3c4bdc642e2ba25233ae4e53f49561f795565964',
                                                     'd76812548d3a05f51f135c272c0ecb8bd29091ac')}
LAYOUT = {('63dc4e0bd11c0e31e5f8886db809a383aa9f7ca3', 802): '114e9f6996d8a06e7a8581624fbb2e635a4c222d192d984238d614fae63ebe17',
 ('63dc4e0bd11c0e31e5f8886db809a383aa9f7ca3', 803): 'b0b2c2e2f73daba45a22f164dcf6f8464805294aaf3539e45412de4b5b2e09ca',
 ('a58b3800edc342b9982127b678c325cbde5b0d2f', 802): '7a861eb55cac00d7349d43849a4ad06f57decc93e006aaccaae60afb65fab807',
 ('a58b3800edc342b9982127b678c325cbde5b0d2f', 803): '8fec2ed13c42fbf7cbd88eb3cc80e354a692e1f5a76c9eb26a25a02abc5a3e4b'}
WEBIF = {'63dc4e0bd11c0e31e5f8886db809a383aa9f7ca3': 'f873babfea76782f271ab351ef8759c178c7a18e',
 'a58b3800edc342b9982127b678c325cbde5b0d2f': 'f61129cef06c53800475161c9408f159d9bca32f'}
INVENTORY = {'63dc4e0bd11c0e31e5f8886db809a383aa9f7ca3': {'globals.h': 'b3cda7f86a7fa45540e8be9774298bae3debedeb12d34d9fa373491cdf0070ad',
                                              'module-webif.c': 'b63374c1e4b1f197cbf094538d9ae86b1b718ea287d7e85e0edf905020b653a8',
                                              'oscam-config.h': 'f02bf0f162d37fcc0ac22bdb73ff55a4939c8c1076a98c903f4c492b31e3de7c'},
 'a58b3800edc342b9982127b678c325cbde5b0d2f': {'globals.h': 'fc4204f3a46e98b42348b9c55e8b44884711fe6dd7d30a103ef4c4d78908536b',
                                              'module-webif.c': '662775b8b9641b1adb73f190eff77f0e642762855248aa8674600c002b89c3b4',
                                              'oscam-config.h': 'f02bf0f162d37fcc0ac22bdb73ff55a4939c8c1076a98c903f4c492b31e3de7c'}}
INDEX = {('63dc4e0bd11c0e31e5f8886db809a383aa9f7ca3', 802): '3cf000e100acca167d91d167a07ad8828609587f8297f67020b83d71053d3e06',
 ('63dc4e0bd11c0e31e5f8886db809a383aa9f7ca3', 803): '6affbaf42ec9a74fb8abb70fd1b76d154b50be0a6e0ba99634c31d9f4782cb79',
 ('a58b3800edc342b9982127b678c325cbde5b0d2f', 802): '0c29abaaf62a6ff695a9f507ef449fc50b57e07d69c9d250dc60028de9920bd1',
 ('a58b3800edc342b9982127b678c325cbde5b0d2f', 803): '4b00ef959d9f7757afe47e589e96ee86fd3970b0b1ee480fc2d104d15d8ae8b6'}


def _register_intermediate_bases():
    from oscam_replay_pins import PINS
    for base, spec in PINS.items():
        if "mirror" not in spec:
            continue
        pins = spec["mirror"]
        WEBIF[base] = pins.get("webif", WEBIF[BASE])
        INVENTORY[base] = {**INVENTORY[BASE], **pins.get("inventory", {}), "globals.h": pins["globals"]}
        for v in (802, 803):
            TARGET[base, v] = tuple(pins["target"][v])
            LAYOUT[base, v] = pins["layout"][v]


_register_intermediate_bases()


def require(condition, label):
    if not condition:
        raise ValueError("oscam-mirror / " + label)


def validate_origin(repo, git, commits, origin):
    """Match the selected URL, actual Git transport URL and local branch tip."""
    from oscam_source_integration import OSCAM_UPSTREAMS
    import oscam_upstream_replay as replay
    if commits[0] == EMU and commits[1] in replay.BETWEEN:
        replay.validate(repo, git, commits, origin)
        return
    require(commits in ((EMU, BASE), (EMU, OLD)), "commits")
    require(origin and len(origin) == 4 and origin[0] in OSCAM_UPSTREAMS
            and origin[1] in (URL, URL.removesuffix(".git")) and origin[2:] == ("master", EMU),
            "origin")
    def read(*args):
        return subprocess.check_output(
            [git, *args], cwd=repo, text=True, timeout=30, stderr=subprocess.PIPE,
            env=dict(os.environ, GIT_NO_REPLACE_OBJECTS="1")).splitlines()

    for remote, url in (("origin", origin[1]), ("streamboard-current", origin[0])):
        require(read("config", "--get-all", f"remote.{remote}.url") == [url]
                and read("remote", "get-url", "--all", remote) == [url], "remote")
    require(read("rev-parse", "--verify", "refs/remotes/origin/master^{commit}") == [EMU]
            and read("rev-parse", "--verify", "HEAD^{commit}") == [EMU], "master")
    require(read("merge-base", "--all", *commits) == [MERGE_BASE], "merge-base")
    for rev, tree in ((EMU, SCOPE["emu_commit_tree"]), (MERGE_BASE, SCOPE["merge_base_tree"]),
                      (commits[1], SCOPE["stream_commit_tree"] if commits[1] == BASE
                       else "9d8bf10adac16ec5abec95ffa7f8d03eef31b4f1")):
        require(read("rev-parse", "--verify", rev + "^{tree}") == [tree], "tree")


def check_merge(repo, git, commits, origin, merge):
    validate_origin(repo, git, commits, origin)
    lines = merge.stdout.splitlines()
    require(commits == (EMU, BASE) and merge.returncode == 1
            and lines[:5] == [CONFLICT, *STAGES, ""]
            and sum(line.startswith("CONFLICT ") for line in lines) == 1, "conflict")


def check_inputs(repo, git, commits, origin, tree, source, selected, folder, run):
    from conflict_rules import _read_signed_rules
    from signed_updates import RELEASE_PUBLIC_KEY
    from oscam_r12076 import ADDONS
    validate_origin(repo, git, commits, origin)
    require(commits == (EMU, BASE) and tree == SCOPE["integrated_tree"]
            and source == 802 and selected in (802, 803), "source")
    require(run("write-tree").stdout.decode().strip() == tree, "index")
    rules = _read_signed_rules(folder.parent, RELEASE_PUBLIC_KEY)
    hashes = {r["id"]: sha256(json.dumps(r, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
              for r in rules}
    require(all(hashes.get(k) == v for k, v in RULES.items()), "rules")
    paths = set()
    for name, digest in {**ADDONS, "preimages.pack": PREIMAGES}.items():
        path = folder / name
        require(path.is_file() and not path.is_symlink(), name)
        data = path.read_bytes()
        require(sha256(data).hexdigest() == digest, name)
        if name in ADDONS:
            paths.update(p.decode() for p in re.findall(rb"(?m)^diff --git a/(\S+) b/\1\r?$", data))
    entries = run("ls-tree", "-rz", tree, "--", *sorted(paths)).stdout
    require(len(paths) == 25 and sha256(entries).hexdigest() == INPUT_INDEX, "add-on paths")
    return sorted(paths)


def check_result(run, paths, tree, version):
    entries = run("ls-files", "--stage", "-z", "--", *paths).stdout
    require(tree == TARGET[BASE, version][0] and entries.count(b"\0") == 25 and
            sha256(entries).hexdigest() == INDEX[BASE, version], "result")


def check_output(run, tree, version, css, base):
    from oscam_r12076 import TEST_CSS
    require((base, version) in TARGET, "version")
    entries = run("ls-tree", "-rz", tree).split(b"\0")
    styles = [e for e in entries if e.endswith(b"\twebif/include/css.css")]
    require(len(styles) == 1 and styles[0].startswith(b"100644 blob "), "CSS mode")
    entries.remove(styles[0])
    require(sha256(b"\0".join(entries)).hexdigest() == LAYOUT[base, version], "layout")
    if css is not None:
        require(run("show", tree + ":webif/include/css.css") == css, "CSS")
    if css is None or css == TEST_CSS:
        require(tree == TARGET[base, version][int(css is not None)], "target")


# Reviewed r12081 outputs, independent of candidates and user preferences.
from typing import NamedTuple


class VariantReference(NamedTuple):
    integration: str
    target: str
    layout: str
    count: int
    inventory: str


STANDARD_WEBIF = "1ebfd67f0b277d4bb2da6b3e57efbfd44893cff3"
VARIANTS = {
    "standard": VariantReference(
        "fbe1b4301b3d301d2972f32248a77ebe5cb91f5e", "fbe1b4301b3d301d2972f32248a77ebe5cb91f5e",
        "a20cc552aa4e2103d106cddd08edbb28f542d8704d7adfaecfb471eda4695424", 684,
        "76ee4c7220b171ca171f6b5f5267591e74117f7bcfaf733a0c062a9ea658ef91"),
    "speedy-802": VariantReference(
        "076e4e903d736f3f6b29a8b8e2389fff009eae0e", "8e84bf582eaa5d4d3767ce16f2d4abb0852fdecb",
        "8f93a97f46f0d6a3d72ce348fcf6c5b94a165224d3f3c3f7ffa17421cb4cbf95", 688,
        "56dd1eafe288df2f42db5a9e30983cfaaad07675ec2e378dab372bd42f635800"),
    "mirror-802": VariantReference(
        "16e1aaa65a1d50c6ab954fb3cdd4976eeb8c2fa7", "16e1aaa65a1d50c6ab954fb3cdd4976eeb8c2fa7",
        "1bad795043984f85efcec2edda0b8e1c1c95b01496146edbe7afd98a5c4eb906", 689,
        "caa32c542c04fae4f6fa017c3a3314edc1e55f075c8193507e81dc5be5ab0d05"),
}


def variant_reference(variant, version, css, base, source):
    from oscam_upstream_replay import R12081
    require(base == R12081 and source in (EMU, None) and version == 802, "r12081 / EMU")
    if variant == "standard":
        require(source == EMU and css is None, "standard")
        return VARIANTS[variant]
    require(variant == "speedy-802", "Speedy EMU 802")
    return VARIANTS["mirror-802" if source == EMU else variant]


def check_variant_output(run, tree, variant, version, css, base, source):
    ref = variant_reference(variant, version, css, base, source)
    entries = run("ls-tree", "-rz", tree).split(b"\0")
    styles = [e for e in entries if e.endswith(b"\twebif/include/css.css")]
    require(len(styles) == 1 and styles[0].startswith(b"100644 blob "), "CSS mode")
    entries.remove(styles[0])
    require(sha256(b"\0".join(entries)).hexdigest() == ref.layout, "layout")
    if css is None:
        require(tree == ref.target, "target")
    else:
        require(run("show", tree + ":webif/include/css.css") == css, "CSS")


def check_variant_files(files, variant, version, css, base, source):
    ref = variant_reference(variant, version, css, base, source)
    style = "webif/include/css.css"
    require(style in files, "CSS")
    mode, data = files[style]
    require(mode == "100644" and (data == css if css is not None else sha256(data).hexdigest() ==
            "2a21c8c3031edfe97288c7505c249fb2d9ecd6f4b1021a21b8daada818a72e46"), "CSS")
    inventory = b"".join(name.encode() + b"\0" + mode.encode() + sha256(data).digest()
                         for name, (mode, data) in sorted(files.items()) if name != style)
    require(len(files) == ref.count and sha256(inventory).hexdigest() == ref.inventory, "SHA-256")
