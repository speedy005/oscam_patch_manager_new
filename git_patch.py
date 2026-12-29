"""Build a Standard patch between two verified Git commits in a disposable clone."""
import os
from pathlib import Path
from datetime import date
import re
import stat
import subprocess
import tempfile

from git_compat import PATCH_DIFF, machine_git_env
from git_manager import find_git_executable
from oscam_revision import revision_at
from oscam_source_integration import stream_master
from patch_automation_text import message
from patch_gitlinks import source_patch
from oscam_upstream_replay import fetch_emu_branch, selected_branch
from paths import APP_PATHS, STREAMREPO, get_selected_stream_repo_url
from translations import TEXTS


def target_source(gui):
    """Freeze the same repository and branch as the revision picker, without credentials."""
    from patch_format import load_github_config
    saved = load_github_config() or {}
    from patch_repository import active_source
    url = active_source(gui, saved)
    return url, selected_branch(url, getattr(gui, "selected_emu_repo_branch", ""), saved)


def _project_label(url, lang):
    """Keep local paths and embedded logins out of exported metadata."""
    from urllib.parse import urlsplit
    if not url.isprintable():
        raise ValueError(message(lang, "invalid"))
    if os.path.isabs(url) or url.startswith("file://"):
        return "local"
    if re.fullmatch(r"git@[\w.-]+:[\w./-]+", url):
        return url
    parsed = urlsplit(url)
    if (parsed.scheme not in ("http", "https", "ssh") or not parsed.hostname
            or parsed.query or parsed.fragment or parsed.password is not None
            or (parsed.username is not None and (parsed.scheme, parsed.username) != ("ssh", "git"))):
        raise ValueError(message(lang, "invalid"))
    return url


def create_git_patch(gui, _widget=None, progress_callback=None):
    """Run on the existing patch worker using its frozen revision selection."""
    lang = gui.LANG
    labels = TEXTS[lang]

    def log(text, level="info"):
        gui.append_info(None, text, level)

    def progress(value):
        if progress_callback:
            progress_callback(value, "Git · %p%")

    try:
        local = Path(STREAMREPO)
        url = get_selected_stream_repo_url()
        selected = gui.selected_streamboard_commit
        from paths import STREAM_REPO_CHOICES
        if url not in STREAM_REPO_CHOICES.values():
            raise RuntimeError(message(lang, "invalid"))
        if selected and (not re.fullmatch(r"[a-f0-9]{40}", selected)
                         or gui.selected_streamboard_commit_repo_url != url):
            raise RuntimeError(message(lang, "origin") + " · " + message(lang, "revision"))
        target_url, branch = gui.git_target
        if branch.casefold() in {"emu-802", "emu-803", "speedy-802", "speedy-803"}:
            raise RuntimeError(labels["choice_invalid"])
        from patch_repository import classic_target
        pinned = gui.selected_emu_commit or None
        target_url, branch = classic_target(target_url, branch, getattr(gui, "requested_emu", None), pinned, lang)
        project = _project_label(target_url, lang)
        if pinned and (gui.selected_emu_commit_repo_url != target_url
                       or gui.selected_emu_commit_branch != branch
                       or not re.fullmatch(r"[a-f0-9]{40}", pinned)):
            raise RuntimeError(message(lang, "invalid"))
        progress(5)
        with tempfile.TemporaryDirectory(prefix="oscam-git-patch-") as folder:
            result = _build(local, Path(folder), url, selected, lang, log, progress,
                            target_url=target_url, project=project, branch=branch, pinned=pinned,
                            expected=gui.selected_emu_branch_tip if pinned else None,
                            modifier=getattr(gui, "patch_modifier", ""),
                            requested_emu=getattr(gui, "requested_emu", None))
        if result is None:
            gui.git_patch_notice = labels["git_patch_empty"]
            log(gui.git_patch_notice)
            return False
        gui.git_patch_path = str(result)
        log(labels["git_patch_ok"] + " · " + str(result), "success")
        progress(100)
        return True
    except subprocess.TimeoutExpired:
        log("❌ " + message(lang, "timeout"), "error")
        return False
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        log("❌ " + str(exc), "error")
        return False


def _standard_header(run, base, target, revision, stream_url, modifier, project, branch, requested_emu=None):
    """Use exactly the two commits compared by the worker."""
    from patch_format import machine_header
    from patch_plan import select_variant
    from paths import STREAM_REPO_CHOICES

    if stream_url not in STREAM_REPO_CHOICES.values():
        raise ValueError("Invalid source repository")
    if not all(re.fullmatch(r"[a-f0-9]{40}", oid) for oid in (base, target)):
        raise ValueError("Invalid Git revision")
    name = str(modifier or "").strip() or "unknown"
    if name and (not name.isprintable() or len(name) > 255):
        raise ValueError("Invalid patch metadata")
    core = run("show", base + ":globals.h")
    versions = re.findall(
        r'(?m)^[ \t]*#[ \t]*define[ \t]+(?:CS_VERSION|OSCAM_VERSION|VERSION)[ \t]+"(\d+\.\d+\.\d+-\d+)"',
        core,
    )
    versions = [v for v in versions if v.endswith("-" + revision)]
    if not versions:
        raise ValueError("Invalid version in globals.h")
    standard = select_variant("standard", None)
    today = date.today()
    summary = machine_header(f"{versions[0]}-{requested_emu or standard.version}", base[:8],
                             today.isoformat(), name, today.strftime("%d/%m/%Y"))
    return (summary +
            f"patch base commit: {base}\n"
            f"patch target commit: {target}\n"
            f"patch streamboard url: {stream_url}\n"
            f"patch emu repository url: {project}\n"
            f"patch emu branch: {branch}\n\n").encode("utf-8")


def _build(local, folder, url, selected, lang, log, progress, *,
           target_url, project, branch, pinned, expected, modifier="", requested_emu=None):
    git = find_git_executable()
    repo = folder / "test"
    env = machine_git_env(GIT_TERMINAL_PROMPT="0", GIT_OPTIONAL_LOCKS="0")
    for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR",
                "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES"):
        env.pop(key, None)
    labels = TEXTS[lang]

    def run(*args, cwd=repo, data=None, check=True, timeout=180, conflict=False):
        result = subprocess.run([git, *args], cwd=cwd, env=env, capture_output=True,
                                input=data, timeout=timeout)
        if check and result.returncode:
            if target_url in args:
                raise RuntimeError(message(lang, "fetch"))
            detail = (result.stderr or result.stdout).decode("utf-8", "replace").strip()
            if conflict and result.returncode == 1:
                context = labels["git_patch_context"].format(revision=revision, branch=branch)
                raise RuntimeError("\n".join(filter(None, (labels["git_patch_conflict"], context, detail))))
            raise RuntimeError(detail or "Git · " + args[0])
        return result.stdout

    def text(*args, **kw):
        return run(*args, **kw).decode("utf-8", "replace").strip()

    def snapshot():
        # A fresh profile may have no checkout yet. Only a genuinely absent
        # or empty directory can use the disposable upstream repository.
        try:
            info = local.lstat()
        except FileNotFoundError:
            return None
        if not stat.S_ISDIR(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
            raise RuntimeError(message(lang, "invalid") + " · " + str(local))
        if not (local / ".git").exists():
            if next(local.iterdir(), None) is None:
                return None
            raise RuntimeError(labels["git_patch_workspace"] + " · " + str(local))
        if not local.samefile(text("rev-parse", "--show-toplevel", cwd=local)):
            raise RuntimeError(message(lang, "invalid") + " · " + str(local))
        if run("ls-files", "--unmerged", "-z", cwd=local):
            raise RuntimeError(labels["git_patch_conflict"] + "\n" +
                               text("diff", "--name-only", "--diff-filter=U", cwd=local))
        if run("status", "--porcelain", "--untracked-files=all", cwd=local):
            raise RuntimeError(labels["git_patch_dirty"])
        return text("rev-parse", "--verify", "HEAD^{commit}", cwd=local)

    local_head = snapshot()
    if local_head is None:
        log("Git · " + message(lang, "local") + " · " + str(local) + " → " + url)
        run("init", "--quiet", "--template=", str(repo), cwd=folder)
    else:
        run("clone", "--no-checkout", "--no-local", "--single-branch", "--no-tags",
            "--", str(local), str(repo), cwd=folder)
        if text("rev-parse", "HEAD") != local_head:
            raise RuntimeError(message(lang, "changed"))
    # Standard patches follow the chosen upstream, even when its mirror lags.
    source_tip = stream_master(lambda args, **kw: text(*args, **kw), url,
                               selected=selected or None, language=lang)
    base = selected or source_tip
    if not selected and text("cat-file", "-t", base + ":module-webif.c", check=False) != "blob":
        raise RuntimeError(message(lang, "invalid"))
    revision = revision_at(text, base)
    log("Git · " + message(lang, "revision") + " r" + revision + " · " + base)
    progress(35)

    # Resolve the selected target in this clone. Its HEAD belongs to the
    # source checkout and is only a guard against concurrent local changes.
    tip = fetch_emu_branch(lambda args, **kw: text(*args, **kw), target_url, branch,
                           language=lang, expected=expected, commit=pinned)
    target = pinned or tip
    if requested_emu is not None:
        from patch_choices_text import choice_text
        from workflow_comparison import verify_emu
        log(f"{choice_text(lang, 'target')} · {project} · {branch} · {target}")
        try:
            verify_emu(run("show", f"{target}:module-emulator-osemu.h"), requested_emu, lang)
        except ValueError as exc:
            raise ValueError(f"{exc} · {project} · {branch} · {target}") from exc
    target_tree = text("rev-parse", "--verify", target + "^{tree}")
    if target_tree == text("rev-parse", "--verify", base + "^{tree}"):
        if snapshot() != local_head:
            raise RuntimeError(message(lang, "changed"))
        return None

    # Compare the selected endpoints directly, including binary blobs and gitlinks.
    log("git diff " + base + ".." + target)
    diff = run(*PATCH_DIFF, base + ".." + target, "--")
    if not diff:
        raise RuntimeError(message(lang, "invalid"))
    # Validate submodule/file transitions. Keep the original bytes so a changed
    # submodule pointer is reproduced in the index without fetching its contents.
    source_patch(diff)
    header = _standard_header(text, base, target, revision, url, modifier, project, branch, requested_emu)
    payload = header + diff

    # Only import the base. Target blobs already present in the comparison
    # repository could otherwise mask an incomplete binary patch.
    progress(65)
    fresh = folder / "verify"
    run("init", "--quiet", "--template=", str(fresh), cwd=folder)
    run("fetch", "--depth=1", "--no-tags", "--no-recurse-submodules",
        str(repo), base, cwd=fresh)
    run("checkout", "--detach", "--no-recurse-submodules", base, cwd=fresh)
    if text("rev-parse", "HEAD", cwd=fresh) != base or run("status", "--porcelain", cwd=fresh):
        raise RuntimeError(message(lang, "invalid"))
    args = ("--index", "--binary", "--whitespace=nowarn", "-")
    run("apply", "--check", *args, cwd=fresh, data=payload, conflict=True)
    run("apply", *args, cwd=fresh, data=payload, conflict=True)
    if text("write-tree", cwd=fresh) != target_tree:
        raise RuntimeError(message(lang, "mismatch"))
    run("diff", "--quiet", "--", cwd=fresh)
    run("apply", "--reverse", "--check", *args, cwd=fresh, data=payload)
    ref = "refs/heads/" + branch
    if (snapshot() != local_head or
            text("ls-remote", "--exit-code", "--refs", target_url, ref).split() != [tip, ref]):
        raise RuntimeError(message(lang, "changed"))
    log("Git · " + message(lang, "source_hash") + " " + target + " · tree " + target_tree)
    from workflow_comparison import publish_active
    path, _ = publish_active(APP_PATHS, payload, emu=requested_emu or 802, lang=lang, log=log)
    return path


RENEW_DISABLED = {
    "de": "Patch erneuern ist deaktiviert",
    "en": "Patch renewal is disabled",
    "it": "Il rinnovo della patch è disattivato",
    "gr": "Η ανανέωση του patch είναι απενεργοποιημένη",
    "pl": "Odnawianie łatki jest wyłączone",
    "tr": "Yama yenileme devre dışı",
}


def renew_standard_patch(gui, _widget=None, progress_callback=None):
    """Reject direct calls before reading settings or starting any work."""
    notify = getattr(gui, "append_info", None)
    if callable(notify):
        notify(getattr(gui, "info_text", None), RENEW_DISABLED.get(getattr(gui, "LANG", "de"), RENEW_DISABLED["en"]), "warning")
    return False


def _renew_standard(folder, stream, source, plan, modifier, lang, log, progress, dest, previous):
    raise RuntimeError(RENEW_DISABLED.get(lang, RENEW_DISABLED["en"]))
