"""New controller transitions only, never connect to GitHub or the credential store."""
from concurrent.futures import Future
import os
from threading import Event
import unittest
from unittest.mock import patch, Mock

os.environ['QT_QPA_PLATFORM']='offscreen'
from PyQt6.QtWidgets import QApplication, QWidget, QPushButton
import oscam_git_sync as sync


class Access(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app=QApplication.instance() or QApplication([])

    def setUp(self):
        self.owner=QWidget()
        self.owner.LANG='de'
        self.button=QPushButton(self.owner)
        with patch.object(sync.SyncController,'developer_enabled',return_value=False):
            self.ctrl=sync.SyncController(self.owner,self.button)
        self.addCleanup(self.ctrl.close)
        self.ctrl.log=Mock()
        self.ctrl.developer_enabled=Mock(return_value=True)
        self.ctrl.start=Mock()

    def prepare(self, mode):
        c=self.ctrl
        c.access.set()
        c.future=Future()
        c.mode=mode
        return c

    def test_confirmed_visibility_and_queued_status(self):
        c=self.prepare('verify')
        c.future.set_result(42)
        c.poll()
        self.assertTrue(c.verified)
        self.assertFalse(self.button.isHidden())
        self.owner.start_oscam_update_check=Mock()
        self.prepare('sync')
        c.queue.put(('dispatch',77))
        c.queue.put(('running',77))
        c.queue.put(('snapshot','chain-health.yml · ?'))
        c.future.set_result(('a'*40,'12100'))
        c.poll()
        lines=[call.args[0] for call in c.log.call_args_list]
        self.assertIn('#77',lines[0])
        self.assertIn('Lauf aktiv',lines[1])
        self.assertIn('?',lines[2])
        self.assertIn('Mirror bestätigt',lines[3])
        self.owner.start_oscam_update_check.assert_called_once()

    def test_disabled_then_enabled_does_not_restore_stale_result(self):
        c=self.prepare('verify')
        c.developer_enabled.return_value=False
        c.configuration_changed()
        c.developer_enabled.return_value=True
        c.configuration_changed()
        c.future.set_result(42)
        c.poll()
        c.start.assert_called_once_with('verify')
        self.assertTrue(self.button.isHidden())
        self.assertFalse(c.verified)

    def test_disabled_while_running_discards_status(self):
        c=self.prepare('sync')
        c.developer_enabled.return_value=False
        c.queue.put(('snapshot','private'))
        c.future.set_result(('a'*40,'12100'))
        c.poll()
        c.log.assert_not_called()
        self.assertTrue(self.button.isHidden())

    def test_cancel_before_post(self):
        access=Event()
        access.set()
        with patch.object(sync,'verified_workflow',side_effect=lambda _:access.clear()),patch.object(sync,'_api') as api:
            sync.dispatch_and_verify('fixture',Mock(),Event(),access=access)
            api.assert_not_called()

    def test_permissions_and_http_status(self):
        for method,code,headers,expected in [
                ('GET',401,{},'HTTP 401'),('GET',403,{},'HTTP 403'),
                ('POST',403,{},'Actions: write?'),('POST',403,{'X-RateLimit-Remaining':'0'},'rate limit'),
                ('GET',429,{},'rate limit')]:
            with self.subTest(method=method,status=code),patch.object(sync.requests,'request') as req:
                r=req.return_value.__enter__.return_value
                r.status_code=code
                r.headers=headers
                c=self.prepare('sync')
                with self.assertRaises(sync.SyncError) as err:
                    sync._api('fixture',method,'/mock')
                c.future.set_exception(err.exception)
                c.poll()
                message=c.log.call_args.args[0]
                self.assertIn(expected,message)
                self.assertNotIn('fixture',message)
                if expected!='Actions: write?':
                    self.assertNotIn('Actions: write',message)
                self.assertTrue(self.button.isHidden())
