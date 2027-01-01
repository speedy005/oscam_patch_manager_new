from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest
from unittest.mock import patch
import portable_patch_files as files


class PatchTargets(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        home = Path(tmp.name)
        self.profile = SimpleNamespace(install_dir=home, data_dir=home/'data',
                                       backup_dir=home/'backup',output_dir=home/'out')
        self.profile.output_dir.mkdir()
        self.target = home/'target'
        self.target.mkdir()
        self.cfg = {k+'_patch_path':str(self.target) for k in ('s3','s4','ncam')}
        self.active = self.target/'oscam-emu.patch'

    def copy(self, emu=802, target='s4', **kwargs):
        name = f'oscam-emu-{emu}.patch'
        (self.profile.output_dir/name).write_bytes(f'patch version: 2.26.12-12100-{emu} (90a6f65a)\n'.encode())
        return files.copy_patch(self.cfg,target,self.profile,owner=SimpleNamespace(active_patch_name=name),**kwargs)

    def test_matrix(self):
        for tool in ('s3_gorgone','s3_speedy005','s4','ncam'):
            with self.subTest(tool=tool):
                self.target = self.profile.install_dir/tool
                self.target.mkdir()
                self.cfg = {k+'_patch_path':str(self.target) for k in ('s3','s4','ncam')}
                before = None
                for emu in (802,803,802,803):
                    dest,backup,_ = self.copy(emu,tool,confirm=lambda *a:True)
                    self.assertEqual(list(self.target.glob('*.patch')),[dest])
                    self.assertEqual(dest.name,'oscam-emu.patch')
                    if before:
                        self.assertEqual(backup.read_bytes(),before)
                        self.assertRegex(backup.name,rf'^oscam-emu_\d{{4}}-\d\d-\d\d_\d{{6}}Z_r12100_EMU{1605-emu}(_\d+)?\.bak$')
                    before = dest.read_bytes()
                    self.assertIn(f'-{emu} '.encode(),before)
                self.assertIsNone(self.copy(803,tool)[1])
                self.assertEqual(len(list(self.target.glob('*.bak'))),3)

    def test_conflicts(self):
        self.copy()
        old = self.active.read_bytes()
        with self.assertRaises(PermissionError):
            self.copy(803,confirm=lambda *a:False)
        (self.target/'oscam-emu-803.patch').write_bytes(b'external')
        with self.assertRaises(FileExistsError):
            self.copy(803,confirm=lambda *a:True)
        self.assertEqual(self.active.read_bytes(),old)

    def test_failed_backup(self):
        self.copy()
        old = self.active.read_bytes()
        with patch.object(files,'atomic_write_bytes',side_effect=OSError):
            with self.assertRaises(OSError):
                self.copy(803,confirm=lambda *a:True)
        self.assertEqual(self.active.read_bytes(),old)

    def test_changed_during_prompt(self):
        self.copy()
        def change(*args):
            self.active.write_bytes(b'elsewhere')
            return True
        with self.assertRaises(OSError):
            self.copy(803,confirm=change)
        self.assertEqual(self.active.read_bytes(),b'elsewhere')

    def test_s3_separation(self):
        for name in ('s3','s3_speedy005'):
            (self.target/name/'support/patches').mkdir(parents=True)
        self.cfg = {'s3_custom_path':str(self.target),'s3_repository_name':'S3 Simplebuild speeddy005'}
        speedy = self.copy(target='s3')[0]
        self.assertEqual(speedy.parent,self.target/'s3_speedy005/support/patches')
        self.cfg['s3_repository_name']='S3 Simplebuild (Original)'
        original = self.copy(target='s3')[0]
        self.assertEqual(original.parent,self.target/'s3/support/patches')
        self.cfg['s3_custom_path']=str(self.target/'s3_speedy005')
        with self.assertRaises(ValueError):
            self.copy(target='s3')
        self.cfg['s3_gorgone_patch_path']=str(original.parent)
        self.assertEqual(self.copy(target='s3')[0],original)
        self.cfg['s3_speedy_patch_path']=str(original.parent)
        with self.assertRaises(ValueError):
            self.copy(target='s3')

    def test_old_unknown(self):
        self.active.write_bytes(b'old without header')
        with self.assertRaises(PermissionError):
            self.copy(confirm=lambda *a:False)
        backup=self.copy(confirm=lambda *a:True)[1]
        self.assertTrue(backup.name.endswith('r-unknown_EMU-unknown.bak'))
        self.assertEqual(backup.read_bytes(),b'old without header')

    def test_gui_preview(self):
        from PyQt6.QtWidgets import QApplication,QWidget
        app=QApplication.instance() or QApplication([])
        owner=QWidget()
        owner.active_patch_name='oscam-emu-802.patch'
        (self.profile.output_dir/owner.active_patch_name).write_bytes(b'patch version: 2.26.12-12100-802\n')
        calls=[]
        with self.assertRaises(PermissionError):
            files.copy_patch(self.cfg,'s4',self.profile,owner=owner,confirm=lambda *a:calls.append(a))
        self.assertEqual(calls,[(self.active,'∅','r12100_EMU802')])
        self.assertFalse(self.active.exists())
        owner.close()

    def test_filter_matrix(self):
        for tool,key in (('s3_gorgone','s3_gorgone'),('s3_speedy005','s3_speedy'),('s4','s4'),('ncam','ncam')):
            self.target=self.profile.install_dir/tool
            self.target.mkdir()
            self.cfg={key+'_patch_path':str(self.target)}
            for mask in ('oscam-emu-802','*.patch*','oscam-emu-803.patch','*.patch *.bak',''):
                self.cfg[key+'_patch_filter']=mask
                with self.assertRaises(ValueError):
                    self.copy(target=tool)
                self.assertEqual(list(self.target.iterdir()),[])
            self.cfg[key+'_patch_filter']='*.patch' if tool=='s4' else '*'
            dest=self.copy(target=tool)[0]
            self.cfg[key+'_patch_filter']='oscam-emu.patch' if tool=='s4' else 'oscam-emu'
            self.copy(803,tool,confirm=lambda *a:True)
            self.assertEqual(list(self.target.glob('*.patch')),[dest])
            self.assertEqual(len(list(self.target.glob('*.bak'))),1)
