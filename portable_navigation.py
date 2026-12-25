"""Portable Explorer navigation only, independent of application operations."""
from pathlib import Path

_TEXT = {
    "de": ("Verwendeten Arbeitsordner öffnen", "Pfadübersicht und Git-Status", "Ordner im Programmverzeichnis öffnen",
           "Ordner öffnen", "Ordner nicht vorhanden oder konnte nicht geöffnet werden:"),
    "en": ("Open active working directory", "Path overview and Git status", "Open folder in program directory",
           "Open folder", "Directory missing or could not be opened:"),
    "it": ("Apri cartella di lavoro in uso", "Percorsi e stato Git", "Apri cartella nel programma",
           "Apri cartella", "Cartella mancante o non apribile:"),
    "gr": ("Άνοιγμα ενεργού φακέλου εργασίας", "Διαδρομές και κατάσταση Git", "Άνοιγμα φακέλου εφαρμογής",
           "Άνοιγμα φακέλου", "Λείπει ο φάκελος ή δεν ανοίγει:"),
    "pl": ("Otwórz używany katalog roboczy", "Ścieżki i stan Git", "Otwórz folder w katalogu programu",
           "Otwórz folder", "Brak folderu lub nie można go otworzyć:"),
    "tr": ("Kullanılan çalışma klasörünü aç", "Yollar ve Git durumu", "Program klasöründeki dizini aç",
           "Klasörü aç", "Klasör yok veya açılamadı:"),
}


def navigation_text(lang):
    code = str(lang).lower()[:2]
    return _TEXT.get("gr" if code == "el" else code, _TEXT["en"])


def existing_directory(value):
    """Reject relative, missing and non-directory paths; never create directories."""
    try:
        if not value:
            return None
        path = Path(value)
        if not path.is_absolute() or not path.is_dir():
            return None
        return path.resolve(strict=True)
    except (OSError, ValueError, RuntimeError, TypeError):
        return None


def open_existing_directory(owner, value):
    from PyQt6.QtCore import QUrl
    from PyQt6.QtGui import QDesktopServices
    from PyQt6.QtWidgets import QMessageBox
    labels = navigation_text(getattr(owner, "LANG", "en"))
    path = existing_directory(value)
    if path is not None and QDesktopServices.openUrl(QUrl.fromLocalFile(str(path))):
        return True
    QMessageBox.warning(owner, labels[3], f"{labels[4]}\n{value}")
    return False
