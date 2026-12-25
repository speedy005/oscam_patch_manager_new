import ast
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import source_review_dialog as review


class SourceReviewTests(unittest.TestCase):
    def test_archive_info_is_fixed_and_read_only(self):
        for v in ('802', '803'):
            result = review.archive_details(v, 'de')
            self.assertIn('archive-emu-' + v + '-20261225', result)
            self.assertIn('nicht live geprüft', result)
        with self.assertRaises(KeyError):
            review.archive_details('other', 'de')

    def test_local_metadata_and_no_changes(self):
        git = shutil.which('git')
        if not git:
            self.skipTest('Git unavailable')
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            def run(*args):
                return subprocess.check_output([git, *args], cwd=root).strip().decode()
            run('init', '-q')
            (root/'file.txt').write_text('fixture')
            run('add', 'file.txt')
            run('-c', 'user.name=Test', '-c', 'user.email=test@example.invalid', 'commit', '-qm', 'fixture')
            before = (root/'.git/index').read_bytes()
            expected = (run('rev-parse', 'HEAD'), run('rev-parse', 'HEAD^{tree}'))
            with patch.dict(os.environ, {'GIT_DIR': 'nonexistent', 'GIT_WORK_TREE': 'wrong'}):
                self.assertEqual(review.local_revision(git, root), expected)
            self.assertEqual((root/'.git/index').read_bytes(), before)
            self.assertEqual(run('status', '--porcelain'), '')
            child = root/'child'
            child.mkdir()
            with self.assertRaises(ValueError):
                review.local_revision(git, child)

    def test_gui_button_targets_review(self):
        folder = Path(review.__file__).parent
        tree = ast.parse((folder/'gui_layout.py').read_text(encoding='utf-8'))
        entries = [n for n in ast.walk(tree) if isinstance(n, ast.Tuple) and len(n.elts) == 7 and isinstance(n.elts[0], ast.Constant) and n.elts[0].value == 'github_upload_emu']
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0].elts[3].attr, 'show_emu_source_review')

    def test_all_languages(self):
        for lang in ('de', 'en', 'it', 'pl', 'tr', 'gr', 'el'):
            self.assertTrue(review.selection_tooltip(lang))
            self.assertIn('123cb4c7', review.archive_details('802', lang))
