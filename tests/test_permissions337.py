"""Private test trees only."""
import os
from pathlib import Path
import stat
import tempfile
import unittest

from platform_services import repair_owner_permissions


class Permissions(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "app"
        self.root.mkdir()

    def repair(self):
        return repair_owner_permissions(self.root, self.fail, lambda _: None)

    def test_acl_policy(self):
        from cam_permissions import private_acl
        sid='S-1-5-21-1-2-3-1000'
        acl=f'D:P(A;OICI;FA;;;{sid})(A;OICI;FA;;;SY)(A;OICI;FA;;;BA)'
        self.assertTrue(private_acl(acl,sid))
        for value in (acl+'(A;OICI;FR;;;BU)',acl+'(A;OICI;FA;;;WD)',acl.replace('OI',''),'D:NO_ACCESS_CONTROL'):
            self.assertFalse(private_acl(value,sid))

    def test_readonly(self):
        target = self.root / "file"
        target.write_bytes(b"fixture")
        target.chmod(0o400)
        self.assertEqual(self.repair(), 1)
        self.assertTrue(target.stat().st_mode & stat.S_IWUSR)
        self.assertEqual(target.read_bytes(), b"fixture")
        self.assertEqual(self.repair(), 0)

    @unittest.skipIf(os.name == "nt", "POSIX mode bits")
    def test_links_exclusions_and_modes(self):
        outside = self.root.parent / "private"
        outside.touch(mode=0o400)
        (self.root / "shortcut").symlink_to(outside)
        (self.root / "up").symlink_to(self.root.parent, target_is_directory=True)
        os.link(outside, self.root / "second")
        script = self.root / "start.sh"
        script.touch(mode=0o500)
        secret = self.root / "config.json"
        secret.touch(mode=0o600)
        protected = []
        for name in (".git", ".github", "__pycache__", "backup", "CAM-Verwaltung", "Receiver-Praxis", ".opm337", "Sicherung"):
            directory = self.root / name
            directory.mkdir()
            file = directory / "test"
            file.touch(mode=0o400)
            protected.append(file)
        self.assertEqual(self.repair(), 1)
        for file in protected + [outside]:
            self.assertEqual(stat.S_IMODE(file.stat().st_mode), 0o400)
        self.assertEqual(stat.S_IMODE(script.stat().st_mode), 0o700)
        self.assertEqual(stat.S_IMODE(secret.stat().st_mode), 0o600)
