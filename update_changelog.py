"""GitHub release notes for the desktop update prompt."""
from codecs import getincrementaldecoder
from urllib.parse import quote
import re

import requests
from PyQt6.QtCore import QSize, QObject, QRunnable, QThreadPool, Qt, pyqtSignal
from PyQt6.QtGui import QTextOption
from PyQt6.QtWidgets import QDialog, QDialogButtonBox, QLabel, QPlainTextEdit, QVBoxLayout


CHANGELOG_BASE_URL = "https://raw.githubusercontent.com/speedy005/oscam_patch_manager_new/"
MAX_CHANGELOG_BYTES = 512 * 1024
HEADING = re.compile(r"^ {0,3}(#{1,6})[ \t]+(.+?)\s*$")
RELEASE = re.compile(
    r"^(?:OSCam Patch[- ]Manager\s+|(?:Version|Release)\s+)?"
    r"\[?v?(\d+(?:\.\d+){1,3}(?:[-+][\w.-]+)?)\]?(?=$|\s|\()",
    re.IGNORECASE,
)
TEXT = {
    "es": ("Actualizar ahora", "Más tarde", "Cambios en la versión {version}", "No hay registro de cambios."),
    "pt": ("Atualizar agora", "Mais tarde", "Alterações da versão {version}", "Sem registo de alterações."),
    "de": ("Jetzt aktualisieren", "Später", "Änderungen für Version {version}",
           "Für diese Version ist kein Changelog verfügbar."),
    "en": ("Update now", "Later", "Changes in version {version}",
           "No changelog is available for this version."),
    "it": ("Aggiorna ora", "Più tardi", "Modifiche della versione {version}",
           "Il registro delle modifiche non è disponibile per questa versione."),
    "gr": ("Ενημέρωση τώρα", "Αργότερα", "Αλλαγές στην έκδοση {version}",
           "Δεν υπάρχει αρχείο αλλαγών για αυτή την έκδοση."),
    "pl": ("Aktualizuj teraz", "Później", "Zmiany w wersji {version}",
           "Lista zmian dla tej wersji jest niedostępna."),
    "tr": ("Şimdi güncelle", "Daha sonra", "{version} sürümündeki değişiklikler",
           "Bu sürüm için değişiklik günlüğü yok."),
}


def _release_section(markdown, version):
    """Return exact release notes and whether a following section closed them."""
    expected = str(version).strip().lower().removeprefix("v")
    lines = markdown.splitlines()
    headings = [(index, match) for index, line in enumerate(lines)
                if (match := HEADING.match(line))]
    for position, (start, heading) in enumerate(headings):
        release = RELEASE.match(heading[2])
        if release is None or release[1].lower() != expected:
            continue
        end = len(lines)
        for index, following in headings[position + 1:]:
            title = following[2]
            if (len(following[1]) <= len(heading[1]) or RELEASE.match(title)
                    or title.lower().startswith(("[unreleased]", "unreleased"))):
                end = index
                break
        notes = "\n".join(lines[start + 1:end]).strip()
        notes = re.sub(r"(?:\n|^)---[ \t]*\Z", "", notes).rstrip()
        return notes, end != len(lines)
    return "", False


def release_notes(markdown, version):
    """Select the exact version, including subordinate headings."""
    return _release_section(markdown, version)[0]


def _fetch_release_notes(version, filename, ref):
    decoder = getincrementaldecoder("utf-8-sig")()
    url = CHANGELOG_BASE_URL + f"{ref}/{filename}"
    try:
        with requests.get(
            url, params={"version": version},
            headers={"Cache-Control": "no-cache"}, timeout=(2, 2), stream=True,
        ) as response:
            response.raise_for_status()
            size = 0
            text = ""
            for chunk in response.iter_content(chunk_size=16384):
                remaining = MAX_CHANGELOG_BYTES - size
                if remaining <= 0:
                    return ""
                text += decoder.decode(chunk[:remaining])
                size += min(remaining, len(chunk))
                # Don't require downloading the entire history to read the
                # latest entry. Wait for a complete next heading.
                boundary = text.rfind("\n")
                if boundary >= 0:
                    notes, closed = _release_section(text[:boundary + 1], version)
                    if closed:
                        return notes
                if len(chunk) > remaining:
                    return ""
        return release_notes(text + decoder.decode(b"", final=True), version)
    except (requests.RequestException, UnicodeError):
        return ""


def fetch_release_notes(version, language="en"):
    lang = str(language).strip().lower()[:2]
    suffix = "el" if lang in {"gr", "el"} else lang
    number = str(version).strip().lower().removeprefix("v")
    if not re.fullmatch(r"\d+(?:\.\d+){1,3}(?:[-+][\w.-]+)?", number):
        return ""
    filenames = [f"CHANGELOG.{suffix}.md"] if suffix in {"de", "it", "el", "pl", "tr", "es", "pt"} else []
    filenames.append("CHANGELOG.md")
    refs = ("refs/tags/" + quote("v" + number, safe=""), "refs/heads/master")
    for filename in filenames:
        for ref in refs:
            notes = _fetch_release_notes(number, filename, ref)
            if notes:
                return notes
    return ""


class _NotesResult(QObject):
    ready = pyqtSignal(str)


class _FetchNotes(QRunnable):
    def __init__(self, version, language, unavailable):
        super().__init__()
        self.version = version
        self.language = language
        self.unavailable = unavailable
        self.result = _NotesResult()

    def run(self):
        notes = fetch_release_notes(self.version, self.language)
        self.result.ready.emit(notes or self.unavailable)


from gui_screen_fit import ScreenDialog, usable_size


class UpdateDialog(ScreenDialog):
    def __init__(self, parent, *, log=False):
        super().__init__(parent)
        self._settings = getattr(parent, "_window_settings", None)
        self._size_key = "window/install_log_size" if log else "window/update_prompt_size"
        self.finished.connect(self._save_size)
        from button_icons import button_icon
        from themes import DIFF_COLORS
        from PyQt6.QtGui import QColor
        self.setWindowIcon(button_icon("download"))
        self.setObjectName("releasePanel")
        selector = getattr(parent, "color_box", None)
        def apply_style(name):
            palette = DIFF_COLORS.get(name, DIFF_COLORS["Classics"])
            bg = QColor(palette["window_bg"])
            ink = "#101827" if bg.lightness() > 148 else "#f5f8ff"
            panel = bg.darker(108) if bg.lightness() > 148 else bg.lighter(126)
            track, accent = progress_colors(palette)
            action_text = "#101827" if QColor(accent).lightness() > 148 else "#ffffff"
            small = self.screen().availableGeometry().height() < 480
            factor = getattr(getattr(parent, "interface_scale", None), "percent", 100)/100
            size = max(8, min(10 if small else 16, round(10*factor)))
            pad = 3 if small else 6
            self.setStyleSheet(f"""
                QDialog#releasePanel {{ background: {bg.name()}; }}
                QLabel {{ color:{ink}; font-size:{size}pt; }}
                QLabel#releaseTitle {{ font-weight:700; font-size:{size+1}pt; border-left:4px solid {accent}; padding-left:8px; }}
                QPlainTextEdit {{ background:{panel.name()}; color:{ink}; border:1px solid #8091a6;
                    border-radius:8px; padding:{pad}px; font-size:{size}pt; selection-background-color:{accent};
                    selection-color:{action_text}; }}
                QPushButton {{ color:{ink}; background:{panel.name()}; font-weight:600;
                    border:1px solid #8091a6; border-radius:6px; padding:{pad}px {pad+4}px; }}
                QPushButton#installUpdate {{ background:{accent}; color:{action_text}; }}
                QPushButton:hover, QPushButton:focus {{ border:2px solid {ink}; padding:{pad-1}px {pad+3}px; }}
            """)
        apply_style(selector.currentText() if selector is not None else "Classics")
        if selector is not None:
            connection = selector.currentTextChanged.connect(apply_style)
            self.destroyed.connect(lambda *_: QObject.disconnect(connection))


    def _save_size(self, *_):
        if self._settings is not None:
            size = self.normalGeometry().size() if self.isMaximized() else self.size()
            if size.isValid():
                self._settings.setValue(self._size_key, size)
                self._settings.sync()

    def fit_screen(self, center=False):
        if self.screen() and not (self.isMaximized() or self.isFullScreen() or self.isMinimized()):
            area = self.screen().availableGeometry()
            if area != getattr(self, "_last_area", None):
                self._last_area = area
                size = QSize(min(650, round(area.width() * .58)), min(450, round(area.height() * .62)))
                if self._settings is not None:
                    saved = self._settings.value(self._size_key)
                    if isinstance(saved, QSize) and saved.width()>=320 and saved.height()>=180:
                        size = saved
                self.resize(size.boundedTo(usable_size(area)))
                center = True
        super().fit_screen(center)


def confirm_update(parent, version, title, summary):
    lang = str(getattr(parent, "LANG", "de")).strip().lower()[:2]
    now, later, heading, unavailable = TEXT.get("gr" if lang == "el" else lang, TEXT["en"])
    dialog = UpdateDialog(parent)
    dialog.setWindowTitle(title)
    dialog.setWindowFlag(Qt.WindowType.WindowMaximizeButtonHint, True)
    dialog.setSizeGripEnabled(True)
    # Qt uses logical pixels. ScreenDialog centers and bounds the frame on show.
    layout = QVBoxLayout(dialog)
    layout.setSpacing(6)
    label = QLabel(summary, dialog)
    label.setTextFormat(Qt.TextFormat.PlainText)
    label.setWordWrap(True)
    caption = QLabel(heading.format(version=version), dialog)
    caption.setTextFormat(Qt.TextFormat.PlainText)
    caption.setWordWrap(True)
    caption.setObjectName("releaseTitle")
    layout.addWidget(caption)
    layout.addWidget(label)
    details = QPlainTextEdit(dialog)
    details.setReadOnly(True)
    details.setLineWrapMode(QPlainTextEdit.LineWrapMode.WidgetWidth)
    details.setWordWrapMode(QTextOption.WrapMode.WrapAtWordBoundaryOrAnywhere)
    details.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
    details.setMinimumHeight(2 * details.fontMetrics().lineSpacing() + 16)
    details.setAccessibleName(caption.text())
    job = _FetchNotes(version, lang, unavailable)
    job.result.ready.connect(details.setPlainText, Qt.ConnectionType.QueuedConnection)
    QThreadPool.globalInstance().start(job)
    layout.addWidget(details, 1)
    buttons = QDialogButtonBox(dialog)
    install = buttons.addButton(now, QDialogButtonBox.ButtonRole.AcceptRole)
    postpone = buttons.addButton(later, QDialogButtonBox.ButtonRole.RejectRole)
    install.setObjectName("installUpdate")
    buttons.accepted.connect(dialog.accept)
    buttons.rejected.connect(dialog.reject)
    # The action row stays outside the scrolling changelog.
    layout.addWidget(buttons)
    dialog.ensurePolished()
    for button in (install, postpone):
        button.setMinimumSize(button.sizeHint())
    minimum = layout.minimumSize()
    width = max(320, minimum.width())
    dialog.minimum_frame = QSize(width, max(180, minimum.height(), layout.totalHeightForWidth(width)))
    install.setAutoDefault(False)
    postpone.setDefault(True)
    postpone.setFocus()
    return dialog.exec() == QDialog.DialogCode.Accepted


def progress_colors(theme):
    """Prefer a theme accent with at least 3:1 contrast against the track."""
    def rgb(color):
        return tuple(int(color[i:i+2], 16) for i in (1, 3, 5))

    def luminance(color):
        channels = (v / 255 for v in rgb(color))
        linear = (v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in channels)
        return sum(weight * value for weight, value in zip((.2126, .7152, .0722), linear))

    track = theme["window_bg"]
    base = luminance(track) + .05
    fallback = "#0874ce" if base > .25 else "#44caff"
    for color in (theme["hover"], theme["active"], theme["bg"], theme["fg"], fallback):
        value = luminance(color) + .05
        channels = rgb(color)
        if max(channels) - min(channels) >= 24 and max(value, base) >= 3 * min(value, base):
            return track, color
    return track, "#003780" if base > .25 else "#a5ebff"


def installation_window(parent, language, version):
    """Show worker events on the GUI thread without starting a nested event loop."""
    from PyQt6.QtWidgets import QProgressBar
    from release_text import label
    title = label(language, "log")
    dialog = UpdateDialog(parent, log=True)
    dialog.setWindowTitle(f"{title} · {version or 'OSCam'}")
    dialog.setWindowFlag(Qt.WindowType.WindowMaximizeButtonHint, True)
    dialog.setSizeGripEnabled(True)
    layout = QVBoxLayout(dialog)
    progress = QProgressBar(dialog)
    from themes import DIFF_COLORS
    selector = getattr(parent, "color_box", None)

    def apply_palette(name):
        track, fill = progress_colors(DIFF_COLORS.get(name, DIFF_COLORS["Classics"]))
        progress.setStyleSheet(
            f"QProgressBar {{ background-color: {track}; border: 1px solid {fill};"
            " border-radius: 5px; padding: 2px; min-height: 18px; }"
            f"QProgressBar::chunk {{ background-color: {fill}; border-radius: 3px; }}"
        )

    apply_palette(selector.currentText() if selector is not None else "Classics")
    if selector is not None:
        connection = selector.currentTextChanged.connect(apply_palette)
        dialog.destroyed.connect(lambda *_: QObject.disconnect(connection))
    progress.setRange(0, 100)
    progress.setValue(0)
    progress.setTextVisible(False)
    from PyQt6.QtWidgets import QHBoxLayout
    row = QHBoxLayout()
    caption = QLabel(dialog.windowTitle(),dialog)
    caption.setObjectName("releaseTitle")
    caption.setTextFormat(Qt.TextFormat.PlainText)
    caption.setWordWrap(True)
    row.addWidget(caption,1)
    percent = QLabel("0 %", dialog)
    percent.setObjectName("releaseTitle")
    row.addWidget(percent)
    layout.addLayout(row)
    progress.setAccessibleName(title)
    layout.addWidget(progress)
    log = QPlainTextEdit(dialog)
    log.setReadOnly(True)
    log.setAccessibleName(title)
    log.setMaximumBlockCount(3000)
    layout.addWidget(log, 1)

    def advance(value):
        progress.setValue(value)
        percent.setText(f"{value} %")

    dialog.advance = advance
    dialog.append_event = log.appendPlainText
    dialog.show()
    return dialog
