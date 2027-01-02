"""Musikfunktionen für PatchManagerGUI."""

import os

from PyQt6.QtCore import QSettings
from PyQt6.QtWidgets import QMessageBox


def music_autostart(settings):
    """QSettings converts even 'off' and malformed strings to True with type=bool."""
    settings.sync()
    if settings.status() != settings.Status.NoError:
        return False
    value = settings.value("music/playing", False)
    return str(value).strip().casefold() in {"true", "1", "on", "yes"}


def native_track_path(value):
    """Qt liefert auch unter Windows /, die Titelliste verwendet Systempfade."""
    return str(value or "").replace("/", os.sep)


def saved_track_path(value, files):
    path = native_track_path(value)
    if path in files or path == "__random__":
        return path
    # After an update only resolve a unique filename in the local library.
    name = str(value or "").replace(chr(92), "/").rsplit("/", 1)[-1]
    matches = [p for p in files if os.path.basename(p) == name]
    return matches[0] if len(matches) == 1 else ""


def music_volume(host):
    config = (getattr(host, "current_config", None) or {}).get("music")
    default = config.get("volume", 20) if isinstance(config, dict) else 20
    settings = getattr(host, "_music_settings", None)
    try:
        value = settings.value("music/volume", default) if settings is not None else default
        return min(100, max(0, int(value)))
    except (TypeError, ValueError, OverflowError):
        return 20


_MUSIC_MIXIN_TEXTS = {'de': {'player_title': 'Music Player',
        'player_open_error': 'Der externe Player konnte nicht geladen werden:\\n{error}',
        'random_track': '🔀 Zufälliger Titel',
        'choose_track': 'Musiktitel auswählen',
        'music_on': '🎵 Musik einschalten',
        'music_off': '🎵 Musik ausschalten',
        'no_music': '🎵 Keine Musik gefunden',
        'background_title': 'Hintergrundmusik',
        'missing_files': "Lege MP3-, WAV-, OGG-, FLAC-, M4A- oder AAC-Dateien in den Ordner 'sounds' neben "
                         'der GUI-Datei.'},
 'en': {'player_title': 'Music Player',
        'player_open_error': 'The external player could not be loaded:\\n{error}',
        'random_track': '🔀 Random track',
        'choose_track': 'Choose a music track',
        'music_on': '🎵 Music on',
        'music_off': '🎵 Music off',
        'no_music': '🎵 No music found',
        'background_title': 'Background music',
        'missing_files': "Place MP3, WAV, OGG, FLAC, M4A or AAC files in the 'sounds' folder next to the GUI "
                         'file.'},
 'it': {'player_title': 'Lettore musicale',
        'player_open_error': 'Impossibile caricare il lettore esterno:\\n{error}',
        'random_track': '🔀 Brano casuale',
        'choose_track': 'Seleziona un brano musicale',
        'music_on': '🎵 Attiva musica',
        'music_off': '🎵 Disattiva musica',
        'no_music': '🎵 Nessuna musica trovata',
        'background_title': 'Musica di sottofondo',
        'missing_files': "Inserisci i file MP3, WAV, OGG, FLAC, M4A o AAC nella cartella 'sounds' accanto al "
                         'file della GUI.'},
 'gr': {'player_title': 'Αναπαραγωγή μουσικής',
        'player_open_error': 'Δεν ήταν δυνατή η φόρτωση του εξωτερικού προγράμματος αναπαραγωγής:\\n{error}',
        'random_track': '🔀 Τυχαίο κομμάτι',
        'choose_track': 'Επιλέξτε μουσικό κομμάτι',
        'music_on': '🎵 Ενεργοποίηση μουσικής',
        'music_off': '🎵 Απενεργοποίηση μουσικής',
        'no_music': '🎵 Δεν βρέθηκε μουσική',
        'background_title': 'Μουσική υπόκρουση',
        'missing_files': "Τοποθετήστε αρχεία MP3, WAV, OGG, FLAC, M4A ή AAC στον φάκελο 'sounds' δίπλα στο "
                         'αρχείο της εφαρμογής.'},
 'pl': {'player_title': 'Odtwarzacz muzyki',
        'player_open_error': 'Nie można załadować zewnętrznego odtwarzacza:\\n{error}',
        'random_track': '🔀 Losowy utwór',
        'choose_track': 'Wybierz utwór muzyczny',
        'music_on': '🎵 Włącz muzykę',
        'music_off': '🎵 Wyłącz muzykę',
        'no_music': '🎵 Nie znaleziono muzyki',
        'background_title': 'Muzyka w tle',
        'missing_files': "Umieść pliki MP3, WAV, OGG, FLAC, M4A lub AAC w folderze 'sounds' obok pliku GUI."},
 'tr': {'player_title': 'Müzik çalar',
        'player_open_error': 'Harici müzik çalar yüklenemedi:\\n{error}',
        'random_track': '🔀 Rastgele parça',
        'choose_track': 'Müzik parçası seç',
        'music_on': '🎵 Müziği aç',
        'music_off': '🎵 Müziği kapat',
        'no_music': '🎵 Müzik bulunamadı',
        'background_title': 'Arka plan müziği',
        'missing_files': "MP3, WAV, OGG, FLAC, M4A veya AAC dosyalarını GUI dosyasının yanındaki 'sounds' "
                         'klasörüne yerleştirin.'}}


_MUSIC_MIXIN_TEXTS["es"] = {'player_title': 'Reproductor de música',
 'player_open_error': 'No se pudo cargar el reproductor externo:\n{error}',
 'random_track': '🔀 Pista aleatoria',
 'choose_track': 'Elegir pista',
 'music_on': '🎵 Activar música',
 'music_off': '🎵 Desactivar música',
 'no_music': '🎵 No se encontró música',
 'background_title': 'Música de fondo',
 'missing_files': 'Coloca archivos MP3, WAV, OGG, FLAC, M4A o AAC en la carpeta sounds junto al '
                  'archivo de la interfaz.'}

_MUSIC_MIXIN_TEXTS["pt"] = {'player_title': 'Leitor de música',
 'player_open_error': 'Não foi possível carregar o leitor externo:\n{error}',
 'random_track': '🔀 Faixa aleatória',
 'choose_track': 'Escolher faixa',
 'music_on': '🎵 Ativar música',
 'music_off': '🎵 Desativar música',
 'no_music': '🎵 Nenhuma música encontrada',
 'background_title': 'Música de fundo',
 'missing_files': 'Coloque ficheiros MP3, WAV, OGG, FLAC, M4A ou AAC na pasta sounds junto ao '
                  'ficheiro da interface.'}

def _music_mixin_text(owner, text_key, **kwargs):
    language = str(getattr(owner, "LANG", "de") or "de").strip().lower()[:2]
    language = "gr" if language == "el" else language
    texts = _MUSIC_MIXIN_TEXTS.get(language, _MUSIC_MIXIN_TEXTS["en"])
    return texts[text_key].format(**kwargs)


class MusicPlayerMixin:
    def open_external_music_player(self):
        """Öffnet den separaten Player aus music_player.py."""
        try:
            from music_player import MusicPlayerWindow
            if self._music_player_window is None:
                self._music_player_window = MusicPlayerWindow(self, self)
            self._music_player_window.refresh_tracks()
            self._music_player_window.set_language()
            self._music_player_window.show()
            self._music_player_window.raise_()
            self._music_player_window.activateWindow()
        except Exception as exc:
            print(f"[MUSIC PLAYER] Player konnte nicht geöffnet werden: {exc}")
            QMessageBox.warning(
                self,
                _music_mixin_text(self, "player_title"),
                _music_mixin_text(self, "player_open_error", error=exc)
            )

    def _load_background_music_files(self):
        """Findet unterstützte Musikdateien im sounds-Ordner neben dem Tool."""
        from pathlib import Path

        sounds_dir = Path(os.path.dirname(os.path.abspath(__file__))) / "sounds"
        supported = {".mp3", ".wav", ".ogg", ".flac", ".m4a", ".aac"}
        try:
            sounds_dir.mkdir(parents=True, exist_ok=True)
            return sorted(
                str(path) for path in sounds_dir.iterdir()
                if path.is_file() and path.suffix.lower() in supported
            )
        except OSError as exc:
            print(f"[MUSIC] sounds-Ordner kann nicht gelesen werden: {exc}")
            return []

    def _refresh_background_music_titles(self, *, reload_files=True):
        """Aktualisiert Titelauswahl und Tooltips passend zur UI-Sprache."""
        combo = getattr(self, "music_title_combo", None)
        if combo is None:
            return
        from pathlib import Path
        previous_selection = combo.currentData()
        files = getattr(self, "_background_music_files", None)
        if reload_files or files is None:
            files = self._load_background_music_files()
            self._background_music_files = files
        is_de = str(getattr(self, "LANG", "de")).lower().startswith("de")
        combo.blockSignals(True)
        combo.clear()
        combo.addItem(_music_mixin_text(self, "random_track"), "__random__")
        for path in files:
            combo.addItem("🎧 " + Path(path).stem, path)
        restore_index = combo.findData(previous_selection)
        if restore_index < 0:
            saved_track = getattr(self, "_music_settings", QSettings("speedy005", "OSCamPatchManager")).value("music/track", "__random__")
            restore_index = combo.findData(saved_track_path(saved_track, files))
        combo.setCurrentIndex(restore_index if restore_index >= 0 else 0)
        if hasattr(self, "_music_settings"):
            self._music_settings.setValue("music/track", combo.currentData())
        combo.setToolTip(_music_mixin_text(self, "choose_track"))
        combo.blockSignals(False)

    def _save_music_state(self, **updates):
        """Speichert Musik-Einstellungen dauerhaft in config.json."""
        from config_manager import load_config, save_config

        try:
            if not isinstance(getattr(self, "current_config", None), dict):
                self.current_config = load_config()

            music_cfg = self.current_config.get("music", {})
            if not isinstance(music_cfg, dict):
                music_cfg = {}

            music_cfg = dict(music_cfg)
            music_cfg.update(updates)

            return save_config(
                {"music": music_cfg},
                gui_instance=self,
                silent=True
            )
        except Exception as exc:
            print(f"[MUSIC] Einstellungen konnten nicht gespeichert werden: {exc}")
            return False

    def on_background_music_selection_changed(self, index):
        """Startet den ausgewählten Titel sofort, falls Musik bereits läuft."""
        combo = getattr(self, "music_title_combo", None)
        player = getattr(self, "_background_music_player", None)
        button = getattr(self, "music_button", None)

        if combo is None or index < 0:
            return
        selected = combo.currentData() or "__random__"
        self._background_music_restore_pending = False
        if hasattr(self, "_music_settings"):
            self._music_settings.setValue("music/track", selected)
        window = getattr(self, "_music_player_window", None)
        if window is not None:
            window.refresh_tracks()

        # Während der Start-Wiederherstellung keinen neuen Titel starten.
        if getattr(self, "_restoring_background_music", False):
            return

        if player is not None and button is not None and button.isChecked():
            self._play_random_background_track()
        self._save_music_state(last_track=selected)

    def toggle_background_music(self, enabled):
        """Schaltet Hintergrundmusik ein oder aus."""
        from PyQt6.QtCore import QUrl
        from PyQt6.QtMultimedia import QMediaPlayer, QAudioOutput

        button = getattr(self, "music_button", None)
        if button is not None and button.isChecked() != enabled:
            previous = button.blockSignals(True)
            button.setChecked(enabled)
            button.blockSignals(previous)

        if not enabled:
            self._background_music_initial_track = ""
            self._background_music_restore_pending = False
            player = getattr(self, "_background_music_player", None)
            output = getattr(self, "_background_music_output", None)
            if output is not None:
                output.setMuted(True)
            snapshot = None
            if player is not None:
                try:
                    if player.playbackState() != QMediaPlayer.PlaybackState.StoppedState:
                        snapshot = (native_track_path(player.source().toLocalFile()), player.position())
                finally:
                    player.stop()
                    player.setSource(QUrl())
            if button is not None:
                button.setText(_music_mixin_text(self, "music_on"))
            self._save_background_music_state(snapshot=snapshot, playing=False)
            return

        self._refresh_background_music_titles()
        files = self._background_music_files
        if not files:
            self.toggle_background_music(False)
            if button is not None:
                button.setText(_music_mixin_text(self, "no_music"))
            QMessageBox.information(
                self,
                _music_mixin_text(self, "background_title"),
                (
                    _music_mixin_text(self, "missing_files")
                )
            )
            return

        try:
            player = getattr(self, "_background_music_player", None)
            if player is None:
                output = QAudioOutput(self)
                output.setVolume(music_volume(self) / 100.0)
                player = QMediaPlayer(self)
                player.setAudioOutput(output)
                player.mediaStatusChanged.connect(self._on_background_music_status)
                self._background_music_output = output
                self._background_music_player = player

            self._play_random_background_track()
            if button is not None and button.isChecked():
                if not getattr(self, "_restoring_background_music", False):
                    self._save_background_music_state(playing=True)
                button.setText(_music_mixin_text(self, "music_off"))
        except Exception as exc:
            print(f"[MUSIC] Wiedergabe konnte nicht gestartet werden: {exc}")
            self.toggle_background_music(False)

    def _play_random_background_track(self):
        from PyQt6.QtCore import QUrl
        import random

        player = getattr(self, "_background_music_player", None)
        files = getattr(self, "_background_music_files", [])
        if player is None or not files or not self.music_button.isChecked():
            return
        combo = getattr(self, "music_title_combo", None)
        selected = combo.currentData() if combo is not None else "__random__"
        initial = getattr(self, "_background_music_initial_track", "")
        self._background_music_initial_track = ""
        if selected == "__random__" and initial in files:
            track = initial
        elif selected and selected != "__random__" and selected in files:
            track = selected
        else:
            previous = getattr(self, "_last_background_track", None)
            choices = [path for path in files if path != previous] or files
            track = random.choice(choices)
        self._last_background_track = track
        pending = getattr(self, "_background_music_restore_pending", False)
        if pending and track != self._background_music_restore_track:
            self._background_music_restore_pending = pending = False
        if pending and self._background_music_output is not None:
            self._background_music_output.setMuted(True)
        player.setSource(QUrl.fromLocalFile(track))
        if self.music_button.isChecked():
            output = getattr(self, "_background_music_output", None)
            if output is not None:
                output.setMuted(pending)
            if not pending:
                player.play()

    def _on_background_music_status(self, status):
        """Spielt den gewählten Titel erneut oder wählt einen neuen Zufallstitel."""
        from PyQt6.QtMultimedia import QMediaPlayer

        if status == QMediaPlayer.MediaStatus.InvalidMedia and self.music_button.isChecked():
            self.toggle_background_music(False)
            return
        if (
            status == QMediaPlayer.MediaStatus.EndOfMedia
            and getattr(self, "music_button", None) is not None
            and self.music_button.isChecked()
        ):
            self._play_random_background_track()

    def _shutdown_background_music(self):
        """Common aboutToQuit cleanup after the exit cue, including update restarts."""
        from PyQt6.QtCore import QUrl

        timer = getattr(self, "_background_music_save_timer", None)
        if timer is not None:
            timer.stop()
        # stop() resets the position. Capture the live state first, without
        # changing the music button or the persisted volume.
        self._save_background_music_state()
        self._background_music_restore_pending = False
        player = getattr(self, "_background_music_player", None)
        output = getattr(self, "_background_music_output", None)
        if player is not None:
            player.stop()
            player.setSource(QUrl())
            player.setAudioOutput(None)
            if hasattr(player, "setAudioBufferOutput"):
                player.setAudioBufferOutput(None)
            player.deleteLater()
            self._background_music_player = None
        if output is not None:
            output.deleteLater()
            self._background_music_output = None

    def _save_background_music_state(self, *, snapshot=None, playing=None):
        """Speichert Titel und Position des zentralen Musikplayers."""
        from PyQt6.QtMultimedia import QMediaPlayer

        settings = getattr(self, "_music_settings", None)
        if settings is None:
            return
        if getattr(self, "_background_music_restore_pending", False) and playing is None:
            return

        try:
            combo = getattr(self, "music_title_combo", None)
            if combo is not None:
                settings.setValue(
                    "music/track", combo.currentData() or "__random__"
                )

            player = getattr(self, "_background_music_player", None)
            if snapshot is None and player is not None and (
                player.playbackState() != QMediaPlayer.PlaybackState.StoppedState
            ):
                snapshot = (native_track_path(player.source().toLocalFile()), player.position())
            if snapshot and snapshot[0]:
                settings.setValue("music_player/resume_track", snapshot[0])
                settings.setValue("music_player/resume_position", max(0, int(snapshot[1])))

            # Timers and shutdown may belong to a stale parallel instance.
            if playing is not None:
                settings.setValue("music/playing", playing)
            settings.sync()
            if settings.status() != settings.Status.NoError:
                print("[MUSIC] QSettings sync:", settings.status())

        except (AttributeError, RuntimeError, TypeError, ValueError) as exc:
            print(f"[MUSIC] Speichern fehlgeschlagen: {exc}")

    def _retry_background_music_restore(self):
        """Stellt die gespeicherte Position nach dem Laden des Mediums wieder her."""
        from PyQt6.QtCore import QTimer

        if not getattr(self, "_background_music_restore_pending", False):
            return

        button = getattr(self, "music_button", None)
        player = getattr(self, "_background_music_player", None)

        if button is None or not button.isChecked() or player is None:
            self._background_music_restore_pending = False
            return

        try:
            current_track = native_track_path(player.source().toLocalFile())
            expected_track = self._background_music_restore_track
            duration = int(player.duration())

            if current_track == expected_track and duration > 0 and player.isSeekable():
                target = min(
                    self._background_music_restore_position,
                    max(0, duration - 1)
                )
                player.setPosition(target)
                if self._background_music_output is not None:
                    self._background_music_output.setMuted(False)
                self._background_music_restore_pending = False
                player.play()
                print(f"[MUSIC] Position wiederhergestellt: {target} ms")
                QTimer.singleShot(500, self._save_background_music_state)
                return

        except (AttributeError, RuntimeError, TypeError, ValueError) as exc:
            print(f"[MUSIC] Restore-Versuch fehlgeschlagen: {exc}")

        self._background_music_restore_attempts += 1

        if self._background_music_restore_attempts >= 40:
            self._background_music_restore_pending = False
            if self._background_music_output is not None:
                self._background_music_output.setMuted(False)
            player.play()
            print("[MUSIC] Wiederherstellung nach 20 Sekunden abgebrochen.")
            return

        QTimer.singleShot(500, self._retry_background_music_restore)

