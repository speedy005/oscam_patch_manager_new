"""Verified OSCam upstream source integration."""

from hashlib import sha256
import os
from pathlib import Path
import re
import subprocess
import tempfile


from git_compat import machine_git_env


class IntegrationError(RuntimeError):
    pass


class NoCommonHistoryError(IntegrationError):
    """Only Git exit 1 with no merge base permits checking a separate reference."""


class IntegrationConflictError(IntegrationError):
    def __init__(self, message, *, merge_base, emu_commit, stream_commit):
        super().__init__(message)
        self.merge_base = merge_base
        self.emu_commit = emu_commit
        self.stream_commit = stream_commit


EMU_VERSIONS = (802, 803)
DEFAULT_EMU_VERSION = 803
ADDON_DIR = Path(__file__).resolve().with_name("oscam_patch_addons")
CORE_ADDONS = ("oscam-emu-803.patch", "oscam-cccam-emu.patch")
FOLLOWUP_ADDONS = (
    "oscam-cccam-webif.patch",
    "oscam-cccam-ecm-logging.patch",
    "oscam-cccam-webif-icon.patch",
)
R12049_WEBIF = "c463a04abe693dfd1712bf52b6409ed59d1f80fd"
R12049_WEBIF_STAGES = (
    "100644 d8082c2ed6defad053be4e5358c69d09f04cfcd7 1\tmodule-webif.c",
    "100644 bbdbfff2228a263ea3ca51b01e3092fb64f80013 2\tmodule-webif.c",
    "100644 a400a5ee8dc9da832eb8f05f9c89db4251bc96d3 3\tmodule-webif.c",
)
# SHA256 of the Git index entries for every path modified by the five add-ons.
R12049_ADDON_STATE = {
    802: "86135c279dbf1f1633cd2e1c363aedbb1212c5d567fa41e84235a22dd13288ea",
    803: "670be09d0d516d905e6fda19e5ae43830e68c5516904c2c768428a7141aacae2",
}
R12064_WEBIF_PREIMAGE = "cac9bac4dacbaab844069b0c4d299ad9c8146b89"
R12064_WEBIF = "cb2978ce8237f854471e263444140744ce794101"
R12064_WEBIF_STAGES = (
    *R12049_WEBIF_STAGES[:2],
    f"100644 {R12064_WEBIF_PREIMAGE} 3\tmodule-webif.c",
)
R12064_ADDON_STATE = {
    802: "33dcfbca180a75799419e5cd0913962da9dfba2fc1fdea252a026dbe9f0aa92e",
    803: "5d8a248128466942ef453a4d06571d3263e39925622f63c9f200ca8504d2b579",
}
R12073_ADDON_STATE = {
    802: "114ba60e42a8d6254ea7bd1194af4e479e051b7b6ef0682e20a9d2b6c270b65b",
    803: "253cbaa57e36f6c0da0956e3260b79c2ab703965c91660312945a1cecc44aeb0",
}
R12073_STAGES = (
    '100644 d8082c2ed6defad053be4e5358c69d09f04cfcd7 1\tmodule-webif.c',
    '100644 bbdbfff2228a263ea3ca51b01e3092fb64f80013 2\tmodule-webif.c',
    '100644 40efffc38c6fe5b22ba2173fed8c5c7091a546c6 3\tmodule-webif.c',
    '100644 c2c14e43319fccffac24c4554c06269b4c303d8f 1\toscam-config.h',
    '100644 d70378754de296e165286f793d95e3936a449353 2\toscam-config.h',
    '100644 e988b80e364b1f56db2134d8f4bb8d39652683dd 3\toscam-config.h',
    '100644 e22bf1753f8086b19f9cfaaad17ad4eb3bcbd7f2 1\toscam.c',
    '100644 d89d0a9e31ae26c5733f7287f216eddbcb07fb7c 2\toscam.c',
    '100644 5caf71f2fd4580bb486ac2101e580ba42e706ded 3\toscam.c',
)
R12073_FILES = {
    "module-webif.c": ("40efffc38c6fe5b22ba2173fed8c5c7091a546c6", "ceaf9879ede0ce90855b59d878c99adcbe669a30"),
    "oscam-config.h": ("e988b80e364b1f56db2134d8f4bb8d39652683dd", "f2c358be10a7051b23aba7bd164a2d494b7ba69d"),
    "oscam.c": ("5caf71f2fd4580bb486ac2101e580ba42e706ded", "099964cac8cba70797adfb31734a106a4387c7bd"),
}
REVIEWED_WEBIF = {
    R12073_FILES["module-webif.c"][0]: R12073_FILES["module-webif.c"][1],
    "a400a5ee8dc9da832eb8f05f9c89db4251bc96d3": R12049_WEBIF,
    R12064_WEBIF_PREIMAGE: R12064_WEBIF,
}
# Both complete source trees were reproduced independently from the verified
# OSCam base, the older EMU master and the existing signed r12073 rules.
_VERIFIED_BRANCH_BASE = "a58b3800edc342b9982127b678c325cbde5b0d2f"
_VERIFIED_BRANCH_TREES = {
    "22ccbf7d8b9f1a5c576d1940d0baeb74a4445bac": "eb8af165f0e7fefd6791b863b32f5aa3b7a5be81",
    "916db3e586fd3ead3f9995602aca60abbffffea9": "902cf2a1a1cbf18a3de77f399bc304a03d01206b",
}
OSCAM_UPSTREAMS = (
    "https://git.streamboard.tv/common/oscam.git",
    "https://github.com/speedy005/oscam-git.git",
)


def stream_master(run, url, *, selected=None, language="en"):
    """Read the selected upstream's master, independent of other cached branches."""
    from patch_automation_text import message

    ref = "refs/heads/master"
    run(["fetch", "--no-tags", "--no-recurse-submodules", "--refmap=", url, ref])
    tip = run(["rev-parse", "--verify", "FETCH_HEAD^{commit}"])
    remote = run(["ls-remote", "--exit-code", "--refs", url, ref])
    if not re.fullmatch("[0-9a-f]{40}", tip) or remote.split() != [tip, ref]:
        raise IntegrationError(message(language, "changed"))
    if selected is not None and (
            not re.fullmatch("[0-9a-f]{40}", selected) or
            run(["merge-base", "--all", tip, selected], check=False) != selected):
        raise IntegrationError(message(language, "outside_master") + " " + selected + " / master " + tip)
    return tip


def resolve_current_oscam_base(repo_dir, git="git", log=None, *, environment=None, require_agreement=False):
    """Compare both live HEADs before selecting the newest real OSCam source."""
    env = dict(os.environ if environment is None else environment, GIT_TERMINAL_PROMPT="0", LC_ALL="C")

    def run(*args, timeout=60, check=True):
        try:
            result = subprocess.run(
                [git, *args], cwd=repo_dir, env=env, capture_output=True,
                encoding="utf-8", errors="replace", timeout=timeout,
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise IntegrationError(f"Cannot verify OSCam upstream: {exc}") from exc
        if check and result.returncode:
            raise IntegrationError(f"Cannot verify OSCam upstream: {result.stderr.strip()}")
        return result

    heads = []
    for url in OSCAM_UPSTREAMS:
        advertised = run("ls-remote", "--exit-code", url, "HEAD", timeout=20).stdout.strip()
        heads_for_url = re.findall(r"(?m)^([0-9a-f]{40})\tHEAD$", advertised)
        if len(heads_for_url) != 1:
            raise IntegrationError(f"No unique OSCam HEAD from {url}.")
        sha = heads_for_url[0]
        if run("cat-file", "-e", f"{sha}^{{commit}}", check=False).returncode:
            run("fetch", "--no-tags", "--no-recurse-submodules", url, sha)
        if run("rev-parse", "--verify", f"{sha}^{{commit}}").stdout.strip() != sha:
            raise IntegrationError(f"Invalid OSCam commit from {url}: {sha}.")
        heads.append(sha)
        if log:
            log(f"[OSCam] {url} HEAD: {sha}")

    def is_ancestor(older, newer):
        result = run("merge-base", "--is-ancestor", older, newer, check=False)
        if result.returncode not in (0, 1):
            raise IntegrationError(f"Cannot verify OSCam ancestry: {result.stderr.strip()}")
        return result.returncode == 0

    if heads[0] == heads[1] or is_ancestor(heads[1], heads[0]):
        index = 0
    elif is_ancestor(heads[0], heads[1]):
        index = 1
    else:
        raise IntegrationError(f"OSCam upstream histories diverged: {heads[0]} / {heads[1]}.")

    # Preserve strict agreement on reviewed bases. Lag is not a fork.
    from oscam_replay_pins import PINS
    if heads[0] != heads[1] and (require_agreement or any(head in PINS for head in heads)):
        raise IntegrationError("OSCam upstream sync pending: " + " / ".join(heads))
    history = run("rev-list", "--first-parent", heads[index]).stdout.splitlines()
    for candidate in history:
        if all(run("cat-file", "-e", f"{candidate}:{filename}", check=False).returncode == 0
               for filename in ("module-webif.c", "globals.h")):
            if log:
                log(f"[OSCam] Verified source base: {candidate}")
            return candidate, OSCAM_UPSTREAMS[index]
    raise IntegrationError("No verifiable OSCam source commit upstream.")


def configured_emu_version(value):
    return 802 if str(value) == "802" else DEFAULT_EMU_VERSION


class EmuVersionError(IntegrationError):
    def __init__(self, source_version, target_version):
        self.source_version = source_version
        self.target_version = target_version
        super().__init__(f"Cannot verify EMU {source_version} as a source for EMU {target_version}.")


def _read_verified_addons(run, version):
    accepted = {state[version] for state in (R12049_ADDON_STATE, R12064_ADDON_STATE, R12073_ADDON_STATE) if version in state}
    if not accepted:
        return False
    names = set()
    for name in (*CORE_ADDONS, *FOLLOWUP_ADDONS):
        diff = (ADDON_DIR / name).read_bytes()
        paths = re.findall(rb"(?m)^diff --git a/(\S+) b/\1\r?$", diff)
        if len(paths) != diff.count(b"diff --git "):
            return False
        names.update(path.decode("utf-8") for path in paths)
    entries = run("ls-files", "--stage", "-z", "--", *sorted(names)).stdout
    digest = sha256(entries).hexdigest()
    if digest in accepted:
        return True
    if entries.count(b"\0") == len(names):
        from conflict_rules import verified_signed_addon_state
        from signed_updates import RELEASE_PUBLIC_KEY

        try:
            if verified_signed_addon_state(ADDON_DIR.parent, RELEASE_PUBLIC_KEY, version, digest):
                return True
        except Exception as error:
            raise IntegrationError("Signed add-on state verification failed.") from error

    # CS_VERSION is metadata and the patch generator sets it from the
    # verified upstream base. Every other byte and mode stays in the check.
    globals_entry = re.search(rb"(?:^|\0)100644 ([0-9a-f]{40}) 0\tglobals\.h\0", entries)
    if globals_entry is None:
        return False
    content = run("show", ":globals.h").stdout
    version_pattern = rb'(?m)^(#define[ \t]+CS_VERSION[ \t]+")[0-9]+\.[0-9]+\.[0-9]+-[0-9]+(")[ \t]*(?=\r?$)'
    version_matches = list(re.finditer(version_pattern, content))
    if len(version_matches) != 1:
        return False
    match = version_matches[0]
    for reference, state in ((b"2.26.12-12049", R12049_ADDON_STATE),
                             (b"2.26.12-12064", R12064_ADDON_STATE)):
        start = match.end(1)
        end = match.start(2)
        normalized = content[:start] + reference + content[end:]
        blob = run("hash-object", "--stdin", data=normalized).stdout.strip()
        start, end = globals_entry.span(1)
        if sha256(entries[:start] + blob + entries[end:]).hexdigest() == state.get(version):
            return True
    return False


def tvcas_delta(emu_patch):
    """Only the verified TVCAS/Conax changes, retaining logging and mutex fixes."""
    from oscam_r12076 import ADDONS
    import oscam_mirror as mirror
    data = Path(emu_patch).read_bytes()
    mirror.require(sha256(data).hexdigest() == ADDONS[Path(emu_patch).name], "SHA-256")
    keep = (b"@@ -228,", b"@@ -258,", b"@@ -799,", b"@@ -39,", b"@@ -732,", b"@@ -749,")
    removal = b"".join(part for part in re.split(rb"(?m)(?=^@@ |^diff --git )", data)
                       if not part.startswith(keep))
    mirror.require(sha256(removal).hexdigest() ==
                   "414a50ce29fa589c6944fd67f4da32897c9afb9d7726c0c7204b47303d04b07a", "TVCAS")
    return removal


def integrate_addons(repo_dir, tree, git="git", *, emu_version=None, auto_fix=True, source_commits=None, origin=None, variant=None):
    """Apply the local source additions without touching a checkout or its index."""
    from patch_plan import PATCH_CHOICES
    if variant not in PATCH_CHOICES or emu_version != 802:
        raise IntegrationError("Only the Standard variant with EMU 802 is approved for add-on integration.")
    addons = ADDON_DIR
    header = "module-emulator-osemu.h"
    emu_patch = str(addons / "oscam-emu-803.patch")
    pattern = rb"(?m)^([ \t]*#[ \t]*define[ \t]+EMU_VERSION[ \t]+)(\d+)(?=[ \t\r]*$)"
    if emu_version is not None and emu_version not in EMU_VERSIONS:
        raise ValueError(f"Unsupported EMU selection: {emu_version}")

    with tempfile.TemporaryDirectory(prefix="oscam-addon-index-") as directory:
        env = dict(os.environ, GIT_INDEX_FILE=os.path.join(directory, "index"),
                   GIT_NO_REPLACE_OBJECTS="1")

        def run(*args, data=None, check=True):
            result = subprocess.run(
                [git, *args], cwd=repo_dir, env=env, input=data,
                capture_output=True, timeout=1200
            )
            if check and result.returncode:
                details = (result.stdout + result.stderr).decode("utf-8", "replace")
                raise IntegrationError(f"{' '.join(args)}\n{details}")
            return result

        def apply_addon(path):
            data = Path(path).read_bytes()
            if scoped and sha256(data).hexdigest() != ADDONS[Path(path).name]:
                raise IntegrationError("Changed mirror add-on: " + Path(path).name)
            args = ("apply", "--cached", "--3way", "--whitespace=nowarn", "-")
            attempt = run(*args, data=data, check=False)
            if attempt.returncode == 0:
                return
            details = (attempt.stdout + attempt.stderr).decode("utf-8", "replace")
            if auto_fix and attempt.returncode == 1 and not re.search(r"(?m)^(?:error|fatal):", details):
                from conflict_rules import resolve_signed_addon_conflict
                from signed_updates import RELEASE_PUBLIC_KEY

                def checked(*args, data=None):
                    return run(*args, data=data).stdout.decode("utf-8").rstrip("\n")

                try:
                    resolved = resolve_signed_addon_conflict(
                        checked, ADDON_DIR.parent, RELEASE_PUBLIC_KEY, Path(path).name, data,
                        repo=repo_dir, git=git, source_commits=source_commits, integrated_tree=tree, origin=origin
                    )
                except Exception as error:
                    raise IntegrationError(
                        "Signed add-on conflict rule verification or application failed: "
                        + Path(path).name
                    ) from error
                if resolved:
                    return
            stages = run("ls-files", "--unmerged").stdout.decode("utf-8", "replace")
            raise IntegrationError("Add-on integration failed: " + Path(path).name + "\n" + details + stages)

        # Full-index patches can be merged even after the upstream history
        # that contained their preimages has been replaced or pruned.
        import oscam_mirror as mirror
        scoped = source_commits == (mirror.EMU, mirror.BASE)
        if tree == mirror.SCOPE["integrated_tree"] and not scoped:
            raise IntegrationError("Cannot verify exact provenance: mirror")
        if variant == "standard":
            import oscam_upstream_replay as replay
            if (source_commits != (mirror.EMU, replay.R12081) or auto_fix is not True
                    or tree != replay.PINS[replay.R12081]["mirror"]["integrated"] or emu_version != 802):
                raise IntegrationError("r12081 / oscam-mirror / AutoFix")
            try:
                pins = replay.validate(repo_dir, git, source_commits, origin)
                replay.resources(addons)
                mirror.require(tree == pins["integrated"], "r12081")
                run("read-tree", tree)
                mirror.require(run("write-tree").stdout.decode().strip() == tree, "r12081")
                # The signed mirror merge references an unavailable API argument
                # in the HTML-only reader form. Change only that checkbox.
                name = "module-webif.c"
                data = run("show", ":" + name).stdout
                form = data.index(b"static char *send_oscam_reader_config(")
                start = data.index(b"\t// Date-coded BISS keys\n", form)
                start = data.index(b"\n", start) + 1
                end = data.index(b"#endif", start)
                replacement = (b'\ttpl_addVar(vars, TPLADD, "EMUDATECODEDENABLED", '
                               b'rdr->emu_datecodedenabled == 1 ? "checked" : "");\n')
                blob = run("hash-object", "-w", "--stdin", data=data[:start] + replacement + data[end:])
                mirror.require(blob.stdout.decode().strip() == mirror.STANDARD_WEBIF, name)
                run("update-index", "--cacheinfo", f"100644,{mirror.STANDARD_WEBIF},{name}")
                result = run("write-tree").stdout.decode().strip()
                mirror.require(result == mirror.VARIANTS["standard"].integration, "r12081 / WebIF")
                return result
            except (ValueError, KeyError, TypeError, OSError, subprocess.SubprocessError) as exc:
                raise IntegrationError("r12081 / oscam-mirror / " + str(exc)) from exc

        reduced = variant == "speedy-802"
        if reduced:
            import oscam_upstream_replay as replay
            if not (source_commits and source_commits[1] == replay.R12081 and emu_version == 802 and auto_fix is True):
                raise IntegrationError("r12081 / EMU 802 / AutoFix")
        pack = (addons / "preimages.pack").read_bytes()
        if scoped and (not auto_fix or sha256(pack).hexdigest() != mirror.PREIMAGES):
            raise IntegrationError("Cannot verify exact provenance: mirror preimages")
        run("unpack-objects", "-q", data=pack)
        run("read-tree", tree)
        content = run("show", ":" + header).stdout
        versions = list(re.finditer(pattern, content))
        if len(versions) != 1 or int(versions[0][2]) < 802:
            raise IntegrationError("Unsupported or ambiguous EMU_VERSION.")
        source_version = int(versions[0][2])
        target_version = emu_version or max(source_version, DEFAULT_EMU_VERSION)
        if emu_version is not None and source_version not in EMU_VERSIONS:
            raise EmuVersionError(source_version, target_version)
        # A reviewed post-merge state contains all five add-ons, with upstream
        # changes overlapping their older diffs. Verify every affected blob.
        from oscam_r12076 import ADDONS, BASE, MERGED, check_source
        import oscam_upstream_replay as replay
        if source_commits and (source_commits[1] in replay.BETWEEN or source_commits[1] == replay.R12081
                               or replay.applicable(*source_commits)):
            try:
                full = replay.addons(repo_dir, git, source_commits, origin, tree, source_version,
                                     target_version, addons, auto_fix, run)
                if not reduced:
                    return full
                removal = tvcas_delta(emu_patch)
                run("apply", "--cached", "--reverse", "--whitespace=nowarn", "-", data=removal)
                result = run("write-tree").stdout.decode().strip()
                profile = mirror.variant_reference(variant, 802, None, source_commits[1],
                                                   mirror.EMU if source_commits[0] == mirror.EMU else None)
                mirror.require(result == profile.integration, "Speedy EMU 802")
                return result
            except (ValueError, KeyError, TypeError, OSError, subprocess.SubprocessError) as exc:
                raise IntegrationError("Cannot verify exact provenance: " + str(exc)) from exc
        if scoped:
            try:
                paths = mirror.check_inputs(repo_dir, git, source_commits, origin, tree,
                                            source_version, target_version, addons, run)
            except (ValueError, OSError, TypeError, KeyError, subprocess.SubprocessError) as exc:
                raise IntegrationError("Cannot verify exact provenance: mirror") from exc
        elif tree in MERGED.values() or (source_commits and BASE in source_commits):
            try:
                check_source(run, tree, source_version, target_version, source_commits, origin, addons)
            except (ValueError, OSError, TypeError, KeyError) as exc:
                raise IntegrationError("Cannot verify exact provenance: " + str(exc)) from exc
            # The exact clean merge already contains all five verified add-ons.
            return tree
        if scoped:
            # The exact mirror source requires the entire ordered chain, no auto-detection.
            for name in (*CORE_ADDONS, *FOLLOWUP_ADDONS):
                apply_addon(addons / name)
                if run("write-tree").stdout.decode().strip() != mirror.STEPS[name]:
                    raise IntegrationError("Unexpected mirror add-on tree: " + name)
            verified_port = True
        else:
            verified_port = _read_verified_addons(run, source_version)
        if source_version == 803 and target_version == 802 and not verified_port:
            # The bundled port is based on 802. Check its complete emulator
            # change before switching an already integrated source to 802.
            if run("apply", "--cached", "--reverse", "--check",
                   "--include=module-emulator*", emu_patch, check=False).returncode:
                raise EmuVersionError(source_version, target_version)
        if not verified_port:
            # Peel off follow-ups so already integrated CCcam hunks can be recognized.
            for name in reversed(FOLLOWUP_ADDONS):
                patch = str(addons / name)
                if run("apply", "--cached", "--reverse", "--check", patch,
                       check=False).returncode == 0:
                    run("apply", "--cached", "--reverse", patch)
            for name in CORE_ADDONS:
                patch = str(addons / name)
                if run("apply", "--cached", "--reverse", "--check", patch,
                       check=False).returncode == 0:
                    continue
                apply_addon(patch)
            for name in FOLLOWUP_ADDONS:
                apply_addon(str(addons / name))

        content = run("show", ":" + header).stdout
        versions = list(re.finditer(pattern, content))
        if len(versions) != 1 or int(versions[0][2]) != source_version:
            raise IntegrationError("Unexpected EMU_VERSION after integration.")
        if source_version != target_version:
            start, end = versions[0].span(2)
            content = content[:start] + str(target_version).encode("ascii") + content[end:]
            blob = run("hash-object", "-w", "--stdin", data=content).stdout.decode().strip()
            mode = run("ls-files", "--stage", "--", header).stdout.split()[0].decode()
            run("update-index", "--cacheinfo", f"{mode},{blob},{header}")

        result = run("write-tree").stdout.decode().strip()
        if scoped:
            try:
                mirror.check_result(run, paths, result, target_version)
            except ValueError as exc:
                raise IntegrationError(str(exc)) from exc
        return result


def _conflict_tree(merge, stages):
    lines = merge.stdout.splitlines()
    if (merge.returncode != 1 or not lines or not re.fullmatch(r"[a-f0-9]{40}", lines[0])
            or tuple(lines[1:1 + len(stages)]) != stages or lines[1 + len(stages):2 + len(stages)] != [""]):
        return None
    return lines[0]


def _resolve_r12049_webif(repo_dir, git, merge, stream_commit, emu_commit):
    tree = _conflict_tree(merge, R12049_WEBIF_STAGES)
    if tree is None:
        return None

    with tempfile.TemporaryDirectory(prefix="oscam-r12049-index-") as directory:
        env = dict(os.environ, GIT_INDEX_FILE=os.path.join(directory, "index"))

        def run(*args, data=None):
            result = subprocess.run(
                [git, *args], cwd=repo_dir, env=env, input=data, capture_output=True, timeout=60
            )
            if result.returncode:
                raise IntegrationError(result.stderr.decode("utf-8", "replace"))
            return result.stdout

        name = "module-webif.c"
        unmerged = run("show", f"{tree}:{name}")
        for marker, label in ((b"<<<<<<< " + emu_commit.encode(), b"<<<<<<< EMU"),
                              (b">>>>>>> " + stream_commit.encode(), b">>>>>>> OSCam")):
            if unmerged.count(b"\n" + marker + b"\n") != 2:
                raise IntegrationError("Unexpected markers in the reviewed r12049 conflict.")
            unmerged = unmerged.replace(b"\n" + marker + b"\n", b"\n" + label + b"\n")
        blob = run("hash-object", "-w", "--stdin", data=unmerged).decode().strip()
        run("read-tree", tree)
        run("update-index", "--cacheinfo", f"100644,{blob},{name}")
        run("apply", "--cached", f"--include={name}", "--", str(ADDON_DIR / "oscam-r12049-webif-resolution.patch"))
        if run("rev-parse", ":" + name).decode().strip() != R12049_WEBIF:
            raise IntegrationError("The reviewed r12049 WebIF resolution did not match the expected blob.")
        return run("write-tree").decode().strip()


def _resolve_r12064_webif(repo_dir, git, merge):
    tree = _conflict_tree(merge, R12064_WEBIF_STAGES)
    if tree is None:
        return None

    with tempfile.TemporaryDirectory(prefix="oscam-r12064-index-") as directory:
        env = dict(os.environ, GIT_INDEX_FILE=os.path.join(directory, "index"))

        def run(*args):
            result = subprocess.run(
                [git, *args], cwd=repo_dir, env=env, capture_output=True, timeout=60
            )
            if result.returncode:
                raise IntegrationError(result.stderr.decode("utf-8", "replace"))
            return result.stdout.decode("ascii").strip()

        # Keep every other merged path. Apply the reviewed EMU additions to
        # the verified new upstream blob for this one conflicted file.
        name = "module-webif.c"
        run("read-tree", tree)
        run("update-index", "--cacheinfo", f"100644,{R12064_WEBIF_PREIMAGE},{name}")
        run("apply", "--cached", f"--include={name}", "--",
            str(ADDON_DIR / "oscam-r12064-webif-resolution.patch"))
        if run("rev-parse", ":" + name) != R12064_WEBIF:
            raise IntegrationError("The reviewed r12064 WebIF resolution did not match the expected blob.")
        return run("write-tree")


def _resolve_r12073(repo_dir, git, merge):
    tree = _conflict_tree(merge, R12073_STAGES)
    if tree is None:
        return None

    with tempfile.TemporaryDirectory(prefix="oscam-r12073-index-") as directory:
        env = dict(os.environ, GIT_INDEX_FILE=os.path.join(directory, "index"))

        def run(*args):
            result = subprocess.run(
                [git, *args], cwd=repo_dir, env=env, capture_output=True, timeout=60
            )
            if result.returncode:
                raise IntegrationError(result.stderr.decode("utf-8", "replace"))
            return result.stdout.decode("ascii").strip()

        run("read-tree", tree)
        for name, (preimage, _) in R12073_FILES.items():
            run("update-index", "--cacheinfo", f"100644,{preimage},{name}")
        run("apply", "--cached", *(f"--include={name}" for name in R12073_FILES),
            "--", str(ADDON_DIR / "oscam-r12073-resolution.patch"))
        for name, (_, expected) in R12073_FILES.items():
            if run("ls-files", "--stage", "--", name) != f"100644 {expected} 0\t{name}":
                raise IntegrationError(f"Unexpected result of the reviewed r12073 conflict resolution: {name}")
        return run("write-tree")


def integrate_source(repo_dir, stream_commit, emu_commit, git="git", *, auto_fix=True, origin=None):
    """Existing product integration, including the reviewed historical snapshots."""
    return _integrate_source(repo_dir, stream_commit, emu_commit, git, auto_fix, origin,
                             historical=True)


def integrate_standard_source(repo_dir, stream_commit, emu_commit, git, *, auto_fix, origin):
    """Manual renewal uses exact Git provenance and signed conflict rules only."""
    return _integrate_source(repo_dir, stream_commit, emu_commit, git, auto_fix, origin,
                             historical=False)


def _integrate_source(repo_dir, stream_commit, emu_commit, git, auto_fix, origin, *, historical):
    def run(*args):
        return subprocess.run(
            [git, *args],
            cwd=repo_dir,
            env=machine_git_env(),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=1200
        )

    for commit in (stream_commit, emu_commit):
        if not re.fullmatch(r"[0-9a-f]{40}", commit):
            raise IntegrationError("Invalid commit SHA.")

        result = run("rev-parse", "--verify", commit + "^{commit}")
        if result.returncode or result.stdout.strip() != commit:
            raise IntegrationError("Commit verification failed: " + commit)

    ancestry = run(
        "merge-base", "--is-ancestor", stream_commit, emu_commit
    )

    if ancestry.returncode == 0:
        integration_commit = emu_commit
        while True:
            parents = run("show", "-s", "--format=%P", integration_commit)
            if parents.returncode:
                raise IntegrationError("Cannot verify EMU ancestry.")
            parent_list = parents.stdout.strip().split()
            if len(parent_list) != 1 or parent_list[0] == stream_commit:
                break

            parent = parent_list[0]
            changes = run(
                "diff-tree", "--no-commit-id", "--name-only", "--no-renames",
                "--ignore-submodules=none", "-r", "-z", parent, integration_commit
            )
            if changes.returncode:
                raise IntegrationError("Cannot verify changes after EMU integration.")
            paths = changes.stdout.rstrip("\0").split("\0") if changes.stdout else []
            if not paths or any(
                not re.fullmatch(r"\.github/workflows/[^/]+\.ya?ml", path) for path in paths
            ):
                break
            # Only workflow-only single-parent commits may follow the proof.
            # The resulting target tree is still the exact selected EMU commit.
            integration_commit = parent

        verified_base = None

        uploaded = {}
        if historical:
            from oscam_replay_pins import PINS, R12081
            uploaded = dict(PINS[R12081]["sources"].values())
            if stream_commit == R12081 and emu_commit not in uploaded:
                raise IntegrationError("Unverified r12081 EMU snapshot: " + emu_commit)
        if historical and integration_commit in uploaded:
            # Do not infer the base from the parent of the uploaded OSCam snapshot.
            trailer = run("show", "-s", "--format=%(trailers:key=OSCam-Base,valueonly)", integration_commit)
            snapshot = run("rev-parse", integration_commit + "^{tree}")
            if (integration_commit == emu_commit and len(parent_list) == 2
                    and parent_list[1] == stream_commit == R12081
                    and not trailer.returncode and trailer.stdout.strip() == R12081
                    and not snapshot.returncode and snapshot.stdout.strip() == uploaded[integration_commit]):
                verified_base = stream_commit
        elif historical and integration_commit in _VERIFIED_BRANCH_TREES:
            # The uploader records the OSCam base as its second parent. Its
            # parent is never an alternate valid base for these snapshots.
            if len(parent_list) == 2 and parent_list[1] == stream_commit == _VERIFIED_BRANCH_BASE:
                snapshot_tree = run("rev-parse", integration_commit + "^{tree}")
                if (snapshot_tree.returncode == 0
                        and snapshot_tree.stdout.strip() == _VERIFIED_BRANCH_TREES[integration_commit]):
                    verified_base = stream_commit
        elif parent_list == [stream_commit]:
            verified_base = stream_commit
        elif len(parent_list) == 2:
            recorded_base = run("show", "-s", "--format=%(trailers:key=OSCam-Base,valueonly)", integration_commit)
            if recorded_base.returncode or recorded_base.stdout.strip() not in ("", stream_commit):
                raise IntegrationError("Cannot verify exact provenance. The recorded OSCam base differs from the requested base.")
            patch_parent = run(
                "show", "-s", "--format=%P", parent_list[1]
            )
            if patch_parent.returncode == 0:
                patch_bases = patch_parent.stdout.strip().split()
                if len(patch_bases) == 1:
                    verified_base = patch_bases[0]

        if verified_base != stream_commit:
            raise IntegrationError(
                "Selected OSCam revision is older than the integrated "
                "revision, or its exact provenance cannot be verified."
            )

        result = run("rev-parse", emu_commit + "^{tree}")

        if result.returncode:
            raise IntegrationError(result.stderr)

        return {
            "tree": result.stdout.strip(),
            "base": stream_commit,
            "mode": "already-integrated"
        }

    if ancestry.returncode != 1:
        raise IntegrationError(ancestry.stderr)

    base = run("merge-base", "--all", stream_commit, emu_commit)

    if base.returncode == 1 and not base.stdout.strip() and not base.stderr.strip():
        raise NoCommonHistoryError(
            "No verified common history. "
            "An explicit source reference is required."
        )

    if base.returncode:
        raise IntegrationError("Git merge-base failed:\n" + base.stderr + base.stdout)
    bases = base.stdout.splitlines()

    if len(bases) != 1 or not re.fullmatch(r"[0-9a-f]{40}", bases[0]):
        raise IntegrationError("Ambiguous common source base.")

    merged = run(
        "-c", "merge.conflictStyle=merge", "merge-tree", "--write-tree", emu_commit, stream_commit
    )

    if merged.returncode not in (0, 1):
        raise IntegrationError("Git merge preparation failed:\n" + merged.stderr)
    if merged.returncode == 1:
        context = dict(merge_base=bases[0], emu_commit=emu_commit, stream_commit=stream_commit)
        if not auto_fix:
            raise IntegrationConflictError("Conflict resolution is disabled.\n" + merged.stdout, **context)
        from conflict_rules import resolve_signed_conflict
        from signed_updates import RELEASE_PUBLIC_KEY

        import oscam_mirror as mirror
        scoped = historical and (emu_commit, stream_commit) == (mirror.EMU, mirror.BASE)
        try:
            if scoped:
                mirror.check_merge(repo_dir, git, (emu_commit, stream_commit), origin, merged)
            import oscam_upstream_replay as replay
            if historical and replay.applicable(emu_commit, stream_commit):
                tree = replay.resolve(repo_dir, git, (emu_commit, stream_commit), origin, merged, ADDON_DIR)
            else:
                tree = resolve_signed_conflict(
                    merged, repo_dir, git, ADDON_DIR.parent, RELEASE_PUBLIC_KEY, _conflict_tree,
                    source_commits=(emu_commit, stream_commit), origin=origin
                )
            if scoped and tree is not None and tree != mirror.SCOPE["integrated_tree"]:
                raise ValueError("Unexpected mirror merge")
        except Exception as error:
            raise IntegrationConflictError("Signed conflict rule verification or application failed.", **context) from error
        if (not historical or scoped) and tree is None:
            raise IntegrationConflictError("Source integration failed:\n" + merged.stdout, **context)
        if tree is None:
            tree = _resolve_r12049_webif(repo_dir, git, merged, stream_commit, emu_commit)
        if tree is None:
            tree = _resolve_r12064_webif(repo_dir, git, merged)
        if tree is None:
            tree = _resolve_r12073(repo_dir, git, merged)
        if tree is None:
            raise IntegrationConflictError(
                "Source integration failed:\n" + merged.stdout + merged.stderr, **context
            )
    else:
        tree = merged.stdout.splitlines()[0].strip()

    if not re.fullmatch(r"[0-9a-f]{40}", tree):
        raise IntegrationError("Invalid integrated tree.")

    verified = run("cat-file", "-t", tree)

    if verified.returncode or verified.stdout.strip() != "tree":
        raise IntegrationError("Integrated tree verification failed.")

    return {
        "tree": tree,
        "base": bases[0],
        "mode": "three-way-merge",
        "conflict_resolved": merged.returncode == 1
    }


def integrate_with_reference(
    repo_dir,
    stream_commit,
    emu_commit,
    reference_emu_commit,
    verified_emu_commit,
    git="git",
    *,
    auto_fix=True,
):
    """Integrate using an explicitly approved source reference."""

    def run(*args):
        result = subprocess.run(
            [git, *args],
            cwd=repo_dir,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=1200
        )
        if result.returncode:
            raise IntegrationError(
                result.stdout + result.stderr
            )
        return result.stdout.strip()

    for commit in (
        stream_commit,
        emu_commit,
        reference_emu_commit,
        verified_emu_commit
    ):
        if not re.fullmatch(r"[0-9a-f]{40}", commit):
            raise IntegrationError("Invalid reference commit SHA.")

        if run("rev-parse", "--verify", commit + "^{commit}") != commit:
            raise IntegrationError("Reference verification failed.")

    if emu_commit != verified_emu_commit:
        raise IntegrationError(
            "Selected EMU commit does not match the approved reference."
        )

    upstream = integrate_source(
        repo_dir,
        stream_commit,
        reference_emu_commit,
        git=git,
        auto_fix=auto_fix,
    )

    # Git 2.40 requires commit operands for this merge mode. Give the
    # already verified tree a local commit object without moving any ref.
    integrated_tree = upstream["tree"]
    if (not re.fullmatch(r"[0-9a-f]{40}", integrated_tree)
            or run("cat-file", "-t", integrated_tree) != "tree"):
        raise IntegrationError("Invalid reference integration tree.")

    merge_input = run(
        "-c", "user.name=OSCam Patch Manager",
        "-c", "user.email=integration@example.invalid",
        "-c", "commit.gpgSign=false",
        "commit-tree", integrated_tree, "-p", reference_emu_commit,
        "-m", "Prepare verified OSCam reference merge",
    )
    if (not re.fullmatch(r"[0-9a-f]{40}", merge_input)
            or run("show", "-s", "--format=%T %P", merge_input)
            != f"{integrated_tree} {reference_emu_commit}"):
        raise IntegrationError("Reference merge input verification failed.")

    merged = subprocess.run(
        [git, "merge-tree", "--write-tree", "--allow-unrelated-histories",
         "--merge-base=" + reference_emu_commit, emu_commit, merge_input],
        env=machine_git_env(),
        cwd=repo_dir, capture_output=True, text=True, encoding="utf-8",
        errors="replace", timeout=1200
    )
    if merged.returncode == 1:
        raise IntegrationConflictError(
            "Source integration failed:\n" + merged.stdout + merged.stderr,
            merge_base=reference_emu_commit, emu_commit=emu_commit, stream_commit=stream_commit
        )
    if merged.returncode:
        raise IntegrationError(merged.stdout + merged.stderr)

    tree = merged.stdout.splitlines()[0].strip()

    if not re.fullmatch(r"[0-9a-f]{40}", tree):
        raise IntegrationError("Invalid integrated tree.")

    if run("cat-file", "-t", tree) != "tree":
        raise IntegrationError("Integrated tree verification failed.")

    return {
        "tree": tree,
        "base": upstream["base"],
        "reference": reference_emu_commit,
        "mode": "verified-reference-merge",
        "conflict_resolved": upstream.get("conflict_resolved", False)
    }
