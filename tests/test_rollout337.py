"""Offline rollout with in-memory SFTP, no external process or network."""
from contextlib import contextmanager, nullcontext
from dataclasses import replace
from pathlib import Path
import io
import stat
import struct
import tempfile
import unittest
from unittest.mock import Mock, patch

import cam_store
from types import SimpleNamespace
from cryptography.fernet import Fernet
import cam_access as cam
import cam_rollout as roll
from test_cam_inventory import Tree


def executable(marker):
    data = bytearray(128)
    data[:7] = b'\x7fELF\x02\x01\x01'
    struct.pack_into('<HHIQQQIHHH',data,16,2,62,1,120,64,0,0,64,56,1)
    struct.pack_into('<II6Q',data,64,1,5,0,0,0,128,128,1)
    data[-1] = marker
    return bytes(data)


class Files(Tree):
    def lstat(self,path):
        info = super().lstat(path)
        info.st_gid = 12
        return info

    def open(self,path,mode):
        if mode == 'rb':
            return super().open(path,mode)
        assert mode == 'wx' and path not in self.items
        self.add(path)
        return self.writer(path)

    @contextmanager
    def writer(self,path):
        stream = io.BytesIO()
        yield stream
        self.items[path] = self.items[path][0],stream.getvalue()

    def chmod(self,path,mode):
        self.items[path] = stat.S_IFREG|mode,self.items[path][1]

    def chown(self,path,uid,gid):
        assert (uid,gid)==(0,12)

    def posix_rename(self,path,target):
        self.items[target] = self.items.pop(path)

    def remove(self,path):
        del self.items[path]


def temporary_home(case):
    tmp=tempfile.TemporaryDirectory()
    case.addCleanup(tmp.cleanup)
    home=Path(tmp.name)
    extended=cam_store.storage_path(home)
    if extended!=home:
        import shutil
        # Clean up deep snapshots with the same long-path support as the writer.
        case.addCleanup(shutil.rmtree,extended)
    return home


class Rollout(unittest.TestCase):
    def setUp(self):
        self.home = temporary_home(self)
        self.p = cam.Profile('Box · A','192.168.10.31','root',manager='init.d',
                             binary='/opt/bin/oscam',service='/opt/init/softcam.oscam')
        self.fs = Files()
        self.original = b'#!/bin/sh\ncase "$1" in\nstart) exec /opt/bin/oscam;;\nstop) killall oscam;;\nesac\n'
        self.text = self.original.decode().replace('exec ','')
        self.fs.add(self.p.binary,data=executable(1))
        self.fs.add(self.p.service,data=self.original)
        self.source = self.home/'candidate'
        self.source.write_bytes(executable(2))
        client = self.client = Mock()
        client.get_transport.return_value.get_remote_server_key.return_value.fingerprint = 'test'
        client.open_sftp.side_effect = lambda:nullcontext(self.fs)
        session = patch.object(cam,'ssh_session',side_effect=lambda *a:nullcontext(client))
        session.start()
        self.addCleanup(session.stop)
        self.fs.add(self.p.directory,stat.S_IFDIR|0o755)
        self.app=self.home/'app'
        self.app.mkdir()
        vault={'cam-backup-v1':Fernet.generate_key().decode()}
        for handle in (patch.object(cam.transfer,'Vault',return_value=vault),
                       patch.object(cam_store,'detect',return_value='Slot-1'),
                       patch.object(cam_store,'APP_PATHS',SimpleNamespace(install_dir=self.app))):
            handle.start()
            self.addCleanup(handle.stop)
        self.version = ''
        self.version,_,self.root,self.scope,_ = self.call('roll_fetch')
        _,self.approved = self.call('roll_compare')

    def call(self,action):
        return roll.execute(self.home,self.p,action,'fake',self.version,source=self.source,
                            scope=getattr(self,'scope',None),text=self.text,approval=getattr(self,'approved',None))[0]

    def test_stop_guard(self):
        args=(self.home,self.p,self.client,self.version,self.source,self.text,self.approved,False,self.scope)
        roll.before_stop(*args)
        self.fs.add(self.p.binary,data=executable(3))
        with self.assertRaisesRegex(cam.CamError,'conflict'):
            roll.before_stop(*args)
        self.fs.add(self.p.binary,data=executable(1))
        (self.root/'Startskripte'/'Original'/self.version/'script').write_bytes(b'changed')
        with self.assertRaisesRegex(cam.CamError,'archive_error'):
            roll.before_stop(*args)
        self.client.exec_command.assert_not_called()

    def test_restore_guard(self):
        self.call('roll_transfer')
        _,self.approved=self.call('roll_restore_check')
        roll.before_stop(self.home,self.p,self.client,self.version,None,None,self.approved,True,self.scope)
        self.approved[1]['version']='other'
        with self.assertRaisesRegex(cam.CamError,'conflict'):
            self.call('roll_restore')

    def test_roundtrip(self):
        self.assertEqual(self.call('roll_transfer')[0],'done')
        self.assertEqual(self.fs.items[self.p.binary][1],executable(2))
        _,self.approved = self.call('roll_restore_check')
        self.assertEqual(self.call('roll_restore')[0],'done')
        self.assertEqual(self.fs.items[self.p.binary][1],executable(1))
        self.assertEqual(self.fs.items[self.p.service][1],self.original)

    def test_changed_source_target_or_image(self):
        self.source=self.root/'Neu'/self.approved[2]/'CAM'/'cam'
        self.source.write_bytes(executable(3))
        with self.assertRaises(cam.CamError):
            self.call('roll_transfer')
        self.source.write_bytes(executable(2))
        self.fs.add(self.p.binary,data=executable(4))
        with self.assertRaises(cam.CamError):
            self.call('roll_transfer')
        self.assertNotEqual(roll.workspace(self.home,self.p),
                            roll.workspace(self.home,replace(self.p,name='Box · B')))

    def test_running_and_partial(self):
        self.fs.links['2']=self.p.binary
        before=self.fs.items.copy()
        with self.assertRaisesRegex(cam.CamError,'state_unknown'):
            self.call('roll_transfer')
        self.assertEqual(before,self.fs.items)
        del self.fs.links['2']
        rename=self.fs.posix_rename
        def fail_second(path,target):
            if target == self.p.service:
                raise OSError()
            rename(path,target)
        with patch.object(self.fs,'posix_rename',fail_second):
            self.assertEqual(self.call('roll_transfer')[0],'roll_partial')
        self.assertEqual(self.fs.items[self.p.service][1],self.original)
        self.assertEqual(self.fs.items[self.p.binary][1],executable(1))
        _,self.approved=self.call('roll_restore_check')
        self.assertEqual(self.call('roll_restore')[0],'done')
        self.assertEqual(before,self.fs.items)

    def test_links(self):
        self.fs.add('/opt/real/oscam',data=executable(1))
        self.fs.add('/opt/alias',stat.S_IFLNK|0o777)
        self.fs.add(self.p.binary,stat.S_IFLNK|0o777)
        links={self.p.binary:'../alias','/opt/alias':'/opt/real/oscam'}
        with patch.object(self.fs,'readlink',lambda path:links.get(path,'/sbin/init')):
            self.version,_,self.root,self.scope,_=self.call('roll_fetch')
            _,self.approved=self.call('roll_compare')
            self.assertEqual(self.call('roll_transfer')[0],'done')
            self.assertEqual(self.fs.items['/opt/real/oscam'][1],executable(2))
            self.assertTrue(stat.S_ISLNK(self.fs.lstat(self.p.binary).st_mode))

    def test_reject_abi_script_and_corrupt_backup(self):
        data=bytearray(executable(2))
        data[18]=40
        self.source.write_bytes(data)
        with self.assertRaisesRegex(cam.CamError,'roll_elf'):
            self.call('roll_compare')
        self.source.write_bytes(executable(2))
        self.text+='\r\n'
        with self.assertRaisesRegex(cam.CamError,'roll_script'):
            self.call('roll_compare')
        (self.root/'Original'/self.version/'CAM'/'cam').write_bytes(b'broken')
        with self.assertRaisesRegex(cam.CamError,'archive_error'):
            self.call('roll_transfer')


class RecoveryGuard(unittest.TestCase):
    def test_service_state_and_archive_binding(self):
        f=Rollout()
        self.addCleanup(f.doCleanups)
        f.setUp()
        _,approval=f.call('roll_restore_check')
        f.approved=approval
        f.fs.links['2']=f.p.binary
        with patch.object(cam_store.Store,'snapshot') as backup, patch.object(f.fs,'posix_rename') as install:
            with self.assertRaisesRegex(cam.CamError,'state_unknown'):
                f.call('roll_restore')
            backup.assert_not_called()
            install.assert_not_called()
        f.fs.links.pop('2')
        snapshot=cam_store.Store.snapshot
        def change(*args):
            result=snapshot(*args)
            f.fs.links['2']=f.p.binary
            return result
        with patch.object(cam_store.Store,'snapshot',change),patch.object(f.fs,'posix_rename') as install:
            with self.assertRaisesRegex(cam.CamError,'state_unknown'):
                f.call('roll_restore')
            install.assert_not_called()
        f.fs.links.pop('2')
        result,recovery=roll.execute(f.home,f.p,'roll_restore','fake',f.version,scope=f.scope,approval=approval)
        self.assertEqual(result[0],'done')
        self.assertNotEqual(recovery,f.version)
        _,f.approved=f.call('roll_compare')
        f.version=recovery
        with self.assertRaisesRegex(cam.CamError,'conflict'):
            f.call('roll_transfer')
        with self.assertRaisesRegex(cam.CamError,'conflict'):
            roll.before_stop(f.home,f.p,f.client,recovery,f.source,f.text,f.approved,False,f.scope)
