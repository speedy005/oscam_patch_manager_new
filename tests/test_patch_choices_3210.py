"""Regression cases for classic source selection and both entry points."""
import ast
from pathlib import Path
import unittest
from patch_repository import classic_target, PRESETS
from patch_choices_text import ROWS, KEYS, choice_text
from renew_status_dialog import create_dialog_text
from workflow_comparison import TARGETS, verify_emu

ROOT = Path(__file__).resolve().parents[1]


class PatchChoices(unittest.TestCase):
    def test_paired_repositories_regardless_of_last_selection(self):
        for selected in TARGETS.values():
            for requested,target in TARGETS.items():
                url,branch=classic_target(selected+'.git','master',requested,None,'de')
                self.assertEqual((url,branch),(target+'.git','master'))
        self.assertEqual(classic_target(PRESETS[0],'master',803,None,'de')[0],TARGETS[803]+'.git')

    def test_pins_cannot_move_to_another_source(self):
        for source,target in ((802,803),(803,802)):
            for branch,pin in [('master','a'*40),('feature',None),('emu-803',None)]:
                with self.assertRaises(ValueError):
                    classic_target(TARGETS[source],branch,target,pin,'de')
                self.assertEqual(classic_target(TARGETS[source],branch,source,pin,'de'),
                                 (TARGETS[source],branch))

    def test_custom_source_and_version_guard(self):
        for requested in TARGETS:
            custom='https://example.invalid/oscam-emu-new.git'
            self.assertEqual(classic_target(custom,'feature',requested,None,'en'),(custom,'feature'))
            with self.assertRaises(ValueError):
                verify_emu(f'#define EMU_VERSION {1605-requested}'.encode(),requested)

    def test_labels_in_all_languages(self):
        self.assertEqual(set(ROWS),set('de en it pl tr gr es pt'.split()))
        self.assertEqual(choice_text('de','renew'),'Patch erneuern')
        self.assertEqual(choice_text('el','renew'),choice_text('gr','renew'))
        for code,row in ROWS.items():
            self.assertEqual(len(row),len(KEYS))
            self.assertTrue(all(choice_text(code,k).strip() for k in KEYS))
            self.assertEqual(len({f'{s} · EMU {v}' for s in create_dialog_text(code)[2:4] for v in TARGETS}),4)

    def test_renewal_uses_same_chooser_and_preserves_status(self):
        tree=ast.parse((ROOT/'gui_layout.py').read_bytes())
        methods={n.name:ast.unparse(n) for n in ast.walk(tree) if isinstance(n,ast.FunctionDef)}
        self.assertIn('self._choose_patch_create_mode()',methods['callback_patch_create'])
        self.assertIn('self._choose_patch_create_mode(renewal=True)',methods['callback_patch_renew'])
        self.assertIn('show_renew_status_dialog(self)',methods['_choose_patch_create_mode'])
        self.assertIn('classic_target(',methods['_choose_patch_create_mode'])
        self.assertIn('classic_target(', (ROOT/'git_patch.py').read_text())
