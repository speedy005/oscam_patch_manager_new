"""Verified OSCam upstream source integration."""

import os
from pathlib import Path
import re
import subprocess
import tempfile


class IntegrationError(RuntimeError):
    pass


def integrate_addons(repo_dir, tree, git="git"):
    """Apply the local source additions without touching a checkout or its index."""
    addons = Path(__file__).resolve().with_name("oscam_patch_addons")
    header = "module-emulator-osemu.h"

    with tempfile.TemporaryDirectory(prefix="oscam-addon-index-") as directory:
        env = dict(os.environ, GIT_INDEX_FILE=os.path.join(directory, "index"))

        def run(*args, data=None, check=True):
            result = subprocess.run(
                [git, *args], cwd=repo_dir, env=env, input=data,
                capture_output=True, timeout=1200
            )
            if check and result.returncode:
                details = (result.stdout + result.stderr).decode("utf-8", "replace")
                raise IntegrationError(f"{' '.join(args)}\n{details}")
            return result

        # Full-index patches can be merged even after the upstream history
        # that contained their preimages has been replaced or pruned.
        run("unpack-objects", "-q", data=(addons / "preimages.pack").read_bytes())
        run("read-tree", tree)
        followups = (
            "oscam-cccam-webif.patch",
            "oscam-cccam-ecm-logging.patch",
            "oscam-cccam-webif-icon.patch",
        )
        # Peel off follow-ups in reverse order so the original CCcam hunks
        # can still be recognized on a tree that already includes the fixes.
        for name in reversed(followups):
            patch = str(addons / name)
            if run("apply", "--cached", "--reverse", "--check", patch,
                   check=False).returncode == 0:
                run("apply", "--cached", "--reverse", patch)
        for name in ("oscam-emu-803.patch", "oscam-cccam-emu.patch"):
            patch = addons / name
            # A source that already contains the complete change is valid.
            if run("apply", "--cached", "--reverse", "--check", str(patch),
                   check=False).returncode == 0:
                continue
            run("apply", "--cached", "--3way", "--whitespace=nowarn", str(patch))
        for name in followups:
            run("apply", "--cached", "--3way", "--whitespace=nowarn", str(addons / name))

        content = run("show", ":" + header).stdout
        pattern = rb"(?m)^(\s*#\s*define[ \t]+EMU_VERSION[ \t]+)(\d+)(?=[ \t\r]*$)"
        versions = list(re.finditer(pattern, content))
        if len(versions) != 1 or int(versions[0][2]) < 802:
            raise IntegrationError("Unsupported or ambiguous EMU_VERSION.")
        if int(versions[0][2]) == 802:
            content = re.sub(pattern, rb"\g<1>803", content)
            blob = run("hash-object", "-w", "--stdin", data=content).stdout.decode().strip()
            mode = run("ls-files", "--stage", "--", header).stdout.split()[0].decode()
            run("update-index", "--cacheinfo", f"{mode},{blob},{header}")

        return run("write-tree").stdout.decode().strip()


def integrate_source(repo_dir, stream_commit, emu_commit, git="git"):
    def run(*args):
        return subprocess.run(
            [git, *args],
            cwd=repo_dir,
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
        parents = run("show", "-s", "--format=%P", emu_commit)

        if parents.returncode:
            raise IntegrationError("Cannot verify EMU ancestry.")

        parent_list = parents.stdout.strip().split()
        verified_base = None

        if parent_list == [stream_commit]:
            verified_base = stream_commit
        elif len(parent_list) == 2:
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

    if base.returncode != 0:
        raise IntegrationError(
            "No verified common history. "
            "An explicit source reference is required."
        )

    bases = base.stdout.splitlines()

    if len(bases) != 1:
        raise IntegrationError("Ambiguous common source base.")

    merged = run(
        "merge-tree", "--write-tree", emu_commit, stream_commit
    )

    if merged.returncode != 0:
        raise IntegrationError(
            "Source integration failed:\\n"
            + merged.stdout + merged.stderr
        )

    tree = merged.stdout.splitlines()[0].strip()

    if not re.fullmatch(r"[0-9a-f]{40}", tree):
        raise IntegrationError("Invalid integrated tree.")

    verified = run("cat-file", "-t", tree)

    if verified.returncode or verified.stdout.strip() != "tree":
        raise IntegrationError("Integrated tree verification failed.")

    return {
        "tree": tree,
        "base": bases[0],
        "mode": "three-way-merge"
    }


def integrate_with_reference(
    repo_dir,
    stream_commit,
    emu_commit,
    reference_emu_commit,
    verified_emu_commit,
    git="git"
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
        git=git
    )

    merged = run(
        "merge-tree",
        "--write-tree",
        "--allow-unrelated-histories",
        "--merge-base=" + reference_emu_commit,
        emu_commit,
        upstream["tree"]
    )

    tree = merged.splitlines()[0].strip()

    if not re.fullmatch(r"[0-9a-f]{40}", tree):
        raise IntegrationError("Invalid integrated tree.")

    if run("cat-file", "-t", tree) != "tree":
        raise IntegrationError("Integrated tree verification failed.")

    return {
        "tree": tree,
        "base": upstream["base"],
        "reference": reference_emu_commit,
        "mode": "verified-reference-merge"
    }
