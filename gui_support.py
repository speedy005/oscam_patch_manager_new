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
        self._last_units = layout.columnCount()
        container.installEventFilter(self)
        QTimer.singleShot(0, self.reflow)

    def eventFilter(self, obj, event):
        if ((obj is self.container and event.type() == QEvent.Type.Resize)
                or (obj is not self.container and event.type() in
                    (QEvent.Type.ShowToParent, QEvent.Type.HideToParent))):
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

        # Hidden actions stay connected, but must not reserve a visible cell.
        active, hidden = [], []
        for widget in widgets:
            widget.installEventFilter(self)
            (hidden if widget.isHidden() is True else active).append(widget)
        active.sort(key=lambda button: bool(button.property("pin_right")))
        scaling = getattr(self.parent(), "interface_scale", None)
        factor = getattr(scaling, "percent", 100) / 100
        minimum = max((max(w.sizeHint().width(), w.minimumWidth()) for w in active), default=1)
        ideal = max(round(self.min_item_width * factor), minimum)
        count = len(active)
        columns = max(1, min(count, (available + spacing) // (ideal + spacing)))
        # A complete extra column is preferable to a sparse last row.
        if (count % columns and count % (columns + 1) == 0
                and (columns + 1) * (max(minimum, round(ideal * .8)) + spacing) <= available + spacing):
            columns += 1
        rows = max(1, (count + columns - 1) // columns)
        small, extra = divmod(count, rows)
        # Shared subdivisions let each row use the complete inner width.
        units = max(1, small * (small + 1) if extra else small)
        index = 0
        for row in range(rows):
            size = small + int(row < extra)
            span = units // max(1, size)
            for cell in range(size):
                self.layout.addWidget(active[index], row, cell * span, 1, span)
                index += 1
        for offset, widget in enumerate(hidden):
            self.layout.addWidget(widget, rows + offset, 0, 1, units)
        for col in range(max(units, vars(self).get("_last_units", 0))):
            self.layout.setColumnStretch(col, int(col < units))
        self._last_units = units
        self._last_columns = max(1, small + bool(extra))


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


