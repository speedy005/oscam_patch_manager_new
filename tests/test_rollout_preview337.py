"""New report cases only, including recovery from a damaged receiver copy."""
import unittest
from copy import deepcopy
from unittest.mock import patch

import cam_rollout as rollout
from cam_text import TEXT
import test_rollout337 as fixtures


class Preview(unittest.TestCase):
    def setUp(self):
        self.meta = {name: dict(path='/link/'+name, target='/real/'+name, mode=0o751,
                                uid=5, gid=19, links=[('/link/'+name, '../real/'+name)])
                     for name in ('cam', 'script')}
        self.old = dict(cam=fixtures.executable(1), script=b'first\nold\n')
        self.new = dict(cam=fixtures.executable(2), script='first\nneu ä\n'.encode())

    def test_localized_sides_and_exact_diff(self):
        initial = deepcopy((self.meta, self.old, self.new))
        for lang,t in TEXT.items():
            with self.subTest(lang=lang):
                report = rollout.preview(self.meta,self.old,self.new,language=lang,
                                         source='/local/new CAM',backup='v1')
                self.assertIn('--- '+t['roll_backup']+' · v1\n+++ '+t['roll_edit'],report)
                self.assertIn(' first\n-old\n+neu ä',report)
                self.assertIn('+ /local/new CAM',report)
                self.assertEqual(report.count('ELF64 · LE · x86-64'),2)
                self.assertEqual(report.count('0751  UID/GID 5/19'),2)
                self.assertIn('/link/script → ../real/script',report)
                for data in (*self.old.values(), *self.new.values()):
                    self.assertIn(rollout.core.digest(data),report)
        self.assertEqual((self.meta,self.old,self.new),initial)

    def test_mixed_and_missing_endings(self):
        self.old['script'] = b'first\r\nold\rthird\nlast'
        report = rollout.preview(self.meta,self.old,self.new,language='de',restore=True)
        for part in ('LF × 1 · CRLF × 1 · CR × 1','-first  ⟦CRLF⟧',
                     '-old  ⟦CR⟧','-last  ⟦Kein Zeilenumbruch am Ende⟧'):
            self.assertIn(part,report)
        self.assertNotIn('\r',report)

    def test_target_remains_strict(self):
        self.new['script'] = b'\xff'
        with self.assertRaises(UnicodeDecodeError):
            rollout.preview(self.meta,self.old,self.new,restore=True)

    def test_unchanged_files(self):
        report = rollout.preview(self.meta,self.old,self.old,language='de')
        self.assertEqual(report.count('= Bytegleich'),2)
        self.assertNotIn('@@',report)

    def test_real_restore_preview_damaged_current_copy(self):
        fixture = fixtures.Rollout()
        self.addCleanup(fixture.doCleanups)
        fixture.setUp()
        fixture.fs.add(fixture.p.service,data=b'\xff\r\n')
        fixture.fs.add(fixture.p.binary,data=b'damaged')
        before = deepcopy(fixture.fs.items)
        with patch.object(fixture.fs,'posix_rename',side_effect=AssertionError('write')):
            (report,approval),_ = rollout.execute(fixture.home,fixture.p,'roll_restore_check',
                                                  'fake',fixture.version,scope=fixture.scope,language='de')
        self.assertIn('ELF-Architektur nicht ermittelbar',report)
        self.assertIn(r'-\xff  ⟦CRLF⟧',report)
        self.assertIn('+++ Sicherung · '+fixture.version,report)
        self.assertEqual(approval[1]['version'],fixture.version)
        self.assertEqual(fixture.fs.items,before)
        fixture.client.exec_command.assert_not_called()
