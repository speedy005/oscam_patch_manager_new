"""Localized rule channel. Qt is imported only for desktop use."""
_LANG = ("de", "en", "it", "pl", "tr", "gr")
_TEXT = {
    "title": ("Allgemeine Konfliktregeln", "General conflict rules", "Regole generali per conflitti",
              "Ogólne reguły konfliktów", "Genel çakışma kuralları", "Γενικοί κανόνες διενέξεων"),
    "status": ("Aktive Regeln anzeigen", "Show active rules", "Mostra regole attive",
               "Pokaż aktywne reguły", "Etkin kuralları göster", "Ενεργοί κανόνες"),
    "online": ("Online nach Regeln suchen", "Check for rules online", "Cerca regole online",
               "Sprawdź reguły online", "Çevrimiçi kuralları denetle", "Έλεγχος κανόνων στο διαδίκτυο"),
    "file": ("Regelpaket öffnen", "Open rule package", "Apri pacchetto di regole",
             "Otwórz pakiet reguł", "Kural paketini aç", "Άνοιγμα πακέτου κανόνων"),
    "confirm": ("Geprüftes Regelpaket aktivieren?", "Activate the verified rule package?",
                "Attivare il pacchetto verificato?", "Aktywować zweryfikowany pakiet?",
                "Doğrulanan kural paketi etkinleştirilsin mi?", "Ενεργοποίηση του επαληθευμένου πακέτου;"),
    "repair": ("Identisches Paket wiederherstellen?", "Restore the identical package?",
               "Ripristinare il pacchetto identico?", "Przywrócić identyczny pakiet?",
               "Aynı paket geri yüklensin mi?", "Επαναφορά του ίδιου πακέτου;"),
    "summary": ("Regelversion {generation} · {rules} zusätzliche Regeln",
                "Rule version {generation} · {rules} additional rules",
                "Versione {generation} · {rules} regole aggiuntive",
                "Wersja {generation} · {rules} dodatkowych reguł",
                "Kural sürümü {generation} · {rules} ek kural",
                "Έκδοση {generation} · {rules} επιπλέον κανόνες"),
    "previous": ("Bisher aktiv", "Previously active", "Versione precedente", "Poprzednia wersja",
                 "Önceki sürüm", "Προηγούμενη έκδοση"),
    "review": ("Prüfbericht", "Review report", "Rapporto", "Raport", "İnceleme raporu", "Έκθεση ελέγχου"),
    "missing": ("Es wurde noch kein Regelpaket bereitgestellt.", "No rule package is available yet.",
                "Nessun pacchetto disponibile.", "Brak pakietu reguł.", "Kural paketi henüz yok.",
                "Δεν υπάρχει ακόμη πακέτο κανόνων."),
    "invalid": ("Regelpaket, Signatur oder Freigabe ungültig.", "Invalid package, signature or approval.",
                "Pacchetto, firma o approvazione non validi.", "Nieprawidłowy pakiet, podpis lub zatwierdzenie.",
                "Paket, imza veya onay geçersiz.", "Μη έγκυρο πακέτο, υπογραφή ή έγκριση."),
    "schema": ("Inkompatibles Regelformat.", "Incompatible rule format.", "Formato non compatibile.",
               "Niezgodny format reguł.", "Uyumsuz kural biçimi.", "Ασύμβατη μορφή κανόνων."),
    "rollback": ("Ältere, ersetzte oder entfernte Regeln abgelehnt.", "Older, replaced or removed rules rejected.",
                 "Regole precedenti, sostituite o rimosse rifiutate.", "Odrzucono starsze, zastąpione lub usunięte reguły.",
                 "Eski, değiştirilen veya silinen kurallar reddedildi.", "Απόρριψη παλιών, αλλαγμένων ή διαγραμμένων κανόνων."),
    "scope": ("Eine geschützte Regel wäre betroffen.", "This would affect a protected rule.",
              "Regola protetta coinvolta.", "Zmiana dotyczy chronionej reguły.",
              "Korumalı bir kural etkileniyor.", "Επηρεάζεται προστατευμένος κανόνας."),
    "baseline": ("Installierte Grundregeln nicht verifizierbar.", "Cannot verify bundled rules.",
                 "Impossibile verificare le regole incluse.", "Nie można zweryfikować reguł bazowych.",
                 "Temel kurallar doğrulanamadı.", "Αδυναμία επαλήθευσης βασικών κανόνων."),
    "storage": ("Regelspeicher prüfen und aktiven Stand kontrollieren.", "Check rule storage and verify the active state.",
                "Controlla archivio e versione attiva.", "Sprawdź magazyn i aktywną wersję.",
                "Depoyu ve etkin sürümü denetleyin.", "Ελέγξτε την αποθήκευση και την ενεργή έκδοση."),
    "stale": ("Die Vorschau ist veraltet. Erneut prüfen.", "Preview expired. Check again.",
              "Anteprima scaduta. Riprova.", "Podgląd nieaktualny. Sprawdź ponownie.",
              "Önizleme güncel değil. Yeniden denetleyin.", "Η προεπισκόπηση έληξε. Ελέγξτε ξανά."),
    "network": ("Regelpaket konnte nicht abgerufen werden.", "Could not retrieve rule package.",
                "Download non riuscito.", "Nie udało się pobrać pakietu.",
                "Paket alınamadı.", "Αποτυχία λήψης πακέτου."),
}


def label(language, key):
    lang = str(language).lower()[:2]
    lang = "gr" if lang == "el" else lang
    return _TEXT[key][_LANG.index(lang) if lang in _LANG else 1]


def attach(owner, dialog, button):
    from concurrent.futures import Future
    from PyQt6.QtCore import QThreadPool, QTimer
    from PyQt6.QtWidgets import QMenu, QFileDialog, QMessageBox
    from patch_automation_dialogs import ask_confirmation, show_warning
    from paths import APP_PATHS
    from rule_updates import RuleUpdates, RuleError, candidate

    service = RuleUpdates(APP_PATHS)
    text = lambda key: label(owner.LANG, key)
    title = text("title")
    menu = QMenu(button)
    button.setMenu(menu)
    timer = QTimer(dialog)
    timer.setInterval(75)
    pending = None

    def submit(job):
        nonlocal pending
        if pending is not None:
            return
        pending = future = Future()
        button.setEnabled(False)
        button.setText(title + " …")

        def work():
            try:
                future.set_result(job())
            except Exception as exc:
                future.set_exception(exc)

        QThreadPool.globalInstance().start(work)
        timer.start()

    def finish():
        nonlocal pending
        if pending is None or not pending.done():
            return
        timer.stop()
        done, pending = pending, None
        button.setText(title)
        button.setEnabled(True)
        if not dialog.isVisible():
            return
        try:
            raw, plan = done.result()
        except RuleError as exc:
            show_warning(owner, title, text(exc.reason))
            return
        except Exception:
            show_warning(owner, title, text("storage"))
            return
        if plan is None:
            QMessageBox.information(dialog, title, text("missing"))
            return
        summary = text("summary").format(**plan)
        if plan["sha256"]:
            summary += "\nSHA256  " + plan["sha256"]
        if raw is None or plan["operation"] == "current":
            QMessageBox.information(dialog, title, summary)
            return
        question = text("repair" if plan["operation"] == "repair" else "confirm")
        details = (summary + "\n" + text("previous") + "  " + str(plan["previous"])
                   + "\n" + text("review") + " SHA256  " + plan["report_sha256"])
        if ask_confirmation(owner, title, details + "\n\n" + question) and dialog.isVisible():
            submit(lambda: (None, service.transact(raw, plan["confirmation_token"])))

    def preview(path=None):
        def read():
            raw = candidate(path)
            return raw, service.transact(raw) if raw is not None else None
        submit(read)

    def choose():
        filename, _ = QFileDialog.getOpenFileName(dialog, title, "", "OPM (*.opmr)")
        if filename:
            preview(filename)

    menu.addAction(text("status"), lambda: submit(lambda: (None, service.active().summary())))
    menu.addAction(text("online"), lambda: preview())
    menu.addAction(text("file"), choose)
    timer.timeout.connect(finish)
    dialog.finished.connect(lambda _: timer.stop())
