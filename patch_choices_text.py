"""Labels for local patch renewal and version-aware repository selection."""
ROWS = {
    "de": ("Patch erneuern", "Lokalen Patch neu erstellen und eine abweichende Vorgängerversion sichern.",
           "Bei den Speedy-Quellen bestimmt die EMU-Taste das Ziel. Eigene Quellen bleiben ausgewählt.",
           "Die gewählte Revision oder der Branch gehört zur anderen Quelle. Bitte die passende Quelle und Revision auswählen.",
           "Ziel-Commit", "Patch wird erneuert", "Revisionsstatus"),
    "en": ("Renew patch", "Rebuild the local patch and back up a differing previous version.",
           "For Speedy sources the EMU button selects the target. Custom sources stay selected.",
           "The selected revision or branch belongs to the other source. Select the matching source and revision.",
           "Target commit", "Renewing patch", "Revision status"),
    "it": ("Rinnova patch", "Rigenera la patch locale e salva la versione precedente se diversa.",
           "Per le sorgenti Speedy il pulsante EMU seleziona la destinazione. Le sorgenti personalizzate restano selezionate.",
           "La revisione o il ramo appartiene all’altra sorgente. Seleziona la sorgente e la revisione corrispondenti.",
           "Commit di destinazione", "Rinnovo della patch", "Stato della revisione"),
    "pl": ("Odnów łatkę", "Utwórz ponownie łatkę lokalną i zapisz kopię poprzedniej wersji, jeśli się różni.",
           "Dla źródeł Speedy przycisk EMU wybiera cel. Własne źródła pozostają wybrane.",
           "Rewizja lub gałąź należy do innego źródła. Wybierz pasujące źródło i rewizję.",
           "Commit docelowy", "Odnawianie łatki", "Stan rewizji"),
    "tr": ("Yamayı yenile", "Yerel yamayı yeniden oluştur ve farklıysa önceki sürümü yedekle.",
           "Speedy kaynaklarında hedefi EMU düğmesi belirler. Özel kaynak seçimi korunur.",
           "Seçilen revizyon veya dal diğer kaynağa ait. Uygun kaynağı ve revizyonu seçin.",
           "Hedef commit", "Yama yenileniyor", "Revizyon durumu"),
    "gr": ("Ανανέωση patch", "Δημιουργία του τοπικού patch ξανά και αντίγραφο της προηγούμενης έκδοσης αν διαφέρει.",
           "Στις πηγές Speedy το κουμπί EMU επιλέγει τον στόχο. Οι προσαρμοσμένες πηγές παραμένουν επιλεγμένες.",
           "Η αναθεώρηση ή ο κλάδος ανήκει στην άλλη πηγή. Επιλέξτε τη σωστή πηγή και αναθεώρηση.",
           "Commit στόχου", "Ανανέωση του patch", "Κατάσταση αναθεώρησης"),
    "es": ("Renovar parche", "Volver a crear el parche local y guardar la versión anterior si es distinta.",
           "En las fuentes Speedy, el botón EMU selecciona el destino. Se conservan las fuentes personalizadas.",
           "La revisión o la rama pertenece a otra fuente. Seleccione la fuente y la revisión correspondientes.",
           "Commit de destino", "Renovando parche", "Estado de la revisión"),
    "pt": ("Renovar patch", "Recriar o patch local e guardar a versão anterior se for diferente.",
           "Nas origens Speedy, o botão EMU seleciona o destino. As origens personalizadas mantêm-se selecionadas.",
           "A revisão ou o ramo pertence a outra origem. Selecione a origem e a revisão correspondentes.",
           "Commit de destino", "A renovar o patch", "Estado da revisão"),
}
KEYS = ("renew", "tooltip", "routing", "conflict", "target", "running", "status")


def choice_text(lang, key):
    code = str(lang).lower()[:2]
    return ROWS.get("gr" if code == "el" else code, ROWS["en"])[KEYS.index(key)]
