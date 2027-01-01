"""Live console shared by worker output, dialogs and progress notifications."""
from html import escape, unescape
import re
from PyQt6.QtCore import QEvent, QTimer
from PyQt6.QtGui import QTextCursor, QTextDocumentFragment, QTextOption
from PyQt6.QtWidgets import QApplication, QMessageBox, QTextEdit
from console_privacy import scrub, MASK, console_text

LABELS = {
    "es": ("Progreso", "Falló la comprobación del sistema", "Selección de S3", "Seleccionar carpeta de parches de S3"),
    "pt": ("Progresso", "A verificação do sistema falhou", "Seleção de S3", "Selecionar pasta de patches de S3"),
    "de": ("Fortschritt", "Systemcheck fehlgeschlagen", "S3-Auswahl", "S3-Patchordner auswählen"),
    "en": ("Progress", "System check failed", "S3 selection", "Select S3 patch folder"),
    "it": ("Avanzamento", "Verifica del sistema non riuscita", "Selezione S3", "Seleziona cartella patch S3"),
    "pl": ("Postęp", "Błąd kontroli systemu", "Wybór S3", "Wybierz folder łatek S3"),
    "tr": ("İlerleme", "Sistem denetimi başarısız", "S3 seçimi", "S3 yama klasörünü seçin"),
    "gr": ("Πρόοδος", "Ο έλεγχος συστήματος απέτυχε", "Επιλογή S3", "Επιλογή φακέλου ενημερώσεων S3"),
}


def label(owner, index):
    return LABELS.get(getattr(owner, "LANG", "en"), LABELS["en"])[index]


class LiveConsole(QTextEdit):
    def __init__(self, owner):
        super().__init__(owner)
        self.owner = owner
        self.setReadOnly(True)
        self.setUndoRedoEnabled(False)
        self.setWordWrapMode(QTextOption.WrapMode.WrapAtWordBoundaryOrAnywhere)
        self._follow = True
        self._pending = False
        self._streams = {}
        self._private = set()
        self._hidden = set()
        self._progress = None
        self._queued_value = None
        self.verticalScrollBar().valueChanged.connect(self._scrolled)
        QApplication.instance().installEventFilter(self)

    def mouseReleaseEvent(self, event):
        from PyQt6.QtCore import Qt, QUrl
        from PyQt6.QtGui import QDesktopServices
        if event.button()==Qt.MouseButton.LeftButton and not self.textCursor().hasSelection():
            link = self.anchorAt(event.position().toPoint())
            if link:
                from sync_admin import safe_link
                if safe_link(link):
                    QDesktopServices.openUrl(QUrl(link))
                    event.accept()
                    return
        super().mouseReleaseEvent(event)

    def clean(self, value, rich=False):
        text = str(value)
        config = getattr(self.owner, "current_config", {})
        if not rich:
            return scrub(console_text(scrub(text,config)),config)
        if "&lt;" in text and "<" not in text:
            plain=console_text(scrub(text,config))
            if plain!=text:
                return escape(scrub(plain,config)).replace("\n","<br>")
        if rich and ("<" in text or "&" in text):
            plain = QTextDocumentFragment.fromHtml(text).toPlainText()
            safe = scrub(plain, config)
            if safe != plain or scrub(unescape(text), config) != unescape(text):
                return escape(safe).replace("\n", "<br>")
        return scrub(text, config)

    def stream(self, text, channel):
        # Keep context across writes, including print(label, secret).
        out = []
        for part in str(text).splitlines(True):
            old = self._streams.get(channel, "")
            if "-----BEGIN " in part and "PRIVATE KEY-----" in part:
                self._private.add(channel)
            if channel in self._hidden:
                safe = "\n" if part.endswith("\n") else ""
            elif channel in self._private:
                safe = MASK + ("\n" if part.endswith("\n") else "")
                if "-----END " in part and "PRIVATE KEY-----" in part:
                    self._private.discard(channel)
            else:
                joined = self.clean(old + part)
                safe = joined[len(old):] if joined.startswith(old) else MASK
                if part.endswith("\n") and not safe.endswith("\n"):
                    safe += "\n"
            if MASK in safe:
                self._hidden.add(channel)
            if part.endswith(("\n", "\r")):
                self._hidden.discard(channel)
            out.append(safe)
            self._streams[channel] = "" if part.endswith(("\n", "\r")) else (old + safe)[-512:]
        return "".join(out)

    def _scrolled(self, value):
        self._follow = value >= self.verticalScrollBar().maximum() - 1

    def follow_tail(self):
        if self._follow and not self._pending:
            self._pending = True
            QTimer.singleShot(0, self._tail)

    def _tail(self):
        self._pending = False
        if self._follow and not self.textCursor().hasSelection():
            bar = self.verticalScrollBar()
            bar.setValue(bar.maximum())

    def append_fragment(self, html, *, newline=True, centered=False):
        """Keep the incoming first paragraph independent of preceding output."""
        from PyQt6.QtCore import Qt
        from PyQt6.QtGui import QTextBlockFormat, QTextCharFormat, QTextDocument

        cursor = QTextCursor(self.document())
        cursor.movePosition(QTextCursor.MoveOperation.End)
        if newline and not self.document().isEmpty():
            cursor.insertBlock(QTextBlockFormat(), QTextCharFormat())
        start = cursor.position()
        isolated = cursor.atBlockStart()
        cursor.insertHtml(html)
        # insertHtml merges the first paragraph into the current block. Use
        # Qt's HTML interpretation, including inherited alignment on nested divs.
        if isolated:
            first = QTextCursor(self.document())
            first.setPosition(start)
            fmt = first.blockFormat()
            alignment = Qt.AlignmentFlag.AlignLeft
            if centered:
                alignment = Qt.AlignmentFlag.AlignHCenter
            elif "align" in html.lower():
                source = QTextDocument()
                source.setHtml(html)
                alignment = source.firstBlock().blockFormat().alignment()
            fmt.setAlignment(alignment)
            first.setBlockFormat(fmt)
        self.follow_tail()
        return cursor

    def append(self, text):
        cursor = QTextCursor(self.document())
        cursor.movePosition(QTextCursor.MoveOperation.End)
        if not self.document().isEmpty():
            from PyQt6.QtGui import QTextBlockFormat, QTextCharFormat
            cursor.insertBlock(QTextBlockFormat(), QTextCharFormat())
        text = self.clean(text, rich=True)
        if re.search(r"</?(?:span|b|br|div|p|font|strong|i|a)\b", text, re.I):
            self.append_fragment(text, newline=False)
            return
        else:
            cursor.insertText(self.clean(unescape(text)))
        self.follow_tail()

    def setPlainText(self, text):
        super().setPlainText(self.clean(text))

    def setHtml(self, text):
        super().setHtml(self.clean(text, rich=True))

    def insertHtml(self, text):
        super().insertHtml(self.clean(text, rich=True))

    def queue_progress(self, bar):
        # setValue and setFormat may arrive in either order in the same event.
        if self._queued_value is None:
            QTimer.singleShot(0, self._flush_progress)
        elif self._queued_value[0] != bar.value():
            self.progress(*self._queued_value)
        self._queued_value = bar.value(), bar.text().strip(), bar.maximum()

    def _flush_progress(self):
        if self._queued_value is not None:
            self.progress(*self._queued_value)
            self._queued_value = None

    def progress(self, value, caption, maximum):
        if value <= 0:
            self._progress = None
            return
        if not caption or caption == f"{value}%":
            caption = f"{label(self.owner, 0)} {value}%"
        elif "%" not in caption and maximum == 100:
            caption += f" ({value}%)"
        if caption != self._progress:
            self._progress = caption
            self.owner.append_info(self, caption, "status", centered=True)

    def eventFilter(self, obj, event):
        if event.type() == QEvent.Type.Show and isinstance(obj, QMessageBox):
            parent = obj.parent()
            while parent is not None and parent is not self.owner:
                parent = parent.parent()
            if parent is self.owner:
                levels = {QMessageBox.Icon.Warning: "warning", QMessageBox.Icon.Critical: "error",
                          QMessageBox.Icon.Information: "info"}
                level = levels.get(obj.icon())
                if level:
                    parts = [obj.windowTitle(), obj.text(), obj.informativeText(), obj.detailedText()]
                    msg = "\n".join(p for p in parts if p)
                    if msg and (obj.detailedText() or obj.informativeText() or
                                not self.toPlainText().rstrip().endswith(self.clean(obj.text()))):
                        self.owner.append_info(self, msg, level)
        return super().eventFilter(obj, event)
