"""Original patch notifications, usable without Qt or an event loop."""
from array import array
from pathlib import Path
import shutil
import subprocess
import sys
import threading
import wave

FILES = {"start": ("boot.wav", "glitch.wav"),
         "success": ("success.wav", "boot.wav"),
         "error": ("error.wav", "glitch.wav")}
SOUNDS = Path(__file__).resolve().parent / "sounds"
_lock = threading.RLock()
_player = None
_windows = False
_disabled = False


def original(name):
    for filename in FILES.get(name, ()):
        path = SOUNDS / filename
        if path.is_symlink() or not path.is_file():
            continue
        try:
            with wave.open(str(path), "rb") as wav:
                if wav.getsampwidth() == 2 and 0 < wav.getnframes() <= wav.getframerate() * 60:
                    return path
        except (OSError, EOFError, wave.Error):
            continue
    return None


def scaled_copy(source, target, gain):
    """Keep the original PCM format and duration on players without gain control."""
    with wave.open(str(source), "rb") as src, wave.open(str(target), "wb") as dst:
        dst.setparams(src.getparams())
        while data := src.readframes(8192):
            samples = array("h", data)
            if sys.byteorder != "little":
                samples.byteswap()
            samples = array("h", (round(x * gain) for x in samples))
            if sys.byteorder != "little":
                samples.byteswap()
            dst.writeframesraw(samples.tobytes())


def stop_standalone(disabled=False):
    global _player, _windows, _disabled
    with _lock:
        if disabled is not None:
            _disabled = disabled
        if _player is not None:
            if _player.poll() is None:
                try:
                    _player.kill()
                    _player.wait(timeout=0.1)
                except (OSError, subprocess.TimeoutExpired):
                    pass
            _player = None
        if _windows:
            try:
                import winsound
                winsound.PlaySound(None, 0)
            except (ImportError, RuntimeError, OSError):
                pass
            _windows = False


def standalone(name):
    global _player, _windows
    with _lock:
        from sound_routing import effects_muted
        if _disabled or name not in FILES or effects_muted():
            return False
        stop_standalone()
        path = original(name)
        if sys.platform == "win32":
            try:
                import winsound
                if path:
                    winsound.PlaySound(str(path), winsound.SND_FILENAME |
                                       winsound.SND_ASYNC | winsound.SND_NODEFAULT)
                else:
                    winsound.MessageBeep(winsound.MB_ICONHAND if name == "error" else winsound.MB_OK)
                _windows = True
                return True
            except (ImportError, RuntimeError, OSError):
                return False
        if not sys.platform.startswith("linux"):
            return False
        if not path:
            filename = {"start": "message-new-instant", "success": "complete",
                        "error": "dialog-error"}[name]
            path = Path("/usr/share/sounds/freedesktop/stereo") / (filename + ".oga")
            if not path.is_file():
                return False
        programs = [p for p in ("paplay", "pw-play", "aplay", "ffplay")
                    if path.suffix == ".wav" or p != "aplay"]

        def launch():
            global _player
            while programs:
                player = programs.pop(0)
                exe = shutil.which(player)
                if not exe:
                    continue
                args = ["-nodisp", "-autoexit", "-loglevel", "quiet"] if player == "ffplay" else []
                try:
                    _player = subprocess.Popen([exe, *args, str(path)], stdin=subprocess.DEVNULL,
                                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    return _player
                except OSError:
                    continue
            return None

        def monitor(proc):
            global _player
            while proc is not None:
                code = proc.wait()
                with _lock:
                    if proc is not _player:
                        return
                    _player = None
                    proc = launch() if code and not _disabled else None

        proc = launch()
        if proc is None:
            return False
        threading.Thread(target=monitor, args=(proc,), daemon=True).start()
        return True
