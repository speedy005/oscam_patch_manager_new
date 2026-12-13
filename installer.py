#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
OSCam Patch Manager - Cross-platform installer
Windows and Linux - Python 3.9+

Downloads project files from GitHub, checks Python, installs dependencies
in the system environment when possible, and falls back to .venv.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

OWNER = "speedy005"
REPO = "oscam_patch_manager_new"
BRANCH = "master"

MIN_PYTHON = (3, 9)
TIMEOUT = 30

API_URL = (
    f"https://api.github.com/repos/{OWNER}/{REPO}"
    f"/git/trees/{urllib.parse.quote(BRANCH, safe='')}?recursive=1"
)
RAW_URL = (
    f"https://raw.githubusercontent.com/{OWNER}/{REPO}/"
    f"{urllib.parse.quote(BRANCH, safe='')}/"
)

SKIP_DIRS = {
    ".git", ".github", "__pycache__", ".pytest_cache",
    ".mypy_cache", ".venv", "venv", "env", "node_modules",
}
SKIP_FILES = {
    "installer.py", "installer.sh", "installer.bat",
    "install.py", "install.sh", "install.bat",
    "config.json", "settings.json", "github_config.json", "github_upload_config.json",
    "oscam_rev.txt", "install_counter.txt",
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
        'missing_python': 'Python 3.9 oder neuer wurde nicht gefunden.',
        'system': 'Prüfe System-Python und Abhängigkeiten ...',
        'venv': 'Verwende virtuelle Umgebung .venv ...',
        'success': 'Installation abgeschlossen.',
        'error': 'FEHLER',
        'cancel': 'Installation abgebrochen.',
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
        'missing_python': 'Python 3.9 or newer was not found.',
        'system': 'Checking system Python and dependencies ...',
        'venv': 'Using virtual environment .venv ...',
        'success': 'Installation complete.',
        'error': 'ERROR',
        'cancel': 'Installation cancelled.',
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
        'missing_python': 'Python 3.9 o successivo non trovato.',
        'system': 'Verifica di Python di sistema e delle dipendenze ...',
        'venv': "Utilizzo dell'ambiente virtuale .venv ...",
        'success': 'Installazione completata.',
        'error': 'ERRORE',
        'cancel': 'Installazione annullata.',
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
        'missing_python': 'Δεν βρέθηκε Python 3.9 ή νεότερη.',
        'system': 'Έλεγχος Python συστήματος και εξαρτήσεων ...',
        'venv': 'Χρήση εικονικού περιβάλλοντος .venv ...',
        'success': 'Η εγκατάσταση ολοκληρώθηκε.',
        'error': 'ΣΦΑΛΜΑ',
        'cancel': 'Η εγκατάσταση ακυρώθηκε.',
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
        'missing_python': 'Nie znaleziono Python 3.9 lub nowszego.',
        'system': 'Sprawdzanie systemowego Python i zależności ...',
        'venv': 'Używanie środowiska wirtualnego .venv ...',
        'success': 'Instalacja zakończona.',
        'error': 'BŁĄD',
        'cancel': 'Instalacja anulowana.',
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
        'missing_python': 'Python 3.9 veya daha yeni bir sürüm bulunamadı.',
        'system': 'Sistem Python ve bağımlılıklar kontrol ediliyor ...',
        'venv': '.venv sanal ortamı kullanılıyor ...',
        'success': 'Kurulum tamamlandı.',
        'error': 'HATA',
        'cancel': 'Kurulum iptal edildi.',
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


def run(command, cwd=None, timeout=300, quiet=False):
    try:
        result = subprocess.run(
            command,
            cwd=str(cwd) if cwd else None,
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
            "0 if sys.version_info >= (3, 9) and "
            "sys.version_info.major == 3 else 1)",
        ],
        timeout=10,
        quiet=True,
    )


def find_python():
    candidates = (
        [["py", "-3"], ["python3"], ["python"]]
        if os.name == "nt"
        else [["python3"], ["python"]]
    )
    for command in candidates:
        if python_ok(command):
            return command
    return None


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


def repository_files():
    data = json.loads(request_bytes(API_URL).decode("utf-8"))
    if not isinstance(data, dict) or data.get("truncated"):
        raise RuntimeError(installer_text("invalid_list"))

    result = []
    for item in data.get("tree", []):
        if item.get("type") != "blob":
            continue

        name = item.get("path", "")
        if not name:
            continue

        parts = name.split("/")
        if name.startswith("/") or ".." in parts:
            continue
        if any(part in SKIP_DIRS for part in parts):
            continue

        filename = parts[-1]
        # Generated patches and private working directories belong to the user.
        if parts[0].casefold() in {"backup", "streamboard-git", "oscam-emu-git", "oscam-emu-patched", "tests"}:
            continue
        if parts[0] != "oscam_patch_addons" and (".patch" in filename.casefold()
                or filename.casefold().endswith((".altpatch", ".diff"))):
            continue
        if filename.casefold() in SKIP_FILES:
            continue
        if (Path(filename).suffix.lower() in SKIP_EXTENSIONS
                and name != "speedy_oscam_build.png"
                and not (len(parts)==1 and filename.startswith("CHANGELOG") and filename.endswith(".md"))):
            continue

        result.append("/".join(parts))

    if "main.py" not in result:
        raise RuntimeError(installer_text("main_not_found"))

    return sorted(set(result))


def download_one(relative, root, overwrite):
    parts = relative.split("/")
    if not parts or any(p in ("", ".", "..") for p in parts):
        raise RuntimeError(installer_text("unsafe_path", relative=relative))

    destination = root.joinpath(*parts).resolve()
    destination.relative_to(root.resolve())

    if destination.exists() and not overwrite:
        print(installer_text("skip", relative=relative))
        return False

    destination.parent.mkdir(parents=True, exist_ok=True)
    encoded = "/".join(urllib.parse.quote(p, safe="") for p in parts)
    url = RAW_URL + encoded
    last_error = None

    for attempt in range(3):
        try:
            content = request_bytes(url)
            temporary = destination.with_name(destination.name + ".download")
            temporary.write_bytes(content)
            temporary.replace(destination)
            return True
        except (urllib.error.URLError, OSError, TimeoutError) as exc:
            last_error = exc
            if attempt < 2:
                time.sleep(attempt + 1)

    raise RuntimeError(installer_text("download_failed", relative=relative, last_error=last_error))


def download_project(root, overwrite):
    say("download")
    files = repository_files()
    count = 0

    # Sounds nur installieren, wenn der Ordner noch nicht existiert
    sounds_dir = root / "sounds"
    install_sounds = not sounds_dir.exists()

    if not install_sounds:
        print(installer_text("skip_sounds"))

    # Dateien herunterladen
    for index, relative in enumerate(files, 1):
        parts = relative.split("/")

        # Sounds-Ordner vollständig überspringen, wenn er existiert
        if parts[0].lower() == "sounds" and not install_sounds:
            continue

        if download_one(relative, root, overwrite):
            count += 1

        print(f"[{index}/{len(files)}] {relative}")

    if not (root / "main.py").is_file():
        raise RuntimeError(installer_text("main_missing"))

    print(installer_text("downloaded", count=count, total=len(files)))


def get_venv_python(venv):
    if os.name == "nt":
        return venv / "Scripts" / "python.exe"
    return venv / "bin" / "python"


def install_requirements(command, root):
    requirements = root / "requirements.txt"
    if not requirements.is_file():
        print(installer_text("no_requirements"))
        return True

    if not run(command + ["-m", "pip", "--version"], quiet=True):
        print(installer_text("pip_unavailable"))
        return False

    # Never use sudo or request administrator elevation.
    installed = run(
        command + ["-m", "pip", "install", "-r", str(requirements)],
        cwd=root,
        timeout=900,
    )
    if not installed:
        return False

    return run(command + ["-m", "pip", "check"], cwd=root, timeout=120)


def configure_environment(root, system_python):
    venv = root / ".venv"
    say("system")

    if install_requirements(system_python, root):
        return system_python

    say("venv")

    venv_python = get_venv_python(venv)
    if not venv_python.is_file():
        if venv.exists():
            shutil.rmtree(venv)

        if not run(
            system_python + ["-m", "venv", str(venv)],
            cwd=root,
            timeout=120,
        ):
            raise RuntimeError(
                installer_text("venv_failed")
            )

    if not venv_python.is_file():
        raise RuntimeError(installer_text("venv_incomplete", venv=venv))

    command = [str(venv_python)]
    if not install_requirements(command, root):
        raise RuntimeError(installer_text("dependency_failed"))

    return command


def write_launcher(root, command):
    launch_name = "start_windows.bat" if os.name == "nt" else "start_linux.sh"
    launcher = root / launch_name
    if launcher.is_file() and (root / "first_start.py").is_file() and (root / "first_start.sh").is_file():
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
        launcher = root / "start_windows.bat"

        if using_venv:
            python_line = '".venv\\Scripts\\python.exe" main.py %*'
        elif command == ["py", "-3"]:
            python_line = "py -3 main.py %*"
        elif command == ["python3"]:
            python_line = "python3 main.py %*"
        else:
            python_line = "python main.py %*"

        content = (
            "@echo off\r\n"
            "chcp 65001 >nul\r\n"
            'cd /d "%~dp0"\r\n'
            f"{python_line}\r\n"
            "if errorlevel 1 pause\r\n"
        )
        launcher.write_bytes(content.encode("utf-8"))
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

    say("title")

    if sys.version_info < (3, 9) or sys.version_info.major != 3:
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

    root = (Path(entered).expanduser() if entered else Path.cwd()).resolve()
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

    download_project(root, overwrite)
    command = configure_environment(root, system_python)
    verify_python(command, root)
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
