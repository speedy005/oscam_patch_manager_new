"""Offline CAM actions. No real SSH connection, service script or process is used."""
import stat
from contextlib import nullcontext
from pathlib import PurePosixPath
import unittest
from unittest.mock import MagicMock, patch

import cam_access as cam
from cam_native import identify
from test_cam_inventory import Tree


class Fixture(Tree):
    def readlink(self,path):
        if path=='/var/tmp':return '/var/volatile/tmp'
        return super().readlink(path)


class ServiceTest(unittest.TestCase):
    def setUp(self):
        self.fs=Fixture()
        self.client=MagicMock()
        self.client.open_sftp.side_effect=lambda:nullcontext(self.fs)
        self.fs.add('/proc/1/stat',data=b'1 (init) S 0 '+b'0 '*20)
        self.fs.add('/var/volatile/tmp',stat.S_IFDIR|0o1777)
        self.fs.add('/var/tmp',stat.S_IFLNK|0o777)
        self.install('/opt/cam/service','/opt/bin/oscam-test',
            b'#!/bin/sh\ncase "$1" in\nstart) exec /opt/bin/oscam-test;;\n'
            b'stop) killall oscam-test;;\nrestart) "$0" stop; "$0" start;;\nesac\n')
        self.process(42)
        self.client.exec_command.side_effect=AssertionError('unexpected SSH action')

    def install(self,script,binary,raw):
        self.script,self.binary,self.raw=script,binary,raw
        spec=identify(script,raw)
        self.assertIsNotNone(spec)
        self.directory=spec.config or '/opt/settings'
        self.p=cam.Profile('Demo','192.168.10.31','user',binary=binary,
                           manager='init.d',service=script,directory=self.directory)
        self.fs.add(self.directory,stat.S_IFDIR|0o755)
        self.fs.add(binary)
        self.fs.add(script,data=raw)

    def process(self,pid,parent=1,exe=None,start=7):
        pid=str(pid)
        exe=exe or self.binary
        self.fs.links[pid]=exe
        self.fs.args[pid]=exe.encode()+b'\0--config-dir\0'+self.directory.encode()+b'\0'
        prefix='/proc/'+pid+'/'
        self.fs.add(prefix+'status',data=f'Pid:\t{pid}\nPPid:\t{parent}\n'.encode())
        self.fs.add(prefix+'stat',data=(f'{pid} ({PurePosixPath(exe).name}) S {parent} '+
                    '0 '*17+str(start)+' 0\n').encode())

    def act(self,action,accept):
        return cam.control(self.client,self.p,action,confirm=accept)

    @patch('cam_access.run_fixed')
    def test_confirm_each_action_and_verify(self,run):
        def simulate(client,command):
            self.fs.links={'1':'/sbin/init'}
            if not command.endswith(' stop'):self.process(51 if command.endswith(' restart') else 52)
            return 0,''
        run.side_effect=simulate
        for action,result in [('restart','running'),('stop','stopped'),('start','running')]:
            run.reset_mock()
            question=MagicMock(return_value=True)
            self.assertEqual(self.act(action,question),result)
            question.assert_called_once()
            run.assert_called_once_with(self.client,self.script+' '+action)

    @patch('cam_access.run_fixed')
    def test_cancel_or_missing_confirmation(self,run):
        for confirm in [None,lambda *_:False]:
            with self.assertRaises(cam.CamError):self.act('stop',confirm)
        run.assert_not_called()

    @patch('cam_access.run_fixed')
    def test_foreign_process(self,run):
        self.process(53,exe='/other/oscam-test')
        question=MagicMock(return_value=True)
        with self.assertRaises(cam.CamError):self.act('restart',question)
        question.assert_not_called()
        run.assert_not_called()

    @patch('cam_access.run_fixed')
    def test_pid_reused_during_confirmation(self,run):
        def change(*_):
            self.process(42,start=99)
            return True
        with self.assertRaises(cam.CamError):self.act('stop',change)
        run.assert_not_called()

    @patch('cam_access.run_fixed')
    def test_script_changed_during_confirmation(self,run):
        def change(*_):
            self.fs.add(self.script,data=self.raw+b'reboot\n')
            return True
        with self.assertRaises(cam.CamError):self.act('restart',change)
        run.assert_not_called()

    @patch('time.sleep')
    @patch('cam_access.run_fixed',return_value=(0,'OK'))
    def test_unchanged_tree_is_not_a_restart(self,run,sleep):
        with self.assertRaisesRegex(cam.CamError,'state_unknown'):
            self.act('restart',lambda *_:True)
        run.assert_called_once()

    def test_other_kill_targets_not_authorized(self):
        for target in (b'killall oscam',b'killall -9 oscam-test',b'killall $OTHER',b'killall oscam-test; reboot'):
            self.assertIsNone(identify(self.script,self.raw.replace(b'killall oscam-test',target)))


    @patch('cam_access.run_fixed')
    def test_independent_instance_same_binary(self,run):
        self.process(77,parent=1)
        with self.assertRaisesRegex(cam.CamError,'native_conflict'):
            self.act('restart',lambda *_:True)
        run.assert_not_called()

    @patch('cam_access.run_fixed')
    def test_name_collision_during_review(self,run):
        def confirm(*_):
            self.process(77,exe='/other/oscam-test')
            return True
        with self.assertRaisesRegex(cam.CamError,'native_conflict'):
            self.act('stop',confirm)
        run.assert_not_called()
