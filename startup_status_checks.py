"""Bounded scheduling of existing independent status checks.

No new probes or verification rules. The caller retains its existing check
function, timeouts, cancellation test and display order.
"""
from concurrent.futures import ThreadPoolExecutor, as_completed


def collect_status_checks(items, probe, cancelled, on_complete):
    items = tuple(items)
    if cancelled():
        return None
    if not items:
        return []
    results = [None] * len(items)
    with ThreadPoolExecutor(max_workers=min(5, len(items)), thread_name_prefix="system-status") as pool:
        futures = {pool.submit(probe, item): i for i, item in enumerate(items)}
        try:
            for future in as_completed(futures):
                if cancelled():
                    return None
                index = futures[future]
                results[index] = future.result()
                on_complete(items[index])
        finally:
            # Running checks retain their original network timeouts.
            for future in futures:
                future.cancel()
    return None if cancelled() else results


_STATUS = {
    "de": ("Online", "Zeitüberschreitung", "Git nicht verfügbar", "Nicht bestätigt", "Zugriff verweigert"),
    "en": ("Online", "Timed out", "Git unavailable", "Unverified", "Access denied"),
    "it": ("Online", "Tempo scaduto", "Git non disponibile", "Non confermato", "Accesso negato"),
    "gr": ("Σε σύνδεση", "Λήξη χρόνου", "Το Git δεν είναι διαθέσιμο", "Χωρίς επιβεβαίωση", "Άρνηση πρόσβασης"),
    "pl": ("Online", "Przekroczono czas", "Git niedostępny", "Nie potwierdzono", "Odmowa dostępu"),
    "tr": ("Çevrimiçi", "Zaman aşımı", "Git kullanılamıyor", "Doğrulanmadı", "Erişim reddedildi"),
}


def status_text(language, result):
    key = str(language).lower()[:2]
    labels = _STATUS.get("gr" if key == "el" else key, _STATUS["en"])
    return labels[("online", "timeout", "git", "unverified", "denied").index(result)]


def network_result(results):
    # A failed check of a single endpoint says nothing about the other services.
    return "online" if "online" in results else "unverified"


def probe_repository(git, url, timeout):
    import re
    import subprocess
    from git_compat import machine_git_env

    if not git:
        return "git"
    try:
        proc = subprocess.run(
            [git, "ls-remote", url, "HEAD"], capture_output=True, timeout=timeout,
            env=machine_git_env(GIT_TERMINAL_PROMPT="0", GCM_INTERACTIVE="Never"),
        )
    except subprocess.TimeoutExpired:
        return "timeout"
    except OSError:
        return "git"
    if proc.returncode == 0 and re.fullmatch(rb"[0-9a-f]{40}\s+HEAD", proc.stdout.strip()):
        return "online"
    error = proc.stderr.lower()
    if any(key in error for key in (b"authentication failed", b"403", b"401", b"permission denied")):
        return "denied"
    return "unverified"
