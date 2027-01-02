"""OSCam Patch Manager module fragment: Main Patch Manager GUI."""

from gui_shutdown import Shutdown, closing
from button_icons import icon_button
from PyQt6.QtCore import QEvent, QObject, QSettings
from PyQt6.QtWidgets import (
    QApplication,
    QPushButton,
    QToolButton,
    QAbstractButton,
)
import math
import os
import struct
import tempfile
import wave
import shlex
from PyQt6.QtCore import QThread, pyqtSignal
from weather import open_weather_window


def _open_cyber_center(gui):
    from cyber_center import CyberCenterDialog

    colors = getattr(gui, "current_diff_colors", None)
    if not isinstance(colors, dict):
        colors = globals().get("current_diff_colors", {})

    dialog = CyberCenterDialog(
        gui,
        language=getattr(gui, "LANG", "de"),
        colors=colors,
    )
    dialog.exec()



def _open_patch_diff_viewer(gui):
    from patch_diff_viewer import PatchDiffViewer

    dialog = PatchDiffViewer(
        gui,
        language=getattr(gui, "LANG", "de"),
    )
    dialog.exec()


def _open_achievement_system(gui):
    from achievement_system import AchievementDialog

    dialog = AchievementDialog(
        gui,
        language=getattr(gui, "LANG", "de"),
    )
    dialog.exec()


from gui_helpers import (
    _PatchCreateBridge,
    _PatchCreateWorker,
    ResponsiveGridReflow,
    ButtonClickSoundFilter,
    SystemSoundManager,
)

_ACTIVE_SOUND_MANAGER = None


from sound_routing import safe_play, set_active_sound_manager, sound_text
from ui_sound import show_sound_test
from sound_console import FOOTER_MARKER, SoundConsoleStatus
from help_content import labels as help_labels
from help_center import show_help_center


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
from PyQt6.QtGui import QColor, QFont, QIcon, QLinearGradient, QPainter, QPen, QPolygon, QTextCursor
from PyQt6.QtWidgets import QApplication, QCheckBox, QDialog, QDialogButtonBox, QFileDialog, QFormLayout, QFrame, QGraphicsColorizeEffect, QGridLayout, QGroupBox, QHBoxLayout, QLabel, QLayout, QLineEdit, QMessageBox, QProgressBar, QPushButton, QSizePolicy, QSlider, QTextEdit, QVBoxLayout, QWidget, QWidgetItem
from datetime import datetime, timezone

from bootstrap import ONLINE_PATCHES, ensure_dependencies, get_setting, save_setting
from config_manager import load_config, save_config
from gui_scaling import InterfaceScale, show_scaling_settings
from oscam_source_integration import EMU_VERSIONS, configured_emu_version
from dialogs_splash import GithubConfigDialog, TaskWorker
from git_manager import find_git_executable, get_oscam_version, git_command, git_commit_id
from github_patch_upload import github_upload_patch_file
from github_repo_upload import github_upload_oscam_emu_folder, run_bash
from patch_format import load_github_config
from patch_operations import backup_old_patch, clean_patch_folder, create_patch, ensure_git_repository, patch_oscam_emu_git
from paths import ALT_PATCH_FILE, APP_VERSION, CONFIG_FILE, OLD_PATCH_DIR, OLD_PATCH_FILE, PATCH_FILE, PATCH_EMU_GIT_DIR, STREAMREPO, STREAM_REPO_CHOICES, TEMP_REPO, get_selected_stream_repo_name, get_selected_stream_repo_url, now
from system_check import SystemCheckWorker
from themes import DIFF_COLORS, current_color_name, current_diff_colors
from translations import LANG, TEXTS
from ui_components import FlowLayout, StreamToGui, layout_line, ui_debug, ui_debug_enabled
from workers import NcamBonecrewInstallWorker, OSCamUpdateWorker, S3InstallWorker, S4InstallWorker
from packaging.version import Version

from music_player_mixin import MusicPlayerMixin, native_track_path, music_autostart, saved_track_path
from gui_actions import PatchManagerActionsMixin, _gui_action_text
from gui_git import PatchManagerGitMixin
from gui_installation import PatchManagerInstallationMixin
from gui_layout import PatchManagerLayoutMixin
from gui_logs import PatchManagerLogsMixin, LiveLogContrast
from gui_patch import PatchManagerPatchMixin
from gui_settings import PatchManagerSettingsMixin
from gui_core import PatchManagerCoreMixin




_MAIN_GUI_TEXTS = {'de': {'initializing': 'Initialisiere Generator...',
        'commit_count_label': 'Anzahl Commits:',
        'color_label': 'Farbe:',
        'log_button_text': ' Log speichern',
        'copy_log_button': 'LOG KOPIEREN',
        'copy_log_tooltip': 'Gesamte sichtbare Konsolenausgabe in die Zwischenablage kopieren',
        'clear_console_button': 'KONSOLE LEEREN',
        'clear_console_tooltip': 'Nur die sichtbare Konsolenausgabe leeren; Logdateien bleiben unverändert',
        'analyze_build_logs_button': 'BUILD-LOG ANALYSIEREN',
        'analyze_build_logs_tooltip': 'Das neueste Build-Protokoll auf typische Fehler und Warnungen prüfen',
        'diagnostics_button': 'SYSTEM-DIAGNOSE',
        'diagnostics_tooltip': 'System, Tool-Verzeichnisse und vorhandene Build-Logs prüfen; startet keinen '
                               'Build',
        'oscam_uptodate': 'OSCam ist aktuell.',
        'modifier_button_text': 'Patch Autor',
        'patch_online_download': 'Patches aus Git laden',
        'final_label': '🛠️ Was bauen wir heute?'},
 'en': {'initializing': 'Initializing Generator...',
        'commit_count_label': 'Commit Count:',
        'color_label': 'Color:',
        'log_button_text': ' Save Log',
        'copy_log_button': 'COPY LOG',
        'copy_log_tooltip': 'Copy all visible console output to the clipboard',
        'clear_console_button': 'CLEAR CONSOLE',
        'clear_console_tooltip': 'Clear only the visible console output; log files remain unchanged',
        'analyze_build_logs_button': 'ANALYZE BUILD LOG',
        'analyze_build_logs_tooltip': 'Check the newest build log for common errors and warnings',
        'diagnostics_button': 'SYSTEM DIAGNOSTICS',
        'diagnostics_tooltip': 'Check system, tool directories and existing build logs; does not start a '
                               'build',
        'oscam_uptodate': 'OSCam is up to date.',
        'modifier_button_text': 'Patch Author',
        'patch_online_download': 'Load Patches from Git',
        'final_label': '🛠️ What are we building today?'},
 'it': {'initializing': 'Inizializzazione del generatore...',
        'commit_count_label': 'Numero di commit:',
        'color_label': 'Colore:',
        'log_button_text': ' Salva log',
        'copy_log_button': 'COPIA LOG',
        'copy_log_tooltip': 'Copia negli appunti tutto il contenuto visibile della console',
        'clear_console_button': 'SVUOTA CONSOLE',
        'clear_console_tooltip': 'Cancella solo il contenuto visibile della console; i file di log rimangono '
                                 'invariati',
        'analyze_build_logs_button': 'ANALIZZA LOG DI BUILD',
        'analyze_build_logs_tooltip': 'Controlla il log di build più recente per individuare errori e avvisi '
                                      'comuni',
        'diagnostics_button': 'DIAGNOSTICA DI SISTEMA',
        'diagnostics_tooltip': 'Controlla il sistema, le directory degli strumenti e i log di build '
                               'esistenti; non avvia alcuna compilazione',
        'oscam_uptodate': 'OSCam è aggiornato.',
        'modifier_button_text': 'Autore patch',
        'patch_online_download': 'Carica patch da Git',
        'final_label': '🛠️ Cosa compiliamo oggi?'},
 'gr': {'initializing': 'Αρχικοποίηση γεννήτριας...',
        'commit_count_label': 'Αριθμός commits:',
        'color_label': 'Χρώμα:',
        'log_button_text': ' Αποθήκευση καταγραφής',
        'copy_log_button': 'ΑΝΤΙΓΡΑΦΗ ΚΑΤΑΓΡΑΦΗΣ',
        'copy_log_tooltip': 'Αντιγραφή όλου του ορατού περιεχομένου της κονσόλας στο πρόχειρο',
        'clear_console_button': 'ΕΚΚΑΘΑΡΙΣΗ ΚΟΝΣΟΛΑΣ',
        'clear_console_tooltip': 'Εκκαθάριση μόνο του ορατού περιεχομένου της κονσόλας· τα αρχεία καταγραφής '
                                 'παραμένουν αμετάβλητα',
        'analyze_build_logs_button': 'ΑΝΑΛΥΣΗ ΚΑΤΑΓΡΑΦΗΣ BUILD',
        'analyze_build_logs_tooltip': 'Έλεγχος της νεότερης καταγραφής build για συνηθισμένα σφάλματα και '
                                      'προειδοποιήσεις',
        'diagnostics_button': 'ΔΙΑΓΝΩΣΤΙΚΟΣ ΕΛΕΓΧΟΣ',
        'diagnostics_tooltip': 'Έλεγχος συστήματος, καταλόγων εργαλείων και υπαρχουσών καταγραφών build· δεν '
                               'ξεκινά μεταγλώττιση',
        'oscam_uptodate': 'Το OSCam είναι ενημερωμένο.',
        'modifier_button_text': 'Δημιουργός patch',
        'patch_online_download': 'Φόρτωση patches από Git',
        'final_label': '🛠️ Τι θα μεταγλωττίσουμε σήμερα;'},
 'pl': {'initializing': 'Inicjalizacja generatora...',
        'commit_count_label': 'Liczba commitów:',
        'color_label': 'Kolor:',
        'log_button_text': ' Zapisz log',
        'copy_log_button': 'KOPIUJ LOG',
        'copy_log_tooltip': 'Kopiuj całą widoczną zawartość konsoli do schowka',
        'clear_console_button': 'WYCZYŚĆ KONSOLĘ',
        'clear_console_tooltip': 'Wyczyść tylko widoczną zawartość konsoli; pliki logów pozostają bez zmian',
        'analyze_build_logs_button': 'ANALIZUJ LOG KOMPILACJI',
        'analyze_build_logs_tooltip': 'Sprawdź najnowszy log kompilacji pod kątem typowych błędów i '
                                      'ostrzeżeń',
        'diagnostics_button': 'DIAGNOSTYKA SYSTEMU',
        'diagnostics_tooltip': 'Sprawdź system, katalogi narzędzi i istniejące logi kompilacji; nie '
                               'uruchamia kompilacji',
        'oscam_uptodate': 'OSCam jest aktualny.',
        'modifier_button_text': 'Autor patcha',
        'patch_online_download': 'Wczytaj patche z Git',
        'final_label': '🛠️ Co dziś kompilujemy?'},
 'tr': {'initializing': 'Oluşturucu başlatılıyor...',
        'commit_count_label': 'Commit sayısı:',
        'color_label': 'Renk:',
        'log_button_text': ' Günlüğü kaydet',
        'copy_log_button': 'GÜNLÜĞÜ KOPYALA',
        'copy_log_tooltip': 'Görünür konsol çıktısının tamamını panoya kopyala',
        'clear_console_button': 'KONSOLU TEMİZLE',
        'clear_console_tooltip': 'Yalnızca görünür konsol çıktısını temizle; günlük dosyaları değişmeden '
                                 'kalır',
        'analyze_build_logs_button': 'DERLEME GÜNLÜĞÜNÜ ANALİZ ET',
        'analyze_build_logs_tooltip': 'En yeni derleme günlüğünü yaygın hatalar ve uyarılar açısından '
                                      'kontrol et',
        'diagnostics_button': 'SİSTEM TANILAMA',
        'diagnostics_tooltip': 'Sistemi, araç dizinlerini ve mevcut derleme günlüklerini kontrol et; derleme '
                               'başlatmaz',
        'oscam_uptodate': 'OSCam güncel.',
        'modifier_button_text': 'Yama yazarı',
        'patch_online_download': 'Git üzerinden yamaları yükle',
        'final_label': '🛠️ Bugün ne derliyoruz?'}}


_MAIN_GUI_TEXTS['de'].update({'system_initializing': '🚀 Initialisiere System...   %p%', 's3_git_source_label': 'S3 Git-Quelle:', 'logo_load_error': 'Logo konnte nicht geladen werden'})
_MAIN_GUI_TEXTS['en'].update({'system_initializing': '🚀 Initializing system...   %p%', 's3_git_source_label': 'S3 Git source:', 'logo_load_error': 'Could not load logo'})
_MAIN_GUI_TEXTS['it'].update({'system_initializing': '🚀 Inizializzazione del sistema...   %p%', 's3_git_source_label': 'Sorgente Git S3:', 'logo_load_error': 'Impossibile caricare il logo'})
_MAIN_GUI_TEXTS['gr'].update({'system_initializing': '🚀 Αρχικοποίηση συστήματος...   %p%', 's3_git_source_label': 'Πηγή Git S3:', 'logo_load_error': 'Δεν ήταν δυνατή η φόρτωση του λογότυπου'})
_MAIN_GUI_TEXTS['pl'].update({'system_initializing': '🚀 Inicjalizacja systemu...   %p%', 's3_git_source_label': 'Źródło Git S3:', 'logo_load_error': 'Nie udało się wczytać logo'})
_MAIN_GUI_TEXTS['tr'].update({'system_initializing': '🚀 Sistem başlatılıyor...   %p%', 's3_git_source_label': 'S3 Git kaynağı:', 'logo_load_error': 'Logo yüklenemedi'})

def _main_gui_text(language, text_key):
    language = str(language or "de").strip().lower()[:2]
    if language == "el":
        language = "gr"
    if language not in _MAIN_GUI_TEXTS:
        language = "en"
    return _MAIN_GUI_TEXTS[language][text_key]


class RevisionStatus(QLabel):
    """Render the existing status independently of the settings row's size hints."""
    def __init__(self, owner):
        super().__init__("")
        self.owner = owner
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Ignored)
        self.pulse = QTimer(self)
        self.pulse.setInterval(600)
        self.pulse.timeout.connect(self._pulse)
        self.dim = False

    def _pulse(self):
        self.dim = not self.dim
        self.update()

    def setText(self, text):
        super().setText(text)
        from oscam_revision import lag_notice
        notice = lag_notice(getattr(self.owner, "_oscam_revision_result", None), self.owner.LANG)
        if notice and notice in text:
            self.notice = notice
            if not self.pulse.isActive():
                self.pulse.start()
        else:
            self.notice = ""
            self.pulse.stop()
            self.dim = False

    def paintEvent(self, event):
        from oscam_revision import matched_online_sources
        w = self.owner
        notice = getattr(self, "notice", "")
        if notice:
            lines = notice.replace(". ", ".\n", 1)
            color = "#ff8900" if self.dim else "#ffb347"
        elif "#00FF00" in self.text() and matched_online_sources(getattr(w, "_oscam_revision_result", None)):
            from PyQt6.QtGui import QTextDocument
            doc = QTextDocument()
            doc.setHtml(self.text())
            lines = doc.toPlainText()
            frames = getattr(w, "_blink_frames", None)
            if frames and self.text() == frames[2]:
                return
            color = "#00ff00"
        else:
            return super().paintEvent(event)
        painter = QPainter(self)
        painter.setPen(QColor(color))
        font = self.font()
        font.setBold(True)
        rect = self.contentsRect().adjusted(2, 1, -2, -1)
        limit = round(26 * getattr(getattr(w, "interface_scale", None), "percent", 100) / 100)
        for size in range(limit, 0, -1):
            font.setPixelSize(size)
            painter.setFont(font)
            metrics = painter.fontMetrics()
            if (max(metrics.horizontalAdvance(line) for line in lines.splitlines()) <= rect.width()
                    and metrics.lineSpacing() * len(lines.splitlines()) <= rect.height()):
                break
        painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, lines)
        painter.end()


class BuildBanner(QLabel):
    """Keep the original blink phases. Recheck only while waiting for the mirror."""
    def __init__(self, owner, bar):
        super().__init__(bar)
        self.owner = owner
        self.waiting = False
        self.retry = QTimer(self)
        self.retry.setSingleShot(True)
        self.retry.setInterval(60000)
        self.retry.timeout.connect(self.recheck)
        self.restore = QTimer(self)
        self.restore.setSingleShot(True)
        self.restore.timeout.connect(self.resume)

    def recheck(self):
        w = self.owner
        if closing(w) or not self.waiting or getattr(w, "_oscam_revision_worker", None) is not None:
            return
        if self.parentWidget()._activity.busy or getattr(w, "_checking_active", False):
            self.retry.start()
            return
        w.start_oscam_update_check()

    def revision_changed(self, result):
        from oscam_revision import lag_notice, matched_online_sources
        from mirror_status_preview import NETWORK_STATES
        w = self.owner
        previous = self.waiting
        self.waiting = bool(lag_notice(result, w.LANG)) or (previous and result.state in NETWORK_STATES)
        if self.waiting:
            self.retry.start()
        else:
            self.retry.stop()
        if not (previous or self.waiting):
            return
        if getattr(w, "_revision_blink_timer", None) is not None:
            w._stop_revision_blink()
        if previous and matched_online_sources(result):
            w._startup_animation_done = False
        if not self.isHidden() or getattr(w, "_banner_suppressed", False):
            w._show_final_label_after_system_check(quiet=True)

    def showEvent(self, event):
        super().showEvent(event)
        self.restore.stop()

    def resume(self):
        w, bar = self.owner, self.parentWidget()
        if (closing(w) or not w.isVisible() or getattr(w, "_system_check_had_error", False)
                or not getattr(w, "_system_check_display_finished", False)
                or getattr(bar, "_error_caption", None) or not self.isHidden()):
            return
        if (bar._activity.busy or getattr(w, "_checking_active", False)
                or getattr(w, "_block_language_change", False)
                or QApplication.activeModalWidget() or 0 < bar.value() < bar.maximum()
                or any(t.isRunning() for t in w.findChildren(QThread))):
            self.restore.start(750)
            return
        w._show_final_label_after_system_check(quiet=True)
        w._maybe_start_revision_blink()

    def paintEvent(self, event):
        w = self.owner
        frames = getattr(w, "_blink_frames", None)
        hidden = frames and self.styleSheet() == frames[-2]
        text = self.text()
        color = "cyan" if getattr(w, "_build_banner_active", False) else "#F70606"
        if getattr(self, "lag_text", ""):
            color = "#ffaa00"
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor("black"))
        painter.setPen(QColor("#F70606"))
        painter.drawRoundedRect(self.rect().adjusted(1,1,-1,-1), 5, 5)
        painter.setPen(QColor(color))
        font = self.font()
        size = min(max(1, self.height()-6), round(20*getattr(getattr(w,"interface_scale",None),"percent",100)/100))
        while size > 1:
            font.setPixelSize(size)
            painter.setFont(font)
            if painter.fontMetrics().horizontalAdvance(text) <= self.width()-10 and painter.fontMetrics().height() <= self.height()-4:
                break
            size -= 1
        if not hidden:
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, text)
        painter.end()


class RainbowProgressBar(QProgressBar):
    RAINBOW = (
        "qlineargradient(x1:0, y1:0, x2:1, y2:0, "
        "stop:0 #FF0000, stop:0.2 #FF7F00, stop:0.4 #FFFF00, "
        "stop:0.6 #00FF00, stop:0.8 #0000FF, stop:1 #8B00FF)"
    )
    CHUNK = re.compile(r"(QProgressBar::chunk\s*\{)([^}]*)(\})")
    FILL = re.compile(r"(\bbackground(?:-color)?\s*:\s*)([^;]+)")
    COLOR = re.compile(r"#[0-9a-fA-F]{3,8}\b")

    _error_caption = None

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from progress_display import ActivityDisplay
        self._activity = ActivityDisplay()
        self._activity_phase = 0
        self._activity_timer = QTimer(self)
        self._activity_timer.setInterval(60)
        self._activity_timer.timeout.connect(self._advance_activity)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        banner = getattr(self, "_banner", None)
        if banner is not None:
            banner.setGeometry(self.rect())

    def _advance_activity(self):
        self._activity_phase = (self._activity_phase + 1) % 40
        self.update()

    def _clear_activity(self):
        state = getattr(self, "_activity", None)
        if state is not None:
            state.clear()
            self._activity_timer.stop()

    def begin_activity(self, caption):
        self._error_caption = None
        if hasattr(self, "console"):
            self.console.owner.append_info(caption, "status")
        ticket = self._activity.begin(caption)
        self._activity_phase = 0
        self.setTextVisible(True)
        self.setStyleSheet(
            "QProgressBar { background: #111; color: white; font-weight: bold; "
            "border: 1px solid #444; border-radius: 6px; text-align: center; }"
        )
        self.show()
        self._activity_timer.start()
        self.repaint()
        return ticket

    def finish_activity(self, ticket, owner):
        # A returned callback may have started a worker. Never report success
        # or invent a percentage. Existing progress signals take precedence.
        if not self._activity.active_for(ticket):
            return
        if closing(owner):
            self._clear_activity()
            return
        threads = list(owner.findChildren(QThread))
        threads.extend(obj for obj in vars(owner).values() if isinstance(obj, QThread))
        for thread in threads:
            try:
                if thread.isRunning():
                    QTimer.singleShot(250, lambda: self.finish_activity(ticket, owner))
                    return
            except RuntimeError:
                # The worker may have been deleted after delivering its result.
                continue
        lang = str(getattr(owner, "LANG", "en")).lower()[:2]
        caption = {
            "de": "Status siehe Protokoll",
            "en": "See log for task status",
            "it": "Stato nel registro",
            "pl": "Status w dzienniku",
            "tr": "Durum için günlüğe bakın",
            "gr": "Κατάσταση στο αρχείο καταγραφής",
            "el": "Κατάσταση στο αρχείο καταγραφής",
        }.get(lang, "See log for task status")
        if self._activity.settle(ticket, caption):
            if hasattr(getattr(owner, "final_label", None), "restore"):
                owner.final_label.restore.start(1800)
            self._activity_timer.stop()
            self.update()

    def setValue(self, value):
        self._clear_activity()
        banner = getattr(self, "_banner", None)
        if hasattr(banner, "restore"):
            if 0 < value < self.maximum():
                banner.hide()
            elif value in (0, self.maximum()):
                banner.restore.start(1800)
        super().setValue(value)
        if hasattr(self, "console"):
            self.console.queue_progress(self)

    def setFormat(self, text):
        self._clear_activity()
        self._error_caption = None
        super().setFormat(text)
        if hasattr(self, "console"):
            self.console.queue_progress(self)
        self.update()

    def set_error_caption(self, text):
        self.setFormat(text)
        self._error_caption = text
        self.update()

    def paintEvent(self, event):
        activity = getattr(self, "_activity", None)
        if activity is not None and activity.caption and self.isTextVisible():
            painter = QPainter(self)
            try:
                painter.setRenderHint(QPainter.RenderHint.Antialiasing)
                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(QColor("#171B23"))
                painter.drawRoundedRect(self.rect(), 6, 6)
                if activity.busy:
                    # Moving accent, not a determinate progress value.
                    width = max(1, self.width() // 4)
                    x = int((self.width() + width) * self._activity_phase / 39) - width
                    gradient = QLinearGradient(float(x), 0.0, float(x + width), 0.0)
                    for stop, color in ((0, "#FF453A"), (.25, "#FF9F0A"),
                                        (.5, "#FFD60A"), (.75, "#32D74B"), (1, "#64D2FF")):
                        gradient.setColorAt(stop, QColor(color))
                    painter.setBrush(gradient)
                    painter.drawRect(x, max(0, self.height()-5), width, 5)
                painter.setPen(QColor("#FFFFFF"))
                area = self.rect().adjusted(8, 0, -8, -5 if activity.busy else 0)
                caption = self.fontMetrics().elidedText(
                    activity.caption, Qt.TextElideMode.ElideRight, max(0, area.width()))
                painter.drawText(area, Qt.AlignmentFlag.AlignCenter, caption)
            finally:
                painter.end()
            return
        if not self._error_caption or not self.isTextVisible():
            return super().paintEvent(event)
        # Native styles choose different text brushes on the filled and empty parts.
        # Keep a contrasting error surface even at 0% and across theme changes.
        painter = QPainter(self)
        try:
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor("#80162B"))
            painter.drawRoundedRect(self.rect(), 7, 7)
            painter.setPen(QColor("#FFFFFF"))
            area = self.rect().adjusted(8, 0, -8, 0)
            caption = self.fontMetrics().elidedText(
                self._error_caption, Qt.TextElideMode.ElideRight, max(0, area.width()))
            painter.drawText(area, Qt.AlignmentFlag.AlignCenter, caption)
        finally:
            painter.end()

    @classmethod
    def _red_fill(cls, value):
        colors = [QColor(code) for code in cls.COLOR.findall(value)]
        return bool(colors) and all(
            color.isValid() and color.red() >= 128
            and max(color.green(), color.blue()) <= color.red() / 3
            for color in colors
        )

    def setStyleSheet(self, style):
        def replace_chunk(match):
            def replace_fill(fill):
                value = fill[2].strip()
                if value.lower() == "transparent" or self._red_fill(value):
                    return fill[0]
                return fill[1] + self.RAINBOW

            fill, count = self.FILL.subn(replace_fill, match[2])
            if not count:
                fill += f" background: {self.RAINBOW};"
            return match[1] + fill + match[3]

        style, count = self.CHUNK.subn(replace_chunk, style)
        if not count:
            error_text = re.search(r"(?<![-\w])color\s*:\s*([^;}]+)", style)
            fill = "#B00020" if error_text and (
                error_text[1].strip().lower() == "red" or self._red_fill(error_text[1])
            ) else self.RAINBOW
            style += f"\nQProgressBar::chunk {{ background: {fill}; }}"
        super().setStyleSheet(style)


from gui_screen_fit import ControlScrollArea, ScreenWindow, usable_size


class PatchManagerGUI(
    PatchManagerActionsMixin,
    PatchManagerGitMixin,
    PatchManagerInstallationMixin,
    PatchManagerLayoutMixin,
    PatchManagerLogsMixin,
    PatchManagerPatchMixin,
    PatchManagerSettingsMixin,
    PatchManagerCoreMixin,
    MusicPlayerMixin,
    ScreenWindow,
):
    def update_emu_version_button(self):
        from gui_helpers import PATCH_CHOICES, patch_description
        variant = self.current_config.get("patch_variant")
        settings = self.current_config.get("webif_styles")
        settings = settings.get("settings") if isinstance(settings, dict) else None
        label = patch_description(self.TEXT, variant, settings if isinstance(settings, dict) else {})
        self.btn_emu_version.setText(label.split(" · ")[0])
        tip = [label]
        if variant in PATCH_CHOICES:
            tip.append(self.TEXT["choice_" + variant.removeprefix("speedy-")])
        tip.extend((self.TEXT["choice_difference"], self.TEXT["choice_design_tip"]))
        self.btn_emu_version.setToolTip("\n".join(tip))
        refresh = getattr(self, "_refresh_patch_dialog", None)
        if refresh:
            refresh()

    def show_emu_version_settings(self):
        from gui_helpers import patch_selection
        return patch_selection(self, CONFIG_FILE)

    def __init__(self):
        # 1. IMPORTS & INITIALER SCHUTZ
        from PyQt6.QtGui import QFont, QFontMetrics
        from PyQt6.QtGui import QColor, QFont, QTextCursor, QIcon
        from PyQt6.QtCore import Qt, QTimer, QDateTime, QSize, QUrl
        from PyQt6.QtWidgets import QLabel, QTextEdit, QVBoxLayout, QComboBox
        import subprocess, platform, shutil, os, re, sys

        # Build-Log-Verzeichnis bereits beim Programmstart anlegen. So ist
        # sichtbar, ob genau diese gui.py ausgeführt wird, auch wenn später
        # kein S3/S4/NCam-Terminal gestartet werden kann.
        from paths import APP_PATHS
        APP_PATHS.ensure_user_dirs()
        try:
            self.build_log_dir = str(APP_PATHS.output_dir / "builds")
            os.makedirs(self.build_log_dir, exist_ok=True)
        except OSError as log_setup_error:
            self.build_log_dir = None
            print(f"[BUILD-LOG] Verzeichnis konnte nicht angelegt werden: {log_setup_error}")

        # Neue Build-Logs dieser Sitzung auf erfolgreiche Abschlüsse prüfen.
        self._achievement_seen_build_logs = set()
        try:
            if self.build_log_dir and os.path.isdir(self.build_log_dir):
                self._achievement_seen_build_logs = {
                    os.path.abspath(os.path.join(self.build_log_dir, name))
                    for name in os.listdir(self.build_log_dir)
                    if name.lower().endswith(".log")
                }
        except OSError as exc:
            print(f"[ACHIEVEMENT] Log-Baseline fehlgeschlagen: {exc}")

        self._achievement_log_timer = QTimer()
        self._achievement_log_timer.setInterval(1500)
        self._achievement_log_timer.timeout.connect(
            self._check_build_achievement_logs
        )
        self._achievement_log_timer.start()

        self.is_loading = True  # Schutz vor Timer während Setup

        # 2. ATTR-BOOTSTRAP
        self.btn_matrix = None
        self.slider_speed = None
        self.color_box = None
        self.status_leds = []  # System-Status LEDs
        self.user_leds = []  # User-Blink-LEDs
        self.all_buttons = []
        self.option_buttons = {}
        self.buttons = {}

        # Keine feste Revision beim Programmstart.
        # Create Patch verwendet dadurch automatisch den aktuellen
        # Streamboard-HEAD und den aktuellen Stand des gewählten
        # OSCam-Emu-Repositories, solange der Benutzer nichts auswählt.
        self.selected_streamboard_commit = None
        self.selected_emu_commit = None
        self.selected_emu_commit_repo_url = ""
        # Nur Anzeige des zuletzt tatsächlich gebauten Patches.
        # Diese Werte sind KEINE feste Auswahl und werden bei Create Patch
        # nicht als Basis erzwungen.
        self.display_streamboard_commit = None
        self.display_emu_commit = None
        globals()["SELECTED_STREAMBOARD_COMMIT"] = ""
        globals()["SELECTED_EMU_COMMIT"] = ""
        globals()["SELECTED_EMU_COMMIT_REPO_URL"] = ""

        self._blink_state = True

        super().__init__()
        self.current_config = self.load_config_from_file()
        self.s3_repository_options = {
            "S3 Simplebuild (Original)": "https://github.com/gorgone/s3_releases.git",
            "S3 Simplebuild speeddy005": "https://github.com/speedy005/speedy005-S3-Simplebuild.git",
        }

        self.selected_s3_repository = "S3 Simplebuild (Original)"
        self.s3_repo_combo = None
        self.s3_install_worker = None
        self.sound_manager = SystemSoundManager(self, volume=0.45)
        global _ACTIVE_SOUND_MANAGER
        _ACTIVE_SOUND_MANAGER = self.sound_manager
        set_active_sound_manager(self.sound_manager)
        app = QApplication.instance()
        if app is not None:
            app.aboutToQuit.connect(self.sound_manager.shutdown)
        from sound_routing import startup_audio_enabled
        self._startup_audio = startup_audio_enabled(self.current_config)
        if self._startup_audio:
            self.sound_manager.play_login()
        # Globalen Klicksound-Filter registrieren
        self.button_click_sound_filter = ButtonClickSoundFilter(
            self.sound_manager,
            self
        )

        QApplication.instance().installEventFilter(
            self.button_click_sound_filter
        )
        # --- TIMER-SEKTION ---
        # 3. INFOSCREEN & REDIRECTOR FIX
        self.current_rev = getattr(
            self, "current_rev", "?"
        )  # Falls nicht schon gesetzt
        from live_console import LiveConsole
        self.info_text = LiveConsole(self)
        self.info_text.setReadOnly(True)
        self._sound_console_status = SoundConsoleStatus(self.info_text)
        self.sound_manager.console_status_callback = self._sound_console_status.receive
        try:
            self.stdout_redir = StreamToGui()
            self.stdout_redir.callback = lambda msg: self.append_info(
                self.info_text, msg, "stdout"
            )
            sys.stdout = self.stdout_redir
            self.stderr_redir = StreamToGui(fallback=sys.__stderr__)
            self.stderr_redir.callback = lambda msg: self.append_info(
                self.info_text, msg, "stderr"
            )
            sys.stderr = self.stderr_redir
        except Exception:
            pass

        
        # S3-Repository-Auswahl und Worker initialisieren
        self.s3_repository_options = {
            "S3 Simplebuild (Original)": "https://github.com/gorgone/s3_releases.git",
            "S3 Simplebuild speeddy005": "https://github.com/speedy005/speedy005-S3-Simplebuild.git",
        }

        self.selected_s3_repository = self.current_config.get(
            "s3_repository_name",
            "S3 Simplebuild (Original)"
        )

        
        self.current_config = self.load_config_from_file()

        self.s3_repository_options = {
            "S3 Simplebuild (Original)": "https://github.com/gorgone/s3_releases.git",
            "S3 Simplebuild speeddy005": "https://github.com/speedy005/speedy005-S3-Simplebuild.git",
        }

        self.selected_s3_repository = self.current_config.get(
            "s3_repository_name",
            "S3 Simplebuild (Original)"
        )

        if self.selected_s3_repository not in self.s3_repository_options:
            self.selected_s3_repository = "S3 Simplebuild (Original)"

        self.s3_install_worker = None

        # Die ComboBox hier erstellen und NICHT wieder auf None setzen.
        self.s3_repo_combo = QComboBox()

        for name, url in self.s3_repository_options.items():
            self.s3_repo_combo.addItem(name, url)

        index = self.s3_repo_combo.findText(self.selected_s3_repository)
        if index >= 0:
            self.s3_repo_combo.setCurrentIndex(index)

        self.s3_repo_combo.currentTextChanged.connect(
            self.on_s3_repository_changed
        )


        # ComboBox erst nach der Initialisierung erstellen
        self.s3_repo_combo = QComboBox()

        for name, url in self.s3_repository_options.items():
            self.s3_repo_combo.addItem(name, url)

        index = self.s3_repo_combo.findText(
            self.selected_s3_repository
        )

        if index >= 0:
            self.s3_repo_combo.setCurrentIndex(index)

        self.s3_repo_combo.currentTextChanged.connect(
            self.on_s3_repository_changed
        )

        if self.selected_s3_repository not in self.s3_repository_options:
            self.selected_s3_repository = "S3 Simplebuild (Original)"

        self.s3_repo_combo = None
        self.s3_install_worker = None

        ## --- Pfad für Standard S3 ---
        from platform_services import default_build_paths
        defaults = default_build_paths()
        stored_s3 = self.current_config.get("s3_custom_path", defaults["s3_custom_path"])
        self.S3_PATH = os.path.normpath(stored_s3)

        # --- Pfad für NCam Bonecrew (EIGENE VARIABLE!) ---
        stored_ncam = self.current_config.get(
            "ncam_custom_path", defaults["ncam_custom_path"]
        )
        self.NCAM_PATH = os.path.normpath(stored_ncam)

        from config_manager import initialize_language
        initialize_language(self.current_config)
        stored_lang = str(self.current_config.get("language", "de")).lower()
        self.LANG = stored_lang if stored_lang in ("de", "en", "it", "pl", "tr", "gr", "es", "pt") else "de"

        # TEXT muss VOR init_ui() verfügbar sein.
        # init_ui() erzeugt bereits Buttons/Labels und verwendet dafür
        # self.TEXT.get(...). update_language() wird erst nach init_ui()
        # aufgerufen und kann daher nicht die Erstinitialisierung übernehmen.
        self.TEXT = TEXTS.get(
            self.LANG,
            TEXTS.get("en", {})
        )

        self.patch_modifier = self.current_config.get("patch_modifier", "")
        self.base_dir = str(APP_PATHS.install_dir)
        self.PLUGIN_DIR = self.base_dir  # immutable application resources
        self.app_paths = APP_PATHS
        from application_services import ApplicationServices
        self.services = ApplicationServices(self.app_paths)

        from paths import configured_paths
        effective = configured_paths(self.current_config, self.app_paths)
        self.WORK_DIR = effective["work_dir"]
        self.TEMP_REPO = os.path.join(self.WORK_DIR, "streamboard-git")
        self.PATCH_EMU_GIT_DIR = os.path.join(self.WORK_DIR, "oscam-emu-git")
        self.OLD_PATCH_DIR = effective["s3_patch_path"]
        self.OLD_PATCH_FILE = os.path.join(self.OLD_PATCH_DIR, "oscam-emu.patch")
        self.ALT_PATCH_FILE = os.path.join(self.OLD_PATCH_DIR, "oscam-emu.patch.alt")
        # --- Direkt nach ALT_PATCH_FILE einfügen ---
        target_dirs = [self.TEMP_REPO, self.PATCH_EMU_GIT_DIR]

        for d in target_dirs:
            if d and not os.path.exists(d):
                try:
                    os.makedirs(d, exist_ok=True)
                except:
                    pass

        # Basis-Variablen
        self.active_button_key = ""
        self.main_grid_layout = None
        self.latest_version = APP_VERSION
        self.BUTTON_RADIUS = 5

        # 5. HAUPT-UI AUFBAUEN
        self.live_indicator = QLabel()
        # Initialer Text
        self.live_indicator.setText(
            "<span style='color:#ff0000;'>●</span> <span style='color:#ffffff;'>"
            + self.TEXT.get("live_system_monitor", "LIVE | System Monitor")
            + "</span>"
        )
        self.live_indicator.setStyleSheet(
            """
            font-weight: bold; 
            font-family: 'Courier New', monospace;
            font-size: 22px;
            background: transparent;
        """
        )

        self.init_ui()
        from oscam_git_sync import SyncController
        self.oscam_git_sync = SyncController(self, self.option_buttons["oscam_git_sync"][0])
        self._fit_all_button_texts()
        # 6. TIMER VORBEREITEN (Nur für User-LEDs, nicht starten)
        self.blink_timer = QTimer(self)
        self.blink_timer.timeout.connect(self.animate_status_bar)

        # 7. THEME & FARBEN
        saved_color = self.current_config.get("color", "Classics")
        if hasattr(self, "color_box") and self.color_box:
            self.color_box.blockSignals(True)
            index = self.color_box.findText(saved_color)
            if index != -1:
                self.color_box.setCurrentIndex(index)
            self.color_box.blockSignals(False)
            self.color_box.currentIndexChanged.connect(self.change_colors)
        self.color_box.setToolTip(
            self.TEXT.get(
                "color_theme_tooltip",
                "Choose the interface color theme"
            )
        )
        self.color_box.setToolTipDuration(10000)

        self.update_language()
        #self.change_colors()

        # Theme-Status ohne Blinken anwenden
        target_theme = self.current_config.get("theme_mode", "standard")
        if hasattr(self, "toggle_matrix"):
            self.toggle_matrix(force_state=target_theme)

        # Status erst nach dem Theme anwenden. Beim Start keine Einstellung schreiben.
        self._apply_status_blink()
        if hasattr(self, "update_plugin_button_state"):
            self.update_plugin_button_state()

        # 1. Willkommens-Info (500ms)
        # QTimer.singleShot(500, self.show_welcome_info)

        self._shutdown = Shutdown(self)
        self.init_button_signals()

        self.interface_scale = InterfaceScale(
            self, self.main_content, self.current_config.get("ui_scale_percent")
        )
        self.is_loading = False  # Initialisierung abgeschlossen

        # Finalize text and button styles once, before scaling and status checks.
        self.update_ui_texts()
        self.interface_scale.refresh()

        # Both independent read-only checks start on the first event-loop turn,
        # after all widget, signal and shutdown initialization is complete.
        QTimer.singleShot(0, self._start_initial_status_checks)

    def _start_initial_status_checks(self):
        if closing(self):
            return
        # Set the system-check/progress guards before any queued result arrives.
        self.run_full_system_check(clear_log=False)
        if not closing(self) and getattr(self, "_oscam_revision_worker", None) is None:
            self.start_oscam_update_check()

    # =====================================================================
    # ANIMATIONS-LOGIK (Verhindert AttributeError)
    # =====================================================================

    from PyQt6.QtMultimedia import QMediaPlayer, QAudioOutput
    from PyQt6.QtCore import QUrl

    def change_language(self, index=None):
        """Wechselt die Sprache, aktualisiert die UI und führt die Abschlussanimation aus."""
        import re

        from PyQt6.QtCore import QTimer, QRect, Qt
        from PyQt6.QtGui import QFont, QColor, QPixmap
        from PyQt6.QtWidgets import QApplication, QGroupBox, QLabel

        # Schutz vor mehrfacher Ausführung
        if not getattr(self, "language_box", None):
            return
        if getattr(self, "_block_language_change", False):
            return
        self._block_language_change = True
        self._stop_revision_blink()

        pbar = getattr(self, "progress_bar", None)
        finished = {"value": False}

        def log_error(stage, exc):
            print(f"[change_language] {stage}: {exc}")

        # A progress repaint can arrive before Qt has laid out the new captions.
        # Keep the last complete patch panel visible through the language overlay.
        panel = getattr(self, "grid_container", None)
        resume_panel = panel is not None and panel.updatesEnabled()
        if resume_panel:
            panel.setUpdatesEnabled(False)

        def release_lock():
            self._block_language_change = False
            if resume_panel:
                panel.layout().activate()
                panel.setUpdatesEnabled(True)

        def update_pbar(value, text):
            if pbar is not None:
                pbar.setValue(value)
                pbar.setFormat(f"{text} %p%")

        def strip_icons(text):
            return re.sub(r"^[^\w\s]+", "", str(text)).strip()

        def blink_widget(widget, times=6, interval=300):
            if widget is None:
                return
            widget.show()
            widget.raise_()
            state = {"count": 0}

            def toggle():
                widget.setVisible(not widget.isVisible())
                state["count"] += 1
                if state["count"] < times * 2:
                    QTimer.singleShot(interval, toggle)
                else:
                    widget.setVisible(True)

            toggle()

        def after_animation():
            """Aktualisiert die verbleibenden Labels und startet den Abschluss."""
            try:
                lang_dict = getattr(self, "TEXT", {}) or {}
                is_de = False

                if hasattr(self, "commit_label"):
                    if getattr(self, "s3_repo_label", None) is not None:
                        self.s3_repo_label.setText(
                            _main_gui_text(getattr(self, "LANG", "de"), "s3_git_source_label")
                        )
                    self.commit_label.setText(
                        lang_dict.get(
                            "commit_count_label",
                            _main_gui_text(getattr(self, "LANG", "de"), "commit_count_label"),
                        )
                    )

                if hasattr(self, "color_label"):
                    self.color_label.setText(
                        lang_dict.get("color_label", _main_gui_text(getattr(self, "LANG", "de"), "color_label"))
                    )

                if hasattr(self, "log_button"):
                    self.log_button.setText(
                        lang_dict.get(
                            "log_button_text",
                            _main_gui_text(getattr(self, "LANG", "de"), "log_button_text"),
                        )
                    )

                if hasattr(self, "music_button"):
                    self.music_button.setText(
                        lang_dict.get(
                            "music_off" if self.music_button.isChecked() else "music_on",
                            "🎵 Music off" if self.music_button.isChecked() else "🎵 Music on",
                        )
                    )
                    self.music_button.setToolTip(
                        lang_dict.get(
                            "music_toggle_tooltip",
                            "Toggle background music from the sounds folder.",
                        )
                    )

                if hasattr(self, "oscam_source_button"):
                    self.oscam_source_button.setText(
                        lang_dict.get("oscam_source_button", "OSCam Git URL")
                    )
                    self.oscam_source_button.setToolTip(
                        lang_dict.get(
                            "oscam_source_tooltip",
                            "Choose source for Create Patch and OSCam-Emu-Git Patch",
                        )
                    )

                if hasattr(self, "music_title_combo"):
                    self._refresh_background_music_titles(reload_files=False)
                if hasattr(self, "music_player_button"):
                    self.music_player_button.setText(
                        lang_dict.get("music_player_button", "🎚 Open Player")
                    )
                    self.music_player_button.setToolTip(
                        lang_dict.get(
                            "music_player_tooltip",
                            "Open the separate Cyber Music Player",
                        )
                    )

                # Auch ein bereits geöffnetes Player-Fenster live umschalten.
                player_window = getattr(self, "_music_player_window", None)
                if player_window is not None:
                    try:
                        player_window.set_language()
                        player_window.refresh_tracks()
                    except Exception as player_exc:
                        log_error("Externer Musikplayer konnte nicht aktualisiert werden", player_exc)

                # Live-Konsole: neue Werkzeugbuttons der gewählten Sprache anpassen.
                if hasattr(self, "copy_log_button"):
                    self.copy_log_button.setText(
                        lang_dict.get("copy_log_button", _main_gui_text(getattr(self, "LANG", "de"), "copy_log_button"))
                    )
                    self.copy_log_button.setToolTip(
                        lang_dict.get(
                            "copy_log_tooltip",
                            _main_gui_text(getattr(self, "LANG", "de"), "copy_log_tooltip"),
                        )
                    )
                if hasattr(self, "clear_console_button"):
                    self.clear_console_button.setText(
                        lang_dict.get("clear_console_button", _main_gui_text(getattr(self, "LANG", "de"), "clear_console_button"))
                    )
                    self.clear_console_button.setToolTip(
                        lang_dict.get(
                            "clear_console_tooltip",
                            _main_gui_text(getattr(self, "LANG", "de"), "clear_console_tooltip"),
                        )
                    )
                if hasattr(self, "cyber_center_button"):
                    self.cyber_center_button.setText(
                        lang_dict.get("cyber_center_button", "OSCAM CONTROL CENTER")
                    )
                    self.cyber_center_button.setToolTip(
                        lang_dict.get(
                            "cyber_center_tooltip",
                            "Central hub for all OSCam Control Center features",
                        )
                    )
                if hasattr(self, "patch_diff_button"):
                    self.patch_diff_button.setText(
                        self.TEXT.get("patch_diff_button", "COMPARE PATCHES")
                    )
                    self.patch_diff_button.setToolTip(
                        lang_dict.get(
                            "patch_diff_tooltip",
                            "Compare two patch files or Git commits",
                        )
                    )
                if hasattr(self, "achievement_button"):
                    self.achievement_button.setText(
                        self.TEXT.get("achievement_button", "🏆 ACHIEVEMENTS")
                    )
                    self.achievement_button.setToolTip(
                        lang_dict.get(
                            "achievement_tooltip",
                            "View your OSCam achievements and progress",
                        )
                    )
                if hasattr(self, "help_button"):
                    caption, _, tooltip, *_ = help_labels(self.LANG)
                    self.help_button.setText(caption)
                    self.help_button.setToolTip(tooltip)
                if hasattr(self, "weather_button"):
                    self.weather_button.setText(
                        lang_dict.get("weather_button", "🌤 Show weather")
                    )
                    self.weather_button.setToolTip(
                        lang_dict.get("weather_tooltip", "Show current weather and 5-day forecast")
                    )

                # BUILD-LOG-Analyse und Systemdiagnose ebenfalls live umschalten.
                if hasattr(self, "analyze_build_logs_button"):
                    self.analyze_build_logs_button.setText(
                        lang_dict.get("analyze_build_logs_button", _main_gui_text(getattr(self, "LANG", "de"), "analyze_build_logs_button"))
                    )
                    self.analyze_build_logs_button.setToolTip(
                        lang_dict.get("analyze_build_logs_tooltip", _main_gui_text(getattr(self, "LANG", "de"), "analyze_build_logs_tooltip"))
                    )
                if hasattr(self, "diagnostics_button"):
                    self.diagnostics_button.setText(
                        lang_dict.get("diagnostics_button", _main_gui_text(getattr(self, "LANG", "de"), "diagnostics_button"))
                    )
                    self.diagnostics_button.setToolTip(
                        lang_dict.get("diagnostics_tooltip", _main_gui_text(getattr(self, "LANG", "de"), "diagnostics_tooltip"))
                    )

                if hasattr(self, "header_label"):
                    self.header_label.setText(
                        strip_icons(lang_dict.get("settings_title", "Settings"))
                    )

                # Abschlussanimation erst nach dem Systemcheck.
                self._language_revision_blink_pending = True

                if hasattr(self, "btn_modifier"):
                    self.btn_modifier.setText(
                        f"👤 {strip_icons(lang_dict.get('modifier_button_text', _main_gui_text(getattr(self, 'LANG', 'de'), 'modifier_button_text')))}"
                    )

                if hasattr(self, "btn_patch_online"):
                    self.btn_patch_online.setText(
                        f"🌐 {strip_icons(lang_dict.get('patch_online_download', _main_gui_text(getattr(self, 'LANG', 'de'), 'patch_online_download')))}"
                    )

                # Theme und Tooltips nach den Textänderungen erneut anwenden
                try:
                    if hasattr(self, "apply_global_button_style"):
                        self.apply_global_button_style()
                    if hasattr(self, "_refresh_layout_action_tooltips"):
                        self._refresh_layout_action_tooltips()
                except Exception as exc:
                    log_error("Button-Theme/Tooltips konnten nicht aktualisiert werden", exc)

                # Button-Texte nach der Layout-Neuberechnung anpassen
                try:
                    if hasattr(self, "_fit_all_button_texts"):
                        layout = self.layout()
                        if layout is not None:
                            layout.activate()
                        self._schedule_button_fit()
                except Exception as exc:
                    log_error("Button-Text-Anpassung fehlgeschlagen", exc)

                # Finales Label vorbereiten und zunächst verstecken
                if hasattr(self, "final_label") and self.final_label:
                    self.final_label.setText(
                        lang_dict.get(
                            "final_label",
                            _main_gui_text(getattr(self, "LANG", "de"), "final_label"),
                        )
                    )
                    self.final_label.hide()

                

                def final_blink():
                    try:
                        # Abschlusstext unmittelbar vor der Animation anhand
                        # der aktuell gewählten Sprache aktualisieren.
                        current_lang = str(getattr(self, "LANG", "de")).lower()[:2]
                        current_dict = TEXTS.get(current_lang, TEXTS.get("en", {}))
                        current_text = current_dict.get(
                            "final_label", "🛠️ What are we building today?"
                        )
                        final_label = self.final_label

                        # Nur den Text aktualisieren. Das eigentliche Blinken
                        # übernimmt der gemeinsame Timer, damit Revision
                        # und Abschlusslabel dieselbe Zeitsteuerung verwenden.
                        final_label.setText(current_text)
                        final_label.setAlignment(
                            Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignVCenter
                        )

                        # Abschlussmeldung bis zum Ende des Systemchecks verbergen.
                        final_label.hide()

                        if pbar is not None:
                            # 100 % bleibt der letzte Fortschrittswert
                            # nach Abschluss des Sprachwechsels.
                            pbar.setValue(100)
                            pbar.setFormat("%p%")

                        try:
                            if hasattr(self, "hide_language_overlay"):
                                self.hide_language_overlay()
                        except Exception as exc:
                            log_error("Overlay konnte nicht ausgeblendet werden", exc)
                    except Exception as exc:
                        log_error("Abschlussanimation fehlgeschlagen", exc)
                    finally:
                        finished["value"] = True
                        release_lock()

                        btn = getattr(self, "buttons", {}).get("patch_create")

                        # Den Systemcheck nach dem Sprachwechsel starten.
                        # Die Abschlussmeldung bleibt bis zum Check-Ende verborgen.
                        try:
                            if not getattr(self, "_checking_active", False):
                                QTimer.singleShot(
                                    0,
                                    lambda: self.run_full_system_check(clear_log=True),
                                )
                        except Exception as refresh_exc:
                            log_error(
                                "System-Monitor konnte nach Sprachwechsel nicht aktualisiert werden",
                                refresh_exc,
                            )

                QTimer.singleShot(500, final_blink)

            except Exception as exc:
                log_error("Fehler beim Abschluss des Sprachwechsels", exc)
                try:
                    if hasattr(self, "hide_language_overlay"):
                        self.hide_language_overlay()
                except Exception as hide_exc:
                    log_error("Overlay konnte nicht ausgeblendet werden", hide_exc)
                finally:
                    finished["value"] = True
                    release_lock()

        try:
            selected = self.language_box.currentText().upper()
            selected_code = selected.strip().lower()[:2]
            self.LANG = (
                selected_code
                if selected_code in ("de", "en", "it", "pl", "tr", "gr", "es", "pt")
                else "en"
            )
            if hasattr(self, "seasonal"):
                self.seasonal.refresh()
            # Persist language immediately so it survives a normal restart.
            # Keep both config aliases in sync for older code paths.
            try:
                if save_config({"language": self.LANG}, silent=True):
                    self.current_config["language"] = self.LANG
                    self.cfg = self.current_config
            except Exception as save_exc:
                print(f"[change_language] Sprache konnte nicht gespeichert werden: {save_exc}")

            lang_dict = globals().get("TEXTS", {}).get(self.LANG, {})
            overlay_text = lang_dict.get("language_switching", "Switching language...")
            update_pbar(10, f"⏳ {overlay_text}")

            if hasattr(self, "loading_overlay") and hasattr(self, "loading_label"):
                from PyQt6.QtCore import Qt
                self.loading_overlay.setAttribute(
                    Qt.WidgetAttribute.WA_TransparentForMouseEvents, False
                )
                self.loading_overlay.setGeometry(self.rect())
                self.loading_label.setText(overlay_text)
                self.loading_overlay.show()
                self.loading_overlay.raise_()

            safe_play_func = globals().get("safe_play")
            if callable(safe_play_func):
                try:
                    safe_play_func("service-logout.oga")
                except Exception as exc:
                    log_error("Sprachwechsel-Sound fehlgeschlagen", exc)

            load_text = lang_dict.get("loading_texts", "Loading texts...")
            update_pbar(30, f"⏳ {load_text}")

            all_texts = globals().get("TEXTS", {})
            if not all_texts:
                try:
                    all_texts = ensure_dependencies()
                except Exception as exc:
                    log_error("Sprachdateien konnten nicht geladen werden", exc)
                    all_texts = {}

            self.TEXT = all_texts.get(self.LANG, {})
            # Refresh selection tooltips in the active language.
            for _selection_attr, _selection_key in (
                ('language_box', 'language_box_tooltip'),
                ('color_box', 'color_theme_tooltip'),
                ('commit_spin', 'commit_spin_tooltip'),
            ):
                _selection_widget = getattr(self, _selection_attr, None)
                if _selection_widget is not None:
                    try:
                        _selection_widget.setToolTip(self.TEXT.get(_selection_key, _selection_widget.toolTip()))
                    except (RuntimeError, AttributeError):
                        pass
            lang_dict = self.TEXT

            
            ui_text = lang_dict.get("updating_ui", "Updating interface...")
            update_pbar(50, f"⏳ {ui_text}")

            update_language = getattr(self, "update_language", None)
            if callable(update_language):
                update_language()

            # Alle UI-Texte aktualisieren, einschließlich "Rechte fixen"
            update_ui_texts = getattr(self, "update_ui_texts", None)
            if callable(update_ui_texts):
                try:
                    update_ui_texts()
                except Exception as exc:
                    log_error("UI-Texte konnten nicht aktualisiert werden", exc)


            try:
                if hasattr(self, "_fit_all_button_texts"):
                    layout = self.layout()
                    if layout is not None:
                        layout.activate()
                    self._schedule_button_fit()
            except Exception as exc:
                log_error("Button-Text-Anpassung fehlgeschlagen", exc)

            anim_text = lang_dict.get("animation_system_check", "Animation & system check...")

            update_pbar(80, f"⏳ {anim_text}")

            from PyQt6.QtCore import QTimer

            show_animation = getattr(self, "show_language_animation", None)
            animation_callback_called = {"value": False}

            def finish_language_animation_once():
                if animation_callback_called["value"]:
                    return
                animation_callback_called["value"] = True
                after_animation()

            if callable(show_animation):

                try:
                    show_animation(
                        self.LANG,
                        callback=finish_language_animation_once,
                    )
                except Exception as exc:
                    raise

                # Sicherheitsnetz, falls die Animation keinen Callback auslöst.
                def force_finish_language_animation():
                    if animation_callback_called["value"]:
                        return


                    for name in (
                        "text_fade_in",
                        "flag_fade_in",
                        "flag_slide",
                        "out_anim",
                        "f_out",
                    ):
                        anim = getattr(self, name, None)
                        if anim is not None:
                            try:
                                anim.stop()
                            except Exception:
                                pass

                    for name in ("text_label", "flag_label"):
                        widget = getattr(self, name, None)
                        if widget is not None:
                            try:
                                widget.hide()
                                widget.deleteLater()
                            except Exception:
                                pass
                            setattr(self, name, None)

                    finish_language_animation_once()

                QTimer.singleShot(6000, force_finish_language_animation)

            else:
                finish_language_animation_once()


            self.updateGeometry()
            self._schedule_button_fit()

        except Exception as exc:
            log_error("Sprachwechsel fehlgeschlagen", exc)
            try:
                if hasattr(self, "hide_language_overlay"):
                    self.hide_language_overlay()
            except Exception as hide_exc:
                log_error("Overlay konnte nicht ausgeblendet werden", hide_exc)
            finally:
                if not finished["value"]:
                    release_lock()









    
    def run_full_system_check(self, clear_log=True):
        """
        Startet den Systemcheck ohne die GUI zu blockieren.

        Alle langsamen/blockierenden Operationen laufen im Worker-Thread.
        Die GUI wird ausschließlich über Qt-Signale aktualisiert.
        """

        from PyQt6.QtCore import QThread

        # ------------------------------------------------------------
        # Doppelstart verhindern
        # ------------------------------------------------------------

        if closing(self) or getattr(self, "_checking_active", False):
            return

        self._checking_active = True
        self.is_loading = True

        # ------------------------------------------------------------
        # UI vorbereiten
        # ------------------------------------------------------------

        if hasattr(self, "hide_final_label"):
            try:
                self.hide_final_label()
            except Exception:
                pass
        elif hasattr(self, "final_label"):
            try:
                if self.final_label:
                    self.final_label.hide()
            except Exception:
                pass

        if clear_log and hasattr(self, "log_window"):
            try:
                self.log_window.clear()
            except Exception:
                pass

        widget = getattr(self, "info_text", None)
        pbar = getattr(self, "progress_bar", None)

        if widget is None:
            self.is_loading = False
            self._checking_active = False
            return

        # ------------------------------------------------------------
        # Progressbar
        # ------------------------------------------------------------

        if pbar:

            pbar.setRange(0, 100)
            pbar.setValue(0)
            pbar.setTextVisible(True)

            pbar.setStyleSheet(
                """
                QProgressBar {
                    border: 2px solid #444444;
                    border-radius: 8px;
                    background-color: #0A0A0A;
                    color: black;
                    text-align: center;
                    font-weight: 900;
                    font-size: 20px;
                    min-height: 35px;
                }

                QProgressBar::chunk {
                    background-color: qlineargradient(
                        spread:pad,
                        x1:0,
                        y1:0,
                        x2:1,
                        y2:0,
                        stop:0 #FF00FF,
                        stop:0.5 #00FFFF,
                        stop:1 #39FF14
                    );
                    border-radius: 6px;
                }
                """
            )

            pbar.setFormat(
                _main_gui_text(getattr(self, "LANG", "de"), "system_initializing")
            )
            pbar.show()

        # ------------------------------------------------------------
        # Info-Widget leeren
        # ------------------------------------------------------------

        # HTML-Puffer bei jedem Systemcheck neu initialisieren.
        self._system_check_html = []
        self._system_check_display_finished = False
        sound_status = getattr(self, "_sound_console_status", None)
        if sound_status is not None:
            sound_status.begin_check()

        def append_html(fragment):
            """
            Dieser Slot läuft im GUI-Thread.
            """

            if not fragment:
                return

            # Systemcheck-Ausgabe nicht-destruktiv am Ende einfügen.
            # So bleiben Update- und Konfigurationsmeldungen erhalten.
            fragment = self.info_text.clean(fragment, rich=True)
            self._system_check_html.append(fragment)

            try:
                cursor = widget.append_fragment(fragment)
                if sound_status is not None and FOOTER_MARKER in fragment:
                    sound_status.mark_footer(cursor)
            except Exception as exc:
                log_error("Systemcheck-HTML konnte nicht eingefügt werden", exc)

        def update_progress(value, text):
            """
            Dieser Slot läuft im GUI-Thread.
            """

            if not pbar:
                return

            value = max(
                0,
                min(100, int(value))
            )

            pbar.setValue(value)
            pbar.setFormat(
                f"{text}   %p%"
            )

        # ------------------------------------------------------------
        # Worker / Thread erstellen
        # ------------------------------------------------------------

        self._system_check_thread = QThread(self)
        self._system_check_thread.setObjectName("oscam-system-check")

        # ------------------------------------------------------------
        # Eingestellte Repo-URL aus deiner Anwendung holen
        #
        # Passe die Attributnamen hier nur an, falls deine URL anders
        # gespeichert wird.
        # ------------------------------------------------------------

        repo_url = ""

        possible_repo_attributes = (
            "repo_url",
            "repository_url",
            "github_repo_url",
            "REPO_URL",
            "GITHUB_REPO_URL",
            "repo",
        )

        for attr_name in possible_repo_attributes:

            try:
                value = getattr(
                    self,
                    attr_name,
                    "",
                )

                if isinstance(value, str) and value.strip():
                    repo_url = value.strip()
                    break

            except Exception:
                pass

        # ------------------------------------------------------------
        # Worker
        # ------------------------------------------------------------

        self._system_check_worker = SystemCheckWorker(
            lang=getattr(
                self,
                "LANG",
                "de",
            ),
            repo_url=repo_url,
        )

        self._system_check_worker.moveToThread(
            self._system_check_thread
        )

        # ------------------------------------------------------------
        # Signale
        # ------------------------------------------------------------

        self._system_check_worker.html.connect(
            append_html
        )

        self._system_check_worker.progress.connect(
            update_progress
        )

        def report_check_error(message):
            self._system_check_had_error = True
            append_html(
                "<br>"
                "<div style='"
                "text-align:center;"
                "color:#FF0000;"
                "font-family:Arial Black;"
                "font-size:18pt;"
                "'>"
                f"❌ System Check Error:<br>{message}"
                "</div>"
            )

        self._system_check_worker.error.connect(report_check_error)

        self._system_check_thread.finished.connect(
            self._system_check_finished
        )

        # ------------------------------------------------------------
        # Worker nach Beendigung aufräumen
        # ------------------------------------------------------------

        self._system_check_worker.finished.connect(
            self._system_check_thread.quit
        )

        self._system_check_worker.finished.connect(
            self._system_check_worker.deleteLater
        )

        self._system_check_thread.finished.connect(
            self._system_check_thread.deleteLater
        )

        # ------------------------------------------------------------
        # Thread starten
        # ------------------------------------------------------------

        self._system_check_thread.started.connect(
            self._system_check_worker.run
        )
        self._check_audio = clear_log or getattr(self, "_startup_audio", True)
        if clear_log and hasattr(self, "sound_manager"):
            self.sound_manager.check_sound("start")

        self._system_check_thread.start()
            
        
    def _show_final_label_after_system_check(self, quiet=False):
        """Zeigt die Abschlussmeldung in der aktuellen Sprache an."""
        from PyQt6.QtCore import Qt

        pbar = getattr(self, "progress_bar", None)
        if pbar is None:
            return

        if getattr(getattr(pbar, "_activity", None), "busy", False):
            return

        from oscam_revision import matched_online_sources
        update = (getattr(self, "_oscam_update_available", False) is True
                  and not matched_online_sources(getattr(self, "_oscam_revision_result", None)))
        text = _gui_action_text(self, "revision_banner" if update else "build_today")
        if not update:
            text = self.TEXT.get("final_label") or text
        elif self.LANG in ("es","pt"):
            text = "🚀 OSCam " + self.TEXT["oscam_update_found"]
        from oscam_revision import lag_notice
        notice = lag_notice(getattr(self, "_oscam_revision_result", None), self.LANG)
        self.final_label.lag_text = notice
        if notice:
            text, update = notice, True
        color = "#F70606" if update else "cyan"

        if not quiet:
            self.append_info(text, "warning" if update else "success")
        label = self.final_label
        label.setText(text)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignVCenter)
        label.setGeometry(pbar.rect())
        self._build_banner_active = not update
        label.setStyleSheet(
            f"QLabel {{ background-color: black; color: {color}; "
            "border: 2px solid #F70606; border-radius: 6px; "
            "font-family: Arial, Segoe UI, sans-serif; "
            "font-size: 20px; font-weight: bold; }"
        )
        self._banner_suppressed = not update and not self.current_config.get("show_build_banner", True)
        label.setVisible(not self._banner_suppressed)
        label.raise_()

    def _set_build_banner_visible(self, visible):
        if getattr(self, "_build_banner_active", False):
            self._banner_suppressed = not visible
            self.final_label.setVisible(visible)

    def _system_check_finished(self):
        """
        Wird nach erfolgreichem oder fehlerhaftem Worker-Ende
        im GUI-Thread ausgeführt.
        """
        # Only the native thread's finished signal releases these references.
        self._system_check_thread = None
        self._system_check_worker = None
        if closing(self):
            self._checking_active = self.is_loading = False
            return
        if getattr(self, "_check_audio", True) and hasattr(self, "sound_manager"):
            failed = getattr(self, "_system_check_had_error", False)
            self.sound_manager.check_sound("error" if failed else "success")
        pbar = getattr(
            self,
            "progress_bar",
            None,
        )

        if pbar:
            if getattr(self, "_system_check_had_error", False):
                pbar.setValue(0)
                from live_console import label
                pbar.set_error_caption(label(self, 1))
                self.append_info(label(self, 1), "error")
            else:
                pbar.setValue(100)
                pbar.setFormat("%p%")

        # ------------------------------------------------------------
        # Status zurücksetzen
        # ------------------------------------------------------------

        self.is_loading = False
        self._checking_active = False

        # Gespeicherten OSCam-Status erst jetzt zusammen mit dem
        # Abschlusslabel anzeigen. Es wird kein Netzwerkcheck gestartet.
        if getattr(self, "_oscam_check_completed", False):
            try:
                self.on_update_check_finished(
                    bool(getattr(self, "_oscam_update_available", False)),
                    getattr(self, "last_remote_rev", None)
                    or getattr(self, "current_rev", None),
                    refresh_only=True,
                )
            except Exception as label_exc:
                log_error(
                    "OSCam-Anzeige konnte nach Systemcheck nicht aktualisiert werden",
                    label_exc,
                )
        else:
            label = getattr(self, "final_label", None)
            if label is not None:
                label.hide()

        # ------------------------------------------------------------
        # Vorhandene Update-Prüfung beibehalten
        #
        # Wichtig:
        # Sie läuft jetzt NACH dem Systemcheck.
        # ------------------------------------------------------------

        # Abschlussmeldung erst nach dem beendeten Systemcheck anzeigen.
        try:
            if getattr(self, "_system_check_had_error", False):
                self.hide_final_label()
            else:
                self._show_final_label_after_system_check()

        except Exception as label_exc:
            log_error(
                "Abschlussmeldung konnte nicht angezeigt werden",
                label_exc,
            )

        # Ab jetzt darf ein später eintreffender OSCam-Status direkt ans Ende.
        self._system_check_display_finished = True
        sound_status = getattr(self, "_sound_console_status", None)
        if sound_status is not None:
            sound_status.finish_check()
        self._maybe_start_revision_blink()

        try:
            self.check_for_update_on_start()
        except Exception as e:
            widget = getattr(
                self,
                "info_text",
                None,
            )

            if widget:
                widget.append(
                    "<br>"
                    "<span style='"
                    "color:#F57A08;"
                    "font-weight:bold;"
                    "'>"
                    f"⚠️ Update check: {e}"
                    "</span>"
                )


        # OSCam-Status zuletzt anzeigen, auch wenn er vor dem Systemcheck fertig war.
        try:
            oscam_html = getattr(self, "_pending_oscam_info_html", None)
            if oscam_html:
                self.append_info(
                    getattr(self, "info_text", None),
                    oscam_html,
                    "html",
                )
            self._pending_oscam_info_html = None
        except Exception as exc:
            log_error("OSCam-Status konnte nicht angehängt werden", exc)

        # OSCam-Update-Meldung wirklich als letzten Start-Logeintrag anhängen.
        try:
            revision_line = getattr(
                self,
                "_pending_revision_update_line",
                None,
            )
            if revision_line:
                self.append_info(
                    getattr(self, "info_text", None),
                    revision_line,
                    "html",
                )
                self._pending_revision_update_line = None
        except Exception as exc:
            log_error("OSCam-Update-Meldung konnte nicht angehängt werden", exc)


    

    # ===================== OSCam-EMU BUTTON WRAPPERS =====================
    
    
    
    


    



    def hide_final_label(self):
        self._build_banner_active = self._banner_suppressed = False
        self._stop_revision_blink()
        label = getattr(self, "final_label", None)
        if label is not None:
            label.hide()
            if hasattr(label, "restore"):
                label.restore.start(1800)

    def showEvent(self, event):
        super().showEvent(event)
        scaling = getattr(self, "interface_scale", None)
        if scaling is not None and scaling.automatic:
            QTimer.singleShot(0, scaling.fit_initial_layout)
        self._maybe_start_revision_blink()

    def _maybe_start_revision_blink(self):
        """Erst starten, wenn Fenster, Systemcheck und geprüfte Revision bereit sind."""
        if (closing(self) or not self.isVisible() or self.isMinimized()
                or getattr(self, "_checking_active", False)
                or getattr(self, "_block_language_change", False)
                or not getattr(self, "_system_check_display_finished", False)
                or not getattr(self, "_oscam_check_completed", False)
                or getattr(self, "_revision_blink_timer", None) is not None):
            return
        from oscam_revision import source_badge
        result = getattr(self, "_oscam_revision_result", None)
        if source_badge(result, self.LANG) is None:
            return
        if (getattr(self, "_startup_animation_done", False)
                and not getattr(self, "_language_revision_blink_pending", False)):
            return
        # Eine inzwischen gestartete Aktion darf nicht vom Abschlusslabel verdeckt werden.
        label = getattr(self, "final_label", None)
        if label is None or (label.isHidden() and not getattr(self, "_banner_suppressed", False)):
            return
        if self._start_revision_blink():
            self._startup_animation_done = True
            self._language_revision_blink_pending = False

    def _paint_console_revision(self, red):
        """Overlay the revision colour without changing the log or its cursor."""
        target = getattr(self, "_console_revision", None)
        if not target:
            return
        from PyQt6.QtGui import QTextFormat
        key = QTextFormat.Property.UserProperty.value + 312
        selections = [s for s in self.info_text.extraSelections() if not s.format.property(key)]
        result, cursor = target
        if (not red and getattr(self, "_revision_blink_timer", None) is not None
                and result == self._oscam_revision_result
                and cursor.selectedText() == f"(r{result.remote_rev})"):
            overlay = QTextEdit.ExtraSelection()
            overlay.cursor = cursor
            overlay.format.setForeground(QColor("#00FF00"))
            overlay.format.setProperty(key, True)
            selections.append(overlay)
        self.info_text.setExtraSelections(selections)

    def _stop_revision_blink(self):
        """Nur die eigene Blinkphase zurücknehmen, nie einen neueren Status."""
        timer = getattr(self, "_revision_blink_timer", None)
        if timer is None:
            return
        self._revision_blink_timer = None
        self._revision_red = True
        self._paint_console_revision(True)
        timer.stop()
        timer.deleteLater()
        status, label, red_html, green_html, resting_html, hidden_style, visible_style = self._blink_frames
        self._blink_frames = None
        if status.text() in (red_html, green_html):
            status.setText(resting_html)
            if self._blink_scale != getattr(getattr(self, "interface_scale", None), "percent", None):
                self._schedule_button_fit()
        if label.styleSheet() == hidden_style:
            label.setStyleSheet(visible_style)

    def _start_revision_blink(self):
        """Ein Takt für beide Texte und den Ton. Die Fortschrittsanzeige bleibt unberührt."""
        status = getattr(self, "status_label", None)
        label = getattr(self, "final_label", None)
        if (getattr(self, "_revision_blink_timer", None) is not None or status is None
                or label is None or not status.isVisible()
                or (not label.isVisible() and not getattr(self, "_banner_suppressed", False))):
            return False

        html = status.text()
        style = label.styleSheet()
        # Nur die letzte Revisionsklammer ändern. Die Update-Anzeige kann mit
        # einer unbekannten lokalen Revision beginnen und zwei Hashes enthalten.
        revision = re.search(r"(<span\b[^>]*>)(\s*\((?:r|\?)[^<]+\)\s*</span>)\s*$", html, re.I)
        color = re.compile(r"""(?<![\w-])color\s*:\s*[^;'"}]+""", re.I)
        if (not revision or len(color.findall(revision[1])) != 1
                or len(color.findall(style)) != 1):
            return False
        # Only verified revisions finish red. Keep the mirror warning amber.
        from oscam_revision import matched_online_sources
        prefix = html[:revision.start()]
        resting_html = html
        if matched_online_sources(self._oscam_revision_result):
            resting_html = prefix + color.sub("color:#F70606", revision[1]) + revision[2]
            html = prefix + color.sub("color:#00FF00", revision[1]) + revision[2]
            if status.text() != html:
                status.setText(html)
        red_html = prefix + color.sub("color: #F70606", revision[1]) + revision[2]
        hidden_style = color.sub("color: transparent", style)
        self._blink_frames = (status, label, red_html, html, resting_html, hidden_style, style)
        self._blink_result = self._oscam_revision_result
        self._blink_language = self.LANG
        self._blink_scale = getattr(getattr(self, "interface_scale", None), "percent", None)
        timer = QTimer(self)
        timer.setTimerType(Qt.TimerType.PreciseTimer)
        timer.setInterval(300)
        self._revision_blink_timer = timer
        self._revision_red = False
        self._paint_console_revision(False)
        phase = 0

        def advance():
            nonlocal phase
            if self._revision_blink_timer is not timer:
                return
            # A scale change can update both styles while this timer is running.
            hidden_style, style = self._blink_frames[-2:]
            if (closing(self) or not status.isVisible()
                    or (not label.isVisible() and not getattr(self, "_banner_suppressed", False))
                    or self.isMinimized() or self._blink_result != self._oscam_revision_result
                    or self._blink_language != self.LANG
                    or status.text() not in (html, red_html)
                    or label.styleSheet() not in (style, hidden_style)):
                self._stop_revision_blink()
                return
            phase += 1
            visible = phase % 2 == 0
            if phase == 6:
                self._stop_revision_blink()
            else:
                self._revision_red = not visible
                self._paint_console_revision(self._revision_red)
                status.setText(html if visible else red_html)
                label.setStyleSheet(style if visible else hidden_style)
            manager = getattr(self, "sound_manager", None)
            if visible and manager and manager.enabled:
                try:
                    manager.play_revision()
                except Exception as exc:
                    print(f"[SOUND] revision: {exc}")

        timer.timeout.connect(advance)
        timer.start()
        return True

    # ========================== SimpleBuild 4 ==========================
    import os
    import platform
    import shutil

    
    







    # ========================== S3 ==========================
    
    




    





    
    









    def choose_oscam_source(self):
        """Öffnet eine separate Auswahlbox für das OSCam-Quellrepository."""
        from PyQt6.QtWidgets import QInputDialog

        lang = str(getattr(self, "LANG", "de")).lower()[:2]
        texts = TEXTS.get(lang, TEXTS.get("en", {}))
        names = list(STREAM_REPO_CHOICES.keys())
        current = get_selected_stream_repo_name()
        selected, accepted = QInputDialog.getItem(
            self,
            texts.get("oscam_source_dialog_title", "Select OSCam source"),
            texts.get("oscam_source_dialog_prompt", "Repository for patch creation:"),
            names,
            names.index(current) if current in names else 0,
            False,
        )
        if not accepted or selected not in STREAM_REPO_CHOICES:
            return
        try:
            config_path = globals().get("CONFIG_FILE", "config.json")
            from config_manager import _update_preferences
            _update_preferences(config_path, {"oscam_source": selected})
            for profile in (getattr(self, "current_config", None), getattr(self, "cfg", None)):
                if isinstance(profile, dict):
                    profile["oscam_source"] = selected

            globals()["STREAMREPO_URL"] = STREAM_REPO_CHOICES[selected]
            self.oscam_source_button.setText(
                texts.get("oscam_source_button", "OSCam Git URL")
            )
            message = texts.get(
                "oscam_source_configured",
                "OSCam source configured: {selected}\\n{url}",
            ).format(selected=selected, url=STREAM_REPO_CHOICES[selected])
            if hasattr(self, "append_info"):
                self.append_info(self.info_text, message, "success")
            elif hasattr(self, "info_text"):
                self.info_text.append(message)
        except Exception as exc:
            QMessageBox.critical(
                self,
                texts.get("oscam_source_error_title", "OSCam source"),
                texts.get(
                    "oscam_source_save_error",
                    "Could not save setting:\\n{error}",
                ).format(error=exc),
            )


    def _play_sys_sound(self, sound_type="standard"):
        """Spielt Systemfeedback über den gemeinsamen Windows/Linux-Backend."""
        manager = getattr(self, "sound_manager", None) or _ACTIVE_SOUND_MANAGER
        if manager is None:
            return False
        kind = str(sound_type).lower()
        if kind in ("error", "critical", "failure"):
            return manager.play_error()
        if kind in ("warning", "exclamation"):
            return manager.play_warning()
        if kind in ("click", "button"):
            return manager.play("click")
        return manager.play_info()









    from PyQt6.QtWidgets import (
        QLabel,
        QGraphicsOpacityEffect,
        QGraphicsDropShadowEffect,
    )
    from PyQt6.QtCore import QPropertyAnimation, QRect, QEasingCurve, QTimer
    from PyQt6.QtGui import QFont, QColor

    def hide_language_overlay(self):
        """Blendet das Sprachwechsel-Overlay aus und gibt Mausklicks frei."""
        from PyQt6.QtCore import Qt

        overlay = getattr(self, "loading_overlay", None)
        if overlay is not None:
            try:
                overlay.hide()
                overlay.setAttribute(
                    Qt.WidgetAttribute.WA_TransparentForMouseEvents, True
                )
                overlay.setGeometry(0, 0, 0, 0)
                overlay.lower()
            except RuntimeError:
                pass

        label = getattr(self, "loading_label", None)
        if label is not None:
            try:
                label.hide()
            except RuntimeError:
                pass

    def show_language_animation(self, lang_code, callback=None):
        from PyQt6.QtWidgets import (
            QLabel,
            QGraphicsOpacityEffect,
            QGraphicsDropShadowEffect,
        )
        from PyQt6.QtCore import (
            QPropertyAnimation,
            QRect,
            QEasingCurve,
            QTimer,
            QVariantAnimation,
        )
        from PyQt6.QtGui import QFont, QFontInfo, QColor
        from PyQt6.QtCore import QPropertyAnimation, QRect, QEasingCurve, QTimer
        from PyQt6.QtGui import QFont, QColor

        from PyQt6 import sip
        # A previous language overlay may still have queued transitions.
        for attr in ("text_fade_in", "flag_fade_in", "flag_slide", "out_anim", "f_out"):
            animation = getattr(self, attr, None)
            if animation is not None and not sip.isdeleted(animation):
                animation.stop()
                animation.deleteLater()
            setattr(self, attr, None)
        for attr in ("text_label", "flag_label"):
            previous = getattr(self, attr, None)
            if previous is not None and not sip.isdeleted(previous):
                previous.hide()
                previous.deleteLater()
        if hasattr(self, "final_label") and self.final_label:
            self.final_label.hide()

        lang_code = str(lang_code).lower()[:2]
        lang_dict = TEXTS.get(lang_code, TEXTS.get("en", {}))
        text_msg = lang_dict.get("language_switching", "Switching language...")

        # 3. Passende Länderflagge als SVG anzeigen
        from PyQt6.QtCore import QByteArray, Qt
        from PyQt6.QtGui import QPixmap, QPainter
        from PyQt6.QtSvg import QSvgRenderer

        flags = {
            "de": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 60 40">
                <rect width="60" height="13.33" fill="#000000"/>
                <rect y="13.33" width="60" height="13.33" fill="#DD0000"/>
                <rect y="26.66" width="60" height="13.34" fill="#FFCE00"/>
            </svg>""",
            "en": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 60 30">
                <rect width="60" height="30" fill="#012169"/>
                <path d="M0 0 L60 30 M60 0 L0 30" stroke="#FFFFFF" stroke-width="6"/>
                <path d="M0 0 L60 30 M60 0 L0 30" stroke="#C8102E" stroke-width="2.5"/>
                <path d="M30 0 V30 M0 15 H60" stroke="#FFFFFF" stroke-width="10"/>
                <path d="M30 0 V30 M0 15 H60" stroke="#C8102E" stroke-width="5"/>
            </svg>""",
            "it": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 60 40">
                <rect width="20" height="40" fill="#009246"/>
                <rect x="20" width="20" height="40" fill="#FFFFFF"/>
                <rect x="40" width="20" height="40" fill="#CE2B37"/>
            </svg>""",
            "pl": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 60 40">
                <rect width="60" height="20" fill="#FFFFFF"/>
                <rect y="20" width="60" height="20" fill="#DC143C"/>
            </svg>""",
            "tr": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 60 40">
                <rect width="60" height="40" fill="#E30A17"/>
                <circle cx="25" cy="20" r="10" fill="#FFFFFF"/>
                <circle cx="29" cy="20" r="8" fill="#E30A17"/>
                <polygon points="40,13 41.8,18 47,18 42.8,21.2 44.5,26 40,23 35.5,26 37.2,21.2 33,18 38.2,18" fill="#FFFFFF"/>
            </svg>""",
            "gr": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 60 40">
                <rect width="60" height="40" fill="#0D5EAF"/>
                <path d="M0 4.44 H60 M0 13.33 H60 M0 22.22 H60 M0 31.11 H60" stroke="#FFFFFF" stroke-width="4.44"/>
                <rect width="22" height="22" fill="#0D5EAF"/>
                <path d="M11 0 V22 M0 11 H22" stroke="#FFFFFF" stroke-width="4.5"/>
            </svg>""",
        }

        flag_svg = flags.get(lang_code, flags["en"])

        pixmap = QPixmap(120, 80)
        pixmap.fill(Qt.GlobalColor.transparent)

        renderer = QSvgRenderer(QByteArray(flag_svg.encode("utf-8")))
        painter = QPainter(pixmap)
        renderer.render(painter)
        painter.end()

        self.flag_label = QLabel(self)
        self.flag_label.setPixmap(pixmap)
        self.flag_label.setFixedSize(120, 80)

        t_y = (self.height() - 80) // 2
        f_x = (self.width() - 120) // 2
        f_y = t_y - 100

        # Sprachtext-Label vor den Animationen erstellen
        self.text_label = QLabel(text_msg, self)
        self.text_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.text_label.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        self.text_label.setGeometry(
            20, t_y + 15, max(1, self.width() - 40), 42
        )
        self.text_label.setStyleSheet(
            "color: rgba(255, 111, 0, 0); background: transparent;"
        )
        self.text_label.show()
        self.text_label.raise_()

        self.flag_label.move(f_x, f_y)

        flag_opacity = QGraphicsOpacityEffect(self.flag_label)
        flag_opacity.setOpacity(0)
        self.flag_label.setGraphicsEffect(flag_opacity)
        self.flag_label.show()

        # Schatteneffekt separat auf dem Textlabel verwenden.
        # Der Opacity-Effekt der Flagge bleibt dadurch erhalten.
        from PyQt6.QtWidgets import QGraphicsDropShadowEffect

        self.shadow = QGraphicsDropShadowEffect(self.text_label)
        self.shadow.setBlurRadius(5)
        self.shadow.setColor(QColor(255, 111, 0, 220))
        self.shadow.setOffset(0, 0)
        self.text_label.setGraphicsEffect(self.shadow)

        # 4. Animationen: Einblenden -> Glow -> Ausblenden
        from PyQt6.QtCore import QTimer, QVariantAnimation
        from PyQt6.QtGui import QColor

        self._language_animation_finishing = False
        self._language_animation_callback_done = False

        label = self.text_label
        pulse = QTimer(label)
        pulse.setSingleShot(True)

        def current():
            return not sip.isdeleted(label) and self.text_label is label

        def finish_animation():
            if not current() or self._language_animation_callback_done:
                return

            self._language_animation_callback_done = True
            pulse.stop()
            self.shadow = None

            for attr in ("text_label", "flag_label"):
                widget = getattr(self, attr, None)
                if widget is not None:
                    widget.hide()
                    widget.deleteLater()
                    setattr(self, attr, None)

            if callback:
                try:
                    callback()
                except Exception:
                    import traceback
                    traceback.print_exc(file=sys.__stderr__)


        def fade_out():
            if not current() or self._language_animation_finishing:
                return

            self._language_animation_finishing = True

            # Text ausblenden
            self.out_anim = QVariantAnimation(self)
            self.out_anim.setDuration(600)
            self.out_anim.setStartValue(QColor(255, 111, 0, 255))
            self.out_anim.setEndValue(QColor(255, 111, 0, 0))
            self.out_anim.valueChanged.connect(
                lambda c: (
                    self.text_label.setStyleSheet(
                        f"color: {c.name(QColor.NameFormat.HexArgb)}; "
                        "background: transparent;"
                    )
                    if current() else None
                )
            )

            # Flagge gleichzeitig ausblenden
            opacity = self.flag_label.graphicsEffect()
            self.f_out = QPropertyAnimation(opacity, b"opacity", self)
            self.f_out.setDuration(600)
            self.f_out.setStartValue(1.0)
            self.f_out.setEndValue(0.0)
            self.f_out.finished.connect(finish_animation)

            self.out_anim.start()
            self.f_out.start()


        steps = 0

        def toggle():
            nonlocal steps
            if not current() or self._language_animation_finishing:
                return
            # Qt owns the effect. Replacing it destroys its C++ object.
            shadow = label.graphicsEffect()
            if isinstance(shadow, QGraphicsDropShadowEffect):
                shadow.setBlurRadius(5 + (steps % 2) * 25)
            steps += 1
            if steps < 12:
                pulse.start(180)
            else:
                fade_out()

        pulse.timeout.connect(toggle)

        # Text-Fade-In
        self.text_fade_in = QVariantAnimation(self)
        self.text_fade_in.setDuration(900)
        self.text_fade_in.setStartValue(QColor(255, 111, 0, 0))
        self.text_fade_in.setEndValue(QColor(255, 111, 0, 255))
        self.text_fade_in.valueChanged.connect(
            lambda c: (
                self.text_label.setStyleSheet(
                    f"color: {c.name(QColor.NameFormat.HexArgb)}; "
                    "background: transparent;"
                )
                if current() else None
            )
        )

        # Flaggen-Fade-In
        self.flag_fade_in = QPropertyAnimation(flag_opacity, b"opacity", self)
        self.flag_fade_in.setDuration(900)
        self.flag_fade_in.setStartValue(0.0)
        self.flag_fade_in.setEndValue(1.0)

        # Flaggen-Slide
        self.flag_slide = QPropertyAnimation(self.flag_label, b"geometry", self)
        self.flag_slide.setDuration(900)
        self.flag_slide.setStartValue(
            QRect(f_x, f_y + 50, self.flag_label.width(), self.flag_label.height())
        )
        self.flag_slide.setEndValue(
            QRect(f_x, f_y, self.flag_label.width(), self.flag_label.height())
        )
        self.flag_slide.setEasingCurve(QEasingCurve.Type.OutBack)

        # Erst nach dem Einblenden mit dem Glow beginnen
        self.flag_fade_in.finished.connect(
            lambda: pulse.start(100) if current() else None
        )

        self.text_fade_in.start()
        self.flag_fade_in.start()
        self.flag_slide.start()







    








    import os
    import re
    import requests
    from datetime import datetime

    # --- Hilfsfunktionen innerhalb der Klasse ---









    def change_colors(self):
        """
        Aktualisiert das komplette Farbschema der GUI.

        Funktionen:
        - Liest die aktuell gewählte Farbe sicher aus der Config/ComboBox.
        - Aktualisiert current_diff_colors zentral.
        - Repaintet die normalen Buttons.
        - Schützt S3/S4/NCam-Installationsbuttons vor Theme-Überschreibung.
        - Aktualisiert Checkbox, Header, Badges und Status.
        - Setzt den LED-Zustand nach dem Repaint erneut.
        - Synchronisiert theme_mode mit dem gewählten Theme.
        - Speichert die Änderung zentral.
        """

        from PyQt6.QtWidgets import QPushButton

        global current_diff_colors, current_color_name

        # ============================================================
        # 0. FINAL LABEL AUSBLENDEN
        # ============================================================
        try:
            if hasattr(self, "hide_final_label"):
                self.hide_final_label()
            elif getattr(self, "final_label", None):
                self.final_label.hide()
        except RuntimeError:
            pass

        # ============================================================
        # 1. CONFIG SICHER ERMITTELN
        # ============================================================
        config_obj = getattr(
            self,
            "cfg",
            getattr(self, "current_config", {})
        )

        if not isinstance(config_obj, dict):
            config_obj = {}

        saved_color = config_obj.get("color", "Classics")

        # ============================================================
        # 2. AKTUELLE FARBE ERMITTELN
        # ============================================================
        color_from_combo = ""

        try:
            if hasattr(self, "color_box") and self.color_box:
                color_from_combo = self.color_box.currentText().strip()
        except RuntimeError:
            color_from_combo = ""

        # Während des Startvorgangs niemals eine leere/noch nicht
        # initialisierte ComboBox verwenden.
        if getattr(self, "is_loading", False):
            current_color_name = saved_color
        elif color_from_combo:
            current_color_name = color_from_combo
        else:
            current_color_name = saved_color

        # ============================================================
        # 3. THEME SUCHEN
        # ============================================================
        base_colors = DIFF_COLORS.get(current_color_name)

        # Fallback, falls Theme-Key nicht existiert
        if not base_colors:
            base_colors = DIFF_COLORS.get(
                saved_color,
                DIFF_COLORS.get(
                    "Classics",
                    {
                        "bg": "#2F2F2F",
                        "fg": "#FFFFFF",
                        "hover": "#444444",
                        "active": "#222222",
                    },
                ),
            )

        # ============================================================
        # 4. FARBEN ZENTRAL AUFBAUEN
        # ============================================================
        bg = base_colors.get("bg", "#2F2F2F")
        fg = base_colors.get(
            "fg",
            base_colors.get("text", "#FFFFFF")
        )

        hover = base_colors.get("hover")

        if not hover:
            if hasattr(self, "adjust_color"):
                hover = self.adjust_color(bg, 1.20)
            else:
                hover = bg

        active = base_colors.get("active")

        if not active:
            if hasattr(self, "adjust_color"):
                active = self.adjust_color(bg, 0.80)
            else:
                active = bg

        current_diff_colors.clear()
        current_diff_colors.update({
            **base_colors,
            "bg": bg,
            "fg": fg,
            "text": base_colors.get("text", fg),
            "hover": hover,
            "active": active,
        })

        # Aktive Farbpalette für alle Zusatzfenster bereitstellen.
        self.current_diff_colors = current_diff_colors

        # ============================================================
        # 5. SOUND
        # ============================================================
        try:
            safe_play_func = globals().get("safe_play")
            if safe_play_func and not self.is_loading:
                safe_play_func("dialog-information.oga")
        except Exception:
            pass

        # ============================================================
        # 6. ALLGEMEINES REPAINT
        # ============================================================
        try:
            if hasattr(self, "repaint_ui_colors"):
                self.repaint_ui_colors()
        except Exception:
            pass


        # ============================================================
        # 7/8. KEINE Sonderfarbe für aktive Grid-Buttons:
        # Alle Buttons bleiben im ausgewählten Farbschema.
        # ============================================================

        # ============================================================
        # 9. INSTALLATIONSBUTTONS EXPLIZIT SCHÜTZEN
        #
        # Ihre individuelle Farbe bleibt erhalten.
        # ============================================================
        for attr_name in ("btn_s3", "btn_s4", "btn_ncam"):

            btn = getattr(self, attr_name, None)

            if not btn:
                continue

            try:
                # Vorhandenes individuelles Styling NICHT verändern.
                # Falls der Button noch keinen Style besitzt,
                # bekommt er einen neutralen Fallback.
                if not btn.styleSheet().strip():

                    btn.setStyleSheet(
                        f"""
                        QPushButton {{
                            text-align: left;
                            padding-left: 8px;
                            font-weight: bold;
                            background-color: {bg};
                            color: {fg};
                            border: 2px solid {fg};
                            border-radius: 8px;
                        }}
                        """
                    )


            except RuntimeError:
                pass

        # ============================================================
        # 10. TELEMETRIE CHECKBOX
        # ============================================================
        telemetry_cb = getattr(self, "telemetry_cb", None)

        if telemetry_cb:

            try:
                telemetry_cb.setStyleSheet(
                    f"""
                    QCheckBox {{
                        background-color: {bg};
                        color: {fg};
                        border: 2px solid {fg};
                        border-radius: 4px;
                        padding: 5px 10px;
                        font-weight: 700;
                    }}

                    QCheckBox:hover {{
                        background-color: {hover};
                    }}

                    QCheckBox::indicator {{
                        width: 16px;
                        height: 16px;
                        border: 2px solid {fg};
                        border-radius: 3px;
                        background-color: transparent;
                    }}

                    QCheckBox::indicator:hover {{
                        border: 1px solid white;
                    }}

                    QCheckBox::indicator:checked {{
                        background-color: {fg};
                        border: 1px solid white;
                    }}
                    """
                )

            except RuntimeError:
                pass

        # ============================================================
        # 11. HEADER CONTAINER
        # ============================================================
        header_container = getattr(self, "header_container", None)

        if header_container:

            try:
                header_container.setStyleSheet(
                    f"""
                    QFrame {{
                        background-color: {bg};
                        border: 1px solid #444444;
                        border-radius: 8px;
                    }}
                    """
                )
            except RuntimeError:
                pass

        # ============================================================
        # 12. BADGES
        # ============================================================
        badge_style = f"""
            QFrame {{
                background-color: {bg};
                border: 1px solid #444444;
                border-radius: 6px;
            }}

            QFrame:hover {{
                border: 2px solid {fg};
            }}
        """

        left_badge = getattr(self, "left_badge", None)

        if left_badge:
            try:
                left_badge.setStyleSheet(badge_style)
            except RuntimeError:
                pass

        right_badge = getattr(self, "right_badge", None)

        if right_badge:
            try:
                right_badge.setStyleSheet(
                    f"""
                    QFrame {{
                        background-color: transparent;
                        border: 1px solid #444444;
                        border-radius: 6px;
                    }}

                    QFrame:hover {{
                        border: 2px solid {fg};
                    }}
                    """
                )
            except RuntimeError:
                pass

        # ============================================================
        # 13. HEADER LABEL
        # ============================================================
        header_label = getattr(self, "header_label", None)

        if header_label:

            try:
                header_label.setStyleSheet(
                    f"""
                    QLabel {{
                        color: {fg};
                        font-weight: bold;
                        font-size: 15px;
                        background: transparent;
                        border: none;
                    }}
                    """
                )
            except RuntimeError:
                pass

        # ============================================================
        # 14. STATUS LABEL
        # ============================================================
        status_label = getattr(self, "status_label", None)

        if status_label:

            try:
                status_label.setStyleSheet(
                    f"""
                    QLabel {{
                        color: {fg};
                        font-weight: bold;
                        font-size: 18px;
                        background: transparent;
                        border: none;
                    }}
                    """
                )
            except RuntimeError:
                pass

        # ============================================================
        # 15. Status nach dem Repaint aus den gespeicherten Werten aufbauen.
        self._apply_status_blink()

        # ============================================================
        # 16. CONFIG AKTUALISIEREN
        # ============================================================
        old_color = config_obj.get("theme_color", config_obj.get("color"))

        config_changed = old_color != current_color_name

        if config_changed:
            # Keep both keys synchronized: older code reads "color", while
            # the settings selector reads "theme_color".
            config_obj["color"] = current_color_name
            config_obj["theme_color"] = current_color_name

            # Nur bei tatsächlicher Farbänderung Theme-Modus neu setzen
            if "matrix" in str(current_color_name).lower():
                config_obj["theme_mode"] = "matrix"
            else:
                config_obj["theme_mode"] = "standard"


        # ============================================================
        # 17. INSTANZEN SYNCHRONISIEREN
        # ============================================================
        try:
            if hasattr(self, "cfg"):
                self.cfg = config_obj

            if hasattr(self, "current_config"):
                self.current_config = config_obj

        except Exception:
            pass

        # ============================================================
        # 18. SPEICHERN
        #
        # Während des Startvorgangs nicht unnötig speichern.
        # ============================================================
        if config_changed and not getattr(self, "is_loading", False):

            try:
                save_config_func = globals().get("save_config")

                if save_config_func:
                    save_config_func(
                        {k: config_obj[k] for k in ("color", "theme_color", "theme_mode")},
                        gui_instance=self,
                        silent=True
                    )

            except Exception as e:
                print(f"[change_colors] Config konnte nicht gespeichert werden: {e}")

        # ============================================================
        # 18b. FARBMELDUNG IM GROSSEN INFOSCREEN
        #
        # Nur bei einer tatsächlichen Änderung melden.
        # Die Meldung wird ANGEHÄNGT und überschreibt keine
        # vorhandenen Infoscreen-Meldungen.
        # ============================================================
        if config_changed and not getattr(self, "is_loading", False):

            try:
                info_widget = getattr(self, "info_text", None)

                if info_widget is not None and hasattr(self, "append_info"):

                    lang = str(getattr(self, "LANG", "de")).lower()

                    if lang.startswith("de"):
                        color_msg = (
                            f"🎨 Farbe eingestellt: <b>{current_color_name}</b>"
                        )
                    else:
                        color_msg = (
                            f"🎨 Color selected: <b>{current_color_name}</b>"
                        )

                    # WICHTIG:
                    # Den bereits aufgebauten großen Infoscreen niemals neu setzen
                    # oder leeren. Der komplette System-Check-Block (Copyright,
                    # LIVE/System Monitor, Autor/Version, Hauptmerkmale,
                    # Systemdaten, Tools, Netzwerk, Repositories, Statistik
                    # und "System-Check OK. Bereit.") bleibt erhalten.
                    #
                    # Vor dem Anhängen merken wir uns den aktuellen HTML-Inhalt.
                    # append_info fügt anschließend ausschließlich am Ende ein.
                    existing_html = info_widget.toHtml()

                    self.append_info(
                        info_widget,
                        color_msg,
                        "info"
                    )

                    # Sicherheitsprüfung: Falls eine unerwartete UI-Aktion
                    # den Inhalt verändert hätte, den vollständigen bisherigen
                    # Infoscreen wiederherstellen und die Farbm­eldung danach
                    # erneut anhängen.
                    if existing_html and not info_widget.toHtml().startswith(
                        existing_html[:80]
                    ):
                        info_widget.setHtml(existing_html)
                        self.append_info(
                            info_widget,
                            color_msg,
                            "info"
                        )

            except Exception as e:
                print(f"[change_colors] Farbmeldung im Infoscreen fehlgeschlagen: {e}")

        # ============================================================
        # 19. BUTTON-TEXTE NACH THEME/STYLE SICHER ANPASSEN
        # ============================================================
        try:
            from PyQt6.QtCore import QTimer

            if hasattr(self, "_fit_all_button_texts"):

                self._schedule_button_fit()
                # During startup showEvent measures the polished layout.
                # Preserve late repaint checks for subsequent theme changes.
                if self.isVisible():
                    for delay in (100, 500, 1000):
                        QTimer.singleShot(delay, self._schedule_button_fit)

        except Exception as e:
            print(f"[change_colors] Button-Text-Anpassung fehlgeschlagen: {e}")

        # Letzter Schritt: sämtliche Buttons (einschließlich S3/S4/NCam und
        # Stats) erhalten das ausgewählte Theme, dessen Hover-Farbe und Tooltips.
        try:
            self.apply_global_button_style()
        except Exception as exc:
            print(f"[change_colors] Button-Theme/Tooltips konnten nicht aktualisiert werden: {exc}")



    





    def change_emu_repo(self):
        """Wählt das OSCam-Emu-Git-Repository für die nächste Patch-Erstellung."""
        from PyQt6.QtWidgets import QInputDialog, QApplication, QMessageBox
        from PyQt6.QtCore import QTimer
        import re

        from patch_repository import PRESETS, active_source, save_source
        presets = list(PRESETS)
        saved = load_github_config() or {}
        current = active_source(self, saved)
        if current and current not in presets:
            presets.insert(0,current)

        lang_dict = getattr(self, "TEXT", {}) or TEXTS.get(str(getattr(self, "LANG", "en")).lower()[:2], TEXTS.get("en", {}))
        dialog=QInputDialog(self)
        dialog.setWindowTitle(lang_dict.get("emu_git_title", "Select OSCam-Emu Git"))
        dialog.setLabelText(lang_dict.get("emu_git_prompt", "Select a repository URL or enter your own Git URL:"))
        dialog.setComboBoxItems(presets)
        dialog.setComboBoxEditable(True)
        dialog.setTextValue(current or presets[0])
        dialog.setOkButtonText(lang_dict.get("apply", "Apply"))
        dialog.setCancelButtonText(lang_dict.get("cancel", "Cancel"))

        if not dialog.exec():
            return False
        new_url=(dialog.textValue() or "").strip()
        valid=bool(re.match(r"^(https?://|ssh://|git@|file://|/|[A-Za-z]:[\\/])",new_url))
        if not valid:
            QMessageBox.warning(self,"OSCam-Emu Git",
                lang_dict.get("invalid_git_url", "Please enter a valid Git repository URL."))
            return False

        # Die Auswahl sofort als aktive Patch-Quelle merken.
        # create_patch() darf hier NICHT wieder auf eine alte
        # emu_repo_url aus der geladenen Config zurückfallen.
        if not save_source(self, new_url, saved):
            QMessageBox.warning(self, lang_dict.get("emu_git_title", "OSCam-Emu Git"),
                                lang_dict.get("oscam_source_save_error", "Could not save setting: {error}").format(error=CONFIG_FILE))
            return False
        globals()["SELECTED_EMU_COMMIT"] = ""
        globals()["SELECTED_EMU_COMMIT_REPO_URL"] = ""

        globals()["EMUREPO"] = new_url
        globals()["SELECTED_EMU_REPO_URL"] = new_url
        globals()["SELECTED_EMU_REPO_BRANCH"] = self.selected_emu_repo_branch

        pbar=getattr(self,"progress_bar",None)
        if pbar:
            pbar.setValue(100)
            pbar.setFormat(lang_dict.get("emu_git_selected", "✅ OSCam-Emu Git selected: %p%"))
            pbar.show()
            QTimer.singleShot(2500,getattr(self,"pbar_idle",lambda:pbar.setValue(0)))
        # Nach einem Repo-Wechsel die Revision-Anzeige sofort auf den
        # aktuellen Stand des neu gewählten OSCam-Emu-Repositories setzen.
        try:
            self.update_revision_button_labels()
        except Exception:
            pass

        if hasattr(self,"info_text"):
            self.info_text.append(
                f"<b>✅ OSCam-Emu Git: {new_url}</b>"
            )
            
            self.info_text.append(
                f"<b>ℹ️ {lang_dict.get('emu_revision_label', 'OSCam-Emu Revision:')}</b> "
                f"<b>{lang_dict.get('emu_revision_reset', 'Selection reset')}</b>"
            )

            self.info_text.follow_tail()
        return True




    
    def resizeEvent(self, event):
        """
        Zentrale Steuerung für die UI-Skalierung bei Auflösungsänderung.
        Passt Header, Logo, Schriftgrößen und Overlay an.
        """
        super().resizeEvent(event)
        if getattr(self, "_fitting_buttons", False):
            return

        # Responsive Breiten für Status- und Einstellungsleiste:
        # feste Pixelbreiten waren auf schmalen Fenstern unnötig platzintensiv.
        try:
            compact = self.width() < 1150
            if hasattr(self, "status_info_label"):
                self.status_info_label.setFixedWidth(145 if compact else 220)
                self.status_info_label.setStyleSheet(
                    "color: #FF0000; font-size: %dpx; font-weight: bold; border: none; background: transparent;"
                    % (20 if compact else 25)
                )
            if hasattr(self, "slider_speed"):
                self.slider_speed.setFixedWidth(75 if compact else 110)
            if hasattr(self, "lbl_speed_val"):
                self.lbl_speed_val.setFixedWidth(65 if compact else 85)
        except RuntimeError:
            # Widgets können während des Schließens bereits zerstört sein.
            pass

        # Beschriftungen erst nach den übrigen Resize-Anpassungen berechnen.
        self._schedule_button_fit()

        # 1. Header-Steuerelemente responsiv anpassen
        if hasattr(self, "header_widget"):
            self._schedule_header_fit()

        # 2. Dynamische Schriftgrößen berechnen
        dynamic_size = max(10, min(14, int(self.width() / 140)))

        button_font = QFont(
            "Arial", dynamic_size, QFont.Weight.Bold
        )
        label_font = QFont(
            "Arial", max(9, dynamic_size - 1)
        )
        clock_font = QFont(
            "Arial",
            max(12, int(dynamic_size * 0.9)),
            QFont.Weight.Bold,
        )

        # 5. Uhr aktualisieren
        
        # Uhr und Datum immer gleich groß und fett
        clock_date_font = QFont(
            "Segoe UI",
            max(12, int(dynamic_size * 0.9)),
            QFont.Weight.Bold,
        )

        if hasattr(self, "digital_clock"):
            self.digital_clock.setFont(clock_date_font)

        if hasattr(self, "date_label"):
            self.date_label.setFont(clock_date_font)


        # 6. Header-Labels aktualisieren
        if hasattr(self, "lang_label"):
            self.lang_label.setFont(label_font)

        if hasattr(self, "color_label"):
            self.color_label.setFont(label_font)

        if hasattr(self, "commit_label"):
            self.commit_label.setFont(label_font)

        # 7. Logo einmal nach der Layout-Aktualisierung skalieren
        if (
            hasattr(self, "logo_label")
            and getattr(self, "original_pixmap", None) is not None
        ):
            QTimer.singleShot(0, self._fit_header_logo)

        # 9. Lade-Overlay nur skalieren, wenn es sichtbar ist.
        # Ein verborgenes Overlay darf nach dem Sprachwechsel nicht
        # versehentlich wieder die gesamte Fensterfläche belegen.
        overlay = getattr(self, "loading_overlay", None)
        if overlay is not None and overlay.isVisible():
            overlay.setGeometry(self.rect())


    def _save_window_state(self):
        """Speichert Fenstergröße, Position und Maximierungszustand."""
        try:
            settings = getattr(
                self, "_window_settings",
                QSettings("speedy005", "OSCamPatchManager")
            )
            if self.isFullScreen():
                # Keep the last normal geometry recorded when entering F11.
                return
            settings.setValue("window/geometry", self.saveGeometry())
            settings.setValue("window/maximized", self.isMaximized())
            settings.sync()
            ui_debug("[WINDOW] Fensterzustand gespeichert:", settings.fileName())
        except Exception as exc:
            print(f"[WINDOW] Speichern fehlgeschlagen: {exc}")

    def show_saved_window(self):
        """Restore before the first paint. Ignore legacy forced fullscreen."""
        settings = self._window_settings
        restored = False
        try:
            geometry = settings.value("window/geometry")
            restored = bool(geometry and self.restoreGeometry(geometry))
        except (TypeError, ValueError, RuntimeError) as exc:
            ui_debug("[WINDOW]", exc)
            restored = False
        legacy = self.isFullScreen()
        self.setWindowState(Qt.WindowState.WindowNoState)
        if not restored or legacy:
            area = self.screen().availableGeometry()
            self.resize(QSize(1600, 960).boundedTo(usable_size(area)))
            self.fit_screen(center=True)
        self.showMaximized()

    def _toggle_fullscreen(self):
        if self.isFullScreen():
            if getattr(self, "_before_fullscreen_maximized", False):
                self.showMaximized()
            else:
                self.showNormal()
                previous = getattr(self, "_before_fullscreen_geometry", None)
                if previous is not None:
                    # Window managers may deliver a late fullscreen resize.
                    def restore():
                        if (self.isVisible() and not self.isFullScreen() and
                                not self.isMaximized() and not self.isMinimized() and
                                self._before_fullscreen_geometry is previous):
                            self.setGeometry(previous)
                            self.fit_screen()
                    restore()
                    QTimer.singleShot(60, restore)
        else:
            self._save_window_state()
            self._before_fullscreen_geometry = self.geometry()
            self._before_fullscreen_maximized = self.isMaximized()
            self.showFullScreen()

    def show_patch_automation(self):
        from PyQt6.QtWidgets import QDialogButtonBox
        from button_icons import dialog_icon_size, set_button_icon
        from patch_automation_text import automation_text
        from patch_automation_dialogs import AutomationCheckBox, localize_buttons, show_warning, style_dialog

        from application_services import ConfigStore, ServiceError
        from gui_helpers import read_auto_fix
        title, tooltip, fix_label, developer_label, saved, error, *_ = automation_text(self.LANG)
        try:
            store = ConfigStore(CONFIG_FILE)
            stored = store.read()
        except (OSError, RuntimeError, ValueError):
            show_warning(self, title, error)
            return
        try:
            initial_auto_fix = read_auto_fix(stored, self.current_config)
        except ValueError:
            # Allow correction in this dialog, without enabling a malformed preference.
            show_warning(self, title, self.TEXT["choice_invalid_auto"])
            initial_auto_fix = False
        from gui_screen_fit import ScreenDialog
        dialog = ScreenDialog(self)
        dialog.setObjectName("patchAutomationSettings")
        dialog.setWindowTitle(title)
        style_dialog(self, dialog)
        layout = QVBoxLayout(dialog)
        auto_fix = AutomationCheckBox(self, fix_label, dialog)
        auto_fix.setToolTip(tooltip)
        auto_fix.setChecked(initial_auto_fix)
        developer = AutomationCheckBox(self, developer_label, dialog)
        developer.setToolTip(tooltip)
        developer.setChecked(stored.get("developer_oscam_git_sync") is True)
        layout.addWidget(auto_fix)
        import rule_update_ui
        rules_button = icon_button("check", rule_update_ui.label(self.LANG, "title"), dialog)
        rules_button.setObjectName("generalRuleUpdates")
        rules_button.setAutoDefault(False)
        set_button_icon(rules_button, "check", dialog_icon_size(rules_button, 20))
        rule_update_ui.attach(self, dialog, rules_button)
        layout.addWidget(rules_button)
        layout.addWidget(developer)
        controller = self.oscam_git_sync
        developer.setVisible(controller.verified)
        token_labels = controller.token_labels()
        dialog_font = QFont(dialog.font())
        dialog_font.setPointSizeF(max(8, 10 * self.interface_scale.percent / 100))

        def wrapped_label(text, lines):
            label = QLabel(text, dialog)
            label.setWordWrap(True)
            label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
            label.setFont(dialog_font)
            label.setMinimumHeight(lines * label.fontMetrics().lineSpacing() + 4)
            return label

        guidance = wrapped_label(token_labels[5], 3)
        layout.addWidget(guidance)
        for label, icon, callback in (
            (token_labels[0], "lock", controller.request_token),
            (token_labels[1], "check", lambda: controller.start("test")),
            (token_labels[2], "trash", controller.confirm_delete),
        ):
            token_action = icon_button(icon, label, dialog)
            set_button_icon(token_action, icon, dialog_icon_size(token_action, 20))
            token_action.setToolTip(label)
            token_action.clicked.connect(callback)
            layout.addWidget(token_action)
        from oscam_revision import message
        from patch_automation_dialogs import ask_confirmation
        build = icon_button("check", message(self.LANG, "build"), dialog)
        build.setObjectName("verifiedEmuBuild")
        build.setToolTip(message(self.LANG, "hint") + " (Linux / Windows + WSL)")
        build.setAutoDefault(False)
        set_button_icon(build, "check", dialog_icon_size(build, 20))
        layout.addWidget(build)
        build_requested = False

        def request_build():
            nonlocal build_requested
            if ask_confirmation(self, message(self.LANG, "build"), build.toolTip()):
                build_requested = True
                dialog.accept()

        build.clicked.connect(request_build)
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel, dialog
        )
        localize_buttons(self, buttons)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        status = wrapped_label("", 4)
        layout.addWidget(status)
        layout.addWidget(buttons)
        status.hide()

        def show_status(message):
            status.setText(message)
            status.show()

        def show_developer_status():
            show_status(controller.developer_state_text(developer.isChecked()))

        def show_connection_result(message):
            developer.setVisible(controller.verified)
            if controller.verified and not developer.isChecked():
                show_developer_status()
            else:
                show_status(message)

        developer.toggled.connect(show_developer_status)
        show_developer_status()
        # Keep the existing layout unless the physical screen cannot contain it.
        dialog.ensurePolished()
        layout.activate()
        available = dialog.screen().availableGeometry()
        max_width = max(240, available.width() - 32)
        max_height = max(160, available.height() - 64)
        hint = dialog.sizeHint().expandedTo(layout.minimumSize())
        if layout.count() > 1:
            from PyQt6.QtWidgets import QWidget, QFrame
            scroll = ControlScrollArea(dialog)
            scroll.setFrameShape(QFrame.Shape.NoFrame)
            scroll.setWidgetResizable(True)
            body = QWidget()
            body.setAutoFillBackground(False)
            content = QVBoxLayout(body)
            content.setContentsMargins(0, 0, 0, 0)
            while layout.count() > 1:
                child = layout.takeAt(0).widget()
                content.addWidget(child)
            scroll.setWidget(body)
            body.setAutoFillBackground(False)
            margins = layout.contentsMargins()
            layout.setContentsMargins(4, margins.top(), 4, margins.bottom())
            layout.insertWidget(0, scroll, 1)
            layout.activate()
            dialog.resize(min(max_width, hint.width() + scroll.verticalScrollBar().sizeHint().width() + 6),
                          min(max_height, hint.height()))

        controller.preference_control = developer
        controller.settings_status = show_connection_result
        try:
            if dialog.exec() != QDialog.DialogCode.Accepted:
                return
            settings = {"patch_auto_fix": auto_fix.isChecked(),
                        "developer_oscam_git_sync": (developer.isChecked() if controller.verified else
                                                      stored.get("developer_oscam_git_sync") is True)}
        finally:
            controller.preference_control = None
            controller.settings_status = None
            dialog.deleteLater()

        def sync_preferences(values):
            self.current_config.update(values)
            if isinstance(getattr(self, "cfg", None), dict):
                self.cfg.update(values)

        try:
            store.commit_automation(stored, settings)
        except (OSError, RuntimeError, ValueError) as exc:
            if isinstance(exc, ServiceError) and exc.code == "conflict":
                try:
                    latest = store.read()
                    sync_preferences(dict(patch_auto_fix=read_auto_fix(latest, self.current_config),
                                          developer_oscam_git_sync=latest.get("developer_oscam_git_sync") is True))
                except (OSError, RuntimeError, ValueError):
                    sync_preferences(dict(patch_auto_fix=False, developer_oscam_git_sync=False))
                controller.update_visibility()
                show_warning(self, title, message(self.LANG, "automation_changed"))
            else:
                show_warning(self, title, error)
            return
        sync_preferences(settings)
        controller.configuration_changed()
        self.append_info(self.info_text, saved, "info")
        if controller.verified and not controller.developer_enabled():
            self.append_info(self.info_text, controller.developer_disabled_text(), "info")

        if build_requested:
            self.start_verified_patch()

    def confirm_oscam_git_sync(self):
        controller = getattr(self, "oscam_git_sync", None)
        if controller is not None:
            controller.confirm()

    def closeEvent(self, event):
        self._stop_revision_blink()
        if not self._shutdown.allow_close():
            event.ignore()
            return
        manager = getattr(self, "sound_manager", None)
        if manager and not getattr(self, "is_closing", False) and not getattr(self, "_update_restarting", False):
            if getattr(self, "_closing_cue", False):
                event.ignore()
                return
            if manager.enabled and manager.volume and not getattr(self, "_cue_done", False):
                self._closing_cue = True
                event.ignore()
                self.setEnabled(False)
                def complete_close():
                    self._closing_cue = False
                    self._cue_done = True
                    QTimer.singleShot(0, self.close)
                manager.finish_with_exit(complete_close)
                return
        controller = getattr(self, "oscam_git_sync", None)
        if controller is not None:
            controller.close()
        self._save_window_state()
        super().closeEvent(event)


    def _check_build_achievement_logs(self):
        """Zählt neue erfolgreiche SimpleBuild-Läufe genau einmal."""
        import os
        import re

        log_dir = getattr(self, "build_log_dir", None)
        if not log_dir or not os.path.isdir(log_dir):
            return

        seen = getattr(self, "_achievement_seen_build_logs", set())
        try:
            filenames = os.listdir(log_dir)
        except OSError as exc:
            print(f"[ACHIEVEMENT] Build-Logs nicht lesbar: {exc}")
            return

        for filename in filenames:
            if not filename.lower().endswith(".log"):
                continue

            log_path = os.path.abspath(os.path.join(log_dir, filename))
            if log_path in seen:
                continue

            try:
                with open(log_path, "r", encoding="utf-8", errors="replace") as handle:
                    handle.seek(0, os.SEEK_END)
                    size = handle.tell()
                    handle.seek(max(0, size - 16384), os.SEEK_SET)
                    tail = handle.read()

                match = re.search(r"SIMPLEBUILD_FINISHED:exit=(-?\d+)", tail)
                if not match:
                    continue

                seen.add(log_path)
                if int(match.group(1)) == 0:
                    try:
                        from achievement_system import record_event
                        record_event("build_success", filename)
                        print(f"[ACHIEVEMENT] Erfolgreicher Build gezählt: {filename}")
                    except Exception as exc:
                        print(f"[ACHIEVEMENT] Registrierung fehlgeschlagen: {exc}")

            except OSError as exc:
                print(f"[ACHIEVEMENT] Logdatei nicht lesbar ({filename}): {exc}")

        self._achievement_seen_build_logs = seen







    
    

    
  



    

    
    


    # ======= HIER EINSETZEN =======


    








    # 🔹 HIER EINSETZEN 🔹




    # ---------------------
        # hier später:
        # - git pull
        # - zip download + entpacken
        # - oder installer starten



    





    # ===================== ZIP PATCH =====================





    
    





        # ---------------------
        # PLUGIN UPDATE
        # ---------------------





    # ---------------------
    # UPDATE CHECK
    # ---------------------
        # =====================
        # INIT UI
        # =====================

    def init_ui(self):
        from PyQt6.QtWidgets import (
            QVBoxLayout,
            QHBoxLayout,
            QGridLayout,
            QLabel,
            QPushButton,
            QWidget,
            QTextEdit,
            QComboBox,
            QSpinBox,
            QProgressBar,
            QApplication,
            QFrame,
            QFileDialog,
        )
        from PyQt6.QtWidgets import QStyle, QSizePolicy
        from PyQt6.QtGui import QPixmap, QFont
        from PyQt6.QtCore import Qt, QSize, QTimer, QDateTime

        import subprocess
        import os
        import requests

        # ---------------------------------------------------------
        # 1. Grundwerte & Hauptlayout
        # ---------------------------------------------------------
        screen = QApplication.primaryScreen()
        screen_height = (
            screen.availableGeometry().height() if screen else 9999
        )
        hd_mode = screen_height <= 800
        compact_fhd = screen_height <= 1100

        self.UI_BUTTON_H = self._responsive_button_height()
        self.UI_BADGE_H = 34 if hd_mode else 40 if compact_fhd else 50
        self.UI_PROGRESS_H = 16 if hd_mode else 20 if compact_fhd else 25
        self.UI_STATUS_H = 32 if hd_mode else 38 if compact_fhd else 50
        self.B_HEIGHT = self.UI_BUTTON_H
        self.UI_RADIUS = 10

        B_HEIGHT = self.UI_BUTTON_H
        B_WIDTH = 300
        CONTROL_HEIGHT = self.UI_BUTTON_H
        self.BUTTON_HEIGHT = self.UI_BUTTON_H

        self.main_content = QWidget()
        scroll_area = ControlScrollArea(self)
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        scroll_area.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Ignored)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.main_scroll = scroll_area

        window_layout = QVBoxLayout(self)
        window_layout.setContentsMargins(0, 0, 0, 0)
        window_layout.setSizeConstraint(QLayout.SizeConstraint.SetNoConstraint)
        window_layout.addWidget(scroll_area)
        self.setMinimumSize(self.minimum_frame.boundedTo(usable_size(self.screen().availableGeometry())))

        main_layout = QVBoxLayout(self.main_content)
        scroll_area.setWidget(self.main_content)
        main_layout.setSpacing(2 if hd_mode else 4 if compact_fhd else 9)
        main_layout.setContentsMargins(
            5 if hd_mode else 8 if compact_fhd else 12,
            3 if hd_mode else 6 if compact_fhd else 10,
            5 if hd_mode else 8 if compact_fhd else 12,
            5 if hd_mode else 8 if compact_fhd else 14,
        )
        self.setStyleSheet("""
            QWidget { background-color: #10141d; color: #e8f1ff; }
            QGroupBox {
                background-color: #171d29;
                border: 1px solid #29384b;
                border-radius: 12px;
                margin-top: 13px;
                padding: 10px 8px 8px 8px;
                font-weight: 800;
                color: #35e6ff;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 14px;
                padding: 0 8px;
                color: #35e6ff;
                letter-spacing: 1px;
            }
            QToolTip {
                background: #111827; color: #f2f7ff;
                border: 1px solid #35e6ff; padding: 7px; border-radius: 6px;
            }
        """)
        self.create_buttons()
        
        # =========================================================
        # HEADER-BEREICH (STEAM / DISCORD CLEAN)
        # =========================================================

        header_widget = QFrame()
        self.header_widget = header_widget
        header_widget.setMinimumHeight(85 if hd_mode else 105 if compact_fhd else 160)
        header_widget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        header_widget.setStyleSheet(
            """
            QFrame {
                background-color: #2F2F2F;
                border: 1px solid #444;
                border-radius: 10px;
            }
            QLabel {
                background-color: transparent;
                border: none;
                font-weight: bold;
            }
            QPushButton {
                color: #EAFF00 !important;
                background-color: #3d3d3d;
                border: 1px solid #555;
                border-radius: 8px;
                padding: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #4d4d4d;
                border: 1px solid #EAFF00;
                color: white !important;
            }
        """
        )

        header_layout = QHBoxLayout(header_widget)
        self.header_layout = header_layout
        header_layout.setContentsMargins(8, 6, 0, 6)
        header_layout.setSpacing(6)
        header_layout.setAlignment(Qt.AlignmentFlag.AlignVCenter)


        # =========================================================
        # LEFT SECTION
        # =========================================================

        left_header_container = QWidget()
        left_header_layout = QHBoxLayout(left_header_container)
        self.left_header_layout = left_header_layout
        left_header_layout.setContentsMargins(4, 0, 0, 0)
        left_header_layout.setSpacing(8)
        left_header_layout.setAlignment(Qt.AlignmentFlag.AlignVCenter)


        # --- INFO BUTTON ---
        self.info_button = icon_button('info')
        self.info_button.setMinimumSize(30, 30) if hd_mode else self.info_button.setMinimumSize(36, 36)
        self.info_button.setSizePolicy(
            QSizePolicy.Policy.Minimum,
            QSizePolicy.Policy.Fixed
        )

        self.info_button.setIconSize(QSize(22, 22) if hd_mode else QSize(28, 28))
        self.info_button.setCursor(Qt.CursorShape.PointingHandCursor)

        self.info_button.setToolTip(
            self.TEXT.get("info_tooltip", "Info / Help")
        )
        self.info_button.setToolTipDuration(10000)

        # Klick öffnet das Info-Fenster
        self.info_button.clicked.connect(self.show_info)

        left_header_layout.addWidget(self.info_button)


        # =========================================================
        # CLOCK + DATE (WICHTIG: VBOX = UNTEREINANDER)
        # =========================================================

        time_date_container = QWidget()
        time_date_layout = QVBoxLayout(time_date_container)
        time_date_layout.setContentsMargins(0, 0, 0, 0)
        time_date_layout.setSpacing(1)
        time_date_layout.setAlignment(Qt.AlignmentFlag.AlignVCenter)

        bold_font_time = QFont("Segoe UI", 8, QFont.Weight.Bold)
        bold_font_date = QFont("Segoe UI", 8, QFont.Weight.Bold)

        # --- CLOCK ---
        self.digital_clock = QLabel("--:--:--")
        self.digital_clock.setFont(bold_font_time)
        self.digital_clock.setStyleSheet("color: red;")
        time_date_layout.addWidget(self.digital_clock, alignment=Qt.AlignmentFlag.AlignLeft)

        # --- DATE ---
        self.date_label = QLabel("--.--.----")
        self.date_label.setFont(bold_font_date)
        self.date_label.setStyleSheet("color: orange; background: transparent;")
        time_date_layout.addWidget(self.date_label, alignment=Qt.AlignmentFlag.AlignLeft)


        
        # =========================================================
        # BUTTON CARD + S3 REPOSITORY-AUSWAHL
        # =========================================================

        btn_card = QWidget()
        btn_card_layout = QVBoxLayout(btn_card)
        btn_card_layout.setContentsMargins(0, 0, 0, 0)
        btn_card_layout.setSpacing(6)
        btn_card_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        s3_s4_h_layout = QHBoxLayout()
        s3_s4_h_layout.setSpacing(8)
        s3_s4_h_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        for _install_btn in (self.btn_s3, self.btn_s4, self.btn_ncam):
            _install_btn.setMinimumSize(105, 45)
            if _install_btn is not self.btn_ncam:
                _install_btn.setMaximumWidth(260)
            _install_btn.setSizePolicy(
                QSizePolicy.Policy.Preferred,
                QSizePolicy.Policy.Fixed,
            )

        s3_s4_h_layout.addWidget(self.btn_s3)
        s3_s4_h_layout.addWidget(self.btn_s4)
        btn_card_layout.addLayout(s3_s4_h_layout)

        btn_card_layout.addWidget(self.btn_ncam)

        # ---------------------------------------------------------
        # S3 GIT-REPOSITORY AUSWÄHLEN
        # ---------------------------------------------------------
        self.s3_repository_options = {
            "S3 Simplebuild (Original)": "https://github.com/gorgone/s3_releases.git",
            "S3 Simplebuild speeddy005": "https://github.com/speedy005/speedy005-S3-Simplebuild.git",
        }

        # Konfiguration laden, sofern noch nicht vorhanden.
        if not isinstance(getattr(self, "current_config", None), dict):
            self.current_config = {}

        self.cfg = self.current_config

        saved_repo_name = self.current_config.get(
            "s3_repository_name",
            "S3 Simplebuild (Original)",
        )

        if saved_repo_name == "S3 Simplebuild":
            saved_repo_name = "S3 Simplebuild speeddy005"
        if saved_repo_name not in self.s3_repository_options:
            saved_repo_name = "S3 Simplebuild (Original)"

        self.selected_s3_repository = saved_repo_name

        self.s3_repo_label = QLabel(_main_gui_text(getattr(self, "LANG", "de"), "s3_git_source_label"))
        self.s3_repo_label.setAlignment(
            Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft
        )
        self.s3_repo_label.setStyleSheet(
            "color: #EAFF00; background: transparent; "
            "font-weight: bold; border: none;"
        )

        self.s3_repo_combo = QComboBox()
        self.s3_repo_combo.setObjectName("s3RepositoryCombo")
        self.s3_repo_combo.addItems(
            list(self.s3_repository_options.keys())
        )
        self.s3_repo_combo.setCurrentText(saved_repo_name)
        self.s3_repo_combo.setMinimumWidth(230)
        self.s3_repo_combo.setMinimumHeight(34)
        self.s3_repo_combo.setToolTip(
            self.TEXT.get(
                "s3_repo_combo_tooltip",
                "Select the repository used for S3 installation.",
            )
        )
        self.s3_repo_combo.setStyleSheet("""
            QComboBox {
                color: #EAFF00;
                background-color: #252525;
                border: 1px solid #666;
                border-radius: 6px;
                padding: 5px 8px;
                font-weight: bold;
            }
            QComboBox:hover {
                border: 1px solid #EAFF00;
            }
            QComboBox QAbstractItemView {
                color: #EAFF00;
                background-color: #252525;
                selection-background-color: #444;
                selection-color: white;
            }
        """)

        s3_repo_row = QHBoxLayout()
        s3_repo_row.setContentsMargins(0, 0, 0, 0)
        s3_repo_row.setSpacing(6)
        s3_repo_row.addWidget(self.s3_repo_label)
        s3_repo_row.addWidget(self.s3_repo_combo, 1)

        # Die Git-Quelle wird erst nach Auswahl des Installationspfads abgefragt.
        # Deshalb wird die ComboBox nicht unter den drei Hauptbuttons angezeigt.

        # Nur verbinden, nicht zusätzlich den S3-Button verdrahten.
        self.s3_repo_combo.currentTextChanged.connect(
            self.on_s3_repository_changed
        )

        # =========================================================
        # LEFT BUILD (ORDER WICHTIG!)
        # =========================================================

        left_header_layout.addWidget(time_date_container)
        left_header_layout.addWidget(btn_card)



        # =========================================================
        #         FINAL HEADER ASSEMBLY
        # =========================================================

        # LEFT-HEADER wird erst beim finalen Layout einmalig eingefügt.

        # =========================================================
        # SIGNALS (UNCHANGED)
        # =========================================================

        self.btn_s3.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.btn_s3.customContextMenuRequested.connect(self.select_s3_path_manually)
        self.btn_s3.clicked.connect(self.start_s3_install)

        self.btn_s4.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.btn_s4.customContextMenuRequested.connect(self.select_s4_path_manually)
        self.btn_s4.clicked.connect(self.start_s4_install)

        self.btn_ncam.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.btn_ncam.customContextMenuRequested.connect(self.select_ncam_path_manually)
        self.btn_ncam.clicked.connect(self.start_ncam_install)


        # =========================================================
        # FINAL HEADER ATTACH
        # =========================================================

        header_layout.addWidget(left_header_container, 0)
        #header_layout.addStretch(1)
        # --- MIDDLE: Logo (responsive) ---
        self.logo_label = QLabel()
        self.logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.logo_label.setMinimumSize(0, 0)
        self.logo_label.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )

        header_layout.addWidget(self.logo_label, 1)


        self.original_pixmap = None

        try:
            from receiver_dialog import current_banner
            pixmap = current_banner(self)
            if not pixmap.isNull():
                self.original_pixmap = pixmap
                QTimer.singleShot(0, self._fit_header_logo)
            else:
                raise ValueError(_main_gui_text(getattr(self, "LANG", "de"), "logo_load_error"))

        except Exception as exc:
            self.logo_label.setText("OSCAM TOOLKIT")
            self.logo_label.setStyleSheet(
                "color: white; font-size: 18px;"
            )
            self.original_pixmap = None
            print(f"{_main_gui_text(getattr(self, 'LANG', 'de'), 'logo_load_error')}: {exc}")



        # --- RIGHT: Log-Button + Version & Autor (OPTIMIERT) ---
        right_header_container = QWidget()
        right_header_layout = QHBoxLayout(right_header_container)
        self.right_header_layout = right_header_layout
        right_header_layout.setContentsMargins(0, 0, 0, 0)
        right_header_layout.setSpacing(8)
        right_header_layout.setAlignment(
            Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight
        )

        # --- INSTALLATION / PATCH-BEREICH ZWISCHEN LABEL/LOG ---
        lang = getattr(self, "LANG", "de").lower()
        # Zwei Spalten: links die Patch-Ordner, rechts die Patch-Kopieraktionen.
        install_path_container = QWidget()
        install_path_layout = QHBoxLayout(install_path_container)
        install_path_layout.setContentsMargins(0, 0, 0, 0)
        install_path_layout.setSpacing(3)
        # Patch-Buttons oben bündig mit "Log speichern" / "Musik einschalten"
        install_path_layout.setAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop
        )

        path_button_column = QWidget()
        path_button_layout = QVBoxLayout(path_button_column)
        path_button_layout.setContentsMargins(0, 0, 0, 0)
        path_button_layout.setSpacing(3)
        path_button_layout.setAlignment(
            Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop
        )

        patch_button_column = QWidget()
        patch_button_layout = QVBoxLayout(patch_button_column)
        patch_button_layout.setContentsMargins(0, 0, 0, 0)
        patch_button_layout.setSpacing(3)
        patch_button_layout.setAlignment(
            Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop
        )

        self.header_btn_s3_ncam = icon_button('open', self.TEXT.get("patch_folder_s3_ncam", "S3-NCam-Bonecrew-Pfad"))
        self.header_btn_s3_ncam.setMinimumSize(240, 50)
        self.header_btn_s3_ncam.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        self.header_btn_s3_ncam.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        self.header_btn_s3_ncam.setToolTip(
            self.TEXT.get("patch_folder_s3_ncam_tooltip", "S3-NCam-Bonecrew-Pfad wählen")
        )
        self.header_btn_s3_ncam.clicked.connect(self.select_ncam_patch_path_manually)
        path_button_layout.addWidget(self.header_btn_s3_ncam)

        # Player direkt unter dem S3-Patch-Pfad platzieren.
        self.music_player_button = icon_button('music', self.TEXT.get("music_player_button", "🎚 Open Player"))
        self.music_player_button.setMinimumSize(240, 50)
        self.music_player_button.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        self.music_player_button.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        self.music_player_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.music_player_button.setToolTip(
            self.TEXT.get("music_player_tooltip", "Open the separate Cyber Music Player")
        )
        self.music_player_button.clicked.connect(self.open_external_music_player)
        self._music_player_window = None
        

        self.header_btn_s4 = icon_button('open', self.TEXT.get("patch_folder_s4", "S4-Pfad"))
        self.header_btn_s4.setMinimumSize(240, 50)
        self.header_btn_s4.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        self.header_btn_s4.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        self.header_btn_s4.setToolTip(
            self.TEXT.get("patch_folder_s4_tooltip", "S4-Pfad wählen")
        )
        self.header_btn_s4.clicked.connect(self.select_s4_patch_path_manually)
        path_button_layout.addWidget(self.header_btn_s4)
        path_button_layout.addWidget(self.music_player_button)
        # Die beiden Patch-Kopieraktionen ebenfalls untereinander.
        self.header_btn_patch_ncam = icon_button('copy', self.TEXT.get("patch_copy_s3_ncam", "Patch → S3-NCam"))
        self.header_btn_patch_ncam.setMinimumSize(240, 50)
        self.header_btn_patch_ncam.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        self.header_btn_patch_ncam.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        self.header_btn_patch_ncam.setToolTip(
            self.TEXT.get("patch_copy_s3_ncam_tooltip", "Copies oscam-emu.patch to the configured S3-NCam-Bonecrew patch folder.")
        )
        self.header_btn_patch_ncam.clicked.connect(
            lambda checked=False: self.copy_patch_to_target("ncam")
        )
        patch_button_layout.addWidget(self.header_btn_patch_ncam)

        self.header_btn_patch_s4 = icon_button('copy', self.TEXT.get("patch_copy_s4", "Patch → S4"))
        self.header_btn_patch_s4.setMinimumSize(240, 50)
        self.header_btn_patch_s4.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        self.header_btn_patch_s4.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        self.header_btn_patch_s4.setToolTip(
            self.TEXT.get("patch_copy_s4_tooltip", "Copies oscam-emu.patch to the configured S4 patch folder.")
        )
        self.header_btn_patch_s4.clicked.connect(
            lambda checked=False: self.copy_patch_to_target("s4")
        )
        patch_button_layout.addWidget(self.header_btn_patch_s4)

        # --- WETTERBUTTON ---
        self.weather_button = icon_button('sun', 
            self.TEXT.get("weather_button", "🌤 Show weather")
        )
        self.weather_button.setMinimumSize(240, 50)
        self.weather_button.setSizePolicy(
            QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed
        )
        self.weather_button.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        self.weather_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.weather_button.setToolTip(
            self.TEXT.get("weather_tooltip", "Show current weather and 5-day forecast")
        )
        self.weather_button.clicked.connect(
            lambda checked=False: open_weather_window(self)
        )
        patch_button_layout.addWidget(self.weather_button)

        install_path_layout.addWidget(path_button_column)
        install_path_layout.addWidget(patch_button_column)

        
        # ---------------------------------------------------------
        # HEADER-AKTIONEN
        # Log speichern | Stats
        # Oscam Git URL leicht nach links versetzt darunter
        # ---------------------------------------------------------

        header_actions_container = QWidget()
        header_actions_layout = QGridLayout(header_actions_container)
        header_actions_layout.setContentsMargins(0, 0, 0, 0)
        header_actions_layout.setHorizontalSpacing(3)
        header_actions_layout.setVerticalSpacing(3)
        header_actions_layout.setAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop
        )

        # Einheitlicher Stil für ALLE Aktionsbuttons
        action_button_style = """
            QPushButton {
                color: #EAFF00;
                background-color: #3d3d3d;
                border: 1px solid #555;
                border-radius: 7px;
                padding: 2px 8px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #4d4d4d;
                border: 1px solid #EAFF00;
                color: white;
            }
            QPushButton:pressed {
                background-color: #222;
                border: 1px solid white;
            }
        """

        # Stil erst nach Definition anwenden (verhindert UnboundLocalError).
        self.music_player_button.setStyleSheet(action_button_style)

        # --- LOG SPEICHERN ---
        log_text = self.TEXT.get("log_button", "💾 Save Log")

        self.log_button = icon_button('save', log_text)
        self.log_button.setMinimumSize(120, 50)
        self.log_button.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        self.log_button.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        self.log_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.log_button.setToolTip(
            self.TEXT.get("log_tooltip", "Saves the current log output to a file.")
        )
        self.log_button.setStyleSheet(action_button_style)

        if hasattr(self, "export_log"):
            self.log_button.clicked.connect(self.export_log)

        # Musik-Einstellungen dauerhaft speichern (Titel und Wiedergabestatus).
        self._music_settings = QSettings("speedy005", "OSCamPatchManager")

        # --- HINTERGRUNDMUSIK (sounds-Ordner im Tool-Verzeichnis) ---
        self.music_button = icon_button('music', 
            self.TEXT.get("music_button", "🎵 Music on")
        )
        self.music_button.setCheckable(True)
        self.music_button.setMinimumSize(120, 50)
        self.music_button.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        self.music_button.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        self.music_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.music_button.setStyleSheet(action_button_style)

        # Log- und Musikbutton immer exakt gleich groß halten.
        self.log_button.setFixedSize(240, 50)
        self.music_button.setFixedSize(240, 50)

        self.music_button.setToolTip(
            self.TEXT.get("music_tooltip", "Toggle background music from the sounds folder.")
        )
        # Erst alle Musik-Attribute und die Titelauswahl initialisieren.
        # Das Wiederherstellen von "playing" kann toggled direkt auslösen.
        self._background_music_files = []
        self._background_music_player = None
        self._background_music_output = None
        self.music_title_combo = QComboBox()
        self.music_title_combo.setMinimumWidth(200)
        self.music_title_combo.setMaximumWidth(240)
        self.music_title_combo.setToolTip(
            self.TEXT.get("music_title_tooltip", "Choose a music track")
        )
        self.music_title_combo.setStyleSheet(
            "QComboBox { padding: 5px 8px; border-radius: 6px; }"
        )
        self.music_title_combo.currentIndexChanged.connect(self.on_background_music_selection_changed)
        self._refresh_background_music_titles()

        # Gespeicherten Titel und Wiedergabestatus laden.
        saved_playing = music_autostart(self._music_settings)
        saved_resume_track = saved_track_path(
            self._music_settings.value("music_player/resume_track", ""), self._background_music_files
        )
        # Keep the saved mode (including random) distinct from the last media file.
        selected = self.music_title_combo.currentData()
        if (not saved_playing or saved_resume_track not in self._background_music_files
                or selected not in ("__random__", saved_resume_track)):
            saved_resume_track = ""
        self._background_music_initial_track = saved_resume_track

        self._background_music_restore_track = saved_resume_track
        try:
            self._background_music_restore_position = max(
                0, int(self._music_settings.value("music_player/resume_position", 0))
            )
        except (TypeError, ValueError):
            self._background_music_restore_position = 0

        self._background_music_restore_attempts = 0
        self._background_music_restore_pending = bool(
            saved_playing
            and saved_resume_track
            and self._background_music_restore_position > 0
        )

        self.music_button.toggled.connect(self.toggle_background_music)
        self._restoring_background_music = True
        try:
            self.music_button.setChecked(saved_playing)
        finally:
            self._restoring_background_music = False

        # Speichern unabhängig vom geöffneten NEON-BEAST-Fenster.
        from PyQt6.QtCore import QTimer
        from PyQt6.QtWidgets import QApplication

        self._background_music_save_timer = QTimer(self)
        self._background_music_save_timer.setInterval(2000)
        self._background_music_save_timer.timeout.connect(
            self._save_background_music_state
        )
        self._background_music_save_timer.start()

        app = QApplication.instance()
        if app is not None:
            app.aboutToQuit.connect(self._shutdown_background_music)

        if self._background_music_restore_pending:
            QTimer.singleShot(700, self._retry_background_music_restore)

        # --- STATS ---
        self.telemetry_cb = icon_button('chart', self.TEXT.get("stats_checkbox", "Stats"))
        self.telemetry_cb.setCheckable(True)
        self.telemetry_cb.setMinimumSize(58, 32)
        self.telemetry_cb.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        self.telemetry_cb.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        self.telemetry_cb.setChecked(
            bool(get_setting("allow_telemetry", True))
        )
        self.telemetry_cb.setCursor(Qt.CursorShape.PointingHandCursor)
        self.telemetry_cb.setToolTip(
            self.TEXT.get("stats_tooltip", "Allow/disallow anonymous usage statistics (Hit-Counter).")
        )
        self.telemetry_cb.setAccessibleName(
            self.TEXT.get(
                "stats_accessible_name",
                "Enable or disable statistics",
            )
        )
        self.telemetry_cb.setStyleSheet(action_button_style)
        self.telemetry_cb.toggled.connect(self.on_telemetry_changed)

        # --- OSCAM-GIT-URL ---
        self.oscam_source_button = icon_button('branch', 
            self.TEXT.get("oscam_source_button", "OSCam Git URL")
        )
        self.oscam_source_button.setFixedHeight(45)
        self.oscam_source_button.setFont(
            QFont("Segoe UI", 8, QFont.Weight.Bold)
        )
        self.oscam_source_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )
        self.oscam_source_button.setToolTip(
            self.TEXT.get("oscam_source_tooltip", "Choose source for Create Patch and OSCam-Emu-Git Patch")
        )
        self.oscam_source_button.setStyleSheet(action_button_style)
        self.oscam_source_button.clicked.connect(self.choose_oscam_source)

        # --- OBERE REIHE ---
        header_actions_layout.addWidget(self.log_button, 0, 0, 1, 2) 

        # Musikbutton direkt unter "Log speichern".
        header_actions_layout.addWidget(self.music_button, 1, 0, 1, 2)
        header_actions_layout.addWidget(
            self.music_title_combo, 2, 0, 1, 1,
            alignment=Qt.AlignmentFlag.AlignCenter
        )
        header_actions_layout.addWidget(
            self.oscam_source_button, 2, 1, 1, 1,
            alignment=Qt.AlignmentFlag.AlignCenter
        )

        # Aktionsblock rechts neben den Patch-Kopierbuttons einsetzen.
        install_path_layout.addWidget(header_actions_container)


        # Kompakte, zum bestehenden Header passende Optik.
        for _btn in (
            self.header_btn_s3_ncam,
            self.header_btn_s4,
            self.header_btn_patch_ncam,
            self.header_btn_patch_s4,
        ):
            _btn.setMinimumWidth(0)
            _btn.setCursor(Qt.CursorShape.PointingHandCursor)
            _btn.setStyleSheet("""
                QPushButton {
                    color: #EAFF00;
                    background-color: #3d3d3d;
                    border: 1px solid #555;
                    border-radius: 7px;
                    padding: 2px 8px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #4d4d4d;
                    border: 1px solid #EAFF00;
                    color: white;
                }
                QPushButton:pressed {
                    background-color: #222;
                    border: 1px solid white;
                }
            """)

        # Die Installations-/Patch-Aktionen sind Teil des rechten Header-Bereichs;
        # das Logo bleibt dadurch mittig zwischen linker und rechter Seite.

        # Fonts definieren, BEVOR sie benutzt werden (löst NameError)
        bold_font_header = QFont("Segoe UI", 25, QFont.Weight.Bold)
        bold_font_version = QFont("Segoe UI", 25, QFont.Weight.Bold)

        # Container für die Labels rechts oben
        version_text_container = QWidget()
        version_text_layout = QVBoxLayout(version_text_container)
        version_text_layout.setContentsMargins(8, 0, 8, 0)
        version_text_layout.setSpacing(2)
        version_text_layout.setAlignment(
            Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight
        )

        # Farben und Version holen
        current_diff_colors = getattr(self, "current_diff_colors", {"fg": "#FF0000"})
        text_color = current_diff_colors.get("fg", "#EAFF00")
        app_v = APP_VERSION

        # Das Haupt-Versionslabel (Das farbige)
        # WICHTIG: Wir weisen es self.version_label zu, damit es später aktualisierbar ist
        self.version_label = QLabel(f"v{app_v}")
        self.version_label.setFont(bold_font_version)
        self.version_label.setStyleSheet(
            f"color: {text_color}; background: transparent; margin-bottom: 5px;"
        )

        # Autor Label (Blau im Screenshot)
        self.by_label = QLabel("by speedy005")
        self.by_label.setFont(QFont("Segoe UI", 20, QFont.Weight.Bold))
        self.by_label.setStyleSheet("color: #0055ff; background: transparent;")

        # In den kleinen Container packen
        version_text_layout.addWidget(self.version_label)
        version_text_layout.addWidget(self.by_label)

        # Installations-/Patch-Buttons rechts neben dem mittigen Banner.
        # Version, Stats und "by speedy005" bleiben ganz rechts.
        right_header_layout.addWidget(install_path_container)
        right_header_layout.setSpacing(4)

        # Versionsanzeige etwas nach rechts verschieben
        right_header_layout.addSpacing(40)

        right_header_layout.addWidget(version_text_container)

        self.telemetry_cb.setSizePolicy(
            QSizePolicy.Policy.Fixed,
            QSizePolicy.Policy.Fixed
        )
        right_header_layout.addWidget(
            self.telemetry_cb,
            0,
            Qt.AlignmentFlag.AlignTop
        )

        # Zum Haupt-Header hinzufügen
        header_layout.addWidget(right_header_container, 0)

        main_layout.addWidget(header_widget)
        from seasonal import install_strip
        install_strip(self, main_layout)
        self._schedule_header_fit()
        # Theme-Farben und Tooltips werden zentral anhand der aktuellen Sprache
        # und des ausgewählten Farbschemas gesetzt.
        self.apply_global_button_style()

        # ---------------------------------------------------------
        # INFO + PROGRESS
        # ---------------------------------------------------------
        # Große Live-Konsole als visueller Mittelpunkt der Oberfläche
        console_panel = QGroupBox(self.TEXT.get("console_panel_title", "LIVE SYSTEM CONSOLE / STATUS & LOGS"))
        self.console_panel = console_panel
        console_layout = QVBoxLayout(console_panel)
        console_layout.setContentsMargins(6, 5, 6, 5)
        console_layout.setSpacing(3)
        # Reuse the initial console so early stdout/stderr survive layout setup.
        self.info_text.setObjectName("liveConsole")
        self._log_contrast = LiveLogContrast(self.info_text)
        self.info_text.setReadOnly(True)
        self.info_text.setMinimumHeight(0)
        self.info_text.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.info_text.setFont(QFont("Consolas", 11))
        self.info_text.setStyleSheet("""
            QTextEdit#liveConsole {
                background-color: #080c12; color: #b9f7ff;
                border: 1px solid #24465a; border-radius: 9px;
                padding: 10px; selection-background-color: #176b80;
            }
        """)
        # Flexible toolbar: one row when the available width permits it.
        console_tools = FlowLayout(margin=0, spacing=8)

        copy_log_button = icon_button('copy', self.TEXT.get("copy_log_button", "COPY LOG"))
        copy_log_button.setToolTip(
            self.TEXT.get("copy_log_tooltip", "Copy all visible console output to the clipboard")
        )
        def copy_visible_console():
            """Kopiert ausschließlich den aktuell sichtbaren Konsoleninhalt."""
            try:
                QApplication.clipboard().setText(self.info_text.toPlainText())
            except Exception as exc:
                self.append_info(
                    self.info_text,
                    self.TEXT.get(
                        "console_copy_error", "Copy failed: {error}"
                    ).format(error=exc),
                    "error",
                )

        copy_log_button.clicked.connect(copy_visible_console)
        self.copy_log_button = copy_log_button

        analyze_build_logs_button = icon_button('search', self.TEXT.get("analyze_build_logs_button", "ANALYZE BUILD LOG"))
        analyze_build_logs_button.setToolTip(
            self.TEXT.get("analyze_build_logs_tooltip", "Check the newest build log for common errors and warnings")
        )
        analyze_build_logs_button.clicked.connect(self.analyze_latest_build_log)
        self.analyze_build_logs_button = analyze_build_logs_button

        diagnostics_button = icon_button('settings', self.TEXT.get("diagnostics_button", "SYSTEM DIAGNOSTICS"))
        diagnostics_button.setToolTip(
            self.TEXT.get("diagnostics_tooltip", "Check system, tool directories and existing build logs; does not start a build")
        )
        diagnostics_button.clicked.connect(self.open_diagnostics_dialog)
        self.diagnostics_button = diagnostics_button

        log_history_button = icon_button('clock', self.TEXT.get("log_history_button", "BUILD LOG HISTORY"))
        log_history_button.setToolTip(
            self.TEXT.get("log_history_tooltip", "Compare all build logs by status, time and error indicators")
        )
        log_history_button.clicked.connect(self.open_build_log_history)
        self.log_history_button = log_history_button

        clear_console_button = icon_button('trash', self.TEXT.get("clear_console_button", "CLEAR CONSOLE"))
        clear_console_button.setToolTip(
            self.TEXT.get("clear_console_tooltip", "Clear only the visible console output; log files remain unchanged")
        )
        clear_console_button.clicked.connect(self.info_text.clear)
        self.clear_console_button = clear_console_button

        cyber_center_button = icon_button('chip', self.TEXT.get("cyber_center_button", "OSCAM CONTROL CENTER"))
        cyber_center_button.setToolTip(
            self.TEXT.get("cyber_center_tooltip", "Central hub for all OSCam Control Center features")
        )
        cyber_center_button.clicked.connect(
            lambda checked=False: _open_cyber_center(self)
        )
        self.cyber_center_button = cyber_center_button

        patch_diff_button = icon_button('compare', 
            self.TEXT.get("patch_diff_button", "COMPARE PATCHES")
        )
        patch_diff_button.setToolTip(
            self.TEXT.get("patch_diff_tooltip", "Compare two patch files or Git commits")
        )
        patch_diff_button.clicked.connect(
            lambda checked=False: _open_patch_diff_viewer(self)
        )
        self.patch_diff_button = patch_diff_button

        achievement_button = icon_button('award', 
            self.TEXT.get("achievement_button", "🏆 ACHIEVEMENTS")
        )
        achievement_button.setToolTip(
            self.TEXT.get("achievement_tooltip", "View your OSCam achievements and progress")
        )
        achievement_button.clicked.connect(
            lambda checked=False: _open_achievement_system(self)
        )
        self.achievement_button = achievement_button

        help_caption, _, help_tooltip, *_ = help_labels(self.LANG)
        self.help_button = icon_button("help", help_caption)
        self.help_button.setToolTip(help_tooltip)
        self.help_button.clicked.connect(
            lambda checked=False: show_help_center(self, APP_VERSION, current_diff_colors)
        )

        tool_buttons = (
            copy_log_button,
            analyze_build_logs_button,
            diagnostics_button,
            log_history_button,
            clear_console_button,
            cyber_center_button,
            patch_diff_button,
            achievement_button,
            self.help_button,
        )

        self.console_buttons = tool_buttons
        for tool_button in tool_buttons:
            tool_font = tool_button.font()
            tool_font.setPointSizeF(10.0)
            tool_font.setBold(True)
            tool_button.setFont(tool_font)

            tool_button.setMinimumHeight(30)
            tool_button.setSizePolicy(
                QSizePolicy.Policy.MinimumExpanding,
                QSizePolicy.Policy.Fixed
            )

            # Automatische natürliche Breite inklusive echtem Qt-Icon.
            tool_button.ensurePolished()
            tool_button.adjustSize()

        # Treat the last four tools as one indivisible layout item. On
        # narrower windows the entire group wraps, never just its last buttons.
        for tool_button in tool_buttons[:5]:
            tool_button.setParent(console_panel)
            console_tools.addWidget(tool_button)

        console_group = QWidget(console_panel)
        console_group._flow_weight = len(tool_buttons[5:])
        console_group.setSizePolicy(QSizePolicy.Policy.MinimumExpanding, QSizePolicy.Policy.Fixed)
        console_group_layout = QHBoxLayout(console_group)
        console_group_layout.setContentsMargins(0, 0, 0, 0)
        console_group_layout.setSpacing(8)
        for tool_button in tool_buttons[5:]:
            console_group_layout.addWidget(tool_button)
        console_tools.addWidget(console_group)
        console_layout.addLayout(console_tools)
        console_layout.addWidget(self.info_text, 1)
        main_layout.addWidget(console_panel, 20)

        # Auto-Scroll wird beim Hinzufügen neuer Meldungen gesteuert.
        # Kein periodischer Timer: so bleibt die Konsole ruhig, wenn der
        # Benutzer ältere Einträge liest.
        self.scroll_timer = None


        self.progress_bar = RainbowProgressBar()
        self.progress_bar.console = self.info_text
        self.final_label = BuildBanner(self, self.progress_bar)
        self.progress_bar._banner = self.final_label
        self.final_label.setObjectName("final_label")
        self.final_label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.final_label.hide()
        self.progress_bar.setMinimumHeight(self.UI_PROGRESS_H)
        self.progress_bar.setMaximumHeight(45)
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.progress_bar.setStyleSheet(
            """
        QProgressBar {
            border: 1px solid #444;
            border-radius: 8px;
            background-color: #1A1A1A;
            color: white;
            text-align: center;
            font-weight: bold;
            font-size: 14px;
        }
        QProgressBar::chunk {
            background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                              stop:0 #F37804, stop:1 #FFD700);
            border-radius: 8px;
        }
        """
        )
        main_layout.addWidget(self.progress_bar)
        # self.pbar_idle()
        # ---------------------------------------------------------
        # STATUS-BAR (MAXIMALER AUSBAU: GROSSE ANZEIGEN & ZIP)
        # ---------------------------------------------------------
        status_bar_container = QFrame()
        status_bar_container.setMinimumHeight(self.UI_STATUS_H)
        status_bar_container.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        status_bar_container.setStyleSheet(
            "QFrame { background-color: rgba(0,0,0,0.4); border: 1px solid #444; border-radius: 10px; }"
        )

        status_bar_layout = QHBoxLayout(status_bar_container)
        status_bar_layout.setContentsMargins(15, 0, 15, 0)
        status_bar_layout.setSpacing(12)

        # FIX 1: Feste Breite und statische Attribute verhindern das "Zucken" des Textes
        self.status_info_label = QLabel(self.TEXT.get("system_status", "SYSTEM STATUS:"))
        self.status_info_label.setFixedWidth(220)  # Reserviert festen Platz
        self.status_info_label.setAttribute(Qt.WidgetAttribute.WA_StaticContents)
        self.status_info_label.setStyleSheet(
            "color: #FF0000; font-size: 22px; font-weight: bold; border: none; background: transparent;"
        )
        status_bar_layout.addWidget(self.status_info_label)

        # Listen-Trennung für Stabilität
        self.status_leds = []  # Systemstatus mit konfigurierbarem Blinktakt
        self.user_leds = []  # Nur für Slider-Blinken

        tools_to_check = [
            "py",
            "qt6",
            "snd",
            "git",
            "patch",
            "zip",
            "gcc",
            "make",
            "ssl",
            "usb",
        ]
        label_colors = {
            "py": "#3776AB",
            "qt6": "#41CD52",
            "snd": "#FF0000",
            "git": "#2ecc71",
            "patch": "#3498db",
            "zip": "#E24A39",
            "gcc": "#f1c40f",
            "make": "#e67e22",
            "ssl": "#9b59b6",
            "usb": "#1abc9c",
        }

        for tool in tools_to_check:
            exists = False
            display_name = tool.upper()

            # --- SYSTEM CHECK ---
            if tool == "py":
                exists = True
                display_name = f"PY {sys.version_info.major}.{sys.version_info.minor}"
            elif tool == "qt6":
                exists = importlib.util.find_spec("PyQt6") is not None
            elif tool == "snd":
                # Device/tool availability is not a guarantee of audible playback.
                try:
                    from PyQt6.QtMultimedia import QMediaDevices
                    qt_audio = bool(QMediaDevices.audioOutputs())
                except (ImportError, RuntimeError):
                    qt_audio = False
                exists = (
                    qt_audio or any(shutil.which(c) for c in ["paplay", "pw-play", "aplay"])
                    or platform.system() == "Windows"
                )
                display_name = self.TEXT.get("sound", "SOUND")
            elif tool in ["ssl", "usb"]:
                if platform.system() == "Linux" and shutil.which("dpkg"):
                    pkg = "libssl-dev" if tool == "ssl" else "libusb-1.0-0-dev"
                    exists = (
                        subprocess.run(
                            ["dpkg-query", "-W", "-f='${Status}'", pkg],
                            capture_output=True,
                            text=True,
                        ).returncode
                        == 0
                    )
                else:
                    exists = True
            else:
                exists = shutil.which(tool) is not None

            # Tool Container
            t_widget = QWidget()
            # FIX 2: Feste Breite für Container verhindert Layout-Verschiebungen in der Zeile
            t_widget.setMinimumWidth(80)
            t_lay = QHBoxLayout(t_widget)
            t_lay.setContentsMargins(0, 0, 0, 0)
            t_lay.setSpacing(6)

            # SYSTEM LED (Wird nur EINMAL gefärbt)
            led = QLabel()
            led.setFixedSize(16, 16)
            led.tool_exists = exists
            led.base_color = "#27ae60" if exists else "#c0392b"
            led.setStyleSheet(
                f"background-color: {led.base_color}; border-radius: 8px; border: 2px solid #555;"
            )
            led.setCursor(Qt.CursorShape.PointingHandCursor)
            led.mousePressEvent = lambda e, t=tool: self.show_tool_help(t)

            self.status_leds.append(led)

            # Text
            c = label_colors.get(tool, "#FFF")
            lbl = QLabel(display_name)
            if tool == "snd":
                self.sound_status_label = lbl
                lbl.setCursor(Qt.CursorShape.PointingHandCursor)
                lbl.setToolTip(sound_text(self.LANG)[0])
                lbl.mousePressEvent = lambda event: show_sound_test(self)
            lbl.setStyleSheet(
                f"color: {c}; font-size: 20px; font-weight: bold; font-family: 'Segoe UI';"
            )

            t_lay.addWidget(led)
            t_lay.addWidget(lbl)
            status_bar_layout.addWidget(t_widget)

        status_bar_layout.addStretch()

        # ---------------------------------------------------------
        # USER-LED entfernt (Punkt gelöscht)
        self.user_leds = []

        # ---------------------------------------------------------
        # SPEED REGLER
        # ---------------------------------------------------------
        speed_icon = QLabel("⚡")
        speed_icon.setStyleSheet(
            "font-size: 20px; border: none; background: transparent;"
        )
        status_bar_layout.addWidget(speed_icon)

        self.slider_speed = QSlider(Qt.Orientation.Horizontal)
        self.slider_speed.setFixedWidth(110)
        self.slider_speed.setRange(50, 1000)
        self.slider_speed.setInvertedAppearance(True)

        self.slider_speed.setCursor(Qt.CursorShape.PointingHandCursor)
        self.slider_speed.setStyleSheet(
            "QSlider::groove:horizontal { border: 1px solid #666; height: 6px; background: #222; border-radius: 3px; }"
            "QSlider::handle:horizontal { background: #F37804; border: 1px solid #444; width: 14px; height: 14px; margin: -5px 0; border-radius: 7px; }"
        )

        if hasattr(self, "update_blink_speed"):
            self.slider_speed.valueChanged.connect(self.update_blink_speed)

        status_bar_layout.addWidget(self.slider_speed)

        self.lbl_speed_val = QLabel("")
        self.lbl_speed_val.setStyleSheet(
            "color: #aaa; font-size: 12px; font-weight: bold; border: none;"
        )
        self.lbl_speed_val.setFixedWidth(85)
        status_bar_layout.addWidget(self.lbl_speed_val)

        # ---------------------------------------------------------
        # BUTTONS
        # ---------------------------------------------------------
        self.btn_matrix = icon_button('terminal', self.TEXT.get("matrix_mode", "📟 MATRIX MODE"))
        self.btn_matrix.setFixedSize(260 if hd_mode else 300, self.UI_BUTTON_H)
        self.btn_matrix.setStyleSheet(
            "QPushButton { background-color: #000; color: #00FF41; border: 1px solid #008F11; border-radius: 6px; font-size: 14px; font-weight: bold; } QPushButton:hover { background-color: #008F11; color: black; }"
        )
        if hasattr(self, "toggle_matrix"):
            self.btn_matrix.clicked.connect(lambda checked=False: self.toggle_matrix())
        status_bar_layout.addWidget(self.btn_matrix)

        self.btn_theme = icon_button('theme', self.TEXT.get("theme_button", "🌓 THEME"))
        self.btn_theme.setFixedSize(160 if hd_mode else 200, self.UI_BUTTON_H)
        self.btn_theme.setStyleSheet(
            "QPushButton { background-color: #444; color: red; border: 1px solid #666; border-radius: 6px; font-size: 18px; font-weight: bold; } QPushButton:hover { background-color: #555; border: 1px solid #F37804; }"
        )
        self.btn_theme.clicked.connect(self.toggle_theme)
        status_bar_layout.addWidget(self.btn_theme)

        main_layout.addWidget(status_bar_container)

        # Erst _apply_status_blink entscheidet, ob der Timer laufen soll.
        self._blink_state = True
        self.master_timer = QTimer(self)
        self.master_timer.timeout.connect(self.animate_everything)
        # ---------------------------------------------------------
        # KONTROLL-BLOCK MIT HEADER
        # ---------------------------------------------------------

        controls_group = QFrame()
        # Do not override the two-row layout's minimum height with a one-row bound.
        self.controls_group = controls_group
        controls_group.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Minimum)

        controls_group.setStyleSheet(
            f"""
        QFrame {{
            border: 1px solid #bbb;
            border-radius: 10px;
            background-color: #2F2F2F;
        }}
        /* FIX: Wir erzwingen hier im Stylesheet, dass alle Buttons 
           im Kasten sofort ihre Zielhöhe einnehmen */
        QPushButton {{
           min-height: {self.UI_BUTTON_H}px;
           max-height: {self.UI_BUTTON_H}px;
        }}
        """
        )
        controls_group_layout = QVBoxLayout(controls_group)

        # OPTIMIERUNG: Mehr Abstand nach oben (20) und unten (20) macht den Kasten höher
        controls_group_layout.setContentsMargins(
            0, 3 if hd_mode else 6 if compact_fhd else 20,
            5, 3 if hd_mode else 6 if compact_fhd else 20
        )
        # Mehr Abstand zwischen Header und den Reglern
        controls_group_layout.setSpacing(0)

        bg = current_diff_colors.get("bg", "#2F2F2F")
        fg = current_diff_colors.get("fg", "#EAFF00")

        controls_row = QWidget()
        controls_layout = QHBoxLayout(controls_row)
        # OPTIMIERUNG: Auch hier mehr Innenabstand für die Zeile
        controls_layout.setContentsMargins(0, 0, 5, 5)
        controls_layout.setSpacing(0)

        # Nutze hier deine neue B_HEIGHT (z.B. 60), falls definiert, sonst BUTTON_HEIGHT
        CONTROL_HEIGHT = self.UI_BUTTON_H
        controls_layout.addStretch(0)
        control_style = f"""
        QComboBox, QSpinBox {{
            font-size: {'11px' if hd_mode else '13px' if compact_fhd else '18px'};
            border-radius: {self.BUTTON_RADIUS}px;
            border: 2px solid #555;
            padding: 4px 8px;
            color: white;
            background-color: #444;
            height: {CONTROL_HEIGHT}px;
            margin-left: -2px;   /* Schiebt die Box näher an den Doppelpunkt des Labels */
        }}
        """

        def make_label(text):
            lbl = QLabel(text)
            lbl.setMinimumHeight(CONTROL_HEIGHT)

            # FIX: Von 85 auf 65 verringert, damit die Boxen näher am Wort kleben
            lbl.setFixedWidth(50)

            lbl.setAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
            lbl.setStyleSheet(
                f"""
                color: {fg}; 
                font-weight: bold; 
                font-size: {'11px' if hd_mode else '13px' if compact_fhd else '18px'};
                background: transparent;
                padding-left: 0px;
            """
            )
            return lbl

        # --- 1. Sprache-Dropdown (Kompakt) ---
        self.lang_label = make_label(self.get_t("language_label", "Sprache:"))
       

        self.language_box = QComboBox()
        self.language_box.addItems(["DE", "EN", "IT", "PL", "TR", "GR", "ES", "PT"])
        self.language_box.setFixedSize(80, B_HEIGHT)
        self.language_box.setStyleSheet(
            f"""
            QComboBox {{
                background-color: #444444; color: white; font-weight: bold; font-size: {'12px' if hd_mode else '14px' if compact_fhd else '20px'};
                border: 2px solid #555555; border-radius: 6px; padding-left: 5px;
            }}
            QComboBox::drop-down {{ border: none; width: 0px; }}
            QComboBox::down-arrow {{
                image: none; border-left: 5px solid transparent; border-right: 5px solid transparent;
                border-top: 5px solid #FF0000;
            }}
        """
        )

        # Sprach-Logik (Einmalig)
        saved_lang = str(self.cfg.get("language", "de")).lower()
        saved_index = self.language_box.findText(saved_lang.upper())
        self.language_box.setCurrentIndex(
            saved_index if saved_index >= 0 else self.language_box.findText("DE")
        )
        self.language_box.currentIndexChanged.connect(self.change_language)
        self.language_box.setToolTip(
            self.TEXT.get("language_box_tooltip", "Choose the interface language")
        )
        self.language_box.setToolTipDuration(10000)

        # --- 2. Farbe/Style (Kompakt) ---
        self.color_label = make_label(self.get_t("color_label", "Farbe:"))
        self.color_label.setFixedWidth(120)
        self.color_label.setAlignment(
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
        )

        self.color_box = QComboBox()
        self.color_box.addItems(list(DIFF_COLORS.keys()))
        # Older versions stored the theme as "color", newer UI code may use
        # "theme_color". Prefer the newer key but retain backward compatibility.
        saved_color = self.cfg.get("theme_color", self.cfg.get("color", "Classics"))
        index = self.color_box.findText(saved_color)
        self.color_box.setCurrentIndex(index if index >= 0 else 0)
        self.color_box.setFixedSize(250, CONTROL_HEIGHT)
        self.color_box.setStyleSheet(control_style)
        self.color_box.currentIndexChanged.connect(self.change_colors)

        # --- 3. Commits (Kompakt) ---
        self.commit_label = make_label(self.get_t("commit_count_label", "Commits:"))

        # Breite festlegen (sizeHint + Puffer)
        
        

        # HÖHE festlegen (z.B. 35 Pixel, passend zu deinen CONTROL_HEIGHT Werten)
        self.commit_label.setFixedSize(140, self.UI_BUTTON_H)

        self.commit_label.setAlignment(
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
        )

        self.commit_spin = QSpinBox()
        self.commit_spin.setRange(1, 20)
        self.commit_spin.setFixedSize(75, CONTROL_HEIGHT)
        self.commit_spin.setValue(self.cfg.get("commit_count", 10))
        self.commit_spin.valueChanged.connect(self.commit_value_changed)
        self.commit_spin.setToolTip(
            self.TEXT.get("commit_spin_tooltip", "Set the number of commits to display or analyze")
        )
        self.commit_spin.setToolTipDuration(10000)

        self.commit_spin.setStyleSheet(
            """
            QSpinBox {
                background-color: #222222; color: #FFFFFF; font-size: 20px; font-weight: bold;
                border: 2px solid #555555; border-radius: 6px;
            }
            QSpinBox::up-button, QSpinBox::down-button {
                background-color: #333333; width: 25px; border-left: 1px solid #555555;
            }
            QSpinBox::up-arrow { border-left: 6px solid transparent; border-right: 6px solid transparent; border-bottom: 6px solid #FF0000; }
            QSpinBox::down-arrow { border-left: 6px solid transparent; border-right: 6px solid transparent; border-top: 6px solid #FF0000; }
        """
        )

        # Signal wurde bereits einmalig oben verbunden.
        saved_commits = self.cfg.get("commit_count", 10)
        if int(self.commit_spin.value()) != int(saved_commits):
            self.commit_spin.setValue(saved_commits)

        # Der Funktionsbutton wird weiter unten einmalig erstellt.
        # controls_group wurde bereits oben als QFrame angelegt.

        # Stylesheet: Macht den Kasten extrem flach und rückt den Titel bündig
        controls_group.setStyleSheet(
            """
            QGroupBox {
                font-weight: bold;
                border: 1px solid #555555;
                border-radius: 8px;
                margin-top: 10px; 
                background-color: transparent;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                left: 10px;
                padding: 0 3px;
                color: #00FF00;
            }
        """
        )
        # Erzwingt eine geringe Höhe für den gesamten Block
        # controls_group.setMaximumHeight(140)

        button_style = """
            QPushButton {
                background-color: #444444;
                color: white;
                font-weight: bold; 
                font-size: 24px;          /* Ein kleiner Schritt zurück auf 28px wirkt oft Wunder */
                font-family: sans-serif;
                
                border-radius: 6px;
                border: 3px solid #555555;

                /* ZENTRIERUNG ERZWINGEN */
                text-align: center;
                padding: 0px;
                margin: 0px;
            }
            QPushButton:hover { 
                background-color: #333333; 
                color: #FFD700; 
                border: 3px solid #FFD700;
            }
        """
        # --- Deine neuen Maße (Jetzt auch im Code genutzt!) ---
        B_WIDTH = 440
        B_HEIGHT = self.UI_BUTTON_H

        # --- 2. Ordner-Buttons (Oben) ---

        self.btn_open_work = icon_button('open', " " + self.TEXT.get("work_folder_button", "Program Folder"))
        self.btn_open_work.setFixedHeight(B_HEIGHT)
        self.btn_open_work.setStyleSheet(button_style)
        from portable_navigation import open_existing_directory
        from local_git_diagnostics import application_directory
        self.btn_open_work.clicked.connect(
            lambda checked=False: open_existing_directory(self, application_directory())
        )

        self.btn_open_temp = icon_button('open', " " + self.TEXT.get("temp_repo_button", "Temp Repo"))
        self.btn_open_temp.setFixedHeight(B_HEIGHT)
        self.btn_open_temp.setStyleSheet(button_style)
        self.btn_open_temp.clicked.connect(
            lambda checked=False: self.open_custom_folder(
                getattr(self, "TEMP_REPO", ".")
            )
        )

        self.btn_open_emu = icon_button('open', " " + self.TEXT.get("emu_git_button", "Emu Git"))
        self.btn_open_emu.setFixedHeight(B_HEIGHT)
        self.btn_open_emu.setStyleSheet(button_style)
        self.btn_open_emu.clicked.connect(
            lambda checked=False: self.open_custom_folder(
                getattr(self, "PATCH_EMU_GIT_DIR", ".")
            )
        )

        # --- 3. Funktions-Buttons (Unten) ---
        self.btn_check_tools = icon_button('settings', self.TEXT.get("check_tools_button", "🛠️ Check Tools"))
        self.btn_check_tools.setFixedSize(B_WIDTH, B_HEIGHT)
        self.btn_check_tools.setStyleSheet(button_style)
        self.btn_check_tools.clicked.connect(self.run_full_system_check)

        self.btn_modifier = icon_button('user', "👤 " + self.TEXT.get("patch_author", "Patch Author"))
        self.btn_modifier.setFixedSize(B_WIDTH, B_HEIGHT)
        self.btn_modifier.setStyleSheet(button_style)
        self.btn_modifier.clicked.connect(self.change_modifier_name)

        self.btn_repo_url = icon_button('branch', self.TEXT.get("repo_url_button", "🌐 Repo URL"))
        self.btn_repo_url.setFixedHeight(B_HEIGHT)
        self.btn_repo_url.setStyleSheet(button_style)
        self.btn_repo_url.clicked.connect(self.change_emu_repo)

        # --- Konfiguration (kannst du zentral anpassen) ---
        self.font_size_buttons = 12  # Hier die gewünschte Schriftgröße in Pixeln ändern

        # 1. FARBSCHEMA ERMITTELN (Passend zu deinem toggle_theme)
        is_dark = "#2F2F2F" in self.styleSheet() or not self.styleSheet()

        if is_dark:
            # MATRIX / DARK COLORS (Orange/Gold)
            c1, c2, b_color = "#F37804", "#8B4513", "#444"
        else:
            # LIGHT / SYSTEM COLORS (Blau)
            c1, c2, b_color = "#3498db", "#2980b9", "#1c5980"

        # 2. TEXTE FÜR MEHRSPRACHIGKEIT
        text_patch_online = self.TEXT.get("patch_online_button", "🌐 Load Patch")

        # 3. BUTTON ERSTELLEN
        self.btn_patch_online = icon_button('download', text_patch_online)
        self.btn_patch_online.setFixedSize(B_WIDTH, B_HEIGHT)

        # 4. DYNAMISCHES STYLESHEET (Mit Variablen und Font-Fix 700)
        self.btn_patch_online.setStyleSheet(
            f"""
            QPushButton {{
                background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                                                  stop:0 {c1}, stop:1 {c2});
                color: white; 
                font-weight: 700; 
                font-size: {self.font_size_buttons}px;
                border: 1px solid {b_color};
                border-radius: 10px;
            }}
            QPushButton:hover {{
                background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                                                  stop:0 {c2}, stop:1 {c1});
                border: 1px solid #ffffff;
            }}
            QPushButton:pressed {{
                background-color: {b_color};
                border: 1px solid {b_color};
                border-radius: 10px;
                padding: 0px;
            }}
        """
        )

        # 5. VERKNÜPFUNG
        if hasattr(self, "handle_online_patch_button"):
            self.btn_patch_online.clicked.connect(self.handle_online_patch_button)

        # --- Bestehender Button: Commit Check ---
        self.btn_check_commit = icon_button('check', self.TEXT.get("commit_check_button", "🔄 Commit Check"))
        self.btn_check_commit.setFixedSize(B_WIDTH, B_HEIGHT)
        self.btn_check_commit.setStyleSheet(button_style)
        self.btn_check_commit.clicked.connect(self.check_for_new_commit)

        # --- Manuelles Projekt-Backup ---
        self.btn_backup_gui = icon_button('save', self.TEXT.get("backup_button", "💾 Create Backup"))
        self.btn_backup_gui.setFixedHeight(B_HEIGHT)
        self.btn_backup_gui.setStyleSheet(button_style)
        self.btn_backup_gui.setToolTip(
            self.TEXT.get("backup_tooltip", "Creates backup/backup_gi.zip with the current project state")
        )
        self.btn_backup_gui.clicked.connect(self.create_gi_backup)

        # --- 4. GRID-LAYOUT (Header-Fix: Badge 220px, Lücke 5px, Badge 280px, Weißer Text) ---
        from PyQt6.QtWidgets import QFrame

        grid_layout = QGridLayout()
        grid_layout.setContentsMargins(10, 0, 10, 10)
        grid_layout.setVerticalSpacing(5)
        grid_layout.setHorizontalSpacing(8)

        # Farben: Basis transparent (Neon weg), Hover nutzt System-Style
        base_bg = "transparent"
        hover_bg = current_diff_colors.get("btn_hover", "#2a4a6a")

        # Haupt-Container (Gesamtbreite: 220 + 5 + 280 = 505px)
        self.header_container = QWidget()
        self.header_container.setMinimumHeight(self.UI_BADGE_H)
        self.header_container.mousePressEvent = self.on_header_clicked

        h_layout = QHBoxLayout(self.header_container)
        h_layout.setContentsMargins(0, 0, 0, 0)
        h_layout.setSpacing(10)  # EXAKT 5 Pixel Lücke zwischen den Badges

        # --- A) LINKER BADGE (Einstellungen - Länge 220) ---
        self.left_badge = QFrame()
        self.left_badge.setMinimumSize(180, self.UI_BADGE_H)
        self.left_badge.setStyleSheet(
            f"""
            QFrame {{
                background-color: {base_bg};
                border: 1px solid #444444;
                border-radius: 6px;
            }}
            QFrame:hover {{
                background-color: {hover_bg};
                border: 1px solid #777777;
            }}
        """
        )

        left_layout = QHBoxLayout(self.left_badge)
        left_layout.setContentsMargins(10, 0, 10, 0)

        # Icon links
        icon_label = QLabel()
        icon = self.style().standardIcon(self.style().StandardPixmap.SP_ComputerIcon)
        if (QIcon.themeName() == "hicolor" and icon.name() == "computer"
                and any(s.width() == s.height() == 48 for s in icon.availableSizes())):
            dpr = icon_label.devicePixelRatioF()
            side = round(20 * dpr)
            raster = icon.pixmap(QSize(48, 48), 1.0)
            image = raster.scaled(side, side, Qt.AspectRatioMode.KeepAspectRatio,
                                  Qt.TransformationMode.SmoothTransformation)
            image.setDevicePixelRatio(dpr)
            icon_label.setPixmap(image)
        else:
            icon_label.setPixmap(icon.pixmap(20, 20))
        left_layout.addWidget(icon_label)

        # --- TITEL (Dynamisch ans Theme angepasst) ---
        # Aktuelle Akzentfarbe aus dem Theme laden (z.B. Neongelb)
        t_fg = current_diff_colors.get("fg", "#EAFF00")

        title_text = " " + self.TEXT.get("settings_title", "Settings")
        self.header_label = QLabel(title_text)

        # 'white' durch die Theme-Variable {t_fg} ersetzt
        self.header_label.setStyleSheet(
            f"""
            QLabel {{
                color: {t_fg}; 
                font-weight: bold; 
                font-size: 15px; 
                background: transparent; 
                border: none;
            }}
        """
        )

        left_layout.addWidget(self.header_label)
        left_layout.addStretch()
        h_layout.addWidget(self.left_badge)

        # --- B) RECHTER BADGE (OSCam Status - Länge 280) ---
        self.right_badge = QFrame()
        self.right_badge.setMinimumHeight(self.UI_BADGE_H)
        self.right_badge.setStyleSheet(
            f"""
            QFrame {{
                background-color: transparent;
                border: 1px solid #444444;
                border-radius: 6px;
            }}
            QFrame:hover {{
                background-color: transparent;
                border: 1px solid #777777;
            }}
        """
        )

        right_layout = QHBoxLayout(self.right_badge)
        right_layout.setContentsMargins(
            10, 0, 10, 0
        )  # Margins setzen, um Platz für Text zu schaffen

        # Status-Label (Zwingend WEISSE Schrift)
        self.status_label = RevisionStatus(self)
        self.status_label.setWordWrap(True)
        self.status_label.setStyleSheet(
            f"color: white; font-weight: bold; font-size: {14 if hd_mode else 18}px; background: transparent; border: none;"
        )

        # Füge das Label ohne Stretch hin
        right_layout.addWidget(self.status_label, 1)

        # Keine weiteren Strecken mehr erforderlich
        h_layout.addWidget(self.right_badge, 1)

        # --- Integration ins Grid (Zeile 0) ---
        grid_layout.addWidget(self.header_container, 0, 0, 1, 6)
        grid_layout.addWidget(self.btn_open_work, 1, 9)

        grid_layout.addWidget(self.btn_open_emu, 0, 6)
        grid_layout.addWidget(self.btn_repo_url, 0, 7)

        grid_layout.addWidget(self.btn_open_temp, 0, 8)
        grid_layout.addWidget(self.btn_backup_gui, 0, 9)

        # --- EINSTELLUNGEN: kompakt, linksbündig, eine Reihe ---
        settings_row = QHBoxLayout()
        settings_row.setContentsMargins(0, 0, 0, 0)
        settings_row.setSpacing(6)

        # Sprache
        # Natural label widths track language and font changes. The outer scroll area
        # can then expose the full row instead of letting the two rows overlap.
        for label in (self.lang_label, self.color_label, self.commit_label):
            label.setMinimumWidth(0)
            label.setMaximumWidth(16777215)
            label.setSizePolicy(QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Preferred)
        self.lang_label.setAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        )
        self.language_box.setFixedWidth(90)

        settings_row.addWidget(self.lang_label)
        settings_row.addWidget(self.language_box)

        # Abstand zwischen den Gruppen
        settings_row.addSpacing(8)

        # Farbe
        self.color_label.setAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        )
        self.color_box.setMinimumWidth(250)
        self.color_box.setMaximumWidth(16777215)
        self.color_box.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToContents)

        settings_row.addWidget(self.color_label)
        settings_row.addWidget(self.color_box)

        settings_row.addSpacing(8)

        # Commits
        self.commit_label.setAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        )
        self.commit_spin.setFixedWidth(80)

        settings_row.addWidget(self.commit_label)
        settings_row.addWidget(self.commit_spin)
        from receiver_dialog import attach
        self.btn_receiver = attach(self)
        import system_tools
        self.btn_system_tools = system_tools.attach(self)

        # Backup-Button direkt hinter der Commit-Anzahl-Auswahl
        #settings_row.addWidget(self.btn_backup_gui)

        # Freier Platz bleibt rechts von den Einstellungen
        settings_row.addStretch(1)

        # Einstellungen in einer einzigen Reihe links anordnen
        grid_layout.addLayout(settings_row, 1, 0, 1, 6)

        # Die vier Git-/Revisions-Buttons direkt unter den Ordner-Buttons anordnen.
        # Die Widgets werden aus ihren bisherigen Layout-Positionen verschoben.
        grid_layout.addWidget(self.oscam_source_button, 1, 6)

        # Repo URL ist bereits oben neben Emu-Git platziert.

        # Leave the settings at their natural width and share the rest equally.
        for col in range(6, 10):
            grid_layout.setColumnStretch(col, 1)

        # Kleine Abstände zwischen den Grid-Elementen
        grid_layout.setHorizontalSpacing(6)
        grid_layout.setVerticalSpacing(6)


        # Layout zum Kasten hinzufügen
        controls_group_layout.addLayout(grid_layout)
        self.controls_grid = grid_layout
        main_layout.addWidget(controls_group)

        # --- UNTERE SEKTION: klare Priorität für Patch-Aktionen ---
        self.grid_container = QGroupBox(self.TEXT.get("patch_build_title", "PATCH & BUILD"))
        self.grid_container.setObjectName("patchBuildPanel")
        self.grid_container.setStyleSheet("""
            QGroupBox#patchBuildPanel {
                margin-top: 13px;
            }

            QGroupBox#patchBuildPanel::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                padding: 0px 5px;
                top: 0px;
            }
        """)
        self.layout_grid_buttons = QGridLayout(self.grid_container)
        # Keep scaled rows apart while a theme change recalculates the column count.
        if hasattr(self.layout_grid_buttons, "setVerticalSizeConstraint"):
            self.layout_grid_buttons.setVerticalSizeConstraint(QLayout.SizeConstraint.SetMinimumSize)
        else:
            self.layout_grid_buttons.setSizeConstraint(QLayout.SizeConstraint.SetMinimumSize)
        # Kompakte, gleichmäßige Abstände; das Grid passt die Spaltenzahl
        # anhand der tatsächlich verfügbaren Breite dynamisch an.
        self.layout_grid_buttons.setHorizontalSpacing(6)
        self.layout_grid_buttons.setVerticalSpacing(6)
        self.layout_grid_buttons.setAlignment(
            Qt.AlignmentFlag.AlignTop
        )
        self.layout_grid_buttons.setContentsMargins(8, 16, 8, 8)

        # Container zuerst einbetten, dann die vorhandenen Aktionsbuttons erzeugen.
        main_layout.addWidget(self.grid_container)
        self.setup_grid_buttons()

        # Die sechs bisher oben rechts platzierten Aktionsbuttons werden
        # in den PATCH & BUILD-Bereich integriert. Die Reihenfolge folgt
        # dem typischen Arbeitsablauf: Patch holen/erstellen, prüfen und
        # anwenden, sichern, anschließend Repository-/Systemwerkzeuge.
        
        self.btn_emu_version = icon_button('chip')
        self.btn_emu_version.clicked.connect(self.show_emu_version_settings)
        self.update_emu_version_button()
        self.btn_ui_scale = icon_button('scale', self.TEXT["ui_scale_button"])
        self.btn_ui_scale.clicked.connect(lambda: show_scaling_settings(self))

        # Optional remote CI. Existing local patch/build buttons remain unchanged.
        from github_actions_dialog import show_github_actions
        self.btn_github_actions = icon_button("branch", "GitHub Actions")
        self.btn_github_actions.setToolTip("GitHub Actions")
        self.btn_github_actions.clicked.connect(lambda: show_github_actions(self))
        from sync_admin import words
        self.btn_github_actions.setToolTip("GitHub Actions · "+words(self.LANG)[5]+" (↗)")
        self.btn_github_actions.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.btn_github_actions.customContextMenuRequested.connect(lambda _: self.show_patch_automation())

        patch_build_order = [
            getattr(self, "btn_patch_online", None),
            getattr(self, "buttons", {}).get("patch_create"),
            self.btn_github_actions,
            getattr(self, "buttons", {}).get("patch_renew"),
            getattr(self, "buttons", {}).get("patch_check"),
            getattr(self, "buttons", {}).get("patch_apply"),
            getattr(self, "buttons", {}).get("patch_zip"),
            getattr(self, "buttons", {}).get("backup_old"),
            getattr(self, "buttons", {}).get("clean_folder"),
            getattr(self, "buttons", {}).get("change_old_dir"),
            getattr(self, "btn_check_commit", None),
            getattr(self, "btn_modifier", None),
            getattr(self, "btn_check_tools", None),
            self.btn_system_tools,

            # Rechte fixen
            getattr(self, "btn_fix_perms", None),

            self.btn_receiver,
            self.btn_emu_version,
            self.btn_ui_scale,
            getattr(self, "buttons", {}).get("exit"),
        ]


        # Alte Grid-Einträge leeren und in der gewünschten Reihenfolge neu
        # einsetzen. Signale/Callbacks bleiben dabei unverändert verbunden.
        patch_layout = self.layout_grid_buttons
        while patch_layout.count():
            item = patch_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.setParent(self.grid_container)

        from PyQt6.QtWidgets import QSizePolicy
        seen_patch_buttons = set()
        ordered_patch_buttons = []
        for button in patch_build_order:
            if button is None or id(button) in seen_patch_buttons:
                continue
            seen_patch_buttons.add(id(button))
            ordered_patch_buttons.append(button)
            button.setParent(self.grid_container)
            button.setProperty("pin_right", button in (
                self.btn_receiver, self.btn_emu_version, self.btn_ui_scale, self.buttons.get("exit"),
            ))
            # Alle Buttons im PATCH-&-BUILD-Grid bekommen natürliche Textbreite.
            # Alte setFixedSize()-Vorgaben (z.B. 440 px) werden aufgehoben.
            button.setMinimumWidth(0)
            button.setMaximumWidth(16777215)
            button.setMinimumHeight(45)
            button.setMaximumHeight(45)
            button.setSizePolicy(
                QSizePolicy.Policy.Expanding,
                QSizePolicy.Policy.Fixed,
            )

        # Erst kompakt einsetzen; ResponsiveGridReflow ordnet danach anhand
        # der realen Containerbreite in passende Spalten um.
        for index, button in enumerate(ordered_patch_buttons):
            patch_layout.addWidget(button, index, 0)

        # ResponsiveGridReflow liest dieselbe Layout-Reihenfolge aus und
        # passt die Spaltenzahl beim Fenster-Resize automatisch an.
        reflow = getattr(self, "_patch_grid_reflow", None)
        if reflow is not None:
            reflow.reflow()

        # Tools-Button nach dem Reflow sicher auf volle Grid-Breite setzen.
        if self.btn_check_tools is not None:
            self.btn_check_tools.setMinimumWidth(0)
            self.btn_check_tools.setMaximumWidth(16777215)
            self.btn_check_tools.setSizePolicy(
                QSizePolicy.Policy.Expanding,
                QSizePolicy.Policy.Fixed,
            )

        if ui_debug_enabled():
            print("\n[BUTTON WIDTH CHECK]", flush=True)
            for name, btn in [
                ("Patch Online", self.btn_patch_online),
                ("Patch erstellen", self.buttons.get("patch_create")),
                ("Patch prüfen", self.buttons.get("patch_check")),
                ("Tools prüfen", self.btn_check_tools),
                ("Patch Autor", self.btn_modifier),
            ]:
                if btn:
                    print(
                        name,
                        "Größe:", btn.size(),
                        "Minimum:", btn.minimumWidth(),
                        "Maximum:", btn.maximumWidth(),
                        "Parent:", btn.parent().objectName() if btn.parent() else None,
                        flush=True,
                    )

        # Weitere Werkzeuge in einer separaten, responsiven Sektion.

        self.setup_option_buttons(main_layout)

        # Revisions-Buttons auf dieselbe Zeile wie „Oscam Git URL“ setzen.
        # Repo URL bleibt oben neben Emu-Git und wird nicht erneut verschoben.
        revision_button_min_width = 0
        revision_button_height = 45
        for col, key in ((7, "streamboard_checkout"), (8, "oscam_emu_revision")):
            entry = self.option_buttons.get(key)
            if entry:
                button = entry[0] if isinstance(entry, (tuple, list)) else entry
                # Keine feste Breite erzwingen: Das Grid muss die Buttons an
                # die tatsächlich verfügbare Fensterbreite anpassen können.
                button.setMinimumWidth(revision_button_min_width)
                button.setMaximumWidth(16777215)
                button.setFixedHeight(revision_button_height)
                button.setSizePolicy(
                    QSizePolicy.Policy.Preferred,
                    QSizePolicy.Policy.Fixed,
                )
                button.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
                button.setStyleSheet(
                    button.styleSheet()
                    + "\nQPushButton { padding-left: 6px; padding-right: 6px; margin: 0px; }"
                )
                button.setToolTip(button.text())
                grid_layout.addWidget(
                    button, 1, col,
                    alignment=Qt.AlignmentFlag.AlignVCenter
                )


        
        
        # ---------------------------------------------------------
        self.repository_buttons = tuple(
            grid_layout.itemAtPosition(row, col).widget()
            for row in range(2) for col in range(6, 10)
            if grid_layout.itemAtPosition(row, col) is not None
        )

        # TIMER & DIGITAL CLOCK
        # ---------------------------------------------------------
        def update_digital_clock():
            now = QDateTime.currentDateTime()
            # Aktiviert die digitale Uhrzeit-Aktualisierung:
            self.digital_clock.setText(now.toString("HH:mm:ss"))
            # Aktualisiert das Datum:
            from receiver_dialog import weekday
            self.date_label.setText(weekday(now, self.LANG))

        self.clock_timer = QTimer(self)
        self.clock_timer.timeout.connect(update_digital_clock)
        self.clock_timer.start(1000)
        update_digital_clock()


        # ---------------------------------------------------------
        # FINAL SETTINGS
        # ---------------------------------------------------------
        self.change_colors()
        self.update_language()

        # 2. Fenster- und Konsolengröße bildschirmabhängig konfigurieren.
        from gui_layout_helper import configure_window_layout

        toolbar_buttons = (
            self.copy_log_button,
            self.analyze_build_logs_button,
            self.diagnostics_button,
            self.log_history_button,
            self.clear_console_button,
            self.cyber_center_button,
            self.patch_diff_button,
            self.achievement_button,
            self.help_button,
        )

        configure_window_layout(
            self,
            self.info_text,
            toolbar_buttons
        )

        from patch_status import display_author
        self.setWindowTitle(
            f"OSCam Toolkit v{APP_VERSION} | {display_author(self.patch_modifier, self.LANG)}"
        )

        from PyQt6.QtGui import QKeySequence, QShortcut
        self._fullscreen_shortcut = QShortcut(QKeySequence("F11"), self)
        self._fullscreen_shortcut.activated.connect(self._toggle_fullscreen)
        self._window_settings = QSettings("speedy005", "OSCamPatchManager")

        app = QApplication.instance()
        if app is not None:
            app.aboutToQuit.connect(self._save_window_state)

        self.updateGeometry()

        # 4. Signale sind bereits an den jeweiligen Handlern verbunden:
        #    Farbe -> change_colors(), Commits -> commit_value_changed().
        #    Keine zweite Verbindung hier, damit kein doppeltes Speichern/Feedback entsteht.

        # 5. System-Check mit kleiner Verzögerung starten
        # Wir definieren das Design zentral für ALLE Buttons der App
        neon_style = """
            QPushButton {
                background-color: #3d3d3d !important;
                color: #EAFF00 !important;
                border: 1px solid #555 !important;
                border-radius: 8px !important;
                padding: 5px !important;
                font-weight: bold !important;
                font-size: 12pt !important;
            }
            QPushButton:hover {
                background-color: #4d4d4d !important;
                border: 1px solid #EAFF00 !important;
                color: white !important;
            }
        """

        # --- THEME BEIM START LADEN (Matrix-Check) ---
        # 1. Sicherstellen, dass wir die aktuellsten Daten haben
        # Falls self.current_config noch leer ist, laden wir sie hier kurz manuell
        if not hasattr(self, "current_config") or not self.current_config:
            if os.path.exists(CONFIG_FILE):
                try:
                    with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                        self.current_config = json.load(f)
                    self.cfg = self.current_config
                except Exception as e:
                    print(f"Fehler beim Laden der Konfiguration: {e}")
                    self.current_config = {}
                    self.cfg = self.current_config
            else:
                self.current_config = {}
                self.cfg = self.current_config

        # S3-Git-Repositories
        self.s3_repository_options = {
            "S3 Simplebuild (Original)": "https://github.com/gorgone/s3_releases.git",
            "S3 Simplebuild speeddy005": "https://github.com/speedy005/speedy005-S3-Simplebuild.git",
        }

        # Gespeicherte Auswahl wiederherstellen
        self.selected_s3_repository = self.current_config.get(
            "s3_repository_name",
            "S3 Simplebuild (Original)"
        )

        if self.selected_s3_repository not in self.s3_repository_options:
            self.selected_s3_repository = "S3 Simplebuild (Original)"

        self.s3_repo_combo = None
        self.s3_install_worker = None

        cfg = getattr(self, "current_config", {})
        saved_theme = cfg.get("theme_mode", "standard")

        # 2. Matrix erzwingen
        if saved_theme == "matrix":
            # Wir setzen is_loading auf True, um Sounds/Logs beim Start zu blockieren
            was_loading = getattr(self, "is_loading", False)
            self.is_loading = True

            # WICHTIG: Erst das normale Stylesheet löschen, dann Matrix setzen
            self.setStyleSheet("")
            self.toggle_matrix(force_state="matrix")

            # Uhr-Update
            if hasattr(self, "analog_clock"):
                self.analog_clock.update()

            self.is_loading = was_loading
        else:
            # Falls nicht Matrix, Standard-Neon setzen
            self.setStyleSheet(self.styleSheet() + neon_style)

        # TEMPORÄRE LAYOUT-DIAGNOSE: tatsächliche Höhen nach dem Anzeigen messen
        def _debug_layout_sizes():
            def report(text):
                layout_line(text, sys.stdout, getattr(self, "stdout_redir", None))

            report("\\n========== OSCAM LAYOUT DIAGNOSE ==========")
            report(
                f"Fenster: height={self.height()}, "
                f"sizeHint={self.sizeHint().height()}, "
                f"minimum={self.minimumHeight()}",
            )
            report(
                f"Hauptlayout: height={main_layout.geometry().height()}, "
                f"sizeHint={main_layout.sizeHint().height()}",
            )

            for i in range(main_layout.count()):
                item = main_layout.itemAt(i)
                widget = item.widget()
                if widget is not None:
                    report(
                        f"{i}: {widget.objectName() or widget.__class__.__name__}: "
                        f"height={widget.height()}, "
                        f"sizeHint={widget.sizeHint().height()}, "
                        f"minimumHint={widget.minimumSizeHint().height()}, "
                        f"minimum={widget.minimumHeight()}, "
                        f"maximum={widget.maximumHeight()}",
                    )

            for name in ("console_panel", "info_text", "header_widget", "controls_group", "grid_container"):
                widget = getattr(self, name, None)
                if widget is not None:
                    report(
                        f"{name}: height={widget.height()}, "
                        f"sizeHint={widget.sizeHint().height()}, "
                        f"minimumHint={widget.minimumSizeHint().height()}, "
                        f"minimum={widget.minimumHeight()}, "
                        f"maximum={widget.maximumHeight()}",
                    )

            exit_btn = getattr(self, "buttons", {}).get("exit")
            if exit_btn is not None:
                report(
                    f"EXIT BUTTON: text={exit_btn.text()!r}, "
                    f"height={exit_btn.height()}, "
                    f"sizeHint={exit_btn.sizeHint().height()}, "
                    f"minimum={exit_btn.minimumHeight()}, "
                    f"maximum={exit_btn.maximumHeight()}, "
                    f"fixed={exit_btn.minimumHeight() == exit_btn.maximumHeight()}, "
                    f"parent={exit_btn.parentWidget().__class__.__name__ if exit_btn.parentWidget() else None}",
                )
                report(f"EXIT STYLE: {exit_btn.styleSheet()}")

            report("========== ENDE DIAGNOSE ==========\\n")

        if ui_debug_enabled():
            QTimer.singleShot(2500, _debug_layout_sizes)

    # =====================
    # BUTTON & COLOR HANDLING
    # =====================
    


    
    
    # =====================
    # BUTTON & COLOR HANDLING
    # =====================








    
    



    

    # =====================
    # GITHUB EMU CREDENTIALS
    # =====================


    def edit_emu_github_config(self, info_widget=None, progress_callback=None):
        """
        Öffnet den GitHub-Konfigurationsdialog mit Regenbogen-ProgressBar,
        schwarzer Schrift, Sound und zweisprachigem UI.
        """
        from PyQt6.QtWidgets import QFormLayout, QLabel, QDialogButtonBox, QApplication
        from PyQt6.QtCore import QTimer

        # --- Final Label verstecken ---
        if hasattr(self, "hide_final_label"):
            self.hide_final_label()

        widget = info_widget or getattr(self, "info_text", None)
        pbar = getattr(self, "progress_bar", None)
        current_lang = str(getattr(self, "LANG", "de")).lower()[:2]
        

        # --- Styles ---
        rainbow = (
            "qlineargradient(x1:0, y1:0, x2:1, y2:0, "
            "stop:0.0 #FF0000, stop:0.2 #FF7F00, stop:0.4 #FFFF00, "
            "stop:0.6 #00FF00, stop:0.8 #0000FF, stop:1.0 #8B00FF);"
        )
        style_rainbow = f"""
            QProgressBar {{
                text-align: center;
                font-weight: bold;
                border: 2px solid #222;
                border-radius: 6px;
                background-color: #111;
                color: black;
                font-size: 11pt;
            }}
            QProgressBar::chunk {{
                background-color: {rainbow};
                border-radius: 4px;
            }}
        """
        style_fade = """
            QProgressBar {
                text-align: center;
                font-weight: bold;
                border: 2px solid #222;
                border-radius: 6px;
                background-color: #111;
                color: black;
                font-size: 11pt;
            }
            QProgressBar::chunk { background-color: transparent; }
        """

        # --- Helper-Funktionen ---
        def set_progress(val, txt=None):
            if pbar:
                pbar.setStyleSheet(style_rainbow)
                pbar.setValue(val)
                pbar.setFormat(txt if txt else "%p%")
                pbar.show()
            if progress_callback:
                try:
                    progress_callback(val)
                except:
                    pass
            QApplication.processEvents()

        def finalize_pbar(text, visible_seconds=3):
            if pbar:
                pbar.setValue(100)
                pbar.setFormat(text)
                QTimer.singleShot(
                    visible_seconds * 1000, lambda: pbar.setStyleSheet(style_fade)
                )
                QTimer.singleShot(visible_seconds * 1000, lambda: pbar.setValue(0))
                if progress_callback:
                    QTimer.singleShot(
                        visible_seconds * 1000, lambda: progress_callback(0)
                    )

        def play_sound(action="open"):
            if "safe_play" in globals():
                sound_map = {"open": "dialog-information.oga", "save": "complete.oga"}
                safe_play(sound_map.get(action, "complete.oga"))

        def get_txt(key, default=""):
            lang_pkg = TEXTS.get(current_lang, TEXTS.get("de", {}))
            return lang_pkg.get(key, default)

        # --- Start Progress ---
        set_progress(
            20,
            "⏳ " + get_txt("loading_config", "Loading configuration..."),
        )
        play_sound("open")

        dialog = GithubConfigDialog(self)
        set_progress(50)

        # UI Texte anpassen
        layout = dialog.layout()
        if isinstance(layout, QFormLayout):
            mapping = [
                (dialog.patch_repo, "patch_repo_label", "Patch Repo:"),
                (dialog.patch_branch, "patch_branch_label", "Patch Branch:"),
                (dialog.emu_repo, "emu_repo_label", "EMU Repo:"),
                (dialog.emu_branch, "emu_branch_label", "EMU Branch:"),
                (dialog.username, "github_username_label", "GitHub User:"),
                (dialog.token, "github_token_label", "Token:"),
                (dialog.user_name, "github_user_name_label", "Git Name:"),
                (dialog.user_email, "github_user_email_label", "Git Email:"),
            ]
            for field, key, default in mapping:
                label = layout.labelForField(field)
                if label and isinstance(label, QLabel):
                    label.setText(get_txt(key, default))

        # Buttons anpassen
        button_box = dialog.findChild(QDialogButtonBox)
        if button_box:
            save_btn = button_box.button(QDialogButtonBox.StandardButton.Save)
            cancel_btn = button_box.button(QDialogButtonBox.StandardButton.Cancel)
            if save_btn:
                save_btn.setText(get_txt("save", "Speichern"))
            if cancel_btn:
                cancel_btn.setText(get_txt("cancel", "Abbrechen"))

        set_progress(
            80, "🔧 " + get_txt("config_ready", "Configuration ready")
        )

        # --- Dialog ausführen ---
        if dialog.exec():
            from oscam_upstream_replay import selected_branch
            saved = load_github_config() or {}
            active = getattr(self, "selected_emu_repo_url", None) or getattr(self, "EMUREPO", "")
            if not active or active.removesuffix(".git") == str(saved.get("emu_repo_url", "")).removesuffix(".git"):
                self.selected_emu_repo_branch = selected_branch(active or saved.get("emu_repo_url"), "", saved)
            msg = get_txt("github_config_saved", "GitHub Konfiguration gespeichert.")
            self.append_info(widget, msg, "success")
            play_sound("save")
            finalize_pbar(
                "✅ " + get_txt("saved", "Saved!")
            )
        else:
            finalize_pbar("%p%")

    # =====================
    # RUN ACTION WRAPPER
    # =====================

    # =====================
    # BUTTON CALLBACKS
    # =====================

    





    


    






def auto_install_emoji_font():
    """Installiert Noto Color Emoji bei Bedarf unter Windows oder Linux."""

    def _run_install():
        os_type = platform.system()

        try:
            print("[SYSTEM] Prüfe Emoji-Schriftart...")

            if os_type == "Linux":
                font_dir = os.path.expanduser("~/.local/share/fonts")
                target_path = os.path.join(font_dir, "NotoColorEmoji.ttf")

                # Ist die Schriftart bereits installiert, nichts tun.
                if os.path.isfile(target_path) and os.path.getsize(target_path) > 0:
                    print("[SYSTEM] Emoji-Schriftart bereits vorhanden.")
                    return

            elif os_type == "Windows":
                font_dir = os.path.join(
                    os.environ.get("LOCALAPPDATA", ""),
                    "Microsoft", "Windows", "Fonts"
                )
                target_path = os.path.join(font_dir, "NotoColorEmoji.ttf")

                if os.path.isfile(target_path) and os.path.getsize(target_path) > 0:
                    print("[SYSTEM] Emoji-Schriftart bereits vorhanden.")
                    return
            else:
                print("[SYSTEM] Automatische Emoji-Installation nicht unterstützt.")
                return

            import requests
            import zipfile
            import io

            url = (
                "https://github.com/speedy005/"
                "oscam_patch_manager_new/raw/master/Noto_Color_Emoji.zip"
            )

            response = requests.get(url, timeout=20)
            response.raise_for_status()

            with zipfile.ZipFile(io.BytesIO(response.content)) as z:
                ttf_name = next(
                    (f for f in z.namelist() if f.lower().endswith(".ttf")),
                    None
                )

                if not ttf_name:
                    print("[!] Keine TTF-Datei im Emoji-Archiv gefunden.")
                    return

                font_data = z.read(ttf_name)

            os.makedirs(font_dir, exist_ok=True)

            with open(target_path, "wb") as f:
                f.write(font_data)

            if os_type == "Linux":
                subprocess.run(
                    ["fc-cache", "-f", font_dir],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    check=False
                )
                print("[✓] Emoji-Schriftart installiert. Neustart empfohlen.")

            elif os_type == "Windows":
                ctypes.windll.gdi32.AddFontResourceW(target_path)
                ctypes.windll.user32.SendMessageW(0xFFFF, 0x001D, 0, 0)
                print("[✓] Emoji-Schriftart installiert.")

        except Exception as e:
            print(f"[!] Emoji-Schriftart: {e}")

    threading.Thread(target=_run_install, name="oscam-font-install", daemon=False).start()





# =============================================================================
# EXECUTION BOOTLOADER: Oscam Emu Patch Manager by speedy005
# =============================================================================
