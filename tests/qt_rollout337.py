"""Standalone offline test for the CAM tab. No main window or external services."""
from pathlib import Path
import os
import sys
import time
from unittest.mock import patch

os.environ['QT_QPA_PLATFORM']='offscreen'
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

from PyQt6.QtWidgets import QApplication,QWidget
from PyQt6.QtTest import QTest
import cam_dialog
import cam_access as cam
from cam_text import TEXT
from test_rollout337 import Rollout


def main():
    app=QApplication([])
    fixture=Rollout('test_roundtrip')
    try:
        fixture.setUp()
        owner=QWidget()
        owner.store=cam.core.Store(fixture.home)
        with patch.object(cam,'credential',return_value='dummy'),patch('cam_rollout_dialog.ask',return_value=True):
            for lang in TEXT:
                owner.LANG=lang
                dialog=cam_dialog.CamDialog(owner,fixture.p)
                dialog.show()
                dialog.page.setCurrentIndex(3)
                app.processEvents()
                panel=dialog.rollout
                assert dialog.page.count()==4 and panel.bound==fixture.p
                def run(key):
                    assert panel.buttons[key].isEnabled(),(key,dialog.result.text())
                    panel.buttons[key].click()
                    end=time.monotonic()+4
                    while dialog.job is not None and time.monotonic()<end:
                        QTest.qWait(5)
                    assert dialog.job is None and dialog.t['done'] in dialog.result.text(),(key,dialog.result.text())
                run('roll_fetch')
                with patch('cam_rollout_dialog.QFileDialog.getOpenFileName',return_value=(str(fixture.source),'')):
                    panel.buttons['roll_select'].click()
                panel.script.setPlainText(fixture.text)
                run('roll_compare')
                assert 'SHA256' in panel.report.toPlainText()
                run('roll_transfer')
                run('roll_restore_check')
                run('roll_restore')
                assert fixture.fs.items[fixture.p.service][1]==fixture.original
                dialog.reject()
                dialog.deleteLater()
                app.processEvents()
                print(lang,'OK')
    finally:
        fixture.doCleanups()


if __name__=='__main__':
    main()
