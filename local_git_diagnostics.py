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


_PATH_VIEW = {
    "de": ("Programmordner", "Vorhandene Pfade im Programmordner", "Aktuell verwendete Datenpfade",
           "Gespeicherter Arbeitsordner der Oberfläche", "Vorhanden", "Fehlt",
           "Vorhanden, aber falscher Typ", "Nicht lesbar", "Programmordner öffnen", "Schließen",
           "Nur Pfadansicht. Keine Änderung der Arbeitsordner oder Aufrufe."),
    "en": ("Application directory", "Existing paths in the application directory", "Current managed data paths",
           "Saved UI working directory", "Exists", "Missing", "Exists, but wrong type",
           "Unreadable", "Open application directory", "Close",
           "Path inspection only. No change to working directories or operations."),
    "it": ("Cartella del programma", "Percorsi presenti nella cartella del programma", "Percorsi dati in uso",
           "Cartella di lavoro salvata nell'interfaccia", "Presente", "Mancante", "Tipo non valido",
           "Illeggibile", "Apri cartella del programma", "Chiudi", "Solo diagnostica dei percorsi."),
    "pl": ("Katalog programu", "Ścieżki w katalogu programu", "Używane ścieżki danych",
           "Zapisany katalog roboczy", "Istnieje", "Brak", "Nieprawidłowy typ", "Nieczytelny",
           "Otwórz katalog programu", "Zamknij", "Tylko podgląd ścieżek."),
    "tr": ("Program klasörü", "Program klasöründeki yollar", "Kullanılan veri yolları",
           "Kayıtlı çalışma klasörü", "Var", "Eksik", "Geçersiz tür", "Okunamıyor",
           "Program klasörünü aç", "Kapat", "Yalnızca yol incelemesi."),
    "gr": ("Φάκελος εφαρμογής", "Διαδρομές στον φάκελο εφαρμογής", "Τρέχουσες διαδρομές δεδομένων",
           "Αποθηκευμένος φάκελος εργασίας", "Υπάρχει", "Λείπει", "Λάθος τύπος",
           "Μη αναγνώσιμο", "Άνοιγμα φακέλου εφαρμογής", "Κλείσιμο", "Μόνο προβολή διαδρομών."),
}


def _path_text(lang):
    code = str(lang).lower()[:2]
    return _PATH_VIEW.get("gr" if code == "el" else code, _PATH_VIEW["en"])


def application_directory():
    """Location of the installed Python application, independent of shell CWD."""
    return Path(__file__).resolve().parent


def path_inventory(program_dir, managed_paths, ui_work_dir, lang):
    """Report only path metadata; never select, move or create a working tree."""
    labels = _path_text(lang)
    program = Path(program_dir)
    names = (
        ("streamboard-git", True), ("oscam-emu-git", True),
        ("oscam-emu-source", True), ("oscam-emu-patched", True),
        ("oscam-emu.patch", False), ("oscam-emu.zip", False),
    )

    def entry(path, directory):
        path = Path(path)
        try:
            if not path.exists():
                status = labels[5]
            elif (path.is_dir() if directory else path.is_file()):
                status = labels[4]
            else:
                status = labels[6]
        except OSError:
            status = labels[7]
        return f"{status}: {path}"

    lines = [f"{labels[0]}: {program}", "", labels[1] + ":"]
    lines.extend(entry(program / name, directory) for name, directory in names)
    lines += ["", labels[2] + ":"]
    lines.extend(entry(path, directory) for path, directory in managed_paths)
    if ui_work_dir:
        lines += ["", f"{labels[3]}: {ui_work_dir}"]
    lines += ["", labels[10]]
    return "\n".join(lines)


_PORTABLE_COMPARE = {
    "de": ("Programmordner – HEAD gegenüber letzter bestätigter Online-Basis",
           "Commit stimmt überein.", "Commit unterscheidet sich; Reihenfolge nicht geprüft.",
           "Vergleich nicht möglich. Kein bestätigter Online- oder lokaler HEAD."),
    "en": ("Program directory – HEAD versus last verified online base",
           "Commit matches.", "Commit differs; history order not checked.",
           "Comparison unavailable. Missing verified online or local HEAD."),
    "it": ("Cartella programma – HEAD rispetto all'ultima base online verificata",
           "Commit identico.", "Commit diverso; cronologia non verificata.", "Confronto non disponibile."),
    "gr": ("Φάκελος εφαρμογής – HEAD σε σχέση με την τελευταία online βάση",
           "Ίδιο commit.", "Διαφορετικό commit· άγνωστη σειρά.", "Μη διαθέσιμη σύγκριση."),
    "pl": ("Katalog programu – HEAD a ostatnia zweryfikowana baza online",
           "Commit zgodny.", "Inny commit; kolejność niezweryfikowana.", "Porównanie niedostępne."),
    "tr": ("Program klasörü – HEAD ve son doğrulanan çevrimiçi taban",
           "Commit aynı.", "Commit farklı; geçmiş sırası doğrulanmadı.", "Karşılaştırma yapılamıyor."),
}


def program_head_comparison(local, online, lang, *, pending=False):
    """Compare already-observed commit IDs, with no ancestry or checkout operation."""
    code = str(lang).lower()[:2]
    labels = _PORTABLE_COMPARE.get("gr" if code == "el" else code, _PORTABLE_COMPARE["en"])
    valid = (not pending and local.state == "readable" and online is not None
             and online.state in ("current", "update", "local")
             and isinstance(online.remote, str) and re.fullmatch(r"[a-f0-9]{40}", online.remote)
             and online.heads == (online.remote, online.remote)
             and re.fullmatch(r"[a-f0-9]{40}", local.head))
    if not valid:
        return f"{labels[0]}:\n{labels[3]}"
    return f"{labels[0]}:\n{labels[1] if local.head == online.remote else labels[2]}"



_PATH_CONFLICT = {
    "de": ("Arbeitsordner und Programmordner verwenden denselben Pfad.",
           "Pfadkonflikt: Aktiver Ordner ohne lesbaren Git-HEAD; im Programmordner ist ein Git-HEAD vorhanden.",
           "Zwei unterschiedliche Ordner mit lesbarem Git-HEAD.",
           "Arbeitsordner und Programmordner unterscheiden sich.",
           "Aktiver Arbeitsordner", "Ordner im Programmverzeichnis",
           "Aktiven Ordner öffnen", "Vorhandenen Programm-Unterordner öffnen"),
    "en": ("The active and application folders refer to the same path.",
           "Path conflict: no readable Git HEAD in the active folder; a Git HEAD exists in the application folder.",
           "Two distinct folders have readable Git HEADs.",
           "The active and application folders differ.",
           "Active working folder", "Folder in the application directory",
           "Open active folder", "Open existing application subfolder"),
    "it": ("Le due cartelle indicano lo stesso percorso.",
           "Conflitto: HEAD Git leggibile solo nella cartella del programma.",
           "Due cartelle diverse con HEAD Git leggibile.",
           "Le cartelle di lavoro e del programma sono diverse.",
           "Cartella di lavoro attiva", "Cartella nel programma",
           "Apri cartella attiva", "Apri sottocartella esistente"),
    "pl": ("Oba foldery wskazują tę samą ścieżkę.",
           "Konflikt: czytelny HEAD Git tylko w katalogu programu.",
           "Dwa różne foldery z czytelnym HEAD Git.",
           "Katalog roboczy i katalog programu są różne.",
           "Aktywny katalog roboczy", "Folder w katalogu programu",
           "Otwórz aktywny folder", "Otwórz istniejący podfolder programu"),
    "tr": ("İki klasör aynı yolu gösteriyor.",
           "Yol çakışması: Git HEAD yalnızca program klasöründe okunabiliyor.",
           "İki farklı klasörde okunabilir Git HEAD var.",
           "Çalışma ve program klasörleri farklı.",
           "Etkin çalışma klasörü", "Program içindeki klasör",
           "Etkin klasörü aç", "Mevcut program alt klasörünü aç"),
    "gr": ("Οι δύο φάκελοι δείχνουν την ίδια διαδρομή.",
           "Σύγκρουση: αναγνώσιμο Git HEAD μόνο στον φάκελο εφαρμογής.",
           "Δύο διαφορετικοί φάκελοι έχουν αναγνώσιμο Git HEAD.",
           "Ο φάκελος εργασίας και ο φάκελος εφαρμογής διαφέρουν.",
           "Ενεργός φάκελος εργασίας", "Φάκελος μέσα στην εφαρμογή",
           "Άνοιγμα ενεργού φακέλου", "Άνοιγμα υπάρχοντος υποφακέλου"),
}


def _conflict_text(lang):
    code = str(lang).lower()[:2]
    return _PATH_CONFLICT.get("gr" if code == "el" else code, _PATH_CONFLICT["en"])


def same_display_path(first, second):
    """Compare path identities for presentation only."""
    first, second = Path(first), Path(second)
    try:
        return first.samefile(second)
    except (OSError, ValueError):
        try:
            return first.resolve(strict=False) == second.resolve(strict=False)
        except (OSError, RuntimeError, ValueError):
            return first == second


def path_conflict_summary(active, program, active_result, program_result, lang):
    """Describe the observed state without choosing a repository or modifying configuration."""
    labels = _conflict_text(lang)
    if same_display_path(active, program):
        index = 0
    elif (active_result.state in ("missing", "not_directory", "not_repository", "unreadable")
          and program_result.state == "readable"):
        index = 1
    elif active_result.state == program_result.state == "readable":
        index = 2
    else:
        index = 3
    return (f"{labels[index]}\n\n{labels[4]}: {active}\n"
            f"{labels[5]}: {program}")


def show_local_git_diagnostics(owner, directory):
    from PyQt6.QtWidgets import QLabel, QPushButton, QPlainTextEdit
    from PyQt6.QtCore import Qt, QUrl
    from PyQt6.QtGui import QDesktopServices
    from git_manager import find_git_executable
    from portable_navigation import existing_directory, open_existing_directory
    from paths import (APP_PATHS, EMU_SOURCE_DIR, PATCH_EMU_GIT_DIR,
                       PATCHED_EMU_GIT_DIR, PATCH_FILE, ZIP_FILE)
    lang = getattr(owner, "LANG", "en")
    labels = _path_text(lang)
    try:
        git = find_git_executable()
    except (OSError, RuntimeError, subprocess.SubprocessError):
        git = None
    program = application_directory()
    active = Path(directory)
    program_repo = program / "streamboard-git"
    pending = (getattr(owner, "_oscam_revision_worker", None) is not None
               or getattr(owner, "_oscam_revision_refresh_pending", False))
    online_result = getattr(owner, "_oscam_revision_result", None)
    online = online_details(online_result, lang, pending=pending)
    managed = [(active, True), (EMU_SOURCE_DIR, True), (PATCH_EMU_GIT_DIR, True),
               (PATCHED_EMU_GIT_DIR, True), (PATCH_FILE, False), (ZIP_FILE, False),
               (APP_PATHS.config_dir, True), (APP_PATHS.log_dir, True),
               (APP_PATHS.backup_dir, True), (APP_PATHS.cache_dir, True),
               (APP_PATHS.runtime_dir, True)]
    inventory = path_inventory(program, managed, getattr(owner, "WORK_DIR", None), lang)
    active_result = inspect_local_git(git, active)
    sections = [inventory, labels[2] + ":\n" + describe(active_result, active, lang)]
    # Report the program's checkout separately. Never substitute it for the
    # configured checkout or change the execution path.
    portable_result = active_result
    if not same_display_path(program_repo, active):
        portable_result = inspect_local_git(git, program_repo)
        sections.append(labels[0] + ":\n" + describe(portable_result, program_repo, lang))
    sections.insert(0, path_conflict_summary(active, program_repo, active_result, portable_result, lang))
    sections.append(program_head_comparison(portable_result, online_result, lang, pending=pending))
    sections.append(online)
    from gui_screen_fit import AdaptiveDialog
    dialog = AdaptiveDialog(owner)
    dialog.setWindowTitle(button_label(lang))
    layout = dialog.make_content()
    heading = QLabel(labels[10])
    heading.setTextFormat(Qt.TextFormat.PlainText)
    heading.setWordWrap(True)
    layout.addWidget(heading)
    details = QPlainTextEdit(dialog)
    details.setReadOnly(True)
    details.setPlainText("\n\n".join(sections))
    layout.addWidget(details)
    open_program = QPushButton(labels[8], dialog)
    open_program.clicked.connect(lambda: QDesktopServices.openUrl(QUrl.fromLocalFile(str(program))))
    layout.addWidget(open_program)
    conflict_labels = _conflict_text(lang)
    for folder, title in ((active, conflict_labels[6]), (program_repo, conflict_labels[7])):
        button = QPushButton(title, dialog)
        button.setEnabled(existing_directory(folder) is not None)
        button.clicked.connect(lambda checked=False, path=folder: open_existing_directory(owner, path))
        layout.addWidget(button)
    close = QPushButton(labels[9], dialog)
    close.clicked.connect(dialog.reject)
    close.setDefault(True)
    layout.addWidget(close)
    dialog.fit_content(850, 620)
    dialog.exec()
