"""Localized patch methods and availability. No permissions are granted here."""
_LABELS = {
    "es": ("Método", "Creación clásica", "Comparación de GitHub", "Automatización", "Renovar parche – solo estado, sin crear archivos"),
    "pt": ("Método", "Criação clássica", "Comparação no GitHub", "Automatização", "Renovar patch – apenas estado, sem criar ficheiros"),
    "de": ("Methode", "Klassische Patch-Erstellung", "GitHub-Vergleich", "Patch-Automatik", "Patch erneuern – nur Status, keine Dateierstellung"),
    "en": ("Method", "Classic patch creation", "GitHub comparison", "Patch automation", "Renew patch – status only, no file created"),
    "it": ("Metodo", "Creazione classica della patch", "Confronto GitHub", "Automazione patch", "Rinnova patch – solo stato, nessun file creato"),
    "gr": ("Μέθοδος", "Κλασική δημιουργία patch", "Σύγκριση GitHub", "Αυτοματισμός patch", "Ανανέωση patch – μόνο κατάσταση, χωρίς δημιουργία αρχείου"),
    "pl": ("Metoda", "Klasyczne tworzenie łatki", "Porównanie GitHub", "Automatyzacja łatek", "Odnów łatkę – tylko stan, bez tworzenia pliku"),
    "tr": ("Yöntem", "Klasik yama oluşturma", "GitHub karşılaştırması", "Yama otomasyonu", "Yamayı yenile – yalnızca durum, dosya oluşturulmaz"),
}


def _labels(language):
    key = str(language).lower()[:2]
    return _LABELS.get("gr" if key == "el" else key, _LABELS["en"])


def method_label(language, git_patch, workflow_patch, verified):
    labels = _labels(language)
    if git_patch and not verified:
        tag, index = ("GITHUB", 2) if workflow_patch else ("CLASSIC", 1)
    else:
        tag, index = "AUTOMATION", 3
    return f"[{tag}] {labels[0]} · {labels[index]}"


def status_label(language):
    return "[RENEW-STATUS] " + _labels(language)[4]


# Each language uses the same row order for the two patch dialogs and the guide.
_OVERVIEW = {
    "es": ("Variantes y estado", "Activo · fuente, rama y revisión seleccionables", "Activo · dos ramas master fijas", "Activo · EMU 802 estándar sin CSS propio", "Requiere confirmación, fuentes autorizadas y compilación de prueba", "Bloqueado · solo estándar", "Formato anterior", "Solo estado, sin crear archivos", "Antes ambos botones usaban create_patch()", "Solo integraciones compatibles", "Solo variantes con estilos propios permitidos"),
    "pt": ("Variantes e estado", "Ativo · origem, ramo e revisão selecionáveis", "Ativo · dois ramos master fixos", "Ativo · EMU 802 padrão sem CSS próprio", "Requer confirmação, origens autorizadas e compilação de teste", "Bloqueado · apenas padrão", "Formato anterior", "Apenas estado, sem criar ficheiros", "Antes ambos os botões usavam create_patch()", "Apenas integrações suportadas", "Apenas variantes com estilos próprios permitidos"),
    "de": ("Varianten und Status", "Aktiv · Quelle, Branch und Revision wählbar", "Aktiv · zwei feste master-Quellen", "Aktiv · Standard mit EMU 802, ohne eigenes CSS", "Bedingt · Bestätigung, erlaubte Quellen und Testkompilierung", "Gesperrt · nur Standard freigegeben", "Altformat · Konfiguration lesbar, keine eigene Auswahl", "Nur Status · keine neue Datei", "Historisch · beide Buttons riefen create_patch() auf", "Nur für unterstützte Integrationen", "Nur für Varianten mit Designfreigabe"),
    "en": ("Variants and status", "Active · selectable source, branch and revision", "Active · two fixed master sources", "Active · standard EMU 802 without custom CSS", "Conditional · confirmation, approved sources and trial build", "Blocked · only Standard is approved", "Legacy · configuration readable, no separate selection", "Status only · no new file", "Historical · both buttons called create_patch()", "Supported integrations only", "Only for variants allowing custom styles"),
    "it": ("Varianti e stato", "Attiva · sorgente, ramo e revisione selezionabili", "Attivo · due sorgenti master fisse", "Attivo · EMU 802 standard senza CSS personalizzato", "Condizionata · conferma, sorgenti autorizzate e compilazione di prova", "Bloccata · solo Standard è autorizzata", "Formato precedente · configurazione leggibile, nessuna scelta separata", "Solo stato · nessun nuovo file", "Storico · entrambi i pulsanti chiamavano create_patch()", "Solo integrazioni supportate", "Solo varianti che consentono stili personalizzati"),
    "gr": ("Παραλλαγές και κατάσταση", "Ενεργή · επιλογή πηγής, κλάδου και αναθεώρησης", "Ενεργή · δύο σταθερές πηγές master", "Ενεργή · τυπικό EMU 802 χωρίς προσαρμοσμένο CSS", "Υπό όρους · επιβεβαίωση, εγκεκριμένες πηγές και δοκιμαστική μεταγλώττιση", "Κλειδωμένη · έχει εγκριθεί μόνο η Standard", "Παλαιά μορφή · ανάγνωση ρυθμίσεων χωρίς ξεχωριστή επιλογή", "Μόνο κατάσταση · κανένα νέο αρχείο", "Ιστορικό · και τα δύο κουμπιά καλούσαν τη create_patch()", "Μόνο υποστηριζόμενες ενσωματώσεις", "Μόνο για παραλλαγές που επιτρέπουν αλλαγή στυλ"),
    "pl": ("Warianty i stan", "Aktywna · wybór źródła, gałęzi i rewizji", "Aktywna · dwa stałe źródła master", "Aktywny · standardowy EMU 802 bez własnego CSS", "Warunkowa · potwierdzenie, dozwolone źródła i próbna kompilacja", "Zablokowany · dopuszczono tylko Standard", "Starszy format · odczyt konfiguracji bez osobnego wyboru", "Tylko stan · bez nowego pliku", "Historia · oba przyciski wywoływały create_patch()", "Tylko obsługiwane integracje", "Tylko warianty obsługujące własne style"),
    "tr": ("Varyantlar ve durum", "Etkin · kaynak, dal ve revizyon seçilebilir", "Etkin · iki sabit master kaynağı", "Etkin · özel CSS olmadan standart EMU 802", "Koşullu · onay, izin verilen kaynaklar ve deneme derlemesi", "Kilitli · yalnızca Standard onaylı", "Eski biçim · ayarlar okunabilir, ayrı seçim yok", "Yalnızca durum · yeni dosya yok", "Geçmiş · iki düğme de create_patch() çağırıyordu", "Yalnızca desteklenen entegrasyonlar", "Yalnızca özel stillere izin veren varyantlar"),
}


def overview(language):
    key = str(language).lower()[:2]
    text = _OVERVIEW.get("gr" if key == "el" else key, _OVERVIEW["en"])
    labels = _labels(language)
    return text[0], (
        (labels[1], text[1]), (labels[2], text[2]), ("Standard", text[3]),
        (labels[3], text[4]), ("Speedy 802", text[5]), ("Speedy 803", text[5]),
        ("EMU 802 / 803", f"{labels[1]} · {labels[2]}"), (ui_labels(language)[0], text[7]),
        ("AutoFix", text[9]), ("WebIF CSS", text[10]), ("4.4.0 · create_patch", text[8]),
    )


def add_overview(owner, dialog, layout):
    from html import escape
    from PyQt6.QtWidgets import QToolButton, QTextBrowser

    title, rows = overview(owner.LANG)
    button = QToolButton(dialog)
    button.setText(title)
    button.setCheckable(True)
    button.setObjectName("variantOverview")
    panel = QTextBrowser(dialog)
    panel.setObjectName("variantStatus")
    panel.setMinimumHeight(155)
    panel.setMaximumHeight(235)
    panel.setReadOnly(True)
    palette = dialog.palette()
    from PyQt6.QtGui import QPalette
    dark = palette.color(QPalette.ColorRole.Base).lightness() < 128
    colors = ("#66EABD", "#FFCA65", "#FF9292", "#80CFFF") if dark else (
        "#006044", "#805000", "#A21D28", "#164E90")
    lines = []
    for (name, state), group in zip(rows, (0, 0, 0, 1, 2, 2, 3, 3, 1, 1, 3)):
        lines.append(f'<tr><td><b style="color:{colors[group]}">{escape(name)}</b></td>'
                     f'<td>{escape(state)}</td></tr>')
    panel.setHtml('<table width="100%" cellpadding="4">' + "".join(lines) + '</table>')
    panel.setAccessibleName(title)
    panel.hide()
    from PyQt6.QtCore import Qt
    button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)

    def toggle(opened):
        button.setArrowType(Qt.ArrowType.DownArrow if opened else Qt.ArrowType.RightArrow)
        panel.setVisible(opened)
        dialog.fit_content(600)

    button.setArrowType(Qt.ArrowType.RightArrow)
    button.toggled.connect(toggle)
    layout.addWidget(button)
    layout.addWidget(panel)


_UI = {
    "es": ("Estado del parche", "Renovar parche – solo estado", "Sin definir"),
    "pt": ("Estado do patch", "Renovar patch – apenas estado", "Por definir"),
    "de": ("Patch-Status", "Patch erneuern – nur Status", "Nicht festgelegt"),
    "en": ("Patch status", "Renew patch – status only", "Not set"),
    "it": ("Stato patch", "Rinnova patch – solo stato", "Non impostato"),
    "gr": ("Κατάσταση patch", "Ανανέωση patch – μόνο κατάσταση", "Δεν ορίστηκε"),
    "pl": ("Stan łatki", "Odnów łatkę – tylko stan", "Nie ustawiono"),
    "tr": ("Yama durumu", "Yamayı yenile – yalnızca durum", "Belirtilmedi"),
}


def ui_labels(language):
    key = str(language).lower()[:2]
    return _UI.get("gr" if key == "el" else key, _UI["en"])


def display_author(value, language):
    return str(value or "").strip() or ui_labels(language)[2]
