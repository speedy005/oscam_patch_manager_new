"""Isolated offline Qt check. Run with arguments 1366 768 1 tr 50."""
if __name__ == "__main__":
    import os,sys,socket,tempfile,json
    from pathlib import Path
    w,h,dpr,lang,saved=sys.argv[1:]
    td=tempfile.TemporaryDirectory()
    root=Path(td.name)
    os.environ.update(USERPROFILE=str(root), APPDATA=str(root), LOCALAPPDATA=str(root))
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
    style = app.setStyle(os.environ.get("TEST_QT_STYLE", "Fusion"))
    assert style is not None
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
    win._show_final_label_after_system_check()
    banner = win.final_label
    assert banner.isVisible() and banner.parentWidget() is win.progress_bar
    win._set_build_banner_visible(False)
    assert banner.isHidden()
    win._set_build_banner_visible(True)
    assert banner.isVisible()
    from oscam_revision import RevisionResult, source_badge
    from PyQt6.QtWidgets import QCheckBox, QDialogButtonBox
    from unittest.mock import patch
    import gui_scaling
    def toggle(box):
        check = box.findChild(QCheckBox)
        assert check.text() == win.TEXT["show_build_banner"]
        check.click()
        box.findChild(QDialogButtonBox).accepted.emit()
        return box.result()
    with patch.object(AdaptiveDialog, "exec", toggle), patch.object(gui_scaling, "save_config", return_value=True):
        gui_scaling.show_scaling_settings(win)
        assert banner.isHidden()
        win._show_final_label_after_system_check()
        assert banner.isHidden()
        gui_scaling.show_scaling_settings(win)
        assert banner.isVisible()
    sha = "a" * 40
    result = RevisionResult("local", remote_rev="12091", remote=sha, heads=(sha, sha))
    from PyQt6.QtTest import QTest
    from time import monotonic
    win._checking_active = False
    win._system_check_display_finished = win._oscam_check_completed = True
    win._startup_animation_done = False

    def check_cycle(hidden):
        win._oscam_revision_result = result
        win.status_label.setText(source_badge(result, win.LANG))
        win.status_label.show()
        win._show_final_label_after_system_check()
        win._maybe_start_revision_blink()
        timer = win._revision_blink_timer
        assert timer is not None
        timer.stop()  # drive the actual slot deterministically during expensive layout passes
        for tick, scale in enumerate((70, 125, 50, 100, 200, 75)):
            win.interface_scale.apply(scale)
            app.processEvents()
            win._maybe_start_revision_blink()
            assert win._revision_blink_timer is timer
            timer.timeout.emit()
            assert banner.isHidden() == hidden
            assert ("transparent" in banner.styleSheet()) == (tick % 2 == 0)
            status = win.status_label.text()
            assert ("#F70606" in status) == (tick % 2 == 0 or tick == 5)
            assert "#00FF00" in status.split("</span>")[0]
            assert status.count("font-weight:bold") == 2
        assert win._revision_blink_timer is None
        app.processEvents()
        assert "#F70606" in win.status_label.text()

    check_cycle(False)
    languages = ("de", "en", "gr", "it", "pl", "tr")
    target = languages[(languages.index(lang) + 1) % len(languages)]
    win.current_config["show_build_banner"] = False
    assert APP_PATHS.config_file.resolve().is_relative_to(root.resolve())
    if not gui.save_config({"show_build_banner": False}, silent=True):
        raise AssertionError("Could not save isolated banner preference")
    ready = []
    with patch.object(win, "show_language_animation", lambda code, callback: callback()), \
            patch.object(win, "run_full_system_check", lambda **kw: ready.append(True)):
        win.language_box.blockSignals(True)
        win.language_box.setCurrentText(target.upper())
        win.language_box.blockSignals(False)
        win.change_language()
        deadline = monotonic() + 8
        while not ready and monotonic() < deadline:
            QTest.qWait(20)
    assert ready and win.LANG == target and win._language_revision_blink_pending
    check_cycle(True)
    win.current_config["show_build_banner"] = True
    win._set_build_banner_visible(True)
    print("BLINK", lang, target, flush=True)
    edit = win.info_text
    edit.append('<span style="font-size:26px;color:#ff0000">pixel317</span> <b style="font-size:18pt">point317</b>')
    edit.append('✓ 123 <font size="7">symbol318</font>')
    doc = edit.document()
    anchor = doc.find("pixel317")
    for percent in (50, 70, 75, 100, 150, 200, 50):
        win.interface_scale.apply(percent)
        for _ in range(4):
            app.processEvents()
        edit.append(f'<span style="font-size:26px">new{percent}line</span>')
        app.processEvents()
        assert anchor.selectedText() == 'pixel317'
        assert anchor.charFormat().foreground().color().name() == '#ff0000'
        from PyQt6.QtGui import QTextFormat
        prop = QTextFormat.Property
        assert doc.defaultFont().pointSizeF() == max(8.5, 11 * percent / 100)
        for word in ("pixel317", "point317", "symbol318", f"new{percent}line"):
            fmt = doc.find(word).charFormat()
            assert not any(fmt.hasProperty(k) for k in
                           (prop.FontPixelSize, prop.FontPointSize, prop.FontSizeAdjustment))
        assert not doc.find("✓ 123").isNull()
        assert doc.find("point317").charFormat().fontWeight() >= 600
        for bar in (s.verticalScrollBar(), s.horizontalScrollBar()):
            for value in (0, bar.maximum() // 2, bar.maximum()):
                bar.setValue(value)
                app.processEvents()
                assert banner.geometry() == win.progress_bar.rect()
                assert banner.mapTo(v, banner.rect().center()) == win.progress_bar.mapTo(v, banner.rect().center())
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
