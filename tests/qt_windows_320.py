"""Offline Windows/Qt regression matrix. Each virtual desktop gets a fresh process."""
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
from unittest.mock import MagicMock


def matrix():
    failed = []
    for width, height in ((1280, 720), (1920, 1080)):
        for percent in (100, 125, 150, 175, 200):
            case = f"{width}x{height} {percent}%"
            print("TEST", case, flush=True)
            try:
                result = subprocess.run([sys.executable, "-B", "-u", __file__,
                                         str(width), str(height), str(percent)], timeout=120)
                if result.returncode:
                    failed.append(case)
            except subprocess.TimeoutExpired:
                failed.append(case + " timeout")
    print("FAILED" if failed else "PASS 10/10", failed)
    return int(bool(failed))


def check(root, width, height, percent):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    for key in ("HOME", "USERPROFILE", "APPDATA", "LOCALAPPDATA", "XDG_DATA_HOME", "XDG_CONFIG_HOME"):
        os.environ[key] = str(root)
    os.environ.update(QT_SCALE_FACTOR=str(percent / 100), QT_QPA_PLATFORM="offscreen:configfile=s.json")
    screen = dict(name="test", width=width, height=height, logicalDpi=96, logicalBaseDpi=96, dpr=1.)
    (root / "s.json").write_text(json.dumps(dict(screens=[screen])))

    def offline(*args, **kwargs):
        raise OSError("offline test")

    socket.socket.connect = socket.getaddrinfo = offline
    from PyQt6 import QtCore, QtMultimedia, QtWidgets as W
    from PyQt6.QtGui import QFont
    settings = QtCore.QSettings
    # Explicit organization/application constructors otherwise use the Windows registry.
    QtCore.QSettings = lambda org, app: settings(str(root / f"{org}-{app}.ini"), settings.Format.IniFormat)
    for name in ("QAudioOutput", "QMediaDevices", "QMediaPlayer", "QSoundEffect"):
        setattr(QtMultimedia, name, MagicMock())
    from paths import APP_PATHS
    APP_PATHS.ensure_user_dirs()
    import gui
    old = Path.cwd()
    os.chdir(root)
    try:
        app = W.QApplication([])
    finally:
        os.chdir(old)
    app.setStyle("Fusion")
    if os.name == "nt":
        from PyQt6.QtGui import QFontDatabase
        for font in ("segoeui", "segoeuib", "arial", "arialbd", "consola", "consolab"):
            QFontDatabase.addApplicationFont(str(Path(os.environ["WINDIR"]) / "Fonts" / (font + ".ttf")))
    app.setFont(QFont("Segoe UI", 9))
    app.setQuitOnLastWindowClosed(False)
    screen = app.primaryScreen()
    area = screen.availableGeometry()
    ratio = screen.devicePixelRatio()
    print("logical", area, "DPR", ratio)
    assert abs(ratio - percent / 100) < .01
    assert abs(area.width() * ratio - width) <= 2 and abs(area.height() * ratio - height) <= 2
    gui.PatchManagerGUI._start_initial_status_checks = lambda self: None
    gui.auto_install_emoji_font = lambda: None
    gui.SystemSoundManager.play_login = lambda self: None
    gui.SystemSoundManager.play = lambda *args: False
    win = gui.PatchManagerGUI()
    sys.stdout, sys.stderr = sys.__stdout__, sys.__stderr__

    def settle():
        for _ in range(6):
            app.processEvents()

    def inspect(window, scroll):
        settle()
        assert area.contains(window.frameGeometry()), (window, window.frameGeometry(), area)
        assert not window.isFullScreen()
        for size in (window.size(), QtCore.QSize(480, 260), QtCore.QSize(320, 180)):
            window.resize(size)
            settle()
            assert window.size() == size, (window, window.size(), size)
            view = scroll.viewport()
            count = 0
            for control in scroll.widget().findChildren(W.QWidget):
                if not isinstance(control, (W.QAbstractButton, W.QComboBox, W.QLineEdit,
                                            W.QSlider, W.QAbstractSpinBox, W.QTabBar)):
                    continue
                if not control.isVisible() or control.window() != window:
                    continue
                # Text editors may scroll only to the insertion cursor.
                # Exercise the actual scroll range after deferred layout changes.
                for _ in range(3):
                    scroll.ensureWidgetVisible(control, 0, 0)
                    if hasattr(scroll, "reveal_control"):
                        scroll.reveal_control(control)
                    settle()
                    if control.visibleRegion().contains(control.rect().center()):
                        break
                center = control.rect().center()
                assert view.rect().contains(control.mapTo(view, center)) and control.visibleRegion().contains(center), (
                    type(window).__name__, control, control.objectName(), control.geometry(),
                    control.mapTo(view, center), control.visibleRegion().boundingRect(),
                    scroll.widget().size(), size)
                count += 1
            print(type(window).__name__, size, "controls", count)
            assert count > (20 if window is win else 0)

    win.show_saved_window()
    inspect(win, win.main_scroll)
    win.resize(460, 240)
    win.move(24, 32)
    settle()
    before = win.geometry()
    win._save_window_state()
    win.hide()
    win.resize(360, 200)
    win.move(2, 2)
    win.show_saved_window()
    settle()
    assert win.geometry() == before, (win.geometry(), before)
    win._toggle_fullscreen()
    settle()
    assert win.isFullScreen()
    win._toggle_fullscreen()
    settle()
    assert not win.isFullScreen()
    win.showMaximized()
    settle()
    win._save_window_state()
    win.hide()
    win.show_saved_window()
    settle()
    assert win.isMaximized()
    win.showNormal()
    settle()
    win.showFullScreen()
    settle()
    win._window_settings.setValue("window/geometry", win.saveGeometry())
    win.hide()
    win.showNormal()
    win.hide()
    win.show_saved_window()
    settle()
    assert not win.isFullScreen() and area.contains(win.frameGeometry())
    win._window_settings.setValue("window/geometry", "invalid")
    win.hide()
    win.show_saved_window()
    settle()
    assert not win.isFullScreen() and area.contains(win.frameGeometry())
    from patch_diff_viewer import PatchDiffViewer
    from music_player import MusicPlayerWindow
    from help_center import HelpCenterDialog
    from dialogs_splash import GithubConfigDialog
    from cyber_center import CyberCenterDialog
    from achievement_system import AchievementDialog
    from ai_assistant import AIAssistantDialog
    from backup_explorer import BackupExplorerDialog
    from build_statistics import BuildStatisticsDialog
    from cyber_terminal import CyberTerminalDialog
    from github_actions_dialog import GitHubActionsDialog, PublicActionsDialog
    from patch_compatibility_scanner import PatchCompatibilityDialog
    from patch_doctor_dialog import PatchDoctorDialog
    from patch_radar import PatchRadarDialog
    from smart_notifications import SmartNotificationsDialog
    from startup_settings import StartupSettingsDialog
    from system_dashboard import SystemDashboardDialog
    from update_timemachine import UpdateTimeMachineDialog
    from weather import WeatherWindow
    from webif_style_manager import WebIFStyleManager
    from source_upload import SourceDialog
    WeatherWindow.load_weather = lambda self: None
    PatchRadarDialog.refresh_scan = lambda self: None
    SystemDashboardDialog.refresh_data = lambda self: None
    BackupExplorerDialog.refresh_backups = lambda self: None
    SmartNotificationsDialog.refresh_notifications = lambda self: None
    UpdateTimeMachineDialog.refresh_archives = lambda self: None
    BuildStatisticsDialog.refresh_statistics = lambda self: None
    for factory in (PatchDiffViewer, MusicPlayerWindow, HelpCenterDialog, GithubConfigDialog,
                    CyberCenterDialog, AchievementDialog, AIAssistantDialog, BackupExplorerDialog,
                    BuildStatisticsDialog, CyberTerminalDialog, GitHubActionsDialog, PublicActionsDialog,
                    PatchCompatibilityDialog, PatchDoctorDialog, PatchRadarDialog, SmartNotificationsDialog,
                    StartupSettingsDialog, SystemDashboardDialog, UpdateTimeMachineDialog, WeatherWindow,
                    lambda owner: WebIFStyleManager(owner, {}, root),
                    lambda owner: SourceDialog(owner, (root, "0" * 40))):
        child = factory(win)
        child.show()
        if isinstance(child, WebIFStyleManager):
            for i in range(child.tabs.count()):
                child.tabs.setCurrentIndex(i)
                inspect(child, child.tabs.currentWidget())
        else:
            inspect(child, child.scroll)
        if isinstance(child, PatchDiffViewer):
            child.tabs.setCurrentIndex(1)
            inspect(child, child.scroll)
        if isinstance(child, (PatchDiffViewer, MusicPlayerWindow)):
            child.move(20, 28)
            settle()
            saved = child.geometry()
            child.close()
            settle()
            reopened = factory(win)
            reopened.show()
            settle()
            assert reopened.geometry() == saved, (factory, saved, reopened.geometry())
            reopened.close()
        else:
            child.hide()
        settle()
    win.hide()
    print("PASS", width, height, percent)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    if len(sys.argv) == 1:
        sys.exit(matrix())
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        check(Path(folder), *map(int, sys.argv[1:]))
