"""Offline Git fixtures for the real source, patch and publication checks."""
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import emu_compatibility as compat
from oscam_source_integration import OSCAM_UPSTREAMS
from patch_names import NAMES, LEGACY


class Compatibility(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.source = self.root / "source"
        self.public = self.root / "public"
        for folder in (self.source, self.public):
            folder.mkdir()
            self.git("init", "--quiet", cwd=folder)
            self.git("symbolic-ref", "HEAD", "refs/heads/master", cwd=folder)
        self.base = self.commit_revision(12100)
        self.samples = {}
        for v in (802, 803):
            (self.source / "module-emulator-osemu.h").write_text(f"#define EMU_VERSION {v}\n", encoding="ascii", newline="\n")
            self.git("add", ".")
            tree = self.git("write-tree")
            diff = self.git("diff", "--cached", "--binary")
            url = OSCAM_UPSTREAMS[0] if v == 802 else OSCAM_UPSTREAMS[1].removesuffix(".git")
            raw = (f"patch version: 2.26.12-12100-{v} ({self.base[:8]})\npatch base commit: {self.base}\n"
                   f"patch target commit: {'a'*40}\npatch validated tree: {tree}\n"
                   f"patch streamboard url: {url}\n\n{diff}\n").encode()
            self.samples[v] = raw
            (self.public / (LEGACY if v == 802 else NAMES[v])).write_bytes(raw)
            (self.root / NAMES[v]).write_bytes(raw)
        self.git("add", ".", cwd=self.public)
        self.git("commit", "-qm", "approved", cwd=self.public)
        self.head = self.git("rev-parse", "HEAD", cwd=self.public)
        self.git("reset", "--hard", self.base)
        self.tip = self.commit_revision(12102)
        self.git("checkout", "-q", "--detach", self.base)
        remote = patch.object(compat, "PATCH_REMOTE", str(self.public))
        remote.start()
        self.addCleanup(remote.stop)

    def git(self, *args, cwd=None):
        return subprocess.check_output(
            ["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
             "-c", "core.autocrlf=false", "-c", "commit.gpgsign=false", *args],
            cwd=cwd or self.source, text=True).strip()

    def commit_revision(self, rev):
        (self.source / "globals.h").write_text(f'#define CS_VERSION "2.26.12-{rev}"\n', encoding="ascii", newline="\n")
        self.git("add", ".")
        self.git("commit", "-qm", str(rev))
        return self.git("rev-parse", "HEAD")

    def stage(self, v):
        self.git("reset", "--hard", self.base)
        raw = self.samples[v]
        subprocess.run(["git", "-c", "core.autocrlf=false", "apply", "--index", "-"],
                       cwd=self.source, input=raw, check=True)
        return compat.metadata(raw, NAMES[v]), raw

    def test_12102_with_published_12100(self):
        for v in (802, 803):
            with self.subTest(emu=v):
                info, data = self.stage(v)
                self.assertEqual(compat.verify(info, self.tip, self.git, data, "git"),
                                 ("12102", self.head))
                self.assertEqual(self.git("rev-parse", "HEAD"), self.base)

    def test_matching(self):
        with patch.object(compat, "published_commit", side_effect=AssertionError):
            for v in (802, 803):
                info, data = self.stage(v)
                self.assertEqual(compat.verify(info, self.base, self.git, data, "git"),
                                 ("12100", None))

    def test_same_revision_different_commit_requires_publication(self):
        info, data = self.stage(802)
        self.git("commit", "-qm", "other commit")
        other = self.git("rev-parse", "HEAD")
        self.git("reset", "--soft", self.base)
        self.assertEqual(compat.verify(info, other, self.git, data, "git"),
                         ("12100", self.head))

    def test_independent_status(self):
        path = self.root / NAMES[803]
        path.write_bytes(self.samples[803].replace(b"-12100-", b"-12102-"))
        lines = compat.local_status(self.root).splitlines()
        self.assertIn("r12100", lines[0])
        self.assertIn("r12102", lines[1])

    def test_unpublished_and_wrong_emu(self):
        info, raw = self.stage(802)
        with self.assertRaises(ValueError):
            compat.verify(info, self.tip, self.git, raw + b"\n", "git")
        with self.assertRaises(ValueError):
            compat.metadata(raw, NAMES[803])
        wrong = raw.replace(b"-802", b"-803")
        with self.assertRaises(ValueError):
            compat.verify(compat.metadata(wrong, NAMES[803]), self.base, self.git, wrong, "git")

    def test_conflicting_metadata(self):
        info, raw = self.stage(803)
        for data in (raw.replace(b"-12100-", b"-12102-"),
                     raw.replace(b"(" + self.base[:8].encode(), b"(" + b"0"*8),
                     raw.replace(info.tree.encode(), b"b"*40),
                     raw.replace(b"patch base", b"patch base commit: invalid\npatch base"),
                     raw.replace(b"github.com", b"invalid").replace(b"streamboard.tv", b"invalid")):
            with self.assertRaises(ValueError):
                compat.verify(compat.metadata(data, NAMES[803]), self.base, self.git, data, "git")

    def test_online_label(self):
        for v in (802, 803):
            url = "https://example.invalid/" + NAMES[v]
            version = f"2.26.12-12100-{v}"
            self.assertIn(f"r12100 · EMU {v}", compat.online_label(version, url))
            self.assertIn("≠", compat.online_label(version, url.replace(str(v), str(1605-v))))

    def test_build_offer_and_decline(self):
        self.offer(False)

    def test_confirmed_build_source(self):
        self.offer(True)

    def test_local_unpublished(self):
        self.offer(True, local="different")

    def test_local_decline(self):
        self.offer(False, local="different")

    def test_single_source_local(self):
        self.offer(True, local="single")

    def offer(self, accept, local=None, expected_tree=None):
        from contextlib import ExitStack
        from types import SimpleNamespace
        import patch_operations as op
        import paths
        from PyQt6.QtWidgets import QMessageBox
        import shutil

        dest, upload = self.root / "build", self.root / "upload"
        for folder in (dest, upload):
            folder.mkdir()
            (folder / "keep").write_text("unchanged")
            if accept and (not local or folder == dest):
                (folder / "keep").unlink()
                folder.rmdir()
        gui = SimpleNamespace(active_patch_name=NAMES[803], LANG="de")
        events = []

        def command(args, cwd, **kwargs):
            if args[0] == "clone":
                args = [*args[:-2], "--no-hardlinks", str(self.source), "."]
            return subprocess.run(["git", *args], cwd=cwd, text=True, capture_output=True,
                                  check=True, timeout=20)

        with ExitStack() as stack:
            for name, value in {
                "PATCHED_EMU_GIT_DIR": str(dest), "PATCH_EMU_GIT_DIR": str(upload),
                "get_selected_stream_repo_url": lambda: OSCAM_UPSTREAMS[0],
                "find_git_executable": lambda: shutil.which("git"),
                "git_command": command, "get_patch_header": lambda: "",
                "load_github_config": lambda: dict(user_name="Test", user_email="test@example.invalid"),
                "play_cross_platform_sound": lambda *a: None,
                "_patch_log": lambda gui, widget, text, *a, **k: events.append(text),
            }.items():
                stack.enter_context(patch.object(op, name, value))
            stack.enter_context(patch.object(paths, "APP_PATHS", SimpleNamespace(output_dir=self.root)))
            from oscam_source_integration import IntegrationError
            stack.enter_context(patch("oscam_source_integration.resolve_current_oscam_base",
                                      side_effect=IntegrationError("offline") if local == "single" else None,
                                      return_value=(self.tip, OSCAM_UPSTREAMS[0])))
            if local == "different":
                path = self.root / NAMES[803]
                path.write_bytes(path.read_bytes().replace(b"patch base commit:", b"patch date: 2026-12-31\npatch base commit:"))
            if local:
                stack.enter_context(patch.object(op, "_sync_validated_emu_upload_repo",
                                                 side_effect=AssertionError("unexpected upload sync")))
            question = stack.enter_context(patch.object(QMessageBox, "question",
                                           return_value=(QMessageBox.StandardButton.Yes if accept else QMessageBox.StandardButton.No)))
            self.assertEqual(op.patch_oscam_emu_git(gui), accept, events)
            self.assertEqual(question.call_count, 1, events)
            prompt = question.call_args.args[2]
            self.assertIn("nur lokal testen" if local else str(upload), prompt)
            if local:
                self.assertNotIn(str(upload), prompt)
            for label in ("Warnung", "r12102", "EMU 803", "r12100", self.base, str(dest)):
                self.assertIn(label, prompt)
            self.assertEqual(question.call_args.args[-1], QMessageBox.StandardButton.No)
        for folder in (dest, upload):
            if accept and (not local or folder == dest):
                self.assertEqual(self.git("rev-parse", "HEAD^", cwd=folder), self.base)
                self.assertEqual(self.git("rev-parse", "HEAD^{tree}", cwd=folder),
                                 expected_tree or compat.metadata(self.samples[803], NAMES[803]).tree)
            else:
                self.assertEqual((folder / "keep").read_text(), "unchanged")
        self.assertFalse(list(self.root.glob(".oscam_emu_patch_work-*")))

    def test_legacy_confirmed_build_source(self):
        self.git("reset", "--hard", self.base)
        (self.source / "module-emulator-osemu.h").write_text("#define EMU_VERSION 803\n", encoding="ascii", newline="\n")
        with (self.source / "globals.h").open("a", encoding="ascii", newline="\n") as out:
            out.write("// fixture\n")
        self.git("add", ".")
        tree = self.git("write-tree")
        diff = self.git("diff", "--cached", "--full-index")
        raw = (f"patch version: 2.26.12-12100-803 ({self.base[:8]})\n\n{diff}\n").encode()
        self.git("reset", "--hard", self.base)
        for folder in (self.public, self.root):
            (folder / NAMES[803]).write_bytes(raw)
        self.git("commit", "-qam", "legacy", cwd=self.public)
        self.offer(True, expected_tree=tree)

    def test_original_headers(self):
        for v, name in ((802, LEGACY), (803, NAMES[803])):
            raw = (f"patch version: 2.26.12-12100-{v} (90a6f65a)\r\n"
                   "\r\ndiff --git a/test b/test\nindex abcdef0..bcdef01 100644\n").encode()
            info = compat.metadata(raw, name)
            self.assertEqual((info.prefix, info.base, info.emu, info.revision),
                             ("90a6f65a", "", v, "12100"))
            with self.assertRaises(ValueError):
                compat.git_legacy(info, raw, lambda *args: "90a6f65a" + "0"*32 + "\n90a6f65a" + "1"*32)
            with self.assertRaises(ValueError):
                compat.git_legacy(info, raw, lambda *args: "")

    def test_legacy_git_history_and_blob_ids(self):
        for v in (802, 803):
            self.git("reset", "--hard", self.base)
            (self.source / "module-emulator-osemu.h").write_text(f"#define EMU_VERSION {v}\n", encoding="ascii", newline="\n")
            with (self.source / "globals.h").open("a", encoding="ascii", newline="\n") as out:
                out.write("// fixture\n")
            self.git("add", ".")
            diff = self.git("diff", "--cached", "--full-index")
            raw = (f"patch version: 2.26.12-12100-{v} ({self.base[:8]})\n\n{diff}\n").encode()
            self.git("reset", "--hard", self.base)
            info = compat.metadata(raw, NAMES[v])
            resolved = compat.git_legacy(info, raw, self.git)
            self.assertEqual(resolved.base, self.base)
            old = self.git("rev-parse", "HEAD:globals.h").encode()
            with self.assertRaises(ValueError):
                compat.git_legacy(info, raw.replace(old, b"f"*40), self.git)
            with self.assertRaises(ValueError):
                compat.git_legacy(compat.metadata(raw.replace(b"12100", b"12102"), NAMES[v]), raw, self.git)
            subprocess.run(["git", "-c", "core.autocrlf=false", "apply", "--index", "-"],
                           cwd=self.source, input=raw, check=True)
            result = compat.checked_result(resolved, raw, self.git)
            self.assertEqual(result.tree, self.git("write-tree"))
            self.assertEqual(compat.verify(result, self.tip, self.git, raw, "git", local_only=True),
                             ("12102", None))
            target = self.git("rev-parse", ":globals.h").encode()
            with self.assertRaises(ValueError):
                compat.checked_result(resolved, raw.replace(target, b"f"*40), self.git)


class WindowsCleanup(unittest.TestCase):
    def test_readonly_object_retry_and_guards(self):
        import os
        import stat
        from types import SimpleNamespace
        from patch_operations import _retry_readonly_git_object

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            identity = root.lstat()
            obj = root / ".git" / "objects" / "ab" / ("c" * 38)
            obj.parent.mkdir(parents=True)
            obj.write_bytes(b"fixture")
            error = PermissionError("access denied")
            error.winerror = 5
            original = Path.lstat
            attrs = SimpleNamespace(st_mode=stat.S_IFREG | stat.S_IREAD, st_nlink=1,
                                    st_file_attributes=stat.FILE_ATTRIBUTE_READONLY)

            def metadata(path):
                return attrs if path == obj else original(path)

            def retry(target=obj, exc=error):
                _retry_readonly_git_object(root, identity, os.unlink, target, exc)

            with patch.object(Path, "lstat", metadata):
                with self.assertRaises(PermissionError):
                    retry(root / "other")
                with self.assertRaises(PermissionError):
                    retry(exc=PermissionError("other"))
                attrs.st_nlink = 2
                with self.assertRaises(PermissionError):
                    retry()
                attrs.st_nlink = 1
                attrs.st_file_attributes |= stat.FILE_ATTRIBUTE_REPARSE_POINT
                with self.assertRaises(PermissionError):
                    retry()
                attrs.st_file_attributes = 0
                with self.assertRaises(PermissionError):
                    retry()
                self.assertEqual(obj.read_bytes(), b"fixture")
                attrs.st_file_attributes = stat.FILE_ATTRIBUTE_READONLY
                obj.chmod(stat.S_IREAD)
                retry()
                self.assertFalse(obj.exists())
