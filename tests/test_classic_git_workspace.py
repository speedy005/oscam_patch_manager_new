"""Classic patch worker with local fixture remotes and no Qt event loop."""
from pathlib import Path
import importlib.util
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import paths

GIT = shutil.which("git")


@unittest.skipUnless(GIT, "Git required")
class ClassicWorkspaceTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory(prefix="classic git ")
        self.addCleanup(work.cleanup)
        self.root = Path(work.name).resolve()
        self.source = self.root / "source"
        self.target = self.root / "target"
        self.local = self.root / "managed checkout"
        self.source.mkdir()
        self.git(self.source, "init", "-q", "--template=", "-b", "master")
        (self.source / "globals.h").write_text('#define CS_VERSION "1.2.3-12345"\n')
        (self.source / "module-webif.c").write_text("before\n")
        self.git(self.source, "add", ".")
        self.git(self.source, "commit", "-qm", "base")
        self.base = self.git(self.source, "rev-parse", "HEAD")
        self.git(self.root, "clone", "-q", str(self.source), str(self.target))
        (self.target / "module-webif.c").write_text("after\n")
        self.git(self.target, "commit", "-qam", "target")
        self.tip = self.git(self.target, "rev-parse", "HEAD")
        self.logs = []
        self.gui = SimpleNamespace(
            LANG="en", git_target=(str(self.target), "master"),
            selected_streamboard_commit=None, selected_streamboard_commit_repo_url=str(self.source),
            selected_emu_commit=None, selected_emu_commit_repo_url=str(self.target),
            selected_emu_commit_branch="master", selected_emu_branch_tip=self.tip,
            append_info=lambda widget, text, level: self.logs.append(text))
        labels = {key: key for key in ("git_patch_ok", "git_patch_workspace", "git_patch_dirty",
                                      "git_patch_empty", "git_patch_conflict")}
        mocks = {"git_manager": SimpleNamespace(find_git_executable=lambda: GIT),
                 "translations": SimpleNamespace(TEXTS={"en": labels}),
                 "patch_format": SimpleNamespace(machine_header=lambda version, *args: f"patch version: {version}\n")}
        spec = importlib.util.spec_from_file_location("classic_fixture", Path(__file__).resolve().parents[1] / "git_patch.py")
        self.worker = importlib.util.module_from_spec(spec)
        self.modules = mocks
        with patch.dict(sys.modules, mocks):
            spec.loader.exec_module(self.worker)
        self.worker.STREAMREPO = str(self.local)
        self.worker.get_selected_stream_repo_url = lambda: str(self.source)
        self.data = self.root / "user data"
        self.data.mkdir()
        self.worker.APP_PATHS = SimpleNamespace(install_dir=self.root,
                                                patch_file=self.data / "oscam-emu.patch")

    def git(self, cwd, *args):
        return subprocess.check_output([GIT, "-c", "user.name=Test", "-c",
            "user.email=test@example.invalid", *args], cwd=cwd, text=True).strip()

    def create(self):
        with patch.dict(sys.modules, self.modules), patch.object(paths, "STREAM_REPO_CHOICES", {"test": str(self.source)}):
            return self.worker.create_git_patch(self.gui)


    def test_same_revisions_different_scopes_and_real_headers(self):
        import ast
        from workflow_comparison import application_header, compare, format_export
        # The production serializer is in a Qt module. Load only its pure function.
        tree = ast.parse((Path(__file__).resolve().parents[1] / "patch_format.py").read_bytes())
        serializer = next(n for n in tree.body if getattr(n, "name", "") == "machine_header")
        namespace = {}
        exec(compile(ast.Module(body=[serializer], type_ignores=[]), "<serializer>", "exec"), namespace)
        self.modules["patch_format"].machine_header = namespace["machine_header"]
        for folder in (".github", ".gitlab", "emu"):
            (self.target / folder).mkdir()
            (self.target / folder / "test.txt").write_bytes(b"fixture\n")
        (self.target / "module-emulator-osemu.h").write_bytes(b"#define EMU_VERSION 803\n")
        self.git(self.target, "add", ".")
        self.git(self.target, "commit", "-qm", "test scope")
        target = self.git(self.target, "rev-parse", "HEAD")
        self.gui.patch_modifier = ""
        self.assertTrue(self.create(), self.logs)
        classic = Path(self.gui.git_patch_path).read_bytes()
        body, tree_id = compare(GIT, self.target, self.base, target, self.root)
        header = application_header(GIT, self.target, self.base, target, "unknown", namespace["machine_header"])
        workflow = format_export(header, self.base, target, tree_id, body)
        for data in (classic, workflow):
            self.assertIn(b"patch modified by unknown (", data)
            self.assertIn(("patch base commit: "+self.base).encode(), data)
            self.assertIn(("patch target commit: "+target).encode(), data)
            self.assertIn(b"diff --git a/module-webif.c", data)
        self.assertIn(b"patch version: 1.2.3-12345-802", classic)
        self.assertIn(b"patch version: 1.2.3-12345-803", workflow)
        self.assertIn(b"patch validated tree:", workflow)
        self.assertNotIn(b"patch validated tree:", classic)
        for folder in (b".github", b".gitlab", b"emu"):
            self.assertIn(b"a/"+folder+b"/test.txt", classic)
            self.assertNotIn(b"a/"+folder+b"/test.txt", workflow)
        self.gui.patch_modifier = "Fixture"
        self.assertTrue(self.create(), self.logs)
        self.assertIn(b"patch modified by Fixture (", Path(self.gui.git_patch_path).read_bytes())

    def test_missing_and_empty_preserve_workspace(self):
        self.assertTrue(self.create(), self.logs)
        self.assertFalse(self.local.exists())
        self.local.mkdir()
        self.assertTrue(self.create(), self.logs)
        self.assertEqual(list(self.local.iterdir()), [])
        payload = Path(self.gui.git_patch_path).read_bytes()
        self.assertIn(self.base.encode(), payload)
        self.assertIn(self.tip.encode(), payload)

    def test_detached_checkout_pinned_revisions_and_dirty_guard(self):
        self.git(self.root, "clone", "-q", str(self.source), str(self.local))
        self.git(self.local, "checkout", "-q", "--detach", self.base)
        self.gui.selected_streamboard_commit = self.base
        self.gui.selected_emu_commit = self.tip
        self.assertTrue(self.create(), self.logs)
        (self.local / "mine.txt").write_text("keep")
        self.assertFalse(self.create())
        self.assertIn("git_patch_dirty", self.logs[-1])
        self.assertEqual((self.local / "mine.txt").read_text(), "keep")

    def test_invalid_nonempty_directory_is_preserved(self):
        self.local.mkdir()
        (self.local / "mine.txt").write_text("keep")
        self.assertFalse(self.create())
        self.assertIn(str(self.local), self.logs[-1])
        self.assertEqual((self.local / "mine.txt").read_text(), "keep")

    def test_wrong_repository_and_unrelated_revision_rejected(self):
        self.gui.selected_streamboard_commit = self.base
        self.gui.selected_streamboard_commit_repo_url = str(self.target)
        self.assertFalse(self.create())
        self.gui.selected_streamboard_commit_repo_url = str(self.source)
        self.gui.selected_streamboard_commit = self.tip
        self.assertFalse(self.create())
        self.assertFalse(list(self.root.glob("*.patch")))

    def test_both_methods_share_output_and_backup_exact_bytes(self):
        from workflow_comparison import publish_active
        previous = b"patch version: 1.2.3-12345-802\nexisting patch\x00\xff"
        target, _ = publish_active(self.worker.APP_PATHS, previous, emu=802)
        self.assertTrue(self.create(), self.logs)
        self.assertEqual(Path(self.gui.git_patch_path), target)
        self.assertEqual(target, self.data / "oscam-emu-802.patch")
        self.assertFalse(list(self.root.glob("oscam-r*.patch")))
        backups = list(self.data.glob("oscam-emu-802.patch.*.bak"))
        self.assertEqual([p.read_bytes() for p in backups], [previous])
        classic = target.read_bytes()
        self.assertIn(b"patch base commit: " + self.base.encode(), classic)
        self.assertIn(b"patch target commit: " + self.tip.encode(), classic)
        self.assertTrue(self.create(), self.logs)
        self.assertEqual(list(self.data.glob("*.bak")), backups)
        same_path, backup = publish_active(self.worker.APP_PATHS, b"patch version: 1.2.3-12345-802\nnext export", emu=802)
        self.assertEqual(same_path, target)
        self.assertEqual(backup.read_bytes(), classic)

    def test_classic_backup_failure_does_not_replace_patch(self):
        target = self.data / "oscam-emu-802.patch"
        target.write_bytes(b"keep")
        with patch("platform_services.atomic_write_bytes", side_effect=OSError("backup failed")):
            self.assertFalse(self.create())
        self.assertEqual(target.read_bytes(), b"keep")
        self.assertIn("backup failed", self.logs[-1])
