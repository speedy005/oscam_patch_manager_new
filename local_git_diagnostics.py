"""Read-only local Git inspection; no clone, checkout, fetch, or build."""
from dataclasses import dataclass
from pathlib import Path
import subprocess
import re

from revision_overview import revision_overview

from source_review_dialog import local_revision

_TEXT = {
    "de": ("Lokales Git prüfen", "Nur lokale Diagnose – keine Änderungen.",
           "Ordner fehlt.", "Der Pfad ist kein Ordner.", "Ordner vorhanden, aber kein Git-Repository.",
           "Git nicht verfügbar.", "Git-HEAD nicht lesbar oder ungültig.", "Git-HEAD lesbar.",
           "Dies bestätigt ausschließlich den Commit, nicht die Eignung als Patch-Basis."),
    "en": ("Inspect local Git", "Local diagnostics only – no changes.",
           "Directory missing.", "Path is not a directory.", "Directory exists but has no Git repository.",
           "Git unavailable.", "Git HEAD unreadable or invalid.", "Git HEAD readable.",
           "This confirms only the commit, not its suitability as a patch base."),
    "it": ("Controlla Git locale", "Solo diagnostica locale – nessuna modifica.",
           "Cartella assente.", "Il percorso non è una cartella.", "Cartella presente, ma senza repository Git.",
           "Git non disponibile.", "HEAD Git illeggibile o non valido.", "HEAD Git leggibile.",
           "Conferma solo il commit, non la sua idoneità come base della patch."),
    "pl": ("Sprawdź lokalny Git", "Tylko diagnostyka lokalna – bez zmian.",
           "Brak katalogu.", "Ścieżka nie jest katalogiem.", "Katalog istnieje, ale nie zawiera repozytorium Git.",
           "Git niedostępny.", "HEAD Git nieczytelny lub nieprawidłowy.", "HEAD Git czytelny.",
           "Potwierdza tylko commit, nie jego przydatność jako podstawy łatki."),
    "tr": ("Yerel Git'i kontrol et", "Yalnızca yerel tanılama – değişiklik yok.",
           "Klasör yok.", "Yol bir klasör değil.", "Klasör var ancak Git deposu yok.",
           "Git kullanılamıyor.", "Git HEAD okunamıyor veya geçersiz.", "Git HEAD okunabilir.",
           "Yalnızca commit doğrulanır, yama tabanı olarak uygunluğu değil."),
    "gr": ("Έλεγχος τοπικού Git", "Μόνο τοπικά διαγνωστικά – χωρίς αλλαγές.",
           "Λείπει ο φάκελος.", "Η διαδρομή δεν είναι φάκελος.", "Υπάρχει φάκελος αλλά όχι αποθετήριο Git.",
           "Το Git δεν είναι διαθέσιμο.", "Το Git HEAD δεν διαβάζεται ή δεν είναι έγκυρο.", "Το Git HEAD διαβάζεται.",
           "Επιβεβαιώνεται μόνο το commit, όχι η καταλληλότητά του ως βάση patch."),
}


def _text(lang):
    code = str(lang).lower()[:2]
    return _TEXT.get("gr" if code == "el" else code, _TEXT["en"])


def button_label(lang):
    return _text(lang)[0]


@dataclass(frozen=True)
class LocalGitResult:
    state: str
    head: str = ""
    tree: str = ""


def inspect_local_git(git, directory):
    """Distinguish a missing path from an existing, readable committed HEAD."""
    try:
        root = Path(directory)
        if not root.exists():
            return LocalGitResult("missing")
        if not root.is_dir():
            return LocalGitResult("not_directory")
        if not (root / ".git").exists():
            return LocalGitResult("not_repository")
        if not git:
            return LocalGitResult("no_git")
        head, tree = local_revision(git, root)
        return LocalGitResult("readable", head, tree)
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError):
        return LocalGitResult("unreadable")


def describe(result, directory, lang):
    labels = _text(lang)
    idx = {"missing": 2, "not_directory": 3, "not_repository": 4,
           "no_git": 5, "unreadable": 6, "readable": 7}[result.state]
    text = f"{labels[1]}\n\n{directory}\n\n{labels[idx]}"
    if result.state == "readable":
        text += f"\nHEAD: {result.head}\nHEAD tree: {result.tree}\n\n{labels[8]}"
    return text


_OBSERVED = {
    "de": "Zuletzt beobachtete Online-HEADs (keine zusätzliche Live-Prüfung):",
    "en": "Last observed online HEADs (no additional live check):",
    "it": "Ultimi HEAD online osservati (nessun nuovo controllo live):",
    "pl": "Ostatnio zaobserwowane HEAD online (bez nowej kontroli):",
    "tr": "Son gözlemlenen çevrimiçi HEAD'ler (ek canlı kontrol yok):",
    "gr": "Τελευταία online HEAD που παρατηρήθηκαν (χωρίς νέο έλεγχο):",
}


def online_details(result, lang, *, pending=False):
    """Report the last comparison only; never treat it as a new verification."""
    summary = revision_overview(result, lang, pending=pending)
    if pending or result is None:
        return summary
    heads = result.heads
    if len(heads) != 2 or not all(isinstance(h, str) and re.fullmatch(r"[a-f0-9]{40}", h) for h in heads):
        return summary
    code = str(lang).lower()[:2]
    title = _OBSERVED.get("gr" if code == "el" else code, _OBSERVED["en"])
    return f"{summary}\n\n{title}\nStreamboard: {heads[0]}\nSpeedy OSCam Git: {heads[1]}"


def show_local_git_diagnostics(owner, directory):
    from PyQt6.QtWidgets import QMessageBox
    from PyQt6.QtCore import Qt
    from git_manager import find_git_executable
    lang = getattr(owner, "LANG", "en")
    try:
        git = find_git_executable()
    except (OSError, RuntimeError, subprocess.SubprocessError):
        git = None
    result = inspect_local_git(git, directory)
    pending = (getattr(owner, "_oscam_revision_worker", None) is not None
               or getattr(owner, "_oscam_revision_refresh_pending", False))
    online = online_details(getattr(owner, "_oscam_revision_result", None), lang, pending=pending)
    box = QMessageBox(owner)
    box.setWindowTitle(button_label(lang))
    box.setTextFormat(Qt.TextFormat.PlainText)
    box.setText(describe(result, directory, lang) + "\n\n" + online)
    box.setIcon(QMessageBox.Icon.Information)
    box.setStandardButtons(QMessageBox.StandardButton.Close)
    box.exec()
