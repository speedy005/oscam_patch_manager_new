"""Placement of the two ordinary audio status lines in the live console."""

FOOTER_MARKER = 'id="opm-system-check-complete"'
PALETTE = {
    "revision": ("#55DDF2", "#80EBA6"),
    "click": ("#FFD166", "#80EBA6"),
}
STATUS_FONT_PT = 14


class SoundConsoleStatus:
    """Buffer actual audio reports until the current system-check footer exists."""

    def __init__(self, editor):
        self.editor = editor
        self.waiting = True
        self.pending = set()
        self.reported = set()
        self.backends = {}
        self.anchor = None
        self.placed = {}

    def begin_check(self):
        self.waiting = True
        self.anchor = None
        self.placed.clear()

    def mark_footer(self, cursor):
        # The completion fragment is one explicit paragraph. Ignore a trailing
        # empty block, should Qt create one when inserting the HTML fragment.
        block = cursor.block()
        if block.isValid() and not block.text().strip():
            block = block.previous()
        if block.isValid() and block.text().strip():
            self.anchor = (block, block.text())
        self.finish_check()

    def finish_check(self):
        # On cancellation/error there may be no successful footer. Do not
        # invent one or leave real reports buffered forever.
        self.waiting = False
        self._flush()

    def receive(self, name, backend):
        if name not in PALETTE or backend not in ("Qt Multimedia", "Windows WAV"):
            return False
        if name not in self.reported:
            self.backends[name] = backend
            self.reported.add(name)
            self.pending.add(name)
            if not self.waiting:
                self._flush()
        return True

    @staticmethod
    def _valid(anchor):
        if anchor is None:
            return False
        block, text = anchor
        try:
            return block.isValid() and block.text() == text
        except RuntimeError:
            return False

    def _flush(self):
        for name in PALETTE:
            if name not in self.pending:
                continue
            anchor = self.anchor
            if name == "click" and self._valid(anchor):
                revision_anchor = self.placed.get("revision")
                if self._valid(revision_anchor):
                    anchor = revision_anchor
            self.placed[name] = self._insert(name, anchor)
            self.pending.remove(name)

    def _insert(self, name, anchor):
        from PyQt6.QtCore import Qt
        from PyQt6.QtGui import QColor, QTextBlockFormat, QTextCharFormat, QTextCursor

        if self._valid(anchor):
            cursor = QTextCursor(anchor[0])
            cursor.movePosition(QTextCursor.MoveOperation.EndOfBlock)
        else:
            # The user may have cleared/trimmed the console. Never recreate
            # old output; place the real first-time report at the current end.
            cursor = QTextCursor(self.editor.document())
            cursor.movePosition(QTextCursor.MoveOperation.End)

        block_format = QTextBlockFormat()
        block_format.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        block_format.setTopMargin(1)
        block_format.setBottomMargin(1)
        name_color, backend_color = PALETTE[name]
        fmt = QTextCharFormat()
        fmt.setFontPointSize(STATUS_FONT_PT)
        fmt.setForeground(QColor(name_color))

        if cursor.atBlockStart() and not cursor.block().text():
            cursor.setBlockFormat(block_format)
        else:
            cursor.insertBlock(block_format, fmt)
        cursor.insertText(f"[SOUND] {name}: ", fmt)
        fmt.setForeground(QColor(backend_color))
        cursor.insertText(self.backends[name], fmt)
        block = cursor.block()
        # At the document end leave a neutral paragraph for subsequent
        # logging, so the smaller centered sound format cannot leak into it.
        if cursor.atEnd():
            cursor.insertBlock(QTextBlockFormat(), QTextCharFormat())
            self.editor._in_log_stream = False
        return block, block.text()
