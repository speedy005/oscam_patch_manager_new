"""OSCam Patch Manager module fragment: Startup checks, dependency bootstrap, and system helpers."""

# Explicit module imports (kept broad for compatibility with legacy callbacks).
import ctypes
import glob
import importlib.util
import io
import json
import locale
import os
import platform
import random
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import zipfile
from PyQt6.QtCore import QDateTime, QEasingCurve, QObject, QPoint, QPropertyAnimation, QRect, QSize, QThread, QTime, QTimer, QUrl, Qt, pyqtProperty, pyqtSignal
from PyQt6.QtGui import QColor, QFont, QIcon, QPainter, QPen, QPolygon, QTextCursor
from PyQt6.QtWidgets import QApplication, QCheckBox, QDialog, QDialogButtonBox, QFileDialog, QFormLayout, QFrame, QGraphicsColorizeEffect, QGridLayout, QGroupBox, QHBoxLayout, QLabel, QLayout, QLineEdit, QMessageBox, QProgressBar, QPushButton, QSizePolicy, QSlider, QTextEdit, QVBoxLayout, QWidget, QWidgetItem
from datetime import datetime, timezone

from paths import CONFIG_FILE

import os
import sys
import platform
import importlib.util 
# ============================================================
# QT / PLATTFORM-UMGEBUNG
# ============================================================
# Windows benötigt für problematische OpenGL-Treiber den Software-Renderer.
# Unter Linux darf QT_QPA_PLATFORM NICHT auf "windows" gesetzt werden.
# Wenn der Benutzer QT_QPA_PLATFORM bereits gesetzt hat, bleibt diese Wahl
# unangetastet.
if platform.system() == "Windows":
    os.environ.setdefault("QT_QUICK_BACKEND", "software")
    os.environ.setdefault("QT_OPENGL", "software")
    os.environ.setdefault("QT_ENABLE_HIGHDPI_SCALING", "0")
#!/usr/bin/env python3
# =====================================================================
#  OSCam Emu Patch Generator
#
#  Copyright (c) 2026 speedy005
#
#  Author: speedy005
#
#  License: MIT
#
#  IMPORTANT NOTICE:
#  This project is Open Source under the MIT License.
#  The author name "speedy005" must NOT be removed, changed,
#  or replaced in any modified or redistributed version.
#
#  Any redistribution or modification must retain this
#  copyright notice and author attribution.
#
#  THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
#  EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
#  MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
# =====================================================================
import sys
import os
import json
import shutil
# ============================================================
# FULL BOOTSTRAP CLEAN VERSION
# ============================================================

import sys
import os
import platform
import subprocess
import shutil
import threading
import ctypes
import json
import zipfile
import io

# --- GLOBALE VARIABLEN & CONFIG ---
HAS_SOUND_SUPPORT = False
CONFIG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")
_SETTINGS_CACHE = {}  # Speicher-Cache für bessere Performance

ONLINE_PATCHES = {
    "speedy005 (Master)": "https://raw.githubusercontent.com/speedy005/oscam-emu-patch/refs/heads/master/oscam-emu.patch",
    "OSCam-Mirror (Master)": "https://raw.githubusercontent.com/oscam-mirror/oscam-emu-patch/refs/heads/master/oscam-emu.patch",
    "speedy005 (EMU 802)": "https://raw.githubusercontent.com/speedy005/oscam-emu-patch/refs/heads/master/oscam-emu-802.patch",
    "speedy005 (EMU 803)": "https://raw.githubusercontent.com/speedy005/oscam-emu-patch/refs/heads/master/oscam-emu-803.patch",
}

REQUIRED_PACKAGES = [
    "PyQt6",
    "requests",
    "packaging",
    "psutil",
    "urllib3",
    "cryptography",
]

REQUIRED_TOOLS = [
    "git",
    "patch",
    "zip",
    "ssh",
]

# ============================================================
# SYSTEM & ENVIRONMENT
# ============================================================


_BOOTSTRAP_TEXTS = {'de': {'python_required': '⚠️ [FEHLER] Python 3.9 oder höher wird zwingend benötigt!',
        'python_version': 'Aktuelle Version: {major}.{minor}',
        'windows_tip': '\nTipp für Windows 11: Öffne die Eingabeaufforderung (cmd) als Admin',
        'python_command': 'und tippe folgenden Befehl ein, um Python zu aktualisieren:',
        'git_install': '[AUTO-INSTALL] Git für Windows fehlt und wird jetzt installiert...',
        'git_wait': '[AUTO-INSTALL] Bitte warten, dieser Vorgang dauert ca. 1-2 Minuten...',
        'git_success': '[✓] Git für Windows erfolgreich installiert!',
        'environment': '[SYSTEM] Aktualisiere Umgebungsvariablen im RAM...',
        'git_failed': '[!] Automatische Git-Installation via winget fehlgeschlagen.',
        'error_details': '[!] Fehler-Details: {error}',
        'git_manual': '[!] Bitte installiere Git manuell über https://git-scm.com',
        'git_error': '[!] Unerwarteter Fehler bei der Git-Installation: {error}',
        'install_packages': 'Installiere fehlende Python-Pakete:',
        'pip_warning': '[WARNUNG] Konnte pip nicht aktualisieren, fahre mit Paketinstallation fort...',
        'missing_tools': 'Fehlende Werkzeuge:',
        'file_limit': '[SYSTEM] File-Limit von {soft} auf {target} erhöht.',
        'file_limit_error': '[WARNUNG] Konnte File-Limit nicht erhöhen: {error}',
        'save_error': 'Fehler beim Speichern: {error}',
        'font_check': '[SYSTEM] Prüfe Emoji-Schriftart...',
        'font_installed': '[✓] Schriftart installiert ({scope})',
        'font_error': '[!] Font-Installation Fehler: {error}',
        'tool_test': '\n[ ] Starte Funktionstest der Tools...',
        'tool_missing': '[!] {tool} nicht im PATH gefunden.',
        'tool_error': '[!] {tool} Fehler: Start fehlgeschlagen.',
        'bootstrap_done': '[SYSTEM] Bootstrap abgeschlossen ✅'},
 'en': {'python_required': '⚠️ [ERROR] Python 3.9 or later is required!',
        'python_version': 'Current version: {major}.{minor}',
        'windows_tip': '\nWindows 11 tip: Open Command Prompt (cmd) as administrator',
        'python_command': 'and enter the following command to update Python:',
        'git_install': '[AUTO-INSTALL] Git for Windows is missing and will now be installed...',
        'git_wait': '[AUTO-INSTALL] Please wait, this takes about 1–2 minutes...',
        'git_success': '[✓] Git for Windows installed successfully!',
        'environment': '[SYSTEM] Updating environment variables in memory...',
        'git_failed': '[!] Automatic Git installation via winget failed.',
        'error_details': '[!] Error details: {error}',
        'git_manual': '[!] Please install Git manually from https://git-scm.com',
        'git_error': '[!] Unexpected Git installation error: {error}',
        'install_packages': 'Installing missing Python packages:',
        'pip_warning': '[WARNING] Could not update pip; continuing package installation...',
        'missing_tools': 'Missing tools:',
        'file_limit': '[SYSTEM] File limit increased from {soft} to {target}.',
        'file_limit_error': '[WARNING] Could not increase file limit: {error}',
        'save_error': 'Error while saving: {error}',
        'font_check': '[SYSTEM] Checking emoji font...',
        'font_installed': '[✓] Font installed ({scope})',
        'font_error': '[!] Font installation error: {error}',
        'tool_test': '\n[ ] Starting tool functionality test...',
        'tool_missing': '[!] {tool} not found in PATH.',
        'tool_error': '[!] {tool} error: failed to start.',
        'bootstrap_done': '[SYSTEM] Bootstrap completed ✅'},
 'it': {'python_required': '⚠️ [ERRORE] È richiesto Python 3.9 o successivo!',
        'python_version': 'Versione attuale: {major}.{minor}',
        'windows_tip': '\nSuggerimento per Windows 11: apri il prompt (cmd) come amministratore',
        'python_command': 'e inserisci il seguente comando per aggiornare Python:',
        'git_install': '[AUTO-INSTALL] Git per Windows manca e verrà installato...',
        'git_wait': "[AUTO-INSTALL] Attendere, l'operazione richiede circa 1–2 minuti...",
        'git_success': '[✓] Git per Windows installato correttamente!',
        'environment': "[SYSTEM] Aggiornamento delle variabili d'ambiente in memoria...",
        'git_failed': '[!] Installazione automatica di Git tramite winget non riuscita.',
        'error_details': '[!] Dettagli errore: {error}',
        'git_manual': '[!] Installa Git manualmente da https://git-scm.com',
        'git_error': "[!] Errore imprevisto durante l'installazione di Git: {error}",
        'install_packages': 'Installazione dei pacchetti Python mancanti:',
        'pip_warning': "[AVVISO] Impossibile aggiornare pip; l'installazione continua...",
        'missing_tools': 'Strumenti mancanti:',
        'file_limit': '[SYSTEM] Limite dei file aumentato da {soft} a {target}.',
        'file_limit_error': '[AVVISO] Impossibile aumentare il limite dei file: {error}',
        'save_error': 'Errore durante il salvataggio: {error}',
        'font_check': '[SYSTEM] Verifica del carattere emoji...',
        'font_installed': '[✓] Carattere installato ({scope})',
        'font_error': '[!] Errore di installazione del carattere: {error}',
        'tool_test': '\n[ ] Avvio del test degli strumenti...',
        'tool_missing': '[!] {tool} non trovato nel PATH.',
        'tool_error': '[!] Errore {tool}: avvio non riuscito.',
        'bootstrap_done': '[SYSTEM] Inizializzazione completata ✅'},
 'gr': {'python_required': '⚠️ [ΣΦΑΛΜΑ] Απαιτείται Python 3.9 ή νεότερη!',
        'python_version': 'Τρέχουσα έκδοση: {major}.{minor}',
        'windows_tip': '\nΣυμβουλή Windows 11: ανοίξτε τη γραμμή εντολών (cmd) ως διαχειριστής',
        'python_command': 'και εισαγάγετε την ακόλουθη εντολή για ενημέρωση της Python:',
        'git_install': '[AUTO-INSTALL] Το Git για Windows λείπει και θα εγκατασταθεί...',
        'git_wait': '[AUTO-INSTALL] Περιμένετε περίπου 1–2 λεπτά...',
        'git_success': '[✓] Το Git για Windows εγκαταστάθηκε επιτυχώς!',
        'environment': '[SYSTEM] Ενημέρωση μεταβλητών περιβάλλοντος στη μνήμη...',
        'git_failed': '[!] Η αυτόματη εγκατάσταση Git μέσω winget απέτυχε.',
        'error_details': '[!] Λεπτομέρειες σφάλματος: {error}',
        'git_manual': '[!] Εγκαταστήστε το Git χειροκίνητα από https://git-scm.com',
        'git_error': '[!] Απρόσμενο σφάλμα εγκατάστασης Git: {error}',
        'install_packages': 'Εγκατάσταση πακέτων Python που λείπουν:',
        'pip_warning': '[ΠΡΟΕΙΔΟΠΟΙΗΣΗ] Αποτυχία ενημέρωσης pip· η εγκατάσταση συνεχίζεται...',
        'missing_tools': 'Εργαλεία που λείπουν:',
        'file_limit': '[SYSTEM] Το όριο αρχείων αυξήθηκε από {soft} σε {target}.',
        'file_limit_error': '[ΠΡΟΕΙΔΟΠΟΙΗΣΗ] Αδυναμία αύξησης ορίου αρχείων: {error}',
        'save_error': 'Σφάλμα αποθήκευσης: {error}',
        'font_check': '[SYSTEM] Έλεγχος γραμματοσειράς emoji...',
        'font_installed': '[✓] Η γραμματοσειρά εγκαταστάθηκε ({scope})',
        'font_error': '[!] Σφάλμα εγκατάστασης γραμματοσειράς: {error}',
        'tool_test': '\n[ ] Έναρξη ελέγχου λειτουργίας εργαλείων...',
        'tool_missing': '[!] Το {tool} δεν βρέθηκε στο PATH.',
        'tool_error': '[!] Σφάλμα {tool}: αποτυχία εκκίνησης.',
        'bootstrap_done': '[SYSTEM] Η αρχικοποίηση ολοκληρώθηκε ✅'},
 'pl': {'python_required': '⚠️ [BŁĄD] Wymagany jest Python 3.9 lub nowszy!',
        'python_version': 'Aktualna wersja: {major}.{minor}',
        'windows_tip': '\nWindows 11: otwórz wiersz polecenia (cmd) jako administrator',
        'python_command': 'i wpisz następujące polecenie, aby zaktualizować Python:',
        'git_install': '[AUTO-INSTALL] Brakuje Git dla Windows. Rozpoczyna się instalacja...',
        'git_wait': '[AUTO-INSTALL] Proszę czekać, operacja potrwa około 1–2 minut...',
        'git_success': '[✓] Git dla Windows zainstalowano pomyślnie!',
        'environment': '[SYSTEM] Aktualizowanie zmiennych środowiskowych w pamięci...',
        'git_failed': '[!] Automatyczna instalacja Git przez winget nie powiodła się.',
        'error_details': '[!] Szczegóły błędu: {error}',
        'git_manual': '[!] Zainstaluj Git ręcznie z https://git-scm.com',
        'git_error': '[!] Nieoczekiwany błąd instalacji Git: {error}',
        'install_packages': 'Instalowanie brakujących pakietów Python:',
        'pip_warning': '[OSTRZEŻENIE] Nie udało się zaktualizować pip; instalacja trwa dalej...',
        'missing_tools': 'Brakujące narzędzia:',
        'file_limit': '[SYSTEM] Limit plików zwiększono z {soft} do {target}.',
        'file_limit_error': '[OSTRZEŻENIE] Nie można zwiększyć limitu plików: {error}',
        'save_error': 'Błąd zapisu: {error}',
        'font_check': '[SYSTEM] Sprawdzanie czcionki emoji...',
        'font_installed': '[✓] Czcionka zainstalowana ({scope})',
        'font_error': '[!] Błąd instalacji czcionki: {error}',
        'tool_test': '\n[ ] Rozpoczynanie testu narzędzi...',
        'tool_missing': '[!] Nie znaleziono {tool} w PATH.',
        'tool_error': '[!] Błąd {tool}: uruchomienie nie powiodło się.',
        'bootstrap_done': '[SYSTEM] Inicjalizacja zakończona ✅'},
 'tr': {'python_required': '⚠️ [HATA] Python 3.9 veya üzeri gereklidir!',
        'python_version': 'Mevcut sürüm: {major}.{minor}',
        'windows_tip': "\nWindows 11 ipucu: Komut İstemi'ni (cmd) yönetici olarak açın",
        'python_command': "ve Python'u güncellemek için aşağıdaki komutu girin:",
        'git_install': '[AUTO-INSTALL] Windows için Git eksik, şimdi kurulacak...',
        'git_wait': '[AUTO-INSTALL] Lütfen bekleyin, işlem yaklaşık 1–2 dakika sürer...',
        'git_success': '[✓] Windows için Git başarıyla kuruldu!',
        'environment': '[SYSTEM] Ortam değişkenleri bellekte güncelleniyor...',
        'git_failed': '[!] winget ile otomatik Git kurulumu başarısız oldu.',
        'error_details': '[!] Hata ayrıntıları: {error}',
        'git_manual': "[!] Git'i https://git-scm.com adresinden elle kurun",
        'git_error': '[!] Beklenmeyen Git kurulum hatası: {error}',
        'install_packages': 'Eksik Python paketleri kuruluyor:',
        'pip_warning': '[UYARI] pip güncellenemedi; paket kurulumuna devam ediliyor...',
        'missing_tools': 'Eksik araçlar:',
        'file_limit': '[SYSTEM] Dosya sınırı {soft} değerinden {target} değerine yükseltildi.',
        'file_limit_error': '[UYARI] Dosya sınırı artırılamadı: {error}',
        'save_error': 'Kaydetme hatası: {error}',
        'font_check': '[SYSTEM] Emoji yazı tipi denetleniyor...',
        'font_installed': '[✓] Yazı tipi kuruldu ({scope})',
        'font_error': '[!] Yazı tipi kurulum hatası: {error}',
        'tool_test': '\n[ ] Araç işlev testi başlatılıyor...',
        'tool_missing': '[!] {tool} PATH içinde bulunamadı.',
        'tool_error': '[!] {tool} hatası: başlatılamadı.',
        'bootstrap_done': '[SYSTEM] Başlangıç hazırlığı tamamlandı ✅'}}


def _bootstrap_language():
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8-sig") as handle:
            config = json.load(handle)
        if not isinstance(config, dict):
            return "de"
        language = str(config.get("language", "de")).strip().lower()[:2]
        if language == "el":
            language = "gr"
        return language if language in _BOOTSTRAP_TEXTS else "de"
    except (OSError, ValueError, TypeError):
        return "de"


def _bootstrap_text(key, **kwargs):
    return _BOOTSTRAP_TEXTS[_bootstrap_language()][key].format(**kwargs)


def check_python():
    if sys.version_info < (3, 9):
        # Falls Windows, geben wir dem User den passenden winget-Befehl zur Selbsthilfe aus
        if platform.system() == "Windows":
            print("\n" + "="*60)
            print(_bootstrap_text("python_required"))
            print(_bootstrap_text("python_version", major=sys.version_info.major, minor=sys.version_info.minor))
            print(_bootstrap_text("windows_tip"))
            print(_bootstrap_text("python_command"))
            print("winget install --id Python.Python.3.11")
            print("="*60 + "\n")
        else:
            print(_bootstrap_text("python_required"))
        sys.exit(1)

def ensure_pip():
    try:
        import pip
    except ImportError:
        import ensurepip
        ensurepip.bootstrap()

def check_git_windows():
    """
    Spezifischer Vorab-Check für Windows.
    Installiert Git vollautomatisch im Hintergrund via winget, falls es fehlt.
    """
    if platform.system() != "Windows":
        return

    # Prüfen, ob Git bereits über die Standard-Erkennung erreichbar ist
    if shutil.which("git"):
        return

    print("\n" + "="*60)
    print(_bootstrap_text("git_install"))
    print(_bootstrap_text("git_wait"))
    print("="*60 + "\n")

    # Winget-Befehl für eine absolut unbemerkte (silent) Hintergrund-Installation
    winget_cmd = [
        "winget", "install", 
        "--id", "Git.Git", 
        "--exact", 
        "--silent", 
        "--force", 
        "--disable-interactivity", 
        "--accept-source-agreements", 
        "--accept-package-agreements"
    ]

    try:
        # Führt die Installation im Hintergrund aus (erfordert Adminrechte)
        subprocess.run(winget_cmd, capture_output=True, text=True, check=True)
        print(_bootstrap_text("git_success"))
        print(_bootstrap_text("environment"))

        # Windows-Pfad live in der laufenden Python-Sitzung aktualisieren, 
        # damit Git SOFORT einsatzbereit ist (kein Programm-Neustart nötig).
        git_default_path = "C:\\Program Files\\Git\\cmd"
        if git_default_path not in os.environ["PATH"]:
            os.environ["PATH"] = git_default_path + os.pathsep + os.environ["PATH"]

        # Ruft deine Pfad-Fix-Funktion auf, falls sie im Skript existiert
        if "fix_windows_path" in globals():
            fix_windows_path()

        time.sleep(2)  # Kurze Atempause für die Festplatte

    except subprocess.CalledProcessError as e:
        print(_bootstrap_text("git_failed"))
        print(_bootstrap_text("error_details", error=e.stderr))
        print(_bootstrap_text("git_manual"))
    except Exception as e:
        print(_bootstrap_text("git_error", error=e))

def install_python_packages():
    # WICHTIG: Bevor wir Python-Pakete prüfen oder installieren, 
    # stellen wir sicher, dass Git auf Windows-Systemen vorhanden ist!
    check_git_windows()

    missing = []
    for p in REQUIRED_PACKAGES:
        if importlib.util.find_spec(p) is None:
            missing.append(p)

    if not missing:
        return

    print(_bootstrap_text("install_packages"), missing)
    
    # Pip aktualisieren
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "pip"])
    except Exception:
        print(_bootstrap_text("pip_warning"))

    # Fehlende Pakete installieren
    for p in missing:
        subprocess.check_call([sys.executable, "-m", "pip", "install", p])

    # Skript nach erfolgreicher Installation neu starten, damit die Module geladen werden können
    os.execv(sys.executable, [sys.executable] + sys.argv)

def fix_windows_path():
    """Fügt Standard-Installationspfade bekannter Tools zum System-PATH hinzu (Windows)."""
    if platform.system() != "Windows":
        return

    bases = [
        os.environ.get("ProgramFiles", "C:\\Program Files"),
        os.environ.get("ProgramFiles(x86)", "C:\\Program Files (x86)"),
        "C:\\Windows\\System32",
    ]
    subs = ["Git\\bin", "7-Zip", "Wireshark", "Nmap"]

    path = os.environ.get("PATH", "")
    added = []

    for b in bases:
        for s in subs:
            full = os.path.join(b, s)
            if os.path.isdir(full) and full not in path:
                added.append(full)

    if added:
        os.environ["PATH"] = os.pathsep.join(added) + os.pathsep + path

def check_tools():
    missing = []
    for t in REQUIRED_TOOLS:
        if not shutil.which(t):
            missing.append(t)
    if missing:
        print(_bootstrap_text("missing_tools"), missing)

def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except Exception:
        return False

def raise_file_limit():
    """Erhöht das Limit für gleichzeitig geöffnete Dateien (Linux)."""
    try:
        import resource
        soft, hard = resource.getrlimit(resource.RLIMIT_NOFILE)
        target = min(4096, hard)
        if soft < target:
            resource.setrlimit(resource.RLIMIT_NOFILE, (target, hard))
            print(_bootstrap_text("file_limit", soft=soft, target=target))
    except ImportError:
        # Dummy-Klasse für Windows
        class resource:
            RLIMIT_NOFILE = 0
            @staticmethod
            def getrlimit(*args): return (0, 0)
            @staticmethod
            def setrlimit(*args): pass
    except Exception as e:
        print(_bootstrap_text("file_limit_error", error=e))

# ============================================================
# SETTINGS
# ============================================================

def load_settings():
    """Lädt die Einstellungen einmalig in den Cache."""
    global _SETTINGS_CACHE
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r") as f:
                _SETTINGS_CACHE = json.load(f)
        except Exception:
            _SETTINGS_CACHE = {}

def get_setting(key, default=True):
    return _SETTINGS_CACHE.get(key, default)

def save_setting(key, value):
    """Speichert einen einzelnen Wert, ohne andere Config-Einträge zu verlieren."""
    global _SETTINGS_CACHE

    try:
        current = {}

        if os.path.isfile(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                if isinstance(loaded, dict):
                    current = loaded
            except (OSError, json.JSONDecodeError):
                current = dict(_SETTINGS_CACHE) if isinstance(_SETTINGS_CACHE, dict) else {}

        current[key] = value

        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(current, f, indent=4, ensure_ascii=False)
            f.write("\n")

        _SETTINGS_CACHE = current

    except Exception as e:
        print(_bootstrap_text("save_error", error=e))

# ============================================================
# FONT INSTALLER
# ============================================================
def auto_install_emoji_font():
    """Installiert Noto Color Emoji plattformübergreifend."""
    def _run_install():
        url = "https://github.com/speedy005/Oscam-Emu-patch-Manager/raw/master/Noto_Color_Emoji.zip"
        os_type = platform.system()
        try:
            print(_bootstrap_text("font_check"))
            import requests

            response = requests.get(url, timeout=20)
            if response.status_code != 200:
                return

            with zipfile.ZipFile(io.BytesIO(response.content)) as z:
                ttf_name = next((f for f in z.namelist() if f.endswith(".ttf")), None)
                if not ttf_name: return
                font_data = z.read(ttf_name)

            if os_type == "Windows":
                font_dir = os.path.join(os.environ['LOCALAPPDATA'], "Microsoft", "Windows", "Fonts")
                os.makedirs(font_dir, exist_ok=True)
                target_path = os.path.join(font_dir, "NotoColorEmoji.ttf")
                if not os.path.exists(target_path):
                    with open(target_path, "wb") as f:
                        f.write(font_data)
                    ctypes.windll.gdi32.AddFontResourceW(target_path)
                    ctypes.windll.user32.SendMessageW(0xFFFF, 0x001D, 0, 0)
                    print(_bootstrap_text("font_installed", scope="Windows User-Level"))

            elif os_type == "Linux":
                font_dir = os.path.expanduser("~/.local/share/fonts")
                os.makedirs(font_dir, exist_ok=True)
                target_path = os.path.join(font_dir, "NotoColorEmoji.ttf")
                if not os.path.exists(target_path):
                    with open(target_path, "wb") as f:
                        f.write(font_data)
                    subprocess.run(["fc-cache", "-f"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    print(_bootstrap_text("font_installed", scope="Linux Local-Level"))

        except Exception as e:
            print(_bootstrap_text("font_error", error=e))

    threading.Thread(target=_run_install, daemon=True).start()

# ============================================================
# TOOL VERIFICATION
# ============================================================

def verify_tools(tools_to_check):
    """Prüft Tools auf PATH und Startbarkeit."""
    results = {}
    is_win = platform.system() == "Windows"

    check_commands = {
        "git": ["git", "--version"],
        "nmap": ["nmap", "--version"],
        "wireshark": ["capinfos", "-h"],
        "7z": ["7z", "-h"],
        "zip": ["7z", "-h"],
        "patch": ["patch", "--version"],
        "ssh": ["ssh", "-V"],
        "hashcat": ["hashcat", "--version"] if shutil.which("hashcat") else ["hashcat64", "--version"]
    }

    print(_bootstrap_text("tool_test"))

    for tool in tools_to_check:
        cmd = check_commands.get(tool, [tool, "--version"])
        if not shutil.which(cmd[0]):
            results[tool] = False
            print(_bootstrap_text("tool_missing", tool=tool))
            continue
        try:
            process = subprocess.run(
                cmd,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=5,
                creationflags=subprocess.CREATE_NO_WINDOW if is_win else 0
            )
            results[tool] = process.returncode in [0, 1]
            print(f"{'[✓]' if results[tool] else '[!]'} {tool}")
        except (subprocess.TimeoutExpired, OSError):
            results[tool] = False
            print(_bootstrap_text("tool_error", tool=tool))
    return results

# ============================================================
# DEPENDENCIES & SOUND
# ============================================================

def ensure_dependencies():
    """Installiert fehlende Python-Pakete und prüft optional Sound."""
    global HAS_SOUND_SUPPORT

    missing = [p for p in REQUIRED_PACKAGES if importlib.util.find_spec(p) is None]
    if missing:
        print(_bootstrap_text("install_packages"), missing)
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "pip"])
        for p in missing:
            subprocess.check_call([sys.executable, "-m", "pip", "install", p])
        os.execv(sys.executable, [sys.executable] + sys.argv)

    # optional sound
    # Sound-Unterstützung ist bewusst plattformspezifisch.
    # winsound darf niemals unter Linux importiert werden.
    if platform.system() == "Linux":
        HAS_SOUND_SUPPORT = shutil.which("paplay") is not None
    elif platform.system() == "Windows":
        HAS_SOUND_SUPPORT = True
    else:
        HAS_SOUND_SUPPORT = False

    return True

# ============================================================
# MAIN BOOTSTRAP
# ============================================================

def bootstrap():
    check_python()
    ensure_pip()
    ensure_dependencies()
    fix_windows_path()
    check_tools()
    load_settings()
    auto_install_emoji_font()
    if platform.system() == "Linux":
        raise_file_limit()
    print(_bootstrap_text("bootstrap_done"))
    
from datetime import datetime, timezone
from PyQt6.QtGui import QFont, QColor, QTextCursor, QIcon
from PyQt6.QtWidgets import (
    QApplication,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QTextEdit,
    QLabel,
    QMessageBox,
    QDialog,
    QFormLayout,
    QLineEdit,
    QDialogButtonBox,
    QFileDialog,
    QGroupBox,
    QSizePolicy,
    QCheckBox,
)
from PyQt6.QtCore import Qt, QTimer, QDateTime, QSize
import subprocess
import sys
import importlib.util
from PyQt6.QtWidgets import QMessageBox

from PyQt6.QtCore import QThread, pyqtSignal, QPropertyAnimation, QEasingCurve
from PyQt6.QtWidgets import QGraphicsColorizeEffect

