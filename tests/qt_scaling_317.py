"""Isolated offline Qt check. Run with arguments 1366 768 1 tr 50."""
if __name__ == "__main__":
    import os,sys,socket,tempfile,json
    from pathlib import Path
    w,h,dpr,lang,saved=sys.argv[1:]
    td=tempfile.TemporaryDirectory()
    root=Path(td.name)
    os.environ.update(HOME=str(root),XDG_DATA_HOME=str(root),XDG_CONFIG_HOME=str(root),QT_SCALE_FACTOR=dpr,QT_QPA_PLATFORM='offscreen:configfile='+'s.json')
    (root/'s.json').write_text(json.dumps(dict(screens=[dict(name='test',width=int(w),height=int(h),logicalDpi=96,logicalBaseDpi=96,dpr=1.0)])))
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
    socket.socket.connect=lambda *a: (_ for _ in ()).throw(OSError("offline"))
    socket.getaddrinfo=lambda *a,**kw: (_ for _ in ()).throw(socket.gaierror("offline"))
    from PyQt6.QtWidgets import QApplication,QAbstractButton
    from PyQt6.QtCore import QSettings
    from paths import APP_PATHS
    APP_PATHS.ensure_user_dirs()
    from PyQt6 import QtMultimedia
    from unittest.mock import MagicMock
    QtMultimedia.QAudioOutput=MagicMock()
    QtMultimedia.QMediaDevices=MagicMock()
    QtMultimedia.QMediaPlayer=MagicMock()
    import gui
    import ui_sound
    from unittest.mock import MagicMock
    ui_sound.QSoundEffect=MagicMock()
    # Avoid a drive-letter colon in the Qt platform option.
    previous = Path.cwd()
    os.chdir(root)
    try:
        app = QApplication([])
    finally:
        os.chdir(previous)
    if os.name == "nt":
        from PyQt6.QtGui import QFontDatabase, QFont
        for font in ("segoeui", "segoeuib", "arial", "arialbd", "consola", "consolab"):
            QFontDatabase.addApplicationFont(str(Path(os.environ["WINDIR"]) / "Fonts" / (font + ".ttf")))
        app.setFont(QFont("Segoe UI", 9))
    app.setStyle('Fusion')
    gui.PatchManagerGUI._start_initial_status_checks=lambda self:None
    gui.auto_install_emoji_font=lambda:None
    gui.SystemSoundManager.play_login=lambda self:None
    gui.SystemSoundManager.play=lambda *args:False
    orig=gui.PatchManagerGUI.load_config_from_file
    gui.PatchManagerGUI.load_config_from_file=lambda self:dict(orig(self),language=lang,**({'ui_scale_percent':int(saved)} if saved!='auto' else {}))
    win=gui.PatchManagerGUI()
    sys.stdout,sys.stderr=sys.__stdout__,sys.__stderr__
    win.showFullScreen()
    for i in range(5):app.processEvents()
    s=win.main_scroll
    v=s.viewport()
    bad=[]
    buttons=[b for b in win.main_content.findChildren(QAbstractButton) if b.isVisible() and b.window()==win]
    for b in buttons:
     s.ensureWidgetVisible(b,0,0)
     app.processEvents()
     pt=b.mapTo(v,b.rect().center())
     if not v.rect().contains(pt) or not b.visibleRegion().contains(b.rect().center()):bad.append((b.text()[:14],pt.x(),pt.y()))
    print('CHECK',*sys.argv[1:],win.LANG,win.width(),win.height(),win.interface_scale.percent,len(buttons),s.horizontalScrollBar().maximum(),s.verticalScrollBar().maximum(),bad[:5],flush=True)
    assert len(buttons)>20 and not bad and win.LANG==lang and (saved=='auto' or win.interface_scale.percent==int(saved))
    from PyQt6.QtGui import QFontInfo
    from gui_helpers import fit_revision_label
    from gui_screen_fit import AdaptiveDialog
    from PyQt6.QtWidgets import QPushButton, QLabel
    edit = win.info_text
    edit.append('<span style="font-size:26px;color:#ff0000">pixel317</span> <b style="font-size:18pt">point317</b>')
    doc = edit.document()
    anchor = doc.find("pixel317")
    for percent in (50, 75, 100, 150, 200, 50):
        win.interface_scale.apply(percent)
        for _ in range(4):
            app.processEvents()
        edit.append(f'<span style="font-size:26px">new{percent}line</span>')
        app.processEvents()
        assert anchor.selectedText() == 'pixel317'
        assert anchor.charFormat().foreground().color().name() == '#ff0000'
        assert anchor.charFormat().font().pixelSize() == round(26 * percent / 100)
        assert doc.find(f'new{percent}line').charFormat().font().pixelSize() == round(26 * percent / 100)
        assert doc.find("point317").charFormat().fontPointSize() == 18 * percent / 100
        badge = QLabel(win)
        badge.resize(900, 100)
        badge.show()
        fit_revision_label(badge, '<span style="font-size:26px">r12345</span>')
        assert f"font-size:{round(26*percent/100)}px" in badge.text()
        badge.hide()
        dialog = AdaptiveDialog(win)
        row = dialog.make_content()
        button = QPushButton(win.TEXT["cancel"])
        row.addWidget(button)
        dialog.fit_content(600)
        assert button.minimumHeight() >= button.fontMetrics().height() + 8
        assert dialog.width() <= win.screen().availableGeometry().width()
        for b in buttons:
            if b.text():
                assert QFontInfo(b.font()).pixelSize() >= 11, (percent, b.text(), b.font().pointSizeF())
                assert b.height() >= b.fontMetrics().height(), (percent, b.text(), b.height())
        print('SCALE', lang, percent, len(buttons), flush=True)
    win.sound_manager.shutdown()
    win.hide();win.deleteLater();from PyQt6.QtCore import QCoreApplication,QEvent;QCoreApplication.sendPostedEvents(None,QEvent.Type.DeferredDelete)
