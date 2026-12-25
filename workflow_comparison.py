"""Read-only, local Git source comparison with the repository workflow's scope.

No workflow execution, upload, checkout of source files or external scripts.
Validation uses an entirely separate temporary Git index and a base-only fetch.
"""
from pathlib import Path
from datetime import datetime
import os
import hashlib
import stat
import re
import subprocess
import tempfile

UPSTREAM = "https://github.com/speedy005/oscam-git"
TARGET = "https://github.com/speedy005/oscam-emu-new"
BRANCH = "master"
SCOPE = (".", ":!.github", ":!.gitlab", ":!emu")
_EXCLUDED = {b".github", b".gitlab", b"emu"}
_OID = re.compile(r"[0-9a-f]{40}")


def _environment():
    # Ignore ambient Git overrides, credentials and presentation settings.
    env = {k: v for k, v in os.environ.items()
           if not k.upper().startswith("GIT_")}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
               GIT_TERMINAL_PROMPT="0", GIT_NO_REPLACE_OBJECTS="1",
               LC_ALL="C", LANG="C", LANGUAGE="C")
    return env


def _run(git, repo, *args, data=None, timeout=180, local_fetch=False):
    result = subprocess.run(
        [git, "-c", "credential.helper=", "-c", "core.hooksPath=" + os.devnull,
         "-c", "protocol.ext.allow=never", "-c",
         "protocol.file.allow=" + ("always" if local_fetch else "never"),
         *args], cwd=repo, env=_environment(), input=data,
        stdin=subprocess.DEVNULL if data is None else None, capture_output=True,
        timeout=timeout, check=False,
    )
    if result.returncode:
        # Do not expose environment data or remote response contents.
        raise RuntimeError(f"Git {args[0]} failed (exit {result.returncode}).")
    return result.stdout


def _oid(raw):
    value = raw.decode("ascii").strip()
    if not _OID.fullmatch(value):
        raise ValueError("Invalid Git object ID.")
    return value


def _scope_tree(git, repo, ref):
    raw = _run(git, repo, "ls-tree", "-r", "-z", ref)
    rows = {}
    for entry in raw.split(b"\0"):
        if not entry:
            continue
        meta, path = entry.split(b"\t", 1)
        if path.split(b"/", 1)[0] not in _EXCLUDED:
            rows[path] = meta
    return rows


def compare(git, repo, base, target, scratch):
    """Compare two already-inspected commits. No remote or working-tree writes."""
    if not all(_OID.fullmatch(x) for x in (base, target)):
        raise ValueError("Comparison requires exact commit IDs.")
    if any(_oid(_run(git, repo, "rev-parse", "--verify", x+"^{commit}")) != x
           for x in (base, target)):
        raise ValueError("Invalid comparison commit.")
    body = _run(git, repo, "diff", "--binary", "--full-index", "--no-color",
                "--no-ext-diff", "--no-textconv", "--find-renames=50%",
                "--src-prefix=a/", "--dst-prefix=b/", "--unified=3",
                "--diff-algorithm=myers", "--submodule=short",
                "--ignore-submodules=none", base, target, "--", *SCOPE)
    expected = _scope_tree(git, repo, target)
    if not body:
        if _scope_tree(git, repo, base) != expected:
            raise RuntimeError("Empty comparison does not match the target.")
        return None
    if not body.startswith(b"diff --git "):
        raise RuntimeError("Unexpected diff format.")
    verify = scratch / "verify"
    verify.mkdir()
    _run(git, verify, "init", "--quiet", "--template=")
    _run(git, verify, "fetch", "--quiet", "--no-tags",
         "--no-recurse-submodules", "--depth=1", str(repo.resolve()), base, local_fetch=True)
    _run(git, verify, "read-tree", base)
    _run(git, verify, "apply", "--cached", "--check", "--binary",
         "--whitespace=nowarn", "-", data=body)
    _run(git, verify, "apply", "--cached", "--binary",
         "--whitespace=nowarn", "-", data=body)
    tree = _oid(_run(git, verify, "write-tree"))
    if _scope_tree(git, verify, tree) != expected:
        raise RuntimeError("Scoped comparison did not reconstruct the target.")
    # Excluded entries must remain those of the source tree.
    def all_entries(where, ref):
        return {row.split(b"\t", 1)[1]: row.split(b"\t", 1)[0]
                for row in _run(git, where, "ls-tree", "-r", "-z", ref).split(b"\0")
                if row}
    base_excluded = {p: m for p,m in all_entries(repo,base).items()
                     if p.split(b"/",1)[0] in _EXCLUDED}
    actual_excluded = {p: m for p,m in all_entries(verify,tree).items()
                       if p.split(b"/",1)[0] in _EXCLUDED}
    if base_excluded != actual_excluded:
        raise RuntimeError("Excluded entries changed.")
    _run(git, verify, "apply", "--cached", "--reverse", "--check", "--binary",
         "--whitespace=nowarn", "-", data=body)
    return body, tree


def application_header(git, repo, base, target, author, serialize, *, now=None):
    """Use the existing wire-format serializer with exact, isolated Git reads."""
    if not all(_OID.fullmatch(x) for x in (base, target)):
        raise ValueError("Invalid metadata commit.")
    if not author or not author.isprintable() or len(author) > 255:
        raise ValueError("Invalid patch author.")

    def definition(commit, filename, name, pattern):
        raw = _run(git, repo, "show", f"{commit}:{filename}")
        matches = re.findall(rb"(?m)^[ \t]*#[ \t]*define[ \t]+"+name+
                             rb"\b([^\r\n]*)", raw)
        if len(matches) != 1 or not re.fullmatch(pattern, matches[0].strip()):
            raise ValueError("Missing or invalid version metadata: "+name.decode("ascii"))
        return matches[0].strip().decode("ascii")

    version = definition(base, "globals.h", b"CS_VERSION",
                         rb'"[0-9]+\.[0-9]+\.[0-9]+-[0-9]+"')[1:-1]
    revision = definition(target, "module-emulator-osemu.h", b"EMU_VERSION", rb"[0-9]+")
    commit_date = datetime.fromisoformat(
        _run(git, repo, "show", "-s", "--format=%cI", base).decode("ascii").strip())
    now = now or datetime.now()
    header = serialize(f"{version}-{revision}", base[:8],
                       commit_date.strftime("%Y-%m-%d"), author, now.strftime("%d/%m/%Y"))
    return header + f"patch base commit: {base}\n"


def format_export(header, base, target, tree, body):
    """Preserve the application's real header, and add verified metadata only."""
    if not all(_OID.fullmatch(x) for x in (base,target,tree)):
        raise ValueError("Invalid header object ID.")
    if not isinstance(header, str) or "\0" in header or "\r" in header:
        raise ValueError("Invalid patch header.")
    lines = header.strip().splitlines()
    if (len(lines) != 4 or
        not re.fullmatch(r"patch version: \d+\.\d+\.\d+-\d+-\d+ \("+base[:8]+r"\)", lines[0]) or
        not re.fullmatch(r"patch date: \d{4}-\d{2}-\d{2}", lines[1]) or
        not re.fullmatch(r"patch modified by .+ \(\d{2}/\d{2}/\d{4}\)", lines[2]) or
        lines[3] != "patch base commit: " + base):
        raise ValueError("Unexpected application header.")
    lines.extend((f"patch target commit: {target}",
                  f"patch streamboard url: {UPSTREAM}",
                  f"patch emu repository url: {TARGET}",
                  f"patch emu branch: {BRANCH}",
                  f"patch validated tree: {tree}"))
    return ("\n".join(lines)+"\n\n").encode("utf-8") + body


def publish_named(directory, payload):
    """Save a validated local export under the fixed name without losing its predecessor."""
    from platform_services import atomic_write_bytes, FileLock
    directory = Path(directory).resolve(strict=True)
    target = directory / "oscam-emu.patch"

    def snapshot(path):
        try:
            info = path.lstat()
        except FileNotFoundError:
            return None
        if not stat.S_ISREG(info.st_mode):
            raise OSError("Refusing to replace non-regular file: " + str(path))
        return path.read_bytes()

    with FileLock(directory / ".oscam-emu.patch.lock"):
        previous = snapshot(target)
        if previous == payload:
            return target, None
        backup = None
        if previous is not None:
            digest = hashlib.sha256(previous).hexdigest()
            backup = directory / f"oscam-emu.patch.{digest}.bak"
            saved = snapshot(backup)
            if saved is None:
                atomic_write_bytes(backup, previous, overwrite=False)
            elif saved != previous:
                raise OSError("Backup name collision: " + str(backup))
            if snapshot(backup) != previous:
                raise OSError("Backup did not verify: " + str(backup))
        if snapshot(target) != previous:
            raise OSError("Output changed during backup; original retained.")
        atomic_write_bytes(target, payload, overwrite=previous is not None)
        if snapshot(target) != payload:
            raise OSError("Output did not verify: " + str(target))
        return target, backup


def publish_active(paths, payload):
    """Use the same canonical application data path as the existing file tools."""
    target = Path(paths.patch_file)
    if target.name != "oscam-emu.patch":
        raise ValueError("Unexpected application patch filename.")
    return publish_named(target.parent, payload)


def create_workflow_comparison(gui, _widget=None, progress_callback=None):
    """Export a reviewed-source comparison locally; never push or start Actions."""
    de = gui.LANG == "de"
    def log(de_text, en_text, level="info"):
        gui.append_info(None, de_text if de else en_text, level)
    def progress(n):
        if progress_callback:
            progress_callback(n, "GitHub · %p%")
    try:
        # Existing header and publication helper; no source scripts are executed.
        from git_manager import find_git_executable
        from patch_format import machine_header
        from paths import APP_PATHS
        git = find_git_executable()
        author = str(getattr(gui, "patch_modifier", "") or "").strip() or "unknown"
        if not author.isprintable() or len(author) > 255:
            raise ValueError("Invalid patch author.")
        progress(5)
        with tempfile.TemporaryDirectory(prefix="opm-workflow-comparison-") as tmp:
            root = Path(tmp)
            repo = root/"comparison"
            repo.mkdir()
            _run(git, repo, "init", "--quiet", "--template=")
            log("Lese beide öffentlichen master-Branches.", "Reading both public master branches.")
            _run(git, repo, "fetch", "--no-tags", "--no-recurse-submodules",
                 "--depth=1", UPSTREAM, "refs/heads/master:refs/heads/source-base")
            _run(git, repo, "fetch", "--no-tags", "--no-recurse-submodules",
                 "--depth=1", TARGET, "refs/heads/master:refs/heads/source-target")
            base = _oid(_run(git, repo, "rev-parse","refs/heads/source-base^{commit}"))
            target = _oid(_run(git, repo, "rev-parse","refs/heads/source-target^{commit}"))
            log(f"Basis: {base}\nZiel: {target}", f"Base: {base}\nTarget: {target}")
            progress(35)
            result = compare(git, repo, base, target, root)
            if result is None:
                gui.git_patch_notice = ("Keine Änderungen im Vergleich." if de else
                                        "No changes in the comparison.")
                gui.append_info(None, gui.git_patch_notice)
                return False
            body, tree = result
            progress(75)
            header = application_header(git, repo, base, target, author, machine_header)
            payload = format_export(header, base, target, tree, body)
            path, backup = publish_active(APP_PATHS, payload)
            if backup is not None:
                log("Vorherige Datei gesichert: "+str(backup),
                    "Previous file backed up: "+str(backup))
        gui.git_patch_path = str(path)
        log("GitHub-Vergleich gespeichert: "+str(path),
            "GitHub comparison saved: "+str(path), "success")
        progress(100)
        return True
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        log("GitHub-Vergleich fehlgeschlagen: "+str(exc),
            "GitHub comparison failed: "+str(exc), "error")
        return False
