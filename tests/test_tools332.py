import os
import ssl
import unittest
from contextlib import nullcontext
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch,MagicMock

import cam_access as cam
from cam_text import TEXT
from console_privacy import console_text
import system_tools as tools


class TestTools332(unittest.TestCase):
    def setUp(self):
        work=TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root=Path(work.name)/'Program'
        self.root.mkdir()
        (self.root/'app.py').write_bytes(b'test')
        self.p=cam.Profile('Box','192.168.1.15','user')

    def test_isolated_snapshots(self):
        other=self.root/'subfolder'
        other.mkdir()
        (other/'secret.txt').write_bytes(b'other')
        paths=[]
        for _ in range(2):
            preview=tools.candidates(self.root,False)
            dest=tools.collect(self.root,None,False,preview)
            self.assertEqual(dest.parent,self.root/'Auto-Backup')
            self.assertRegex(dest.name,r'^\d{8}-\d{6}-[a-f0-9]+$')
            self.assertEqual(list(dest.iterdir()),[dest/'app.py'])
            self.assertEqual((dest/'app.py').read_bytes(),b'test')
            paths.append(dest)
        self.assertNotEqual(*paths)

    def test_existing_file_not_overwritten(self):
        folder=self.root/'Auto-Backup'
        folder.write_bytes(b'original')
        with self.assertRaises((OSError,ValueError)):
            tools.backup_root(self.root)
        self.assertEqual(folder.read_bytes(),b'original')

    def test_no_link(self):
        target=self.root.parent/'elsewhere'
        target.mkdir()
        try:
            (self.root/'Auto-Backup').symlink_to(target,target_is_directory=True)
        except OSError as exc:
            self.skipTest(str(exc))
        with self.assertRaises((OSError,ValueError)):
            tools.collect(self.root,None,False,tools.candidates(self.root,False))
        self.assertFalse(list(target.iterdir()))

    def test_file_probes_do_not_read_or_write(self):
        for proto,port in cam.transfer.TRANSPORTS.items():
            p=replace(self.p,protocol=proto,port=port)
            api=MagicMock()
            with patch.object(cam.transfer,'receiver_files',return_value=nullcontext(api)) as connect:
                self.assertEqual(cam.operate(self.root,p,'test_files','example',''),('login_ok',None))
                connect.assert_called_once_with(p.receiver(),'example')
                self.assertEqual(api.mock_calls,[])
        self.assertFalse((self.root/'cam-backups').exists())

    def test_ssh_login_only(self):
        api=MagicMock()
        with patch.object(cam,'ssh_session',return_value=nullcontext(api)) as connect:
            api.get_transport.return_value.is_authenticated.return_value=True
            self.assertEqual(cam.operate(self.root,self.p,'test_ssh','example',''),('login_ok',None))
            connect.assert_called_once_with(self.p,'example')
            api.get_transport.return_value.is_authenticated.return_value=False
            with self.assertRaisesRegex(cam.CamError,'auth_failed'):
                cam.probe(self.p,'test_ssh','example')
            api.exec_command.assert_not_called()
            api.open_sftp.assert_not_called()

    def test_errors_are_localized_and_safe(self):
        for exc,key in [(TimeoutError('password123'),'connection_timeout'),(ConnectionRefusedError(),'refused'),
                        (ssl.SSLError(),'tls_failed'),(cam.transfer.StyleError('ftp_login'),'auth_failed'),
                        (cam.transfer.StyleError('host_key'),'host_key'),(ImportError(),'ssh_missing')]:
            with patch.object(cam.transfer,'receiver_files',side_effect=exc):
                with self.assertRaises(cam.CamError) as ctx:
                    cam.probe(self.p,'test_files','password123')
                self.assertEqual(str(ctx.exception),key)
                for labels in TEXT.values():
                    self.assertTrue(labels[key])
                    self.assertNotIn('password123',labels[key])

    def test_console(self):
        self.assertEqual(console_text('<span style="color:red"><b>Ready</b></span><br/>2 &lt; 4'),'Ready\n2 < 4')
        self.assertEqual(console_text('&lt;font color="blue"&gt;Test&lt;/font&gt;'),'Test')
        self.assertEqual(console_text('1 < 2 & 3 > 2 <oscam>'),'1 < 2 & 3 > 2 <oscam>')
