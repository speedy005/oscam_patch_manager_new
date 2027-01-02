"""Single GUI-thread audio manager for the existing application effects."""
import math
import sys
import time
from collections import Counter, deque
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
    playback_report = pyqtSignal(str, str)
    _request = pyqtSignal(str, int)

    def __init__(self, parent=None, volume=0.25):
        super().__init__(parent)
        from sound_routing import effects_muted
        self.enabled = not effects_muted()
        self.volume = self._clamp_volume(volume)
        self._closed = False
        self._exit_pending = False
        self._temp_dir = tempfile.mkdtemp(prefix="oscam_sounds_")
        self._effects = {}
        self._pending = {}
        self._processes = {}
        self._media = {}
        self._reported = set()
        self._sequence = 0
        self._native_voice = None
        self._queued = Counter()
        self._patch_order = deque()
        self._click_requests = 0
        self._pump = QTimer(self)
        self._pump.setInterval(25)
        self._pump.timeout.connect(self._drain)
        self._system = platform.system()
        self._linux_players = linux_players() if self._system == "Linux" else []
        if self._system == "Linux" and (ffplay := shutil.which("ffplay")):
            self._linux_players.append(ffplay)
        self._generation = 0
        self._devices = QMediaDevices(self)
        self._output = QMediaDevices.defaultAudioOutput()
        self._waiting = {}
        self._missing_since = None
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
            if self._waiting:
                self._rebind.start(200)
            return
        self._missing_since = None
        for effect in self._effects.values():
            if effect.isPlaying():
                continue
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
        self.playback_report.emit(name, backend)
        # Keep routine success messages out of the startup console.
        if backend in ("Qt Multimedia", "Windows WAV") and name in ("info", "login", "start", "success"):
            return
        key = (name, backend)
        if key not in self._reported:
            self._reported.add(key)
            callback = getattr(self, "console_status_callback", None)
            if backend in ("Qt Multimedia", "Windows WAV") and name in ("revision", "click") and callable(callback):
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
        return self._submit(name)

    def _submit(self, name):
        # A quick job can finish long before the start WAV ends. Keep complete
        # patch announcements in order, while clicks and other voices overlap.
        if name == "click":
            self._click_requests += 1
        if name.startswith("patch_") and (self._patch_order or self._patch_busy()
                or (name == "patch_start" and self._completed_clicks() < self._click_requests)):
            return self._enqueue(name)
        return self._play_on_gui(name)

    def _patch_busy(self):
        return any(self._busy(key) for key in self._effects if key.startswith("patch_"))

    def _completed_clicks(self):
        # Only clicks requested before the patch may delay it.
        return self._click_requests - self._queued.get("click", 0) - int(self._busy("click"))

    def _deliver(self, name, generation):
        if generation == self._generation:
            self._submit(name)

    def _busy(self, name):
        return ((self._native_voice is not None and self._native_voice[0] == name)
                or name in self._media or name in self._waiting or name in self._pending
                or name in self._processes or self._effects[name].isPlaying())

    def _enqueue(self, name):
        # Identical requests share one voice, different effects can overlap.
        if name.startswith("patch_"):
            self._patch_order.append((name, self._click_requests if name == "patch_start" else 0))
        self._queued[name] += 1
        if not self._pump.isActive():
            self._pump.start()
        return True

    def _drain(self):
        for name in tuple(self._queued):
            if self._queued[name] and not self._busy(name):
                if name.startswith("patch_"):
                    head, clicks = self._patch_order[0]
                    if (head != name or self._patch_busy() or self._completed_clicks() < clicks
                            or len(self._processes) >= 3 or self._native_voice is not None):
                        continue
                    self._patch_order.popleft()
                self._queued[name] -= 1
                if not self._queued[name]:
                    del self._queued[name]
                self._play_on_gui(name)
        if not self._queued:
            self._pump.stop()

    def _play_on_gui(self, name):
        if (not self.enabled or self._closed or self.volume == 0
                or name not in self._effects):
            return False
        if self._busy(name):
            return self._enqueue(name)
        # Qt can report Playing without delivering samples to the Windows
        # endpoint. Use independent native WAV voices for the Python build.
        if self._system == "Windows" and not getattr(sys, "frozen", False):
            if self._fallback(name):
                return True
            return self._media_fallback(name)
        effect = self._effects[name]
        try:
            output = QMediaDevices.defaultAudioOutput()
            if output.isNull():
                # Share one device-settling interval across the whole outage.
                # A fresh two-second wait per queued click can block a restart.
                self._pending.pop(name, None)
                self._output = output
                now = time.monotonic()
                if self._missing_since is None:
                    self._missing_since = now
                remaining = 2.0 - (now - self._missing_since)
                if remaining <= 0:
                    return self._fallback(name)
                self._sequence += 1
                token = self._sequence
                self._waiting[name] = token
                self._schedule_output()
                QTimer.singleShot(math.ceil(remaining * 1000), Qt.TimerType.PreciseTimer,
                                  lambda: self._retry_output(name, token))
                return True
            self._missing_since = None
            self._waiting.pop(name, None)
            if self._output.isNull() or self._output.id() != output.id():
                self._sync_output()
            if effect.audioDevice().id() != output.id():
                effect.setAudioDevice(output)
            status = effect.status()
            if status == QSoundEffect.Status.Ready:
                self._pending.pop(name, None)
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
            return self._media_fallback(name)
        gain = effect_volume(self.volume, name)
        # Synchronous PlaySound voices have no per-stream fader. Give the
        # generated cues headroom only during the competing success WAV.
        mixed = (self._system == "Windows" and name in ("click", "login")
                 and "patch_success" in self._processes)
        variant = "-mix" if mixed else ""
        path = os.path.join(self._temp_dir, f"{name}{variant}-{int(gain * 1000)}.wav")
        if not os.path.isfile(path):
            # A failed write must never leave a truncated WAV in the playback cache.
            staging = path + ".tmp"
            try:
                if name in self._originals:
                    patch_audio.scaled_copy(self._originals[name], staging, gain)
                else:
                    self._write_tone(staging, self._patterns[name], gain * (1.7 if mixed else 1))
                os.replace(staging, path)
            except (OSError, EOFError, wave.Error):
                self._report(name, "WAV preparation failed")
                return False
        return self._start_player(name, path, 0)

    def _media_fallback(self, name):
        # Minimal Linux installations may only have the Qt multimedia backend.
        from PyQt6.QtMultimedia import QAudioOutput, QMediaPlayer
        if name in self._media:
            return self._enqueue(name)
        if QMediaDevices.defaultAudioOutput().isNull():
            self._report(name, "no audio output available")
            return False
        player = QMediaPlayer(self)
        output = QAudioOutput(player)
        output.setVolume(effect_volume(self.volume, name))
        player.setAudioOutput(output)
        self._media[name] = player

        def finish(ok):
            if self._media.get(name) is player:
                self._release_media(name)
                self._report(name, "Qt MediaPlayer" if ok else "media playback failed")

        player.errorOccurred.connect(lambda *_: finish(False))
        player.mediaStatusChanged.connect(lambda status: finish(True)
                                          if status == QMediaPlayer.MediaStatus.EndOfMedia else None)
        player.setSource(self._effects[name].source())
        if self._media.get(name) is not player:
            return False
        player.play()
        QTimer.singleShot(62000, lambda: finish(False))
        return True

    def _release_media(self, name):
        player = self._media.pop(name)
        player.stop()
        player.setSource(QUrl())
        player.setAudioOutput(None)
        player.deleteLater()

    def _start_player(self, name, path, index):
        if self._closed or not self.enabled or not self.volume:
            return False
        if name in self._processes or len(self._processes) >= 3:
            return self._enqueue(name)
        if self._system == "Windows" and getattr(sys, "frozen", False):
            # A packaged executable cannot run a Python helper with -c.
            if self._native_voice is not None:
                return self._enqueue(name)
            try:
                import winsound
                with wave.open(path, "rb") as wav:
                    duration = math.ceil(1000 * wav.getnframes() / wav.getframerate())
                winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC
                                   | winsound.SND_NODEFAULT)
            except (ImportError, OSError, RuntimeError, EOFError, wave.Error):
                self._report(name, "Windows audio unavailable")
                return False
            voice = self._native_voice = (name, object())
            def done():
                if self._native_voice is voice:
                    self._native_voice = None
            QTimer.singleShot(duration + 100, Qt.TimerType.PreciseTimer, done)
            self._report(name, "Windows WAV fallback")
            return True
        if self._system == "Windows" and not index:
            # PlaySound is process-wide. Isolate synchronous calls to prevent cancellation.
            windowless = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")
            program = windowless if os.path.isfile(windowless) else sys.executable
            args = ["-I", "-B", "-S", "-c",
                    "import sys,winsound; winsound.PlaySound(sys.argv[1], "
                    "winsound.SND_FILENAME | winsound.SND_NODEFAULT)"]
        elif index < len(self._linux_players):
            program = self._linux_players[index]
            args = (["-nodisp", "-autoexit", "-loglevel", "quiet"]
                    if os.path.basename(program) == "ffplay" else [])
        else:
            self._report(name, "local players failed")
            return False
        proc = QProcess(self)
        self._processes[name] = proc
        proc.setProgram(program)
        proc.setArguments([*args, path])
        proc.setStandardOutputFile(QProcess.nullDevice())
        proc.setStandardErrorFile(QProcess.nullDevice())

        def finish(ok, retry=True):
            if self._processes.get(name) is not proc:
                return
            self._processes.pop(name, None)
            proc.deleteLater()
            if ok:
                self._report(name, "Windows WAV" if self._system == "Windows" else os.path.basename(program))
            elif self._system == "Windows":
                self._report(name, "Windows WAV failed, retrying via Qt")
                self._media_fallback(name)
            elif retry:
                self._start_player(name, path, index + 1)

        proc.finished.connect(lambda code, status: finish(
            code == 0 and status == QProcess.ExitStatus.NormalExit))
        proc.errorOccurred.connect(lambda error: finish(False)
                                   if error == QProcess.ProcessError.FailedToStart else None)
        def timeout():
            if self._processes.get(name) is proc:
                # Slow GUI work can postpone delivery of an already finished
                # child process. Reap it before classifying a real timeout.
                proc.waitForFinished(0)
                if self._processes.get(name) is not proc:
                    return
                generation = self._generation
                self._processes.pop(name, None)
                self._stop_process(proc)
                self._report(name, "local audio timeout")
                # The original timeout remains visible even if recovery works.
                if generation == self._generation and self.enabled and not self._closed and self.volume:
                    if self._system == "Windows":
                        self._media_fallback(name)
                    else:
                        self._start_player(name, path, index + 1)
        # Include interpreter and audio endpoint startup in the time budget.
        # The longest accepted original lasts 60 seconds.
        watchdog = QTimer(proc)
        watchdog.setSingleShot(True)
        watchdog.timeout.connect(timeout)
        watchdog.start(70000 if name in self._originals else 10000)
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

    def check_sound(self, event):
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
        for name, player in self._media.items():
            player.audioOutput().setVolume(effect_volume(self.volume, name))
        if self.volume == 0:
            self._stop_all()

    def _stop_all(self):
        self._generation += 1
        self._pending.clear()
        self._waiting.clear()
        for name in tuple(getattr(self, "_media", {})):
            self._release_media(name)
        for effect in self._effects.values():
            effect.stop()
        processes, self._processes = self._processes, {}
        for proc in processes.values():
            self._stop_process(proc)
        if getattr(self, "_native_voice", None) is not None:
            self._native_voice = None
            try:
                import winsound
                winsound.PlaySound(None, 0)
            except (ImportError, RuntimeError, OSError):
                pass
        if hasattr(self, "_queued"):
            self._queued.clear()
            self._patch_order.clear()
            self._pump.stop()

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
        started = last_progress = time.monotonic()
        previous = None

        def finish():
            nonlocal last_progress, previous
            if self._closed:
                return
            now = time.monotonic()
            active = sum(self._queued.values()) + sum(self._busy(key) for key in self._effects)
            if active != previous:
                previous, last_progress = active, now
            # A stalled backend must not hang shutdown. Allow a full WAV per request.
            if active and now - last_progress >= 75:
                self._report("exit", "audio drain timeout")
            elif self.enabled and self.volume and (active or now - started < 0.4):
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
            effect.deleteLater()
        if get_active_sound_manager() is self:
            set_active_sound_manager(None)
        shutil.rmtree(self._temp_dir, ignore_errors=True)


def show_sound_test(owner):
    """Manual audio verification. Testing a tone does not run any task."""
    manager = owner.sound_manager
    title, prompt, active, level, done, *labels = sound_text(owner.LANG)
    from gui_screen_fit import AdaptiveDialog
    dialog = AdaptiveDialog(owner)
    dialog.setWindowTitle(title)
    layout = dialog.make_content()
    label = QLabel(prompt)
    label.setWordWrap(True)
    layout.addWidget(label)
    from sound_routing import MUTE_LABELS, mute_effects
    language = "gr" if owner.LANG == "el" else owner.LANG
    enabled = QCheckBox(MUTE_LABELS.get(language, MUTE_LABELS["en"]))
    enabled.setProperty("sound_test_button", True)
    enabled.setChecked(not manager.enabled)
    enabled.toggled.connect(lambda checked: mute_effects(manager, checked))
    layout.addWidget(enabled)
    layout.addWidget(QLabel(level))
    volume = QSlider(Qt.Orientation.Horizontal)
    volume.setRange(0, 100)
    volume.setValue(round(manager.volume * 100))
    volume.valueChanged.connect(lambda value: manager.set_volume(value / 100))
    layout.addWidget(volume)
    captions = dict(zip(SOUND_NAMES, labels, strict=True))
    for event in (*patch_audio.FILES, "notice"):
        caption = captions["info" if event == "notice" else event]
        captions["patch_" + event] = f"Patch · {caption}"
    for name, caption in captions.items():
        button = QPushButton(caption)
        button.setProperty("sound_test_button", True)
        button.setProperty("sound_event", name)
        button.clicked.connect(lambda checked=False, n=name: manager.play(n))
        layout.addWidget(button)
    close = QPushButton(done)
    close.setProperty("sound_test_button", True)
    close.clicked.connect(dialog.accept)
    layout.addWidget(close)
    dialog.fit_content(420)
    dialog.exec()
