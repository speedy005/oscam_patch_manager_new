"""Renewal status and local EMU source selection."""
from revision_overview import revision_overview

_TEXT = {
    "es": ("Renovar parche", "GitHub – mostrar el estado de la revisión", "Creación clásica", "Cancelar",
           "Esta vista solo muestra el estado. Vuelva al diálogo anterior para renovar el parche.",
           "Último estado de la revisión sin una nueva consulta en línea."),
    "pt": ("Renovar patch", "GitHub – mostrar o estado da revisão", "Criação clássica", "Cancelar",
           "Esta vista mostra apenas o estado. Volte à janela anterior para renovar o patch.",
           "Último estado da revisão sem nova consulta online."),
    "de": ("Patch erneuern", "GitHub-Vergleich – Revisionsstatus anzeigen",
           "Klassische Patch-Erstellung", "Abbrechen",
           "Hier können Sie die EMU-Quelle auswählen und den letzten Revisionsstatus anzeigen. "
           "Die klassische Erstellung ist hier deaktiviert. Zum Erstellen einer neuen Datei öffnen Sie „Patch erstellen“.",
           "Letzter Revisionsstatus – keine neue Online-Prüfung."),
    "en": ("Renew patch", "GitHub comparison – show revision status",
           "Classic patch creation", "Cancel",
           "Select the EMU source or view the last revision status. Classic creation is disabled here. "
           "Open “Create patch” to generate a new file.",
           "Last revision status – no new online check."),
    "it": ("Rinnova patch", "Confronto GitHub – mostra stato della revisione",
           "Creazione classica della patch", "Annulla",
           "Seleziona la sorgente EMU o consulta l’ultimo stato della revisione. La creazione classica è disattivata qui. "
           "Per generare un nuovo file, apri «Crea patch».",
           "Ultimo stato della revisione – nessuna nuova verifica online."),
    "pl": ("Odnów łatkę", "Porównanie GitHub – pokaż stan rewizji",
           "Klasyczne tworzenie łatki", "Anuluj",
           "Wybierz źródło EMU lub sprawdź ostatni stan rewizji. Metoda klasyczna jest tutaj wyłączona. "
           "Aby wygenerować nowy plik, otwórz „Utwórz łatkę”.",
           "Ostatni stan rewizji – bez ponownego sprawdzania online."),
    "tr": ("Yamayı yenile", "GitHub karşılaştırması – revizyon durumunu göster",
           "Klasik yama oluşturma", "İptal",
           "EMU kaynağını seçin veya son revizyon durumunu görüntüleyin. Klasik yöntem burada devre dışıdır. "
           "Yeni bir dosya oluşturmak için “Yama oluştur” seçeneğini açın.",
           "Son revizyon durumu – yeni çevrimiçi kontrol yapılmaz."),
    "gr": ("Ανανέωση patch", "Σύγκριση GitHub – εμφάνιση κατάστασης αναθεώρησης",
           "Κλασική δημιουργία patch", "Ακύρωση",
           "Επιλέξτε πηγή EMU ή δείτε την τελευταία κατάσταση αναθεώρησης. Η κλασική μέθοδος είναι εδώ απενεργοποιημένη. "
           "Για νέο αρχείο ανοίξτε τη «Δημιουργία patch».",
           "Τελευταία κατάσταση αναθεώρησης – χωρίς νέο διαδικτυακό έλεγχο."),
}

_CREATE = {
    "de": ("Patch erstellen", "Erstellungsmethode auswählen", "Patch erstellen – GitHub-Vergleich",
           "Online-Revision prüfen", "Lokalen Git-Stand prüfen",
           "Die klassische Methode verwendet die gewählte EMU-Quelle und die ausgewählten Revisionen. "
           "Der GitHub-Vergleich nutzt die master-Branches von speedy005/oscam-git und speedy005/oscam-emu-new (802) / speedy005/oscam-emu-803 (803). "
           "Beide Methoden speichern oscam-emu-802.patch / oscam-emu-803.patch lokal und sichern eine abweichende Vorgängerversion. Kein Upload."),
    "en": ("Create patch", "Choose a creation method", "Create patch – GitHub comparison",
           "Check online revision", "Check local Git status",
           "Classic creation uses the selected EMU source and revisions. The GitHub comparison uses the master branches "
           "of speedy005/oscam-git and speedy005/oscam-emu-new (802) / speedy005/oscam-emu-803 (803). Both methods save oscam-emu-802.patch / oscam-emu-803.patch locally and back up "
           "a different previous version. Nothing is uploaded."),
    "it": ("Crea patch", "Scegli il metodo di creazione", "Crea patch – confronto GitHub",
           "Verifica la revisione online", "Verifica lo stato Git locale",
           "Il metodo classico usa la sorgente EMU e le revisioni scelte. Il confronto GitHub usa i rami master di "
           "speedy005/oscam-git e speedy005/oscam-emu-new (802) / speedy005/oscam-emu-803 (803). Entrambi salvano oscam-emu-802.patch / oscam-emu-803.patch in locale e creano una copia "
           "di sicurezza se la versione precedente è diversa. Nessun caricamento."),
    "pl": ("Utwórz łatkę", "Wybierz metodę tworzenia", "Utwórz łatkę – porównanie GitHub",
           "Sprawdź rewizję online", "Sprawdź lokalny stan Git",
           "Metoda klasyczna używa wybranego źródła EMU i wybranych rewizji. Porównanie GitHub obejmuje gałęzie master "
           "repozytoriów speedy005/oscam-git i speedy005/oscam-emu-new (802) / speedy005/oscam-emu-803 (803). Obie metody zapisują oscam-emu-802.patch / oscam-emu-803.patch lokalnie "
           "i tworzą kopię poprzedniej wersji, jeśli różni się od nowej. Plik nie jest wysyłany."),
    "tr": ("Yama oluştur", "Oluşturma yöntemini seçin", "Yama oluştur – GitHub karşılaştırması",
           "Çevrimiçi revizyonu kontrol et", "Yerel Git durumunu kontrol et",
           "Klasik yöntem seçilen EMU kaynağını ve revizyonları kullanır. GitHub karşılaştırması speedy005/oscam-git "
           "ve speedy005/oscam-emu-new (802) / speedy005/oscam-emu-803 (803) depolarının master dallarını kullanır. Her iki yöntem de oscam-emu-802.patch / oscam-emu-803.patch dosyasını "
           "yerel olarak kaydeder ve farklıysa önceki sürümü yedekler. Dosya yüklenmez."),
    "gr": ("Δημιουργία patch", "Επιλέξτε μέθοδο δημιουργίας", "Δημιουργία patch – σύγκριση GitHub",
           "Έλεγχος online αναθεώρησης", "Έλεγχος τοπικής κατάστασης Git",
           "Η κλασική μέθοδος χρησιμοποιεί την επιλεγμένη πηγή EMU και τις επιλεγμένες αναθεωρήσεις. Η σύγκριση GitHub "
           "χρησιμοποιεί τους κλάδους master των speedy005/oscam-git και speedy005/oscam-emu-new (802) / speedy005/oscam-emu-803 (803). Και οι δύο μέθοδοι "
           "αποθηκεύουν το oscam-emu-802.patch / oscam-emu-803.patch τοπικά και κρατούν αντίγραφο της προηγούμενης έκδοσης αν διαφέρει. Δεν γίνεται μεταφόρτωση."),
}


def _language(lang):
    code = str(lang).lower()[:2]
    return "gr" if code == "el" else code if code in _TEXT else "en"


def renew_dialog_text(lang):
    from patch_status import ui_labels
    return (ui_labels(lang)[1], *_TEXT[_language(lang)][1:])


def create_dialog_text(lang):
    code = str(lang).lower()[:2]
    if code == "es":
        return ("Crear parche", "Seleccionar método", "Creación clásica", "Comparación de GitHub",
                "Comprobar revisión en línea", "Comprobar Git local", "Cancelar",
                "El método clásico usa la fuente y las revisiones seleccionadas. GitHub compara master de "
                "speedy005/oscam-git con speedy005/oscam-emu-new (802) o speedy005/oscam-emu-803 (803). "
                "Se guarda oscam-emu-802.patch / oscam-emu-803.patch localmente con copia de la versión anterior si cambia. Sin subida.")
    if code == "pt":
        return ("Criar patch", "Escolher método", "Criação clássica", "Comparação no GitHub",
                "Verificar revisão online", "Verificar Git local", "Cancelar",
                "O método clássico usa a origem e as revisões selecionadas. O GitHub compara master de "
                "speedy005/oscam-git com speedy005/oscam-emu-new (802) ou speedy005/oscam-emu-803 (803). "
                "Guarda oscam-emu-802.patch / oscam-emu-803.patch localmente e faz uma cópia da versão anterior se mudar. Sem envio.")
    title, heading, workflow, online, local, description = _CREATE[_language(lang)]
    _, _, classic, cancel, _, _ = renew_dialog_text(lang)
    return title, heading, classic, workflow, online, local, cancel, description


def fit_dialog_button(button):
    button.ensurePolished()
    metrics = button.fontMetrics()
    button.setMinimumWidth(max(button.sizeHint().width(), metrics.horizontalAdvance(button.text()) + 48))
    button.setMinimumHeight(max(36, button.sizeHint().height(), metrics.height() + 16))


def renew_status_text(owner):
    lang = getattr(owner, "LANG", "en")
    pending = (getattr(owner, "_oscam_revision_worker", None) is not None
               or getattr(owner, "_oscam_revision_refresh_pending", False))
    return (renew_dialog_text(lang)[5] + "\n\n"
            + revision_overview(getattr(owner, "_oscam_revision_result", None),
                                lang, pending=pending))


def show_renew_status_dialog(owner):
    from PyQt6.QtCore import Qt
    from PyQt6.QtWidgets import QLabel, QPushButton, QSizePolicy
    from gui_shutdown import closing

    if closing(owner):
        return
    title, workflow, classic, cancel, notice, _ = renew_dialog_text(getattr(owner, "LANG", "en"))
    from patch_status import status_label
    owner.append_info(owner.info_text, status_label(owner.LANG), "info")
    from gui_screen_fit import AdaptiveDialog
    dialog = AdaptiveDialog(owner)
    dialog.setWindowTitle(title)
    layout = dialog.make_content()
    layout.setContentsMargins(18, 18, 18, 18)
    layout.setSpacing(10)
    heading = QLabel(title, dialog)
    heading.setStyleSheet(f"font-weight: bold; font-size: {max(13, round(18 * dialog.factor))}px;")
    heading.setWordWrap(True)
    heading.setTextFormat(Qt.TextFormat.PlainText)
    layout.addWidget(heading)

    details = QLabel(notice, dialog)
    details.setWordWrap(True)
    details.setTextFormat(Qt.TextFormat.PlainText)
    layout.addWidget(details)
    from patch_repository import add_source_selector
    add_source_selector(owner, dialog, layout)
    from patch_status import add_overview
    add_overview(owner, dialog, layout)

    workflow_button = QPushButton(workflow, dialog)
    classic_button = QPushButton(classic, dialog)
    cancel_button = QPushButton(cancel, dialog)
    for button in (classic_button, workflow_button, cancel_button):
        button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        fit_dialog_button(button)
        button.setAutoDefault(False)
        layout.addWidget(button)
    workflow_button.setToolTip(notice)
    workflow_button.clicked.connect(lambda: details.setText(notice + "\n\n" + renew_status_text(owner)))
    classic_button.setEnabled(False)
    cancel_button.clicked.connect(dialog.reject)
    cancel_button.setDefault(True)
    cancel_button.setFocus()
    dialog.fit_content(600)
    dialog.exec()
