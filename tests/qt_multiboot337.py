"""Offline cross-process profile and cancel checks with no real credential backend."""
import json
import itertools
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch


def check(ok, label):
    if not ok:
        raise RuntimeError(label)


def exercise(root, phase):
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
    from PyQt6.QtWidgets import QApplication, QWidget, QMessageBox, QComboBox
    from PyQt6.QtGui import QColor
    from themes import DIFF_COLORS
    from PyQt6.QtCore import QTimer
    def offline(event, args):
        if event in ('socket.connect','socket.getaddrinfo','subprocess.Popen'):
            raise PermissionError(event)
    sys.addaudithook(offline)
    import cam_access as cam
    from cam_dialog import CamDialog
    from cam_text import TEXT
    app = QApplication([])
    screen = app.primaryScreen()
    check(abs(screen.devicePixelRatio()-float(os.environ['QT_SCALE_FACTOR']))<0.01,'Scaling')
    print(phase,screen.availableGeometry(),screen.devicePixelRatio(),flush=True)
    parent = QWidget()
    check(len(DIFF_COLORS)==85 and len(TEXT)==8,'Missing languages or designs')
    parent.color_box=QComboBox()
    parent.color_box.addItems(list(DIFF_COLORS))
    themes=itertools.count(int(os.environ["OPM_MATRIX_OFFSET"]))
    parent.store = cam.core.Store(root)
    host = '192.168.99.10'
    a = cam.Profile(cam.core.image_name('Test','A'),host,'userA','SFTP',2222,
                    '/etc/oscam/testA','/usr/bin/oscam','oscam.service','systemd',2233,'shellA')
    b = cam.Profile(cam.core.image_name('Test','B'),host,'userB','FTP',2121,
                    '','','','init.d',2244,'')
    sentinel = 'local-test-value'
    def vault(action, identifier):
        check(action=='load', 'Unexpected vault operation')
        return sentinel if identifier == cam.credential_id(a.name,host,'SFTP',2222,'userA') else ''

    with patch.object(cam,'credential',vault):
        for lang in TEXT:
            parent.LANG = lang
            for profile in (a,b,a):
                initial = (profile if phase=='write' else
                           cam.load_profile(root,profile.name,host))
                check(initial==profile,'Profile data changed')
                index=next(themes)%len(DIFF_COLORS)
                parent.color_box.setCurrentIndex(index)
                win = CamDialog(parent, initial)
                color=QColor(DIFF_COLORS[parent.color_box.currentText()]['window_bg']).name()
                check('QTabWidget::pane {background:'+color+';}' in win.styleSheet(),'Theme mismatch')
                print('Design',index,flush=True)
                win.show()
                app.processEvents()
                check(win.profile()==profile and win.page.count()==4, 'Profile fields')
                check(win.secret.text()==(sentinel if profile==a else '') and
                      not win.ssh_secret.text(), 'Wrong credential scope')
                tab = 2 if profile==a else 1
                alt = 3101 if profile==a else 3102
                if phase=='read':
                    check(win.page.currentIndex()==tab,'Lost tab')
                    check(win.ports['FTPS']==alt,'Inactive port changed after discard')
                for i in range(4):
                    win.page.setCurrentIndex(i)
                    app.processEvents()
                    check(win.page.currentWidget().isVisible(), 'Tab hidden')
                    check(win.screen().availableGeometry().contains(win.frameGeometry()), 'Window outside display')
                win.page.setCurrentIndex(tab)
                if phase=='write':
                    win.protocol.setCurrentText('FTPS')
                    win.port.setValue(alt)
                    win.protocol.setCurrentText(profile.protocol)
                    check(win.profile()==profile,'Port roundtrip')
                    win.buttons['save_cam'].click()
                    check(cam.load_profile(root,profile.name,host)==profile,'Save failed')
                win.reject()
                check(win.geometry_path.read_bytes()==bytes(win.saveGeometry()),'Window geometry not persisted')
                check(not win.isVisible() and win.geometry_path.exists(),'Close failed')
                win.deleteLater()
            print(phase,lang,'A-B-A OK',flush=True)
        if phase=='write':
            for switch_back in (False,True):
                win=CamDialog(parent,a)
                win.show()
                win.protocol.setCurrentText('FTPS')
                win.port.setValue(4111)
                if switch_back:
                    win.protocol.setCurrentText(a.protocol)
                decisions=[]
                def choose(role):
                    box=app.activeModalWidget()
                    if isinstance(box,QMessageBox):
                        decisions.append(role)
                        box.button(role).click()
                for role in (QMessageBox.StandardButton.Cancel,QMessageBox.StandardButton.No):
                    QTimer.singleShot(50,lambda choice=role:choose(choice))
                    win.reject()
                    check(decisions and decisions[-1]==role,'Missing prompt')
                    check(win.isVisible()==(role==QMessageBox.StandardButton.Cancel),'Close decision')
                win.deleteLater()
        check(all(sentinel.encode() not in file.read_bytes() for file in root.glob('*')
                  if file.is_file()),'Test secret persisted')


if __name__=='__main__':
    if len(sys.argv)==1:
        with tempfile.TemporaryDirectory(prefix='opm337-profiles-') as case:
            env=dict(os.environ,QT_QPA_PLATFORM='offscreen')
            for key in ('HOME','USERPROFILE','APPDATA','LOCALAPPDATA','XDG_CONFIG_HOME',
                        'XDG_CACHE_HOME','XDG_DATA_HOME','TEMP','TMP','TMPDIR'):
                env[key]=case
            offset=0
            for dpi in (50,75,100,125,150,175,200):
                env["QT_SCALE_FACTOR"]=str(dpi/100)
                env["QT_QPA_PLATFORM"]="offscreen:configfile=display.json"
                for phase in ('write','read'):
                    env["OPM_MATRIX_OFFSET"]=str(offset)
                    offset+=24
                    width,height=(1920,1080) if phase=="write" else (1280,720)
                    screen=dict(name="QA",width=width,height=height,logicalDpi=96,logicalBaseDpi=96,dpr=1.)
                    (Path(case)/"display.json").write_text(json.dumps(dict(screens=[screen])))
                    subprocess.run([sys.executable,'-B','-E','-s',str(Path(__file__).resolve()),phase],
                               cwd=case,env=env,check=True,timeout=60)
    else:
        check(Path.cwd().name.startswith('opm337-profiles-'),'Isolated case required')
        exercise(Path.cwd()/'receiver',sys.argv[1])
