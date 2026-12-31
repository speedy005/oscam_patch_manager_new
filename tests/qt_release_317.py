"""Offline Qt integration checks. Run with python -B tests/qt_release_317.py."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace
from unittest.mock import patch, MagicMock

def main():
    tmp = tempfile.TemporaryDirectory()
    root = Path(tmp.name).resolve()
    os.environ.update(QT_QPA_PLATFORM="offscreen", HOME=str(root), USERPROFILE=str(root),
                      XDG_CONFIG_HOME=str(root), XDG_DATA_HOME=str(root),
                      APPDATA=str(root), LOCALAPPDATA=str(root), GIT_CONFIG_GLOBAL=os.devnull,
                      GIT_CONFIG_NOSYSTEM="1", GIT_TERMINAL_PROMPT="0")
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from PyQt6.QtCore import Qt
    from PyQt6.QtTest import QTest
    from PyQt6.QtWidgets import QApplication, QComboBox, QLabel, QProgressBar, QPushButton, QWidget

    import emu_review
    import git_patch
    import gui_layout
    import paths
    import sound_routing
    import source_review_dialog
    import ui_sound
    import workflow_comparison as workflow
    from gui_screen_fit import AdaptiveDialog
    from renew_status_dialog import create_dialog_text

    app = QApplication([])
    app.setQuitOnLastWindowClosed(False)
    events = []
    logs = []


    class Owner(QWidget, gui_layout.PatchManagerLayoutMixin):
        LANG = "de"
        info_text = None
        current_config = {}

        def append_info(self, widget, text, level="info"):
            logs.append(text)


    owner = Owner()
    owner.progress_bar = QProgressBar(owner)
    # This test checks routing and mute semantics only, never audio output.
    effect = MagicMock()
    effect.return_value.isPlaying.return_value = False
    # Device enumeration also runs on the deferred 750 ms and 2 s timers.
    with patch.object(ui_sound, "QSoundEffect", effect), patch.object(ui_sound, "QMediaDevices", MagicMock()):
        manager = ui_sound.SystemSoundManager(owner)
        try:
            manager._play_on_gui = lambda name: events.append(name) or True
            sound_routing.set_active_sound_manager(manager)
            clicks = ui_sound.ButtonClickSoundFilter(manager, owner)
            app.installEventFilter(clicks)


            def wait_until(predicate):
                for _ in range(3000):
                    app.processEvents()
                    if predicate():
                        return
                    QTest.qWait(10)
                raise AssertionError("Worker timeout")


            def review(dialog):
                dialog.show()
                app.processEvents()
                combo = dialog.findChild(QComboBox, "emuReviewTarget")
                branch = dialog.findChild(QLabel, "emuReviewBranch")
                status = dialog.findChild(QLabel, "emuReviewAccess")
                button = dialog.findChild(QPushButton, "emuCheckAccess")
                assert combo.count() == 2 and "master" in branch.text()
                combo.setCurrentIndex(1)
                assert "test/branch" in branch.text() and not check.called
                QTest.mouseClick(button, Qt.MouseButton.LeftButton)
                assert not combo.isEnabled()
                wait_until(combo.isEnabled)
                check.assert_called_once_with("test/two", "test/branch")
                assert status.text() == emu_review.result_text(owner.LANG, (True, True))
                combo.setCurrentIndex(0)
                assert status.text() == emu_review.labels(owner.LANG)[3]
                dialog.reject()
                return 0


            for lang in ("de", "en", "gr", "it", "pl", "tr"):
                owner.LANG = lang
                with patch.object(emu_review, "saved_targets", return_value=[
                        ("test/one", "master"), ("test/two", "test/branch")]), \
                        patch.object(emu_review, "check_access", return_value=(True, True)) as check, \
                        patch.object(AdaptiveDialog, "exec", review):
                    owner.show_emu_source_review()

            git = shutil.which("git")
            assert git
            source, changed = root / "base", root / "changed"
            source.mkdir()


            def run(cwd, *args):
                subprocess.run([git, "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                                *args], cwd=cwd, check=True, capture_output=True)


            run(source, "init", "-q", "--template=", "-b", "master")
            (source / "globals.h").write_bytes(b'#define CS_VERSION "1.2.3-12345"\n')
            (source / "module-webif.c").write_bytes(b"before\n")
            (source / "module-emulator-osemu.h").write_bytes(b"#define EMU_VERSION 803\n")
            run(source, "add", ".")
            run(source, "commit", "-qm", "base")
            run(root, "clone", "-q", str(source), str(changed))
            (changed / "module-webif.c").write_bytes(b"after\n")
            (changed / "module-emulator-osemu.h").write_bytes(b"#define EMU_VERSION 803\n")
            run(changed, "add", ".")
            run(changed, "commit", "-qm", "target")
            output = root / "out" / "oscam-emu-803.patch"
            output.parent.mkdir()
            paths.APP_PATHS = git_patch.APP_PATHS = SimpleNamespace(install_dir=root, patch_file=output.parent / "oscam-emu.patch", output_dir=output.parent)
            git_patch.STREAMREPO = str(root / "absent")
            paths.STREAM_REPO_CHOICES = {"test": str(source)}
            git_patch.get_selected_stream_repo_url = lambda: str(source)
            workflow.UPSTREAM = str(source)
            original_run = workflow._run


            def local_run(executable, repo, *args, **kwargs):
                if args[0] == "fetch":
                    assert not any("://" in arg for arg in args)
                    kwargs["local_fetch"] = True
                return original_run(executable, repo, *args, **kwargs)


            workflow._run = local_run
            owner.LANG = "de"


            def choose(dialog):
                dialog.show()
                app.processEvents()
                buttons = [b for b in dialog.findChildren(QPushButton) if b.property("patch_choice_sound")]
                assert len(buttons) == 5
                if mode == "escape":
                    QTest.keyClick(dialog, Qt.Key.Key_Escape)
                else:
                    text = create_dialog_text(owner.LANG)[mode]
                    if mode in (2,3):
                        text += " · EMU 803"
                    button = next(b for b in buttons if b.text() == text)
                    QTest.mouseClick(button, Qt.MouseButton.LeftButton)
                return dialog.result()


            with patch("patch_format.load_github_config", return_value={}), \
                    patch("git_manager.find_git_executable", return_value=git), \
                    patch.object(git_patch, "find_git_executable", return_value=git), \
                    patch.object(AdaptiveDialog, "exec", choose):
                for mode in (2, 3):
                    for path, end in ((changed, "patch_success"), (source, "patch_notice"),
                                      (root / "missing", "patch_error")):
                        workflow.TARGETS[803] = str(path)
                        git_patch.target_source = lambda gui: (str(path), "master")
                        for enabled in (True, False):
                            manager.set_enabled(enabled)
                            events.clear()
                            logs.clear()
                            owner._choose_patch_create_mode()
                            wait_until(lambda: getattr(owner, "_patch_create_worker", None) is None)
                            expected = ["click", "patch_start", end] if enabled else []
                            assert events == expected, (mode, events, expected, logs[-2:])
                            if end == "patch_success":
                                assert output.is_file() and b"module-webif.c" in output.read_bytes()
                for mode in (6, "escape"):
                    for enabled in (True, False):
                        manager.set_enabled(enabled)
                        events.clear()
                        owner._choose_patch_create_mode()
                        assert events == (["warning"] if enabled else [])
                        assert owner._patch_create_worker is None

            app.removeEventFilter(clicks)
            print("PASS: six read-only dialogs, both Git workers, click/start/result, cancel/Escape and mute")
        finally:
            manager.shutdown()
            tmp.cleanup()


if __name__ == "__main__":
    main()
