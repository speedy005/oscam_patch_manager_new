"""OSCam Patch Manager: application entry point."""

if __name__ == "__main__":
    from first_start import launch_entry

    raise SystemExit(launch_entry('starter'))


import ctypes
import os
import platform
import shutil
import subprocess
import sys
import traceback

from PyQt6.QtCore import QLibraryInfo, QTimer, Qt
from PyQt6.QtWidgets import QApplication, QMessageBox
from qt_application import get_application

# Retained for compatibility with existing project/bootstrap behavior.
from bootstrap import auto_install_emoji_font  # noqa: F401
from bootstrap import _bootstrap_language
from dialogs_splash import CinematicMatrixSplash
from gui import PatchManagerGUI


APP_TITLE = "OSCam Emu Patch Manager new - by speedy005"
ELEVATION_FLAG = "--elevated"
UPDATE_FLAG = "--perform-update"


_STARTER_TEXTS = {'de': {'windows_elevation': 'Windows konnte keine Administratorrechte anfordern (ShellExecute-Fehler '
                             '{result}).',
        'linux_elevation': 'Weder sudo noch pkexec wurde gefunden. Administrator-/Root-Rechte können nicht '
                           'angefordert werden.',
        'elevation_failed': '[SYSTEM] Rechteanhebung fehlgeschlagen: {error}',
        'admin_title': 'Administratorrechte erforderlich',
        'admin_message': 'Die Anwendung konnte nicht mit erhöhten Rechten gestartet werden.\n'
                         '\n'
                         'Details: {error}',
        'update_missing': '[SYSTEM] Update konnte nicht automatisch gestartet werden: Methode '
                          "'plugin_update_action' nicht gefunden.",
        'fatal_log': 'SCHWERWIEGENDER FEHLER:\n{details}',
        'failure_title': 'SYSTEMFEHLER',
        'core_error': 'Kritischer Fehler beim Laden des Kern-Moduls.',
        'splash_skipped': '[SYSTEM] Splash-Screen übersprungen: {error}'},
 'en': {'windows_elevation': 'Windows could not request administrator privileges (ShellExecute error '
                             '{result}).',
        'linux_elevation': 'Neither sudo nor pkexec was found. Administrator/root privileges cannot be '
                           'requested.',
        'elevation_failed': '[SYSTEM] Privilege elevation failed: {error}',
        'admin_title': 'Administrator privileges required',
        'admin_message': 'The application could not be started with elevated privileges.\n\nDetails: {error}',
        'update_missing': "[SYSTEM] Update could not start automatically: method 'plugin_update_action' not "
                          'found.',
        'fatal_log': 'FATAL ERROR:\n{details}',
        'failure_title': 'SYSTEM FAILURE',
        'core_error': 'Critical error while loading the core module.',
        'splash_skipped': '[SYSTEM] Splash screen skipped: {error}'},
 'it': {'windows_elevation': 'Windows non ha potuto richiedere i privilegi di amministratore (errore '
                             'ShellExecute {result}).',
        'linux_elevation': 'Non è stato trovato né sudo né pkexec. Impossibile richiedere i privilegi di '
                           'amministratore/root.',
        'elevation_failed': '[SYSTEM] Elevazione dei privilegi non riuscita: {error}',
        'admin_title': 'Privilegi di amministratore richiesti',
        'admin_message': "Impossibile avviare l'applicazione con privilegi elevati.\n\nDettagli: {error}",
        'update_missing': "[SYSTEM] Impossibile avviare automaticamente l'aggiornamento: metodo "
                          "'plugin_update_action' non trovato.",
        'fatal_log': 'ERRORE FATALE:\n{details}',
        'failure_title': 'ERRORE DI SISTEMA',
        'core_error': 'Errore critico durante il caricamento del modulo principale.',
        'splash_skipped': '[SYSTEM] Schermata iniziale ignorata: {error}'},
 'gr': {'windows_elevation': 'Τα Windows δεν μπόρεσαν να ζητήσουν δικαιώματα διαχειριστή (σφάλμα '
                             'ShellExecute {result}).',
        'linux_elevation': 'Δεν βρέθηκε ούτε το sudo ούτε το pkexec. Δεν είναι δυνατή η αίτηση δικαιωμάτων '
                           'διαχειριστή/root.',
        'elevation_failed': '[SYSTEM] Αποτυχία ανύψωσης δικαιωμάτων: {error}',
        'admin_title': 'Απαιτούνται δικαιώματα διαχειριστή',
        'admin_message': 'Η εφαρμογή δεν μπόρεσε να εκκινηθεί με αυξημένα δικαιώματα.\n'
                         '\n'
                         'Λεπτομέρειες: {error}',
        'update_missing': "[SYSTEM] Η ενημέρωση δεν ξεκίνησε αυτόματα: η μέθοδος 'plugin_update_action' δεν "
                          'βρέθηκε.',
        'fatal_log': 'ΚΡΙΣΙΜΟ ΣΦΑΛΜΑ:\n{details}',
        'failure_title': 'ΣΦΑΛΜΑ ΣΥΣΤΗΜΑΤΟΣ',
        'core_error': 'Κρίσιμο σφάλμα κατά τη φόρτωση της βασικής μονάδας.',
        'splash_skipped': '[SYSTEM] Η αρχική οθόνη παραλείφθηκε: {error}'},
 'pl': {'windows_elevation': 'Windows nie mógł zażądać uprawnień administratora (błąd ShellExecute '
                             '{result}).',
        'linux_elevation': 'Nie znaleziono sudo ani pkexec. Nie można zażądać uprawnień administratora/root.',
        'elevation_failed': '[SYSTEM] Podwyższenie uprawnień nie powiodło się: {error}',
        'admin_title': 'Wymagane uprawnienia administratora',
        'admin_message': 'Nie można uruchomić aplikacji z podwyższonymi uprawnieniami.\n\nSzczegóły: {error}',
        'update_missing': '[SYSTEM] Nie można automatycznie rozpocząć aktualizacji: nie znaleziono metody '
                          "'plugin_update_action'.",
        'fatal_log': 'BŁĄD KRYTYCZNY:\n{details}',
        'failure_title': 'BŁĄD SYSTEMU',
        'core_error': 'Błąd krytyczny podczas ładowania modułu głównego.',
        'splash_skipped': '[SYSTEM] Pominięto ekran startowy: {error}'},
 'tr': {'windows_elevation': 'Windows yönetici yetkilerini isteyemedi (ShellExecute hatası {result}).',
        'linux_elevation': 'sudo veya pkexec bulunamadı. Yönetici/root yetkileri istenemiyor.',
        'elevation_failed': '[SYSTEM] Yetki yükseltme başarısız: {error}',
        'admin_title': 'Yönetici yetkileri gerekli',
        'admin_message': 'Uygulama yükseltilmiş yetkilerle başlatılamadı.\n\nAyrıntılar: {error}',
        'update_missing': "[SYSTEM] Güncelleme otomatik başlatılamadı: 'plugin_update_action' yöntemi "
                          'bulunamadı.',
        'fatal_log': 'KRİTİK HATA:\n{details}',
        'failure_title': 'SİSTEM HATASI',
        'core_error': 'Çekirdek modül yüklenirken kritik hata oluştu.',
        'splash_skipped': '[SYSTEM] Açılış ekranı atlandı: {error}'}}


def _starter_text(key, **kwargs):
    language = _bootstrap_language()
    return _STARTER_TEXTS.get(
        language, _STARTER_TEXTS["de"]
    )[key].format(**kwargs)


def _is_elevated():
    """Return whether this process has administrator/root privileges."""
    system = platform.system()

    if system == "Windows":
        try:
            return bool(ctypes.windll.shell32.IsUserAnAdmin())
        except Exception:
            return False

    if system == "Linux":
        return hasattr(os, "geteuid") and os.geteuid() == 0

    return False


def _restart_elevated():
    """
    Relaunch this script with elevated privileges on Windows or Linux.

    Returns True if a new elevated process was successfully requested.
    On Linux, execv replaces the current process when sudo/pkexec is used.
    """
    system = platform.system()
    script_path = os.path.abspath(sys.argv[0])
    args = [arg for arg in sys.argv[1:] if arg != ELEVATION_FLAG]
    args.append(ELEVATION_FLAG)

    if system == "Windows":
        if _is_elevated():
            return False

        params = subprocess.list2cmdline([script_path, *args])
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
                _starter_text("windows_elevation", result=result)
            )
        return True

    if system == "Linux":
        if _is_elevated():
            return False

        sudo = shutil.which("sudo")
        pkexec = shutil.which("pkexec")

        # Prefer sudo when installed because argv can be passed directly.
        if sudo:
            env_values = {
                key: os.environ[key]
                for key in (
                    "DISPLAY",
                    "XAUTHORITY",
                    "XDG_RUNTIME_DIR",
                    "WAYLAND_DISPLAY",
                    "DBUS_SESSION_BUS_ADDRESS",
                )
                if os.environ.get(key)
            }
            command = [sudo, "env"]
            command.extend(f"{key}={value}" for key, value in env_values.items())
            command.extend([sys.executable, script_path, *args])
            os.execv(sudo, command)
            return True  # pragma: no cover - execv replaces this process

        if pkexec:
            env_exe = shutil.which("env") or "/usr/bin/env"
            env_values = {
                key: os.environ[key]
                for key in (
                    "DISPLAY",
                    "XAUTHORITY",
                    "XDG_RUNTIME_DIR",
                    "WAYLAND_DISPLAY",
                    "DBUS_SESSION_BUS_ADDRESS",
                )
                if os.environ.get(key)
            }
            command = [pkexec, env_exe]
            command.extend(f"{key}={value}" for key, value in env_values.items())
            command.extend([sys.executable, script_path, *args])
            os.execv(pkexec, command)
            return True  # pragma: no cover

        raise RuntimeError(
            _starter_text("linux_elevation")
        )

    # Do not attempt automatic elevation on other operating systems.
    return False


def _configure_qt_environment():
    """Set platform and high-DPI environment options before QApplication."""
    os.environ.setdefault("NO_AT_BRIDGE", "1")

    system = platform.system()

    if system == "Linux" and not os.environ.get("QT_QPA_PLATFORM"):
        if os.environ.get("WAYLAND_DISPLAY"):
            os.environ["QT_QPA_PLATFORM"] = "wayland"
        elif os.environ.get("DISPLAY"):
            os.environ["QT_QPA_PLATFORM"] = "xcb"

    if system == "Windows":
        for stream in (sys.stdout, sys.stderr):
            if hasattr(stream, "reconfigure"):
                try:
                    stream.reconfigure(encoding="utf-8")
                except (OSError, ValueError):
                    pass

    # Qt 6 handles high-DPI scaling natively. Set this only if the user
    # has not explicitly configured a scale factor.
    os.environ.setdefault("QT_ENABLE_HIGHDPI_SCALING", "1")

    try:
        policy = Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
        QApplication.setHighDpiScaleFactorRoundingPolicy(policy)
    except (AttributeError, RuntimeError):
        pass

    plugin_path = QLibraryInfo.path(QLibraryInfo.LibraryPath.PluginsPath)
    if plugin_path:
        os.environ.setdefault("QT_QPA_PLATFORM_PLUGIN_PATH", plugin_path)


def main():
    """Configure Qt and launch the Patch Manager."""
    # Avoid elevation loops when the elevated child starts.
    if ELEVATION_FLAG not in sys.argv and platform.system() in ("Windows", "Linux"):
        if not _is_elevated():
            try:
                if _restart_elevated():
                    # Windows starts a separate process; close the unelevated one.
                    return 0
            except Exception as exc:
                print(_starter_text("elevation_failed", error=exc), file=sys.stderr)
                try:
                    app = get_application()
                    QMessageBox.critical(
                        None,
                        _starter_text("admin_title"),
                        _starter_text("admin_message", error=exc),
                    )
                except Exception:
                    pass
                return 1

    _configure_qt_environment()

    from qt_webengine_runtime import prepare_webengine

    prepare_webengine()
    app = get_application()
    from button_icons import install_dialog_button_icons

    install_dialog_button_icons()
    app.setApplicationName("OSCam Patch Manager")
    app.setStyle("Fusion")

    main_window = None
    splash = None

    def actually_start():
        nonlocal main_window
        try:
            main_window = PatchManagerGUI()
            main_window.setWindowTitle(APP_TITLE)

            # True fullscreen: no title bar or taskbar. Qt layouts should adapt
            # to the available screen size; widget-specific fixed sizes in gui.py
            # may still need responsive-layout adjustments.
            main_window.showFullScreen()
            main_window.raise_()
            main_window.activateWindow()

            if UPDATE_FLAG in sys.argv:
                sys.argv.remove(UPDATE_FLAG)
                if hasattr(main_window, "plugin_update_action"):
                    QTimer.singleShot(1500, main_window.plugin_update_action)
                else:
                    print(
                        _starter_text("update_missing")
                    )

            if hasattr(main_window, "update_ui_texts"):
                QTimer.singleShot(100, main_window.update_ui_texts)

            if platform.system() == "Windows":
                try:
                    import winsound
                    winsound.Beep(1500, 100)
                except Exception:
                    pass

        except Exception:
            details = traceback.format_exc()
            print(_starter_text("fatal_log", details=details), file=sys.stderr)

            message = QMessageBox()
            message.setIcon(QMessageBox.Icon.Critical)
            message.setWindowTitle(_starter_text("failure_title"))
            message.setText(_starter_text("core_error"))
            message.setDetailedText(details)
            message.setStyleSheet(
                "background-color: #050505; color: #00ff41; "
                "font-family: 'Consolas';"
            )
            message.exec()
            app.exit(1)

    def launch_main_gui():
        # Let Qt finish closing/painting the splash screen first.
        QTimer.singleShot(200, actually_start)

    try:
        splash = CinematicMatrixSplash(duration=5000)
        splash.finished.connect(launch_main_gui)
        splash.show()
    except Exception as exc:
        print(_starter_text("splash_skipped", error=exc), file=sys.stderr)
        actually_start()

    return app.exec()
