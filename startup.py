"""OSCam Patch Manager module fragment: Application entry point."""

if __name__ == "__main__":
    from first_start import launch_entry

    raise SystemExit(launch_entry('startup'))


# Explicit module imports retained for compatibility with legacy callbacks.
import ctypes
import json
import os
import platform
import shlex
import shutil
import subprocess
import sys
import traceback

from PyQt6.QtCore import Qt, QTimer, QLibraryInfo
from PyQt6.QtWidgets import QApplication, QMessageBox
from qt_application import get_application

from bootstrap import auto_install_emoji_font, _bootstrap_language
from dialogs_splash import CinematicMatrixSplash
from gui import PatchManagerGUI
from paths import CONFIG_FILE


_STARTUP_TEXTS = {'de': {'windows_elevation': 'Windows konnte die Prozessrechte nicht erhöhen (Fehler {result}).',
        'linux_elevation': 'Weder pkexec noch sudo wurde gefunden. Root-Rechte können nicht angefordert werden.',
        'git_available': '[GIT] Git verfügbar:',
        'git_missing': 'Git fehlt',
        'git_question': 'Git wurde nicht gefunden oder funktioniert nicht.\n'
                        '\n'
                        'Soll Git jetzt automatisch installiert werden?',
        'git_installation': 'Git-Installation',
        'winget_missing': 'winget wurde nicht gefunden.\n'
                          '\n'
                          'Bitte Git manuell installieren:\n'
                          'https://git-scm.com/download/win',
        'winget_failed': 'Git konnte über winget nicht installiert werden.',
        'package_manager_missing': 'Kein unterstützter Linux-Paketmanager gefunden.',
        'sudo_missing': 'sudo wurde nicht gefunden.',
        'git_failed': 'Git-Installation fehlgeschlagen: {command}',
        'git_unsupported': 'Automatische Git-Installation für {system} nicht eingerichtet.',
        'git_unreachable': 'Git wurde installiert, ist aber noch nicht erreichbar.',
        'git_version_failed': 'Git-Version konnte nicht geprüft werden.',
        'git_installed': 'Git installiert',
        'git_success': 'Git wurde erfolgreich installiert:\n\n{version}\n\nDer Patch Manager wird neu gestartet.',
        'git_error_title': 'Git-Installationsfehler',
        'qtsvg_missing': 'QtSvg-Komponente fehlt',
        'qtsvg_question': 'Die QtSvg-Komponente fehlt.\n\nSoll sie jetzt automatisch installiert werden?',
        'qtsvg_unsupported_title': 'Nicht unterstütztes Betriebssystem',
        'qtsvg_unsupported': 'Automatische QtSvg-Installation für {system} ist nicht eingerichtet.',
        'qtsvg_failed_title': 'Installation fehlgeschlagen',
        'qtsvg_failed': 'QtSvg konnte nicht automatisch installiert werden.\n'
                        '\n'
                        'Bitte prüfe die Administratorrechte und die Python-Paketinstallation.',
        'qtsvg_success_title': 'Installation erfolgreich',
        'qtsvg_success': 'QtSvg wurde installiert.\nDer OSCam Patch Manager wird neu gestartet.',
        'qtsvg_error_title': 'QtSvg-Installationsfehler',
        'trace_start': '[TRACE] actually_start() wurde erreicht',
        'persistent_timer': '[PERSISTENT-TIMER] Qt-Timer funktioniert',
        'timer_test': '[TIMER-TEST] Qt-Timer funktioniert',
        'trace_restore': '[TRACE] restore_main_window() wurde erreicht',
        'update_missing': '[SYSTEM] Update konnte nicht automatisch gestartet werden: Methode nicht gefunden.',
        'fatal_title': 'Systemfehler',
        'fatal_message': 'Kritischer Fehler beim Laden des Kern-Moduls.',
        'splash_disabled': '[SYSTEM] Splash-Screen deaktiviert – starte Hauptfenster direkt.',
        'splash_skipped': '[SYSTEM] Splash-Screen übersprungen: {error}'},
 'en': {'windows_elevation': 'Windows could not elevate the process (error {result}).',
        'linux_elevation': 'Neither pkexec nor sudo was found; cannot request root privileges.',
        'git_available': '[GIT] Git available:',
        'git_missing': 'Git missing',
        'git_question': 'Git was not found or is not working.\n\nInstall Git automatically now?',
        'git_installation': 'Git installation',
        'winget_missing': 'winget was not found.\n'
                          '\n'
                          'Please install Git manually:\n'
                          'https://git-scm.com/download/win',
        'winget_failed': 'Git could not be installed using winget.',
        'package_manager_missing': 'No supported Linux package manager found.',
        'sudo_missing': 'sudo was not found.',
        'git_failed': 'Git installation failed: {command}',
        'git_unsupported': 'Automatic Git installation is not configured for {system}.',
        'git_unreachable': 'Git was installed but is not yet accessible.',
        'git_version_failed': 'Could not check the Git version.',
        'git_installed': 'Git installed',
        'git_success': 'Git was installed successfully:\n\n{version}\n\nThe Patch Manager will restart.',
        'git_error_title': 'Git installation error',
        'qtsvg_missing': 'QtSvg component missing',
        'qtsvg_question': 'The QtSvg component is missing.\n\nInstall it automatically now?',
        'qtsvg_unsupported_title': 'Unsupported operating system',
        'qtsvg_unsupported': 'Automatic QtSvg installation is not configured for {system}.',
        'qtsvg_failed_title': 'Installation failed',
        'qtsvg_failed': 'QtSvg could not be installed automatically.\n'
                        '\n'
                        'Please check administrator privileges and the Python package installation.',
        'qtsvg_success_title': 'Installation successful',
        'qtsvg_success': 'QtSvg has been installed.\nThe OSCam Patch Manager will restart.',
        'qtsvg_error_title': 'QtSvg installation error',
        'trace_start': '[TRACE] actually_start() reached',
        'persistent_timer': '[PERSISTENT-TIMER] Qt timer is working',
        'timer_test': '[TIMER-TEST] Qt timer is working',
        'trace_restore': '[TRACE] restore_main_window() reached',
        'update_missing': '[SYSTEM] Update could not start automatically: method not found.',
        'fatal_title': 'System failure',
        'fatal_message': 'Critical error while loading the core module.',
        'splash_disabled': '[SYSTEM] Splash screen disabled – starting the main window directly.',
        'splash_skipped': '[SYSTEM] Splash screen skipped: {error}'},
 'it': {'windows_elevation': 'Windows non ha potuto elevare i privilegi del processo (errore {result}).',
        'linux_elevation': 'Non è stato trovato né pkexec né sudo; impossibile richiedere i privilegi root.',
        'git_available': '[GIT] Git disponibile:',
        'git_missing': 'Git mancante',
        'git_question': 'Git non è stato trovato o non funziona.\n\nInstallare Git automaticamente ora?',
        'git_installation': 'Installazione di Git',
        'winget_missing': 'winget non è stato trovato.\n'
                          '\n'
                          'Installare Git manualmente:\n'
                          'https://git-scm.com/download/win',
        'winget_failed': 'Impossibile installare Git tramite winget.',
        'package_manager_missing': 'Nessun gestore di pacchetti Linux supportato trovato.',
        'sudo_missing': 'sudo non è stato trovato.',
        'git_failed': 'Installazione di Git non riuscita: {command}',
        'git_unsupported': 'Installazione automatica di Git non configurata per {system}.',
        'git_unreachable': 'Git è stato installato ma non è ancora accessibile.',
        'git_version_failed': 'Impossibile verificare la versione di Git.',
        'git_installed': 'Git installato',
        'git_success': 'Git è stato installato correttamente:\n\n{version}\n\nIl Patch Manager verrà riavviato.',
        'git_error_title': 'Errore di installazione Git',
        'qtsvg_missing': 'Componente QtSvg mancante',
        'qtsvg_question': 'Il componente QtSvg è mancante.\n\nInstallarlo automaticamente ora?',
        'qtsvg_unsupported_title': 'Sistema operativo non supportato',
        'qtsvg_unsupported': 'Installazione automatica di QtSvg non configurata per {system}.',
        'qtsvg_failed_title': 'Installazione non riuscita',
        'qtsvg_failed': 'Impossibile installare QtSvg automaticamente.\n'
                        '\n'
                        "Verificare i privilegi di amministratore e l'installazione dei pacchetti Python.",
        'qtsvg_success_title': 'Installazione riuscita',
        'qtsvg_success': 'QtSvg è stato installato.\nOSCam Patch Manager verrà riavviato.',
        'qtsvg_error_title': 'Errore di installazione QtSvg',
        'trace_start': '[TRACE] actually_start() raggiunto',
        'persistent_timer': '[PERSISTENT-TIMER] Il timer Qt funziona',
        'timer_test': '[TIMER-TEST] Il timer Qt funziona',
        'trace_restore': '[TRACE] restore_main_window() raggiunto',
        'update_missing': "[SYSTEM] Impossibile avviare automaticamente l'aggiornamento: metodo non trovato.",
        'fatal_title': 'Errore di sistema',
        'fatal_message': 'Errore critico durante il caricamento del modulo principale.',
        'splash_disabled': '[SYSTEM] Schermata iniziale disattivata – avvio diretto della finestra principale.',
        'splash_skipped': '[SYSTEM] Schermata iniziale ignorata: {error}'},
 'gr': {'windows_elevation': 'Τα Windows δεν μπόρεσαν να αυξήσουν τα δικαιώματα της διεργασίας (σφάλμα {result}).',
        'linux_elevation': 'Δεν βρέθηκε ούτε το pkexec ούτε το sudo. Δεν είναι δυνατή η αίτηση δικαιωμάτων root.',
        'git_available': '[GIT] Το Git είναι διαθέσιμο:',
        'git_missing': 'Το Git λείπει',
        'git_question': 'Το Git δεν βρέθηκε ή δεν λειτουργεί.\n\nΝα εγκατασταθεί αυτόματα τώρα;',
        'git_installation': 'Εγκατάσταση Git',
        'winget_missing': 'Το winget δεν βρέθηκε.\n'
                          '\n'
                          'Εγκαταστήστε το Git χειροκίνητα:\n'
                          'https://git-scm.com/download/win',
        'winget_failed': 'Δεν ήταν δυνατή η εγκατάσταση του Git μέσω winget.',
        'package_manager_missing': 'Δεν βρέθηκε υποστηριζόμενος διαχειριστής πακέτων Linux.',
        'sudo_missing': 'Το sudo δεν βρέθηκε.',
        'git_failed': 'Αποτυχία εγκατάστασης Git: {command}',
        'git_unsupported': 'Η αυτόματη εγκατάσταση Git δεν έχει ρυθμιστεί για {system}.',
        'git_unreachable': 'Το Git εγκαταστάθηκε αλλά δεν είναι ακόμη προσβάσιμο.',
        'git_version_failed': 'Δεν ήταν δυνατός ο έλεγχος της έκδοσης Git.',
        'git_installed': 'Το Git εγκαταστάθηκε',
        'git_success': 'Το Git εγκαταστάθηκε επιτυχώς:\n\n{version}\n\nΟ Patch Manager θα επανεκκινηθεί.',
        'git_error_title': 'Σφάλμα εγκατάστασης Git',
        'qtsvg_missing': 'Λείπει το στοιχείο QtSvg',
        'qtsvg_question': 'Λείπει το στοιχείο QtSvg.\n\nΝα εγκατασταθεί αυτόματα τώρα;',
        'qtsvg_unsupported_title': 'Μη υποστηριζόμενο λειτουργικό σύστημα',
        'qtsvg_unsupported': 'Η αυτόματη εγκατάσταση QtSvg δεν έχει ρυθμιστεί για {system}.',
        'qtsvg_failed_title': 'Αποτυχία εγκατάστασης',
        'qtsvg_failed': 'Δεν ήταν δυνατή η αυτόματη εγκατάσταση του QtSvg.\n'
                        '\n'
                        'Ελέγξτε τα δικαιώματα διαχειριστή και την εγκατάσταση των πακέτων Python.',
        'qtsvg_success_title': 'Επιτυχής εγκατάσταση',
        'qtsvg_success': 'Το QtSvg εγκαταστάθηκε.\nΟ OSCam Patch Manager θα επανεκκινηθεί.',
        'qtsvg_error_title': 'Σφάλμα εγκατάστασης QtSvg',
        'trace_start': '[TRACE] Εκτελέστηκε η actually_start()',
        'persistent_timer': '[PERSISTENT-TIMER] Ο χρονοδιακόπτης Qt λειτουργεί',
        'timer_test': '[TIMER-TEST] Ο χρονοδιακόπτης Qt λειτουργεί',
        'trace_restore': '[TRACE] Εκτελέστηκε η restore_main_window()',
        'update_missing': '[SYSTEM] Η ενημέρωση δεν ξεκίνησε αυτόματα: η μέθοδος δεν βρέθηκε.',
        'fatal_title': 'Σφάλμα συστήματος',
        'fatal_message': 'Κρίσιμο σφάλμα κατά τη φόρτωση της βασικής μονάδας.',
        'splash_disabled': '[SYSTEM] Η αρχική οθόνη απενεργοποιήθηκε – άμεση εκκίνηση του κύριου παραθύρου.',
        'splash_skipped': '[SYSTEM] Η αρχική οθόνη παραλείφθηκε: {error}'},
 'pl': {'windows_elevation': 'Windows nie mógł podwyższyć uprawnień procesu (błąd {result}).',
        'linux_elevation': 'Nie znaleziono pkexec ani sudo. Nie można zażądać uprawnień root.',
        'git_available': '[GIT] Git dostępny:',
        'git_missing': 'Brak Git',
        'git_question': 'Nie znaleziono Git lub Git nie działa.\n\nCzy zainstalować Git automatycznie?',
        'git_installation': 'Instalacja Git',
        'winget_missing': 'Nie znaleziono winget.\n\nZainstaluj Git ręcznie:\nhttps://git-scm.com/download/win',
        'winget_failed': 'Nie udało się zainstalować Git przez winget.',
        'package_manager_missing': 'Nie znaleziono obsługiwanego menedżera pakietów Linux.',
        'sudo_missing': 'Nie znaleziono sudo.',
        'git_failed': 'Instalacja Git nie powiodła się: {command}',
        'git_unsupported': 'Automatyczna instalacja Git nie jest skonfigurowana dla {system}.',
        'git_unreachable': 'Git został zainstalowany, ale nie jest jeszcze dostępny.',
        'git_version_failed': 'Nie udało się sprawdzić wersji Git.',
        'git_installed': 'Git zainstalowany',
        'git_success': 'Git został pomyślnie zainstalowany:\n'
                       '\n'
                       '{version}\n'
                       '\n'
                       'Patch Manager zostanie uruchomiony ponownie.',
        'git_error_title': 'Błąd instalacji Git',
        'qtsvg_missing': 'Brak komponentu QtSvg',
        'qtsvg_question': 'Brakuje komponentu QtSvg.\n\nCzy zainstalować go automatycznie?',
        'qtsvg_unsupported_title': 'Nieobsługiwany system operacyjny',
        'qtsvg_unsupported': 'Automatyczna instalacja QtSvg nie jest skonfigurowana dla {system}.',
        'qtsvg_failed_title': 'Instalacja nie powiodła się',
        'qtsvg_failed': 'Nie udało się automatycznie zainstalować QtSvg.\n'
                        '\n'
                        'Sprawdź uprawnienia administratora i instalację pakietów Python.',
        'qtsvg_success_title': 'Instalacja zakończona pomyślnie',
        'qtsvg_success': 'QtSvg został zainstalowany.\nOSCam Patch Manager zostanie uruchomiony ponownie.',
        'qtsvg_error_title': 'Błąd instalacji QtSvg',
        'trace_start': '[TRACE] Osiągnięto actually_start()',
        'persistent_timer': '[PERSISTENT-TIMER] Timer Qt działa',
        'timer_test': '[TIMER-TEST] Timer Qt działa',
        'trace_restore': '[TRACE] Osiągnięto restore_main_window()',
        'update_missing': '[SYSTEM] Nie można automatycznie rozpocząć aktualizacji: nie znaleziono metody.',
        'fatal_title': 'Błąd systemu',
        'fatal_message': 'Błąd krytyczny podczas ładowania modułu głównego.',
        'splash_disabled': '[SYSTEM] Ekran startowy wyłączony – bezpośrednie uruchamianie okna głównego.',
        'splash_skipped': '[SYSTEM] Pominięto ekran startowy: {error}'},
 'tr': {'windows_elevation': 'Windows işlem yetkilerini yükseltemedi (hata {result}).',
        'linux_elevation': 'pkexec veya sudo bulunamadı. Root yetkileri istenemiyor.',
        'git_available': '[GIT] Git kullanılabilir:',
        'git_missing': 'Git eksik',
        'git_question': 'Git bulunamadı veya çalışmıyor.\n\nGit şimdi otomatik olarak kurulsun mu?',
        'git_installation': 'Git kurulumu',
        'winget_missing': "winget bulunamadı.\n\nGit'i elle kurun:\nhttps://git-scm.com/download/win",
        'winget_failed': 'Git, winget üzerinden kurulamadı.',
        'package_manager_missing': 'Desteklenen bir Linux paket yöneticisi bulunamadı.',
        'sudo_missing': 'sudo bulunamadı.',
        'git_failed': 'Git kurulumu başarısız: {command}',
        'git_unsupported': '{system} için otomatik Git kurulumu yapılandırılmamış.',
        'git_unreachable': 'Git kuruldu ancak henüz erişilemiyor.',
        'git_version_failed': 'Git sürümü kontrol edilemedi.',
        'git_installed': 'Git kuruldu',
        'git_success': 'Git başarıyla kuruldu:\n\n{version}\n\nPatch Manager yeniden başlatılacak.',
        'git_error_title': 'Git kurulum hatası',
        'qtsvg_missing': 'QtSvg bileşeni eksik',
        'qtsvg_question': 'QtSvg bileşeni eksik.\n\nŞimdi otomatik olarak kurulsun mu?',
        'qtsvg_unsupported_title': 'Desteklenmeyen işletim sistemi',
        'qtsvg_unsupported': '{system} için otomatik QtSvg kurulumu yapılandırılmamış.',
        'qtsvg_failed_title': 'Kurulum başarısız',
        'qtsvg_failed': 'QtSvg otomatik olarak kurulamadı.\n'
                        '\n'
                        'Yönetici yetkilerini ve Python paket kurulumunu kontrol edin.',
        'qtsvg_success_title': 'Kurulum başarılı',
        'qtsvg_success': 'QtSvg kuruldu.\nOSCam Patch Manager yeniden başlatılacak.',
        'qtsvg_error_title': 'QtSvg kurulum hatası',
        'trace_start': '[TRACE] actually_start() işlevine ulaşıldı',
        'persistent_timer': '[PERSISTENT-TIMER] Qt zamanlayıcısı çalışıyor',
        'timer_test': '[TIMER-TEST] Qt zamanlayıcısı çalışıyor',
        'trace_restore': '[TRACE] restore_main_window() işlevine ulaşıldı',
        'update_missing': '[SYSTEM] Güncelleme otomatik başlatılamadı: yöntem bulunamadı.',
        'fatal_title': 'Sistem hatası',
        'fatal_message': 'Çekirdek modül yüklenirken kritik hata oluştu.',
        'splash_disabled': '[SYSTEM] Açılış ekranı devre dışı – ana pencere doğrudan başlatılıyor.',
        'splash_skipped': '[SYSTEM] Açılış ekranı atlandı: {error}'}}


def _startup_text(key, **kwargs):
    language = _bootstrap_language()
    return _STARTUP_TEXTS.get(
        language, _STARTUP_TEXTS["de"]
    )[key].format(**kwargs)


def _is_elevated():
    """Return whether this process already has administrator/root privileges."""
    if platform.system() == "Windows":
        try:
            return bool(ctypes.windll.shell32.IsUserAnAdmin())
        except Exception:
            return False

    if platform.system() == "Linux":
        return hasattr(os, "geteuid") and os.geteuid() == 0

    return False


def _restart_elevated():
    """
    Restart this application with elevated privileges.

    Uses absolute paths so a sudo/pkexec process cannot accidentally resolve
    main.py relative to /root. On Linux, only the display-session variables
    needed by Qt are forwarded.
    """
    system = platform.system()
    script_path = os.path.abspath(sys.argv[0])
    python_cmd = [sys.executable, script_path, *sys.argv[1:], "--elevated"]

    if system == "Windows":
        if not ctypes.windll.shell32.IsUserAnAdmin():
            params = subprocess.list2cmdline(python_cmd[1:])
            result = ctypes.windll.shell32.ShellExecuteW(
                None,
                "runas",
                sys.executable,
                params,
                os.path.dirname(script_path),
                1,
            )
            if result <= 32:
                raise RuntimeError(
                    _startup_text("windows_elevation", result=result)
                )
            return True
        return False

    if system == "Linux":
        if os.geteuid() == 0:
            return False

        launcher = shutil.which("pkexec") or shutil.which("sudo")
        if not launcher:
            raise RuntimeError(
                _startup_text("linux_elevation")
            )

        env_values = {}
        for key in (
            "DISPLAY",
            "XAUTHORITY",
            "XDG_RUNTIME_DIR",
            "WAYLAND_DISPLAY",
            "DBUS_SESSION_BUS_ADDRESS",
        ):
            value = os.environ.get(key)
            if value:
                env_values[key] = value

        # Prefer sudo when available: pass argv directly, without shell quoting.
        sudo = shutil.which("sudo")
        if sudo:
            command = [sudo, "env"]
            command.extend(f"{key}={value}" for key, value in env_values.items())
            command.extend(python_cmd)
            os.execv(sudo, command)

        # pkexec accepts an executable and arguments. Use /usr/bin/env to pass
        # environment values without building an unsafe shell command.
        env_exe = shutil.which("env") or "/usr/bin/env"
        command = [launcher, env_exe]
        command.extend(f"{key}={value}" for key, value in env_values.items())
        command.extend(python_cmd)
        os.execv(launcher, command)

    return False




def _ensure_git():
    """Prüft Git und bietet die Installation an, falls es fehlt."""
    git = shutil.which("git")

    if git:
        result = subprocess.run(
            [git, "--version"],
            capture_output=True,
            text=True,
            check=False
        )
        if result.returncode == 0:
            print(_startup_text("git_available"), result.stdout.strip(), flush=True)
            return True

    answer = QMessageBox.question(
        None,
        _startup_text("git_missing"),
        _startup_text("git_question"),
        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        QMessageBox.StandardButton.Yes,
    )

    if answer != QMessageBox.StandardButton.Yes:
        return False

    system = platform.system()

    try:
        if system == "Windows":
            winget = shutil.which("winget")

            if not winget:
                QMessageBox.warning(
                    None,
                    _startup_text("git_installation"),
                    _startup_text("winget_missing")
                )
                return False

            result = subprocess.run(
                [
                    winget, "install",
                    "--id", "Git.Git",
                    "-e",
                    "--source", "winget",
                    "--accept-package-agreements",
                    "--accept-source-agreements",
                ],
                check=False
            )

            if result.returncode != 0:
                raise RuntimeError(_startup_text("winget_failed"))

            # Git für den aktuellen Prozess verfügbar machen.
            candidates = [
                os.path.join(
                    os.environ.get("ProgramFiles", r"C:\Program Files"),
                    "Git", "cmd"
                ),
                os.path.join(
                    os.environ.get("LOCALAPPDATA", ""),
                    "Programs", "Git", "cmd"
                ),
            ]

            for folder in candidates:
                if os.path.isfile(os.path.join(folder, "git.exe")):
                    os.environ["PATH"] = folder + os.pathsep + os.environ.get("PATH", "")
                    break

        elif system == "Linux":
            if shutil.which("apt-get"):
                commands = [
                    ["apt-get", "update"],
                    ["apt-get", "install", "-y", "git"],
                ]
            elif shutil.which("dnf"):
                commands = [["dnf", "install", "-y", "git"]]
            elif shutil.which("pacman"):
                commands = [["pacman", "-S", "--noconfirm", "git"]]
            elif shutil.which("zypper"):
                commands = [["zypper", "--non-interactive", "install", "git"]]
            else:
                raise RuntimeError(_startup_text("package_manager_missing"))

            if hasattr(os, "geteuid") and os.geteuid() == 0:
                launcher = []
            else:
                sudo = shutil.which("sudo")
                if not sudo:
                    raise RuntimeError(_startup_text("sudo_missing"))
                launcher = [sudo]

            for command in commands:
                result = subprocess.run(
                    launcher + command,
                    check=False
                )
                if result.returncode != 0:
                    raise RuntimeError(
                        _startup_text("git_failed", command=" ".join(command))
                    )
        else:
            raise RuntimeError(
                _startup_text("git_unsupported", system=system)
            )

        # Installation überprüfen.
        git = shutil.which("git")

        if not git:
            raise RuntimeError(
                _startup_text("git_unreachable")
            )

        result = subprocess.run(
            [git, "--version"],
            capture_output=True,
            text=True,
            check=False
        )

        if result.returncode != 0:
            raise RuntimeError(_startup_text("git_version_failed"))

        QMessageBox.information(
            None,
            _startup_text("git_installed"),
            _startup_text("git_success", version=result.stdout.strip())
        )

        os.execv(sys.executable, [sys.executable] + sys.argv)

    except Exception as exc:
        QMessageBox.warning(
            None,
            _startup_text("git_error_title"),
            str(exc)
        )
        return False

    return True


def _ensure_qtsvg():
    """Installiert PyQt6.QtSvg passend zum Betriebssystem."""
    system = platform.system()

    try:
        from PyQt6.QtSvg import QSvgRenderer
        return True
    except ImportError:
        pass

    answer = QMessageBox.question(
        None,
        _startup_text("qtsvg_missing"),
        _startup_text("qtsvg_question"),
        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        QMessageBox.StandardButton.Yes,
    )

    if answer != QMessageBox.StandardButton.Yes:
        return False

    is_wsl = (
        system == "Linux"
        and (
            "microsoft" in platform.release().lower()
            or bool(os.environ.get("WSL_INTEROP"))
            or bool(os.environ.get("WSL_DISTRO_NAME"))
        )
    )

    try:
        # Windows, macOS und virtuelle Python-Umgebungen:
        # Installation in genau der aktiven Python-Umgebung.
        is_venv = sys.prefix != getattr(sys, "base_prefix", sys.prefix)

        if system in ("Windows", "Darwin") or is_venv:
            command = [
                sys.executable, "-m", "pip",
                "install", "--upgrade", "PyQt6"
            ]
            result = subprocess.run(command, check=False)

        elif system == "Linux":
            # Linux-System-Python: passenden Paketmanager verwenden.
            if shutil.which("apt-get"):
                package_command = [
                    "apt-get", "install", "-y",
                    "python3-pyqt6.qtsvg"
                ]
                update_command = ["apt-get", "update"]

            elif shutil.which("dnf"):
                package_command = [
                    "dnf", "install", "-y", "python3-pyqt6"
                ]
                update_command = ["dnf", "makecache"]

            elif shutil.which("pacman"):
                package_command = [
                    "pacman", "-S", "--noconfirm", "python-pyqt6"
                ]
                update_command = ["pacman", "-Sy"]

            elif shutil.which("zypper"):
                package_command = [
                    "zypper", "--non-interactive",
                    "install", "python3-qt6"
                ]
                update_command = ["zypper", "refresh"]

            else:
                package_command = None
                update_command = None

            result = None

            if package_command:
                if is_wsl:
                    launcher = shutil.which("sudo")
                elif shutil.which("pkexec"):
                    launcher = shutil.which("pkexec")
                else:
                    launcher = shutil.which("sudo")

                if launcher:
                    update_result = subprocess.run(
                        [launcher] + update_command,
                        check=False
                    )

                    if update_result.returncode == 0:
                        result = subprocess.run(
                            [launcher] + package_command,
                            check=False
                        )

            # Fallback: pip in der aktiven Python-Umgebung.
            if result is None or result.returncode != 0:
                result = subprocess.run(
                    [
                        sys.executable, "-m", "pip",
                        "install", "PyQt6"
                    ],
                    check=False
                )
        else:
            QMessageBox.warning(
                None,
                _startup_text("qtsvg_unsupported_title"),
                _startup_text("qtsvg_unsupported", system=system)
            )
            return False

        if result.returncode != 0:
            QMessageBox.warning(
                None,
                _startup_text("qtsvg_failed_title"),
                _startup_text("qtsvg_failed")
            )
            return False

        # Installation tatsächlich überprüfen.
        from PyQt6.QtSvg import QSvgRenderer

        QMessageBox.information(
            None,
            _startup_text("qtsvg_success_title"),
            _startup_text("qtsvg_success")
        )

        os.execv(sys.executable, [sys.executable] + sys.argv)

    except Exception as exc:
        QMessageBox.warning(
            None,
            _startup_text("qtsvg_error_title"),
            str(exc)
        )
        return False

    return True


def main():
    """Configure Qt and start the OSCam Patch Manager GUI."""
    # Avoid accidental recursive elevation.
    

    os.environ.setdefault("QT_AUTO_SCREEN_SCALE_FACTOR", "1")
    os.environ.setdefault("NO_AT_BRIDGE", "1")

    system = platform.system()
    if system == "Linux" and not os.environ.get("QT_QPA_PLATFORM"):
        if os.environ.get("WAYLAND_DISPLAY"):
            os.environ["QT_QPA_PLATFORM"] = "wayland"
        elif os.environ.get("DISPLAY"):
            os.environ["QT_QPA_PLATFORM"] = "xcb"
    elif system == "Windows":
        for stream in (sys.stdout, sys.stderr):
            if hasattr(stream, "reconfigure"):
                try:
                    stream.reconfigure(encoding="utf-8")
                except (OSError, ValueError):
                    pass

    try:
        policy = getattr(Qt.HighDpiScaleFactorRoundingPolicy, "PassThrough", None)
        if policy is not None:
            QApplication.setHighDpiScaleFactorRoundingPolicy(policy)
    except Exception:
        pass

    plugin_path = QLibraryInfo.path(QLibraryInfo.LibraryPath.PluginsPath)
    if plugin_path:
        os.environ.setdefault("QT_QPA_PLATFORM_PLUGIN_PATH", plugin_path)

    from qt_webengine_runtime import prepare_webengine

    prepare_webengine()
    app = get_application()
    from button_icons import install_dialog_button_icons

    install_dialog_button_icons()
    app.setStyle("Fusion")

    screen = app.primaryScreen()
    if screen is not None:
        geometry = screen.availableGeometry()
        width, height = geometry.width(), geometry.height()
    else:
        width, height = 0, 0

    try:
        import getpass
        current_user = getpass.getuser()
    except Exception:
        current_user = (
            os.environ.get("USERNAME")
            or os.environ.get("USER")
            or "unknown"
        )

   

    

    main_window = None

    def actually_start():
        nonlocal main_window
        print(_startup_text("trace_start"), flush=True)
        try:
            main_window = PatchManagerGUI()

            main_window.setWindowTitle("OSCam Emu Patch Manager new - by speedy005")
            main_window.show()
            main_window._debug_timer = QTimer(main_window)
            main_window._debug_timer.setSingleShot(True)
            main_window._debug_timer.timeout.connect(
                lambda: print(_startup_text("persistent_timer"), flush=True)
            )
            main_window._debug_timer.start(3000)
            QTimer.singleShot(3000, lambda: print(_startup_text("timer_test"), flush=True))
            main_window.raise_()

            # Fenstergeometrie nach dem Anzeigen wiederherstellen.

            def restore_main_window():
                print(_startup_text("trace_restore"), flush=True)
                try:
                    main_window._restore_window_state_after_show()
                except Exception:
                    traceback.print_exc()

                def debug_layout_sizes():
                    _original_stdout = sys.stdout
                    sys.stdout = sys.__stderr__
                    try:
                        print("\\n========== OSCAM LAYOUT DIAGNOSE ==========", flush=True)
                        print(
                            f"Fenster: {main_window.width()}x{main_window.height()}",
                            flush=True,
                        )
    
                        layout = main_window.layout()
                        if layout is not None:
                            print(
                                f"Hauptlayout: Höhe={layout.geometry().height()}, "
                                f"sizeHint={layout.sizeHint().height()}",
                                flush=True,
                            )
                            for i in range(layout.count()):
                                item = layout.itemAt(i)
                                widget = item.widget()
                                if widget is not None:
                                    print(
                                        f"{i}: {widget.objectName() or widget.__class__.__name__}: "
                                        f"Höhe={widget.height()}, "
                                        f"sizeHint={widget.sizeHint().height()}, "
                                        f"min={widget.minimumHeight()}, "
                                        f"max={widget.maximumHeight()}",
                                        flush=True,
                                    )
    
                        for name in (
                            "console_panel", "info_text", "header_widget",
                            "controls_group", "grid_container",
                        ):
                            widget = getattr(main_window, name, None)
                            if widget is not None:
                                print(
                                    f"{name}: Höhe={widget.height()}, "
                                    f"sizeHint={widget.sizeHint().height()}, "
                                    f"min={widget.minimumHeight()}, "
                                    f"max={widget.maximumHeight()}",
                                    flush=True,
                                )
    
                        print("\\n========== BUTTON SICHTBARKEIT ==========", flush=True)

                        container = getattr(main_window, "grid_container", None)
                        if container is not None:
                            print(
                                f"GRID CONTAINER: visible={container.isVisible()}, "
                                f"hidden={container.isHidden()}, "
                                f"geometry={container.geometry()}",
                                flush=True,
                            )

                        buttons = getattr(main_window, "buttons", {})
                        for key, button in buttons.items():
                            if button is None:
                                continue

                            parent = button.parentWidget()
                            print(
                                f"{key}: visible={button.isVisible()}, "
                                f"hidden={button.isHidden()}, "
                                f"parent={parent.objectName() if parent else None}, "
                                f"geometry={button.geometry()}",
                                flush=True,
                            )

                        for name in (
                            "btn_patch_online",
                            "btn_check_commit",
                            "btn_modifier",
                            "btn_check_tools",
                            "btn_fix_perms",
                        ):
                            button = getattr(main_window, name, None)
                            if button is None:
                                print(f"{name}: NICHT VORHANDEN", flush=True)
                                continue

                            parent = button.parentWidget()
                            print(
                                f"{name}: text={button.text()!r}, "
                                f"visible={button.isVisible()}, "
                                f"geometry={button.geometry()}, "
                                f"sizeHint={button.sizeHint()}, "
                                f"minimumSizeHint={button.minimumSizeHint()}, "
                                f"minimum={button.minimumWidth()}, "
                                f"maximum={button.maximumWidth()}, "
                                f"parent={parent.objectName() if parent else None}",
                                flush=True,
                            )

                        print("========== ENDE BUTTON SICHTBARKEIT ==========", flush=True)
                        
                        from pathlib import Path

                        diag_file = Path(__file__).with_name(
                            "button_visibility_debug.txt"
                        )

                        with diag_file.open("w", encoding="utf-8") as f:
                            container = getattr(
                                main_window, "grid_container", None
                            )

                            f.write(f"GRID CONTAINER: {container!r}\n")

                            if container is not None:
                                f.write(
                                    f"visible={container.isVisible()}\n"
                                    f"hidden={container.isHidden()}\n"
                                    f"geometry={container.geometry()}\n"
                                )

                            for key, button in getattr(
                                main_window, "buttons", {}
                            ).items():
                                if button is None:
                                    continue

                                parent = button.parentWidget()
                                f.write(
                                    f"{key}: "
                                    f"visible={button.isVisible()}, "
                                    f"hidden={button.isHidden()}, "
                                    f"enabled={button.isEnabled()}, "
                                    f"parent={parent!r}, "
                                    f"geometry={button.geometry()}\n"
                                )

                        print("========== ENDE DIAGNOSE ==========\\n", flush=True)
                    finally:
                        sys.stdout = _original_stdout
                QTimer.singleShot(1500, debug_layout_sizes)

            QTimer.singleShot(1000, restore_main_window)


            if "--perform-update" in sys.argv:
                sys.argv.remove("--perform-update")
                if hasattr(main_window, "plugin_update_action"):
                    QTimer.singleShot(
                        1500,
                        main_window.plugin_update_action,
                    )
                else:
                    print(
                        _startup_text("update_missing")
                    )

            if hasattr(main_window, "update_ui_texts"):
                QTimer.singleShot(100, main_window.update_ui_texts)

            if system == "Windows":
                try:
                    import winsound
                    winsound.Beep(1500, 100)
                except Exception:
                    pass

        except Exception:
            details = traceback.format_exc()
            print(f"FATAL ERROR:\n{details}")
            message = QMessageBox()
            message.setIcon(QMessageBox.Icon.Critical)
            message.setWindowTitle(_startup_text("fatal_title"))
            message.setText(_startup_text("fatal_message"))
            message.setDetailedText(details)
            message.setStyleSheet(
                "background-color: #050505; color: #00ff41; "
                "font-family: 'Consolas';"
            )
            message.exec()
            app.exit(1)

    def launch_main_gui():
        QTimer.singleShot(200, actually_start)

    # Splash-Einstellungen aus der zentralen config.json laden.
    splash_config = {}
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as handle:
            loaded_config = json.load(handle)
        if isinstance(loaded_config, dict):
            splash_config = loaded_config
    except (OSError, json.JSONDecodeError, TypeError):
        pass

    splash_mode = str(splash_config.get("splash_mode", "bot")).lower()
    if splash_mode not in ("bot", "premium", "dashboard", "reactor360", "nebula", "minimal", "off"):
        splash_mode = "bot"

    if splash_mode == "off":
        print(_startup_text("splash_disabled"))
        QTimer.singleShot(0, actually_start)
    else:
        try:
            splash_duration = splash_config.get("splash_duration", 22000)
            try:
                splash_duration = max(5000, min(60000, int(splash_duration)))
            except (TypeError, ValueError):
                splash_duration = 22000
            splash_sound_enabled = bool(
                splash_config.get("splash_sound_enabled", True)
            )
            try:
                splash_volume = max(0, min(100, int(
                    splash_config.get("splash_volume", 65)
                )))
            except (TypeError, ValueError):
                splash_volume = 65
            try:
                splash_speed = max(50, min(200, int(
                    splash_config.get("splash_speed", 100)
                )))
            except (TypeError, ValueError):
                splash_speed = 100

            splash_profiles = splash_config.get("splash_sound_profiles", {})
            if not isinstance(splash_profiles, dict):
                splash_profiles = {}
            selected_sound_profile = splash_profiles.get(splash_mode, {})
            if not isinstance(selected_sound_profile, dict):
                selected_sound_profile = {}

            splash = CinematicMatrixSplash(
                duration=splash_duration,
                sound_enabled=splash_sound_enabled,
                sound_volume=splash_volume,
                variant=splash_mode,
                animation_speed=splash_speed,
                sound_profile=selected_sound_profile,
            )
            splash.finished.connect(launch_main_gui)
            splash.show()
        except Exception as exc:
            print(_startup_text("splash_skipped", error=exc))
            actually_start()

    return app.exec()
