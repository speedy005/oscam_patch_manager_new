
"""OSCam Patch Manager: application paths, repository defaults, and path helpers."""

import json
import os
import platform
import re
import shutil
import subprocess
import stat
import sys
import tempfile
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from platform_services import AppPaths


# ============================================================
# APP CONFIG
# ============================================================

APP_VERSION = "3.3.3"

# ============================================================
# PLUGIN / WORKING DIRECTORY
# ============================================================

PLUGIN_DIR = str(Path(sys.executable if getattr(sys, "frozen", False) else __file__).resolve().parent)
APP_PATHS = AppPaths.discover(PLUGIN_DIR)
# Private configuration, runtime and credentials remain in the user profile.
WORK_DIR = str(APP_PATHS.workspace_dir)


# ============================================================
# REPOSITORY DIRECTORIES
# ============================================================

# OSCam-Quellrepository (Streamboard oder speedy005)
TEMP_REPO = str(APP_PATHS.workspace_dir / "streamboard-git")
STREAMREPO = TEMP_REPO

# OSCam-Emu-Repository
EMU_SOURCE_DIR = str(APP_PATHS.workspace_dir / "oscam-emu-source")
EMU_SOURCE_URL = "https://github.com/oscam-mirror/oscam-emu.git"
PATCH_EMU_GIT_DIR = str(APP_PATHS.workspace_dir / "oscam-emu-git")
EMUREPO = PATCH_EMU_GIT_DIR

# Separates Ziel für das fertig gepatchte Repository
PATCHED_EMU_GIT_DIR = str(APP_PATHS.workspace_dir / "oscam-emu-patched")


# ============================================================
# FILES
# ============================================================

PYC_FILE = str(APP_PATHS.cache_dir / "oscam_patch_manager_new.pyc")
CACHE_DIR = str(APP_PATHS.cache_dir / "pycache")
CONFIG_FILE = str(APP_PATHS.config_file)
GITHUB_CONF_FILE = str(APP_PATHS.github_config_file)
PATCH_FILE = str(APP_PATHS.patch_file)
ZIP_FILE = str(APP_PATHS.patch_zip)
ICON_DIR = os.path.join(PLUGIN_DIR, "icons")


# ============================================================
# BACKUP DIRECTORIES
# ============================================================

def project_backup_dir(project):
    """Project archives and restore journals retain their established location."""
    return Path(project) / "backup"


def normalize_target(target):
    key = target.lower()
    return {"s3_speedy": "s3-speedy", "s3_speedy005": "s3-speedy",
            "s3_ncam_bonecrew": "ncam", "s3_ncambonecrew": "ncam",
            "ncambone": "ncam"}.get(key, key)


def patch_target_directory(config, target, profile=APP_PATHS):
    """Use the configured installation or an explicit legacy patch directory."""
    target = normalize_target(target)
    if target == "s3":
        repo = str(config.get("s3_repository_name", "")).lower()
        target = "s3-speedy" if "speedy" in repo or "speeddy" in repo else "s3_gorgone"
    keys, folder, suffix, direct = {
        "s3-speedy": (("s3_speedy_custom_path", "s3_custom_path"), "s3",
                      "support/patches", ("s3_speedy_patch_path", "s3_patch_path", "old_patch_dir")),
        "s3_gorgone": (("s3_gorgone_custom_path", "s3_custom_path"), "s3",
                       "support/patches", ("s3_gorgone_patch_path", "s3_patch_path", "old_patch_dir")),
        "ncam": (("ncam_custom_path",), "s3_ncam_bonecrew", "support/patches", ("ncam_patch_path",)),
        "s4": (("s4_custom_path",), "simplebuild4", "data/patches", ("s4_patch_path",)),
    }[target]
    root = next((config[k] for k in keys if config.get(k)), None)
    raw = root if root is not None else next((config[k] for k in direct if config.get(k)), None)
    if not isinstance(raw, str) or not raw.strip():
        raise ValueError(f"{target}: {keys[-1]}")
    value = os.path.expanduser(os.path.expandvars(raw))
    if (os.name != "nt" and re.match(r"^(?:[A-Za-z]:|\\\\)", value)
            or os.name == "nt" and (value.startswith("/mnt/") or
                (os.path.splitdrive(value)[0] and not os.path.isabs(value)))):
        raise ValueError(f"{target}: {raw}")
    if ".." in Path(value).parts:
        raise ValueError(value)
    base = Path(os.path.normpath(profile.install_dir / value))
    if base in (profile.backup_dir, profile.data_dir / "backups") or base.is_relative_to(profile.data_dir / "workspaces"):
        raise ValueError(str(base))
    if root is None:
        return base
    options = [base / suffix]
    if base.name.lower() != folder:
        options.append(base / folder / suffix)
    existing = [p for p in options if os.path.lexists(p)]
    if not existing:
        raise FileNotFoundError(" | ".join(map(str, options)))
    if len(existing) != 1:
        raise ValueError(" | ".join(map(str, existing)))
    checked_patch_path(existing[0] / "oscam-emu.patch")
    return existing[0]


def patch_selection_start(value="", profile=APP_PATHS):
    """Preserve an explicit file choice, but never start in an old managed tree."""
    if value:
        path = Path(value).expanduser()
        if path.is_absolute() and not path.is_relative_to(profile.data_dir) and path.exists():
            return str(path)
    return str(profile.output_dir)


def checked_patch_path(path):
    """Reject links, junctions and non-regular targets before file operations."""
    path = Path(path)
    if not path.is_absolute() or ".." in path.parts:
        raise ValueError(str(path))
    for directory in reversed(path.parents):
        info = directory.lstat()
        if not stat.S_ISDIR(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
            raise PermissionError(str(directory))
    try:
        info = path.lstat()
    except FileNotFoundError:
        return path
    if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1
            or getattr(info, "st_file_attributes", 0) & 0x400
            or (hasattr(os, "getuid") and info.st_uid != os.getuid())):
        raise PermissionError(str(path))
    return path


def patch_outputs(profile=APP_PATHS):
    from patch_names import NAMES
    return (profile.patch_file, profile.patch_zip, *(profile.output_dir / name for name in NAMES.values()))


def get_initial_patch_dir():
    return str(APP_PATHS.backup_dir)


def get_best_patch_dir():
    return get_initial_patch_dir()


def configured_paths(config, profile=APP_PATHS):
    """Resolve saved paths for this installation without rewriting the profile."""
    result = dict(config)
    if not result.get("s3_patch_path") and result.get("old_patch_dir"):
        result["s3_patch_path"] = result["old_patch_dir"]
    for key in ("work_dir", "s3_patch_path", "ncam_patch_path", "s4_patch_path",
                "s3_custom_path", "s4_custom_path", "ncam_custom_path"):
        raw = result.get(key)
        default = profile.workspace_dir if key == "work_dir" else profile.backup_dir
        if key.endswith("_custom_path") and (not isinstance(raw, str) or not raw.strip()):
            continue
        if not isinstance(raw, str) or not raw.strip():
            result[key] = str(default)
            continue
        value = os.path.expanduser(os.path.expandvars(raw))
        if ((os.name != "nt" and re.match(r"^(?:[A-Za-z]:|\\\\)", value))
                or (os.name == "nt" and (value.startswith("/mnt/") or
                    (os.path.splitdrive(value)[0] and not os.path.isabs(value))))):
            if key == "work_dir":
                result[key] = str(default)
            continue
        path = Path(os.path.normpath(profile.install_dir / value))
        if not key.endswith("_custom_path") and (
                path == profile.data_dir / default.name
                or (not path.exists() and path.parts[-2:] == ("portable", default.name))):
            path = default
        result[key] = str(path)
    return result


OLD_PATCH_DIR = get_initial_patch_dir()
OLD_PATCH_DIR_PLUGIN_DEFAULT = OLD_PATCH_DIR

OLD_PATCH_FILE = os.path.join(
    OLD_PATCH_DIR, "oscam-emu.patch"
)
ALT_PATCH_FILE = os.path.join(
    OLD_PATCH_DIR, "oscam-emu.patch.alt"
)
PATCH_MANAGER_OLD = os.path.join(
    OLD_PATCH_DIR, "oscam_patch_manager_old.py"
)
CONFIG_OLD = os.path.join(
    APP_PATHS.data_dir, "backups", "config_old.json"
)
GITHUB_CONFIG_OLD = os.path.join(
    APP_PATHS.data_dir, "backups", "github_upload_config_old.json"
)


# ============================================================
# TOOLS
# ============================================================

CHECK_TOOLS_SCRIPT = os.path.join(PLUGIN_DIR, "check_tools.sh")
PATCH_MODIFIER = ""


# ============================================================
# REPOSITORY URLS
# ============================================================

EMUREPO_URL = "https://github.com/oscam-mirror/oscam-emu.git"

STREAMBOARD_OSCAM_URL = (
    "https://git.streamboard.tv/common/oscam.git"
)
SPEEDY_OSCAM_URL = (
    "https://github.com/speedy005/oscam-git"
)

STREAMREPO_URL = STREAMBOARD_OSCAM_URL

STREAM_REPO_CHOICES = {
    "Streamboard Oscam": STREAMBOARD_OSCAM_URL,
    "speedy Oscan": SPEEDY_OSCAM_URL,
}


# ============================================================
# GIT HELPERS
# ============================================================

_PATH_TEXTS = {'de': {'missing_path': '{description}: Repository-Pfad fehlt.',
        'missing_url': '{description}: Repository-URL fehlt.',
        'git_missing': 'Git wurde nicht gefunden. Bitte Git installieren oder den Git-Pfad zur '
                       'PATH-Umgebungsvariable hinzufügen.',
        'existing': '[GIT] {description}-Repository bereits vorhanden:',
        'not_directory': '{description}: Repository-Pfad ist kein Verzeichnis:\n{repo_dir}',
        'unreadable': '{description}: Repository-Ordner kann nicht gelesen werden:\n{repo_dir}\n{exc}',
        'invalid_nonempty': '{description}: Ordner existiert, ist aber kein gültiges Git-Repository und '
                            'nicht leer:\n'
                            '{repo_dir}\n'
                            'Bitte den Ordner prüfen oder manuell sichern und bereinigen. Er wurde nicht '
                            'gelöscht.',
        'cloning': '[GIT] {description}: Repository wird geklont.',
        'destination': '[GIT] Ziel: {repo_dir}',
        'timeout': '{description}: Git-Clone nach {clone_timeout} Sekunden abgebrochen.\nURL: {repo_url}',
        'start_error': '{description}: Git konnte nicht gestartet werden.\n{exc}',
        'unknown_error': 'Unbekannter Git-Fehler',
        'clone_failed': '{description}: Git-Clone fehlgeschlagen.\n'
                        'URL: {repo_url}\n'
                        'Ziel: {repo_dir}\n'
                        '{details}',
        'invalid_after_clone': '{description}: Nach dem Klonen ist das Ziel kein gültiges Git-Repository:\n'
                               '{repo_dir}',
        'cloned': '[GIT] {description}-Repository erfolgreich geklont:',
        'backup_error': '[PATH] Backup-Verzeichnis konnte nicht erstellt werden: {OLD_PATCH_DIR}: {exc}'},
 'en': {'missing_path': '{description}: Repository path is missing.',
        'missing_url': '{description}: Repository URL is missing.',
        'git_missing': 'Git was not found. Please install Git or add its path to the PATH environment '
                       'variable.',
        'existing': '[GIT] {description} repository already exists:',
        'not_directory': '{description}: Repository path is not a directory:\n{repo_dir}',
        'unreadable': '{description}: Repository directory cannot be read:\n{repo_dir}\n{exc}',
        'invalid_nonempty': '{description}: The directory exists, is not a valid Git repository and is not '
                            'empty:\n'
                            '{repo_dir}\n'
                            'Please check the directory or back it up and clean it manually. It was not '
                            'deleted.',
        'cloning': '[GIT] {description}: Cloning repository.',
        'destination': '[GIT] Destination: {repo_dir}',
        'timeout': '{description}: Git clone aborted after {clone_timeout} seconds.\nURL: {repo_url}',
        'start_error': '{description}: Git could not be started.\n{exc}',
        'unknown_error': 'Unknown Git error',
        'clone_failed': '{description}: Git clone failed.\n'
                        'URL: {repo_url}\n'
                        'Destination: {repo_dir}\n'
                        '{details}',
        'invalid_after_clone': '{description}: After cloning, the destination is not a valid Git '
                               'repository:\n'
                               '{repo_dir}',
        'cloned': '[GIT] {description} repository cloned successfully:',
        'backup_error': '[PATH] Backup directory could not be created: {OLD_PATCH_DIR}: {exc}'},
 'it': {'missing_path': '{description}: manca il percorso del repository.',
        'missing_url': "{description}: manca l'URL del repository.",
        'git_missing': 'Git non è stato trovato. Installare Git o aggiungere il suo percorso alla variabile '
                       "d'ambiente PATH.",
        'existing': '[GIT] Il repository {description} esiste già:',
        'not_directory': '{description}: il percorso del repository non è una directory:\n{repo_dir}',
        'unreadable': '{description}: impossibile leggere la directory del repository:\n{repo_dir}\n{exc}',
        'invalid_nonempty': '{description}: la directory esiste, non è un repository Git valido e non è '
                            'vuota:\n'
                            '{repo_dir}\n'
                            'Controllare la directory oppure eseguire un backup e pulirla manualmente. Non è '
                            'stata eliminata.',
        'cloning': '[GIT] {description}: clonazione del repository in corso.',
        'destination': '[GIT] Destinazione: {repo_dir}',
        'timeout': '{description}: clonazione Git interrotta dopo {clone_timeout} secondi.\nURL: {repo_url}',
        'start_error': '{description}: impossibile avviare Git.\n{exc}',
        'unknown_error': 'Errore Git sconosciuto',
        'clone_failed': '{description}: clonazione Git non riuscita.\n'
                        'URL: {repo_url}\n'
                        'Destinazione: {repo_dir}\n'
                        '{details}',
        'invalid_after_clone': '{description}: dopo la clonazione, la destinazione non è un repository Git '
                               'valido:\n'
                               '{repo_dir}',
        'cloned': '[GIT] Repository {description} clonato correttamente:',
        'backup_error': '[PATH] Impossibile creare la directory di backup: {OLD_PATCH_DIR}: {exc}'},
 'gr': {'missing_path': '{description}: λείπει η διαδρομή του αποθετηρίου.',
        'missing_url': '{description}: λείπει η διεύθυνση URL του αποθετηρίου.',
        'git_missing': 'Δεν βρέθηκε το Git. Εγκαταστήστε το Git ή προσθέστε τη διαδρομή του στη μεταβλητή '
                       'περιβάλλοντος PATH.',
        'existing': '[GIT] Το αποθετήριο {description} υπάρχει ήδη:',
        'not_directory': '{description}: η διαδρομή του αποθετηρίου δεν είναι κατάλογος:\n{repo_dir}',
        'unreadable': '{description}: δεν είναι δυνατή η ανάγνωση του καταλόγου του αποθετηρίου:\n'
                      '{repo_dir}\n'
                      '{exc}',
        'invalid_nonempty': '{description}: ο κατάλογος υπάρχει, δεν είναι έγκυρο αποθετήριο Git και δεν '
                            'είναι κενός:\n'
                            '{repo_dir}\n'
                            'Ελέγξτε τον κατάλογο ή δημιουργήστε αντίγραφο ασφαλείας και καθαρίστε τον '
                            'χειροκίνητα. Δεν διαγράφηκε.',
        'cloning': '[GIT] {description}: κλωνοποίηση αποθετηρίου.',
        'destination': '[GIT] Προορισμός: {repo_dir}',
        'timeout': '{description}: η κλωνοποίηση Git διακόπηκε μετά από {clone_timeout} δευτερόλεπτα.\n'
                   'URL: {repo_url}',
        'start_error': '{description}: δεν ήταν δυνατή η εκκίνηση του Git.\n{exc}',
        'unknown_error': 'Άγνωστο σφάλμα Git',
        'clone_failed': '{description}: η κλωνοποίηση Git απέτυχε.\n'
                        'URL: {repo_url}\n'
                        'Προορισμός: {repo_dir}\n'
                        '{details}',
        'invalid_after_clone': '{description}: μετά την κλωνοποίηση, ο προορισμός δεν είναι έγκυρο '
                               'αποθετήριο Git:\n'
                               '{repo_dir}',
        'cloned': '[GIT] Το αποθετήριο {description} κλωνοποιήθηκε επιτυχώς:',
        'backup_error': '[PATH] Δεν ήταν δυνατή η δημιουργία του καταλόγου αντιγράφων ασφαλείας: '
                        '{OLD_PATCH_DIR}: {exc}'},
 'pl': {'missing_path': '{description}: brakuje ścieżki repozytorium.',
        'missing_url': '{description}: brakuje adresu URL repozytorium.',
        'git_missing': 'Nie znaleziono Git. Zainstaluj Git lub dodaj jego ścieżkę do zmiennej środowiskowej '
                       'PATH.',
        'existing': '[GIT] Repozytorium {description} już istnieje:',
        'not_directory': '{description}: ścieżka repozytorium nie jest katalogiem:\n{repo_dir}',
        'unreadable': '{description}: nie można odczytać katalogu repozytorium:\n{repo_dir}\n{exc}',
        'invalid_nonempty': '{description}: katalog istnieje, nie jest prawidłowym repozytorium Git i nie '
                            'jest pusty:\n'
                            '{repo_dir}\n'
                            'Sprawdź katalog lub ręcznie wykonaj kopię zapasową i go uporządkuj. Nie został '
                            'usunięty.',
        'cloning': '[GIT] {description}: klonowanie repozytorium.',
        'destination': '[GIT] Katalog docelowy: {repo_dir}',
        'timeout': '{description}: klonowanie Git przerwano po {clone_timeout} sekundach.\nURL: {repo_url}',
        'start_error': '{description}: nie można uruchomić Git.\n{exc}',
        'unknown_error': 'Nieznany błąd Git',
        'clone_failed': '{description}: klonowanie Git nie powiodło się.\n'
                        'URL: {repo_url}\n'
                        'Katalog docelowy: {repo_dir}\n'
                        '{details}',
        'invalid_after_clone': '{description}: po klonowaniu katalog docelowy nie jest prawidłowym '
                               'repozytorium Git:\n'
                               '{repo_dir}',
        'cloned': '[GIT] Repozytorium {description} sklonowano pomyślnie:',
        'backup_error': '[PATH] Nie można utworzyć katalogu kopii zapasowych: {OLD_PATCH_DIR}: {exc}'},
 'tr': {'missing_path': '{description}: depo yolu eksik.',
        'missing_url': "{description}: depo URL'si eksik.",
        'git_missing': "Git bulunamadı. Git'i yükleyin veya yolunu PATH ortam değişkenine ekleyin.",
        'existing': '[GIT] {description} deposu zaten mevcut:',
        'not_directory': '{description}: depo yolu bir dizin değil:\n{repo_dir}',
        'unreadable': '{description}: depo dizini okunamıyor:\n{repo_dir}\n{exc}',
        'invalid_nonempty': '{description}: dizin mevcut, geçerli bir Git deposu değil ve boş değil:\n'
                            '{repo_dir}\n'
                            'Dizini kontrol edin veya elle yedekleyip temizleyin. Dizin silinmedi.',
        'cloning': '[GIT] {description}: depo klonlanıyor.',
        'destination': '[GIT] Hedef: {repo_dir}',
        'timeout': '{description}: Git klonlama işlemi {clone_timeout} saniye sonra durduruldu.\n'
                   'URL: {repo_url}',
        'start_error': '{description}: Git başlatılamadı.\n{exc}',
        'unknown_error': 'Bilinmeyen Git hatası',
        'clone_failed': '{description}: Git klonlama işlemi başarısız oldu.\n'
                        'URL: {repo_url}\n'
                        'Hedef: {repo_dir}\n'
                        '{details}',
        'invalid_after_clone': '{description}: klonlamadan sonra hedef geçerli bir Git deposu değil:\n'
                               '{repo_dir}',
        'cloned': '[GIT] {description} deposu başarıyla klonlandı:',
        'backup_error': '[PATH] Yedekleme dizini oluşturulamadı: {OLD_PATCH_DIR}: {exc}'}}

def _path_language():
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8-sig") as handle:
            config = json.load(handle)

        if not isinstance(config, dict):
            return "de"

        lang = str(config.get("language", "de")).strip().lower()[:2]

        if lang == "el":
            lang = "gr"

        return lang if lang in _PATH_TEXTS else "de"

    except (OSError, ValueError, TypeError, RecursionError):
        return "de"


def _path_text(key, **kwargs):
    return _PATH_TEXTS[_path_language()][key].format(**kwargs)


def find_git_executable():
    from git_compat import activate_git, select_git

    git, _ = select_git()
    if git is not None:
        activate_git(git)
        return git.path
    return None


def checkout_snapshot(run, folder, expected=None):
    """Check repository identity, commit and local edits around a selection."""
    top = run(["rev-parse", "--show-toplevel"], timeout=30)
    head = run(["rev-parse", "--verify", "HEAD^{commit}"], timeout=30)
    if (not top or not os.path.samefile(folder, top)
            or not re.fullmatch("[0-9a-f]{40}", head)
            or expected is not None and head != expected
            or run(["status", "--porcelain", "--untracked-files=all"], timeout=60)):
        raise RuntimeError(f"Git HEAD/status: {folder} ({head})")
    return head


def checkout_exact(run, folder, original, selected):
    if not re.fullmatch("[0-9a-f]{40}", selected):
        raise ValueError(str(selected))
    checkout_snapshot(run, folder, original)
    run(["checkout", "--no-overwrite-ignore", "--detach", selected], timeout=1200)
    return checkout_snapshot(run, folder, selected)


def workspace_git_env():
    """Keep Git credentials and policy, but never inherit another checkout."""
    overrides = {"GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR",
                 "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES",
                 "GIT_NAMESPACE", "GIT_PREFIX"}
    return {key: value for key, value in os.environ.items() if key.upper() not in overrides}


def workspace_path(value):
    """Use native paths only. A foreign drive must not become a relative folder."""
    raw = os.path.expanduser(os.path.expandvars(os.fspath(value)))
    if (not raw.strip() or (os.name != "nt" and re.match(r"^(?:[A-Za-z]:|\\\\)", raw))
            or (os.name == "nt" and (raw.startswith("/mnt/") or
                (os.path.splitdrive(raw)[0] and not os.path.isabs(raw))))):
        raise ValueError(f"Invalid Git workspace: {raw}")
    directory = Path(os.path.abspath(APP_PATHS.install_dir / raw))
    try:
        info = directory.lstat()
    except FileNotFoundError:
        return directory
    if not stat.S_ISDIR(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
        raise RuntimeError(f"Invalid Git workspace: {directory}")
    return directory


@contextmanager
def staged_git_clone(destination):
    """Only let Git clean up its own private clone, never a user's directory."""
    target = workspace_path(destination)
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists() and next(target.iterdir(), None) is not None:
        raise FileExistsError(str(target))
    with tempfile.TemporaryDirectory(prefix="git-stage-", dir=target.parent) as temp:
        clone = Path(temp) / "checkout"
        yield str(clone)
        if not is_valid_git_repository(clone):
            raise RuntimeError(f"Invalid Git checkout: {target}")
        workspace_path(target)
        if target.exists():
            # rmdir cannot remove a non-empty directory, even after a race.
            if os.name == "nt":
                target.rmdir()
            elif next(target.iterdir(), None) is not None:
                raise FileExistsError(str(target))
        clone.rename(target)


def get_git_repository_root(repo_dir):
    """Return the actual Git root for a directory, or None."""
    try:
        repo_dir = str(workspace_path(repo_dir))
    except (OSError, ValueError, RuntimeError):
        return None
    git_executable = find_git_executable()
    if not git_executable or not os.path.isdir(repo_dir):
        return None

    try:
        result = subprocess.run(
            [
                git_executable, "-C", repo_dir,
                "rev-parse", "--show-toplevel"
            ],
            env=workspace_git_env(),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            stdin=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,
            shell=False,
        )
        if result.returncode != 0:
            return None

        return os.path.normcase(os.path.realpath(result.stdout.strip()))
    except (OSError, subprocess.SubprocessError):
        return None


def is_valid_git_repository(repo_dir):
    """Accept only an independent repository rooted at repo_dir."""
    try:
        repo_dir = str(workspace_path(repo_dir))
    except (OSError, ValueError, RuntimeError):
        return False
    target = os.path.normcase(os.path.realpath(repo_dir))
    app_root = os.path.normcase(os.path.realpath(PLUGIN_DIR))

    # The application directory and its ancestors must never be
    # accepted as OSCam working repositories.
    try:
        if os.path.commonpath([app_root, target]) == target:
            return False
    except ValueError:
        # commonpath cannot compare different Windows drives. Only two
        # canonical, drive-absolute paths can be disjoint for this reason.
        if os.name != "nt":
            return False
        app_drive, app_tail = os.path.splitdrive(app_root)
        target_drive, target_tail = os.path.splitdrive(target)
        if (app_drive == target_drive
                or not re.fullmatch(r"[a-z]:", app_drive)
                or not re.fullmatch(r"[a-z]:", target_drive)
                or not app_tail.startswith("\\")
                or not target_tail.startswith("\\")):
            return False

    return get_git_repository_root(repo_dir) == target


def ensure_git_repository(
    repo_dir,
    repo_url,
    description="Repository",
    clone_timeout=1200,
    depth=None,
    log=print,
):
    """
    Ensure that repo_dir is a valid Git working tree.

    - Keeps an existing valid repository.
    - Clones when the directory is missing or empty.
    - Never deletes a non-empty invalid directory.
    - Supports the arguments used by create_patch().
    """
    if not repo_dir:
        raise RuntimeError(
            _path_text('missing_path', description=description)
        )

    if not repo_url:
        raise RuntimeError(
            _path_text('missing_url', description=description)
        )

    repo_dir = str(workspace_path(repo_dir))

    git_executable = find_git_executable()

    if not git_executable:
        raise RuntimeError(
            _path_text('git_missing')
        )

    def git_is_valid(path):
        return is_valid_git_repository(path)

    # Vorhandenes gültiges Repository weiterverwenden.
    if git_is_valid(repo_dir):
        log(
            _path_text('existing', description=description)
        )
        log(f"      {repo_dir}")
        return repo_dir

    # Vorhandener Ordner darf nur leer automatisch geklont werden.
    if os.path.exists(repo_dir):
        if not os.path.isdir(repo_dir):
            raise RuntimeError(
                _path_text('not_directory', description=description, repo_dir=repo_dir)
            )

        try:
            with os.scandir(repo_dir) as entries:
                has_entries = next(entries, None) is not None
        except OSError as exc:
            raise RuntimeError(
                _path_text('unreadable', description=description, exc=exc, repo_dir=repo_dir)
            ) from exc

        if has_entries:
            raise RuntimeError(
                _path_text('invalid_nonempty', description=description, repo_dir=repo_dir)
            )

    parent_dir = os.path.dirname(repo_dir)

    if parent_dir:
        os.makedirs(parent_dir, exist_ok=True)

    command = [git_executable, "clone"]

    if depth is not None:
        try:
            depth_value = int(depth)
        except (TypeError, ValueError):
            depth_value = 0

        if depth_value > 0:
            command.extend(["--depth", str(depth_value)])

    command.extend(["--", str(repo_url)])

    log(_path_text('cloning', description=description))
    log(f"[GIT] URL: {repo_url}")
    log(_path_text('destination', repo_dir=repo_dir))

    with staged_git_clone(repo_dir) as clone:
        try:
            result = subprocess.run(
                [*command, clone],
                env=workspace_git_env(),
                cwd=parent_dir or None,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                stdin=subprocess.DEVNULL,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=clone_timeout,
                shell=False,
            )

        except subprocess.TimeoutExpired as exc:
            raise RuntimeError(
                _path_text('timeout', clone_timeout=clone_timeout, description=description, repo_url=repo_url)
            ) from exc

        except OSError as exc:
            raise RuntimeError(
                _path_text('start_error', description=description, exc=exc)
            ) from exc

        if result.returncode != 0:
            details = (
                result.stderr or result.stdout or
                _path_text('unknown_error')
            ).strip()

            raise RuntimeError(
                _path_text('clone_failed', description=description, details=details, repo_dir=repo_dir, repo_url=repo_url)
            )

    if not git_is_valid(repo_dir):
        raise RuntimeError(
            _path_text('invalid_after_clone', description=description, repo_dir=repo_dir)
        )

    log(
        _path_text('cloned', description=description)
    )
    log(f"      {repo_dir}")

    return repo_dir


# ============================================================
# SELECTED OSCAM SOURCE
# ============================================================

def get_selected_stream_repo_url():
    """Read the selected OSCam repository from config.json."""
    try:
        if os.path.isfile(CONFIG_FILE):
            with open(CONFIG_FILE, "r", encoding="utf-8-sig") as handle:
                config = json.load(handle)

            if not isinstance(config, dict):
                return STREAMBOARD_OSCAM_URL

            selected = config.get(
                "oscam_source",
                "Streamboard Oscam",
            )

            return STREAM_REPO_CHOICES.get(
                selected,
                STREAMBOARD_OSCAM_URL,
            )

    except (OSError, json.JSONDecodeError, AttributeError):
        pass

    return STREAMBOARD_OSCAM_URL


def get_selected_stream_repo_name():
    """Return the name of the selected OSCam repository."""
    url = get_selected_stream_repo_url()

    return next(
        (
            name
            for name, repo_url in STREAM_REPO_CHOICES.items()
            if repo_url == url
        ),
        "Streamboard Oscam",
    )



# Directory creation is explicit in the post-preflight user-runtime setup.

# ============================================================
# DATE / TIME HELPER
# ============================================================

def now():
    """Return the current timestamp."""
    return datetime.now()
