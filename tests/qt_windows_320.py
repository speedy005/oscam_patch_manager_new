"""Offline Qt regression tests. Use --native for just the local desktop."""
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
from unittest.mock import MagicMock


def matrix(native_only=False):
    # Start one process at a time from Windows itself. A printed final line
    # inside a worker does not prove that Qt or the interpreter has exited.
    cases = [("native",)] if os.name == "nt" or native_only else []
    if not native_only:
        cases.extend((str(w), str(h), str(dpi))
                     for w, h in ((1280, 720), (1920, 1080))
                     for dpi in (100, 125, 150, 175, 200))
    failed = []
    for case in cases:
        print("TEST", *case, flush=True)
        try:
            result = subprocess.run([sys.executable, "-B", "-u", str(Path(__file__).resolve()),
                                     "--worker", *case], stdin=subprocess.DEVNULL, timeout=120)
        except subprocess.TimeoutExpired:
            failed.append((case, "timeout"))
            print("TIMEOUT", *case, flush=True)
            continue
        if result.returncode:
            failed.append((case, result.returncode))
        else:
            print("PASS", *case, flush=True)
    print("FAILED" if failed else f"PASS {len(cases)}/{len(cases)}", failed, flush=True)
    return int(bool(failed))


def check(root, cleanup, width=None, height=None, percent=None, dialog_suite=None):
    native = width is None
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    for key in ("HOME", "USERPROFILE", "APPDATA", "LOCALAPPDATA", "XDG_DATA_HOME", "XDG_CONFIG_HOME"):
        os.environ[key] = str(root)
    if native:
        os.environ.pop("QT_SCALE_FACTOR", None)
        os.environ["QT_QPA_PLATFORM"] = "windows" if os.name == "nt" else "xcb"
    else:
        os.environ.update(QT_SCALE_FACTOR=str(percent / 100), QT_QPA_PLATFORM="offscreen:configfile=s.json")
        screen = dict(name="test", width=width, height=height, logicalDpi=96, logicalBaseDpi=96, dpr=1.)
        (root / "s.json").write_text(json.dumps(dict(screens=[screen])))

    def offline(*args, **kwargs):
        raise OSError("offline test")

    socket.socket.connect = socket.getaddrinfo = offline
    from PyQt6 import QtCore, QtMultimedia, QtWidgets as W
    from PyQt6.QtGui import QFont
    from PyQt6.QtTest import QTest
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
    print("Qt platform", app.platformName(), flush=True)
    if native:
        assert app.platformName() == ("windows" if os.name == "nt" else "xcb")
    else:
        assert abs(ratio - percent / 100) < .01
        assert abs(area.width() * ratio - width) <= 2 and abs(area.height() * ratio - height) <= 2
    gui.PatchManagerGUI._start_initial_status_checks = lambda self: None
    gui.auto_install_emoji_font = lambda: None
    gui.SystemSoundManager.play_login = lambda self: None
    gui.SystemSoundManager.play = lambda *args: False
    win = gui.PatchManagerGUI()
    sys.stdout, sys.stderr = sys.__stdout__, sys.__stderr__

    def settle():
        if native:
            QTest.qWait(60)
        for _ in range(6):
            app.processEvents()

    def f11():
        win.activateWindow()
        settle()
        if native:
            assert QTest.qWaitForWindowActive(win, 3000), "Main window did not activate"
        QTest.keyClick(win, QtCore.Qt.Key.Key_F11)
        settle()

    def shutdown():
        win.hide()
        win.sound_manager.shutdown()
        app.removeEventFilter(win.info_text)
        win.deleteLater()
        QtCore.QCoreApplication.sendPostedEvents(None, QtCore.QEvent.Type.DeferredDelete)
        app.processEvents()
        print("Qt cleanup complete", flush=True)

    cleanup.callback(shutdown)
    if dialog_suite is not None:
        return dialog_suite(win, root, app, area)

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

    def check_maximized():
        assert win.isMaximized() and not win.isFullScreen()
        if native:
            # Windows maximized borders can extend beyond the work area.
            assert area.adjusted(-2, -2, 2, 2).contains(win.geometry()), (area, win.geometry())
            return
        assert area.contains(win.geometry()), (area, win.geometry())
        # Fractional DPR may round the native frame outward by one logical pixel.
        assert area.adjusted(-1, -1, 1, 1).contains(win.frameGeometry())

    print("Checking maximized launch and F11", flush=True)
    win.show_saved_window()
    settle()
    check_maximized()
    f11()
    settle()
    assert win.isFullScreen()
    f11()
    settle()
    check_maximized()
    win.showNormal()
    if native:
        for size in (QtCore.QSize(480, 260), QtCore.QSize(320, 180)):
            win.resize(size)
            settle()
            assert win.size() == size and not win.isMaximized(), (win.size(), size)
    else:
        inspect(win, win.main_scroll)
    print("Checking InfoScreen", flush=True)
    from translations import TEXTS
    from live_console import LABELS
    console = win.info_text
    original = win.LANG
    for language in LABELS:
        win.LANG = language
        for key, level in (("zip_failed", "error"), ("git_revision_failed", "warning"),
                           ("zip_success", "success"), ("update_done", "status")):
            msg = TEXTS[language][key]
            win.append_info(msg, level)
            assert msg in console.toPlainText()
        win.progress_bar.setValue(10)
        win.progress_bar.setFormat("%p%")
        settle()
        assert LABELS[language][0] + " 10%" in console.toPlainText()
        win.progress_bar.setValue(0)
        settle()
    win.LANG = original
    win.append_info("S3 /opt/s3")
    assert "S3 /opt/s3" in console.toPlainText()
    for level in ("html", "info", "stdout", "stderr"):
        win.append_info(console, "https://demo:sampleXYZ@example.invalid/\n", level)
    console.append("<b>password:</b> sampleXYZ")
    win.append_info(console, "token=", "stdout")
    win.append_info(console, "sampleXYZ\n", "stdout")
    alert = W.QMessageBox(W.QMessageBox.Icon.Warning, "Test", "Test warning 321", parent=win)
    alert.show()
    settle()
    alert.hide()
    assert "Test warning 321" in console.toPlainText()
    assert "sampleXYZ" not in console.toPlainText()
    win.append_info(console, "line\n" * 10020, "stdout")
    settle()
    bar = console.verticalScrollBar()
    assert "S3 /opt/s3" in console.toPlainText() and bar.maximum() > 0
    bar.setValue(10)
    win.append_info("pause", "info")
    console.append("another")
    settle()
    assert bar.value() == 10, bar.value()
    bar.setValue(bar.maximum())
    win.append_info("follow", "info")
    settle()
    assert bar.value() == bar.maximum(), (bar.value(), bar.maximum())
    print("InfoScreen OK", flush=True)
    console.clear()
    if native:
        size = win.size()
        f11()
        assert win.isFullScreen()
        f11()
        assert not win.isFullScreen() and not win.isMaximized()
        QTest.qWait(250)
        assert win.size() == size, (win.size(), size)
        print("Maximize, resize and F11 OK", flush=True)
        return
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
    assert win.isMaximized()
    win.showNormal()
    settle()
    assert win.geometry() == before, (win.geometry(), before)
    f11()
    settle()
    assert win.isFullScreen()
    f11()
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
    check_maximized()
    win._window_settings.setValue("window/geometry", "invalid")
    win.hide()
    win.show_saved_window()
    settle()
    check_maximized()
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


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    args = sys.argv[1:]
    if not args or args == ["--native"]:
        sys.exit(matrix(bool(args)))
    if args[0] == "--worker":
        args = args[1:]
    import faulthandler
    print("Worker started", *args, flush=True)
    faulthandler.dump_traceback_later(90)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        from contextlib import ExitStack
        with ExitStack() as cleanup:
            check(Path(folder), cleanup, *([] if args == ["native"] else map(int, args)))
    faulthandler.cancel_dump_traceback_later()
