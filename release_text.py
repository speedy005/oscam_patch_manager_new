"""Localized messages for the Git comparison and the running update."""
MESSAGES = {
    "de": ("EMU {version} ausgewählt", "EMU_VERSION fehlt, ist mehrdeutig oder entspricht nicht EMU {version}.",
           "Lese beide öffentlichen master-Branches.", "Basis", "Ziel", "Keine Änderungen im Vergleich.",
           "GitHub-Vergleich gespeichert", "GitHub-Vergleich fehlgeschlagen", "Installationsprotokoll", "Update"),
    "en": ("EMU {version} selected", "EMU_VERSION is missing, ambiguous or does not match EMU {version}.",
           "Reading both public master branches.", "Base", "Target", "No changes in the comparison.",
           "GitHub comparison saved", "GitHub comparison failed", "Installation log", "Update"),
    "es": ("EMU {version} seleccionado", "Falta EMU_VERSION, es ambiguo o no coincide con EMU {version}.",
           "Leyendo las dos ramas master públicas.", "Base", "Destino", "No hay diferencias.",
           "Comparación de GitHub guardada", "Error en la comparación de GitHub", "Registro de instalación", "Actualización"),
    "pt": ("EMU {version} selecionado", "EMU_VERSION está ausente, é ambíguo ou não corresponde a EMU {version}.",
           "A ler os dois ramos master públicos.", "Base", "Destino", "Sem diferenças.",
           "Comparação no GitHub guardada", "Falha na comparação no GitHub", "Registo de instalação", "Atualização"),
    "it": ("EMU {version} selezionato", "EMU_VERSION è assente, ambiguo o non corrisponde a EMU {version}.",
           "Lettura dei due rami master pubblici.", "Base", "Destinazione", "Nessuna differenza.",
           "Confronto GitHub salvato", "Confronto GitHub non riuscito", "Registro di installazione", "Aggiornamento"),
    "gr": ("Επιλέχθηκε EMU {version}", "Το EMU_VERSION λείπει, είναι ασαφές ή δεν αντιστοιχεί στο EMU {version}.",
           "Ανάγνωση των δύο δημόσιων κλάδων master.", "Βάση", "Στόχος", "Δεν βρέθηκαν διαφορές.",
           "Η σύγκριση GitHub αποθηκεύτηκε", "Η σύγκριση GitHub απέτυχε", "Αρχείο καταγραφής εγκατάστασης", "Ενημέρωση"),
    "pl": ("Wybrano EMU {version}", "Brak EMU_VERSION, niejednoznaczna wartość lub niezgodność z EMU {version}.",
           "Odczytywanie obu publicznych gałęzi master.", "Baza", "Cel", "Brak różnic.",
           "Zapisano porównanie GitHub", "Porównanie GitHub nie powiodło się", "Dziennik instalacji", "Aktualizacja"),
    "tr": ("EMU {version} seçildi", "EMU_VERSION eksik, belirsiz veya EMU {version} ile eşleşmiyor.",
           "İki genel master dalı okunuyor.", "Temel", "Hedef", "Fark bulunamadı.",
           "GitHub karşılaştırması kaydedildi", "GitHub karşılaştırması başarısız", "Kurulum günlüğü", "Güncelleme"),
}
KEYS = ("selected", "mismatch", "reading", "base", "target", "empty", "saved", "failed", "log", "update")


def label(language, key, **values):
    lang = str(language).strip().lower()[:2]
    row = MESSAGES.get("gr" if lang == "el" else lang, MESSAGES["en"])
    return row[KEYS.index(key)].format(**values)
