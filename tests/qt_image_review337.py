"""Network-free check of the actual modal image review during a CAM job."""
import os
import sys
import tempfile
import time
from pathlib import Path
from unittest.mock import Mock,patch

os.environ['QT_QPA_PLATFORM']='offscreen'
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import paramiko
from PyQt6.QtWidgets import QApplication,QWidget,QMessageBox
from PyQt6.QtCore import QTimer
from PyQt6.QtTest import QTest
import cam_dialog
import cam_access as cam


def main():
    app=QApplication([])
    owner=QWidget()
    owner.LANG='de'
    events=[]
    pins={}
    vault=Mock(get=pins.get,put=pins.__setitem__)
    key=Mock()
    key.asbytes.return_value=b'fixture'
    key.get_name.return_value='ssh-ed25519'

    def connect(client,host,port,**kwargs):
        client._policy.missing_host_key(client,f'[{host}]:{port}',key)
        events.append('auth')
        client._transport=Mock()

    with tempfile.TemporaryDirectory() as home,patch.object(cam.transfer,'Vault',return_value=vault), \
         patch.object(cam,'credential',return_value='dummy'),patch.object(paramiko.SSHClient,'connect',connect):
        owner.store=cam.core.Store(home)
        p=cam.Profile('Box · A','192.168.10.31','user',ssh_port=2222)
        owner.store.rows={p.name:[p.host,443,True]}
        dialog=cam_dialog.CamDialog(owner,p)
        dialog.show()
        timer=QTimer()
        def answer():
            box=app.activeModalWidget()
            if isinstance(box,QMessageBox):
                events.append(box.text())
                for button in box.buttons():
                    if box.buttonRole(button)==role:
                        button.click()
                        return
                box.reject()
        timer.timeout.connect(answer)
        timer.start(10)
        for role in (QMessageBox.ButtonRole.RejectRole,QMessageBox.ButtonRole.AcceptRole,
                     QMessageBox.ButtonRole.RejectRole):
            dialog.act('test_ssh')
            end=time.monotonic()+4
            while dialog.job is not None and time.monotonic()<end:
                QTest.qWait(5)
            assert dialog.job is None
        timer.stop()
        assert len(events)==4 and events[-2:]==['auth','auth'],events
        assert p.name in events[0] and '2222' in events[0] and 'SHA256:' in events[0]
        assert len(pins)==1
        dialog.reject()
        print('SSH dialog: cancel, confirm, reuse OK')


if __name__=='__main__':
    main()
