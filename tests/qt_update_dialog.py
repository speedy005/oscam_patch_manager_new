"""Offline update prompt regression matrix, without fetching or installing updates."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]


def check(width, height, dpi):
    sys.path.insert(0, str(ROOT))
    from PyQt6.QtCore import Qt, QSize
    from PyQt6.QtGui import QFont, QTextCursor
    from PyQt6.QtTest import QTest
    from PyQt6.QtWidgets import QApplication, QDialogButtonBox, QPlainTextEdit, QWidget, QLabel
    from gui_screen_fit import ScreenDialog
    from translations import TEXTS
    import update_changelog as update

    with tempfile.TemporaryDirectory() as tmp:
        old = Path.cwd()
        try:
            os.chdir(tmp)
            screen = dict(name="test", width=width, height=height, logicalDpi=96, logicalBaseDpi=96, dpr=1.)
            Path("screen.json").write_text(json.dumps(dict(screens=[screen])))
            app = QApplication([])
        finally:
            os.chdir(old)
    app.setStyle("Fusion")
    app.setFont(QFont("Segoe UI", 9))
    owner = QWidget()
    area = app.primaryScreen().availableGeometry()
    assert abs(app.primaryScreen().devicePixelRatio() - dpi / 100) < .01
    assert abs(area.width() * dpi / 100 - width) < 2
    assert abs(area.height() * dpi / 100 - height) < 2

    def settle():
        for _ in range(5):
            app.processEvents()

    def inspect(dialog):
        dialog.show()
        settle()
        frame = dialog.frameGeometry()
        assert area.adjusted(-1, -1, 1, 1).contains(frame), (lang, frame, area)
        assert (frame.center() - area.center()).manhattanLength() <= 3, (lang, frame, area)
        if area.width() >= 992 and area.height() >= 792:
            # Fractional display scaling can round a logical pixel on the trip through native geometry.
            expected = QSize(min(650, round(area.width() * .58)), min(450, round(area.height() * .62)))
            assert abs(dialog.width()-expected.width()) <= 1 and abs(dialog.height()-expected.height()) <= 1, (dialog.size(),expected)
        box = dialog.findChild(QDialogButtonBox)
        editor = dialog.findChild(QPlainTextEdit)
        assert editor.isReadOnly() and editor.toPlainText() == notes
        install, later = [next(b for b in box.buttons() if b.text() == t) for t in update.TEXT[lang][:2]]
        assert later.isDefault() and not install.autoDefault()
        initial = dialog.size()
        for size in (initial, dialog.minimumSize(), initial):
            dialog.resize(size)
            settle()
            # Fractional display scaling can round a logical edge by one pixel.
            tolerance = int(dpi % 100 != 0)
            assert abs(dialog.width()-size.width()) <= tolerance and abs(dialog.height()-size.height()) <= tolerance, (dialog.size(), size)
            assert editor.viewport().height() >= editor.fontMetrics().height()
            widgets = dialog.findChildren(QLabel, options=Qt.FindChildOption.FindDirectChildrenOnly) + [editor, box]
            for i, widget in enumerate(widgets):
                assert dialog.rect().contains(widget.geometry()), (lang, size, widget.geometry())
                assert all(not widget.geometry().intersects(other.geometry()) for other in widgets[:i])
                if isinstance(widget, QLabel):
                    assert widget.height() >= widget.heightForWidth(widget.width()), (lang, size, widget.geometry(), widget.heightForWidth(widget.width()))
            previous = box.geometry()
            bar = editor.verticalScrollBar()
            assert bar.maximum() > 0 and editor.horizontalScrollBar().maximum() == 0
            for end in (True, False):
                cursor = editor.textCursor()
                cursor.movePosition(QTextCursor.MoveOperation.End if end else QTextCursor.MoveOperation.Start)
                for _ in range(5):
                    bar.setValue(bar.maximum() if end else 0)
                    settle()
                assert box.geometry() == previous
                assert editor.viewport().rect().intersects(editor.cursorRect(cursor)), (lang, size, editor.cursorRect(cursor), bar.value(), bar.maximum())
                for button in (install, later):
                    assert button.visibleRegion().contains(button.rect())
                    assert button.width() >= button.sizeHint().width()
                    assert button.height() >= button.sizeHint().height()
        QTest.keyClick(dialog, Qt.Key.Key_Return)
        assert not dialog.isVisible() and dialog.result() == 0
        dialog.show()
        settle()
        install.click()
        return dialog.result()

    def deliver(job):
        job.result.ready.emit(notes)

    with patch.object(ScreenDialog, "exec", inspect), patch.object(update, "QThreadPool") as pool:
        pool.globalInstance.return_value.start.side_effect = deliver
        assert set(update.TEXT) == {"de", "en", "it", "gr", "pl", "tr", "es", "pt"}
        for lang in update.TEXT:
            owner.LANG = lang
            t = TEXTS[lang]
            summary = (f"{t['update_msg']}\n\n{t['new_version_label']}: v3.2.1\n"
                       f"{t['old_version_label']}: v3.2.0")
            notes = (summary + "\n") * 60 + "X" * 300
            assert update.confirm_update(owner, "3.2.1", t["update_title"], summary)
    print("PASS", width, height, dpi, "8 languages", flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    if len(sys.argv) > 1:
        check(*map(int, sys.argv[1:]))
    else:
        for w, h in ((1024, 600), (1280, 720), (1920, 1080), (2560, 1440), (3840, 2160)):
            for scale in (50, 75, 100, 125, 150, 175, 200):
                env = dict(os.environ, QT_SCALE_FACTOR=str(scale / 100),
                           QT_QPA_PLATFORM="offscreen:configfile=screen.json",
                           PYTHONPATH=os.pathsep.join(map(str, (ROOT, Path.cwd()))))
                subprocess.run([sys.executable, "-B", str(Path(__file__).resolve()), str(w), str(h),
                                str(scale)], env=env, timeout=40, check=True)
