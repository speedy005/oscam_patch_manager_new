import tempfile
from pathlib import Path
from unittest.mock import patch
from dataclasses import replace
import cam_access as cam
import cam_trust
import unittest
import test_cam_native as base


class ProfileTrust(unittest.TestCase):
    def setUp(self):
        self.t=base.ServiceTest()
        self.t.setUp()
        t=self.t
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home=Path(temp.name)
        self.owner=1000
        orig=t.fs.lstat
        def meta(path):
            a=orig(path)
            a.st_gid=0
            if path=='/opt/bin':
                a.st_uid=self.owner
                a.st_mode|=getattr(self,'write',0)
            return a
        t.fs.lstat=meta
        t.fs.add(t.binary,data=b'program')
        self.key=t.client.get_transport().get_remote_server_key()
        self.key.get_name.return_value='ssh-ed25519'
        self.key.fingerprint='pin A'
        self.calls=[]
        self.file=cam_trust.record(self.home,t.p)
        def simulate(client,command):
            self.calls.append(command)
            t.fs.links={'1':'/sbin/init'}
            t.process(60+len(self.calls))
            return 0,''
        mock=patch('cam_access.run_fixed',side_effect=simulate)
        mock.start()
        self.addCleanup(mock.stop)

    def act(self,choice,profile=None):
        def confirm(*args):
            if len(args)==3:
                self.assertEqual(choice in ('once','save',False),True)
                return choice
            self.assertEqual(choice,'ordinary')
            return True
        return cam.control(self.t.client,profile or self.t.p,'restart',home=self.home,confirm=confirm)

    def test_once_cancel(self):
        self.act('once')
        with self.assertRaises(cam.CamError):self.act(False)
        self.assertFalse(self.file.exists())
        self.assertEqual(len(self.calls),1)

    def test_saved_revoke_and_profile_isolation(self):
        self.act('save')
        self.act('ordinary')
        with self.assertRaises(cam.CamError):self.act(False,replace(self.t.p,name='Other'))
        self.act('ordinary')
        cam_trust.revoke(self.home,self.t.p)
        with self.assertRaises(cam.CamError):self.act(False)
        self.assertEqual(len(self.calls),3)

    def test_changes_invalidate(self):
        self.act('save')
        self.key.fingerprint='pin B'
        with self.assertRaises(cam.CamError):self.act(False)
        self.act('save')
        self.owner=2001
        with self.assertRaises(cam.CamError):self.act(False)
        self.act('save')
        self.t.fs.add(self.t.binary,data=b'changed')
        with self.assertRaises(cam.CamError):self.act(False)
        self.act('save')
        self.t.fs.add(self.t.script,data=self.t.raw+b'\n')
        with self.assertRaises(cam.CamError):self.act(False)
        self.assertEqual(len(self.calls),4)

    def test_write_and_script_protection(self):
        self.write=0o020
        with self.assertRaises(cam.CamError):self.act('once')
        self.write=0
        self.t.fs.add(self.t.binary,0o100777,b'insecure')
        with self.assertRaises(cam.CamError):self.act('once')
        self.assertFalse(self.calls)

    def test_changed_during_prompt(self):
        def confirm(*args):
            self.t.fs.add(self.t.binary,data=b'changed')
            return 'save'
        with self.assertRaises(cam.CamError):
            cam.control(self.t.client,self.t.p,'restart',home=self.home,confirm=confirm)
        self.assertFalse(self.file.exists())
        self.assertFalse(self.calls)

    def test_inventory_does_not_grant_control(self):
        t=self.t
        self.assertEqual(cam.inspect_script(t.fs,t.script,{}),t.binary)
        self.assertFalse(self.file.exists())
        with self.assertRaises(cam.CamError):
            cam.control(t.client,t.p,'restart',home=self.home)
        with self.assertRaises(cam.CamError):
            cam.trusted(t.fs,t.binary)
        self.assertFalse(self.calls)

    def test_saved_still_requires_action_confirmation(self):
        self.act('save')
        with self.assertRaises(cam.CamError):
            cam.control(self.t.client,self.t.p,'stop',home=self.home,confirm=lambda *_:False)
        self.assertEqual(len(self.calls),1)
        self.assertTrue(self.file.exists())

    def test_other_image_uses_normal_flow(self):
        self.act('save')
        self.owner=0
        self.act('ordinary',replace(self.t.p,name='Other'))
        self.assertTrue(self.file.exists())
        self.assertEqual(len(self.calls),2)
