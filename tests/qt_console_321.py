"""Offline geometry and translation checks for the live console."""
import os
from pathlib import Path
import sys
from string import Formatter


def check():
    os.environ["QT_QPA_PLATFORM"] = "offscreen"
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from PyQt6.QtWidgets import QApplication, QWidget
    from PyQt6.QtGui import QFont
    from live_console import LiveConsole, LABELS
    from translations import TEXTS
    from gui_scaling import ConsoleScale

    app = QApplication([])
    parent = QWidget()
    editor = LiveConsole(parent)
    editor.setFont(QFont("Consolas", 11))
    editor.setStyleSheet("padding:10px; border:1px solid #24465a;")
    scale = ConsoleScale(editor)
    parent.resize(1200, 480)
    parent.show()
    assert set(TEXTS) == set(LABELS)
    count = 0

    def fields(text):
        return sorted(k for _, k, _, _ in Formatter().parse(str(text)) if k is not None)

    for language, texts in TEXTS.items():
        assert texts.keys() == TEXTS["en"].keys()
        for key, text in texts.items():
            assert text and fields(text) == fields(TEXTS["en"][key]), (language, key)
        sample = "\n".join(texts[k] for k in ("info_text", "zip_success", "zip_failed",
                           "git_revision_failed", "update_done", "restart_tool_cancelled"))
        sample += "\n" + "\n".join(LABELS[language]) + "\n" + "X" * 260 + "\nEND"
        for data, scales in ((sample, range(50, 201)),
                             ("\n".join(map(str, texts.values())), (50, 100, 150, 200))):
            editor.setPlainText(data)
            for width, height in ((180, 88), (320, 140), (640, 240), (1100, 360)):
                editor.resize(width, height)
                for percent in scales:
                    scale.apply(percent)
                    doc = editor.document()
                    doc.size()
                    for _ in range(4):
                        app.processEvents()
                    bar = editor.verticalScrollBar()
                    bar.setValue(bar.maximum())
                    app.processEvents()
                    block = doc.begin()
                    bottom = -1
                    case = language, width, percent
                    while block.isValid():
                        layout = block.layout()
                        for i in range(layout.lineCount()):
                            line = layout.lineAt(i)
                            top = layout.position().y() + line.y()
                            assert top >= bottom - 1, case
                            bottom = top + line.height()
                            assert line.naturalTextWidth() <= editor.viewport().width() + 1, case
                        block = block.next()
                    assert bottom <= bar.maximum() + editor.viewport().height() + 1, case
                    count += 1
        print(language, count, flush=True)
    print("PASS", count)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    check()
