"""Offline Git fixtures: no external repositories or remote credentials."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from workflow_comparison import compare, format_export, application_header, publish_named, publish_active, _environment, _run, _oid

GIT = shutil.which("git")

@unittest.skipUnless(GIT, "Git is required")
class ComparisonTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.src = self.root / "source"
        self.src.mkdir()
        self.git("init", "--quiet", "--template=")
        self.git("config", "user.name", "Fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        self.git("config", "core.autocrlf", "false")
        self.write("text.txt", b"before\n")
        self.write("globals.h", b'#define CS_VERSION "1.2.3-456"\n')
        self.write("module-emulator-osemu.h", b"#define EMU_VERSION 123\n")
        self.write("asset.bin", b"\0old\xff")
        self.write("old.txt", b"rename example\n")
        self.write(".github/workflows/test.yml", b"previous\n")
        self.write(".gitlab/test", b"previous")
        self.write("emu/file", b"previous")
        self.base = self.commit("base")

    def git(self, *args):
        return _run(GIT, self.src, *args)

    def write(self, name, data):
        path = self.src / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

    def commit(self, msg):
        self.git("add", "-A")
        # No hooks or signing from the developer environment.
        self.git("commit", "--quiet", "--no-gpg-sign", "-m", msg)
        return _oid(self.git("rev-parse","HEAD"))

    def compare(self, target):
        repo = self.root / "comparison"
        repo.mkdir()
        _run(GIT,repo,"init","--quiet","--template=")
        for ref,oid in (("base", self.base),("target",target)):
            _run(GIT,repo,"fetch","--quiet","--no-tags","--depth=1",
                 str(self.src),oid+":refs/heads/"+ref,local_fetch=True)
        return compare(GIT,repo,self.base,target,self.root)

    def test_scoped_binary_rename_and_exclusions(self):
        self.write("text.txt", b"after\n")
        self.write("asset.bin", b"\0new\xff")
        (self.src/"old.txt").rename(self.src/"renamed.txt")
        self.write(".github/workflows/test.yml", b"updated\n")
        self.write(".gitlab/test", b"updated")
        self.write("emu/file", b"updated")
        self.write("emu-like.txt", b"included")
        target = self.commit("changed")
        body, tree = self.compare(target)
        self.assertIn(b"GIT binary patch", body)
        self.assertIn(b"rename from old.txt", body)
        self.assertIn(b"emu-like.txt", body)
        self.assertNotIn(b".github", body)
        self.assertNotIn(b".gitlab", body)
        self.assertNotIn(b"emu/file", body)
        self.assertRegex(tree, r"^[0-9a-f]{40}$")
        expected = self.git("diff", "--binary", "--full-index", self.base,
                            target, "--", ".", ":!.github", ":!.gitlab", ":!emu")
        self.assertEqual(body, expected)

    def test_excluded_only_returns_none(self):
        self.write(".github/workflows/test.yml", b"updated\n")
        self.assertIsNone(self.compare(self.commit("excluded")))

    def test_identical_returns_none(self):
        self.assertIsNone(self.compare(self.base))

    def test_reads_pinned_metadata_and_uses_serializer(self):
        from datetime import datetime
        self.write("globals.h", b'#define CS_VERSION "1.2.3-999"\n')
        self.write("module-emulator-osemu.h", b"#define EMU_VERSION 125\n")
        target = self.commit("version change")
        from unittest.mock import Mock
        serializer = Mock(return_value="serialized\n")
        result = application_header(GIT,self.src,self.base,target,"Fixture",
                                    serializer,now=datetime(2026,1,3))
        args = serializer.call_args.args
        self.assertEqual(args[0], "1.2.3-456-125")
        self.assertEqual(args[1], self.base[:8])
        self.assertEqual(args[3:], ("Fixture","03/01/2026"))
        self.assertEqual(result,"serialized\npatch base commit: "+self.base+"\n")

    def test_ambiguous_metadata_rejected(self):
        self.write("module-emulator-osemu.h", b"#define EMU_VERSION 125\n#define EMU_VERSION 126\n")
        target = self.commit("ambiguous")
        from unittest.mock import Mock
        serializer = Mock()
        with self.assertRaises(ValueError):
            application_header(GIT,self.src,self.base,target,"Fixture",serializer)
        serializer.assert_not_called()

    def test_invalid_ref_rejected(self):
        with self.assertRaises(ValueError):
            compare(GIT,self.src,"HEAD",self.base,self.root)

class HeaderTests(unittest.TestCase):
    def setUp(self):
        self.base="a"*40
        self.target="b"*40
        self.tree="c"*40
        self.header=("patch version: 1.2.3-456-123 (aaaaaaaa)\n"
                     "patch date: 2026-01-02\n"
                     "patch modified by Fixture (03/01/2026)\n"
                     "patch base commit: "+self.base+"\n")

    def test_original_header_and_body(self):
        body=b"diff --git a/a b/a\n"
        result=format_export(self.header,self.base,self.target,self.tree,body)
        self.assertTrue(result.startswith(self.header.encode()))
        self.assertTrue(result.endswith(b"\n\n"+body))
        self.assertIn(("patch validated tree: "+self.tree).encode(),result)
        self.assertNotIn(b"patch integration",result)

    def test_bad_header_rejected(self):
        for header in (self.header.replace(self.base,"d"*40),
                       self.header.replace("Fixture","Fixture\nextra"),
                       self.header.replace("aaaaaaaa","dddddddd")):
            with self.subTest(header=header), self.assertRaises(ValueError):
                format_export(header,self.base,self.target,self.tree,b"diff --git ")

    def test_git_environment_no_credential_or_config_overrides(self):
        from unittest.mock import patch
        with patch.dict(os.environ, {"GIT_CONFIG_COUNT":"1","GIT_DIR":"bad",
                                     "GIT_ASKPASS":"bad","GIT_SSH_COMMAND":"bad"}):
            env=_environment()
        for key in ("GIT_CONFIG_COUNT","GIT_DIR","GIT_ASKPASS","GIT_SSH_COMMAND"):
            self.assertNotIn(key,env)
        self.assertEqual(env["GIT_TERMINAL_PROMPT"],"0")

class NamedOutputTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def test_shared_portable_output_preserves_legacy_file(self):
        from platform_services import AppPaths
        install = self.root / "program"
        install.mkdir()
        (install / "oscam-emu.patch").write_bytes(b"old program file")
        paths = AppPaths.discover(install, system="Windows",
                                 environ={"LOCALAPPDATA": str(self.root / "local"),
                                          "APPDATA": str(self.root / "roaming")},
                                 home=self.root)
        paths.patch_file.parent.mkdir(parents=True)
        path, backup = publish_active(paths, b"verified fixture")
        self.assertEqual(path, paths.patch_file.resolve())
        self.assertEqual(paths.patch_file.read_bytes(), b"verified fixture")
        self.assertEqual((install / "oscam-emu.patch").read_bytes(), b"old program file")
        self.assertIsNone(backup)
        _, backup = publish_active(paths, b"second fixture")
        self.assertEqual(backup.read_bytes(), b"verified fixture")
        self.assertEqual(paths.patch_file.read_bytes(), b"second fixture")

    def test_fixed_name_and_exact_bytes(self):
        payload = b"fixture\n"
        path, backup = publish_named(self.root, payload)
        self.assertEqual(path.name, "oscam-emu.patch")
        self.assertEqual(path.read_bytes(), payload)
        self.assertIsNone(backup)

    def test_previous_file_preserved(self):
        path, _ = publish_named(self.root, b"old")
        updated, backup = publish_named(self.root, b"new")
        self.assertEqual(path, updated)
        self.assertEqual(updated.read_bytes(), b"new")
        self.assertEqual(backup.read_bytes(), b"old")
        self.assertTrue(backup.name.endswith(".bak"))

    def test_unchanged_does_not_create_backup(self):
        path, _ = publish_named(self.root, b"same")
        again, backup = publish_named(self.root, b"same")
        self.assertEqual(path, again)
        self.assertIsNone(backup)
        self.assertEqual(list(self.root.glob("*.bak")), [])

    def test_directory_is_not_replaced(self):
        path = self.root / "oscam-emu.patch"
        path.mkdir()
        with self.assertRaises(OSError):
            publish_named(self.root, b"new")
        self.assertTrue(path.is_dir())

    def test_failed_backup_retains_original(self):
        from unittest.mock import patch
        path, _ = publish_named(self.root, b"old")
        with patch("platform_services.atomic_write_bytes", side_effect=OSError("test")):
            with self.assertRaises(OSError):
                publish_named(self.root, b"new")
        self.assertEqual(path.read_bytes(), b"old")

if __name__ == "__main__":
    unittest.main()
