from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch
import wave

import patch_audio as audio
import sound_routing as routing


class PatchAudioTests(unittest.TestCase):
    def setUp(self):
        # Do not inherit the Windows user's persistent effect preference.
        try:
            from PyQt6.QtCore import QSettings
        except ImportError:
            pass
        else:
            folder = tempfile.TemporaryDirectory()
            self.addCleanup(folder.cleanup)
            prefs = QSettings(str(Path(folder.name)/"effects.ini"), QSettings.Format.IniFormat)
            prefs.setFallbacksEnabled(False)
            isolated = patch("PyQt6.QtCore.QSettings", return_value=prefs)
            isolated.start()
            self.addCleanup(isolated.stop)
        routing.set_active_sound_manager(None)
        audio.stop_standalone()
        self.addCleanup(audio.stop_standalone)
        self.addCleanup(routing.set_active_sound_manager, None)

    def test_originals_and_scaled_fallback(self):
        with tempfile.TemporaryDirectory() as folder:
            for name, filename in (("start", "boot.wav"), ("success", "success.wav"),
                                   ("error", "error.wav")):
                path = audio.original(name)
                self.assertEqual(path.name, filename)
                dest = Path(folder) / filename
                audio.scaled_copy(path, dest, 1)
                with wave.open(str(path)) as src, wave.open(str(dest)) as dst:
                    self.assertEqual(src.getparams(), dst.getparams())
                    self.assertEqual(src.readframes(src.getnframes()), dst.readframes(dst.getnframes()))

    def test_alternate_and_invalid_paths(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(audio, "SOUNDS", Path(folder)):
            self.assertIsNone(audio.original("../error.wav"))
            self.assertIsNone(audio.original("start"))
            (Path(folder) / "boot.wav").write_bytes(b"bad")
            with wave.open(str(Path(folder) / "glitch.wav"), "wb") as wav:
                wav.setparams((1, 2, 22050, 0, "NONE", ""))
                wav.writeframes(bytes(10))
            self.assertEqual(audio.original("start").name, "glitch.wav")

    def test_mute_never_bypassed(self):
        manager = Mock(enabled=True, volume=0.4, _closed=False)
        routing.set_active_sound_manager(manager)
        with patch.object(audio, "standalone") as fallback:
            manager.play.return_value = False
            self.assertFalse(routing.play_patch("start"))
            manager.play.assert_called_once_with("patch_start")
            for manager.enabled, manager.volume in ((False, 1), (True, 0)):
                self.assertFalse(routing.play_patch("success"))
                self.assertFalse(routing.preview_allowed())
            self.assertEqual(manager.play.call_count, 1)
            fallback.assert_not_called()
        routing.set_active_sound_manager(None)
        self.assertFalse(routing.play_patch("error"))

    def test_no_gui_and_explicit_mute(self):
        with patch.object(audio, "standalone", return_value=True) as fallback:
            self.assertTrue(routing.play_patch("start"))
            self.assertFalse(routing.play_patch("error", enabled=False))
            fallback.assert_called_once_with("start")

    def test_boot_settings(self):
        self.assertTrue(routing.startup_audio_enabled({}))
        for settings in ({"splash_sound_enabled": False}, {"splash_volume": 0},
                         {"splash_volume": "0"}, {"splash_volume": None}):
            self.assertFalse(routing.startup_audio_enabled(settings))

    def test_windows_without_qt(self):
        player = Mock(SND_ASYNC=1, SND_FILENAME=2, SND_NODEFAULT=4)
        with patch.dict("sys.modules", winsound=player), patch("sys.platform", "win32"):
            self.assertTrue(audio.standalone("start"))
            player.PlaySound.assert_called_once_with(str(audio.original("start")), 7)
            audio.stop_standalone(disabled=True)
            player.PlaySound.assert_called_with(None, 0)
            self.assertFalse(audio.standalone("success"))

    def test_linux_missing_players(self):
        with patch("sys.platform", "linux"), patch("shutil.which", return_value=None):
            self.assertFalse(audio.standalone("start"))

    def test_check_result_preserves_pending_start(self):
        import ast
        tree = ast.parse((Path(audio.__file__).parent / "ui_sound.py").read_text(encoding="utf-8"))
        methods = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)
                   and n.name == "check_sound"]
        ns = {}
        exec(compile(ast.Module(methods, []), "ui_sound.py", "exec"), ns)
        manager = Mock(_effects={n: Mock() for n in ("login", "start", "success", "error")},
                       _pending={"login": 1, "start": 2}, _processes={"start": Mock()},
                       _windows_fallback=False)
        process = manager._processes["start"]
        ns["check_sound"](manager, "success")
        self.assertEqual(manager._pending, {"login": 1, "start": 2})
        self.assertIs(manager._processes["start"], process)
        manager._effects["login"].stop.assert_not_called()
        manager._stop_process.assert_not_called()
        manager.play.assert_called_once_with("success")
