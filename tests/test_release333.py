import ast
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock
from types import SimpleNamespace
import custom_build as build
from cam_text import TEXT
from receiver_host_keys import UnknownHost

class Changes(unittest.TestCase):
    def test_labels(self):
        self.assertEqual(set(TEXT),set('de en it pl tr gr pt es'.split()))
        for t in TEXT.values():
            for key in 'custom_build workspace copy_inputs script trust_script build_log halt_job exit_code build_fail connections verify_host retry_host access_denied'.split():
                self.assertTrue(t[key].strip() and '�' not in t[key])

    def test_scoped_files(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/'working folder'
            root.mkdir()
            src=Path(d)/'sample.py'
            src.write_bytes(b'print(42)')
            build.copy_inputs(root,[src])
            with self.assertRaises((ValueError,OSError)):
                build.copy_inputs(root,[src])
            with self.assertRaises(ValueError):
                build.command(root,src)
            copied=root/src.name
            a=build.command(root,copied)
            copied.write_bytes(b'print(43)')
            self.assertNotEqual(a,build.command(root,copied))
            with self.assertRaises(ValueError):
                build.directory(root,root)

    def test_installer_output(self):
        tree=ast.parse((Path(__file__).resolve().parents[1]/'gui_actions.py').read_bytes())
        node=next(x for x in ast.walk(tree) if getattr(x,'name','')=='_update_log')
        ns={}
        exec(compile(ast.Module(body=[node],type_ignores=[]),'gui_actions.py','exec'),ns)
        parent=SimpleNamespace(_installation_window=Mock(),append_info=Mock(),info_text=Mock())
        ns['_update_log'](parent,'42%','info')
        parent._installation_window.append_event.assert_called_once_with('42%')
        parent.append_info.assert_not_called()
