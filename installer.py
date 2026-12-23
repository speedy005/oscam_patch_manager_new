#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
OSCam Patch Manager - Cross-platform installer
Windows and Linux - Python 3.10-3.15

Downloads a pinned source tree and stages a hash-locked private Python runtime.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import re
import shutil
import subprocess
import tempfile
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from version_metadata import check_version_files, read_marker

# This standalone installer must reject an older pinned tree before copying it.
INSTALL_VERSION = "2.7.7"
OWNER = "speedy005"
REPO = "oscam_patch_manager_new"
# Separate 2.7.7 source snapshot. Publication is a separate release step.
SOURCE_COMMIT = "d1655bea7f9d06189083de46e8fbdb890984f78e"
SOURCE_TREE = "1d087500b656338a41c660e7ca7ee52f8a5d03c2"
COMMIT_PATTERN = re.compile(r"[0-9a-f]{40}\Z")

MIN_PYTHON = (3, 10)
MAX_PYTHON = (3, 15)
TIMEOUT = 30

COMMIT_API_URL = (
    f"https://api.github.com/repos/{OWNER}/{REPO}"
    f"/git/commits/{SOURCE_COMMIT}"
)
TREE_API_URL = "https://api.github.com/repos/{}/{}/git/trees/{{}}?recursive=1".format(OWNER, REPO)
RAW_URL = f"https://raw.githubusercontent.com/{OWNER}/{REPO}/{SOURCE_COMMIT}/"

SKIP_DIRS = {
    ".git", ".github", "__pycache__", ".pytest_cache",
    ".mypy_cache", ".venv", "venv", "env", "node_modules",
    "reports", "--upgrade", "checkpoints", ".installer-state", ".installer-backups",
}
SKIP_FILES = {
    "installer.py", "installer.sh", "installer.bat",
    "install.py", "install.sh", "install.bat",
    "config.json", "settings.json", "github_config.json", "github_upload_config.json",
    "oscam_rev.txt", "install_counter.txt",
    # User launchers are preserved; generated only when absent.
    "start_linux.sh", "start_windows.bat",
}
SKIP_EXTENSIONS = {".zip", ".php", ".png", ".md"}

LANG = "de"

TEXT = {
    'de': {
        'language': 'Sprache / Language / Lingua / Γλώσσα / Język / Dil:\n[1] Deutsch  [2] English  [3] Italiano\n[4] Ελληνικά  [5] Polski  [6] Türkçe',
        'title': 'OSCam Patch Manager - Installer',
        'path': 'Installationsordner (leer = aktueller Ordner): ',
        'overwrite': 'Dateien überschreiben? [j/N]: ',
        'download': 'Lade Projektdateien herunter ...',
        'python': 'Prüfe Python ...',
        'missing_python': 'Python 3.10-3.15 wurde nicht gefunden.',
        'system': 'Prüfe System-Python und Abhängigkeiten ...',
        'venv': 'Verwende virtuelle Umgebung .venv ...',
        'success': 'Installation abgeschlossen.',
        'error': 'FEHLER',
        'cancel': 'Installation abgebrochen.',
        'version_mismatch': 'Die Installationsdateien passen nicht zu Version {version}. Es wurden keine Programmdateien ersetzt.',
        'invalid_list': 'GitHub lieferte eine ungültige oder unvollständige Dateiliste.',
        'main_not_found': 'main.py wurde im Repository nicht gefunden.',
        'unsafe_path': 'Unsicherer Pfad: {relative}',
        'skip': 'Überspringe: {relative}',
        'download_failed': 'Download fehlgeschlagen: {relative}: {last_error}',
        'skip_sounds': 'Überspringe sounds/ (Ordner existiert bereits)',
        'main_missing': 'main.py fehlt nach dem Download.',
        'downloaded': 'Heruntergeladen: {count}/{total}',
        'no_requirements': 'Keine requirements.txt gefunden.',
        'pip_unavailable': 'pip ist nicht verfügbar.',
        'venv_failed': '.venv konnte nicht erstellt werden. Unter Linux python3-venv installieren und den Installer erneut starten.',
        'venv_incomplete': 'Virtuelle Umgebung unvollständig: {venv}',
        'dependency_failed': 'Installation der Abhängigkeiten in .venv fehlgeschlagen.',
        'launcher_created': 'Startdatei erstellt: {name}',
        'python_failed': 'Das ausgewählte Python konnte nicht gestartet werden.',
        'syntax_failed': 'main.py hat die Syntaxprüfung nicht bestanden.',
        'invalid_directory': 'Installationspfad ist kein Ordner: {root}',
        'installed_folder': 'Installationsordner: {root}',
        'press_enter': 'Zum Beenden Enter drücken...',
    },
    'en': {
        'language': 'Sprache / Language / Lingua / Γλώσσα / Język / Dil:\n[1] Deutsch  [2] English  [3] Italiano\n[4] Ελληνικά  [5] Polski  [6] Türkçe',
        'title': 'OSCam Patch Manager - Installer',
        'path': 'Installation folder (empty = current folder): ',
        'overwrite': 'Overwrite files? [y/N]: ',
        'download': 'Downloading project files ...',
        'python': 'Checking Python ...',
        'missing_python': 'Python 3.10-3.15 was not found.',
        'system': 'Checking system Python and dependencies ...',
        'venv': 'Using virtual environment .venv ...',
        'success': 'Installation complete.',
        'error': 'ERROR',
        'cancel': 'Installation cancelled.',
        'version_mismatch': 'The installation files do not match version {version}. No application files were replaced.',
        'invalid_list': 'GitHub returned an invalid or truncated file list.',
        'main_not_found': 'main.py was not found in the repository.',
        'unsafe_path': 'Unsafe path: {relative}',
        'skip': 'Skip: {relative}',
        'download_failed': 'Download failed for {relative}: {last_error}',
        'skip_sounds': 'Skip: sounds/ (folder already exists)',
        'main_missing': 'main.py is missing after download.',
        'downloaded': 'Downloaded: {count}/{total}',
        'no_requirements': 'No requirements.txt found.',
        'pip_unavailable': 'pip is unavailable.',
        'venv_failed': 'Could not create .venv. On Linux, install the python3-venv package and rerun this installer.',
        'venv_incomplete': 'Virtual environment is incomplete: {venv}',
        'dependency_failed': 'Dependency installation failed inside .venv.',
        'launcher_created': 'Launcher created: {name}',
        'python_failed': 'Selected Python could not be started.',
        'syntax_failed': 'main.py failed the syntax check.',
        'invalid_directory': 'Installation path is not a directory: {root}',
        'installed_folder': 'Installation folder: {root}',
        'press_enter': 'Press Enter to exit...',
    },
    'it': {
        'language': 'Sprache / Language / Lingua / Γλώσσα / Język / Dil:\n[1] Deutsch  [2] English  [3] Italiano\n[4] Ελληνικά  [5] Polski  [6] Türkçe',
        'title': 'OSCam Patch Manager - Installazione',
        'path': 'Cartella di installazione (vuoto = cartella corrente): ',
        'overwrite': 'Sovrascrivere i file? [s/N]: ',
        'download': 'Download dei file del progetto ...',
        'python': 'Verifica di Python ...',
        'missing_python': 'Python 3.10-3.15 non trovato.',
        'system': 'Verifica di Python di sistema e delle dipendenze ...',
        'venv': "Utilizzo dell'ambiente virtuale .venv ...",
        'success': 'Installazione completata.',
        'error': 'ERRORE',
        'cancel': 'Installazione annullata.',
        'version_mismatch': 'I file di installazione non corrispondono alla versione {version}. Nessun file del programma è stato sostituito.',
        'invalid_list': 'GitHub ha restituito un elenco di file non valido o incompleto.',
        'main_not_found': 'main.py non trovato nel repository.',
        'unsafe_path': 'Percorso non sicuro: {relative}',
        'skip': 'Salta: {relative}',
        'download_failed': 'Download non riuscito: {relative}: {last_error}',
        'skip_sounds': 'Salta sounds/ (cartella già esistente)',
        'main_missing': 'main.py manca dopo il download.',
        'downloaded': 'Scaricati: {count}/{total}',
        'no_requirements': 'requirements.txt non trovato.',
        'pip_unavailable': 'pip non disponibile.',
        'venv_failed': 'Impossibile creare .venv. Su Linux installare python3-venv e riavviare il programma di installazione.',
        'venv_incomplete': 'Ambiente virtuale incompleto: {venv}',
        'dependency_failed': 'Installazione delle dipendenze in .venv non riuscita.',
        'launcher_created': 'File di avvio creato: {name}',
        'python_failed': 'Impossibile avviare Python selezionato.',
        'syntax_failed': 'main.py non ha superato il controllo sintattico.',
        'invalid_directory': 'Il percorso di installazione non è una cartella: {root}',
        'installed_folder': 'Cartella di installazione: {root}',
        'press_enter': 'Premere Invio per uscire...',
    },
    'gr': {
        'language': 'Sprache / Language / Lingua / Γλώσσα / Język / Dil:\n[1] Deutsch  [2] English  [3] Italiano\n[4] Ελληνικά  [5] Polski  [6] Türkçe',
        'title': 'OSCam Patch Manager - Εγκατάσταση',
        'path': 'Φάκελος εγκατάστασης (κενό = τρέχων φάκελος): ',
        'overwrite': 'Αντικατάσταση αρχείων; [ν/Ο]: ',
        'download': 'Λήψη αρχείων του έργου ...',
        'python': 'Έλεγχος Python ...',
        'missing_python': 'Δεν βρέθηκε Python 3.10-3.15.',
        'system': 'Έλεγχος Python συστήματος και εξαρτήσεων ...',
        'venv': 'Χρήση εικονικού περιβάλλοντος .venv ...',
        'success': 'Η εγκατάσταση ολοκληρώθηκε.',
        'error': 'ΣΦΑΛΜΑ',
        'cancel': 'Η εγκατάσταση ακυρώθηκε.',
        'version_mismatch': 'Τα αρχεία εγκατάστασης δεν αντιστοιχούν στην έκδοση {version}. Δεν αντικαταστάθηκαν αρχεία του προγράμματος.',
        'invalid_list': 'Το GitHub επέστρεψε μη έγκυρη ή ελλιπή λίστα αρχείων.',
        'main_not_found': 'Το main.py δεν βρέθηκε στο αποθετήριο.',
        'unsafe_path': 'Μη ασφαλής διαδρομή: {relative}',
        'skip': 'Παράλειψη: {relative}',
        'download_failed': 'Αποτυχία λήψης: {relative}: {last_error}',
        'skip_sounds': 'Παράλειψη sounds/ (ο φάκελος υπάρχει ήδη)',
        'main_missing': 'Το main.py λείπει μετά τη λήψη.',
        'downloaded': 'Λήφθηκαν: {count}/{total}',
        'no_requirements': 'Δεν βρέθηκε requirements.txt.',
        'pip_unavailable': 'Το pip δεν είναι διαθέσιμο.',
        'venv_failed': 'Αδυναμία δημιουργίας .venv. Στο Linux εγκαταστήστε το python3-venv και εκτελέστε ξανά την εγκατάσταση.',
        'venv_incomplete': 'Ελλιπές εικονικό περιβάλλον: {venv}',
        'dependency_failed': 'Αποτυχία εγκατάστασης εξαρτήσεων στο .venv.',
        'launcher_created': 'Δημιουργήθηκε αρχείο εκκίνησης: {name}',
        'python_failed': 'Αδυναμία εκκίνησης της επιλεγμένης Python.',
        'syntax_failed': 'Το main.py απέτυχε στον συντακτικό έλεγχο.',
        'invalid_directory': 'Η διαδρομή εγκατάστασης δεν είναι φάκελος: {root}',
        'installed_folder': 'Φάκελος εγκατάστασης: {root}',
        'press_enter': 'Πατήστε Enter για έξοδο...',
    },
    'pl': {
        'language': 'Sprache / Language / Lingua / Γλώσσα / Język / Dil:\n[1] Deutsch  [2] English  [3] Italiano\n[4] Ελληνικά  [5] Polski  [6] Türkçe',
        'title': 'OSCam Patch Manager - Instalator',
        'path': 'Folder instalacji (puste = bieżący folder): ',
        'overwrite': 'Nadpisać pliki? [t/N]: ',
        'download': 'Pobieranie plików projektu ...',
        'python': 'Sprawdzanie Python ...',
        'missing_python': 'Nie znaleziono Python 3.10-3.15.',
        'system': 'Sprawdzanie systemowego Python i zależności ...',
        'venv': 'Używanie środowiska wirtualnego .venv ...',
        'success': 'Instalacja zakończona.',
        'error': 'BŁĄD',
        'cancel': 'Instalacja anulowana.',
        'version_mismatch': 'Pliki instalacyjne nie odpowiadają wersji {version}. Nie zastąpiono żadnych plików programu.',
        'invalid_list': 'GitHub zwrócił nieprawidłową lub niepełną listę plików.',
        'main_not_found': 'Nie znaleziono main.py w repozytorium.',
        'unsafe_path': 'Niebezpieczna ścieżka: {relative}',
        'skip': 'Pominięto: {relative}',
        'download_failed': 'Pobieranie nie powiodło się: {relative}: {last_error}',
        'skip_sounds': 'Pominięto sounds/ (folder już istnieje)',
        'main_missing': 'Brak main.py po pobraniu.',
        'downloaded': 'Pobrano: {count}/{total}',
        'no_requirements': 'Nie znaleziono requirements.txt.',
        'pip_unavailable': 'pip jest niedostępny.',
        'venv_failed': 'Nie można utworzyć .venv. W Linux zainstaluj python3-venv i uruchom instalator ponownie.',
        'venv_incomplete': 'Niekompletne środowisko wirtualne: {venv}',
        'dependency_failed': 'Instalacja zależności w .venv nie powiodła się.',
        'launcher_created': 'Utworzono plik startowy: {name}',
        'python_failed': 'Nie można uruchomić wybranego Python.',
        'syntax_failed': 'main.py nie przeszedł kontroli składni.',
        'invalid_directory': 'Ścieżka instalacji nie jest folderem: {root}',
        'installed_folder': 'Folder instalacji: {root}',
        'press_enter': 'Naciśnij Enter, aby zakończyć...',
    },
    'tr': {
        'language': 'Sprache / Language / Lingua / Γλώσσα / Język / Dil:\n[1] Deutsch  [2] English  [3] Italiano\n[4] Ελληνικά  [5] Polski  [6] Türkçe',
        'title': 'OSCam Patch Manager - Kurulum',
        'path': 'Kurulum klasörü (boş = geçerli klasör): ',
        'overwrite': 'Dosyaların üzerine yazılsın mı? [e/H]: ',
        'download': 'Proje dosyaları indiriliyor ...',
        'python': 'Python kontrol ediliyor ...',
        'missing_python': 'Python 3.10-3.15 bulunamadı.',
        'system': 'Sistem Python ve bağımlılıklar kontrol ediliyor ...',
        'venv': '.venv sanal ortamı kullanılıyor ...',
        'success': 'Kurulum tamamlandı.',
        'error': 'HATA',
        'cancel': 'Kurulum iptal edildi.',
        'version_mismatch': 'Kurulum dosyaları {version} sürümüyle eşleşmiyor. Hiçbir program dosyası değiştirilmedi.',
        'invalid_list': 'GitHub geçersiz veya eksik bir dosya listesi döndürdü.',
        'main_not_found': 'main.py depoda bulunamadı.',
        'unsafe_path': 'Güvenli olmayan yol: {relative}',
        'skip': 'Atlanıyor: {relative}',
        'download_failed': 'İndirme başarısız: {relative}: {last_error}',
        'skip_sounds': 'sounds/ atlanıyor (klasör zaten var)',
        'main_missing': 'İndirmeden sonra main.py eksik.',
        'downloaded': 'İndirildi: {count}/{total}',
        'no_requirements': 'requirements.txt bulunamadı.',
        'pip_unavailable': 'pip kullanılamıyor.',
        'venv_failed': '.venv oluşturulamadı. Linux üzerinde python3-venv paketini kurup yükleyiciyi yeniden çalıştırın.',
        'venv_incomplete': 'Sanal ortam eksik: {venv}',
        'dependency_failed': '.venv içinde bağımlılık kurulumu başarısız.',
        'launcher_created': 'Başlatıcı oluşturuldu: {name}',
        'python_failed': 'Seçilen Python başlatılamadı.',
        'syntax_failed': 'main.py sözdizimi denetiminden geçemedi.',
        'invalid_directory': 'Kurulum yolu bir klasör değil: {root}',
        'installed_folder': 'Kurulum klasörü: {root}',
        'press_enter': 'Çıkmak için Enter tuşuna basın...',
    },
}

LANGUAGE_CHOICES = {
    "1": "de", "2": "en", "3": "it",
    "4": "gr", "5": "pl", "6": "tr",
}

YES_ANSWERS = {
    "de": {"j", "ja"},
    "en": {"y", "yes"},
    "it": {"s", "si", "sì"},
    "gr": {"ν", "ναι"},
    "pl": {"t", "tak"},
    "tr": {"e", "evet"},
}

def installer_text(key, **kwargs):
    return TEXT[LANG][key].format(**kwargs)

def select_language(answer):
    return LANGUAGE_CHOICES.get(answer.strip(), "de")

def confirm_overwrite(answer, language):
    return answer.strip().lower() in (
        YES_ANSWERS.get(language, set()) | {"j", "ja", "y", "yes"}
    )


def say(key):
    print(TEXT[LANG].get(key, key))


def run(command, cwd=None, timeout=300, quiet=False, env=None):
    try:
        result = subprocess.run(
            command,
            cwd=str(cwd) if cwd else None,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            check=False,
        )
        if result.stdout and not quiet:
            print(result.stdout.rstrip())
        return result.returncode == 0
    except (OSError, subprocess.SubprocessError) as exc:
        if not quiet:
            print(f"{TEXT[LANG]['error']}: {exc}")
        return False


def python_ok(command):
    return run(
        command + [
            "-c",
            "import sys; raise SystemExit("
            f"0 if {MIN_PYTHON!r} <= sys.version_info[:2] <= {MAX_PYTHON!r} else 1)",
        ],
        timeout=10,
        quiet=True,
    )


def find_python():
    # Select the lock and build its venv with the same interpreter.
    command = [sys.executable]
    return command if python_ok(command) else None


def request_bytes(url):
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "OSCam-Patch-Manager-Installer",
            "Accept": "application/vnd.github+json",
        },
    )
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
        return response.read()


def required_files():
    from installer_runtime import select_lock_name
    return {"main.py", "first_start.py", "paths.py", "version.txt", "requirements.txt",
            "installer_runtime.py", "version_metadata.py", "signed_updates.py",
            "platform_services.py", "config_manager.py", "application_services.py",
            "update_installation.py", "oscam_source_integration.py", "patch_operations.py", "patch_plan.py", "git_patch.py", "source_upload.py",
            "rule_updates.py", "rule_update_ui.py",
            "gui_diagnostic_text.py", "gui_screen_fit.py", select_lock_name()}


def repository_files():
    # The source revision is pinned in the installer. Tree and commit metadata
    # are checked separately; a branch name is never resolved at install time.
    if not COMMIT_PATTERN.fullmatch(SOURCE_COMMIT) or not COMMIT_PATTERN.fullmatch(SOURCE_TREE):
        raise RuntimeError(installer_text("invalid_list"))
    commit = json.loads(request_bytes(COMMIT_API_URL).decode("utf-8"))
    if (not isinstance(commit, dict)
            or commit.get("sha") != SOURCE_COMMIT
            or not isinstance(commit.get("tree"), dict)
            or commit["tree"].get("sha") != SOURCE_TREE):
        raise RuntimeError(installer_text("invalid_list"))
    expected_tree_sha = commit["tree"]["sha"]
    tree_url = TREE_API_URL.format(expected_tree_sha)
    data = json.loads(request_bytes(tree_url).decode("utf-8"))
    if (not isinstance(data, dict) or data.get("truncated")
            or data.get("sha") != expected_tree_sha
            or not isinstance(data.get("tree"), list)):
        raise RuntimeError(installer_text("invalid_list"))

    # Rebuild every Git tree object from the recursive API entries. This catches
    # omitted, duplicated, reordered or substituted tree entries even when the
    # response repeats the expected root-tree SHA in its metadata.
    raw_entries = {}
    children = {"": []}
    directory_sha = {}
    allowed_modes = {
        ("tree", "040000"), ("blob", "100644"), ("blob", "100755"),
        ("blob", "120000"), ("commit", "160000"),
    }
    for item in data["tree"]:
        if not isinstance(item, dict):
            raise RuntimeError(installer_text("invalid_list"))
        kind = item.get("type")
        name = item.get("path")
        mode = item.get("mode")
        oid = item.get("sha")
        if kind not in {"blob", "tree", "commit"}:
            raise RuntimeError(installer_text("invalid_list"))
        if not isinstance(name, str) or not name or name.startswith("/") or "\\" in name:
            raise RuntimeError(installer_text("invalid_list"))
        parts = name.split("/")
        if any(part in ("", ".", "..") for part in parts):
            raise RuntimeError(installer_text("invalid_list"))
        if (not isinstance(oid, str) or not COMMIT_PATTERN.fullmatch(oid)
                or (kind, mode) not in allowed_modes):
            raise RuntimeError(installer_text("invalid_list"))
        if name in raw_entries:
            raise RuntimeError(installer_text("invalid_list"))
        raw_entries[name] = (kind, mode, oid)
        if kind == "tree":
            directory_sha[name] = oid
            children.setdefault(name, [])
        parent = "/".join(parts[:-1])
        children.setdefault(parent, []).append((parts[-1], kind, mode, oid))

    for name in raw_entries:
        parent = "/".join(name.split("/")[:-1])
        if parent and parent not in directory_sha:
            raise RuntimeError(installer_text("invalid_list"))

    def rebuilt_tree_sha(path):
        entries = children.get(path)
        if entries is None:
            raise RuntimeError(installer_text("invalid_list"))
        encoded = []
        for entry_name, kind, mode, oid in entries:
            if kind == "tree":
                if rebuilt_tree_sha("/".join(filter(None, (path, entry_name))) ) != oid:
                    raise RuntimeError(installer_text("invalid_list"))
            canonical_mode = "40000" if mode == "040000" else mode
            encoded.append((entry_name.encode("utf-8") + (b"/" if kind == "tree" else b"\0"),
                            canonical_mode.encode("ascii") + b" " + entry_name.encode("utf-8")
                            + b"\0" + bytes.fromhex(oid)))
        body = b"".join(value for _, value in sorted(encoded, key=lambda pair: pair[0]))
        header = b"tree " + str(len(body)).encode("ascii") + b"\0"
        return hashlib.sha1(header + body).hexdigest()

    if not hmac.compare_digest(rebuilt_tree_sha(""), expected_tree_sha):
        raise RuntimeError(installer_text("invalid_list"))

    result = {}
    for name, (kind, mode, blob_sha) in raw_entries.items():
        if kind != "blob":
            continue
        parts = name.split("/")
        if any(part in SKIP_DIRS for part in parts):
            continue
        filename = parts[-1]
        if parts[0].casefold() in {"backup", "streamboard-git", "oscam-emu-git", "oscam-emu-patched", "tests"}:
            continue
        if parts[0] != "oscam_patch_addons" and (".patch" in filename.casefold()
                or filename.casefold().endswith((".altpatch", ".diff"))):
            continue
        if filename.casefold() in SKIP_FILES:
            continue
        if (Path(filename).suffix.lower() in SKIP_EXTENSIONS
                and name != "speedy_oscam_build.png"
                and not (len(parts) == 1 and filename.startswith("CHANGELOG") and filename.endswith(".md"))):
            continue
        # Symlinks and other non-regular project files are not installed.
        if mode not in {"100644", "100755"}:
            raise RuntimeError(installer_text("invalid_list"))
        result[name] = (blob_sha, mode)

    required = required_files()
    if not required.issubset(result):
        raise RuntimeError(installer_text("invalid_list"))
    return sorted((name, sha, mode) for name, (sha, mode) in result.items())


def git_blob_sha1(content):
    header = b"blob " + str(len(content)).encode("ascii") + b"\0"
    return hashlib.sha1(header + content).hexdigest()


def _safe_destination(root, relative):
    parts = relative.split("/")
    if not parts or any(part in ("", ".", "..") for part in parts) or "\\" in relative:
        raise RuntimeError(installer_text("unsafe_path", relative=relative))
    root = Path(root).resolve()
    destination = root.joinpath(*parts)
    try:
        destination.relative_to(root)
    except ValueError as exc:
        raise RuntimeError(installer_text("unsafe_path", relative=relative)) from exc
    cursor = root
    for part in parts:
        cursor = cursor / part
        if cursor.is_symlink():
            raise RuntimeError(f"Refusing symlink in installer destination: {relative}")
    return destination


def _fetch_verified(relative, expected_blob_sha):
    if not isinstance(expected_blob_sha, str) or not COMMIT_PATTERN.fullmatch(expected_blob_sha):
        raise RuntimeError(installer_text("invalid_list"))
    encoded = "/".join(urllib.parse.quote(part, safe="") for part in relative.split("/"))
    url = RAW_URL + encoded
    last_error = None
    for attempt in range(3):
        try:
            content = request_bytes(url)
            actual = git_blob_sha1(content)
            if not hmac.compare_digest(actual, expected_blob_sha):
                raise RuntimeError(
                    f"GitHub blob hash mismatch for {relative}: expected {expected_blob_sha}, got {actual}"
                )
            return content
        except RuntimeError:
            raise
        except (urllib.error.URLError, OSError, TimeoutError) as exc:
            last_error = exc
            if attempt < 2:
                time.sleep(attempt + 1)
    raise RuntimeError(installer_text("download_failed", relative=relative, last_error=last_error))


def download_one(relative, expected_blob_sha, root, overwrite):
    root = Path(root)
    destination = _safe_destination(root, relative)
    if destination.exists() and not overwrite:
        print(installer_text("skip", relative=relative))
        return False
    if destination.exists() and not destination.is_file():
        raise RuntimeError(f"Refusing non-file installer destination: {relative}")
    content = _fetch_verified(relative, expected_blob_sha)
    destination.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=".opm-install-", suffix=".tmp", dir=destination.parent)
    temporary = Path(temp_name)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, destination)
    finally:
        temporary.unlink(missing_ok=True)
    return True


def download_project(root, overwrite, *, system_python=None):
    from installer_runtime import check_install_path
    root = Path(root).resolve()
    check_install_path(root, LANG)
    say("download")
    root.mkdir(parents=True, exist_ok=True)
    files = repository_files()
    if not files:
        raise RuntimeError(installer_text("invalid_list"))

    sounds_dir = root / "sounds"
    install_sounds = not sounds_dir.exists()
    if not install_sounds:
        print(installer_text("skip_sounds"))

    stage = Path(tempfile.mkdtemp(prefix=".opm-install-stage-", dir=root.parent))
    staged = []
    skipped = []
    committed = []
    backups = {}
    completed = False
    try:
        for index, (relative, blob_sha, mode) in enumerate(files, 1):
            parts = relative.split("/")
            destination = _safe_destination(root, relative)
            if parts[0].lower() == "sounds" and not install_sounds:
                skipped.append((relative, destination))
                continue
            if relative in {"first_start.sh", "start_wsl.sh"} and destination.exists():
                skipped.append((relative, destination))
                continue
            if destination.exists() and not overwrite:
                skipped.append((relative, destination))
                print(installer_text("skip", relative=relative))
            else:
                if destination.exists() and not destination.is_file():
                    raise RuntimeError(f"Refusing non-file installer destination: {relative}")
                content = _fetch_verified(relative, blob_sha)
                stage_path = stage.joinpath(*parts)
                stage_path.parent.mkdir(parents=True, exist_ok=True)
                with stage_path.open("xb") as stream:
                    stream.write(content)
                    stream.flush()
                    os.fsync(stream.fileno())
                if mode == "100755":
                    stage_path.chmod(0o755)
                else:
                    stage_path.chmod(0o644)
                staged.append((relative, destination, stage_path))
            print(f"[{index}/{len(files)}] {relative}")

        available = {relative for relative, _, _ in staged}
        available.update(relative for relative, _ in skipped if _safe_destination(root, relative).is_file())
        required = required_files()
        if not required.issubset(available):
            raise RuntimeError(installer_text("invalid_list"))
        # Verify the effective installation, including any files kept by the user.
        effective = {name: path for name, _, path in staged}
        effective.update(skipped)
        blobs = {name: sha for name, sha, _ in files}
        try:
            check_version_files(read_marker(effective["version.txt"]),
                                read_marker(effective["paths.py"]), INSTALL_VERSION)
            for name in required:
                if git_blob_sha1(effective[name].read_bytes()) != blobs[name]:
                    raise ValueError(name)
        except (ValueError, OSError, RuntimeError) as exc:
            raise RuntimeError(installer_text("version_mismatch", version=INSTALL_VERSION)) from exc

        from installer_runtime import _strict_lock_path, select_lock_name, diagnostic
        lock_root = effective[select_lock_name()].parent
        try:
            _strict_lock_path(lock_root)
        except (OSError, RuntimeError) as exc:
            raise RuntimeError(diagnostic(LANG, "lock")) from exc

        def activate(command):
            # Installation may take minutes. Verify the effective inputs again
            # while the old runtime and the source preimages are recoverable.
            retained = dict(skipped)
            for name, path in effective.items():
                if name not in required and name in retained:
                    continue
                if path.is_symlink() or git_blob_sha1(path.read_bytes()) != blobs[name]:
                    raise RuntimeError(installer_text("invalid_list"))
            # All files are fetched and hash-checked before the first destination changes.
            backup_root = stage / ".preimages"
            for relative, destination, stage_path in staged:
                destination.parent.mkdir(parents=True, exist_ok=True)
                _safe_destination(root, relative)
                if destination.exists():
                    backup = backup_root.joinpath(*relative.split("/"))
                    backup.parent.mkdir(parents=True, exist_ok=True)
                    os.replace(destination, backup)
                    backups[destination] = backup
                try:
                    os.replace(stage_path, destination)
                    committed.append(destination)
                except Exception:
                    if destination in backups and backups[destination].exists():
                        os.replace(backups[destination], destination)
                        backups.pop(destination, None)
                    raise
            # A concurrent change of a retained file must fail the transaction.
            check_version_files(read_marker(root / "version.txt"),
                                read_marker(root / "paths.py"), INSTALL_VERSION)
            if command is not None:
                verify_python(command, root)

        if system_python is None:
            activate(None)  # source-only download
        else:
            command = configure_environment(root, system_python, lock_root=lock_root, on_verified=activate)
        completed = True
    except BaseException:
        for destination in reversed(committed):
            try:
                destination.unlink(missing_ok=True)
                backup = backups.pop(destination, None)
                if backup is not None and backup.exists():
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    os.replace(backup, destination)
            except OSError:
                # Preserve the transaction staging directory for manual recovery.
                raise RuntimeError(f"Installer rollback failed; recovery data retained at {stage}")
        raise
    finally:
        if completed or not backups:
            shutil.rmtree(stage, ignore_errors=True)

    print(installer_text("downloaded", count=len(staged), total=len(files)))
    if system_python is not None:
        return command


def get_venv_python(venv):
    if os.name == "nt":
        return venv / "Scripts" / "python.exe"
    return venv / "bin" / "python"


def install_requirements(command, root, lock):
    """Install only from the platform lock selected by installer_runtime."""
    from installer_runtime import _strict_lock_path
    if Path(lock) != _strict_lock_path(Path(root)):
        return False
    if not run(command + ["-m", "pip", "--version"], quiet=True):
        print(installer_text("pip_unavailable"))
        return False
    return run(
        command + ["-m", "pip", "install", "--require-hashes",
                   "--only-binary=:all:", "-r", str(lock)],
        cwd=root,
        timeout=1800,
    ) and run(command + ["-m", "pip", "check"], cwd=root, timeout=180)


def configure_environment(root, system_python, *, lock_root=None, on_verified=None):
    """Stage and validate a private hash-locked runtime before recoverable activation."""
    say("venv")
    try:
        from installer_runtime import install_locked_runtime
        return install_locked_runtime(root, system_python, run, language=LANG,
                                      lock_root=lock_root, on_verified=on_verified)
    except (OSError, RuntimeError) as exc:
        raise RuntimeError(installer_text("dependency_failed") + f" ({exc})") from exc


def windows_launcher(using_venv, command):
    # Keep paths relative to this script, including after moving an installation.
    exe = (r'"%~dp0.venv\Scripts\python.exe"' if using_venv else
           'py.exe -3' if command == ['py', '-3'] else
           'python3.exe' if command == ['python3'] else 'python.exe')
    return (
        "@echo off\r\n"
        "setlocal EnableExtensions DisableDelayedExpansion\r\n"
        'pushd "%~dp0" || exit /b 1\r\n'
        f'{exe} "%~dp0main.py" %*\r\n'
        'set "RC=%errorlevel%"\r\n'
        'popd\r\n'
        'if not "%RC%"=="0" if not "%~1"=="--check-only" pause\r\n'
        'exit /b %RC%\r\n'
    ).encode("ascii")


def write_launcher(root, command):
    launch_name = "start_windows.bat" if os.name == "nt" else "start_linux.sh"
    launcher = root / launch_name
    if os.name == "nt" and launcher.is_symlink():
        raise RuntimeError(f"Unsafe launcher path: {launcher}")
    legacy_windows = (
        os.name == "nt" and launcher.is_file()
        and hashlib.sha256(launcher.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        in {
            "935885cba1f9f472333f30b432c076aeecbea97d030a939f6af3ba4b741ed964",
            "d4d767fae245b2a52ea38413852f6144013c02e80cdba8de29c3930390e87fb3",
        }
    )
    if launcher.is_file() and not legacy_windows and (os.name == "nt" or (
            (root / "first_start.py").is_file() and (root / "first_start.sh").is_file())):
        if os.name != "nt":
            launcher.chmod(0o755)
        print(installer_text("launcher_created", name=launch_name))
        return
    venv_python = get_venv_python(root / ".venv")
    using_venv = (
        len(command) == 1
        and Path(command[0]).resolve() == venv_python.resolve()
    )

    if os.name == "nt":
        launcher.write_bytes(windows_launcher(using_venv, command))
    else:
        launcher = root / "start_linux.sh"

        if using_venv:
            python_line = (
                'exec "$SCRIPT_DIR/.venv/bin/python" '
                '"$SCRIPT_DIR/main.py" "$@"'
            )
        else:
            if command == ["py", "-3"]:
                executable = "py -3"
            elif command == ["python3"]:
                executable = "python3"
            else:
                executable = "python"
            python_line = (
                f'exec {executable} "$SCRIPT_DIR/main.py" "$@"'
            )

        content = (
            "#!/bin/sh\n"
            'SCRIPT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"\n'
            'cd "$SCRIPT_DIR" || exit 1\n'
            f"{python_line}\n"
        )
        launcher.write_bytes(content.encode("utf-8"))
        launcher.chmod(0o755)

    print(installer_text("launcher_created", name=launcher.name))


def verify_python(command, root):
    if not run(command + ["--version"], cwd=root, timeout=15):
        raise RuntimeError(installer_text("python_failed"))

    if not run(
        command + ["-m", "py_compile", "main.py"],
        cwd=root,
        timeout=30,
    ):
        raise RuntimeError(installer_text("syntax_failed"))


def main():
    global LANG

    print(TEXT["de"]["language"])
    try:
        LANG = select_language(input("> "))
    except (EOFError, KeyboardInterrupt):
        return 1

    print(installer_text("title"), INSTALL_VERSION)

    if not MIN_PYTHON <= sys.version_info[:2] <= MAX_PYTHON:
        say("missing_python")
        return 1

    system_python = find_python()
    if system_python is None:
        say("missing_python")
        return 1

    say("python")
    run(system_python + ["--version"], timeout=10)

    try:
        entered = input(TEXT[LANG]["path"]).strip()
    except (EOFError, KeyboardInterrupt):
        say("cancel")
        return 1

    if os.name == "nt" and len(entered) >= 2 and entered[0] == entered[-1] == '"':
        entered = entered[1:-1]
    root = (Path(entered).expanduser() if entered else Path.cwd()).resolve()
    from installer_runtime import check_install_path
    check_install_path(root, LANG)
    if root.exists() and not root.is_dir():
        raise RuntimeError(installer_text("invalid_directory", root=root))
    root.mkdir(parents=True, exist_ok=True)

    overwrite = True
    if any(root.iterdir()):
        try:
            answer = input(TEXT[LANG]["overwrite"]).strip().lower()
        except (EOFError, KeyboardInterrupt):
            answer = ""
        overwrite = confirm_overwrite(answer, LANG)

    from installer_runtime import recover_pending_runtime
    # Resolve an interrupted private-runtime migration before replacing source files.
    recover_pending_runtime(root)
    command = download_project(root, overwrite, system_python=system_python)
    write_launcher(root, command)

    say("success")
    print(installer_text("installed_folder", root=root))
    return 0


if __name__ == "__main__":
    try:
        code = main()
    except KeyboardInterrupt:
        say("cancel")
        code = 130
    except Exception as exc:
        print(f"{TEXT[LANG]['error']}: {exc}")
        code = 1

    if code:
        try:
            input(installer_text("press_enter"))
        except (EOFError, KeyboardInterrupt):
            pass

    raise SystemExit(code)
