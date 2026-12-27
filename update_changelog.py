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
    filenames = [f"CHANGELOG.{suffix}.md"] if suffix in {"de", "it", "el", "pl", "tr"} else []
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


def confirm_update(parent, version, title, summary):
    lang = str(getattr(parent, "LANG", "de")).strip().lower()[:2]
    now, later, heading, unavailable = TEXT.get("gr" if lang == "el" else lang, TEXT["en"])
    from gui_screen_fit import ScreenDialog
    dialog = ScreenDialog(parent)
    dialog.setWindowTitle(title)
    dialog.setWindowFlag(Qt.WindowType.WindowMaximizeButtonHint, True)
    dialog.setSizeGripEnabled(True)
    # Qt uses logical pixels. ScreenDialog centers and bounds the frame on show.
    dialog.resize(800, 600)
    layout = QVBoxLayout(dialog)
    label = QLabel(summary, dialog)
    label.setTextFormat(Qt.TextFormat.PlainText)
    label.setWordWrap(True)
    layout.addWidget(label)
    caption = QLabel(heading.format(version=version), dialog)
    caption.setTextFormat(Qt.TextFormat.PlainText)
    caption.setWordWrap(True)
    layout.addWidget(caption)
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
