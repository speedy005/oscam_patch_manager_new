"""Verified OSCam upstream source integration."""

import re
import subprocess


class IntegrationError(RuntimeError):
    pass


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

        if len(parent_list) == 2:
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
