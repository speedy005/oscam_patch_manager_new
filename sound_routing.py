"""Shared UI sound routing; no Qt dependency."""
import os
import shutil
import weakref
import patch_audio

SOUND_NAMES = ("start", "success", "revision", "exit", "click", "info",
               "warning", "error", "login", "logout")
_active = None


def set_active_sound_manager(manager):
    global _active
    previous = get_active_sound_manager()
    _active = weakref.ref(manager) if manager is not None else None
    if manager is not None:
        patch_audio.stop_standalone(disabled=True)
    elif previous is not None:
        patch_audio.stop_standalone(disabled=not getattr(previous, "enabled", True)
                                    or not getattr(previous, "volume", 1)
                                    or getattr(previous, "_closed", False))


def get_active_sound_manager():
    return _active() if _active is not None else None


def startup_audio_enabled(config):
    try:
        return not effects_muted() and bool(config.get("splash_sound_enabled", True)) and int(config.get("splash_volume", 65)) > 0
    except (TypeError, ValueError, OverflowError):
        return False


def preview_allowed():
    manager = get_active_sound_manager()
    return not effects_muted() if manager is None else bool(manager.enabled and manager.volume)


def play_patch(name, *, enabled=True):
    if not enabled:
        if get_active_sound_manager() is None:
            patch_audio.stop_standalone(disabled=None)
        return False
    if name not in patch_audio.FILES:
        return False
    manager = get_active_sound_manager()
    if manager is None:
        return patch_audio.standalone(name)
    # A muted or unavailable GUI backend must never trigger the standalone player.
    if not manager.enabled or not manager.volume:
        return False
    try:
        return manager.play("patch_" + name)
    except (RuntimeError, OSError):
        return False


def safe_play(filename):
    manager = get_active_sound_manager()
    if manager is None:
        return False
    try:
        return manager.play_legacy_name(filename)
    except (RuntimeError, OSError):
        return False


def legacy_sound_name(filename):
    name = os.path.basename(str(filename).replace("\\", "/")).lower()
    if name in SOUND_NAMES or name == "patch_notice":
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


# Title, instructions, switch, volume, close, then one label per SOUND_NAMES entry.
_SOUND_TEXT = {
    "de": ("Systemsounds testen", "Wähle einen Ton, um die Wiedergabe zu prüfen.",
           "Systemsounds aktiv", "Lautstärke", "Schließen", "Start", "Erfolg", "Revision",
           "Beenden", "Klick", "Information", "Warnung", "Fehler", "Anmelden", "Abmelden"),
    "en": ("Test system sounds", "Choose a sound to check playback.",
           "System sounds enabled", "Volume", "Close", "Start", "Success", "Revision",
           "Exit", "Click", "Information", "Warning", "Error", "Login", "Logout"),
    "gr": ("Δοκιμή ήχων συστήματος", "Επίλεξε έναν ήχο για δοκιμή αναπαραγωγής.",
           "Ενεργοί ήχοι συστήματος", "Ένταση", "Κλείσιμο", "Έναρξη", "Επιτυχία", "Αναθεώρηση",
           "Έξοδος", "Κλικ", "Πληροφορίες", "Προειδοποίηση", "Σφάλμα", "Σύνδεση", "Αποσύνδεση"),
    "it": ("Prova suoni di sistema", "Scegli un suono per verificarne la riproduzione.",
           "Suoni di sistema attivi", "Volume", "Chiudi", "Avvio", "Successo", "Revisione",
           "Uscita", "Clic", "Informazioni", "Avviso", "Errore", "Accesso", "Disconnessione"),
    "pl": ("Test dźwięków systemowych", "Wybierz dźwięk, aby sprawdzić odtwarzanie.",
           "Dźwięki systemowe włączone", "Głośność", "Zamknij", "Start", "Sukces", "Rewizja",
           "Wyjście", "Kliknięcie", "Informacja", "Ostrzeżenie", "Błąd", "Logowanie", "Wylogowanie"),
    "tr": ("Sistem seslerini dene", "Çalmayı denemek için bir ses seçin.",
           "Sistem sesleri etkin", "Ses düzeyi", "Kapat", "Başlat", "Başarı", "Revizyon",
           "Çıkış", "Tıklama", "Bilgi", "Uyarı", "Hata", "Oturum açma", "Oturum kapatma"),
}


def sound_text(language):
    return _SOUND_TEXT.get(str(language).lower(), _SOUND_TEXT["en"])


MUTE_LABELS = {
    "de": "Alle Programm-Soundeffekte deaktivieren",
    "en": "Disable all application sound effects",
    "it": "Disattiva tutti gli effetti sonori del programma",
    "gr": "Απενεργοποίηση όλων των ηχητικών εφέ του προγράμματος",
    "es": "Desactivar todos los efectos de sonido del programa",
    "pt": "Desativar todos os efeitos sonoros do programa",
    "pl": "Wyłącz wszystkie efekty dźwiękowe programu",
    "tr": "Tüm program ses efektlerini devre dışı bırak",
}


def effects_muted():
    try:
        from PyQt6.QtCore import QSettings
    except ImportError:
        return False
    settings = QSettings("speedy005", "OSCamPatchManager")
    return str(settings.value("audio/mute_effects", False)).lower() in {"true", "1", "on", "yes"}


def mute_effects(manager, muted):
    from PyQt6.QtCore import QSettings
    settings = QSettings("speedy005", "OSCamPatchManager")
    settings.setValue("audio/mute_effects", bool(muted))
    settings.sync()
    manager.set_enabled(not muted)
    if settings.status() != settings.Status.NoError:
        print("[Audio] QSettings sync:", settings.status())
