"""GitHub release notes for the desktop update prompt."""
import re

import requests
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QDialog, QDialogButtonBox, QLabel, QPlainTextEdit, QVBoxLayout


CHANGELOG_BASE_URL = (
    "https://raw.githubusercontent.com/speedy005/oscam_patch_manager_new/"
    "refs/heads/master/"
)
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


def release_notes(markdown, version):
    """Select the exact version's section, including subordinate headings."""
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
        return "\n".join(lines[start + 1:end]).strip()
    return ""


def _fetch_release_notes(version, filename):
    try:
        with requests.get(
            CHANGELOG_BASE_URL + filename, params={"version": version},
            headers={"Cache-Control": "no-cache"}, timeout=(2, 2), stream=True,
        ) as response:
            response.raise_for_status()
            content = bytearray()
            for chunk in response.iter_content(chunk_size=16384):
                content.extend(chunk)
                if len(content) > MAX_CHANGELOG_BYTES:
                    return ""
        return release_notes(content.decode("utf-8-sig"), version)
    except (requests.RequestException, UnicodeError):
        return ""


def fetch_release_notes(version, language="en"):
    lang = str(language).strip().lower()[:2]
    suffix = "el" if lang in {"gr", "el"} else lang
    if suffix in {"de", "it", "el", "pl", "tr"}:
        notes = _fetch_release_notes(version, f"CHANGELOG.{suffix}.md")
        if notes:
            return notes
    return _fetch_release_notes(version, "CHANGELOG.md")


def confirm_update(parent, version, title, summary):
    lang = str(getattr(parent, "LANG", "de")).strip().lower()[:2]
    now, later, heading, unavailable = TEXT.get("gr" if lang == "el" else lang, TEXT["en"])
    notes = fetch_release_notes(version, lang)
    dialog = QDialog(parent)
    dialog.setWindowTitle(title)
    dialog.resize(640, 430)
    layout = QVBoxLayout(dialog)
    label = QLabel(summary, dialog)
    label.setTextFormat(Qt.TextFormat.PlainText)
    label.setWordWrap(True)
    layout.addWidget(label)
    caption = QLabel(heading.format(version=version), dialog)
    caption.setTextFormat(Qt.TextFormat.PlainText)
    layout.addWidget(caption)
    details = QPlainTextEdit(dialog)
    details.setReadOnly(True)
    details.setAccessibleName(caption.text())
    details.setPlainText(notes or unavailable)
    layout.addWidget(details, 1)
    buttons = QDialogButtonBox(dialog)
    install = buttons.addButton(now, QDialogButtonBox.ButtonRole.AcceptRole)
    postpone = buttons.addButton(later, QDialogButtonBox.ButtonRole.RejectRole)
    buttons.accepted.connect(dialog.accept)
    buttons.rejected.connect(dialog.reject)
    layout.addWidget(buttons)
    install.setAutoDefault(False)
    postpone.setDefault(True)
    postpone.setFocus()
    return dialog.exec() == QDialog.DialogCode.Accepted
