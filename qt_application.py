"""Create the shared QApplication with a program name for Qt WebEngine."""

import sys

from PyQt6.QtWidgets import QApplication


def qt_arguments(argv=None):
    """Qt WebEngine forwards argv[0] to Chromium's command line."""
    args = list(sys.argv if argv is None else argv)
    if not args:
        return ["OSCamPatchManager"]
    if not args[0]:
        args[0] = "OSCamPatchManager"
    return args


def get_application(argv=None):
    return QApplication.instance() or QApplication(qt_arguments(argv))
