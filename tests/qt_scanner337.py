"""Small standalone scanner test. Uses local text fixtures only."""
import os
from pathlib import Path
import sys
import tempfile


def main():
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
    from PyQt6.QtCore import QSettings
    from PyQt6.QtWidgets import QApplication
    from patch_compatibility_scanner import PatchCompatibilityDialog
    from unittest.mock import patch
    application = QApplication([])
    with tempfile.TemporaryDirectory(prefix="opm337-scanner-") as directory:
        root = Path(directory)
        def local_settings(*args):
            return QSettings(str(root/"settings.ini"), QSettings.Format.IniFormat)
        first = root/"feature.diff"
        second = root/"change.patch"
        broken = root/"truncated.patch"
        first.write_text("diff -Naur old/x new/x\n--- x\tstamp\n+++ x\tstamp\n@@ -3 +3 @@\n-old\n+one\n")
        second.write_text("diff --git a/x b/x\n--- a/x\n+++ b/x\n@@ -3 +3 @@\n-old\n+two\n")
        broken.write_text("--- x\n+++ x\n@@ -1 +1 @@\n-old\n")
        original = {f:f.read_bytes() for f in (first,second,broken)}
        with patch("module_view_dialog.QSettings",local_settings):
            for lang in ("de","en","it","pl","tr","gr","es","pt"):
                dialog = PatchCompatibilityDialog(language=lang)
                dialog.show()
                application.processEvents()
                dialog.patch_paths = [str(first),str(second)]
                dialog.scan_button.click()
                result = dialog.results.toPlainText()
                if dialog.language!=lang or any(f.name not in result for f in (first,second)):
                    raise RuntimeError(f"{lang} conflict not reported")
                dialog.patch_paths[0] = str(broken)
                dialog.scan_button.click()
                if broken.name not in dialog.results.toPlainText():
                    raise RuntimeError(f"{lang} truncated patch not reported")
                dialog.close()
                print(lang, "OK")
        if any(f.read_bytes()!=data for f,data in original.items()):
            raise RuntimeError("Inputs changed")


if __name__=="__main__":
    os.environ["QT_QPA_PLATFORM"]="offscreen"
    main()
