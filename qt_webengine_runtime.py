"""Initialise a compatible Qt WebEngine stack before creating QApplication."""

from importlib.metadata import PackageNotFoundError, version
import os


PREVIEW_SCHEME = b"oscam-preview"


def preview_runtime_error():
    if hasattr(os, "geteuid") and os.geteuid() == 0:
        return "preview_root"
    try:
        pyqt = version("PyQt6")
        engine = version("PyQt6-WebEngine")
        qt = version("PyQt6-Qt6")
        engine_qt = version("PyQt6-WebEngine-Qt6")
    except PackageNotFoundError:
        return "preview_dependency"
    if (pyqt.split(".")[:2] != engine.split(".")[:2]
            or qt.split(".")[:2] != pyqt.split(".")[:2] or qt != engine_qt):
        return "preview_dependency"
    return None


def prepare_webengine():
    """Import the widget module early. Older updates can still open the main UI."""
    if preview_runtime_error() is not None:
        return False
    try:
        from PyQt6 import QtWebEngineWidgets  # noqa: F401
        from PyQt6.QtWebEngineCore import QWebEngineUrlScheme
    except ImportError:
        return False
    if not QWebEngineUrlScheme.schemeByName(PREVIEW_SCHEME).name():
        scheme = QWebEngineUrlScheme(PREVIEW_SCHEME)
        scheme.setSyntax(QWebEngineUrlScheme.Syntax.Host)
        QWebEngineUrlScheme.registerScheme(scheme)
    return True
