"""Shared UI sound routing; no Qt or playback dependency."""
import os
import shutil
import weakref

SOUND_NAMES = ("start", "success", "revision", "exit", "click", "info",
               "warning", "error", "login", "logout")
_active = None


def set_active_sound_manager(manager):
    global _active
    _active = weakref.ref(manager) if manager is not None else None


def get_active_sound_manager():
    return _active() if _active is not None else None


def safe_play(filename):
    manager = get_active_sound_manager()
    if manager is None:
        return False
    return manager.play_legacy_name(filename)


def legacy_sound_name(filename):
    name = os.path.basename(str(filename).replace("\\", "/")).lower()
    if name in SOUND_NAMES:
        return name
    for words, sound in (
        (("error", "failed", "failure"), "error"),
        (("warning", "exclamation"), "warning"),
        (("login", "service-start"), "login"),
        (("logout", "service-stop"), "logout"),
        (("complete", "success"), "success"),
        (("button", "click"), "click"),
        (("revision",), "revision"),
    ):
        if any(word in name for word in words):
            return sound
    return "info"


def effect_volume(volume, name):
    return min(1.0, max(0.0, volume) * (2 if name == "click" else 1))


def linux_players(which=shutil.which):
    """Fixed local executables, no shell, no elevation or installation."""
    return [path for cmd in ("paplay", "pw-play", "aplay")
            if (path := which(cmd))]
