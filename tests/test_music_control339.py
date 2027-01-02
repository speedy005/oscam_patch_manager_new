"""Isolated Qt controls, no user settings and no audio device required."""
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

try:
    from PyQt6.QtCore import QSettings, QUrl
    from PyQt6.QtWidgets import QApplication, QComboBox, QPushButton, QWidget
    from PyQt6.QtMultimedia import QMediaPlayer
except ImportError as exc:
    raise unittest.SkipTest(str(exc))

from music_player_mixin import MusicPlayerMixin
from music_player import MusicPlayerWindow


class Player:
    def __init__(self):
        self.url = QUrl()
        self.pos = self.plays = self.stops = 0
        self.running = False

    def source(self): return self.url
    def setSource(self,url): self.url = url
    def play(self):
        self.plays += 1
        self.running = True
    def stop(self):
        self.stops += 1
        self.pos = 0
        self.running = False
    def position(self): return self.pos
    def duration(self): return 30000
    def playbackState(self):
        return (QMediaPlayer.PlaybackState.PlayingState if self.running
                else QMediaPlayer.PlaybackState.StoppedState)


class Host(QWidget,MusicPlayerMixin):
    LANG='de'
    def _load_background_music_files(self): return self.tracks
    def _save_music_state(self, **kw): self.current_config['music'].update(kw)


class Control(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
        cls.app=QApplication.instance() or QApplication([])

    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        h=self.h=Host()
        self.addCleanup(h.deleteLater)
        self.s=h._music_settings=QSettings(str(Path(temp.name)/'isolated.ini'),QSettings.Format.IniFormat)
        for mod in ('music_player','music_player_mixin'):
            patcher=patch(mod+'.QSettings',return_value=self.s)
            patcher.start()
            self.addCleanup(patcher.stop)
        h.music_button=QPushButton(h)
        h.music_button.setCheckable(True)
        h.music_title_combo=QComboBox(h)
        h.tracks=[str(Path(temp.name)/n) for n in ('a.wav','b.wav')]
        h.current_config={'music':{'volume':0,'last_track':h.tracks[0]}}
        h._music_player_window=None
        self.p=h._background_music_player=Player()
        h._background_music_output=None
        h._refresh_background_music_titles()
        h.music_title_combo.setCurrentIndex(1)
        h.music_title_combo.currentIndexChanged.connect(h.on_background_music_selection_changed)
        h.music_button.toggled.connect(h.toggle_background_music)
        h.music_button.click()
        self.p.pos=4567

    def window(self):
        w=self.h._music_player_window=MusicPlayerWindow(self.h)
        w.refresh_tracks()
        return w

    def test_direct_off_and_late_end(self):
        self.h._background_music_restore_pending=True
        self.h.toggle_background_music(False)
        self.h._on_background_music_status(QMediaPlayer.MediaStatus.EndOfMedia)
        self.assertFalse(self.p.running)
        self.assertFalse(self.h.music_button.isChecked())
        self.assertFalse(self.s.value('music/playing',type=bool))
        self.assertFalse(self.h._background_music_restore_pending)
        self.assertTrue(self.p.url.isEmpty())

    def test_stop_precedes_settings_sync(self):
        seen=[]
        with patch.object(self.s,'sync',side_effect=lambda:seen.append(self.p.running)):
            self.h.music_button.click()
        self.assertEqual(seen,[False])
        self.assertEqual(self.s.value('music_player/resume_position',type=int),4567)

    def test_player_stop_and_selection(self):
        w=self.window()
        self.assertEqual(w.volume.value(),0)
        w.stop_btn.click()
        self.assertEqual(self.p.stops,1)
        self.assertEqual(self.s.value('music_player/resume_position',type=int),4567)
        w.next_btn.click()
        self.assertFalse(self.p.running)
        self.assertEqual(self.s.value('music/track'),self.h.tracks[1])
        w.play_btn.click()
        self.assertEqual(self.p.url.toLocalFile(),QUrl.fromLocalFile(self.h.tracks[1]).toLocalFile())
        w.prev_btn.click()
        self.assertEqual(self.p.plays,3)

    def test_current_title_over_stale_setting(self):
        w=self.window()
        self.h.music_title_combo.setCurrentIndex(2)
        self.assertEqual(w.track_combo.currentIndex(),2)
        w.refresh_tracks()
        self.assertEqual(w.track_combo.currentIndex(),2)
        self.assertEqual(self.p.plays,2)
        self.assertEqual(self.h.current_config['music']['last_track'],self.h.tracks[1])

    def test_reopen(self):
        w=self.window()
        w.show()
        w.close()
        self.assertTrue(self.p.running)
        w.show()
        self.assertTrue(w._timer.isActive())
        w.close()

    def test_empty_list(self):
        self.h.music_button.click()
        self.h.tracks=[]
        with patch('music_player_mixin.QMessageBox.information'):
            self.h.music_button.click()
        self.assertFalse(self.s.value('music/playing',type=bool))

    def test_native_qt_stop_silence(self):
        import wave
        from PyQt6.QtTest import QTest
        self.h.music_button.click()
        self.h._background_music_player=QMediaPlayer(self.h)
        self.h._background_music_output=Mock()
        with wave.open(self.h.tracks[0],'wb') as sound:
            sound.setparams((1,2,22050,0,'NONE',''))
            sound.writeframes(bytes(22050*2*4))
        self.h.music_button.click()
        player=self.h._background_music_player
        self.assertIsInstance(player,QMediaPlayer)
        for _ in range(60):
            QTest.qWait(20)
            if player.isPlaying():
                break
        self.assertTrue(player.isPlaying())
        self.h.music_button.click()
        self.assertFalse(player.isPlaying())
        self.assertTrue(player.source().isEmpty())
        self.h._background_music_output.setMuted.assert_called_with(True)
        QTest.qWait(100)
        self.assertFalse(player.isPlaying())
        saved=QSettings(self.s.fileName(),QSettings.Format.IniFormat)
        self.assertFalse(saved.value('music/playing',type=bool))
        self.assertEqual(saved.value('music/track'),self.h.tracks[0])

    def test_volume_and_step_while_off(self):
        w=self.window()
        w.volume.setValue(39)
        self.h.music_button.click()
        w.prev_btn.click()
        self.assertFalse(self.p.running)
        self.assertEqual(self.h.current_config['music'],{'volume':39,'last_track':self.h.tracks[1]})

    def test_random_resume_once(self):
        self.h.music_button.click()
        self.h.music_title_combo.setCurrentIndex(0)
        self.h._background_music_initial_track=self.h.tracks[0]
        self.h.music_button.click()
        self.assertEqual(self.h._last_background_track,self.h.tracks[0])
        self.h._on_background_music_status(QMediaPlayer.MediaStatus.EndOfMedia)
        self.assertEqual(self.h._last_background_track,self.h.tracks[1])
        self.assertEqual(self.s.value('music/track'),'__random__')

    def test_invalid_media(self):
        self.h._on_background_music_status(QMediaPlayer.MediaStatus.InvalidMedia)
        self.assertFalse(self.p.running)
        self.assertFalse(self.s.value('music/playing',type=bool))

    def test_autostart_explicit_only(self):
        from music_player_mixin import music_autostart
        self.s.remove("music/playing")
        self.assertFalse(music_autostart(self.s))
        for value in (False, 0, "0", "false", "OFF", "no", "", "invalid"):
            self.s.setValue("music/playing", value)
            self.assertFalse(music_autostart(self.s), repr(value))
        for value in (True, 1, "true", "1", "ON", "yes"):
            self.s.setValue("music/playing", value)
            self.assertTrue(music_autostart(self.s), repr(value))

    def test_stale_timer_and_shutdown(self):
        from music_player_mixin import music_autostart
        other = QSettings(self.s.fileName(), QSettings.Format.IniFormat)
        other.setValue("music/playing", False)
        other.sync()
        self.h._save_background_music_state()
        self.assertFalse(music_autostart(other))
        self.h._background_music_player = None
        self.h._shutdown_background_music()
        self.assertFalse(music_autostart(other))

    def test_restart_after_explicit_toggle(self):
        import subprocess
        import sys
        probe = ("import sys; from PyQt6.QtCore import QSettings; "
                 "from music_player_mixin import music_autostart; "
                 "print(int(music_autostart(QSettings(sys.argv[1],QSettings.Format.IniFormat))))")
        for state in (True, False, True, False):
            self.h.music_button.setChecked(state)
            child = subprocess.run([sys.executable, "-B", "-c", probe, self.s.fileName()],
                                   cwd=Path(__file__).resolve().parents[1], check=True,
                                   capture_output=True, text=True, timeout=15)
            self.assertEqual(child.stdout.strip(), str(int(state)))

    def test_stop_only_registered_process(self):
        import sys
        from PyQt6.QtCore import QProcess
        from ui_sound import SystemSoundManager
        owned, independent = QProcess(), QProcess()
        for child in (owned, independent):
            child.start(sys.executable, ["-I", "-B", "-c", "import sys; sys.stdin.read()"])
            self.addCleanup(child.waitForFinished, 3000)
            self.addCleanup(child.closeWriteChannel)
            self.assertTrue(child.waitForStarted(3000))
        owner = Mock(_generation=0, _processes={"start": owned}, _effects={}, _media={},
                     _native_voice=None, _stop_process=SystemSoundManager._stop_process)
        owner._stop_all = lambda: SystemSoundManager._stop_all(owner)
        SystemSoundManager.set_enabled(owner, False)
        self.assertFalse(owner._processes)
        self.assertEqual(owned.state(), QProcess.ProcessState.NotRunning)
        self.assertFalse(independent.waitForFinished(100))
        self.assertEqual(independent.state(), QProcess.ProcessState.Running)

    def test_persistent_mute_is_independent(self):
        import sound_routing as routing
        import patch_audio
        manager=Mock()
        with patch("PyQt6.QtCore.QSettings",return_value=self.s):
            self.assertTrue(routing.startup_audio_enabled({}))
            routing.mute_effects(manager,True)
            manager.set_enabled.assert_called_with(False)
            self.assertFalse(routing.startup_audio_enabled({}))
            self.assertFalse(patch_audio.standalone("success"))
            self.assertTrue(self.p.running)
            self.h.music_button.click()
            self.assertTrue(routing.effects_muted())
            routing.mute_effects(manager,False)
            self.assertTrue(routing.startup_audio_enabled({}))
            self.assertFalse(routing.startup_audio_enabled({"splash_volume":0}))
            self.assertFalse(self.p.running)
        self.assertEqual(len(set(routing.MUTE_LABELS.values())),8)

    def test_move_volume_and_last_second(self):
        from music_player_mixin import saved_track_path,music_volume
        self.window().volume.setValue(67)
        self.h.current_config={}
        self.assertEqual(music_volume(self.h),67)
        self.assertEqual(saved_track_path(r'C:\old\sounds\a.wav',self.h.tracks),self.h.tracks[0])
        self.assertEqual(saved_track_path('other.wav',self.h.tracks),'')
        self.assertEqual(saved_track_path('a.wav',['x/a.wav','y/a.wav']),'')
        self.h._background_music_restore_pending=True
        self.h._background_music_restore_position=29976
        self.h._background_music_restore_track=self.h.tracks[0]
        self.p.isSeekable=lambda:True
        self.p.setPosition=Mock()
        self.s.setValue('music_player/resume_position',29976)
        self.h._save_background_music_state()
        self.assertEqual(self.s.value('music_player/resume_position',type=int),29976)
        self.h._retry_background_music_restore()
        self.p.setPosition.assert_called_once_with(29976)

    def test_qt_resume_before_play(self):
        import wave
        from PyQt6.QtTest import QTest
        self.h.music_button.click()
        with wave.open(self.h.tracks[0],'wb') as sound:
            sound.setparams((1,2,22050,0,'NONE',''))
            sound.writeframes(bytes(22050*2*6))
        player=self.h._background_music_player=QMediaPlayer(self.h)
        self.h._background_music_output=Mock()
        self.h._restoring_background_music=True
        self.h._background_music_restore_pending=True
        self.h._background_music_restore_position=2345
        self.h._background_music_restore_track=self.h.tracks[0]
        self.h.music_button.click()
        for _ in range(100):
            QTest.qWait(20)
            if player.duration() and player.isSeekable():
                break
        self.assertFalse(player.isPlaying())
        self.h._retry_background_music_restore()
        self.assertEqual(player.position(),2345)
        self.assertTrue(player.isPlaying())
        self.h.music_button.click()
