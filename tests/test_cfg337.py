"""New multi-builder duplicate cases. Never execute a Makefile or apply patches."""
from pathlib import Path
import tempfile
import unittest

from multi_conflicts import check


class CfgDuplicates(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.folder = self.root/'patches'
        self.folder.mkdir()
        (self.root/'.pc').mkdir()
        for name in ('patches/series','.pc/applied-patches'):
            (self.root/name).write_text('cfg-a.patch\ncfg-b.patch\n')

    def pair(self, changes=('+new','+new'), targets=('config.h','config.h')):
        for index, name in enumerate(('cfg-a.patch','cfg-b.patch')):
            stamp = f'2026-01-0{index+1} 12:00:00.123456789 +0100'
            target = targets[index]
            (self.folder/name).write_text(
                f'diff -Naur source/{target} target/{target}\n'
                f'--- {target}\t{stamp}\n+++ {target}\t{stamp}\n'
                f'@@ -1 +1 @@\n-previous\n{changes[index]}\n')

    def test_quilt_and_series_timestamp_only(self):
        self.pair()
        snapshot = {p:p.read_bytes() for p in self.folder.iterdir()}
        self.assertEqual(check(self.root), [('dup_patch','CFG · patches/series'),
                                            ('dup_patch','CFG · .pc/applied-patches')])
        self.assertEqual(snapshot,{p:p.read_bytes() for p in self.folder.iterdir()})

    def test_quilt_identical_without_series(self):
        self.pair()
        (self.folder/'series').unlink()
        (self.folder/'cfg-b.patch').write_bytes((self.folder/'cfg-a.patch').read_bytes())
        self.assertEqual(check(self.root), [('dup_patch','CFG · .pc/applied-patches')])

    def test_different_paths(self):
        self.pair(targets=('config.h','other.h'))
        self.assertEqual(check(self.root), [])

    def test_timestamp_in_payload_is_significant(self):
        self.pair(changes=('+++ item\t2026-01-01 12:00:00 +0100',
                           '+++ item\t2026-01-02 12:00:00 +0100'))
        self.assertEqual(check(self.root), [])

    def test_missing_series_files_do_not_mask_local_layout(self):
        for name in ('cfg-a.patch','cfg-b.patch'):
            (self.root/'.pc'/name).write_text('legacy content')
        self.assertEqual(check(self.root), [('dup_patch','CFG · .pc/applied-patches')])

    def test_quilt_uses_patches_instead_of_local_shadow(self):
        self.pair()
        for name in ('cfg-a.patch','cfg-b.patch'):
            (self.root/'.pc'/name).write_text(name)
        self.assertIn(('dup_patch','CFG · .pc/applied-patches'),check(self.root))

    def test_quilt_no_link_traversal(self):
        self.pair()
        external=self.root/'external'
        self.folder.rename(external)
        try:
            self.folder.symlink_to(external,target_is_directory=True)
        except OSError as exc:
            self.skipTest(str(exc))
        self.assertEqual(check(self.root),[])
