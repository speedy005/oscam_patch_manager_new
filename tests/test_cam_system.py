import io
import stat
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace
import cam_access as c
import system_tools as s


class Files:
    data=b'[global]\r\n'
    fail=False
    def entries(self,path):
        return dict.fromkeys(('etc','tuxbox','config','oscam'),'dir')
    def read(self,path):
        return self.data
    def write(self,path,temp,data,exists):
        self.data=data
        if self.fail:
            self.fail=False
            raise IOError()
    def remove(self,path):
        pass


class Vault(dict):
    put=dict.__setitem__


class Service(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home=Path(temp.name)
        self.p=c.Profile('Box','192.168.1.15','user')
        self.f=Files()
        from cryptography.fernet import Fernet
        self.v=Vault({'cam-backup-v1':Fernet.generate_key().decode()})
        self.a=c.Archive(self.home,self.p,'oscam.conf',self.v)

    def test_profile(self):
        for protocol,port in [('SFTP',22),('FTP',21),('FTPS',21)]:
            p=replace(self.p,protocol=protocol,port=port)
            c.save_profile(self.home,p)
            self.assertEqual(p,c.load_profile(self.home,p.name,p.host))
            self.assertNotIn('password',next(self.home.glob('*.json')).read_text())

    def test_paths(self):
        for value in ('../etc/passwd','oscam;reboot','enigma2','ncam','oscam *'):
            with self.assertRaises(Exception):
                replace(self.p,service=value)
        with self.assertRaises(Exception):
            self.p.path('../oscam.conf')

    def test_paired_config(self):
        before=self.f.data
        old=self.a.save(before)
        after,name=c.transaction(self.f,self.a,'write',before,'[webif]\n')
        edited=name[:-4]+'.edited.enc'
        self.assertEqual(self.a.load(old),before)
        self.assertEqual(self.a.load(name),before)
        self.assertEqual(self.a.load(edited),after)
        self.assertNotIn(after,(self.a.home/edited).read_bytes())
        self.assertLess(self.a.versions().index(name),self.a.versions().index(edited))
        other=c.Archive(self.home,self.p,'oscam.user',self.v)
        self.assertFalse(other.versions())
        restored,second=c.transaction(self.f,self.a,'rollback',after,version=name)
        self.assertEqual(restored,before)
        self.assertEqual(self.a.load(second),after)
        self.assertEqual(self.a.load(second[:-4]+'.edited.enc'),before)
        (self.a.home/edited).write_bytes((self.a.home/name).read_bytes())
        with self.assertRaisesRegex(c.CamError,'archive_error'):
            self.a.load(edited)

    def test_pair_failure_before_transfer(self):
        before=self.f.data
        store=self.a._store
        def fail_second(name,data):
            if name.endswith('.edited.enc'):
                raise OSError('disk full')
            return store(name,data)
        with patch.object(self.a,'_store',fail_second), patch.object(self.f,'write') as write:
            with self.assertRaises(OSError):
                c.transaction(self.f,self.a,'write',before,'[webif]\n')
            write.assert_not_called()
        self.assertEqual(self.a.load(self.a.versions()[0]),before)

    def test_restore(self):
        before=self.f.data
        after,name=c.transaction(self.f,self.a,'write',before,'[webif]\n')
        self.assertEqual(after,b'[webif]\r\n')
        self.assertNotIn(before,(self.a.home/name).read_bytes())
        c.transaction(self.f,self.a,'rollback',after,version=name)
        self.assertEqual(before,self.f.data)
        (self.a.home/name).write_bytes(b'wrong')
        with self.assertRaisesRegex(c.CamError,'archive_error'):
            self.a.load(name)

    def test_failures(self):
        before=self.f.data
        with self.assertRaisesRegex(c.CamError,'conflict'):
            c.transaction(self.f,self.a,'write',b'stale','new')
        self.f.fail=True
        with self.assertRaisesRegex(c.CamError,'restored'):
            c.transaction(self.f,self.a,'write',before,'new')
        self.assertEqual(self.f.data,before)
        self.a.vault=object()
        with self.assertRaisesRegex(c.CamError,'keyring'):
            c.transaction(self.f,self.a,'write',before,'new')
        self.assertEqual(self.f.data,before)

    @patch('cam_access.run_fixed')
    def test_services(self,run):
        from unittest.mock import MagicMock
        client=MagicMock()
        fs=client.open_sftp.return_value.__enter__.return_value
        fs.lstat.side_effect=lambda path: SimpleNamespace(st_mode=(stat.S_IFREG if path in
            ('/usr/bin/oscam','/etc/init.d/oscam') else stat.S_IFDIR)|0o755,st_uid=0)
        fs.open.side_effect=lambda *a:io.BytesIO(b'start) exec /usr/bin/oscam;; stop) exit;;')
        fs.readlink.side_effect=lambda path:'/sbin/init' if path=='/proc/1/exe' else '/usr/bin/oscam'
        show=(0,'LoadState=loaded\nId=oscam.service\nExecStart={ path=/usr/bin/oscam ; }')
        active=(0,'ActiveState=active\nMainPID=20')
        inactive=(0,'ActiveState=inactive\nMainPID=0')
        for manager in ('systemd','init.d'):
            p=replace(self.p,manager=manager,service='oscam')
            for verb in ('start','stop','status'):
                run.reset_mock()
                fs.listdir.side_effect=[['1'] if verb=='start' else ['1','20'],['1'] if verb=='stop' else ['1','20']]
                run.side_effect=([show,inactive if verb=='start' else active] if manager=='systemd' else [])+([] if verb=='status' else [(0,'')])+([inactive if verb=='stop' else active] if manager=='systemd' else [])
                self.assertEqual(c.control(client,p,verb),'stopped' if verb=='stop' else 'running')
                commands=[call.args[1] for call in run.call_args_list]
                if manager=='systemd':
                    self.assertTrue(all(cmd.endswith(' -- oscam.service') for cmd in commands))
                    self.assertEqual(sum(' '+verb+' -- ' in cmd for cmd in commands),int(verb!='status'))
                else:
                    self.assertEqual(commands,[] if verb=='status' else ['/etc/init.d/oscam '+verb])
        fs.open.side_effect=lambda *a:io.BytesIO(b'start) exec /usr/bin/oscam;; stop) killall enigma2;;')
        run.reset_mock()
        with self.assertRaises(c.CamError):
            c.control(client,p,'stop')
        run.assert_not_called()
        run.side_effect=[(0,show[1]+'\nRequiredBy=enigma2.service')]
        with self.assertRaises(c.CamError):
            c.control(client,replace(self.p,service='oscam'),'stop')
        self.assertEqual(run.call_count,1)

    def test_tools(self):
        root=self.home/'app'
        root.mkdir()
        for name in ('app.py','test.tmp','keyring.json','patch.bak','snippet.txt'):
            (root/name).write_bytes(b'x')
        for clean,names in ((False,{'app.py','snippet.txt'}),(True,{'test.tmp','snippet.txt'})):
            preview=s.candidates(root,clean)
            self.assertEqual(set(preview),names)
            dest=s.collect(root,self.home,clean,preview)
            for name in names:
                self.assertEqual((dest/name).read_bytes(),b'x')
                self.assertEqual((root/name).exists(),not clean)

    def test_languages(self):
        self.assertEqual(len(s.TEXT),8)
        for mapping in s.TEXT.values():
            self.assertEqual(mapping.keys(),s.TEXT['de'].keys())
            self.assertTrue(all(mapping.values()))
