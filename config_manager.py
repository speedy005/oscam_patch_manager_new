"""OSCam Patch Manager module fragment: Application configuration persistence."""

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
from workers import safe_play


_CONFIG_MANAGER_TEXTS = {'de': {'invalid_updates': 'save_config erwartet ein dict, erhalten: {type_name}',
        'invalid_config': 'Vorhandene config.json ist ungültig und wurde nicht überschrieben: {error}',
        'exit_saved': '✅ Beendet & Gespeichert',
        'settings_saved': '✅ Einstellungen gespeichert',
        'save_error': 'Fehler beim Speichern: {error}',
        'create_config_error': '⚠️ Fehler beim Erstellen der Config: {error}',
        'save_config_error': '⚠️ Fehler beim Speichern der Config: {error}',
        'critical_config_error': '⚠️ Kritischer Config Fehler: {error}'},
 'en': {'invalid_updates': 'save_config expects a dict, received: {type_name}',
        'invalid_config': 'The existing config.json is invalid and was not overwritten: {error}',
        'exit_saved': '✅ Exit & Saved',
        'settings_saved': '✅ Settings saved',
        'save_error': 'Error saving settings: {error}',
        'create_config_error': '⚠️ Error creating the configuration: {error}',
        'save_config_error': '⚠️ Error saving the configuration: {error}',
        'critical_config_error': '⚠️ Critical configuration error: {error}'},
 'it': {'invalid_updates': 'save_config richiede un dict, ricevuto: {type_name}',
        'invalid_config': 'Il file config.json esistente non è valido e non è stato sovrascritto: {error}',
        'exit_saved': '✅ Uscita e salvataggio completati',
        'settings_saved': '✅ Impostazioni salvate',
        'save_error': 'Errore durante il salvataggio: {error}',
        'create_config_error': '⚠️ Errore durante la creazione della configurazione: {error}',
        'save_config_error': '⚠️ Errore durante il salvataggio della configurazione: {error}',
        'critical_config_error': '⚠️ Errore critico di configurazione: {error}'},
 'gr': {'invalid_updates': 'Η save_config απαιτεί dict, ελήφθη: {type_name}',
        'invalid_config': 'Το υπάρχον config.json δεν είναι έγκυρο και δεν αντικαταστάθηκε: {error}',
        'exit_saved': '✅ Έξοδος και αποθήκευση',
        'settings_saved': '✅ Οι ρυθμίσεις αποθηκεύτηκαν',
        'save_error': 'Σφάλμα κατά την αποθήκευση: {error}',
        'create_config_error': '⚠️ Σφάλμα δημιουργίας της διαμόρφωσης: {error}',
        'save_config_error': '⚠️ Σφάλμα αποθήκευσης της διαμόρφωσης: {error}',
        'critical_config_error': '⚠️ Κρίσιμο σφάλμα διαμόρφωσης: {error}'},
 'pl': {'invalid_updates': 'save_config oczekuje dict, otrzymano: {type_name}',
        'invalid_config': 'Istniejący plik config.json jest nieprawidłowy i nie został nadpisany: {error}',
        'exit_saved': '✅ Zakończono i zapisano',
        'settings_saved': '✅ Ustawienia zapisane',
        'save_error': 'Błąd podczas zapisywania: {error}',
        'create_config_error': '⚠️ Błąd podczas tworzenia konfiguracji: {error}',
        'save_config_error': '⚠️ Błąd podczas zapisywania konfiguracji: {error}',
        'critical_config_error': '⚠️ Krytyczny błąd konfiguracji: {error}'},
 'tr': {'invalid_updates': 'save_config bir dict bekliyor, alınan: {type_name}',
        'invalid_config': 'Mevcut config.json geçersiz ve üzerine yazılmadı: {error}',
        'exit_saved': '✅ Çıkıldı ve kaydedildi',
        'settings_saved': '✅ Ayarlar kaydedildi',
        'save_error': 'Kaydetme hatası: {error}',
        'create_config_error': '⚠️ Yapılandırma oluşturma hatası: {error}',
        'save_config_error': '⚠️ Yapılandırma kaydetme hatası: {error}',
        'critical_config_error': '⚠️ Kritik yapılandırma hatası: {error}'}}


def _config_manager_language(owner=None):
    """Resolve the GUI language or read the saved configuration."""
    import json

    language = getattr(owner, "LANG", None)

    if language is None:
        try:
            with open(
                globals().get("CONFIG_FILE", "config.json"),
                "r",
                encoding="utf-8-sig",
            ) as handle:
                config = json.load(handle)

            if isinstance(config, dict):
                language = config.get("language", "de")

        except (OSError, ValueError, TypeError):
            pass

    if language is None:
        language = "de"

    language = str(language).strip().lower()[:2]

    if language == "el":
        language = "gr"

    return language if language in _CONFIG_MANAGER_TEXTS else "en"


def _config_manager_text(owner, text_key, **kwargs):
    language = _config_manager_language(owner)
    return _CONFIG_MANAGER_TEXTS[language][text_key].format(**kwargs)


def _write_config_with_webif(path, cfg):
    """Keep the live receiver settings when saving unrelated application settings."""
    from pathlib import Path
    from PyQt6.QtCore import QLockFile, QSaveFile, QIODevice

    path = Path(path).resolve()
    lock = QLockFile(str(path) + ".lock")
    lock.setStaleLockTime(0)
    if not lock.tryLock(0):
        raise OSError("config.json is being updated")
    try:
        if path.is_file():
            existing = json.loads(path.read_text(encoding="utf-8-sig"))
            if isinstance(existing, dict) and "webif_styles" in existing:
                cfg["webif_styles"] = existing["webif_styles"]
        output = QSaveFile(str(path))
        data = json.dumps(cfg, indent=4, ensure_ascii=False).encode("utf-8")
        if not output.open(QIODevice.OpenModeFlag.WriteOnly):
            raise OSError(output.errorString())
        if output.write(data) != len(data):
            output.cancelWriting()
            raise OSError(output.errorString())
        if not output.commit():
            raise OSError(output.errorString())
    finally:
        lock.unlock()


def save_config(cfg_updates, gui_instance=None, silent=False):
    """
    Speichert Config-Updates und synchronisiert Timer, ProgressBar, Theme sowie S3, S4 & NCam Pfade.
    Pfade werden plattformunabhängig für Windows 11 und Linux normalisiert.
    FIX: Verhindert das Vertauschen und ungewollte Grün-Werden falscher Buttons beim S4-Update.
    """
    import os, json, platform
    from PyQt6.QtCore import QTimer

    # Sicherstellen, dass CONFIG_FILE global bekannt ist
    CONFIG_FILE = globals().get("CONFIG_FILE", "config.json")

    try:
        # 0. Eine einzige, klare Schnittstelle: Updates müssen ein Dictionary sein.
        if cfg_updates is None:
            cfg_updates = {}
        if not isinstance(cfg_updates, dict):
            raise TypeError(
                _config_manager_text(gui_instance, 'invalid_updates', type_name=type(cfg_updates).__name__)
            )
        cfg_updates = dict(cfg_updates)

        # 1. Bestehende Config laden
        current_cfg = {}
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    current_cfg = json.load(f)
            except Exception as exc:
                raise ValueError(
                    _config_manager_text(gui_instance, 'invalid_config', error=str(exc))
                ) from exc

        # --- OS-SCHUTZ: Pfade vor dem Mergen plattformunabhängig säubern ---
        is_win = platform.system() == "Windows"
        path_keys = [
            "work_dir",
            "s3_custom_path",
            "ncam_custom_path",
            "s3_patch_path",
            "ncam_patch_path",
            "s4_patch_path",
            "s4_custom_path",
        ]
        
        for key in list(cfg_updates.keys()):
            if key in path_keys and isinstance(cfg_updates[key], str):
                path_val = cfg_updates[key]
                # Pfade nicht künstlich zwischen Betriebssystemen umschreiben.
                # Ein Windows-Pfad darf unter Linux in der Config sichtbar bleiben,
                # statt durch das Entfernen von "C:" beschädigt zu werden.
                if is_win:
                    path_val = os.path.normpath(path_val)
                cfg_updates[key] = path_val

        # 2. Mergen der neuen Updates
        current_cfg.update(cfg_updates)

        # 3. Globale Variablen setzen (mit korrigiertem simplebuild4 Fallback)
        default_s3 = "C:\\s3" if is_win else "/opt/s3"
        default_ncam = "C:\\opt\\ncam" if is_win else "/opt/s3_ncam_bonecrew"
        default_s4 = "C:\\opt\\simplebuild4" if is_win else "/opt/simplebuild4"

        globals()["S3_PATH"] = current_cfg.get("s3_custom_path", default_s3)
        globals()["NCAM_PATH"] = current_cfg.get("ncam_custom_path", default_ncam)
        globals()["S4_PATH"] = current_cfg.get("s4_custom_path", default_s4)
        globals()["THEME_MODE"] = current_cfg.get("theme_mode", "standard")
        globals()["BLINK_SPEED"] = current_cfg.get("blink_speed", 500)

        # 4. System-Werte & Pfad-Synchronisation
        if gui_instance:
            # Wir laden die Pfade IMMER frisch aus der Gesamt-Config für das GUI-Objekt.
            gui_instance.S3_PATH = current_cfg.get("s3_custom_path", default_s3)
            gui_instance.NCAM_PATH = current_cfg.get("ncam_custom_path", default_ncam)
            gui_instance.S4_PATH = current_cfg.get("s4_custom_path", default_s4)

            # Timer-Logik für LEDs/Blinken
            blink_speed = current_cfg.get("blink_speed", 500)
            led_globally_on = current_cfg.get("led_enabled", True)

            timer = getattr(
                gui_instance, "master_timer", getattr(gui_instance, "blink_timer", None)
            )
            if timer:
                if (
                    getattr(gui_instance, "is_loading", False)
                    or blink_speed >= 950
                    or not led_globally_on
                ):
                    timer.stop()
                    if hasattr(gui_instance, "force_user_leds_static"):
                        gui_instance.force_user_leds_static()
                else:
                    timer.setInterval(max(10, blink_speed))
                    if not timer.isActive():
                        timer.start()

            # --- THEME FIX ---
            # Theme nicht bei jedem beliebigen Config-Update neu anwenden.
            # Besonders wichtig bei Commit-Anzahl/Pfadänderungen: dadurch werden
            # keine unnötigen Repaints und keine QMainWindow-only Methoden aufgerufen.
            if "theme_mode" in cfg_updates or "color" in cfg_updates:
                theme = str(current_cfg.get("theme_mode", "standard")).lower()
                color = str(current_cfg.get("color", "Classics")).lower()

                if "matrix" in theme or "matrix" in color:
                    if hasattr(gui_instance, "enable_matrix_theme"):
                        gui_instance.enable_matrix_theme()
                    current_cfg["theme_mode"] = "matrix"
                else:
                    if hasattr(gui_instance, "enable_standard_theme"):
                        gui_instance.enable_standard_theme()
                    current_cfg["theme_mode"] = "standard"

        # 5. Speichern in die Datei
        _write_config_with_webif(CONFIG_FILE, current_cfg)

        # 6. UI & Feedback Logik
        if gui_instance:
            # Beide Attribute müssen auf dasselbe Dictionary zeigen.
            # Sonst arbeitet ein Teil der GUI mit einer veralteten Config.
            gui_instance.current_config = current_cfg
            gui_instance.cfg = current_cfg
            is_loading = getattr(gui_instance, "is_loading", False)
            is_closing = getattr(gui_instance, "is_closing", False)

            if not is_loading and not silent:
                if "safe_play" in globals() and not is_closing:
                    safe_play("dialog-information.oga")

                lang = getattr(gui_instance, "LANG", "de").lower()[:2]

                if is_closing:
                    msg = _config_manager_text(gui_instance, 'exit_saved')
                    log_color = "#FFD700"
                    pbar_style = (
                        "QProgressBar::chunk {"
                        "background: qlineargradient(x1:0, y1:0, x2:1, y2:0, "
                        "stop:0.0 #FF0000, stop:0.2 #FF7F00, stop:0.4 #FFFF00, "
                        "stop:0.6 #00FF00, stop:0.8 #0000FF, stop:1.0 #8B00FF); "
                        "border-radius:5px;}"
                    )
                else:
                    msg = _config_manager_text(gui_instance, 'settings_saved')
                    log_color = "#00FF41" if "matrix" in str(current_cfg.get("theme_mode")).lower() else "#00FFFF"
                    pbar_style = "QProgressBar::chunk { background-color: #2ecc71; border-radius: 5px; }"

                pbar = getattr(gui_instance, "progress_bar", None)
                if pbar:
                    pbar.setValue(100)
                    pbar.setFormat(msg)
                    pbar.setStyleSheet(
                        f"QProgressBar {{ text-align: center; color: black; font-weight: 900; background: #111; border: 1px solid #333; }} {pbar_style}"
                    )
                    if not is_closing:
                        if hasattr(gui_instance, "pbar_idle"):
                            QTimer.singleShot(3000, gui_instance.pbar_idle)
                        else:
                            QTimer.singleShot(3000, lambda: pbar.setStyleSheet(""))

                if hasattr(gui_instance, "log_message"):
                    gui_instance.log_message(
                        f"<span style='color:{log_color}; font-weight:700;'><b>{msg}</b></span>"
                    )

        return True

    except Exception as e:
        print(_config_manager_text(gui_instance, 'save_error', error=e))
        return False

# ===================== CONFIG =====================
def load_config(gui_instance=None):
    """
    Lädt die Config, korrigiert Pfade für Windows/Linux, ergänzt fehlende Keys
    und synchronisiert die GUI. Optimiert für Oracle VM, Linux & Windows.
    FIX: Verhindert, dass Pfad-Normalisierungen beim Start die Buttons auf Orange zurückwerfen.
    """
    import os, json, platform
    from PyQt6.QtCore import QTimer

    is_win = platform.system() == "Windows"
    CORRECT_URL = "https://github.com/oscam-mirror/oscam-emu.git"
    CONFIG_FILE = globals().get("CONFIG_FILE", "config.json")
    
    base_patch_dir = globals().get(
        "OLD_PATCH_DIR", os.path.dirname(os.path.abspath(__file__))
    )

    # --- Dynamische Standard-Pfade je nach OS ---
    default_s3 = "C:\\s3" if is_win else "/opt/s3"
    default_ncam = "C:\\opt\\ncam" if is_win else "/opt/s3_ncam_bonecrew"
    default_s4 = "C:\\opt\\simplebuild4" if is_win else "/opt/simplebuild4"

    
    default_cfg = {
        "commit_count": 5,

        # Commit-Verlauf
        "last_stream_commit": "",
        "previous_stream_commit": "",

        "color": "Classics",
        "language": "de",
        "s3_patch_path": os.path.normpath(base_patch_dir),
        "ncam_patch_path": os.path.normpath(base_patch_dir),
        "work_dir": os.getcwd(),
        "s4_patch_path": os.path.normpath(base_patch_dir),
        "s3_custom_path": default_s3,
        "ncam_custom_path": default_ncam,
        "s4_custom_path": default_s4,
        "s3_repository_name": "S3 Standard (Original)",
        "patch_modifier": "speedy005",
        "EMUREPO": CORRECT_URL,
        "theme_mode": "standard",
        "blink_speed": 500,
        "led_enabled": True,

        # Weitere dauerhaft gespeicherte Einstellungen
        "allow_telemetry": True,
        "last_stream_commit": "",
        "previous_stream_commit": "",
        "ncam_patch_path": r"C:\Users\chris\Downloads\oscam_patch_manager\oscam_patch_manager_new\s3_ncam_bonecrew\support\patches",
        "s4_patch_path": r"C:\Users\chris\Downloads\oscam_patch_manager\oscam_patch_manager_new\s4\data\patches",
        "oscam_source": "speedy Oscan",
        "emu_repo_url": "https://github.com/speedy005/Oscam-emu.git",
        "weather_city": "Ratingen",
        "s3_repository_name": "S3 Simplebuild",
    }


    # --- Config-Datei erstellen, falls nicht vorhanden ---
    if not os.path.exists(CONFIG_FILE):
        try:
            _write_config_with_webif(CONFIG_FILE, default_cfg)
        except Exception as e:
            print(_config_manager_text(gui_instance, 'create_config_error', error=e))
        return default_cfg.copy()

    try:
        # --- Config laden ---
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            cfg = json.load(f)

        if not isinstance(cfg, dict):
            cfg = default_cfg.copy()

                # --- Fehlende Keys ergänzen & Pfade normalisieren ---
        needs_save = False

        path_keys = [
            "work_dir",
            "s3_custom_path",
            "ncam_custom_path",
            "s3_patch_path",
            "ncam_patch_path",
            "s4_patch_path",
            "s4_custom_path",
        ]

        # Fehlende Standardwerte ergänzen
        for key, value in default_cfg.items():
            if key not in cfg:
                cfg[key] = value
                needs_save = True

        # Pfade unabhängig davon normalisieren, ob der Key neu ist
        for key in path_keys:
            path_value = cfg.get(key)

            if not isinstance(path_value, str) or not path_value.strip():
                continue

            is_windows_drive_path = (
                len(path_value) >= 3
                and path_value[1] == ":"
                and path_value[2] in ("\\", "/")
            )

            # Windows-Pfade unter Linux unverändert erhalten
            if not is_win and is_windows_drive_path:
                cleaned_path = path_value
            else:
                cleaned_path = os.path.normpath(path_value)

            if path_value != cleaned_path:
                cfg[key] = cleaned_path
                needs_save = True

        # --- Korrektur der EMUREPO URL ---
        current_repo = str(cfg.get("EMUREPO", "")).strip()
        if len(current_repo) < 8:
            cfg["EMUREPO"] = CORRECT_URL
            needs_save = True

        if needs_save:
            try:
                _write_config_with_webif(CONFIG_FILE, cfg)
            except Exception as e:
                print(_config_manager_text(gui_instance, 'save_config_error', error=e))

        # --- Globale Variablen setzen ---
        globals()["EMUREPO"] = cfg["EMUREPO"]
        globals()["PATCH_MODIFIER"] = cfg["patch_modifier"]
        globals()["THEME_MODE"] = cfg.get("theme_mode", "standard")
        globals()["BLINK_SPEED"] = cfg.get("blink_speed", 500)
        globals()["S3_PATH"] = cfg["s3_custom_path"]
        globals()["NCAM_PATH"] = cfg["ncam_custom_path"]
        globals()["S4_PATH"] = cfg["s4_custom_path"]
        globals()["NCAM_PATCH_PATH"] = cfg.get("ncam_patch_path", cfg.get("s3_patch_path", base_patch_dir))
        globals()["S4_PATCH_PATH"] = cfg.get("s4_patch_path", cfg.get("s3_patch_path", base_patch_dir))

        # --- GUI-Integration ---
        if gui_instance:
            # ERZWUNGEN: Wir befüllen die Instanz-Config als ALLERERSTES,
            # damit update_ui_texts beim Zeichnen sofort darauf zugreifen kann!
            gui_instance.current_config = cfg
            gui_instance.S3_PATH = cfg["s3_custom_path"]
            gui_instance.NCAM_PATH = cfg["ncam_custom_path"]
            gui_instance.S4_PATH = cfg["s4_custom_path"]

            # Buttons Höhe setzen
            button_height = getattr(gui_instance, "BUTTON_HEIGHT", 40)
            if hasattr(gui_instance, "all_buttons"):
                for btn in gui_instance.all_buttons:
                    btn.setFixedHeight(button_height)

            # --- THEME FIX ---
            theme_color = str(cfg.get("color", "Classics")).lower()
            theme_mode = str(cfg.get("theme_mode", "standard")).lower()

            if "matrix" in theme_color or "matrix" in theme_mode:
                if hasattr(gui_instance, "enable_matrix_theme"):
                    gui_instance.enable_matrix_theme()
            else:
                if hasattr(gui_instance, "enable_standard_theme"):
                    gui_instance.enable_standard_theme()

            # LEDs / Blink-Timer synchronisieren
            led_enabled = cfg.get("led_enabled", True)
            if hasattr(gui_instance, "toggle_leds"):
                gui_instance.toggle_leds(led_enabled)
            
            blink_speed = cfg.get("blink_speed", 500)
            timer = getattr(gui_instance, "master_timer", getattr(gui_instance, "blink_timer", None))
            
            if timer:
                timer.setInterval(max(10, blink_speed))
                if led_enabled and not timer.isActive():
                    timer.start()
                elif not led_enabled:
                    timer.stop()
                    if hasattr(gui_instance, "force_user_leds_static"):
                        gui_instance.force_user_leds_static()

            # Startet die Textaktualisierung sicher nach 50ms, wenn der Splash-Screen die GUI freigibt
            if hasattr(gui_instance, "update_ui_texts"):
                QTimer.singleShot(50, gui_instance.update_ui_texts)

        return cfg

    except Exception as e:
        print(_config_manager_text(gui_instance, 'critical_config_error', error=e))
        return default_cfg.copy()

# ===================== INFOSCREEN =====================
