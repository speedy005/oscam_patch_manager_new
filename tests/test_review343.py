"""Offline-only checks using synthetic profiles, files and local Git repositories."""
from pathlib import Path
from types import SimpleNamespace
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import auto_diff
import cam_review
import receiver_sync
import test_cam_store
from cam_text import TEXT
from review_text import LABELS


class Configuration(unittest.TestCase):
    def test_valid(self):
        files={'oscam.server':b'[reader]\r\nlabel=a\r\nprotocol=internal\r\n[reader]\nlabel=b\nprotocol=internal',
               'oscam.conf':b'[cccam]\nport=10000,10001\n# port=10000\n[monitor]\nport=10000',
               'oscam.user':b'[account]\nuser=alpha\n[account]\nuser=beta'}
        self.assertEqual(cam_review.audit(files),[])

    def test_problems(self):
        result=cam_review.audit({'oscam.server':b'[reader]\npassword=SyntheticPrivate\n[reader]\nlabel=x\n[reader]\nlabel=X',
                                 'oscam.conf':b'[monitor]\nport=99999\n[webif]\nhttpport=+81\n[webif]\nhttpport=81'})
        self.assertTrue({'label343','missing343','port343','repeat343'}<={i.reason for i in result})
        self.assertTrue(any(i.line==2 and i.error for i in result))
        for t in TEXT.values():
            self.assertNotIn('SyntheticPrivate',' '.join(i.render(t) for i in result))

    def test_incomplete(self):
        for raw in (b'\xff',b'[reader',b'',b'\0'):
            self.assertTrue(any(i.error for i in cam_review.inspect_config('oscam.server',raw)))
        self.assertFalse(any(i.error for i in cam_review.inspect_config('ncam.conf',b'?')))

    def test_language(self):
        self.assertEqual(len(LABELS),8)
        for t in LABELS.values():
            self.assertEqual(t.keys(),LABELS['en'].keys())
            self.assertTrue(all(t.values()))


class Transfer(unittest.TestCase):
    def fixture(self):
        case=test_cam_store.CamStoreTest()
        self.addCleanup(case.doCleanups)
        case.setUp()
        return case

    def test_diagnose(self):
        c=self.fixture()
        before=dict(c.fs.items)
        text=cam_review.diagnose(c.client,c.fs,c.p,TEXT['de'])
        self.assertIn('Slot-1',text)
        self.assertIn('ELF',text)
        self.assertNotIn(c.p.host,text)
        self.assertNotIn('synthetic-private-value',text)
        self.assertEqual(c.fs.items,before)
        c.fs.items.pop(c.p.binary)
        self.assertIn(TEXT['de']['cam_file'],cam_review.diagnose(c.client,c.fs,c.p,TEXT['de']))

    def test_invalid_upload(self):
        c=self.fixture()
        store=c.prepare()
        file=c.home/'oscam.user'
        file.write_bytes(b'\x00')
        with self.assertRaises(test_cam_store.cam.CamError):
            store.select_configs([file])
        file.write_bytes(b'[account\nuser=sample')
        chosen=store.select_configs([file])
        (report,approval),_=test_cam_store.roll.execute(c.home,c.p,'roll_compare','',c.version,
                      selected=chosen,source=c.source,text=c.text,scope=c.scope)
        self.assertIsNone(approval)
        self.assertIn('oscam.user',report)
        self.assertNotIn('sample',report)

    def test_two_targets(self):
        first=self.fixture()
        first.prepare()
        def item(c):
            panel=SimpleNamespace(bound=c.p,scope=c.scope,approval=('roll_transfer',c.approval),
                 stopped_by_panel=False,version=c.version,versions=SimpleNamespace(currentText=lambda:c.version),
                 options=lambda:dict(scope=c.scope,approval=c.approval,text=c.text))
            return receiver_sync.target(SimpleNamespace(rollout=panel,profile=lambda:c.p,initial=c.p,t=TEXT['de']))
        a=item(first)
        self.assertFalse(receiver_sync.unique([a,a]))
        self.assertEqual(first.call('roll_transfer')[0],'done')
        from dataclasses import replace
        second=self.fixture()
        second.p=replace(second.p,name='Box B',host='192.168.10.32')
        second.client.get_transport.return_value.get_remote_server_key.return_value.fingerprint='other'
        second.slot='Slot-2'
        second.prepare()
        b=item(second)
        self.assertTrue(receiver_sync.unique([a,b]))
        for field in ('host','key','device'):
            self.assertFalse(receiver_sync.unique([a,replace(b,**{field:getattr(a,field)})]))
        second.slot='Slot-1'
        with self.assertRaises(test_cam_store.cam.CamError):
            second.call('roll_transfer')
        second.slot='Slot-2'
        rename=second.fs.posix_rename
        def fail(src,dst):
            if dst==second.p.service:
                raise OSError()
            rename(src,dst)
        second.fs.posix_rename=fail
        self.assertEqual(second.call('roll_transfer')[0],'roll_partial')
        for c,n in ((first,2),(second,1)):
            self.assertEqual(c.fs.items[c.p.binary][1],test_cam_store.executable(n))


class Diff(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root=Path(t.name).resolve()
        self.file=self.root/'a text.txt'
        self.git('init','-q')
        self.file.write_bytes(b'first\n')
        self.git('add','--',self.file.name)
        self.git('commit','-qm','baseline')
        self.file.write_bytes(b'staged\n')
        self.git('add','--',self.file.name)
        self.file.write_bytes(b'last\n')

    def git(self,*args):
        subprocess.run(['git','-c','user.name=Test','-c','user.email=test@example.invalid',
                        '-c','commit.gpgsign=false','-c','core.autocrlf=false',*args],cwd=self.root,check=True)

    def test_modes(self):
        index=self.root/'.git/index'
        before=index.read_bytes()
        for mode,removed,added in [(0,b'-staged',b'+last'),(1,b'-first',b'+staged'),(2,b'-first',b'+last')]:
            data=auto_diff.preview(self.root,mode).data
            self.assertIn(removed,data)
            self.assertIn(added,data)
        self.assertEqual(before,index.read_bytes())
        self.assertEqual(self.file.read_bytes(),b'last\n')

    def test_new_and_collision(self):
        name='Ä test.txt'
        (self.root/name).write_bytes(b'new\r\n')
        review=auto_diff.preview(self.root,0,[name])
        self.assertIn(b'+new\r\n',review.data)
        output=self.root/'export.patch'
        auto_diff.save(review,output)
        with self.assertRaises(FileExistsError):
            auto_diff.save(review,output)
        self.assertEqual(output.read_bytes(),review.data)
        with self.assertRaises(auto_diff.Problem):
            auto_diff.save(review,self.root/'oscam-emu.patch')

    def test_drift(self):
        review=auto_diff.preview(self.root,0)
        self.file.write_bytes(b'changed\n')
        with self.assertRaises(auto_diff.Problem):
            auto_diff.save(review,self.root/'x.patch')
        self.assertFalse((self.root/'x.patch').exists())

    def test_reject(self):
        for data in (b'password = hidden\n',b'\0binary',b'\xff'):
            self.file.write_bytes(data)
            with self.assertRaises(ValueError):
                auto_diff.preview(self.root,0)
        self.file.write_bytes(b'staged\n')
        with self.assertRaisesRegex(auto_diff.Problem,'empty343'):
            auto_diff.preview(self.root,0)
        for n in ('PLANUNG-3.4.3.md','oscam.user','.env','../x'):
            with self.assertRaises(ValueError):
                auto_diff.safe(self.root,n)

    def test_rename(self):
        self.file.rename(self.root/'new.txt')
        diff=auto_diff.preview(self.root,0,['new.txt']).data
        self.assertIn(b'deleted file mode',diff)
        self.assertIn(b'new file mode',diff)
