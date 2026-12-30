"""Single GUI-thread audio manager for the existing application effects."""
import math
import os
import platform
import shutil
import struct
import tempfile
import wave
import patch_audio
from PyQt6.QtCore import QEvent, QObject, QProcess, QThread, QTimer, QUrl, Qt, pyqtSignal
from PyQt6.QtWidgets import QAbstractButton, QDialog, QVBoxLayout, QLabel, QPushButton, QSlider, QCheckBox
from PyQt6.QtMultimedia import QSoundEffect, QMediaDevices
from sound_routing import (sound_text, SOUND_NAMES, effect_volume, legacy_sound_name, linux_players,
                           get_active_sound_manager, set_active_sound_manager)


class ButtonClickSoundFilter(QObject):
    def __init__(self, sound_manager, parent=None):
        super().__init__(parent)
        self.sound_manager = sound_manager

    def eventFilter(self, obj, event):
        if (isinstance(obj, QAbstractButton) and obj.isEnabled()
                and not obj.property("sound_test_button")
                and not obj.property("patch_choice_sound")
                and ((event.type() == QEvent.Type.MouseButtonPress
                      and event.button() == Qt.MouseButton.LeftButton)
                     or (event.type() == QEvent.Type.KeyPress
                         and event.key() == Qt.Key.Key_Space and not event.isAutoRepeat()))):
            self.sound_manager.play("click")
        return super().eventFilter(obj, event)


class _SoundHandle:
    """Compatibility for old callers using manager.success_sound.play()."""
    def __init__(self, manager, name):
        self.manager, self.name = manager, name

    def play(self):
        return self.manager.play(self.name)


class SystemSoundManager(QObject):
    _request = pyqtSignal(str, int)

    def __init__(self, parent=None, volume=0.25):
        super().__init__(parent)
        self.enabled = True
        self.volume = self._clamp_volume(volume)
        self._closed = False
        self._exit_pending = False
        self._temp_dir = tempfile.mkdtemp(prefix="oscam_sounds_")
        self._effects = {}
        self._pending = {}
        self._processes = {}
        self._reported = set()
        self._sequence = 0
        self._windows_fallback = False
        self._system = platform.system()
        self._linux_players = linux_players() if self._system == "Linux" else []
        if self._system == "Linux" and (ffplay := shutil.which("ffplay")):
            self._linux_players.append(ffplay)
        self._generation = 0
        self._devices = QMediaDevices(self)
        self._output = QMediaDevices.defaultAudioOutput()
        self._waiting = {}
        self._rebind = QTimer(self)
        self._rebind.setSingleShot(True)
        self._rebind.timeout.connect(self._sync_output)
        self._devices.audioOutputsChanged.connect(self._schedule_output)
        self._request.connect(self._deliver, Qt.ConnectionType.QueuedConnection)
        patterns = {
            "start": [(523.25, 95), (659.25, 95)],
            "success": [(659.25, 85), (783.99, 85), (1046.50, 130)],
            "revision": [(880.00, 65)],
            "exit": [(783.99, 100), (659.25, 100), (523.25, 150)],
            "click": [(1046.50, 80)],
            "info": [(740.00, 70)],
            "warning": [(660.00, 90), (520.00, 120)],
            "error": [(440.00, 130), (330.00, 180)],
            "login": [(523.25, 65), (783.99, 100)],
            "logout": [(783.99, 65), (523.25, 100)],
        }

        self._originals = {}
        for event in patch_audio.FILES:
            key = "patch_" + event
            patterns[key] = patterns[event]
            source = patch_audio.original(event)
            if source:
                self._originals[key] = source
        patterns["patch_notice"] = patterns["info"]
        self._patterns = patterns
        for name, pattern in patterns.items():
            path = self._path(name)
            if name in self._originals:
                path = str(self._originals[name])
            else:
                self._write_tone(path, pattern)
            effect = QSoundEffect(self)
            self._effects[name] = effect
            if not self._output.isNull():
                effect.setAudioDevice(self._output)
            effect.setVolume(effect_volume(self.volume, name))
            effect.statusChanged.connect(lambda n=name: self._effect_changed(n))
            effect.setSource(QUrl.fromLocalFile(path))
        for name in ("start", "success", "revision", "exit", "click"):
            setattr(self, name + "_sound", _SoundHandle(self, name))
        # Enumeration can finish after the splash or the previous process exits.
        self._schedule_output()
        # A Windows audio endpoint may settle after the initial enumeration
        # without sending another audioOutputsChanged notification.
        QTimer.singleShot(750, self._sync_output)
        QTimer.singleShot(2000, self._sync_output)
        self.revision_timer = QTimer(self)
        self.revision_timer.setInterval(1200)
        self.revision_timer.timeout.connect(self.play_revision)

    def _schedule_output(self):
        if not self._closed:
            self._rebind.start(100)

    def _sync_output(self):
        if self._closed:
            return
        output = QMediaDevices.defaultAudioOutput()
        self._output = output
        if output.isNull():
            return
        for effect in self._effects.values():
            if effect.audioDevice().id() != output.id():
                effect.setAudioDevice(output)
            if effect.status() in (QSoundEffect.Status.Error, QSoundEffect.Status.Null):
                source = effect.source()
                if not source.isEmpty():
                    effect.setSource(QUrl())
                    effect.setSource(source)
        waiting, self._waiting = self._waiting, {}
        for name in waiting:
            self._play_on_gui(name)

    def _retry_output(self, name, token):
        if self._closed or self._waiting.get(name) != token:
            return
        self._sync_output()
        if self._waiting.pop(name, None) == token:
            self._fallback(name)

    @staticmethod
    def _clamp_volume(volume):
        try:
            return max(0.0, min(1.0, float(volume)))
        except (TypeError, ValueError):
            return 0.25

    def _path(self, name):
        return os.path.join(self._temp_dir, name + ".wav")

    def _write_tone(self, path, pattern, gain=1.0):
        """Keep the supplied PCM sound patterns; scale fallback audio consistently."""
        rate = 22050
        frames = bytearray()
        for frequency, duration in pattern:
            count = max(1, int(rate * duration / 1000))
            if frequency is None:
                frames.extend(b"\x00\x00" * count)
                continue
            for i in range(count):
                envelope = max(0.0, min(1.0, i / int(rate * .008),
                                        (count - 1 - i) / int(rate * .012)))
                sample = int(6500 * gain * envelope * math.sin(2 * math.pi * frequency * i / rate))
                frames.extend(struct.pack("<h", sample))
            frames.extend(b"\x00\x00" * int(rate * .018))
        with wave.open(path, "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(rate)
            wav.writeframes(frames)

    def _report(self, name, backend):
        # Keep startup and completion sounds, but omit routine Qt success noise.
        if backend == "Qt Multimedia" and name in ("info", "login", "start", "success"):
            return
        key = (name, backend)
        if key not in self._reported:
            self._reported.add(key)
            callback = getattr(self, "console_status_callback", None)
            if backend == "Qt Multimedia" and name in ("revision", "click") and callable(callback):
                try:
                    if callback(name, backend):
                        return
                except (RuntimeError, ValueError):
                    pass
            print(f"[SOUND] {name}: {backend}")

    def play(self, name):
        name = str(name).lower()
        if not self.enabled or self._closed or self.volume == 0 or name not in self._effects:
            return False
        if QThread.currentThread() != self.thread():
            self._request.emit(name, self._generation)
            return True  # queued, not a claim that audio played
        return self._play_on_gui(name)

    def _deliver(self, name, generation):
        if generation == self._generation:
            self._play_on_gui(name)

    def _play_on_gui(self, name):
        if (not self.enabled or self._closed or self.volume == 0
                or name not in self._effects):
            return False
        if name.startswith("patch_"):
            self._stop_group(("patch_start", "patch_success", "patch_error", "patch_notice"), keep=name)
        effect = self._effects[name]
        if name in self._processes:
            return True  # coalesce repeated fallback effects
        try:
            output = QMediaDevices.defaultAudioOutput()
            if output.isNull():
                # Allow a short device transition. Never replay a stale click.
                self._pending.pop(name, None)
                self._output = output
                self._sequence += 1
                token = self._sequence
                self._waiting[name] = token
                QTimer.singleShot(100 if name == "click" else 350,
                                  lambda: self._retry_output(name, token))
                return True
            self._waiting.pop(name, None)
            if self._output.isNull() or self._output.id() != output.id():
                self._sync_output()
            status = effect.status()
            if status == QSoundEffect.Status.Ready:
                self._pending.pop(name, None)
                effect.stop()
                effect.play()
                if not effect.isPlaying():
                    self._schedule_output()
                    return self._fallback(name)
                self._report(name, "Qt Multimedia")
                return True
            if status == QSoundEffect.Status.Loading:
                self._sequence += 1
                token = self._sequence
                self._pending[name] = token
                QTimer.singleShot(400, lambda: self._loading_timeout(name, token))
                return True
        except RuntimeError:
            pass
        self._schedule_output()
        self._pending.pop(name, None)
        return self._fallback(name)

    def _loading_timeout(self, name, token):
        if self._pending.get(name) != token:
            return
        self._pending.pop(name, None)
        if not self._closed and self.enabled and self.volume:
            self._fallback(name)

    def _effect_changed(self, name):
        if name not in self._pending:
            return
        effect = self._effects[name]
        if effect.status() in (QSoundEffect.Status.Ready, QSoundEffect.Status.Error):
            self._pending.pop(name, None)
            self._play_on_gui(name)

    def _fallback(self, name):
        self._pending.pop(name, None)
        if not self.enabled or self._closed or not self.volume:
            return False
        # The WAV is from our own fixed sound list, never a caller-supplied path.
        if self._system == "Linux" and not self._linux_players:
            self._report(name, "no local audio backend available")
            return False
        gain = effect_volume(self.volume, name)
        path = os.path.join(self._temp_dir, f"{name}-{int(gain * 1000)}.wav")
        if not os.path.isfile(path):
            try:
                if name in self._originals:
                    patch_audio.scaled_copy(self._originals[name], path, gain)
                else:
                    self._write_tone(path, self._patterns[name], gain)
            except (OSError, EOFError, wave.Error):
                return False
        if self._system == "Windows":
            try:
                import winsound
                winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC
                                   | winsound.SND_NODEFAULT)
                self._windows_fallback = name
                self._report(name, "Windows WAV fallback")
                return True
            except (ImportError, RuntimeError, OSError):
                self._report(name, "Windows audio unavailable")
                return False
        if self._system == "Linux":
            return self._start_linux_player(name, path, 0)
        self._report(name, "no fallback available")
        return False

    def _start_linux_player(self, name, path, index):
        if (self._closed or not self.enabled or not self.volume
                or name in self._processes):
            return False
        if index >= len(self._linux_players):
            self._report(name, "local players failed")
            return False
        if len(self._processes) >= 3:
            return False  # bounded concurrency
        program = self._linux_players[index]
        proc = QProcess(self)
        self._processes[name] = proc
        proc.setProgram(program)
        args = ["-nodisp", "-autoexit", "-loglevel", "quiet"] if os.path.basename(program) == "ffplay" else []
        proc.setArguments([*args, path])
        proc.setStandardOutputFile(QProcess.nullDevice())
        proc.setStandardErrorFile(QProcess.nullDevice())

        def finish(ok, retry=True):
            if self._processes.get(name) is not proc:
                return
            self._processes.pop(name, None)
            proc.deleteLater()
            if ok:
                self._report(name, os.path.basename(program))
            elif retry:
                self._start_linux_player(name, path, index + 1)

        proc.finished.connect(lambda code, status: finish(
            code == 0 and status == QProcess.ExitStatus.NormalExit))
        proc.errorOccurred.connect(lambda error: finish(False)
                                   if error == QProcess.ProcessError.FailedToStart else None)
        def timeout():
            if self._processes.get(name) is proc:
                # A hung device must not cause a delayed replay.
                self._processes.pop(name, None)
                self._stop_process(proc)
                self._report(name, "local audio timeout")
        QTimer.singleShot(62000 if name in self._originals else 2000, timeout)
        proc.start()
        return True

    @staticmethod
    def _stop_process(proc):
        # The owner already dropped the process, so finished cannot start a retry.
        proc.kill()
        if proc.waitForFinished(100) or proc.state() == QProcess.ProcessState.NotRunning:
            proc.deleteLater()
        else:
            proc.finished.connect(proc.deleteLater)

    def _stop_group(self, names, keep=None):
        for name in names:
            if name == keep:
                continue
            self._pending.pop(name, None)
            self._waiting.pop(name, None)
            self._effects[name].stop()
            proc = self._processes.pop(name, None)
            if proc is not None:
                self._stop_process(proc)
            if self._windows_fallback == name:
                try:
                    import winsound
                    winsound.PlaySound(None, 0)
                except (ImportError, RuntimeError, OSError):
                    pass
                self._windows_fallback = False

    def check_sound(self, event):
        self._stop_group(("login", "start", "success", "error"))
        return self.play(event)

    def set_enabled(self, enabled):
        self.enabled = bool(enabled)
        if not self.enabled:
            self.stop_revision_blink_sound()
            self._stop_all()

    def set_volume(self, volume):
        self.volume = self._clamp_volume(volume)
        for name, effect in self._effects.items():
            effect.setVolume(effect_volume(self.volume, name))
        if self.volume == 0:
            self._stop_all()

    def _stop_all(self):
        self._generation += 1
        self._pending.clear()
        self._waiting.clear()
        for effect in self._effects.values():
            effect.stop()
        processes, self._processes = self._processes, {}
        for proc in processes.values():
            self._stop_process(proc)
        if self._windows_fallback:
            try:
                import winsound
                winsound.PlaySound(None, 0)
            except (ImportError, RuntimeError, OSError):
                pass
            self._windows_fallback = False

    def play_start(self): return self.play("start")
    def play_success(self): return self.play("success")
    def play_revision(self): return self.play("revision")
    def play_error(self): return self.play("error")
    def play_info(self): return self.play("info")
    def play_warning(self): return self.play("warning")
    def play_login(self): return self.play("login")
    def play_logout(self): return self.play("logout")
    def play_legacy_name(self, filename): return self.play(legacy_sound_name(filename))
    def start_revision_blink_sound(self): self.revision_timer.stop()
    def stop_revision_blink_sound(self): self.revision_timer.stop()

    def finish_with_exit(self, callback):
        """Keep Qt alive for the exit cue, including a bounded device retry."""
        if self._exit_pending:
            return
        if not self.play("exit"):
            callback()
            return
        self._exit_pending = True
        elapsed = 0

        def finish():
            nonlocal elapsed
            elapsed += 40
            effect = self._effects.get("exit")
            active = ("exit" in self._waiting or "exit" in self._pending
                      or "exit" in self._processes or self._windows_fallback == "exit"
                      or (effect is not None and effect.isPlaying()))
            if not self._closed and self.enabled and self.volume and elapsed < 1250 and (active or elapsed < 400):
                QTimer.singleShot(40, finish)
                return
            self._exit_pending = False
            callback()

        QTimer.singleShot(40, finish)

    def shutdown(self):
        if self._closed:
            return
        self._closed = True
        self._rebind.stop()
        self.revision_timer.stop()
        self._stop_all()
        for effect in self._effects.values():
            effect.setSource(QUrl())
        if get_active_sound_manager() is self:
            set_active_sound_manager(None)
        shutil.rmtree(self._temp_dir, ignore_errors=True)


def show_sound_test(owner):
    """Manual audio verification. Testing a tone does not run any task."""
    manager = owner.sound_manager
    title, prompt, active, level, done, *labels = sound_text(owner.LANG)
    from gui_screen_fit import ScreenDialog
    dialog = ScreenDialog(owner)
    dialog.setWindowTitle(title)
    layout = dialog.make_content()
    label = QLabel(prompt)
    label.setWordWrap(True)
    layout.addWidget(label)
    enabled = QCheckBox(active)
    enabled.setProperty("sound_test_button", True)
    enabled.setChecked(manager.enabled)
    enabled.toggled.connect(manager.set_enabled)
    layout.addWidget(enabled)
    layout.addWidget(QLabel(level))
    volume = QSlider(Qt.Orientation.Horizontal)
    volume.setRange(0, 100)
    volume.setValue(round(manager.volume * 100))
    volume.valueChanged.connect(lambda value: manager.set_volume(value / 100))
    layout.addWidget(volume)
    for name, caption in zip(SOUND_NAMES, labels):
        button = QPushButton(caption)
        button.setProperty("sound_test_button", True)
        button.clicked.connect(lambda checked=False, n=name: manager.play(n))
        layout.addWidget(button)
    close = QPushButton(done)
    close.setProperty("sound_test_button", True)
    close.clicked.connect(dialog.accept)
    layout.addWidget(close)
    dialog.resize(dialog.body.sizeHint())
    dialog.exec()
