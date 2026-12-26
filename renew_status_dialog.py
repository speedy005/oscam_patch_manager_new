"""Renewal status and local EMU source selection."""
from revision_overview import revision_overview

_TEXT = {
    "de": ("Patch erneuern – Methode auswählen",
           "GitHub-Vergleich (Workflow-Methode)",
           "Klassische Patch-Erstellung – nicht verfügbar",
           "Abbrechen",
           "Nur Statusinformationen. Über diesen Dialog wird kein Patch erneuert.",
           "Letzter Revisionsstatus; keine neue Online-Prüfung."),
    "en": ("Renew patch – choose method",
           "GitHub Comparison (Workflow Method)",
           "Classic patch creation – unavailable",
           "Cancel",
           "Status information only. This dialog does not renew a patch.",
           "Last revision status; no new online check."),
    "it": ("Rinnova patch – scegli metodo",
           "Confronto GitHub (metodo workflow)",
           "Creazione classica – non disponibile",
           "Annulla",
           "Solo informazioni di stato. Nessuna patch viene rinnovata.",
           "Ultimo stato; nessun nuovo controllo online."),
    "pl": ("Odnów łatkę – wybierz metodę",
           "Porównanie GitHub (metoda workflow)",
           "Metoda klasyczna – niedostępna",
           "Anuluj",
           "Tylko informacje o stanie. Łatka nie jest odnawiana.",
           "Ostatni stan rewizji; bez nowej kontroli online."),
    "tr": ("Yama yenile – yöntem seç",
           "GitHub karşılaştırması (workflow yöntemi)",
           "Klasik yöntem – kullanılamıyor",
           "İptal",
           "Yalnızca durum bilgisi. Bu pencere yama yenilemez.",
           "Son revizyon durumu; yeni çevrimiçi kontrol yok."),
    "gr": ("Ανανέωση patch – επιλογή μεθόδου",
           "Σύγκριση GitHub (μέθοδος workflow)",
           "Κλασική δημιουργία – μη διαθέσιμη",
           "Ακύρωση",
           "Μόνο πληροφορίες κατάστασης. Δεν ανανεώνεται patch.",
           "Τελευταία κατάσταση αναθεώρησης, χωρίς νέο online έλεγχο."),
}


def renew_dialog_text(lang):
    code = str(lang).lower()[:2]
    return _TEXT.get("gr" if code == "el" else code, _TEXT["en"])


def renew_status_text(owner):
    lang = getattr(owner, "LANG", "en")
    pending = (getattr(owner, "_oscam_revision_worker", None) is not None
               or getattr(owner, "_oscam_revision_refresh_pending", False))
    return (renew_dialog_text(lang)[5] + "\n\n"
            + revision_overview(getattr(owner, "_oscam_revision_result", None),
                                lang, pending=pending))


def show_renew_status_dialog(owner):
    from PyQt6.QtCore import Qt
    from PyQt6.QtWidgets import QDialog, QLabel, QPushButton, QVBoxLayout, QSizePolicy
    from gui_shutdown import closing

    if closing(owner):
        return
    title, workflow, classic, cancel, notice, _ = renew_dialog_text(getattr(owner, "LANG", "en"))
    dialog = QDialog(owner)
    dialog.setWindowTitle(title)
    layout = QVBoxLayout(dialog)
    layout.setContentsMargins(18, 18, 18, 18)
    layout.setSpacing(10)
    heading = QLabel(title, dialog)
    heading.setStyleSheet("font-weight: bold; font-size: 18px;")
    heading.setWordWrap(True)
    heading.setTextFormat(Qt.TextFormat.PlainText)
    layout.addWidget(heading)

    details = QLabel(notice, dialog)
    details.setWordWrap(True)
    details.setTextFormat(Qt.TextFormat.PlainText)
    layout.addWidget(details)
    from patch_repository import add_source_selector
    add_source_selector(owner, dialog, layout)

    workflow_button = QPushButton(workflow, dialog)
    classic_button = QPushButton(classic, dialog)
    cancel_button = QPushButton(cancel, dialog)
    for button in (workflow_button, classic_button, cancel_button):
        button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        button.setMinimumHeight(max(36, button.sizeHint().height()))
        button.setAutoDefault(False)
        layout.addWidget(button)
    workflow_button.setToolTip(notice)
    workflow_button.clicked.connect(lambda: details.setText(notice + "\n\n" + renew_status_text(owner)))
    classic_button.setEnabled(False)
    cancel_button.clicked.connect(dialog.reject)
    cancel_button.setDefault(True)
    cancel_button.setFocus()
    dialog.setMinimumWidth(max(540, workflow_button.sizeHint().width() + 36,
                               classic_button.sizeHint().width() + 36))
    dialog.exec()
