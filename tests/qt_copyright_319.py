"""Offline regression for the real startup HTML and its Qt insertion slot."""
import ast
import os
from pathlib import Path
import sys
import textwrap
from types import SimpleNamespace


def check():
    os.environ["QT_QPA_PLATFORM"] = "offscreen"
    root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(root))
    from PyQt6.QtWidgets import QApplication, QWidget
    from live_console import LiveConsole
    from PyQt6.QtCore import Qt
    from gui_scaling import ConsoleScale
    from sound_console import FOOTER_MARKER

    app = QApplication([])
    style = app.setStyle(os.environ.get("TEST_QT_STYLE", "Fusion"))
    assert style is not None

    def fail(stage, error):
        raise AssertionError(stage) from error

    def load(source, name, ns):
        func = next(n for n in ast.walk(ast.parse(source))
                    if isinstance(n, ast.FunctionDef) and n.name == name)
        exec(ast.unparse(func), ns)
        return ns[name]

    # Isolate the header from the worker's later network and system probes.
    source = (root / "system_check.py").read_text(encoding="utf-8")
    tr = load(source, "tr", {})
    header = textwrap.dedent(source[source.index("            copyright_text ="):
                                    source.index("            self.html.emit(header)")])
    owner = SimpleNamespace(_system_check_html=[])
    owner.tr = lambda de, en: tr(owner, de, en)
    parent = QWidget()
    widget = owner.info_text = LiveConsole(parent)
    widget.resize(1280, 380)
    scale = ConsoleScale(widget)
    ns = dict(widget=widget, self=owner, sound_status=None, log_error=fail,
              FOOTER_MARKER=FOOTER_MARKER, APP_VERSION="3.1.9", C_GREEN="green",
              C_BLUE="blue", C_RED="red", C_ORANGE="orange", C_YELLOW="yellow")
    append = load((root / "gui.py").read_text(encoding="utf-8"), "append_html", ns)
    count = 0
    for owner.lang in ("de", "en", "gr", "it", "pl", "tr"):
        exec(header, ns)
        for percent in range(50, 201):
            scale.apply(percent)
            for prior in ("", "[MUSIC] Position wiederhergestellt: 500 ms"):
                widget.clear()
                if prior:
                    widget.insertPlainText(prior)
                append(ns["header"])
                scale.flush()
                doc = widget.document()
                line = doc.find("© 2026 speedy005")
                assert line.blockFormat().alignment() & Qt.AlignmentFlag.AlignHCenter
                assert line.charFormat().fontWeight() >= 600
                assert line.charFormat().foreground().color().name() == "#39ff14"
                assert doc.find(ns["copyright_text"]).charFormat().foreground().color().name() == "#ff0039"
                assert doc.defaultFont().pointSizeF() == max(8.5, 11 * percent / 100)
                if prior:
                    assert doc.firstBlock().text() == prior
                    assert not doc.firstBlock().blockFormat().alignment() & Qt.AlignmentFlag.AlignHCenter
                count += 1
    print("Copyright checks passed", count)


if __name__ == "__main__":
    check()
