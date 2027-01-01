"""Only the newly exposed recovery ID. No live receiver, service or host credentials."""
import os
import unittest
from unittest.mock import patch
from contextlib import nullcontext

os.environ['QT_QPA_PLATFORM']='offscreen'
from PyQt6.QtWidgets import QApplication,QWidget,QLabel,QPlainTextEdit,QVBoxLayout
from cam_rollout_dialog import Panel
from cam_text import TEXT
import test_rollout337 as fixtures
import cam_store
import cam_rollout as roll


class Recovery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app=QApplication.instance() or QApplication([])

    def verify(self,partial):
        f=fixtures.Rollout()
        self.addCleanup(f.doCleanups)
        f.setUp()
        f.fs.add(f.p.binary,data=fixtures.executable(2))
        f.fs.add(f.p.service,data=f.text.encode())
        _,approval=f.call('roll_restore_check')
        rename=f.fs.posix_rename
        def fail_script(src,dst):
            if dst==f.p.service:
                raise OSError('fixture')
            rename(src,dst)
        with patch.object(f.fs,'posix_rename',fail_script) if partial else nullcontext():
            value,recovery=roll.execute(f.home,f.p,'roll_restore','fixture',f.version,scope=f.scope,approval=approval)
        self.assertEqual(value[0],'roll_partial' if partial else 'done')
        self.assertNotEqual(recovery,f.version)
        _,pair,_=cam_store.reopen(f.p,f.scope).load(recovery)
        self.assertEqual(pair,dict(cam=fixtures.executable(2),script=f.text.encode()))
        for lang,t in TEXT.items():
            owner=QWidget()
            owner.t=t
            owner.profile=lambda:f.p
            owner.result=QLabel(owner)
            owner.editor=QPlainTextEdit(owner)
            owner.dirty=lambda *_:None
            panel=Panel(owner,QVBoxLayout(owner))
            panel.versions.addItem(f.version)
            panel.finish('roll_restore',value,recovery=recovery)
            report=panel.report.toPlainText()
            self.assertIn(t['roll_recovery']+' · '+recovery,report)
            if partial:
                self.assertIn(t['roll_backup']+' · '+recovery,report)
            self.assertEqual(panel.versions.currentText(),f.version)
            panel.versions.setCurrentText(recovery)
            self.assertEqual(panel.versions.currentText(),recovery)
            self.assertFalse(panel.report.toPlainText())
            self.assertFalse(panel.buttons['roll_restore'].isEnabled())
            owner.close()
        f.client.exec_command.assert_not_called()

    def test_completed_restore(self):
        self.verify(False)

    def test_interrupted_restore(self):
        self.verify(True)


if __name__=='__main__':
    unittest.main()
