"""Read-only scanner tests on isolated local fixtures."""
from pathlib import Path
import tempfile
import unittest
from patch_compatibility_scanner import _parse_patch, _overlap, _last_line


class Scanner(unittest.TestCase):
    def parse(self, data):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root)/'sample.diff'
            path.write_bytes(data.encode())
            return _parse_patch(path)

    def test_multiple_gnu_files_and_header_like_changes(self):
        rows = self.parse('diff -Naur old/x new/x\n--- x\tstamp\n+++ x\tstamp\n'
                          '@@ -4 +4 @@\n--- old text\n+++ new text\n'
                          '--- ./dir/y z\tstamp\n+++ ./dir/y z\tstamp\n'
                          '@@ -0,0 +1 @@\n+content\n')
        self.assertEqual([r['path'] for r in rows],['x','dir/y z'])
        self.assertEqual(rows[0]['hunks'][0]['changes'],['--- old text','+++ new text'])

    def test_git_delete_and_creation(self):
        rows = self.parse('diff --git a/x b/x\n--- a/x\n+++ /dev/null\n@@ -1 +0,0 @@\n-a\n'
                          '--- /dev/null\n+++ b/y\n@@ -0,0 +1 @@\n+new\n')
        self.assertEqual([r['path'] for r in rows],['x','y'])

    def test_invalid_is_not_a_clean_comparison(self):
        for body in ('', 'invalid', '--- a\n+++ b\n', '--- a\n+++ b\n@@ -1 +1 @@\n-x\n',
                     'GIT binary patch\n'):
            with self.subTest(body=body), self.assertRaises(ValueError):
                self.parse(body)

    def test_range(self):
        a,b = self.parse('--- x\n+++ x\n@@ -9,2 +9 @@\n a\n-b\n@@ -11 +10 @@\n-c\n+d\n')[0]['hunks']
        self.assertEqual(_last_line(a),10)
        self.assertFalse(_overlap(a,b))
        self.assertTrue(_overlap(a,dict(old_start=10,old_count=1)))
