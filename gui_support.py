"""OSCam Patch Manager module fragment: Main Patch Manager GUI."""
from PyQt6.QtCore import QEvent, QObject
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


class ResponsiveGridReflow(QObject):
    """Reflow a grid of existing buttons whenever its container is resized."""

    def __init__(self, container, layout, min_item_width=205, parent=None, adjacent_pair=None):
        super().__init__(parent or container)
        self.container = container
        self.layout = layout
        self.min_item_width = min_item_width
        self.adjacent_pair = adjacent_pair
        self._queued = False
        self._last_columns = 0
        container.installEventFilter(self)
        QTimer.singleShot(0, self.reflow)

    def eventFilter(self, obj, event):
        if obj is self.container and event.type() == QEvent.Type.Resize:
            if not self._queued:
                self._queued = True
                QTimer.singleShot(0, self._run_queued_reflow)
        return super().eventFilter(obj, event)

    def _run_queued_reflow(self):
        self._queued = False
        self.reflow()

    def reflow(self):
        if self.container is None or self.layout is None:
            return
        width = max(1, self.container.contentsRect().width())
        spacing = max(0, self.layout.horizontalSpacing())
        margins = self.layout.contentsMargins()
        available = max(1, width - margins.left() - margins.right())
        widgets = []
        while self.layout.count():
            item = self.layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widgets.append(widget)
        if not widgets:
            return

        # A fixed divisor can add columns on every resize when translated
        # captions are wider than the divisor, growing the scroll area forever.
        scaling = getattr(self.parent(), "interface_scale", None)
        factor = getattr(scaling, "percent", 100) / 100
        item_width = max(round(self.min_item_width * factor),
                         max(max(w.sizeHint().width(), w.minimumWidth()) for w in widgets))
        columns = max(1, (available + spacing) // (item_width + spacing))

        pinned_widgets = [
            widget for widget in widgets
            if widget.property("pin_right")
        ]
        widgets = [
            widget for widget in widgets
            if not widget.property("pin_right")
        ]

        columns = min(columns, len(widgets) + len(pinned_widgets))

        paired = self.adjacent_pair and all(widget in widgets for widget in self.adjacent_pair)
        if paired:
            columns = max(2, columns)
        index = 0
        for widget in widgets:
            if paired and widget is self.adjacent_pair[0] and index % columns == columns - 1:
                index += 1
            self.layout.addWidget(widget, index // columns, index % columns)
            index += 1

        if pinned_widgets:
            row, used_columns = divmod(index, columns)
            first_column = columns - min(columns, len(pinned_widgets))
            if used_columns > first_column:
                row += 1
            for index, widget in enumerate(pinned_widgets):
                row_offset, column = divmod(first_column + index, columns)
                self.layout.addWidget(widget, row + row_offset, column)

        for col in range(max(columns, self._last_columns)):
            self.layout.setColumnStretch(col, 1 if col < columns else 0)
        self._last_columns = columns


from PyQt6.QtMultimedia import QSoundEffect
from ui_sound import ButtonClickSoundFilter, SystemSoundManager
from sound_routing import set_active_sound_manager, get_active_sound_manager, safe_play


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

from bootstrap import ONLINE_PATCHES, ensure_dependencies, get_setting, save_setting
from config_manager import load_config, save_config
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
from ui_components import StreamToGui
from workers import NcamBonecrewInstallWorker, OSCamUpdateWorker, OSCamRevisionCheckWorker, S3InstallWorker, S4InstallWorker
from packaging.version import Version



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


