import io
import stat
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock,patch
import cam_access as c


class ReceiverTests(unittest.TestCase):
    def setUp(self):
        self.binary='/usr/bin/oscam-icam'
        self.script='/etc/init.d/Client_42.sh'
        self.profile=c.Profile('GigaBlue','192.168.10.31','root','FTP',21,binary=self.binary,
                               manager='init.d',service=self.script,ssh_port=22)
        self.client=MagicMock()
        self.fs=self.client.open_sftp.return_value.__enter__.return_value
        self.scripts={self.script:b'#!/bin/sh\ncase "$1" in\nstart) exec /usr/bin/oscam-icam;;\nstop) exit;;\nesac'}
        self.systemd=False
        self.fs.lstat.side_effect=self.meta
        self.fs.open.side_effect=lambda path,mode:io.BytesIO(self.scripts[path])
        self.fs.listdir_attr.side_effect=lambda folder:[self.meta(p) for p in self.scripts]
        self.fs.readlink.side_effect=lambda path:'/sbin/init' if path=='/proc/1/exe' else self.binary
        self.fs.listdir.return_value=['self','1','42']

    def meta(self,path):
        if path=='/run/systemd/system' and not self.systemd:raise FileNotFoundError()
        file=path in self.scripts or path==self.binary
        return SimpleNamespace(st_mode=(stat.S_IFREG if file else stat.S_IFDIR)|0o755,
                               st_uid=0,st_size=233,filename=Path(path).name)

    @patch('cam_access.run_fixed')
    def test_enigma_discovery(self,run):
        self.scripts.update({'/etc/init.d/video':b'start stop enigma2',
                             '/etc/init.d/global':self.scripts[self.script]+b'\nkillall oscam',
                             '/etc/init.d/mixed':self.scripts[self.script]+b'\nreboot'})
        self.assertEqual(c.discover(self.client),('init.d',[(self.script,self.binary)]))
        run.assert_not_called()
        self.assertEqual(c.control(self.client,self.profile,'status'),'running')
        run.assert_not_called()

    @patch('cam_access.run_fixed')
    def test_only_selected_custom_script(self,run):
        custom='/opt/local/manager_31'
        self.scripts[custom]=self.scripts[self.script]
        p=replace(self.profile,service=custom)
        with tempfile.TemporaryDirectory() as tmp:
            c.save_profile(Path(tmp),p)
            self.assertEqual(c.load_profile(Path(tmp),p.name,p.host),p)
        run.return_value=(0,'')
        self.fs.listdir.side_effect=[['1','42'],['1'],['1'],['1','99']]
        self.assertEqual(c.control(self.client,p,'stop'),'stopped')
        self.assertEqual(c.control(self.client,p,'start'),'running')
        self.assertEqual([x.args[1] for x in run.call_args_list],[custom+' stop',custom+' start'])

    @patch('cam_access.run_fixed')
    def test_block_unsafe(self,run):
        original=self.scripts[self.script]
        for extra in (b'killall oscam-icam',b'pkill oscam',b'init 4',b'reboot',b'halt',b'enigma2',
                      b'poweroff',b'systemctl stop other',b'/usr/bin/ncam',b'shutdown -r now'):
            self.scripts[self.script]=original+b'\n'+extra
            with self.assertRaises(c.CamError):c.control(self.client,self.profile,'stop')
        for name in ('../etc/bad','/opt/../bad','/bin/sh;halt','bad name','/etc/init.d/enigma2'):
            with self.assertRaises(c.CamError):replace(self.profile,service=name)
        run.assert_not_called()

    @patch('cam_access.run_fixed')
    def test_refuse_ambiguous_or_unreadable_process(self,run):
        for entries in ([],['1','12','13']):
            self.fs.listdir.return_value=entries
            with self.assertRaisesRegex(c.CamError,'state_unknown'):
                c.control(self.client,self.profile,'stop')
        self.fs.listdir.side_effect=PermissionError()
        with self.assertRaisesRegex(c.CamError,'state_unknown'):
            c.control(self.client,self.profile,'start')
        run.assert_not_called()

    @patch('time.sleep',return_value=None)
    @patch('cam_access.run_fixed',return_value=(0,''))
    def test_no_false_success(self,run,sleep):
        with self.assertRaisesRegex(c.CamError,'state_unknown'):
            c.control(self.client,self.profile,'stop')
        run.assert_called_once_with(self.client,self.script+' stop')

    @patch('cam_access.run_fixed')
    def test_systemd_discovery(self,run):
        self.systemd=True
        show='Id=tuner_42.service\nExecStart={ path=/usr/bin/oscam-icam ; }\nLoadState=loaded'
        run.side_effect=[(0,'tuner_42.service enabled\nenigma2.service enabled'),
                         (0,show+'\n\nId=enigma2.service\nExecStart={ path=/usr/bin/enigma2 ; }'),(0,show)]
        self.assertEqual(c.discover(self.client),('systemd',[(self.script,self.binary),('tuner_42.service',self.binary)]))
        for call in run.call_args_list:
            self.assertNotRegex(call.args[1],r'\b(start|stop|restart)\b')
        for unsafe in ('ExecStop={ path=/sbin/reboot ; }','RequiredBy=enigma2.service','Conflicts=enigma2.service'):
            run.side_effect=[(0,show+'\n'+unsafe)]
            with self.assertRaisesRegex(c.CamError,'cam_scope'):
                c.control(self.client,replace(self.profile,manager='systemd',service='tuner_42.service'),'stop')

    def test_missing_sftp(self):
        self.client.open_sftp.side_effect=OSError()
        with self.assertRaisesRegex(c.CamError,'sftp_check'):
            c.control(self.client,self.profile,'start')
        self.client.exec_command.assert_not_called()
