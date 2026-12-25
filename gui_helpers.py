"""Hilfsklassen für die OSCam Patch Manager GUI."""

import math
import os
import struct
import tempfile
import wave

from PyQt6.QtCore import (
    QEvent, QObject, QThread, QTimer, QUrl, Qt, pyqtSignal
)
from PyQt6.QtWidgets import QAbstractButton
from PyQt6.QtMultimedia import QSoundEffect
from oscam_source_integration import configured_emu_version
from patch_plan import PATCH_CHOICES, VARIANTS, select_variant
from ui_components import ui_debug_enabled

def fit_revision_label(label, text):
    """Keep the original rich-text colours. Only reduce the font if the badge overflows."""
    from PyQt6.QtWidgets import QLabel
    if not isinstance(label, QLabel) or not label.isVisible():
        label.setText(text)
        return
    from PyQt6.QtGui import QTextDocument
    import re
    doc = QTextDocument()
    doc.setDefaultFont(label.font())
    doc.setDocumentMargin(0)
    width = max(1, label.contentsRect().width() - 6)
    height = max(1, label.contentsRect().height() - 2)
    for size in range(26, 10, -1):
        rich = re.sub(r"font-size:26px", f"font-size:{size}px", text)
        if "font-size:" not in rich:
            rich = f'<span style="font-size:{min(label.fontMetrics().height(),size)}px">{rich}</span>'
        doc.setHtml(rich)
        if doc.idealWidth() <= width and doc.size().height() <= height:
            break
    label.setText(rich)


def translated_patch_line(value, previous, current):
    """Translate only known UI labels. Keep paths, hashes and raw diagnostics intact."""
    if previous == current:
        return value
    from patch_automation_text import _MESSAGES, message
    prefix = "❌ " if value.startswith("❌ ") else ""
    body = value[len(prefix):]
    from translations import TEXTS, _CHOICE_TEXTS
    before = TEXTS.get(previous, {})
    after = TEXTS.get(current, {})
    for key in _CHOICE_TEXTS:
        label = "choice_" + key
        original = before.get(label)
        if original and label in after and (body == original or body.startswith(original + " · ")):
            return prefix + after[label] + body[len(original):]
    for key in _MESSAGES:
        source = message(previous, key)
        if body == source or body.startswith((source + " · ", source + "\n")):
            return prefix + message(current, key) + body[len(source):]
    return value


def patch_progress_text(bar, text, tip=None):
    """Do not put a multiline diagnostic in a single-line progress bar."""
    from PyQt6.QtWidgets import QProgressBar
    full = tip or text
    if isinstance(bar, QProgressBar) and bar.isVisible():
        available = bar.contentsRect().width() - 18
        if bar.fontMetrics().horizontalAdvance(text.replace("%p%", "100%")) > available:
            text = "%p%" if "%p%" in text else "⚠"
    bar.setFormat(text)
    bar.setToolTip(full)
    if hasattr(bar, "setAccessibleDescription"):
        bar.setAccessibleDescription(full)


def read_auto_fix(saved, active=None):
    """Read only the conflict-handling preference. Never infer it from a revision or a variant."""
    value = saved.get("patch_auto_fix", (active or {}).get("patch_auto_fix", True))
    if type(value) is not bool:
        raise ValueError("patch_auto_fix")
    return value


class _PatchCreateBridge(QObject):
    """Thread-safe bridge for create_patch logging/progress callbacks."""
    log_message = pyqtSignal(object, str, str)
    progress_value = pyqtSignal(int)
    progress_text = pyqtSignal(str)
    revisions_ready = pyqtSignal(str, str)

    def __init__(self, gui, *, git_patch=False, workflow_patch=False):
        super().__init__(gui)
        self.git_patch_path = ""
        if git_patch:
            from git_patch import target_source
            self.git_patch_notice = ""
            if workflow_patch:
                from workflow_comparison import TARGET, BRANCH
                self.git_target = (TARGET, BRANCH)
            else:
                self.git_target = target_source(gui)
            self.patch_modifier = getattr(gui, "patch_modifier", "")
        settings = {} if git_patch else (getattr(gui, "current_config", None) or {})
        self.auto_fix = read_auto_fix(settings)
        from copy import deepcopy
        self.patch_variant = settings.get("patch_variant")
        self.emu_version = select_variant(
            self.patch_variant, configured_emu_version(settings.get("emu_version"))
        ).version
        webif = settings.get("webif_styles")
        self.patch_style_settings = deepcopy(webif.get("settings")) if isinstance(webif, dict) else None
        self.LANG = getattr(gui, "LANG", "de")
        self.info_text = self.progress_bar = None
        self.last_error = ""
        self.stdout_redir = getattr(gui, "stdout_redir", None)
        # Snapshot on the GUI thread. A selection made during the build is
        # for the next job, never a request to change a running checkout.
        self.initial = {name: getattr(gui, name, None) for name in (
            "EMUREPO", "selected_emu_repo_url", "selected_emu_repo_branch",
            "selected_emu_commit", "selected_emu_commit_repo_url",
            "selected_emu_commit_branch", "selected_emu_branch_tip",
            "selected_streamboard_commit", "selected_streamboard_repo_url",
            "selected_streamboard_commit_repo_url",
        )}
        for name, value in self.initial.items():
            setattr(self, name, value)

    def append_info(self, _widget, message, level="info"):
        if level == "error":
            self.last_error = str(message)
        self.log_message.emit(None, str(message), str(level))


class _PatchCreateWorker(QThread):
    done = pyqtSignal(object)
    failed = pyqtSignal(str)

    def __init__(self, gui, create_patch_func, *, git_patch=False, workflow_patch=False):
        super().__init__(gui)
        self.gui = gui
        self.create_patch_func = create_patch_func
        self.bridge = _PatchCreateBridge(gui, git_patch=git_patch, workflow_patch=workflow_patch)
        self.bridge.setParent(self)
        self.finished.connect(self._sync_selection)
        self.bridge.log_message.connect(self._append_log)
        self.bridge.progress_value.connect(self._set_progress)
        self.bridge.progress_text.connect(self._set_progress_text)
        self.bridge.revisions_ready.connect(self._set_revisions)

    def _sync_selection(self):
        # Propagate legacy stale-pin cleanup only if the GUI selection is unchanged.
        initial = self.bridge.initial
        if all(getattr(self.gui, name, None) == value for name, value in initial.items()):
            for name, value in initial.items():
                current = getattr(self.bridge, name)
                if value != current:
                    setattr(self.gui, name, current)

    def _set_revisions(self, stream, emu):
        self.gui.display_streamboard_commit = stream
        self.gui.display_emu_commit = emu
        refresh = getattr(self.gui, "update_revision_button_labels", None)
        if callable(refresh):
            refresh()

    def localized(self, text):
        return translated_patch_line(text, self.bridge.LANG, getattr(self.gui, "LANG", self.bridge.LANG))

    def _append_log(self, _unused, message, level):
        if getattr(self.bridge, "verified_build", False) or self.bridge.patch_variant:
            message = self.localized(message)
        try:
            self.gui.append_info(getattr(self.gui, "info_text", None), message, level)
        except Exception:
            try:
                self.gui.info_text.append(message)
            except Exception:
                pass

    def _set_progress(self, value):
        try:
            self.gui.progress_bar.setValue(value)
        except Exception:
            pass

    def _set_progress_text(self, value):
        self.last_format = value
        self.refresh_progress_language()

    def refresh_progress_language(self):
        value = getattr(self, "last_format", None)
        if value is not None:
            if getattr(self.bridge, "verified_build", False):
                patch_progress_text(self.gui.progress_bar, self.localized(value))
            else:
                self.gui.progress_bar.setFormat(value)

    def run(self):
        try:
            def progress(value=None, text=None):
                if value is not None:
                    self.bridge.progress_value.emit(
                        max(0, min(100, int(value)))
                    )
                if text is not None:
                    self.bridge.progress_text.emit(str(text))

            result = self.create_patch_func(self.bridge, None, progress)
            self.done.emit(result)

        except Exception as exc:
            import traceback
            traceback.print_exc()
            self.failed.emit(str(exc))





class ResponsiveGridReflow(QObject):
    """Reflow a grid of existing buttons whenever its container is resized."""

    def __init__(self, container, layout, min_item_width=205, parent=None):
        super().__init__(parent or container)
        self.container = container
        self.layout = layout
        self.min_item_width = min_item_width
        self._queued = False
        self._last_columns = 0
        container.installEventFilter(self)
        QTimer.singleShot(0, self.reflow)

    def eventFilter(self, obj, event):
        if obj is self.container and event.type() == QEvent.Type.Resize:
            if not self._queued:
                self._queued = True
                QTimer.singleShot(0, self._run_queued_reflow)
        return super().eventFilter(obj, event)

    def _run_queued_reflow(self):
        self._queued = False
        self.reflow()

    def reflow(self):
        if self.container is None or self.layout is None:
            return

        widgets = []
        while self.layout.count():
            item = self.layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widgets.append(widget)

        if not widgets:
            return

        pinned_widgets = [
            widget for widget in widgets
            if widget.property("pin_right")
        ]
        widgets = [
            widget for widget in widgets
            if not widget.property("pin_right")
        ]
        column_widgets = widgets + pinned_widgets

        width = max(1, self.container.contentsRect().width())
        margins = self.layout.contentsMargins()
        spacing = max(0, self.layout.horizontalSpacing())
        available_width = max(
            1, width - margins.left() - margins.right()
        )

        if self.container.objectName() == "patchBuildPanel":
            # Natürliche Buttonbreiten berücksichtigen und maximal
            # zehn gleichmäßig ausgerichtete Spalten verwenden.
            columns = 1
            max_columns = min(10, len(column_widgets))

            for candidate in range(1, max_columns + 1):
                column_widths = [0] * candidate

                for index, widget in enumerate(column_widgets):
                    col = index % candidate
                    button_width = max(
                        widget.sizeHint().width(),
                        widget.minimumSizeHint().width(),
                        widget.minimumWidth(),
                        widget.minimumSize().width(),
                    )
                    column_widths[col] = max(
                        column_widths[col], button_width
                    )

                required_width = (
                    sum(column_widths)
                    + spacing * (candidate - 1)
                )

                if required_width <= available_width:
                    columns = candidate
                else:
                    break
        else:
            columns = max(
                1,
                (width + spacing)
                // (self.min_item_width + spacing)
            )

        for index, widget in enumerate(widgets):
            self.layout.addWidget(
                widget,
                index // columns,
                index % columns,
            )

        # Markierte Buttons kommen in der letzten Zeile ganz nach rechts.
        for widget in pinned_widgets:
            self.layout.addWidget(
                widget,
                len(widgets) // columns,
                columns - 1,
                Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
            )

        for col in range(max(columns, self._last_columns)):
            self.layout.setColumnStretch(
                col, 1 if col < columns else 0
            )
            self.layout.setColumnMinimumWidth(col, 0)

        self._last_columns = columns

        if ui_debug_enabled() and self.container.objectName() == "patchBuildPanel":
            print(f"[PATCH GRID] Spalten: {columns}", flush=True)
            for index in range(self.layout.count()):
                item = self.layout.itemAt(index)
                widget = item.widget()
                if widget is not None:
                    row, col, row_span, col_span = self.layout.getItemPosition(index)
                    print(
                        f"[PATCH GRID] {widget.text()!r}: "
                        f"Zeile {row + 1}, Spalte {col + 1}, "
                        f"pin_right={widget.property('pin_right')}",
                        flush=True,
                    )


class ButtonClickSoundFilter(QObject):
    """Spielt beim Mausklick auf einen Button den Klickton ab."""

    def __init__(self, sound_manager, parent=None):
        super().__init__(parent)
        self.sound_manager = sound_manager

    def eventFilter(self, obj, event):
        try:
            if (
                event.type() == QEvent.Type.MouseButtonPress
                and isinstance(obj, QAbstractButton)
                and obj.isEnabled()
                and self.sound_manager
                and self.sound_manager.enabled
            ):
                sound = getattr(self.sound_manager, "click_sound", None)
                if sound is not None:
                    sound.play()
        except Exception as e:
            print(f"[WARN] Button-Klicksound fehlgeschlagen: {e}")

        return super().eventFilter(obj, event)

from PyQt6.QtCore import QObject, QTimer, QUrl, Qt
from PyQt6.QtMultimedia import QSoundEffect


class SystemSoundManager(QObject):
    """Einheitlicher, dateibasierter Soundmanager für Windows und Linux.

    Alle Sounds werden als PCM-WAV erzeugt und über Qt Multimedia abgespielt.
    Dadurch hängen normale UI-Sounds nicht von Windows-Soundaliasen oder
    Linux-spezifischen OGA-Dateien/Playern ab.
    """

    def __init__(self, parent=None, volume=0.25):
        super().__init__(parent)
        self.enabled = True
        self.volume = self._clamp_volume(volume)
        self._temp_dir = tempfile.mkdtemp(prefix="oscam_sounds_")
        self._effects = {}
        self._closed = False

        # Tonfolgen: (Frequenz, Dauer in ms); None erzeugt eine kurze Pause.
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
        for name, pattern in patterns.items():
            self._effects[name] = self._create_effect(name, pattern)

        # Rückwärtskompatible Attribute, die an anderen Stellen direkt
        # verwendet werden (z. B. success_sound.play()).
        self.start_sound = self._effects["start"]
        self.success_sound = self._effects["success"]
        self.revision_sound = self._effects["revision"]
        self.exit_sound = self._effects["exit"]
        self.click_sound = self._effects["click"]

        self.revision_timer = QTimer(self)
        self.revision_timer.setTimerType(Qt.TimerType.PreciseTimer)
        self.revision_timer.setInterval(1200)
        self.revision_timer.timeout.connect(self.play_revision)

    @staticmethod
    def _clamp_volume(volume):
        try:
            return max(0.0, min(1.0, float(volume)))
        except (TypeError, ValueError):
            return 0.25

    def _write_tone(self, path, pattern):
        """Schreibt 16-bit-PCM-WAV mit kurzen Fade-ins/-outs."""
        sample_rate = 22050
        frames = bytearray()
        for frequency, duration_ms in pattern:
            count = max(1, int(sample_rate * duration_ms / 1000))
            if frequency is None:
                frames.extend(b"\x00\x00" * count)
                continue
            for i in range(count):
                fade_in = min(1.0, i / max(1, int(sample_rate * 0.008)))
                fade_out = min(1.0, (count - 1 - i) / max(1, int(sample_rate * 0.012)))
                envelope = max(0.0, min(fade_in, fade_out))
                sample = int(6500 * envelope * math.sin(2 * math.pi * frequency * i / sample_rate))
                frames.extend(struct.pack("<h", sample))
            frames.extend(b"\x00\x00" * int(sample_rate * 0.018))
        with wave.open(path, "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(sample_rate)
            wav.writeframes(frames)


    def _create_effect(self, name, pattern):
        path = os.path.join(self._temp_dir, f"{name}.wav")
        self._write_tone(path, pattern)

        effect = QSoundEffect(self)
        effect.setSource(QUrl.fromLocalFile(path))

        # Klickton lauter als die übrigen UI-Sounds.
        volume = min(1.0, self.volume * 2.0) if name == "click" else self.volume
        effect.setVolume(volume)

        effect.statusChanged.connect(
            lambda e=effect, n=name: self._log_effect_status(n, e)
        )
        return effect


    @staticmethod
    def _log_effect_status(name, effect):
        # Debug-Ausgabe nur bei Ladefehlern; kein Log-Spam beim normalen Betrieb.
        try:
            if effect.status() == QSoundEffect.Status.Error:
                print(f"[SOUND] Sound '{name}' konnte nicht geladen werden.")
        except Exception:
            pass

    def set_enabled(self, enabled):
        self.enabled = bool(enabled)
        if not self.enabled:
            self.stop_revision_blink_sound()
            for effect in self._effects.values():
                try:
                    effect.stop()
                except Exception:
                    pass

    def set_volume(self, volume):
        self.volume = self._clamp_volume(volume)
        for effect in self._effects.values():
            effect.setVolume(self.volume)

    def play(self, name):
        """Spielt einen benannten Sound; unbekannte Namen werden ignoriert."""
        if not self.enabled or self._closed:
            return False
        effect = self._effects.get(str(name).lower())
        if effect is None:
            return False
        try:
            effect.stop()
            effect.play()
            return True
        except Exception as exc:
            print(f"[SOUND] Abspielen von '{name}' fehlgeschlagen: {exc}")
            return False

    def play_start(self): return self.play("start")
    def play_success(self): return self.play("success")
    def play_revision(self): return self.play("revision")
    def play_error(self): return self.play("error")
    def play_info(self): return self.play("info")
    def play_warning(self): return self.play("warning")
    def play_login(self): return self.play("login")
    def play_logout(self): return self.play("logout")

    def play_legacy_name(self, filename):
        """Übersetzt bisherige Freedesktop-Dateinamen in portable Sounds."""
        name = os.path.basename(str(filename)).lower()
        if any(word in name for word in ("error", "failed", "failure")):
            return self.play_error()
        if "warning" in name or "exclamation" in name:
            return self.play_warning()
        if "login" in name or "service-start" in name:
            return self.play_login()
        if "logout" in name or "service-stop" in name:
            return self.play_logout()
        if "complete" in name or "success" in name:
            return self.play_success()
        if "information" in name or "asterisk" in name:
            return self.play_info()
        if "button" in name or "click" in name:
            return self.play("click")
        return self.play_info()

    def start_revision_blink_sound(self):
        # Der Ton wird beim Blink-Ereignis direkt ausgelöst, nicht per Timer.
        self.revision_timer.stop()

    def stop_revision_blink_sound(self):
        self.revision_timer.stop()

    def shutdown(self):
        if self._closed:
            return
        self._closed = True
        self.revision_timer.stop()
        for effect in self._effects.values():
            try:
                effect.stop()
            except Exception:
                pass
        try:
            import shutil
            shutil.rmtree(self._temp_dir, ignore_errors=True)
        except Exception:
            pass




def patch_description(texts, variant, settings):
    if variant not in PATCH_CHOICES:
        return texts["choice_title"]
    label = texts["choice_base"] if variant == "standard" else "Speedy EMU " + variant[-3:]
    custom = VARIANTS[variant].custom_design(settings)
    return label + " · " + texts["choice_design" if custom else "choice_original"]


def patch_selection(owner, config_path):
    """Persist variant and style together, preserving concurrent profile edits."""
    from PyQt6.QtWidgets import (QCheckBox, QDialog, QDialogButtonBox, QFileDialog,
                                 QLabel, QMessageBox, QPushButton, QRadioButton, QVBoxLayout)
    from application_services import ConfigStore
    from platform_services import default_build_paths, PlatformServiceError
    from webif_style_patch import selected_patch_style, StyleError

    store = ConfigStore(config_path)
    try:
        config = store.read(default=default_build_paths())
        fingerprint = store.fingerprint_of(config)
        section = config.get("webif_styles", {})
        settings = section.get("settings", {})
        style = settings.get("style", {"kind": "original"})
        if not isinstance(style, dict):
            raise ValueError
    except (AttributeError, OSError, RuntimeError, TypeError, ValueError, PlatformServiceError):
        QMessageBox.warning(owner, owner.TEXT["choice_title"], owner.TEXT["choice_invalid"])
        return False

    dlg = QDialog(owner)
    dlg.setMinimumWidth(530)
    layout = QVBoxLayout(dlg)
    from PyQt6.QtWidgets import QButtonGroup
    group = QButtonGroup(dlg)
    radios = {}
    explanations = {}
    def note():
        label = QLabel()
        label.setTextFormat(Qt.TextFormat.PlainText)
        label.setWordWrap(True)
        layout.addWidget(label)
        return label

    for key in PATCH_CHOICES:
        radios[key] = QRadioButton()
        radios[key].setObjectName(key)
        group.addButton(radios[key])
        layout.addWidget(radios[key])
        explanations[key] = note()
    initial = config.get("patch_variant")
    if initial not in PATCH_CHOICES:
        initial = "standard"
    radios[initial].setChecked(True)
    common = note()
    tiger = note()
    design = QCheckBox()
    layout.addWidget(design)
    design.setChecked(settings.get("patch_design") is True)
    browse = QPushButton()
    layout.addWidget(browse)
    filename = note()
    summary = note()
    buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
    layout.addWidget(buttons)
    save = buttons.button(QDialogButtonBox.StandardButton.Save)
    cancel = buttons.button(QDialogButtonBox.StandardButton.Cancel)

    def selected():
        return next(key for key, radio in radios.items() if radio.isChecked())

    def render():
        t = owner.TEXT
        dlg.setWindowTitle(t["choice_title"])
        for key, radio in radios.items():
            radio.setText(t["choice_base"] if key == "standard" else "Speedy EMU " + key[-3:])
            description = t["choice_" + key.removeprefix("speedy-")]
            explanations[key].setText(description)
            radio.setToolTip(description + "\n" + t["choice_difference"])
        common.setText(t["choice_common"])
        common.setToolTip(t["choice_difference"])
        tiger.setText(t["choice_tiger"])
        speedy = VARIANTS[selected()].supports_css
        design.setEnabled(speedy)
        design.setText(t["choice_design"])
        design.setToolTip(t["choice_design_tip"])
        browse.setText(t["choice_browse"])
        browse.setToolTip(t["choice_design_tip"])
        browse.setVisible(speedy and design.isChecked())
        filename.setText(str(style.get("path") or t["choice_css_missing"]))
        filename.setVisible(speedy and design.isChecked())
        summary.setText(patch_description(t, selected(), {"patch_design": design.isChecked()}))
        save.setText(t["choice_save"])
        cancel.setText(t["cancel_button"])

    def choose_css():
        nonlocal style
        path, _ = QFileDialog.getOpenFileName(dlg, owner.TEXT["choice_browse"], "", "*.css")
        if path:
            style = {"kind": "local", "path": path}
            render()

    def commit():
        t = owner.TEXT
        # This dialog may have opened after another window changed AutoFix.
        # Use the same profile snapshot that the locked save checks below.
        try:
            auto_fix = read_auto_fix(config, owner.current_config)
        except ValueError:
            QMessageBox.warning(dlg, t["choice_title"], t["choice_invalid_auto"])
            return
        variant = selected()
        custom = VARIANTS[variant].supports_css and design.isChecked()
        new_settings = dict(settings, patch_design=custom)
        if custom:
            new_settings["style"] = style
            try:
                if style.get("kind") == "github":
                    if not isinstance(style.get("path"), str) or not style["path"]:
                        raise ValueError
                elif selected_patch_style(new_settings) is None:
                    raise ValueError
            except (OSError, ValueError, StyleError):
                QMessageBox.warning(dlg, t["choice_title"], t["choice_css_missing"])
                return
        confirm = QMessageBox(dlg)
        confirm.setWindowTitle(t["choice_title"])
        confirm.setText(t["choice_confirm"])
        confirm.setInformativeText(summary.text() + "\n" + explanations[variant].text())
        accept = confirm.addButton(t["choice_save"], QMessageBox.ButtonRole.AcceptRole)
        back = confirm.addButton(t["cancel_button"], QMessageBox.ButtonRole.RejectRole)
        confirm.setDefaultButton(back)
        confirm.exec()
        if confirm.clickedButton() != accept:
            return
        updates = dict(patch_variant=variant, emu_version=VARIANTS[variant].version,
                       webif_styles=dict(section, settings=new_settings))
        try:
            store.update_if_fingerprint(updates, fingerprint, preserve_keys=())
        except (OSError, RuntimeError, ValueError, PlatformServiceError):
            QMessageBox.warning(dlg, t["choice_title"], t["emu_version_save_error"])
            return
        # Only refresh the in-memory job settings after a successful save.
        # Do not write automation preferences from the variant dialog.
        for profile in (owner.current_config, getattr(owner, "cfg", None)):
            if isinstance(profile, dict):
                profile.update(updates, patch_auto_fix=auto_fix)
        owner.update_emu_version_button()
        owner.append_info(owner.info_text, t["choice_selected"] + " · " + summary.text(), "info")
        dlg.accept()

    def switched(checked):
        if checked:
            if not VARIANTS[selected()].supports_css:
                design.setChecked(False)
            render()

    for radio in radios.values():
        radio.toggled.connect(switched)
    if not VARIANTS[initial].supports_css:
        design.setChecked(False)
    design.toggled.connect(render)
    browse.clicked.connect(choose_css)
    buttons.accepted.connect(commit)
    buttons.rejected.connect(dlg.reject)
    owner._refresh_patch_dialog = render
    try:
        render()
        return dlg.exec() == QDialog.DialogCode.Accepted
    finally:
        owner._refresh_patch_dialog = None
        dlg.deleteLater()
