"""Offline developer checks. No external API, release manager or privileged operations."""
import ast
import base64
from pathlib import Path
import string
import subprocess
import sys
import tempfile
import unittest
import cam_text
import signed_updates
import update_recovery as recovery
import version_metadata

ROOT=Path(__file__).resolve().parents[1]


class Preparation(unittest.TestCase):
    def test_installer(self):
        tree=ast.parse((ROOT/'installer.py').read_bytes())
        ns={}
        for node in tree.body:
            if isinstance(node,ast.Assign) and getattr(node.targets[0],'id',None) in {
                    'TEXT','LANGUAGE_CHOICES','YES_ANSWERS','INSTALL_VERSION'}:
                ns[node.targets[0].id]=ast.literal_eval(node.value)
            if isinstance(node,ast.For) and isinstance(node.iter,ast.Call) and ast.unparse(node.iter)=='TEXT.values()':
                exec(compile(ast.Module(body=[node],type_ignores=[]),'installer.py','exec'),ns)
            if isinstance(node,ast.FunctionDef) and node.name=='required_files':
                exec(compile(ast.Module(body=[node],type_ignores=[]),'installer.py','exec'),ns)
        self.assertEqual(set(ns['TEXT']),set(cam_text.TEXT))
        self.assertEqual(set(ns['YES_ANSWERS']),set(cam_text.TEXT))
        self.assertEqual(set(ns['LANGUAGE_CHOICES'].values()),set(cam_text.TEXT))
        fields=lambda t:sorted(k for _,k,_,_ in string.Formatter().parse(t) if k)
        for t in ns['TEXT'].values():
            self.assertEqual(set(t),set(ns['TEXT']['en']))
            self.assertIn('[8] Português',t['language'])
            for k,v in t.items():
                self.assertTrue(v.strip())
                self.assertEqual(fields(v),fields(ns['TEXT']['en'][k]))
        for name in ns['required_files']():
            self.assertTrue((ROOT/name).is_file(),name)
        source=(ROOT/'installer.py').read_bytes()
        for helper in ('installer_runtime.py','version_metadata.py'):
            self.assertIn(base64.b64encode((ROOT/helper).read_bytes()),source)
        self.assertEqual(ns['INSTALL_VERSION'],(ROOT/'version.txt').read_text(encoding='ascii').strip())
        version_metadata.check_version_files((ROOT/'version.txt').read_text(),(ROOT/'paths.py').read_text(encoding='utf8'),ns['INSTALL_VERSION'])

    def test_launch(self):
        with tempfile.TemporaryDirectory() as d:
            output=subprocess.check_output([sys.executable,'-B',str(ROOT/'main.py'),'--cli','--json','version'],cwd=d,timeout=25)
            self.assertIn((ROOT/'version.txt').read_bytes().strip(),output)

    def test_private_paths(self):
        for name in ('CAM-Verwaltung','receiver-praxis','cam-VERWALTUNG. '):
            import io,zipfile
            from application_services import check_update_paths
            data=io.BytesIO()
            with zipfile.ZipFile(data,'w') as archive:
                archive.writestr(signed_updates.PACKAGE_ROOT+'/'+name+'/private',b'data')
            with self.assertRaises(signed_updates.UpdateVerificationError):
                check_update_paths(data.getvalue())
            with self.assertRaises(recovery.UpdateRecoveryError):
                recovery._safe_relative('nested/'+name+'/private')

    def test_transaction(self):
        with tempfile.TemporaryDirectory() as d:
            app=Path(d).resolve()
            original=app/'version.txt'
            original.write_bytes(b'3.4.0')
            new=app/'cam_store.py'
            backup=app/'CAM-Verwaltung'/'private.enc'
            backup.parent.mkdir()
            backup.write_bytes(b'unchanged')
            tx,_=recovery.prepare_update_transaction(app,[original,new])
            original.write_bytes(b'3.4.1')
            new.write_bytes((ROOT/new.name).read_bytes())
            recovery.rollback_update_transaction(app,tx)
            self.assertFalse(new.exists())
            self.assertEqual(original.read_bytes(),b'3.4.0')
            self.assertEqual(backup.read_bytes(),b'unchanged')
