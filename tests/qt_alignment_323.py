"""Render actual system-check templates without running network probes."""
import ast
import os
from pathlib import Path
import subprocess
import sys


def check(output, dpi):
    if sys.platform == "win32":
        os.environ.update(QT_QPA_PLATFORM="windows", QT_SCALE_FACTOR=str(dpi / 100),
                          QT_SCREEN_SCALE_FACTORS="1")
    else:
        os.environ.update(QT_QPA_PLATFORM="offscreen", QT_SCALE_FACTOR=str(dpi / 100))
    root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(root))
    from PyQt6.QtWidgets import QApplication, QWidget
    from PyQt6.QtCore import Qt
    from PyQt6.QtGui import QFont
    from gui_scaling import ConsoleScale
    from gui_logs import PatchManagerLogsMixin
    from live_console import LiveConsole
    from system_check import SystemCheckWorker
    from paths import APP_VERSION

    class Owner(QWidget):
        append_info = PatchManagerLogsMixin.append_info

    app = QApplication([])
    parent = Owner()
    parent.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen)
    widget = parent.info_text = LiveConsole(parent)
    widget.setFont(QFont("Consolas", 11))
    widget.setStyleSheet("background:#091420;color:white;padding:8px;")
    widget.resize(860, 680)
    parent.resize(widget.size())
    parent.show()
    assert abs(widget.devicePixelRatioF() - dpi / 100) < .01
    scale = ConsoleScale(widget)
    scale.apply(100)
    code = (root / "system_check.py").read_text(encoding="utf-8")
    tree = ast.parse(code)
    templates = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
            key = node.targets[0].id
            if key in ("copyright_text", "greeting", "header", "stats_html", "footer"):
                templates[key] = compile(ast.Expression(node.value), "system_check.py", "eval")
    for lang in ("de", "en", "gr", "it", "pl", "tr"):
        worker = SystemCheckWorker(lang)
        parent.LANG = lang
        ns = dict(self=worker, app_ver=APP_VERSION, C_GREEN="#00FF00", C_BLUE="#00ADFF",
                  C_RED="#FF0000", C_ORANGE="#F57A08", C_YELLOW="#FFFF00",
                  S_EMOJI="22pt", S_NORM="22pt", git_count=123, install_count=45, total_stats=168)
        for key in ("copyright_text", "greeting", "header", "stats_html", "footer"):
            ns[key] = eval(templates[key], ns)
        widget.clear()
        widget.progress(0, "", 100)
        parent.append_info(widget, "[LOG] Start", "white")
        for html in (ns["header"], worker.row("⚙", "CPU", "OK", "#00FF00", "#00ADFF"),
                     ns["stats_html"], ns["footer"]):
            widget.append_fragment(widget.clean(html, rich=True))
        widget.progress(65, "", 100)
        parent.append_info(widget, "[LOG] Standard", "info")
        widget.progress(100, "", 100)
        parent.append_info(widget, "[LOG] stdout", "stdout")
        scale.flush()
        for width in (320, 860):
            widget.resize(width, 680)
            app.processEvents()
            doc = widget.document()
            doc.size()
            block = doc.begin()
            lines = []
            while block.isValid():
                text = block.text().strip()
                if text:
                    lines.append(text)
                    middle = not text.startswith("[LOG]")
                    assert bool(block.blockFormat().alignment() & Qt.AlignmentFlag.AlignHCenter) == middle, (lang, text)
                    layout = block.layout()
                    for i in range(layout.lineCount()):
                        line = layout.lineAt(i)
                        if middle:
                            assert abs(line.naturalTextRect().center().x() - line.rect().center().x()) < 4, (lang, text)
                block = block.next()
            assert len(lines) == 16, (len(lines), lines)
            for value in (ns["greeting"].split(",")[0], "© 2026 speedy005", "🚀", "📊",
                          "GitHub", "168", "65%", "100%", "CPU", "✅"):
                assert value in doc.toPlainText(), (lang, value)
            assert doc.find("© 2026 speedy005").charFormat().foreground().color().name() == "#39ff14"
            assert widget.horizontalScrollBar().maximum() == 0
        if output:
            widget.grab().save(str(output / f"{dpi}-{lang}.png")) or sys.exit(1)
        print(dpi, lang, "PASS", flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    if len(sys.argv) > 2:
        check(Path(sys.argv[1]) if sys.argv[1] else None, int(sys.argv[2]))
    else:
        for dpi in (100, 125, 150, 175, 200):
            subprocess.run([sys.executable, "-B", __file__, sys.argv[1] if len(sys.argv) > 1 else "", str(dpi)],
                           check=True, timeout=60)
