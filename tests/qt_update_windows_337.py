"""Offline geometry, settings and live palette tests of the two user update dialogs."""
from pathlib import Path
import json
import os
import subprocess
import sys
import tempfile
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]


def verify(width, height, dpi):
    sys.path.insert(0, str(ROOT))
    from PyQt6.QtCore import QEvent, QSettings, QSize, Qt
    from PyQt6.QtGui import QFont
    from PyQt6.QtWidgets import (QApplication, QComboBox, QDialogButtonBox, QLabel,
                                 QPlainTextEdit, QProgressBar, QWidget)
    from gui_screen_fit import ScreenDialog
    from themes import DIFF_COLORS
    from translations import TEXTS
    from release_text import label
    import update_changelog as update

    app = QApplication([])
    app.setStyle("Fusion")
    app.setFont(QFont("Segoe UI", 9))
    area = app.primaryScreen().availableGeometry()
    assert abs(app.primaryScreen().devicePixelRatio()-dpi/100)<.01
    assert abs(area.width()*dpi/100-width)<2 and abs(area.height()*dpi/100-height)<2
    owner = QWidget()
    owner.color_box = QComboBox(owner)
    owner.color_box.addItems(list(DIFF_COLORS))
    assert owner.color_box.count() == 85 and len(update.TEXT)==8
    palettes = list(DIFF_COLORS)
    settings = str(Path.cwd()/"isolated.ini")
    owner._window_settings = QSettings(settings,QSettings.Format.IniFormat)
    keys = ("window/update_prompt_size", "window/install_log_size")

    def settle():
        for _ in range(4):
            app.processEvents()

    def inspect(dialog, log=False):
        dialog.show()
        settle()
        editor = dialog.findChild(QPlainTextEdit)
        assert editor.isReadOnly()
        if log:
            bar=dialog.findChild(QProgressBar)
            assert bar.accessibleName()==label(lang,"log")
            for value in (0,49,100):
                dialog.advance(value)
                assert bar.value()==value and f"{value} %" in [x.text() for x in dialog.findChildren(QLabel)]
            dialog.append_event(notes)
        else:
            buttons=dialog.findChild(QDialogButtonBox).buttons()
            assert sorted(x.text() for x in buttons)==sorted(update.TEXT[lang][:2])
        for theme in palettes:
            owner.color_box.setCurrentText(theme)
            settle()
            context=(lang,theme,log,width,height,dpi)
            assert DIFF_COLORS[theme]["window_bg"].lower() in dialog.styleSheet().lower(),context
            assert area.adjusted(-1,-1,1,1).contains(dialog.frameGeometry()),context
            assert editor.viewport().height()>=editor.fontMetrics().height(),context
            assert editor.toPlainText()==notes and editor.verticalScrollBar().maximum()>0,context
            if log:
                assert bar.isVisible() and bar.visibleRegion().contains(bar.rect()),context
                for item in dialog.findChildren(QLabel):
                    assert item.isVisible() and item.height()>=item.heightForWidth(item.width()),context
            else:
                for button in buttons:
                    assert button.visibleRegion().contains(button.rect()) and button.width()>=button.sizeHint().width(),context
        dialog.reject()
        dialog.deleteLater()
        return 0

    with patch.object(ScreenDialog,"exec",inspect),patch.object(update,"QThreadPool") as pool:
        pool.globalInstance.return_value.start.side_effect=lambda job:job.result.ready.emit(notes)
        for lang in update.TEXT:
            owner.LANG=lang
            notes=(TEXTS[lang]["update_msg"]+"\n")*80+"X"*300
            assert not update.confirm_update(owner,"3.3.7",TEXTS[lang]["update_title"],TEXTS[lang]["update_msg"])
            inspect(update.installation_window(owner,lang,"3.3.7"),True)
            app.sendPostedEvents(None,QEvent.Type.DeferredDelete)

    # Reopen with separate persisted sizes, then challenge both with stale oversized settings.
    for log,key in enumerate(keys):
        for size in (QSize(410+log*20,210+log*5),QSize(9000,8000)):
            owner._window_settings.setValue(key,size)
            owner._window_settings.sync()
            owner._window_settings=QSettings(settings,QSettings.Format.IniFormat)
            win=update.UpdateDialog(owner,log=bool(log))
            win.show()
            settle()
            assert area.adjusted(-1,-1,1,1).contains(win.frameGeometry())
            if area.width()>=640 and area.height()>=480 and size.width()<1000:
                # A native Qt window rounds through physical pixels before
                # exposing its logical geometry. Compare the exact round trip.
                ratio=app.primaryScreen().devicePixelRatio()
                expected=(size*ratio)/ratio
                assert win.size()==expected,(win.size(),size,expected)
            actual=win.size()
            win.reject()
            assert QSettings(settings,QSettings.Format.IniFormat).value(key)==actual
            win.deleteLater()
            again=update.UpdateDialog(owner,log=bool(log))
            again.show()
            settle()
            assert again.size()==actual,(again.size(),actual)
            assert area.adjusted(-1,-1,1,1).contains(again.frameGeometry())
            again.reject()
            again.deleteLater()
    print("PASS",width,height,dpi,"languages",len(update.TEXT),"themes",len(palettes),flush=True)


def matrix():
    from concurrent.futures import ThreadPoolExecutor
    from itertools import product
    cases=product(((1024,600),(1280,720),(1920,1080),(2560,1440),(3840,2160)),
                  (50,75,100,125,150,175,200))
    def run_case(case):
        (w,h),scale=case
        with tempfile.TemporaryDirectory() as tmp:
            screen=dict(name="test",width=w,height=h,logicalDpi=96,logicalBaseDpi=96,dpr=1.)
            Path(tmp,"screen.json").write_text(json.dumps(dict(screens=[screen])))
            env=dict(os.environ,QT_SCALE_FACTOR=str(scale/100),QT_QPA_PLATFORM="offscreen:configfile=screen.json",
                     HOME=tmp,USERPROFILE=tmp,APPDATA=tmp,LOCALAPPDATA=tmp,XDG_CONFIG_HOME=tmp)
            result=subprocess.run([sys.executable,"-B",str(Path(__file__).resolve()),str(w),str(h),str(scale)],
                                  cwd=tmp,env=env,timeout=120,capture_output=True,text=True)
            if result.returncode:
                print("FAIL",w,h,scale,result.stderr[-700:],flush=True)
                return (w,h,scale)
            else:
                print(result.stdout.strip(),flush=True)
    with ThreadPoolExecutor(max_workers=6) as pool:
        failed=[case for case in pool.map(run_case,cases) if case]
    if failed:
        raise SystemExit(f"Failed cases {failed}")


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    if len(sys.argv)==1:
        matrix()
    else:
        verify(*map(int,sys.argv[1:]))
