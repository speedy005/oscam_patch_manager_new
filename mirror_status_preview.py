"""Independent, read-only mirror preview for GUI status; never a verified pair."""
from concurrent.futures import ThreadPoolExecutor, TimeoutError, wait, FIRST_COMPLETED
from dataclasses import dataclass
import os
import re
import subprocess
import tempfile
import time

from oscam_revision import revision_at
from paths import SPEEDY_OSCAM_URL

MIRROR_URL = SPEEDY_OSCAM_URL.removesuffix(".git") + ".git"
PREVIEW_DELAY = 1.0
PREVIEW_BUDGET = 12.0
NETWORK_STATES = frozenset(("dns", "network", "timeout", "fetch"))


@dataclass(frozen=True)
class MirrorPreview:
    revision: str
    commit: str


def valid_preview(preview):
    return (isinstance(preview, MirrorPreview)
            and isinstance(preview.revision, str)
            and isinstance(preview.commit, str)
            and re.fullmatch(r"[0-9]{1,10}", preview.revision) is not None
            and re.fullmatch(r"[a-f0-9]{40}", preview.commit) is not None)


def inspect_mirror_preview(git):
    """Observe the fixed public mirror in disposable storage, with one time budget."""
    if not git:
        return None
    deadline = time.monotonic() + PREVIEW_BUDGET
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_TERMINAL_PROMPT="0", GIT_NO_REPLACE_OBJECTS="1",
               GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
               GIT_ALLOW_PROTOCOL="https", LC_ALL="C")
    try:
        with tempfile.TemporaryDirectory(prefix="oscam-mirror-status-") as tmp:
            def run(*args):
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise TimeoutError()
                return subprocess.run([git, "-C", tmp, *args], env=env, capture_output=True,
                                      text=True, errors="replace", timeout=remaining,
                                      stdin=subprocess.DEVNULL, check=True).stdout

            def read_head():
                raw = run("ls-remote", "--exit-code", MIRROR_URL, "HEAD")
                match = re.fullmatch(r"([a-f0-9]{40})\tHEAD\n?", raw)
                if match is None:
                    raise ValueError("HEAD")
                return match[1]

            run("init", "--bare", "--quiet", "--template=", "--object-format=sha1")
            head = read_head()
            run("fetch", "--depth=1", "--no-tags", "--no-recurse-submodules", MIRROR_URL, head)
            if run("rev-parse", "--verify", head + "^{commit}").strip() != head:
                return None
            revision = revision_at(run, head)
            if read_head() != head:
                return None
            result = MirrorPreview(revision, head)
            return result if valid_preview(result) else None
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError, TimeoutError):
        return None


def parallel_status(full_probe, mirror_probe, emit_preview, emit_final, *, delay=PREVIEW_DELAY):
    """Full verification wins; preview is informational and uses a separate result type."""
    def mirror_result(future):
        try:
            preview = future.result()
        except (OSError, RuntimeError, ValueError, subprocess.SubprocessError):
            return None
        return preview if valid_preview(preview) else None

    with ThreadPoolExecutor(max_workers=2, thread_name_prefix="revision-status") as pool:
        full = pool.submit(full_probe)
        mirror = pool.submit(mirror_probe)
        emitted = False
        # Avoid flashing an intermediate result if the full check is quick.
        try:
            final = full.result(timeout=delay)
        except TimeoutError:
            if not mirror.done():
                wait((full, mirror), return_when=FIRST_COMPLETED)
            if mirror.done() and not full.done():
                preview = mirror_result(mirror)
                if preview is not None:
                    emit_preview(preview)
                    emitted = True
            final = full.result()
        if final.state in NETWORK_STATES and not emitted:
            preview = mirror_result(mirror)
            if preview is not None:
                emit_preview(preview)
        # Deliver the full result before joining an unused preview worker.
        emit_final(final)


_TEXT = {
    "de": ("Online-Revision", "Quellenvergleich läuft.", "Streamboard-Vergleich nicht verfügbar"),
    "en": ("Online revision", "Comparing sources.", "Streamboard comparison unavailable"),
    "it": ("Revisione online", "Confronto in corso.", "Confronto con Streamboard non disponibile"),
    "pl": ("Rewizja online", "Trwa porównywanie źródeł.", "Porównanie ze Streamboard niedostępne"),
    "tr": ("Çevrimiçi revizyon", "Kaynaklar karşılaştırılıyor.", "Streamboard karşılaştırması yapılamıyor"),
    "gr": ("Online αναθεώρηση", "Σύγκριση πηγών σε εξέλιξη.", "Σύγκριση με το Streamboard μη διαθέσιμη"),
}


def preview_labels(preview, lang, *, failed=False):
    if not valid_preview(preview):
        return None
    code = str(lang).lower()[:2]
    title, pending, unconfirmed = _TEXT.get("gr" if code == "el" else code, _TEXT["en"])
    title = f"speedy OSCam Git · {title}"
    if failed:
        title += f" · {unconfirmed}"
    short = f"{title} (r{preview.revision})"
    detail = short if failed else f"{short}\n{pending}"
    return short, f"{detail}\n{MIRROR_URL}\n{preview.commit}"
