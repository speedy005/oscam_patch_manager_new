"""Portable storage and Qt-free process handoff regression tests."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import first_start
import paths
from platform_services import AppPaths


class PortablePaths(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.program = self.root / "Program Files" / "Manager"
        self.program.mkdir(parents=True)
        self.profile = AppPaths.discover(self.program, home=self.root, environ={})

    def test_native_paths_from_another_directory(self):
        previous = Path.cwd()
        self.addCleanup(os.chdir, previous)
        os.chdir(self.root)
        explicit = self.root / "custom checkout"
        cfg = dict(work_dir="relative", s3_patch_path=str(explicit),
                   ncam_patch_path="", s4_custom_path="builds/s4")
        with patch.object(paths, "APP_PATHS", self.profile):
            self.assertEqual(paths.workspace_path("relative"), self.program / "relative")
        effective = paths.configured_paths(cfg, self.profile)
        self.assertEqual(cfg["work_dir"], "relative")
        self.assertEqual(Path(effective["work_dir"]), self.program / "relative")
        self.assertEqual(Path(effective["s3_patch_path"]), explicit)
        self.assertEqual(Path(effective["s4_custom_path"]), self.program / "builds/s4")
        self.assertEqual(Path(effective["ncam_patch_path"]), self.profile.backup_dir)
        self.assertFalse((self.root / "relative").exists())

    def test_profile_defaults_and_relocation_keep_existing_data(self):
        for system, env in (("Windows", {"LOCALAPPDATA": str(self.root / "Local")}),
                            ("Linux", {}), ("Linux", {"WSL_DISTRO_NAME": "test"})):
            with self.subTest(system=system, env=env):
                p = AppPaths.discover(self.program, home=self.root, system=system, environ=env)
                old = p.data_dir / "workspaces"
                old.mkdir(parents=True, exist_ok=True)
                (old / "edit").write_bytes(b"local")
                p.ensure_user_dirs()
                for work in ("", str(old), str(self.root / "gone/portable/workspaces")):
                    self.assertEqual(paths.configured_paths(dict(work_dir=work), p)["work_dir"],
                                     str(p.workspace_dir))
                self.assertEqual((old / "edit").read_bytes(), b"local")
                self.assertEqual(p.patch_file, self.program / "portable/output/oscam-emu.patch")
                self.assertEqual(p.patch_zip.parent, p.output_dir)
                self.assertEqual(p.backup_dir, self.program / "portable/backups")
                self.assertFalse(p.github_config_file.is_relative_to(self.program))
                self.assertFalse(p.config_file.is_relative_to(self.program))
                self.assertTrue(all(dst.is_relative_to(self.root) and not dst.is_relative_to(self.program)
                                    for _, dst in p.legacy_file_targets()))

    def test_link_does_not_redirect_portable_writes(self):
        other = self.root / "other"
        other.mkdir()
        try:
            (self.program / "portable").symlink_to(other, target_is_directory=True)
        except OSError as exc:
            self.skipTest(str(exc))
        with self.assertRaises(PermissionError):
            self.profile.ensure_user_dirs()
        self.assertEqual(list(other.iterdir()), [])


class RestartTests(unittest.TestCase):
    def test_update_restart_arguments(self):
        for frozen in (True, False):
            with patch.object(sys, "frozen", frozen, create=True), patch.object(
                    sys, "argv", ["starter.py", "--perform-update", "two words", "--perform-update"]):
                expected = [sys.executable]
                if not frozen:
                    expected.append(str(first_start.ROOT / "starter.py"))
                expected.append("two words")
                self.assertEqual(first_start.restart_command(perform_update=True),
                                 expected + ["--perform-update"])
                with patch.object(subprocess, "Popen", side_effect=OSError) as launch:
                    with self.assertRaises(OSError):
                        first_start.restart_gui()
                    self.assertEqual(launch.call_count, 1)
                    self.assertEqual(launch.call_args.args[0], expected)
                    self.assertEqual(launch.call_args.kwargs["env"]["OSCAM_UPDATE_PARENT_PID"],
                                     str(os.getpid()))


    def test_restart_keeps_launcher_and_initial_qt_environment(self):
        for name in ("main.py", "starter.py", "startup.py"):
            with patch.object(sys, "argv", [name, "--perform-update", "arg"]), \
                    patch.dict(os.environ, {"QT_SCALE_FACTOR": "9", "QT_TRANSIENT": "1"}), \
                    patch.object(first_start, "_QT_ENV", {"QT_SCALE_FACTOR": "1.25"}), \
                    patch.object(subprocess, "Popen") as start:
                first_start.restart_gui()
                args, options = start.call_args
                self.assertEqual(args[0], [sys.executable, str(first_start.ROOT / name), "arg"])
                self.assertEqual(options["cwd"], first_start.ROOT)
                self.assertEqual(options["env"]["QT_SCALE_FACTOR"], "1.25")
                self.assertNotIn("QT_TRANSIENT", options["env"])

    def test_child_waits_for_parent_shutdown_before_loading_settings(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td).resolve()
            program = root / "portable program"
            program.mkdir()
            (program / "main.py").write_text("""
import sys, os, json
from pathlib import Path
import first_start
Path('waiting').touch()
first_start.wait_for_update_parent()
assert first_start._RESTART_PID not in os.environ
Path('result').write_text(json.dumps([str(Path.cwd()),Path('saved').read_text()]))
""")
            parent = """
import first_start,time,sys,atexit
from pathlib import Path
first_start.ROOT = Path(sys.argv[1])
sys.argv = ['main.py']
child = first_start.restart_gui()
for _ in range(500):
    if (first_start.ROOT/'waiting').exists():
        break
    time.sleep(.01)
else:
    raise RuntimeError(child.poll())
time.sleep(.12)
assert not (first_start.ROOT/'result').exists()
atexit.register((first_start.ROOT/'saved').write_text, '90')
"""
            env = dict(os.environ, PYTHONPATH=str(first_start.ROOT), PYTHONDONTWRITEBYTECODE="1")
            subprocess.run([sys.executable, "-B", "-c", parent, str(program)],
                           cwd=root, env=env, timeout=15, check=True, capture_output=True)
            import time
            for _ in range(500):
                if (program / "result").is_file() and (program / "result").stat().st_size:
                    break
                time.sleep(.01)
            self.assertEqual(json.loads((program / "result").read_text()), [str(program), "90"])

    def test_presentation_is_initialized_once_before_workers(self):
        src = (first_start.ROOT / "gui.py").read_text(encoding="utf-8-sig")
        init = src.split("class PatchManagerGUI(", 1)[1].split("    def _start_initial_status_checks", 1)[0]
        self.assertEqual(init.count("self.update_ui_texts()"), 1)
        self.assertLess(init.index("self.update_ui_texts()"), init.index("self.interface_scale.refresh()"))
        self.assertLess(init.index("self.interface_scale.refresh()"),
                        init.index("QTimer.singleShot(0, self._start_initial_status_checks)"))
        for launcher in ("starter.py", "startup.py"):
            code = (first_start.ROOT / launcher).read_text(encoding="utf-8-sig")
            self.assertNotIn("main_window.update_ui_texts", code)
            self.assertIn("main_window.show_saved_window()", code)
            self.assertNotIn("main_window.showFullScreen()", code)

    def test_legacy_qt_parent_wait_excludes_interpreter_wrapper(self):
        from types import SimpleNamespace
        from unittest.mock import Mock
        parent = Mock()
        parent.cwd.return_value = str(first_start.ROOT)
        parent.cmdline.return_value = [sys.executable, "main.py"]
        psutil = Mock()
        psutil.Process.return_value.parent.return_value = parent
        with patch.dict(sys.modules, {"psutil": psutil}), \
                patch.dict(os.environ, {"QT_QPA_PLATFORM_PLUGIN_PATH": "plugins"}):
            parent.memory_maps.return_value = []
            first_start.wait_for_update_parent()
            parent.wait.assert_not_called()
            parent.memory_maps.return_value = [SimpleNamespace(path="Qt6Widgets.dll")]
            first_start.wait_for_update_parent()
            parent.wait.assert_called_once()
