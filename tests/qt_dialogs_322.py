"""Offline Windows regression tests for translated dialogs and scrolling."""
import sys
import tempfile
from pathlib import Path
from contextlib import ExitStack
from unittest.mock import patch
import inspect
import subprocess
from qt_windows_320 import check


def exercise(win, root, app, area):
    from PyQt6 import QtWidgets as W, QtCore as C
    from translations import TEXTS
    from webif_style_preview import WebIFStylePreview
    from gui_screen_fit import ScreenDialog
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
    failures = set()
    import gc
    import traceback
    def callback_error(kind, error, tb):
        traceback.print_exception(kind, error, tb, file=sys.__stdout__)
        failures.add(('callback', str(error)))
    sys.excepthook = callback_error
    import faulthandler
    faulthandler.dump_traceback_later(120, exit=True)
    def close_unexpected():
        active = app.activeModalWidget()
        if isinstance(active, W.QMessageBox):
            print("unexpected", ascii(active.text()[:90]), flush=True)
            active.reject()
    guard = C.QTimer()
    guard.timeout.connect(close_unexpected)
    guard.start(250)
    def settle():
        for _ in range(3):
            app.processEvents()

    def audit(window, scroll=None):
        window.show()
        settle()
        scroll = scroll or window.scroll
        for size in (window.size(), C.QSize(320, 180)):
            window.resize(size)
            settle()
            body = scroll.widget()
            for item in body.findChildren(W.QWidget):
                if not item.isVisible() or item.window() != window:
                    continue
                if isinstance(item, W.QLabel):
                    if not item.text() or item.textFormat() == C.Qt.TextFormat.RichText:
                        continue
                    if item.wordWrap():
                        if item.height() + 2 < item.heightForWidth(item.width()):
                            failures.add((name, 'wrap', item.text()[:24], item.height(), item.heightForWidth(item.width())))
                    elif item.width() + 2 < item.minimumSizeHint().width():
                        failures.add((name, 'label', item.text()[:24], item.width(), item.minimumSizeHint().width()))
                    continue
                if not isinstance(item, (W.QAbstractButton, W.QComboBox, W.QLineEdit, W.QAbstractSpinBox)):
                    continue
                if isinstance(item, W.QAbstractButton) and item.text():
                    hint = item.minimumSizeHint()
                    if item.width() + 1 < hint.width() or item.height() + 1 < hint.height():
                        failures.add((name, 'button', item.text()[:30], item.width(), hint.width(), item.height(), hint.height()))
                if not item.visibleRegion().contains(item.rect().center()):
                    scroll.ensureWidgetVisible(item, 0, 0)
                    scroll.reveal_control(item)
                    settle()
                if not item.visibleRegion().contains(item.rect().center()):
                    failures.add((name, 'unreachable', item.objectName(), item.width(), item.height()))
        window.hide()

    for lang in ('de', 'en', 'it', 'gr', 'pl', 'tr'):
        win.LANG = lang
        win.TEXT = TEXTS[lang]
        count = 0
        for factory in (PatchDiffViewer, MusicPlayerWindow, HelpCenterDialog, GithubConfigDialog,
                        CyberCenterDialog, AchievementDialog, AIAssistantDialog, BackupExplorerDialog,
                        BuildStatisticsDialog, CyberTerminalDialog, GitHubActionsDialog, PublicActionsDialog,
                        PatchCompatibilityDialog, PatchDoctorDialog, PatchRadarDialog, SmartNotificationsDialog,
                        StartupSettingsDialog, SystemDashboardDialog, UpdateTimeMachineDialog, WeatherWindow,
                        lambda owner: WebIFStyleManager(owner, {}, root),
                        lambda owner: SourceDialog(owner, (root, "0" * 40))):
            kwargs = {'language': lang} if 'language' in inspect.signature(factory).parameters else {}
            child = factory(win, **kwargs)
            name = type(child).__name__
            if isinstance(child, WebIFStyleManager):
                # Exercise preview controls without starting a browser process.
                from unittest.mock import MagicMock
                class BrowserPlaceholder(W.QWidget):
                    urlChanged = C.pyqtSignal(C.QUrl)
                    setPage = setZoomFactor = MagicMock()

                with ExitStack() as preview_stack:
                    for part in ('QWebEngineProfile', 'PreviewResources', 'OfflineRequests', 'PreviewPage'):
                        preview_stack.enter_context(patch('webif_style_preview.' + part))
                    preview_stack.enter_context(patch('webif_style_preview.QWebEngineView', BrowserPlaceholder))
                    preview_stack.enter_context(patch.object(WebIFStylePreview, 'change_style'))
                    name = 'WebIFStylePreview'
                    preview = WebIFStylePreview(child, child.style.currentIndex())
                    try:
                        audit(preview)
                        count += 1
                    finally:
                        preview._disposed = True
                        preview.deleteLater()
                name = type(child).__name__
                for i in range(child.tabs.count()):
                    child.tabs.setCurrentIndex(i)
                    audit(child, child.tabs.currentWidget())
            else:
                audit(child)
                if isinstance(child, PatchDiffViewer):
                    child.tabs.setCurrentIndex(1)
                    audit(child)
            child.deleteLater()
            C.QCoreApplication.sendPostedEvents(None, C.QEvent.Type.DeferredDelete)
            count += 1
        from gui_helpers import patch_selection
        from gui_scaling import show_scaling_settings
        from renew_status_dialog import show_renew_status_dialog
        from ui_sound import show_sound_test
        from local_git_diagnostics import show_local_git_diagnostics
        from patch_automation_dialogs import request_password
        from gui_screen_fit import ControlScrollArea

        from source_review_dialog import show_source_review
        from gui_logs import _log_ui_text
        win.build_log_dir = str(root)
        for log in ("a.log", "b.log"):
            (root / log).write_text("warning: test\nerror: test\n")
        sha = "a" * 40

        def command(args, **kwargs):
            result = ""
            if "--show-toplevel" in args:
                result = str(root)
            if "--verify" in args:
                result = sha
            if "log" in args:
                result = sha + "\t2026-01-01\tLocal sample"
            return subprocess.CompletedProcess(args, 0, result, "")

        def inspect_modal(dialog):
            nonlocal count
            count += 1
            audit(dialog, dialog.findChild(ControlScrollArea))
            if dialog.windowTitle() == _log_ui_text(win, 'dialog_995'):
                table = dialog.findChild(W.QTableWidget)
                assert table.rowCount() == 2
                table.setCurrentCell(0, 0)
                table.selectAll()
                table.cellDoubleClicked.emit(0, 0)
                for key in ('ui_1429', 'ui_1432', 'ui_1435', 'ui_1438', 'ui_1441'):
                    next(b for b in dialog.findChildren(W.QPushButton)
                         if b.text() == _log_ui_text(win, key)).click()
            dialog.deleteLater()
            return W.QDialog.DialogCode.Rejected

        sample = root / 'sample.patch'
        sample.write_text("test\n")
        with ExitStack() as mocks:
            for target, replacement in (
                ('subprocess.run', command), ('gui_core.find_git_executable', lambda: 'git'),
                ('gui_core.STREAMREPO', str(root)), ('paths.EMU_SOURCE_DIR', str(root)),
                ('paths.checkout_snapshot', lambda *args: sha),
                ('gui_core.ensure_git_repository', lambda *a, **k: None),
                ('gui_core.load_github_config', lambda: {}),
                ('oscam_source_integration.stream_master', lambda *a, **k: sha),
                ('oscam_upstream_replay.fetch_emu_branch', lambda *a, **k: sha),
            ):
                mocks.enter_context(patch(target, replacement))
            with patch.object(ScreenDialog, 'exec', inspect_modal), \
                 patch.object(win, '_published_patch_path', return_value=sample), \
                 patch.object(W.QMessageBox, 'critical', side_effect=AssertionError('unexpected error')), \
                 patch.object(W.QMessageBox, 'warning', side_effect=AssertionError('unexpected warning')):
                for action in (win.show_info, win._choose_patch_create_mode, win._analyze_latest_build_log_impl,
                               win.checkout_streamboard_revision, win.checkout_emu_revision, lambda: show_source_review(win), win.open_event_history_viewer,
                               win._open_build_log_history_impl, win.open_diagnostics_dialog,
                               win.edit_patch_header, win.show_patch_automation,
                               lambda: show_scaling_settings(win), lambda: show_renew_status_dialog(win),
                               lambda: show_sound_test(win), lambda: show_local_git_diagnostics(win, root),
                               lambda: patch_selection(win, root / 'test.json'),
                               lambda: request_password(win, 'Test', 'Test')):
                    before = count
                    name = action.__name__
                    action()
                    assert count > before, name
                    C.QCoreApplication.sendPostedEvents(None, C.QEvent.Type.DeferredDelete)
        gc.collect()
        settle()
        assert count == 46, count
        print(lang, count, flush=True)
    guard.stop()
    for timer in win.findChildren(C.QTimer):
        timer.stop()
    for problem in sorted(failures):
        print('ISSUE', ascii(problem), flush=True)
    faulthandler.cancel_dump_traceback_later()
    assert not failures, len(failures)
    return failures


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O')
    if len(sys.argv) == 1:
        for dpi in (100, 125, 150, 175, 200):
            subprocess.run([sys.executable, '-B', '-u', __file__, str(dpi)], timeout=150, check=True)
    else:
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        from qt_webengine_runtime import prepare_webengine
        assert prepare_webengine()
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder, ExitStack() as stack:
            problems = check(Path(folder), stack, 1280, 720, int(sys.argv[1]), dialog_suite=exercise)
        assert not problems, problems
        print('PASS', sys.argv[1])
