"""New panel-to-worker comparison and edit invalidation, no receiver access."""
import os
from pathlib import Path
import sys
import tempfile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))


def main():
    os.environ["QT_QPA_PLATFORM"]="offscreen"
    from PyQt6.QtWidgets import QApplication, QWidget, QLabel, QVBoxLayout, QPlainTextEdit
    from cam_dialog import Job
    from cam_rollout_dialog import Panel
    from cam_text import TEXT
    import cam_access as cam
    import cam_rollout as rollout
    from test_rollout337 import executable

    app = QApplication([])
    p = cam.Profile("Box", "192.168.10.31", "root", manager="init.d",
                    binary="/opt/bin/oscam", service="/opt/init/softcam.oscam")
    original = b'#!/bin/sh\ncase "$1" in\nstart) exec /opt/bin/oscam;;\nstop) killall oscam;;\nesac\n'
    pair = dict(cam=executable(1), script=original)
    info = {k:dict(path=path,target=path,links=[],uid=0,gid=1,mode=0o755)
            for k,path in zip(pair,(p.binary,p.service))}
    with tempfile.TemporaryDirectory() as d:
        home = Path(d)
        from unittest.mock import patch
        from types import SimpleNamespace
        from cryptography.fernet import Fernet
        import cam_store
        vault={'cam-backup-v1':Fernet.generate_key().decode()}
        with patch.object(cam_store,'APP_PATHS',SimpleNamespace(install_dir=home)), patch.object(cam.transfer,'Vault',return_value=vault):
            store=cam_store.Store(p,'fixture','Slot-1')
            root=store.root
            version=store.save(rollout.expected(info,pair),pair,{},'stopped',{})
            source=root/'Neu'/'candidate'
            source.write_bytes(executable(2))
            for lang,t in TEXT.items():
                owner = QWidget()
                owner.LANG,owner.t,owner.job = lang,t,None
                owner.dirty = lambda *_:None
                owner.editor = QPlainTextEdit(owner)
                owner.result = QLabel(owner)
                owner.profile = lambda:p
                panel = Panel(owner,QVBoxLayout(owner))
                panel.finish("roll_fetch",(version,original.decode(),root,store.scope,[version]))
                panel.source = str(source)
                panel.script.setPlainText(original.decode().replace("exec ",""))
                panel.refresh()
                def act(action):
                    job = Job(owner,(home,p,action,"",version),panel.options())
                    job.start()
                    if not job.wait(10000) or job.error or not job.value:
                        raise RuntimeError((lang,job.error))
                    panel.finish(action,job.value[0])
                owner.act = act
                owner.show()
                app.processEvents()
                panel.buttons["roll_compare"].click()
                report = panel.report.toPlainText()
                assert t["roll_edit"] in report and t["roll_backup"] in report,lang
                assert str(source) in report and version in report and "-start) exec" in report
                assert panel.buttons["roll_transfer"].isEnabled() and panel.report.isReadOnly()
                panel.script.insertPlainText("#")
                assert not panel.report.toPlainText() and panel.approval is None
                assert not panel.buttons["roll_transfer"].isEnabled()
                owner.close()
                print(lang,"OK")


if __name__=="__main__":
    main()
