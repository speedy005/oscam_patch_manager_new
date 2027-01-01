"""New per-file status and progress paths in the rollout panel."""
import unittest
from unittest.mock import patch
import cam_rollout as rollout
from cam_rollout_dialog import result_report
from cam_text import TEXT
import test_rollout337 as fixtures


class FileResults(unittest.TestCase):
    def setUp(self):
        self.case = fixtures.Rollout()
        self.addCleanup(self.case.doCleanups)
        self.case.setUp()
        self.events = []

    def transfer(self):
        f = self.case
        (status, hashes), _ = rollout.execute(
            f.home, f.p, 'roll_transfer', 'fixture', f.version, source=f.source,
            scope=f.scope, text=f.text, approval=f.approved, language='de', progress=self.events.append)
        f.client.exec_command.assert_not_called()
        return status, hashes

    def test_second_target_error_is_explained(self):
        f = self.case
        rename = f.fs.posix_rename
        def fail_script(src, dst):
            if dst == f.p.service:
                raise OSError("fixture")
            rename(src,dst)
        with patch.object(f.fs,'posix_rename',fail_script):
            status, hashes = self.transfer()
        self.assertEqual(status,'roll_partial')
        for lang,t in TEXT.items():
            report = result_report(t,f.p,f.version,status,hashes)
            self.assertIn('= CAM · '+t['roll_previous'],report,lang)
            self.assertIn('= '+t['roll_startup']+' · '+t['roll_previous'],report)
            self.assertIn(f.version,report)
            self.assertEqual(report.count('SHA256'),2)

    def test_unknown_and_mismatched_target(self):
        f = self.case
        for t in TEXT.values():
            report = result_report(t,f.p,f.version,'roll_partial',dict(cam='?',script='! '+'1'*64))
            self.assertIn(t['roll_other'],report)
            self.assertIn(t['roll_unreadable'],report)
            self.assertNotIn('SHA256 ?',report)
            self.assertEqual(report.count('SHA256'),1)

    def test_separate_progress_and_verified_results(self):
        f = self.case
        status, hashes = self.transfer()
        self.assertEqual(status,'done')
        self.assertEqual(self.events,[f'{phase} · {label} · {path}'
            for phase in ('Vorbereitung','Austausch')
            for label,path in [('CAM',f.p.binary),('Startskript',f.p.service)]])
        report=result_report(TEXT['de'],f.p,f.version,status,hashes)
        self.assertEqual(report.count('Zielstand bestätigt'),2)
        for digest in hashes.values():
            self.assertIn('SHA256 '+digest,report)
