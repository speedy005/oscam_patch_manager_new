"""Extracted GUI methods for the OSCam Patch Manager.

This module contains a focused mixin. Runtime dependencies and shared helpers
are imported from gui_support to keep behavior consistent across modules.
"""

from button_icons import action_icon, icon_button
from ui_components import ui_debug
_PATCH_REST_TEXTS = {'de': {'message_400_12': 'Abbrechen',
        'message_807_33': 'Keine Details vom patch-Befehl erhalten.',
        'message_810_24': 'Hinweis: Der Patch könnte bereits angewendet sein oder in umgekehrter '
                          'Richtung vorliegen.',
        'message_812_24': 'Hinweis: Prüfe den Zielordner und den Patch-Level (-p1).',
        'message_814_24': 'Hinweis: Der Quellcode passt möglicherweise nicht zur Patch-Version; '
                          'prüfe Revision und Konflikte.',
        'message_816_24': 'Hinweis: Prüfe Zielpfad, Quellcode-Revision und Patch-Datei.',
        'message_875_18': 'Patch-Ordner auswählen',
        'message_876_17': 'Ordner wird gewählt...',
        'message_877_17': 'Pfad gespeichert!',
        'message_1413_22': 'Erstelle ZIP...',
        'message_1460_27': 'ZIP erstellt!',
        'message_1521_20': 'Editor wird geladen...',
        'message_1522_18': 'Patch gespeichert!',
        'message_1523_19': 'Abgebrochen',
        'message_1567_31': '❌ Datei fehlt!',
        'message_1599_38': 'Speichern',
        'message_1601_42': 'Abbrechen',
        'message_1841_20': '❌ Patch Fehler',
        'message_1866_16': 'Patch-Prüfung startet...',
        'message_1966_16': 'Patch gefunden...',
        'message_2047_16': 'Streamboard-Repository prüfen...',
        'message_2148_16': 'Streamboard-Stand ermittelt...',
        'message_2187_16': 'Patch vorbereiten...',
        'message_2311_16': 'Git-Patch vorbereitet...',
        'message_2377_20': 'Patch wird geprüft...',
        'message_3265_16': 'S3-NCam-Bonecrew Patch-Ordner auswählen',
        'message_3275_22': 'Fehler',
        'message_3276_17': 'Der S3-NCam-Patch-Pfad konnte nicht gespeichert werden:\n',
        'message_3282_18': 'Pfad gespeichert',
        'message_3283_13': 'S3-NCam-Patch-Pfad wurde gespeichert:\n',
        'message_3292_16': 'S4 Patch-Ordner auswählen',
        'message_3302_22': 'Fehler',
        'message_3303_17': 'Der S4-Patch-Pfad konnte nicht gespeichert werden:\n',
        'message_3309_18': 'Pfad gespeichert',
        'message_3310_13': 'S4-Patch-Pfad wurde gespeichert:\n',
        'message_3372_16': 'Patch fehlt',
        'message_3383_16': 'Pfad fehlt',
        'message_3393_16': 'Ordner fehlt',
        'message_3422_16': 'Patch kopiert',
        'message_3435_16': 'Fehler'},
 'en': {'message_400_12': 'Cancel',
        'message_807_33': 'The patch command returned no details.',
        'message_810_24': 'Hint: The patch may already be applied or may be reversed.',
        'message_812_24': 'Hint: Check the target directory and patch level (-p1).',
        'message_814_24': 'Hint: The source may not match this patch version; check the revision '
                          'and conflicts.',
        'message_816_24': 'Hint: Check the target path, source revision, and patch file.',
        'message_875_18': 'Select Patch Folder',
        'message_876_17': 'Selecting folder...',
        'message_877_17': 'Path saved!',
        'message_1413_22': 'Creating ZIP...',
        'message_1460_27': 'ZIP created!',
        'message_1521_20': 'Loading editor...',
        'message_1522_18': 'Patch saved!',
        'message_1523_19': 'Cancelled',
        'message_1567_31': '❌ File missing!',
        'message_1599_38': 'Save',
        'message_1601_42': 'Cancel',
        'message_1841_20': '❌ Patch Error',
        'message_1866_16': 'Starting patch check...',
        'message_1966_16': 'Patch found...',
        'message_2047_16': 'Checking Streamboard repository...',
        'message_2148_16': 'Streamboard revision detected...',
        'message_2187_16': 'Preparing patch...',
        'message_2311_16': 'Git patch prepared...',
        'message_2377_20': 'Checking patch...',
        'message_3265_16': 'Select S3-NCam-Bonecrew patch folder',
        'message_3275_22': 'Error',
        'message_3276_17': 'Could not save the S3-NCam patch path:\n',
        'message_3282_18': 'Path saved',
        'message_3283_13': 'S3-NCam patch path was saved:\n',
        'message_3292_16': 'Select S4 patch folder',
        'message_3302_22': 'Error',
        'message_3303_17': 'Could not save the S4 patch path:\n',
        'message_3309_18': 'Path saved',
        'message_3310_13': 'S4 patch path was saved:\n',
        'message_3372_16': 'Patch missing',
        'message_3383_16': 'Path missing',
        'message_3393_16': 'Folder missing',
        'message_3422_16': 'Patch copied',
        'message_3435_16': 'Error'},
 'it': {'message_400_12': 'Annulla',
        'message_807_33': 'Il comando patch non ha restituito dettagli.',
        'message_810_24': 'Nota: la patch potrebbe essere già applicata o invertita.',
        'message_812_24': 'Nota: controlla la cartella di destinazione e il livello patch (-p1).',
        'message_814_24': 'Nota: il sorgente potrebbe non corrispondere alla versione della patch; '
                          'controlla revisione e conflitti.',
        'message_816_24': 'Nota: controlla percorso di destinazione, revisione del sorgente e file '
                          'patch.',
        'message_875_18': 'Seleziona cartella patch',
        'message_876_17': 'Selezione cartella...',
        'message_877_17': 'Percorso salvato!',
        'message_1413_22': 'Creazione ZIP...',
        'message_1460_27': 'ZIP creato!',
        'message_1521_20': 'Caricamento editor...',
        'message_1522_18': 'Patch salvata!',
        'message_1523_19': 'Annullato',
        'message_1567_31': '❌ File mancante!',
        'message_1599_38': 'Salva',
        'message_1601_42': 'Annulla',
        'message_1841_20': '❌ Errore patch',
        'message_1866_16': 'Avvio verifica patch...',
        'message_1966_16': 'Patch trovata...',
        'message_2047_16': 'Verifica repository Streamboard...',
        'message_2148_16': 'Revisione Streamboard rilevata...',
        'message_2187_16': 'Preparazione patch...',
        'message_2311_16': 'Patch Git preparata...',
        'message_2377_20': 'Verifica patch...',
        'message_3265_16': 'Seleziona cartella patch S3-NCam-Bonecrew',
        'message_3275_22': 'Errore',
        'message_3276_17': 'Impossibile salvare il percorso patch S3-NCam:\n',
        'message_3282_18': 'Percorso salvato',
        'message_3283_13': 'Percorso patch S3-NCam salvato:\n',
        'message_3292_16': 'Seleziona cartella patch S4',
        'message_3302_22': 'Errore',
        'message_3303_17': 'Impossibile salvare il percorso patch S4:\n',
        'message_3309_18': 'Percorso salvato',
        'message_3310_13': 'Percorso patch S4 salvato:\n',
        'message_3372_16': 'Patch mancante',
        'message_3383_16': 'Percorso mancante',
        'message_3393_16': 'Cartella mancante',
        'message_3422_16': 'Patch copiata',
        'message_3435_16': 'Errore'},
 'gr': {'message_400_12': 'Ακύρωση',
        'message_807_33': 'Η εντολή patch δεν επέστρεψε λεπτομέρειες.',
        'message_810_24': 'Σημείωση: Το patch ίσως έχει ήδη εφαρμοστεί ή είναι ανεστραμμένο.',
        'message_812_24': 'Σημείωση: Ελέγξτε τον φάκελο προορισμού και το επίπεδο patch (-p1).',
        'message_814_24': 'Σημείωση: Ο πηγαίος κώδικας ίσως δεν αντιστοιχεί στην έκδοση patch· '
                          'ελέγξτε αναθεώρηση και συγκρούσεις.',
        'message_816_24': 'Σημείωση: Ελέγξτε τη διαδρομή προορισμού, την αναθεώρηση πηγής και το '
                          'αρχείο patch.',
        'message_875_18': 'Επιλογή φακέλου patch',
        'message_876_17': 'Επιλογή φακέλου...',
        'message_877_17': 'Η διαδρομή αποθηκεύτηκε!',
        'message_1413_22': 'Δημιουργία ZIP...',
        'message_1460_27': 'Το ZIP δημιουργήθηκε!',
        'message_1521_20': 'Φόρτωση επεξεργαστή...',
        'message_1522_18': 'Το patch αποθηκεύτηκε!',
        'message_1523_19': 'Ακυρώθηκε',
        'message_1567_31': '❌ Το αρχείο λείπει!',
        'message_1599_38': 'Αποθήκευση',
        'message_1601_42': 'Ακύρωση',
        'message_1841_20': '❌ Σφάλμα patch',
        'message_1866_16': 'Έναρξη ελέγχου patch...',
        'message_1966_16': 'Βρέθηκε patch...',
        'message_2047_16': 'Έλεγχος αποθετηρίου Streamboard...',
        'message_2148_16': 'Εντοπίστηκε η αναθεώρηση Streamboard...',
        'message_2187_16': 'Προετοιμασία patch...',
        'message_2311_16': 'Το Git patch προετοιμάστηκε...',
        'message_2377_20': 'Έλεγχος patch...',
        'message_3265_16': 'Επιλογή φακέλου patch S3-NCam-Bonecrew',
        'message_3275_22': 'Σφάλμα',
        'message_3276_17': 'Αδυναμία αποθήκευσης διαδρομής patch S3-NCam:\n',
        'message_3282_18': 'Η διαδρομή αποθηκεύτηκε',
        'message_3283_13': 'Η διαδρομή patch S3-NCam αποθηκεύτηκε:\n',
        'message_3292_16': 'Επιλογή φακέλου patch S4',
        'message_3302_22': 'Σφάλμα',
        'message_3303_17': 'Αδυναμία αποθήκευσης διαδρομής patch S4:\n',
        'message_3309_18': 'Η διαδρομή αποθηκεύτηκε',
        'message_3310_13': 'Η διαδρομή patch S4 αποθηκεύτηκε:\n',
        'message_3372_16': 'Το patch λείπει',
        'message_3383_16': 'Η διαδρομή λείπει',
        'message_3393_16': 'Ο φάκελος λείπει',
        'message_3422_16': 'Το patch αντιγράφηκε',
        'message_3435_16': 'Σφάλμα'},
 'pl': {'message_400_12': 'Anuluj',
        'message_807_33': 'Polecenie patch nie zwróciło szczegółów.',
        'message_810_24': 'Wskazówka: poprawka może być już zastosowana lub odwrócona.',
        'message_812_24': 'Wskazówka: sprawdź folder docelowy i poziom poprawki (-p1).',
        'message_814_24': 'Wskazówka: kod źródłowy może nie pasować do wersji poprawki; sprawdź '
                          'rewizję i konflikty.',
        'message_816_24': 'Wskazówka: sprawdź ścieżkę docelową, rewizję źródła i plik poprawki.',
        'message_875_18': 'Wybierz folder poprawek',
        'message_876_17': 'Wybieranie folderu...',
        'message_877_17': 'Ścieżka zapisana!',
        'message_1413_22': 'Tworzenie ZIP...',
        'message_1460_27': 'ZIP utworzony!',
        'message_1521_20': 'Wczytywanie edytora...',
        'message_1522_18': 'Poprawka zapisana!',
        'message_1523_19': 'Anulowano',
        'message_1567_31': '❌ Brak pliku!',
        'message_1599_38': 'Zapisz',
        'message_1601_42': 'Anuluj',
        'message_1841_20': '❌ Błąd poprawki',
        'message_1866_16': 'Rozpoczynanie sprawdzania poprawki...',
        'message_1966_16': 'Znaleziono poprawkę...',
        'message_2047_16': 'Sprawdzanie repozytorium Streamboard...',
        'message_2148_16': 'Ustalono rewizję Streamboard...',
        'message_2187_16': 'Przygotowywanie poprawki...',
        'message_2311_16': 'Poprawka Git przygotowana...',
        'message_2377_20': 'Sprawdzanie poprawki...',
        'message_3265_16': 'Wybierz folder poprawek S3-NCam-Bonecrew',
        'message_3275_22': 'Błąd',
        'message_3276_17': 'Nie można zapisać ścieżki poprawek S3-NCam:\n',
        'message_3282_18': 'Ścieżka zapisana',
        'message_3283_13': 'Zapisano ścieżkę poprawek S3-NCam:\n',
        'message_3292_16': 'Wybierz folder poprawek S4',
        'message_3302_22': 'Błąd',
        'message_3303_17': 'Nie można zapisać ścieżki poprawek S4:\n',
        'message_3309_18': 'Ścieżka zapisana',
        'message_3310_13': 'Zapisano ścieżkę poprawek S4:\n',
        'message_3372_16': 'Brak poprawki',
        'message_3383_16': 'Brak ścieżki',
        'message_3393_16': 'Brak folderu',
        'message_3422_16': 'Poprawka skopiowana',
        'message_3435_16': 'Błąd'},
 'tr': {'message_400_12': 'İptal',
        'message_807_33': 'patch komutu ayrıntı döndürmedi.',
        'message_810_24': 'İpucu: Yama önceden uygulanmış veya ters yönde olabilir.',
        'message_812_24': 'İpucu: Hedef klasörü ve yama seviyesini (-p1) kontrol edin.',
        'message_814_24': 'İpucu: Kaynak kod yama sürümüyle uyuşmayabilir; revizyonu ve '
                          'çakışmaları kontrol edin.',
        'message_816_24': 'İpucu: Hedef yolu, kaynak revizyonunu ve yama dosyasını kontrol edin.',
        'message_875_18': 'Yama klasörünü seç',
        'message_876_17': 'Klasör seçiliyor...',
        'message_877_17': 'Yol kaydedildi!',
        'message_1413_22': 'ZIP oluşturuluyor...',
        'message_1460_27': 'ZIP oluşturuldu!',
        'message_1521_20': 'Düzenleyici yükleniyor...',
        'message_1522_18': 'Yama kaydedildi!',
        'message_1523_19': 'İptal edildi',
        'message_1567_31': '❌ Dosya eksik!',
        'message_1599_38': 'Kaydet',
        'message_1601_42': 'İptal',
        'message_1841_20': '❌ Yama hatası',
        'message_1866_16': 'Yama denetimi başlatılıyor...',
        'message_1966_16': 'Yama bulundu...',
        'message_2047_16': 'Streamboard deposu kontrol ediliyor...',
        'message_2148_16': 'Streamboard revizyonu belirlendi...',
        'message_2187_16': 'Yama hazırlanıyor...',
        'message_2311_16': 'Git yaması hazırlandı...',
        'message_2377_20': 'Yama kontrol ediliyor...',
        'message_3265_16': 'S3-NCam-Bonecrew yama klasörünü seç',
        'message_3275_22': 'Hata',
        'message_3276_17': 'S3-NCam yama yolu kaydedilemedi:\n',
        'message_3282_18': 'Yol kaydedildi',
        'message_3283_13': 'S3-NCam yama yolu kaydedildi:\n',
        'message_3292_16': 'S4 yama klasörünü seç',
        'message_3302_22': 'Hata',
        'message_3303_17': 'S4 yama yolu kaydedilemedi:\n',
        'message_3309_18': 'Yol kaydedildi',
        'message_3310_13': 'S4 yama yolu kaydedildi:\n',
        'message_3372_16': 'Yama eksik',
        'message_3383_16': 'Yol eksik',
        'message_3393_16': 'Klasör eksik',
        'message_3422_16': 'Yama kopyalandı',
        'message_3435_16': 'Hata'}}

from patch_gitlinks import import_source_patch, indexed_gitlinks, source_patch, temporary_source_patch
from patch_format import published_patch_version


def _patch_rest_text(owner, text_key):
    language = str(
        getattr(owner, "LANG", "de")
    ).strip().lower()[:2]

    if language == "el":
        language = "gr"

    if language not in _PATCH_REST_TEXTS:
        language = "en"

    return _PATCH_REST_TEXTS[language][text_key]


_PATCH_DYNAMIC_TEXTS = {'de': {'new_path': '📁 Neuer Patch-Pfad: {directory}',
        'source_missing': 'Die Quelldatei wurde nicht gefunden:\n{source}',
        'select_destination': 'Bitte zuerst den Zielordner für {label} auswählen.',
        'destination_missing': 'Der Zielordner existiert nicht:\n{destination_dir}',
        'copy_success': '{message}',
        'copy_error': 'Patch konnte nicht kopiert werden:\n{exc}'},
 'en': {'new_path': '📁 New Patch Path: {directory}',
        'source_missing': 'The patch file was not found:\n{source}',
        'select_destination': 'Please select the destination folder for {label} first.',
        'destination_missing': 'The destination folder does not exist:\n{destination_dir}',
        'copy_success': 'Patch successfully copied to {label}:\n{destination}',
        'copy_error': 'Could not copy patch:\n{exc}'},
 'it': {'new_path': '📁 Nuovo percorso patch: {directory}',
        'source_missing': 'File patch non trovato:\n{source}',
        'select_destination': 'Selezionare prima la cartella di destinazione per {label}.',
        'destination_missing': 'La cartella di destinazione non esiste:\n{destination_dir}',
        'copy_success': 'Patch copiata correttamente in {label}:\n{destination}',
        'copy_error': 'Impossibile copiare la patch:\n{exc}'},
 'gr': {'new_path': '📁 Νέα διαδρομή patch: {directory}',
        'source_missing': 'Το αρχείο patch δεν βρέθηκε:\n{source}',
        'select_destination': 'Επιλέξτε πρώτα τον φάκελο προορισμού για {label}.',
        'destination_missing': 'Ο φάκελος προορισμού δεν υπάρχει:\n{destination_dir}',
        'copy_success': 'Το patch αντιγράφηκε επιτυχώς στο {label}:\n{destination}',
        'copy_error': 'Αδυναμία αντιγραφής του patch:\n{exc}'},
 'pl': {'new_path': '📁 Nowa ścieżka poprawek: {directory}',
        'source_missing': 'Nie znaleziono pliku poprawki:\n{source}',
        'select_destination': 'Najpierw wybierz folder docelowy dla {label}.',
        'destination_missing': 'Folder docelowy nie istnieje:\n{destination_dir}',
        'copy_success': 'Poprawka została skopiowana do {label}:\n{destination}',
        'copy_error': 'Nie można skopiować poprawki:\n{exc}'},
 'tr': {'new_path': '📁 Yeni yama yolu: {directory}',
        'source_missing': 'Yama dosyası bulunamadı:\n{source}',
        'select_destination': 'Önce {label} için hedef klasörü seçin.',
        'destination_missing': 'Hedef klasör mevcut değil:\n{destination_dir}',
        'copy_success': 'Yama başarıyla {label} konumuna kopyalandı:\n{destination}',
        'copy_error': 'Yama kopyalanamadı:\n{exc}'}}


def _patch_dynamic_text(owner, text_key, **kwargs):
    language = str(
        getattr(owner, "LANG", "de")
    ).strip().lower()[:2]

    if language == "el":
        language = "gr"

    if language not in _PATCH_DYNAMIC_TEXTS:
        language = "en"

    return _PATCH_DYNAMIC_TEXTS[language][text_key].format(**kwargs)




from gui_support import *  # noqa: F401,F403 - legacy GUI methods use shared names via globals()


_PATCH_EXECUTION_TEXTS = {'de': {'dry_run': 'Patch-Test',
        'application': 'Patch-Anwendung',
        'missing_program': "❌ Das Programm 'patch' wurde nicht gefunden. Unter Debian/Ubuntu/WSL: "
                           'sudo apt update && sudo apt install patch',
        'missing_target': '❌ OSCam-Zielordner existiert nicht: {target_dir}',
        'empty_patch': '❌ Patch-Datei ist leer oder konnte nicht gelesen werden.',
        'started': '🔎 {action} gestartet · Ziel: {target_dir}',
        'completed': '✅ {action} erfolgreich abgeschlossen.',
        'failed': '❌ {action} fehlgeschlagen (Exit-Code {code}).\n{hint}\nZielordner: {target_dir}',
        'timeout': '❌ {action} nach 120 Sekunden abgebrochen. Zielordner: {target_dir}',
        'missing_command': '❌ Benötigter Befehl oder Zielpfad nicht gefunden: {error}',
        'execution_error': '🚨 Fehler beim Ausführen des Patch-Befehls: {error_type}: {error}'},
 'en': {'dry_run': 'Patch dry-run',
        'application': 'Patch application',
        'missing_program': "❌ The 'patch' program was not found. On Debian/Ubuntu/WSL: sudo apt "
                           'update && sudo apt install patch',
        'missing_target': '❌ OSCam target directory does not exist: {target_dir}',
        'empty_patch': '❌ Patch data is empty or could not be read.',
        'started': '🔎 {action} started · target: {target_dir}',
        'completed': '✅ {action} completed successfully.',
        'failed': '❌ {action} failed (exit code {code}).\n{hint}\nTarget directory: {target_dir}',
        'timeout': '❌ {action} timed out after 120 seconds. Target directory: {target_dir}',
        'missing_command': '❌ Required command or target path not found: {error}',
        'execution_error': '🚨 Error while running patch command: {error_type}: {error}'},
 'it': {'dry_run': 'Test della patch',
        'application': 'Applicazione della patch',
        'missing_program': "❌ Il programma 'patch' non è stato trovato. Su Debian/Ubuntu/WSL: sudo "
                           'apt update && sudo apt install patch',
        'missing_target': '❌ La cartella di destinazione OSCam non esiste: {target_dir}',
        'empty_patch': '❌ I dati della patch sono vuoti o non leggibili.',
        'started': '🔎 {action}: operazione avviata · destinazione: {target_dir}',
        'completed': '✅ {action}: operazione completata correttamente.',
        'failed': '❌ {action}: operazione non riuscita (codice di uscita {code}).\n'
                  '{hint}\n'
                  'Cartella di destinazione: {target_dir}',
        'timeout': '❌ {action}: operazione interrotta dopo 120 secondi. Cartella di destinazione: '
                   '{target_dir}',
        'missing_command': '❌ Comando richiesto o percorso di destinazione non trovato: {error}',
        'execution_error': "🚨 Errore durante l'esecuzione del comando patch: {error_type}: "
                           '{error}'},
 'gr': {'dry_run': 'Δοκιμή patch',
        'application': 'Εφαρμογή patch',
        'missing_program': "❌ Το πρόγραμμα 'patch' δεν βρέθηκε. Σε Debian/Ubuntu/WSL: sudo apt "
                           'update && sudo apt install patch',
        'missing_target': '❌ Ο φάκελος προορισμού OSCam δεν υπάρχει: {target_dir}',
        'empty_patch': '❌ Τα δεδομένα του patch είναι κενά ή δεν ήταν δυνατή η ανάγνωσή τους.',
        'started': '🔎 {action}: έναρξη · προορισμός: {target_dir}',
        'completed': '✅ {action}: επιτυχής ολοκλήρωση.',
        'failed': '❌ {action}: αποτυχία (κωδικός εξόδου {code}).\n'
                  '{hint}\n'
                  'Φάκελος προορισμού: {target_dir}',
        'timeout': '❌ {action}: διακοπή μετά από 120 δευτερόλεπτα. Φάκελος προορισμού: '
                   '{target_dir}',
        'missing_command': '❌ Δεν βρέθηκε η απαιτούμενη εντολή ή διαδρομή προορισμού: {error}',
        'execution_error': '🚨 Σφάλμα κατά την εκτέλεση της εντολής patch: {error_type}: {error}'},
 'pl': {'dry_run': 'Test poprawki',
        'application': 'Nakładanie poprawki',
        'missing_program': "❌ Nie znaleziono programu 'patch'. W Debian/Ubuntu/WSL: sudo apt "
                           'update && sudo apt install patch',
        'missing_target': '❌ Folder docelowy OSCam nie istnieje: {target_dir}',
        'empty_patch': '❌ Dane poprawki są puste lub nie można ich odczytać.',
        'started': '🔎 {action}: rozpoczęto · cel: {target_dir}',
        'completed': '✅ {action}: zakończono pomyślnie.',
        'failed': '❌ {action}: niepowodzenie (kod wyjścia {code}).\n'
                  '{hint}\n'
                  'Folder docelowy: {target_dir}',
        'timeout': '❌ {action}: przerwano po 120 sekundach. Folder docelowy: {target_dir}',
        'missing_command': '❌ Nie znaleziono wymaganego polecenia lub ścieżki docelowej: {error}',
        'execution_error': '🚨 Błąd podczas wykonywania polecenia patch: {error_type}: {error}'},
 'tr': {'dry_run': 'Yama testi',
        'application': 'Yama uygulaması',
        'missing_program': "❌ 'patch' programı bulunamadı. Debian/Ubuntu/WSL üzerinde: sudo apt "
                           'update && sudo apt install patch',
        'missing_target': '❌ OSCam hedef klasörü mevcut değil: {target_dir}',
        'empty_patch': '❌ Yama verileri boş veya okunamadı.',
        'started': '🔎 {action} başlatıldı · hedef: {target_dir}',
        'completed': '✅ {action} başarıyla tamamlandı.',
        'failed': '❌ {action} başarısız oldu (çıkış kodu {code}).\n'
                  '{hint}\n'
                  'Hedef klasör: {target_dir}',
        'timeout': '❌ {action} 120 saniye sonra durduruldu. Hedef klasör: {target_dir}',
        'missing_command': '❌ Gerekli komut veya hedef yol bulunamadı: {error}',
        'execution_error': '🚨 Patch komutu çalıştırılırken hata oluştu: {error_type}: {error}'}}


def _patch_execution_text(owner, text_key, **values):
    language = str(
        getattr(owner, "LANG", "de")
    ).strip().lower()[:2]

    if language == "el":
        language = "gr"

    if language not in _PATCH_EXECUTION_TEXTS:
        language = "en"

    return _PATCH_EXECUTION_TEXTS[language][text_key].format(**values)




_PATCH_BACKUP_TEXTS = {'de': {'invalid_config': 'config.json enthält kein JSON-Objekt.',
        'invalid_config_value': "Der Konfigurationswert '{key}' fehlt oder ist ungültig.",
        'outside_project': 'Der konfigurierte Pfad liegt außerhalb des Projekts: {custom_path}',
        'project_root_forbidden': "'{key}' verweist auf das gesamte Projektverzeichnis.",
        'distinct_folders': 'Die drei konfigurierten Ordner müssen eindeutig sein.',
        'zip_check_failed': 'ZIP-Prüfung fehlgeschlagen: {bad_file}',
        'unix_metadata_missing': 'Unix-Dateimetadaten fehlen: {filename}',
        'permissions_missing': 'Dateirechte fehlen: {filename}',
        'backup_success_title': 'Backup erfolgreich',
        'backup_success_body': 'Das Backup wurde erstellt und geprüft:\n'
                               '{backup_zip}\n'
                               '\n'
                               'Dateien: {file_count}\n'
                               'Verzeichnisse: {dir_count}\n'
                               'Linux-Dateirechte: gespeichert\n'
                               'Symlinks: übersprungen',
        'backup_failed_title': 'Backup fehlgeschlagen',
        'backup_failed_body': 'Das Backup konnte nicht sicher erstellt werden:\n'
                              '{exc}\n'
                              '\n'
                              'Das bisherige Backup wurde nicht absichtlich ersetzt.'},
 'en': {'invalid_config': 'config.json does not contain a JSON object.',
        'invalid_config_value': "The configuration value '{key}' is missing or invalid.",
        'outside_project': 'The configured path is outside the project: {custom_path}',
        'project_root_forbidden': "'{key}' points to the entire project directory.",
        'distinct_folders': 'The three configured folders must be distinct.',
        'zip_check_failed': 'ZIP verification failed: {bad_file}',
        'unix_metadata_missing': 'Unix file metadata is missing: {filename}',
        'permissions_missing': 'File permissions are missing: {filename}',
        'backup_success_title': 'Backup successful',
        'backup_success_body': 'The backup was created and verified:\n'
                               '{backup_zip}\n'
                               '\n'
                               'Files: {file_count}\n'
                               'Directories: {dir_count}\n'
                               'Linux file permissions: preserved\n'
                               'Symlinks: skipped',
        'backup_failed_title': 'Backup failed',
        'backup_failed_body': 'The backup could not be created safely:\n'
                              '{exc}\n'
                              '\n'
                              'The existing backup was not intentionally replaced.'},
 'it': {'invalid_config': 'config.json non contiene un oggetto JSON.',
        'invalid_config_value': "Il valore di configurazione '{key}' manca o non è valido.",
        'outside_project': 'Il percorso configurato è esterno al progetto: {custom_path}',
        'project_root_forbidden': "'{key}' punta all'intera cartella del progetto.",
        'distinct_folders': 'Le tre cartelle configurate devono essere distinte.',
        'zip_check_failed': 'Verifica ZIP non riuscita: {bad_file}',
        'unix_metadata_missing': 'Metadati Unix del file mancanti: {filename}',
        'permissions_missing': 'Permessi del file mancanti: {filename}',
        'backup_success_title': 'Backup riuscito',
        'backup_success_body': 'Il backup è stato creato e verificato:\n'
                               '{backup_zip}\n'
                               '\n'
                               'File: {file_count}\n'
                               'Cartelle: {dir_count}\n'
                               'Permessi Linux: conservati\n'
                               'Link simbolici: ignorati',
        'backup_failed_title': 'Backup non riuscito',
        'backup_failed_body': 'Impossibile creare il backup in modo sicuro:\n'
                              '{exc}\n'
                              '\n'
                              'Il backup precedente non è stato sostituito intenzionalmente.'},
 'gr': {'invalid_config': 'Το config.json δεν περιέχει αντικείμενο JSON.',
        'invalid_config_value': "Η τιμή ρύθμισης '{key}' λείπει ή δεν είναι έγκυρη.",
        'outside_project': 'Η διαμορφωμένη διαδρομή βρίσκεται εκτός του έργου: {custom_path}',
        'project_root_forbidden': "Το '{key}' δείχνει σε ολόκληρο τον φάκελο του έργου.",
        'distinct_folders': 'Οι τρεις διαμορφωμένοι φάκελοι πρέπει να είναι διαφορετικοί.',
        'zip_check_failed': 'Ο έλεγχος ZIP απέτυχε: {bad_file}',
        'unix_metadata_missing': 'Λείπουν τα μεταδεδομένα αρχείου Unix: {filename}',
        'permissions_missing': 'Λείπουν τα δικαιώματα αρχείου: {filename}',
        'backup_success_title': 'Επιτυχής δημιουργία αντιγράφου ασφαλείας',
        'backup_success_body': 'Το αντίγραφο ασφαλείας δημιουργήθηκε και ελέγχθηκε:\n'
                               '{backup_zip}\n'
                               '\n'
                               'Αρχεία: {file_count}\n'
                               'Φάκελοι: {dir_count}\n'
                               'Δικαιώματα Linux: διατηρήθηκαν\n'
                               'Συμβολικοί σύνδεσμοι: παραλείφθηκαν',
        'backup_failed_title': 'Η δημιουργία αντιγράφου ασφαλείας απέτυχε',
        'backup_failed_body': 'Δεν ήταν δυνατή η ασφαλής δημιουργία του αντιγράφου ασφαλείας:\n'
                              '{exc}\n'
                              '\n'
                              'Το προηγούμενο αντίγραφο δεν αντικαταστάθηκε σκόπιμα.'},
 'pl': {'invalid_config': 'config.json nie zawiera obiektu JSON.',
        'invalid_config_value': "Brakuje wartości konfiguracji '{key}' lub jest ona nieprawidłowa.",
        'outside_project': 'Skonfigurowana ścieżka znajduje się poza projektem: {custom_path}',
        'project_root_forbidden': "'{key}' wskazuje cały katalog projektu.",
        'distinct_folders': 'Trzy skonfigurowane foldery muszą być różne.',
        'zip_check_failed': 'Weryfikacja ZIP nie powiodła się: {bad_file}',
        'unix_metadata_missing': 'Brakuje metadanych pliku Unix: {filename}',
        'permissions_missing': 'Brakuje uprawnień pliku: {filename}',
        'backup_success_title': 'Kopia zapasowa utworzona',
        'backup_success_body': 'Kopia zapasowa została utworzona i zweryfikowana:\n'
                               '{backup_zip}\n'
                               '\n'
                               'Pliki: {file_count}\n'
                               'Katalogi: {dir_count}\n'
                               'Uprawnienia Linux: zachowane\n'
                               'Dowiązania symboliczne: pominięte',
        'backup_failed_title': 'Tworzenie kopii zapasowej nie powiodło się',
        'backup_failed_body': 'Nie udało się bezpiecznie utworzyć kopii zapasowej:\n'
                              '{exc}\n'
                              '\n'
                              'Poprzednia kopia nie została celowo zastąpiona.'},
 'tr': {'invalid_config': 'config.json bir JSON nesnesi içermiyor.',
        'invalid_config_value': "'{key}' yapılandırma değeri eksik veya geçersiz.",
        'outside_project': 'Yapılandırılan yol proje dışında: {custom_path}',
        'project_root_forbidden': "'{key}' tüm proje dizinini işaret ediyor.",
        'distinct_folders': 'Yapılandırılan üç klasör birbirinden farklı olmalıdır.',
        'zip_check_failed': 'ZIP doğrulaması başarısız: {bad_file}',
        'unix_metadata_missing': 'Unix dosya meta verileri eksik: {filename}',
        'permissions_missing': 'Dosya izinleri eksik: {filename}',
        'backup_success_title': 'Yedekleme başarılı',
        'backup_success_body': 'Yedek oluşturuldu ve doğrulandı:\n'
                               '{backup_zip}\n'
                               '\n'
                               'Dosyalar: {file_count}\n'
                               'Dizinler: {dir_count}\n'
                               'Linux dosya izinleri: korundu\n'
                               'Sembolik bağlantılar: atlandı',
        'backup_failed_title': 'Yedekleme başarısız',
        'backup_failed_body': 'Yedek güvenli biçimde oluşturulamadı:\n'
                              '{exc}\n'
                              '\n'
                              'Mevcut yedek kasıtlı olarak değiştirilmedi.'}}

def _patch_backup_text(owner, text_key, **kwargs):
    language = str(getattr(owner, "LANG", "de") or "de").strip().lower()[:2]
    language = "gr" if language == "el" else language
    texts = _PATCH_BACKUP_TEXTS.get(language, _PATCH_BACKUP_TEXTS["en"])
    return texts[text_key].format(**kwargs)



_PATCH_CHECK_TEXTS = {'de': {'patch_file': '📄 Patch-Datei:\n{patch_file}',
        'file_missing': 'Patch-Datei wurde nicht gefunden:\n{patch_file}',
        'file_unreadable': 'Patch-Datei kann nicht gelesen werden:\n{exc}',
        'file_empty': 'Patch-Datei ist leer.',
        'file_found': '✓ Patch-Datei gefunden.',
        'file_size': '✓ Patch-Größe: {size} Bytes',
        'reading_file': '📖 Lese Patch-Datei...',
        'read_failed': 'Patch-Datei konnte nicht gelesen werden:\n{exc}',
        'diff_missing': "Im Patch wurde kein 'diff --git'-Block gefunden.",
        'diff_empty': 'Der eigentliche Git-Patch ist leer.',
        'header_removed': '✓ Patch-Header erkannt und entfernt.',
        'header_missing': 'ℹ️ Kein zusätzlicher Patch-Header gefunden.'},
 'en': {'patch_file': '📄 Patch file:\n{patch_file}',
        'file_missing': 'Patch file was not found:\n{patch_file}',
        'file_unreadable': 'Patch file cannot be read:\n{exc}',
        'file_empty': 'Patch file is empty.',
        'file_found': '✓ Patch file found.',
        'file_size': '✓ Patch size: {size} bytes',
        'reading_file': '📖 Reading patch file...',
        'read_failed': 'Patch file could not be read:\n{exc}',
        'diff_missing': "No 'diff --git' block was found in the patch.",
        'diff_empty': 'The actual Git patch is empty.',
        'header_removed': '✓ Patch header detected and removed.',
        'header_missing': 'ℹ️ No additional patch header found.'},
 'it': {'patch_file': '📄 File patch:\n{patch_file}',
        'file_missing': 'File patch non trovato:\n{patch_file}',
        'file_unreadable': 'Impossibile leggere il file patch:\n{exc}',
        'file_empty': 'Il file patch è vuoto.',
        'file_found': '✓ File patch trovato.',
        'file_size': '✓ Dimensione patch: {size} byte',
        'reading_file': '📖 Lettura del file patch...',
        'read_failed': 'Impossibile leggere il file patch:\n{exc}',
        'diff_missing': "Nessun blocco 'diff --git' trovato nella patch.",
        'diff_empty': 'La patch Git effettiva è vuota.',
        'header_removed': '✓ Intestazione patch rilevata e rimossa.',
        'header_missing': 'ℹ️ Nessuna intestazione patch aggiuntiva trovata.'},
 'gr': {'patch_file': '📄 Αρχείο patch:\n{patch_file}',
        'file_missing': 'Το αρχείο patch δεν βρέθηκε:\n{patch_file}',
        'file_unreadable': 'Δεν είναι δυνατή η ανάγνωση του αρχείου patch:\n{exc}',
        'file_empty': 'Το αρχείο patch είναι κενό.',
        'file_found': '✓ Βρέθηκε το αρχείο patch.',
        'file_size': '✓ Μέγεθος patch: {size} byte',
        'reading_file': '📖 Ανάγνωση αρχείου patch...',
        'read_failed': 'Δεν ήταν δυνατή η ανάγνωση του αρχείου patch:\n{exc}',
        'diff_missing': "Δεν βρέθηκε τμήμα 'diff --git' στο patch.",
        'diff_empty': 'Το κυρίως Git patch είναι κενό.',
        'header_removed': '✓ Η κεφαλίδα patch εντοπίστηκε και αφαιρέθηκε.',
        'header_missing': 'ℹ️ Δεν βρέθηκε πρόσθετη κεφαλίδα patch.'},
 'pl': {'patch_file': '📄 Plik poprawki:\n{patch_file}',
        'file_missing': 'Nie znaleziono pliku poprawki:\n{patch_file}',
        'file_unreadable': 'Nie można odczytać pliku poprawki:\n{exc}',
        'file_empty': 'Plik poprawki jest pusty.',
        'file_found': '✓ Znaleziono plik poprawki.',
        'file_size': '✓ Rozmiar poprawki: {size} bajtów',
        'reading_file': '📖 Odczytywanie pliku poprawki...',
        'read_failed': 'Nie udało się odczytać pliku poprawki:\n{exc}',
        'diff_missing': "Nie znaleziono bloku 'diff --git' w poprawce.",
        'diff_empty': 'Właściwa poprawka Git jest pusta.',
        'header_removed': '✓ Wykryto i usunięto nagłówek poprawki.',
        'header_missing': 'ℹ️ Nie znaleziono dodatkowego nagłówka poprawki.'},
 'tr': {'patch_file': '📄 Yama dosyası:\n{patch_file}',
        'file_missing': 'Yama dosyası bulunamadı:\n{patch_file}',
        'file_unreadable': 'Yama dosyası okunamıyor:\n{exc}',
        'file_empty': 'Yama dosyası boş.',
        'file_found': '✓ Yama dosyası bulundu.',
        'file_size': '✓ Yama boyutu: {size} bayt',
        'reading_file': '📖 Yama dosyası okunuyor...',
        'read_failed': 'Yama dosyası okunamadı:\n{exc}',
        'diff_missing': "Yamada 'diff --git' bloğu bulunamadı.",
        'diff_empty': 'Asıl Git yaması boş.',
        'header_removed': '✓ Yama başlığı algılandı ve kaldırıldı.',
        'header_missing': 'ℹ️ Ek yama başlığı bulunamadı.'}}

def _patch_check_text(owner, text_key, **kwargs):
    language = str(getattr(owner, "LANG", "de") or "de").strip().lower()[:2]
    language = "gr" if language == "el" else language
    texts = _PATCH_CHECK_TEXTS.get(language, _PATCH_CHECK_TEXTS["en"])
    return texts[text_key].format(**kwargs)



_PATCH_REPOSITORY_TEXTS = {'de': {'repo_not_configured': 'STREAMREPO ist nicht konfiguriert. Der Pfad konnte nicht aus paths.py '
                               'gelesen werden.',
        'repo_target': '📁 Prüfe gegen aktuelles Streamboard-Repository:',
        'repo_invalid': 'STREAMREPO ist kein gültiges Git-Repository:\n{streamboard_repo}',
        'repo_missing': 'Streamboard-Repository existiert nicht:\n{streamboard_repo}',
        'repo_checking': '🔎 Prüfe Streamboard-Git-Repository...',
        'repo_detected': '✓ Streamboard-Git-Repository erkannt.',
        'repo_check_failed': 'Streamboard-Git-Repository konnte nicht geprüft werden:\n{exc}',
        'current_head': '✓ Aktueller Streamboard-HEAD:',
        'head_failed': 'Streamboard-HEAD konnte nicht ermittelt werden:\n{exc}',
        'diff_position': '   Git-Diff beginnt bei Zeichen {position}.',
        'temp_created': '✓ Temporärer Git-Patch wurde erzeugt.',
        'temp_size': '   Größe: {size} Bytes',
        'temp_failed': 'Temporärer Git-Patch konnte nicht erzeugt werden:\n{exc}',
        'check_command': '🔍 Prüfe Patch mit:',
        'repo_label': '   Repository:',
        'no_changes': '   Keine Änderungen werden angewendet.'},
 'en': {'repo_not_configured': 'STREAMREPO is not configured. The path could not be read from paths.py.',
        'repo_target': '📁 Checking against the current Streamboard repository:',
        'repo_invalid': 'STREAMREPO is not a valid Git repository:\n{streamboard_repo}',
        'repo_missing': 'Streamboard repository does not exist:\n{streamboard_repo}',
        'repo_checking': '🔎 Checking Streamboard Git repository...',
        'repo_detected': '✓ Streamboard Git repository detected.',
        'repo_check_failed': 'Streamboard Git repository could not be checked:\n{exc}',
        'current_head': '✓ Current Streamboard HEAD:',
        'head_failed': 'Streamboard HEAD could not be determined:\n{exc}',
        'diff_position': '   Git diff starts at character {position}.',
        'temp_created': '✓ Temporary Git patch created.',
        'temp_size': '   Size: {size} bytes',
        'temp_failed': 'Temporary Git patch could not be created:\n{exc}',
        'check_command': '🔍 Checking patch with:',
        'repo_label': '   Repository:',
        'no_changes': '   No changes will be applied.'},
 'it': {'repo_not_configured': 'STREAMREPO non è configurato. Impossibile leggere il percorso da paths.py.',
        'repo_target': '📁 Verifica rispetto al repository Streamboard attuale:',
        'repo_invalid': 'STREAMREPO non è un repository Git valido:\n{streamboard_repo}',
        'repo_missing': 'Il repository Streamboard non esiste:\n{streamboard_repo}',
        'repo_checking': '🔎 Verifica del repository Git Streamboard...',
        'repo_detected': '✓ Repository Git Streamboard rilevato.',
        'repo_check_failed': 'Impossibile verificare il repository Git Streamboard:\n{exc}',
        'current_head': '✓ HEAD Streamboard attuale:',
        'head_failed': 'Impossibile determinare HEAD di Streamboard:\n{exc}',
        'diff_position': '   Il diff Git inizia al carattere {position}.',
        'temp_created': '✓ Patch Git temporanea creata.',
        'temp_size': '   Dimensione: {size} byte',
        'temp_failed': 'Impossibile creare la patch Git temporanea:\n{exc}',
        'check_command': '🔍 Verifica patch con:',
        'repo_label': '   Repository:',
        'no_changes': '   Non verrà applicata alcuna modifica.'},
 'gr': {'repo_not_configured': 'Το STREAMREPO δεν έχει ρυθμιστεί. Δεν ήταν δυνατή η ανάγνωση της διαδρομής '
                               'από το paths.py.',
        'repo_target': '📁 Έλεγχος έναντι του τρέχοντος αποθετηρίου Streamboard:',
        'repo_invalid': 'Το STREAMREPO δεν είναι έγκυρο αποθετήριο Git:\n{streamboard_repo}',
        'repo_missing': 'Το αποθετήριο Streamboard δεν υπάρχει:\n{streamboard_repo}',
        'repo_checking': '🔎 Έλεγχος αποθετηρίου Git Streamboard...',
        'repo_detected': '✓ Εντοπίστηκε το αποθετήριο Git Streamboard.',
        'repo_check_failed': 'Δεν ήταν δυνατός ο έλεγχος του αποθετηρίου Git Streamboard:\n{exc}',
        'current_head': '✓ Τρέχον HEAD του Streamboard:',
        'head_failed': 'Δεν ήταν δυνατός ο προσδιορισμός του HEAD του Streamboard:\n{exc}',
        'diff_position': '   Το Git diff αρχίζει στον χαρακτήρα {position}.',
        'temp_created': '✓ Δημιουργήθηκε προσωρινό Git patch.',
        'temp_size': '   Μέγεθος: {size} byte',
        'temp_failed': 'Δεν ήταν δυνατή η δημιουργία προσωρινού Git patch:\n{exc}',
        'check_command': '🔍 Έλεγχος patch με:',
        'repo_label': '   Αποθετήριο:',
        'no_changes': '   Δεν θα εφαρμοστούν αλλαγές.'},
 'pl': {'repo_not_configured': 'STREAMREPO nie jest skonfigurowane. Nie udało się odczytać ścieżki z '
                               'paths.py.',
        'repo_target': '📁 Sprawdzanie względem aktualnego repozytorium Streamboard:',
        'repo_invalid': 'STREAMREPO nie jest prawidłowym repozytorium Git:\n{streamboard_repo}',
        'repo_missing': 'Repozytorium Streamboard nie istnieje:\n{streamboard_repo}',
        'repo_checking': '🔎 Sprawdzanie repozytorium Git Streamboard...',
        'repo_detected': '✓ Wykryto repozytorium Git Streamboard.',
        'repo_check_failed': 'Nie udało się sprawdzić repozytorium Git Streamboard:\n{exc}',
        'current_head': '✓ Aktualny HEAD Streamboard:',
        'head_failed': 'Nie udało się ustalić HEAD Streamboard:\n{exc}',
        'diff_position': '   Git diff zaczyna się od znaku {position}.',
        'temp_created': '✓ Utworzono tymczasową poprawkę Git.',
        'temp_size': '   Rozmiar (B): {size}',
        'temp_failed': 'Nie udało się utworzyć tymczasowej poprawki Git:\n{exc}',
        'check_command': '🔍 Sprawdzanie poprawki za pomocą:',
        'repo_label': '   Repozytorium:',
        'no_changes': '   Żadne zmiany nie zostaną zastosowane.'},
 'tr': {'repo_not_configured': 'STREAMREPO yapılandırılmamış. Yol paths.py dosyasından okunamadı.',
        'repo_target': '📁 Güncel Streamboard deposuna göre kontrol ediliyor:',
        'repo_invalid': 'STREAMREPO geçerli bir Git deposu değil:\n{streamboard_repo}',
        'repo_missing': 'Streamboard deposu mevcut değil:\n{streamboard_repo}',
        'repo_checking': '🔎 Streamboard Git deposu kontrol ediliyor...',
        'repo_detected': '✓ Streamboard Git deposu algılandı.',
        'repo_check_failed': 'Streamboard Git deposu kontrol edilemedi:\n{exc}',
        'current_head': '✓ Güncel Streamboard HEAD:',
        'head_failed': 'Streamboard HEAD belirlenemedi:\n{exc}',
        'diff_position': '   Git diff {position}. karakterde başlıyor.',
        'temp_created': '✓ Geçici Git yaması oluşturuldu.',
        'temp_size': '   Boyut: {size} bayt',
        'temp_failed': 'Geçici Git yaması oluşturulamadı:\n{exc}',
        'check_command': '🔍 Yama şu komutla kontrol ediliyor:',
        'repo_label': '   Depo:',
        'no_changes': '   Hiçbir değişiklik uygulanmayacak.'}}

def _patch_repository_text(owner, text_key, **kwargs):
    language = str(getattr(owner, "LANG", "de") or "de").strip().lower()[:2]
    language = "gr" if language == "el" else language
    texts = _PATCH_REPOSITORY_TEXTS.get(language, _PATCH_REPOSITORY_TEXTS["en"])
    return texts[text_key].format(**kwargs)



_PATCH_RESULT_TEXTS = {'de': {'check_success': '✅ PATCH-PRÜFUNG ERFOLGREICH',
        'patch_applicable': '✓ Der Patch kann auf den aktuellen Streamboard-Stand angewendet werden.',
        'git_check_success': '✓ git apply --check war erfolgreich.',
        'patch_ok': '✅ Patch OK',
        'git_returncode': 'git apply beendet mit Returncode {code}',
        'check_failed': '❌ PATCH-PRÜFUNG FEHLGESCHLAGEN',
        'patch_not_applicable': 'Der Patch kann nicht sauber auf den aktuellen Streamboard-Stand angewendet '
                                'werden.',
        'git_error': 'Git-Fehler:',
        'patch_error': '❌ Patch Fehler',
        'execution_error': '❌ Fehler beim Ausführen von git apply --check:'},
 'en': {'check_success': '✅ PATCH CHECK SUCCESSFUL',
        'patch_applicable': '✓ The patch can be applied to the current Streamboard revision.',
        'git_check_success': '✓ git apply --check completed successfully.',
        'patch_ok': '✅ Patch OK',
        'git_returncode': 'git apply exited with return code {code}',
        'check_failed': '❌ PATCH CHECK FAILED',
        'patch_not_applicable': 'The patch cannot be applied cleanly to the current Streamboard revision.',
        'git_error': 'Git error:',
        'patch_error': '❌ Patch error',
        'execution_error': '❌ Error while executing git apply --check:'},
 'it': {'check_success': '✅ VERIFICA PATCH RIUSCITA',
        'patch_applicable': '✓ La patch può essere applicata alla revisione Streamboard attuale.',
        'git_check_success': '✓ git apply --check completato con successo.',
        'patch_ok': '✅ Patch OK',
        'git_returncode': 'git apply terminato con codice di uscita {code}',
        'check_failed': '❌ VERIFICA PATCH NON RIUSCITA',
        'patch_not_applicable': 'La patch non può essere applicata senza conflitti alla revisione '
                                'Streamboard attuale.',
        'git_error': 'Errore Git:',
        'patch_error': '❌ Errore patch',
        'execution_error': "❌ Errore durante l'esecuzione di git apply --check:"},
 'gr': {'check_success': '✅ ΕΠΙΤΥΧΗΣ ΕΛΕΓΧΟΣ PATCH',
        'patch_applicable': '✓ Το patch μπορεί να εφαρμοστεί στην τρέχουσα έκδοση του Streamboard.',
        'git_check_success': '✓ Η εντολή git apply --check ολοκληρώθηκε επιτυχώς.',
        'patch_ok': '✅ Patch OK',
        'git_returncode': 'Η εντολή git apply τερματίστηκε με κωδικό εξόδου {code}',
        'check_failed': '❌ ΑΠΟΤΥΧΙΑ ΕΛΕΓΧΟΥ PATCH',
        'patch_not_applicable': 'Το patch δεν μπορεί να εφαρμοστεί ομαλά στην τρέχουσα έκδοση του '
                                'Streamboard.',
        'git_error': 'Σφάλμα Git:',
        'patch_error': '❌ Σφάλμα patch',
        'execution_error': '❌ Σφάλμα κατά την εκτέλεση του git apply --check:'},
 'pl': {'check_success': '✅ WERYFIKACJA POPRAWKI ZAKOŃCZONA POMYŚLNIE',
        'patch_applicable': '✓ Poprawkę można zastosować do aktualnej rewizji Streamboard.',
        'git_check_success': '✓ Polecenie git apply --check zakończyło się pomyślnie.',
        'patch_ok': '✅ Poprawka OK',
        'git_returncode': 'git apply zakończono z kodem wyjścia {code}',
        'check_failed': '❌ WERYFIKACJA POPRAWKI NIE POWIODŁA SIĘ',
        'patch_not_applicable': 'Poprawki nie można zastosować bez problemów do aktualnej rewizji '
                                'Streamboard.',
        'git_error': 'Błąd Git:',
        'patch_error': '❌ Błąd poprawki',
        'execution_error': '❌ Błąd podczas wykonywania git apply --check:'},
 'tr': {'check_success': '✅ YAMA KONTROLÜ BAŞARILI',
        'patch_applicable': '✓ Yama mevcut Streamboard revizyonuna uygulanabilir.',
        'git_check_success': '✓ git apply --check başarıyla tamamlandı.',
        'patch_ok': '✅ Yama OK',
        'git_returncode': 'git apply {code} çıkış koduyla sonlandı',
        'check_failed': '❌ YAMA KONTROLÜ BAŞARISIZ',
        'patch_not_applicable': 'Yama mevcut Streamboard revizyonuna sorunsuz uygulanamıyor.',
        'git_error': 'Git hatası:',
        'patch_error': '❌ Yama hatası',
        'execution_error': '❌ git apply --check çalıştırılırken hata oluştu:'}}

def _patch_result_text(owner, text_key, **kwargs):
    language = str(getattr(owner, "LANG", "de") or "de").strip().lower()[:2]
    language = "gr" if language == "el" else language
    texts = _PATCH_RESULT_TEXTS.get(language, _PATCH_RESULT_TEXTS["en"])
    return texts[text_key].format(**kwargs)



_PATCH_APPLY_TEXTS = {'de': {'patch_not_configured': '❌ PATCH_FILE ist nicht konfiguriert!',
        'repository_not_configured': '❌ STREAMREPO ist nicht konfiguriert!\n'
                                     '\n'
                                     'Das OSCam-Quellverzeichnis muss über STREAMREPO definiert werden.',
        'source_directory': '📁 OSCam-Quellverzeichnis:\n{source_dir}',
        'file_missing': '❌ Datei fehlt',
        'source_not_found': '❌ OSCam-Quellverzeichnis nicht gefunden:\n{source_dir}',
        'incomplete_source': '❌ Das Zielverzeichnis enthält keinen vollständigen OSCam-Quellcode.\n'
                             '\n'
                             'Verzeichnis:\n'
                             '{source_dir}\n'
                             '\n'
                             'Fehlende Dateien:\n',
        'apply_success': '✅ Patch erfolgreich angewendet',
        'patch_applied': '✅ Patch angewendet',
        'apply_failed': '❌ Patch konnte nicht angewendet werden',
        'patch_file': '📄 Patch-Datei:\n{patch_file}',
        'apply_error': '❌ Fehler beim Patchen',
        'critical_apply_error': '❌ Schwerer Fehler beim Patchen:\n{exc}',
        'copy_log_success': 'Patch erfolgreich nach {label} kopiert:\n{destination}',
        'copy_log_error': '❌ Patch-Kopie fehlgeschlagen: {exc}'},
 'en': {'patch_not_configured': '❌ PATCH_FILE is not configured!',
        'repository_not_configured': '❌ STREAMREPO is not configured!\n'
                                     '\n'
                                     'The OSCam source directory must be defined via STREAMREPO.',
        'source_directory': '📁 OSCam source directory:\n{source_dir}',
        'file_missing': '❌ File missing',
        'source_not_found': '❌ OSCam source directory not found:\n{source_dir}',
        'incomplete_source': '❌ The target directory does not contain complete OSCam source code.\n'
                             '\n'
                             'Directory:\n'
                             '{source_dir}\n'
                             '\n'
                             'Missing files:\n',
        'apply_success': '✅ Patch applied successfully',
        'patch_applied': '✅ Patch applied',
        'apply_failed': '❌ Patch could not be applied',
        'patch_file': '📄 Patch file:\n{patch_file}',
        'apply_error': '❌ Error applying patch',
        'critical_apply_error': '❌ Critical error applying patch:\n{exc}',
        'copy_log_success': 'Patch successfully copied to {label}:\n{destination}',
        'copy_log_error': '❌ Patch copy failed: {exc}'},
 'it': {'patch_not_configured': '❌ PATCH_FILE non è configurato!',
        'repository_not_configured': '❌ STREAMREPO non è configurato!\n'
                                     '\n'
                                     'La directory dei sorgenti OSCam deve essere definita tramite '
                                     'STREAMREPO.',
        'source_directory': '📁 Directory dei sorgenti OSCam:\n{source_dir}',
        'file_missing': '❌ File mancante',
        'source_not_found': '❌ Directory dei sorgenti OSCam non trovata:\n{source_dir}',
        'incomplete_source': '❌ La directory di destinazione non contiene il codice sorgente OSCam '
                             'completo.\n'
                             '\n'
                             'Directory:\n'
                             '{source_dir}\n'
                             '\n'
                             'File mancanti:\n',
        'apply_success': '✅ Patch applicata con successo',
        'patch_applied': '✅ Patch applicata',
        'apply_failed': '❌ Impossibile applicare la patch',
        'patch_file': '📄 File della patch:\n{patch_file}',
        'apply_error': "❌ Errore durante l'applicazione della patch",
        'critical_apply_error': "❌ Errore grave durante l'applicazione della patch:\n{exc}",
        'copy_log_success': 'Patch copiata con successo in {label}:\n{destination}',
        'copy_log_error': '❌ Copia della patch non riuscita: {exc}'},
 'gr': {'patch_not_configured': '❌ Το PATCH_FILE δεν έχει ρυθμιστεί!',
        'repository_not_configured': '❌ Το STREAMREPO δεν έχει ρυθμιστεί!\n'
                                     '\n'
                                     'Ο κατάλογος πηγαίου κώδικα OSCam πρέπει να οριστεί μέσω του '
                                     'STREAMREPO.',
        'source_directory': '📁 Κατάλογος πηγαίου κώδικα OSCam:\n{source_dir}',
        'file_missing': '❌ Το αρχείο λείπει',
        'source_not_found': '❌ Δεν βρέθηκε ο κατάλογος πηγαίου κώδικα OSCam:\n{source_dir}',
        'incomplete_source': '❌ Ο κατάλογος προορισμού δεν περιέχει πλήρη πηγαίο κώδικα OSCam.\n'
                             '\n'
                             'Κατάλογος:\n'
                             '{source_dir}\n'
                             '\n'
                             'Αρχεία που λείπουν:\n',
        'apply_success': '✅ Το patch εφαρμόστηκε επιτυχώς',
        'patch_applied': '✅ Το patch εφαρμόστηκε',
        'apply_failed': '❌ Δεν ήταν δυνατή η εφαρμογή του patch',
        'patch_file': '📄 Αρχείο patch:\n{patch_file}',
        'apply_error': '❌ Σφάλμα κατά την εφαρμογή του patch',
        'critical_apply_error': '❌ Σοβαρό σφάλμα κατά την εφαρμογή του patch:\n{exc}',
        'copy_log_success': 'Το patch αντιγράφηκε επιτυχώς στο {label}:\n{destination}',
        'copy_log_error': '❌ Η αντιγραφή του patch απέτυχε: {exc}'},
 'pl': {'patch_not_configured': '❌ PATCH_FILE nie jest skonfigurowany!',
        'repository_not_configured': '❌ STREAMREPO nie jest skonfigurowany!\n'
                                     '\n'
                                     'Katalog źródłowy OSCam musi zostać określony przez STREAMREPO.',
        'source_directory': '📁 Katalog źródłowy OSCam:\n{source_dir}',
        'file_missing': '❌ Brak pliku',
        'source_not_found': '❌ Nie znaleziono katalogu źródłowego OSCam:\n{source_dir}',
        'incomplete_source': '❌ Katalog docelowy nie zawiera kompletnego kodu źródłowego OSCam.\n'
                             '\n'
                             'Katalog:\n'
                             '{source_dir}\n'
                             '\n'
                             'Brakujące pliki:\n',
        'apply_success': '✅ Poprawka zastosowana pomyślnie',
        'patch_applied': '✅ Poprawka zastosowana',
        'apply_failed': '❌ Nie udało się zastosować poprawki',
        'patch_file': '📄 Plik poprawki:\n{patch_file}',
        'apply_error': '❌ Błąd podczas stosowania poprawki',
        'critical_apply_error': '❌ Poważny błąd podczas stosowania poprawki:\n{exc}',
        'copy_log_success': 'Poprawka została pomyślnie skopiowana do {label}:\n{destination}',
        'copy_log_error': '❌ Kopiowanie poprawki nie powiodło się: {exc}'},
 'tr': {'patch_not_configured': '❌ PATCH_FILE yapılandırılmamış!',
        'repository_not_configured': '❌ STREAMREPO yapılandırılmamış!\n'
                                     '\n'
                                     'OSCam kaynak dizini STREAMREPO üzerinden tanımlanmalıdır.',
        'source_directory': '📁 OSCam kaynak dizini:\n{source_dir}',
        'file_missing': '❌ Dosya eksik',
        'source_not_found': '❌ OSCam kaynak dizini bulunamadı:\n{source_dir}',
        'incomplete_source': '❌ Hedef dizin eksiksiz OSCam kaynak kodunu içermiyor.\n'
                             '\n'
                             'Dizin:\n'
                             '{source_dir}\n'
                             '\n'
                             'Eksik dosyalar:\n',
        'apply_success': '✅ Yama başarıyla uygulandı',
        'patch_applied': '✅ Yama uygulandı',
        'apply_failed': '❌ Yama uygulanamadı',
        'patch_file': '📄 Yama dosyası:\n{patch_file}',
        'apply_error': '❌ Yama uygulama hatası',
        'critical_apply_error': '❌ Yama uygulanırken ciddi hata oluştu:\n{exc}',
        'copy_log_success': 'Yama {label} hedefine başarıyla kopyalandı:\n{destination}',
        'copy_log_error': '❌ Yama kopyalanamadı: {exc}'}}

def _patch_apply_text(owner, text_key, **kwargs):
    language = str(getattr(owner, "LANG", "de") or "de").strip().lower()[:2]
    language = "gr" if language == "el" else language
    texts = _PATCH_APPLY_TEXTS.get(language, _PATCH_APPLY_TEXTS["en"])
    return texts[text_key].format(**kwargs)



_PATCH_DIRECT_TEXTS = {'de': {'check_started': '🔍 PATCH PRÜFEN wurde gestartet...',
        'patch_error': '❌ Patch Fehler',
        'update_started': 'Update-Prozess gestartet...',
        'updating': ' Aktualisierung läuft...',
        'target': '📁 Ziel: {source_dir}',
        'patch': '📄 Patch: {patch_file}',
        'git_apply_running': '🔧 Führe git apply aus...',
        'target_directory': '📁 Zielverzeichnis:\n{source_dir}',
        'patched_repository': '📁 Gepatchtes Repository:\n{source_dir}'},
 'en': {'check_started': '🔍 PATCH CHECK started...',
        'patch_error': '❌ Patch error',
        'update_started': 'Update process started...',
        'updating': ' Updating...',
        'target': '📁 Target: {source_dir}',
        'patch': '📄 Patch: {patch_file}',
        'git_apply_running': '🔧 Running git apply...',
        'target_directory': '📁 Target directory:\n{source_dir}',
        'patched_repository': '📁 Patched repository:\n{source_dir}'},
 'it': {'check_started': '🔍 VERIFICA PATCH avviata...',
        'patch_error': '❌ Errore della patch',
        'update_started': 'Processo di aggiornamento avviato...',
        'updating': ' Aggiornamento in corso...',
        'target': '📁 Destinazione: {source_dir}',
        'patch': '📄 Patch: {patch_file}',
        'git_apply_running': '🔧 Esecuzione di git apply...',
        'target_directory': '📁 Directory di destinazione:\n{source_dir}',
        'patched_repository': '📁 Repository con patch applicata:\n{source_dir}'},
 'gr': {'check_started': '🔍 Ο ΕΛΕΓΧΟΣ PATCH ξεκίνησε...',
        'patch_error': '❌ Σφάλμα patch',
        'update_started': 'Η διαδικασία ενημέρωσης ξεκίνησε...',
        'updating': ' Ενημέρωση σε εξέλιξη...',
        'target': '📁 Προορισμός: {source_dir}',
        'patch': '📄 Patch: {patch_file}',
        'git_apply_running': '🔧 Εκτέλεση git apply...',
        'target_directory': '📁 Κατάλογος προορισμού:\n{source_dir}',
        'patched_repository': '📁 Αποθετήριο με εφαρμοσμένο patch:\n{source_dir}'},
 'pl': {'check_started': '🔍 Rozpoczęto SPRAWDZANIE POPRAWKI...',
        'patch_error': '❌ Błąd poprawki',
        'update_started': 'Rozpoczęto proces aktualizacji...',
        'updating': ' Trwa aktualizacja...',
        'target': '📁 Cel: {source_dir}',
        'patch': '📄 Poprawka: {patch_file}',
        'git_apply_running': '🔧 Wykonywanie git apply...',
        'target_directory': '📁 Katalog docelowy:\n{source_dir}',
        'patched_repository': '📁 Repozytorium z zastosowaną poprawką:\n{source_dir}'},
 'tr': {'check_started': '🔍 YAMA KONTROLÜ başlatıldı...',
        'patch_error': '❌ Yama hatası',
        'update_started': 'Güncelleme işlemi başlatıldı...',
        'updating': ' Güncelleniyor...',
        'target': '📁 Hedef: {source_dir}',
        'patch': '📄 Yama: {patch_file}',
        'git_apply_running': '🔧 git apply çalıştırılıyor...',
        'target_directory': '📁 Hedef dizin:\n{source_dir}',
        'patched_repository': '📁 Yama uygulanmış depo:\n{source_dir}'}}

def _patch_direct_text(owner, text_key, **kwargs):
    language = str(getattr(owner, "LANG", "de") or "de").strip().lower()[:2]
    language = "gr" if language == "el" else language
    texts = _PATCH_DIRECT_TEXTS.get(language, _PATCH_DIRECT_TEXTS["en"])
    return texts[text_key].format(**kwargs)

class PatchManagerPatchMixin:
    """Patch Manager Patch"""

    def setup_online_patch_ui(self, parent_layout):
        """Erstellt die UI für den Online-Download inklusive Sound-Feedback."""
        from PyQt6.QtWidgets import (
            QGroupBox,
            QVBoxLayout,
            QComboBox,
            QPushButton,
            QLabel,
        )
        import locale

        # Spracherkennung
        try:
            loc = locale.getlocale()[0] or locale.getdefaultlocale()[0] or "en"
            lang = loc[:2].lower()
        except:
            lang = "en"
        self.lang = lang  # Speichern für handle_online_patch_button

        # Lokalisierung
        if lang == "de":
            self.T_PATCH_TITLE = "🌐 Online Patch-Downloader"
            self.T_PATCH_SEL = "Quelle wählen:"
            self.T_PATCH_BTN = "Patch laden & prüfen"
        else:
            self.T_PATCH_TITLE = "🌐 Online Patch-Downloader"
            self.T_PATCH_SEL = "Select Source:"
            self.T_PATCH_BTN = "Download & Verify Patch"

        # UI Komponenten
        self.group_online = QGroupBox(self.T_PATCH_TITLE)
        layout_online = QVBoxLayout()

        self.combo_source = QComboBox()
        self.combo_source.addItems(ONLINE_PATCHES.keys())
        self.combo_source.setMinimumHeight(40)

        self.btn_online = icon_button('download', self.T_PATCH_BTN)
        self.btn_online.setMinimumHeight(40)
        self.btn_online.setStyleSheet(
            "font-weight: bold; background-color: #2c3e50; color: white;"
        )

        # FIX: Hier wurde der Funktionsname korrigiert von download_and_apply... zu handle_online_patch_button
        self.btn_online.clicked.connect(self.handle_online_patch_button)

        layout_online.addWidget(QLabel(self.T_PATCH_SEL))
        layout_online.addWidget(self.combo_source)
        layout_online.addWidget(self.btn_online)
        self.group_online.setLayout(layout_online)
        parent_layout.addWidget(self.group_online)

        # Sound-Feedback
        safe_play_func = globals().get("safe_play")
        if safe_play_func:
            safe_play_func("dialog-information.oga")

    def handle_online_patch_button(self):
        """Online-Patch herunterladen mit Statusmeldungen und echtem Download-Fortschritt."""

        from PyQt6.QtWidgets import QInputDialog, QMessageBox, QApplication
        from PyQt6.QtCore import QTimer
        import requests
        import re
        import os

        # ---------------------------------------------------------
        # Hilfsfunktionen
        # ---------------------------------------------------------

        def _(key, default):
            return getattr(self, "get_t", lambda x, y: y)(key, default)

        def set_status(text, value=None, color=None):
            """Progressbar aktualisieren und GUI sofort neu zeichnen."""
            if not pbar:
                return

            if value is not None:
                pbar.setValue(max(0, min(100, int(value))))

            pbar.setFormat(text)

            if color:
                pbar.setStyleSheet(
                    f"""
                    QProgressBar {{
                        text-align: center;
                        font-weight: 900;
                        border: 2px solid {color};
                        border-radius: 6px;
                        background-color: #111;
                        color: {color};
                        font-size: 13pt;
                    }}
                    QProgressBar::chunk {{
                        background-color: {color};
                        border-radius: 4px;
                    }}
                    """
                )

            pbar.show()
            pbar.repaint()
            QApplication.processEvents()

        def restore_style():
            if pbar:
                pbar.setValue(0)
                pbar.setFormat("%p%")
                pbar.setStyleSheet(
                    """
                    QProgressBar {
                        border: 1px solid #444;
                        border-radius: 8px;
                        background-color: #1A1A1A;
                        color: black;
                        text-align: center;
                        font-weight: bold;
                    }

                    QProgressBar::chunk {
                        background-color: qlineargradient(
                            x1:0, y1:0, x2:1, y2:0,
                            stop:0 #F37804,
                            stop:1 #FFD700
                        );
                        border-radius: 8px;
                    }
                    """
                )

        def play_sound(filename):
            safe_play_func = globals().get("safe_play")
            if safe_play_func:
                try:
                    safe_play_func(filename)
                except Exception:
                    pass

        # ---------------------------------------------------------
        # Sprache
        # ---------------------------------------------------------

        lang = str(
            getattr(
                self,
                "lang",
                getattr(self, "LANG", "en")
            )
        ).lower()[:2]

        is_de = lang == "de"

        # ---------------------------------------------------------
        # Progressbar
        # ---------------------------------------------------------

        pbar = getattr(self, "progress_bar", None)

        rainbow = (
            "qlineargradient("
            "x1:0, y1:0, x2:1, y2:0, "
            "stop:0.0 #FF0000, "
            "stop:0.2 #FF7F00, "
            "stop:0.4 #FFFF00, "
            "stop:0.6 #00FF00, "
            "stop:0.8 #0000FF, "
            "stop:1.0 #8B00FF"
            ");"
        )

        if pbar:
            pbar.setStyleSheet(
                f"""
                QProgressBar {{
                    text-align: center;
                    font-weight: 900;
                    border: 2px solid #222;
                    border-radius: 6px;
                    background-color: #111;
                    color: black;
                    font-size: 13pt;
                }}

                QProgressBar::chunk {{
                    background-color: {rainbow};
                    border-radius: 4px;
                }}
                """
            )

            pbar.setValue(0)
            pbar.setFormat(
                "🔍 " +
                _("patch_dl_wait", "Prüfe verfügbare Patches...")
            )
            pbar.show()
            pbar.repaint()
            QApplication.processEvents()

        # ---------------------------------------------------------
        # Texte
        # ---------------------------------------------------------

        T_CHECKING = (
            "🔍 " +
            _("patch_dl_wait", "Prüfe verfügbare Patches...")
        )

        T_FOUND = (
            "📦 " +
            _("patch_dl_found", "Patches gefunden")
        )

        T_START = (
            "🌐 " +
            _("patch_dl_start", "Download wird gestartet...")
        )

        T_DOWNLOADING = (
            "⬇️ " +
            _("patch_dl_downloading", "Download")
        )

        T_SAVING = (
            "💾 " +
            _("patch_dl_saving", "Speichere Patch...")
        )

        T_DONE = (
            "✅ " +
            _("patch_dl_done", "Patch erfolgreich heruntergeladen!")
        )

        T_CANCELLED = (
            "❌ " +
            _("patch_dl_cancelled", "Download abgebrochen.")
        )

        T_ERROR = (
            "❌ " +
            _("patch_dl_error", "Fehler beim Download")
        )

        # ---------------------------------------------------------
        # Sound + Status
        # ---------------------------------------------------------

        play_sound("dialog-information.oga")
        set_status(T_CHECKING, 10)

        # ---------------------------------------------------------
        # Patch-Liste holen
        # ---------------------------------------------------------

        patch_list = globals().get(
            "ONLINE_PATCHES",
            getattr(self, "ONLINE_PATCHES", {})
        )

        if not patch_list:
            play_sound("dialog-error.oga")

            set_status(
                "❌ " +
                _("patch_dl_no_patches", "Keine Patches verfügbar."),
                0,
                "#FF3333"
            )

            QMessageBox.warning(
                self,
                _("patch_dl_title", "Patch Download"),
                _("patch_dl_no_patches", "Es wurden keine Online-Patches gefunden.")
            )

            QTimer.singleShot(3000, restore_style)
            return

        # ---------------------------------------------------------
        # Versionen prüfen
        # ---------------------------------------------------------

        display_items = {}

        total_patches = len(patch_list)

        for index, (name, url) in enumerate(patch_list.items(), start=1):

            progress = 10 + int((index / total_patches) * 25)

            set_status(
                f"🔍 Prüfe {name}... {progress}%",
                progress
            )

            try:
                res = requests.get(
                    url,
                    headers={"Range": "bytes=0-511"},
                    timeout=5
                )

                res.raise_for_status()

                match = re.search(
                    r"patch version:\s*([\d\.-]+)",
                    res.text,
                    re.IGNORECASE
                )

                version = match.group(1) if match else "unknown"

                display_items[
                    f"{name} [{version}]"
                ] = (
                    url,
                    version,
                    name
                )

            except requests.RequestException:
                display_items[
                    f"{name} [Offline]"
                ] = (
                    url,
                    "unknown",
                    name
                )

            except Exception:
                display_items[
                    f"{name} [Fehler]"
                ] = (
                    url,
                    "unknown",
                    name
                )

        # ---------------------------------------------------------
        # Keine Ergebnisse
        # ---------------------------------------------------------

        if not display_items:
            play_sound("dialog-error.oga")

            set_status(
                "❌ Keine Patches gefunden",
                0,
                "#FF3333"
            )

            QMessageBox.warning(
                self,
                _("patch_dl_title", "Patch Download"),
                _("patch_dl_none", "Es konnten keine Patches gefunden werden.")
            )

            QTimer.singleShot(3000, restore_style)
            return

        set_status(
            f"📦 {T_FOUND}: {len(display_items)}",
            40
        )

        # ---------------------------------------------------------
        # Patch auswählen
        # ---------------------------------------------------------

        dialog = QInputDialog(self)

        dialog.setWindowTitle(
            _("patch_dl_title", "Patch Download")
        )

        dialog.setLabelText(
            _("patch_dl_select", "Wähle einen Patch:")
        )

        dialog.setComboBoxItems(
            list(display_items.keys())
        )

        dialog.setOkButtonText("OK")

        dialog.setCancelButtonText(
            _patch_rest_text(self, "message_400_12")
        )

        QApplication.processEvents()

        # ---------------------------------------------------------
        # Abbruch
        # ---------------------------------------------------------

        if not dialog.exec():

            play_sound("dialog-warning.oga")

            set_status(
                T_CANCELLED,
                100,
                "#FF3333"
            )

            QTimer.singleShot(
                500,
                lambda: (
                    set_status(T_CANCELLED, 0, "#FF3333")
                )
            )

            QTimer.singleShot(
                3000,
                restore_style
            )

            return

        # ---------------------------------------------------------
        # Auswahl auslesen
        # ---------------------------------------------------------

        item = dialog.textValue()

        if item not in display_items:
            play_sound("dialog-error.oga")

            set_status(
                "❌ Ungültige Patch-Auswahl",
                0,
                "#FF3333"
            )

            QTimer.singleShot(3000, restore_style)
            return

        url, version, original_name = display_items[item]
        variant = re.search(r"/oscam-emu-(802|803)\.patch$", url)

        # ---------------------------------------------------------
        # Download vorbereiten
        # ---------------------------------------------------------

        set_status(
            f"{T_START} {original_name}",
            45
        )

        QApplication.processEvents()

        # Dateiname sicher erzeugen
        clean_name = re.sub(
            r"[^a-zA-Z0-9_-]+",
            "_",
            original_name
        ).strip("_")

        if not clean_name:
            clean_name = "patch"

        if version == "unknown":
            file_name = f"{clean_name}.patch"
        else:
            file_name = f"{clean_name}_v{version}.patch"

        # ---------------------------------------------------------
        # Download
        # ---------------------------------------------------------

        downloaded_patch = None
        try:

            with requests.get(
                url,
                headers={"Accept-Encoding": "identity"},
                timeout=30,
                stream=True
            ) as response:

                response.raise_for_status()

                total_size = int(
                    response.headers.get(
                        "content-length",
                        0
                    )
                )

                downloaded = 0

                # Datei binär schreiben.
                # Dadurch funktioniert es auch mit ungewöhnlichen
                # Patch-Dateien.
                with tempfile.NamedTemporaryFile(dir=os.getcwd(), suffix=".patch",
                                                 delete=False) as file:
                    downloaded_patch = file.name

                    for chunk in response.iter_content(
                        chunk_size=64 * 1024
                    ):

                        if not chunk:
                            continue

                        file.write(chunk)

                        downloaded += len(chunk)

                        # -----------------------------------------
                        # Echter Prozentfortschritt
                        # -----------------------------------------

                        if total_size > 0:

                            percent = int(
                                downloaded * 100 / total_size
                            )

                            downloaded_mb = (
                                downloaded / 1024 / 1024
                            )

                            total_mb = (
                                total_size / 1024 / 1024
                            )

                            status = (
                                f"{T_DOWNLOADING}: "
                                f"{percent}%  "
                                f"({downloaded_mb:.1f} / "
                                f"{total_mb:.1f} MB)"
                            )

                            set_status(
                                status,
                                percent
                            )

                        else:

                            downloaded_mb = (
                                downloaded / 1024 / 1024
                            )

                            set_status(
                                f"{T_DOWNLOADING}: "
                                f"{downloaded_mb:.1f} MB",
                                50
                            )

            # -----------------------------------------------------
            # Speichern erfolgreich
            # -----------------------------------------------------

            set_status(
                T_SAVING,
                100
            )

            QApplication.processEvents()

            try:
                encoding = response.headers.get("Content-Encoding", "identity").lower()
                if total_size and encoding == "identity" and downloaded != total_size:
                    raise ValueError("Incomplete download")
                if variant:
                    with open(downloaded_patch, "rb") as file:
                        actual_version, emu_version = published_patch_version(file.readline(512))
                    if emu_version != int(variant[1]) or (
                        version != "unknown" and actual_version != version
                    ):
                        raise ValueError("Unexpected patch version")
                git_command(["apply", "--numstat", "--", downloaded_patch])
            except (ValueError, RuntimeError) as exc:
                raise ValueError(_("patch_download_integrity_error", "Patch integrity check failed.")) from exc

            skipped = import_source_patch(downloaded_patch, file_name, backup=True)
            file_size = os.path.getsize(file_name)
            if skipped:
                self.log(f"Git submodule changes skipped: {skipped}", "info")

            # -----------------------------------------------------
            # Erfolg
            # -----------------------------------------------------

            play_sound("complete.oga")

            set_status(
                f"✅ {T_DONE}  "
                f"{os.path.basename(file_name)}",
                100,
                "#00FF66"
            )

            QMessageBox.information(
                self,
                _("patch_dl_success_title", "Patch Download"),
                (
                    _("patch_dl_success", "Patch erfolgreich gespeichert.")
                    + "\n\n"
                    + f"📄 {os.path.abspath(file_name)}"
                    + "\n"
                    + f"📦 {file_size / 1024 / 1024:.2f} MB"
                )
            )

            # Nach Meldung wieder normale Progressbar
            QTimer.singleShot(
                3000,
                restore_style
            )

        # ---------------------------------------------------------
        # HTTP / Netzwerkfehler
        # ---------------------------------------------------------

        except requests.exceptions.Timeout:

            play_sound("dialog-error.oga")

            error_text = (
                _("patch_dl_timeout", "Zeitüberschreitung beim Download.")
            )

            set_status(
                f"❌ {error_text}",
                0,
                "#FF3333"
            )

            QMessageBox.critical(
                self,
                _("patch_dl_error_title", "Download-Fehler"),
                error_text
            )

            QTimer.singleShot(
                3000,
                restore_style
            )

        except requests.exceptions.HTTPError as e:

            play_sound("dialog-error.oga")

            error_text = (
                f"{T_ERROR}: HTTP {e.response.status_code}"
                if e.response is not None
                else str(e)
            )

            set_status(
                f"❌ {error_text}",
                0,
                "#FF3333"
            )

            QMessageBox.critical(
                self,
                _("patch_dl_error_title", "Download-Fehler"),
                error_text
            )

            QTimer.singleShot(
                3000,
                restore_style
            )

        except requests.exceptions.RequestException as e:

            play_sound("dialog-error.oga")

            error_text = (
                _("patch_dl_network_error", "Netzwerkfehler:")
                + f"\n{e}"
            )

            set_status(
                "❌ Netzwerkfehler",
                0,
                "#FF3333"
            )

            QMessageBox.critical(
                self,
                _("patch_dl_error_title", "Download-Fehler"),
                error_text
            )

            QTimer.singleShot(
                3000,
                restore_style
            )

        # ---------------------------------------------------------
        # Sonstige Fehler
        # ---------------------------------------------------------

        except Exception as e:

            play_sound("dialog-error.oga")

            error_text = (
                _("patch_dl_unknown_error", "Unerwarteter Fehler:")
                + f"\n{e}"
            )

            set_status(
                "❌ Fehler beim Patch-Download",
                0,
                "#FF3333"
            )

            QMessageBox.critical(
                self,
                _("patch_dl_error_title", "Download-Fehler"),
                error_text
            )

            QTimer.singleShot(
                3000,
                restore_style
            )

        finally:
            if downloaded_patch is not None:
                try:
                    os.unlink(downloaded_patch)
                except FileNotFoundError:
                    pass

    def run_patch_process(self, patch_data, is_dry_run=True):
        """Führt einen Patch-Test oder die echte Anwendung mit Diagnose aus."""

        # --- Final Label sofort ausblenden ---
        if hasattr(self, "hide_final_label"):
            self.hide_final_label()
        elif hasattr(self, "final_label") and self.final_label:
            self.final_label.hide()

        import subprocess
        import shutil

        action = _patch_execution_text(self, "dry_run" if is_dry_run else "application")
        cmd = ["patch", "-p1"]
        if is_dry_run:
            cmd.append("--dry-run")

        target_dir = os.path.abspath(
            os.path.expanduser(str(getattr(self, "local_oscam_path", os.getcwd())))
        )


        if not shutil.which("patch"):
            self.log(_patch_execution_text(self, "missing_program"), "error")
            return False

        if not os.path.isdir(target_dir):
            self.log(_patch_execution_text(self, "missing_target", target_dir=target_dir), "error")
            return False

        if not isinstance(patch_data, str) or not patch_data.strip():
            self.log(_patch_execution_text(self, "empty_patch"), "error")
            return False

        self.log(_patch_execution_text(self, "started", action=action, target_dir=target_dir), "info")

        try:
            payload, skipped = source_patch(
                patch_data.encode("utf-8"), gitlinks=indexed_gitlinks(target_dir, find_git_executable())
            )
            if skipped:
                self.log(f"Git submodule changes skipped: {skipped}", "info")
            process = subprocess.Popen(
                cmd,
                cwd=target_dir,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
            stdout, stderr = process.communicate(input=payload.decode("utf-8"), timeout=120)
            output = "\n".join(part.strip() for part in (stdout, stderr) if part and part.strip())

            if process.returncode == 0:
                self.log(_patch_execution_text(self, "completed", action=action), "success")
                if output:
                    self.log(output, "info")
                return True

            details = output or (_patch_rest_text(self, "message_807_33"))
            details_lower = details.lower()
            if any(term in details_lower for term in ("reversed (or previously applied)", "previously applied", "reversed patch")):
                hint = (_patch_rest_text(self, "message_810_24"))
            elif any(term in details_lower for term in ("can't find file", "cannot find file", "no file to patch")):
                hint = (_patch_rest_text(self, "message_812_24"))
            elif any(term in details_lower for term in ("hunk failed", "failed hunk", "malformed patch")):
                hint = (_patch_rest_text(self, "message_814_24"))
            else:
                hint = (_patch_rest_text(self, "message_816_24"))

            self.log(_patch_execution_text(self, "failed", action=action, code=process.returncode, hint=hint, target_dir=target_dir), "error")
            if output:
                self.log(output, "error")
            return False

        except subprocess.TimeoutExpired:
            try:
                process.kill()
                stdout, stderr = process.communicate()
            except Exception:
                stdout, stderr = "", ""
            self.log(_patch_execution_text(self, "timeout", action=action, target_dir=target_dir), "error")
            output = "\n".join(part.strip() for part in (stdout, stderr) if part and part.strip())
            if output:
                self.log(output, "error")
            return False
        except FileNotFoundError as exc:
            self.log(_patch_execution_text(self, "missing_command", error=exc), "error")
            return False
        except Exception as exc:
            self.log(_patch_execution_text(self, "execution_error", error_type=type(exc).__name__, error=exc), "error")
            return False

    def select_patch_path(self):
        """Öffnet Verzeichnis-Dialog mit Regenbogen-Progress, Sound und Auto-Reset zu Idle."""

        # --- Final-Label ausblenden ---
        if hasattr(self, "hide_final_label"):
            self.hide_final_label()
        elif hasattr(self, "final_label") and self.final_label:
            self.final_label.hide()
        import os
        from PyQt6.QtWidgets import QFileDialog, QApplication
        from PyQt6.QtCore import QTimer

        # 1. SETUP & SPRACHE
        lang = str(getattr(self, "LANG", "de")).lower()[:2]
        is_de = lang == "de"
        pbar = getattr(self, "progress_bar", None)

        # Lokalisierte Texte
        T_TITLE = _patch_rest_text(self, "message_875_18")
        T_LOAD = _patch_rest_text(self, "message_876_17")
        T_DONE = _patch_rest_text(self, "message_877_17")

        # --- SOUND START ---
        if "safe_play" in globals():
            safe_play("service-login.oga")

        # 2. REGENBOGEN-PROGRESS AKTIVIEREN
        if pbar:
            rainbow = (
                "qlineargradient(x1:0, y1:0, x2:1, y2:0, "
                "stop:0.0 #FF0000, stop:0.2 #FF7F00, stop:0.4 #FFFF00, "
                "stop:0.6 #00FF00, stop:0.8 #0000FF, stop:1.0 #8B00FF);"
            )
            pbar.setStyleSheet(
                f"""
                QProgressBar {{
                    text-align: center; font-weight: 900; border: 2px solid #222;
                    border-radius: 8px; background-color: #111; color: black; font-size: 14pt;
                }}
                QProgressBar::chunk {{ background: {rainbow}; border-radius: 6px; }}
            """
            )
            pbar.setFormat(f"📁 {T_LOAD}")
            pbar.setValue(20)
            pbar.show()
            QApplication.processEvents()

        # 3. DIALOG ÖFFNEN
        start_path = getattr(self, "OLD_PATCH_DIR", os.getcwd())
        directory = QFileDialog.getExistingDirectory(self, T_TITLE, start_path)

        if directory:
            directory = os.path.normpath(directory)

            # --- INTERNE WERTE UPDATEN ---
            # Wir nutzen save_config, um die Datei sicher zu schreiben
            new_cfg_data = {"s3_patch_path": directory, "old_patch_dir": directory}

            # Falls save_config existiert, nutzen wir sie (triggert auch Sound/Log)
            if "save_config" in globals():
                save_config(new_cfg_data, gui_instance=self)
            else:
                # Fallback falls save_config nicht global erreichbar
                self.cfg.update(new_cfg_data)
                self.OLD_PATCH_DIR = directory

            # Pfade für die App-Logik setzen
            self.OLD_PATCH_FILE = os.path.join(directory, "oscam-emu.patch")
            self.ALT_PATCH_FILE = os.path.join(directory, "oscam-emu.altpatch")

            if pbar:
                pbar.setValue(100)
                pbar.setFormat(f"✅ {T_DONE}")

            if "safe_play" in globals():
                safe_play("complete.oga")

            if hasattr(self, "log_message"):
                msg = (
                    _patch_dynamic_text(self, "new_path", directory=directory)
                )
                self.log_message(
                    f"<span style='color:#FFD700; font-weight:bold;'>{msg}</span>"
                )
        else:
            # Abgebrochen -> Kurzes Feedback
            if pbar:
                pbar.setValue(0)
                pbar.setFormat("❌" if is_de else "❌")

        # 4. AUTO-RESET ZU DEINEM NEUEN IDLE (mit den 5 Blinks)
        # Wir warten 2 Sekunden, damit der User das "Pfad gespeichert" lesen kann
        if hasattr(self, "pbar_idle"):
            QTimer.singleShot(2500, self.pbar_idle)

    def get_backup_excluded_dirs(self, project_dir):
        """Ermittelt geschützte Projektordner aus config.json."""
        import json
        from pathlib import Path

        project_dir = Path(project_dir).resolve()

        excluded_dirs = {
            "speedy_oscam_build",
            "speedy_bootstrap",
            "backup",
            "oscam-emu-git",
            "streamboard-git",
            "__pycache__",
        }

        config_file = project_dir / "config.json"

        try:
            with config_file.open("r", encoding="utf-8") as file:
                config = json.load(file)

            for key in (
                "s3_custom_path",
                "ncam_custom_path",
                "s4_custom_path",
            ):
                value = config.get(key)

                if not isinstance(value, str) or not value.strip():
                    continue

                custom_path = Path(value).resolve()

                # Nur Ordner ausschließen, die innerhalb des
                # Projektordners liegen, nicht externe Verzeichnisse.
                try:
                    relative = custom_path.relative_to(project_dir)
                except ValueError:
                    continue

                if relative.parts:
                    excluded_dirs.add(relative.parts[0])

        except (OSError, ValueError, TypeError) as exc:
            print(f"[BACKUP] config.json konnte nicht gelesen werden: {exc}")

        for child in project_dir.iterdir():
            if child.name.casefold().rstrip(' .').startswith('.speedy-provision-'):
                excluded_dirs.add(child.name)
        return excluded_dirs

    def create_gi_backup(self):
        """Erstellt ein geprüftes Backup mit Linux-Dateirechten.

        Schließt geschützte Ordner und Symlinks aus.
        Das bestehende Backup bleibt bis zum erfolgreichen Abschluss erhalten.
        """

        import os
        import json
        import stat
        import shutil
        import tempfile
        import zipfile

        from pathlib import Path
        from PyQt6.QtWidgets import QMessageBox

        project_dir = Path(__file__).resolve().parent.resolve()
        backup_dir = project_dir / "backup"
        backup_zip = backup_dir / "backup_git.zip"
        config_file = project_dir / "config.json"

        excluded_dirs = {
            "speedy_oscam_build",
            "speedy_bootstrap",
            "backup",
            ".git",
            "oscam-emu-git",
            "streamboard-git",
            "__pycache__",
            ".venv",
            "venv",
        }

        excluded_names = {name.casefold() for name in excluded_dirs}
        def is_excluded_dir(dirname):
            name = dirname.casefold()

            return (
                name.rstrip(' .') in excluded_names
                or name.rstrip(' .').startswith('.speedy-provision-')
                or 's3' in name
                or 's4' in name
            )
        def norm(path):
            return os.path.normcase(os.path.abspath(str(path)))

        def is_inside(path, parent):
            try:
                return os.path.commonpath(
                    [norm(path), norm(parent)]
                ) == norm(parent)
            except (ValueError, OSError):
                return False

        def add_to_archive(archive, source, arcname):
            """Schreibt Dateien mit Unix-Modus und ohne Symlink-Verfolgung."""
            source = Path(source)

            if source.is_symlink():
                return False

            file_stat = source.stat(follow_symlinks=False)

            if not (stat.S_ISREG(file_stat.st_mode)
                    or stat.S_ISDIR(file_stat.st_mode)):
                return False

            if stat.S_ISDIR(file_stat.st_mode):
                arcname = arcname.rstrip("/") + "/"

            info = zipfile.ZipInfo.from_file(
                source,
                arcname=arcname,
            )
            info.create_system = 3  # Unix
            info.external_attr = (file_stat.st_mode & 0xFFFF) << 16

            if stat.S_ISDIR(file_stat.st_mode):
                info.external_attr |= 0x10
                archive.writestr(info, b"")
            else:
                info.compress_type = zipfile.ZIP_DEFLATED
                with source.open("rb") as src:
                    with archive.open(info, "w") as dst:
                        shutil.copyfileobj(src, dst)

            return True

        temp_zip = None

        try:
            # --------------------------------------------------
            # 1. Konfiguration prüfen
            # --------------------------------------------------
            with config_file.open("r", encoding="utf-8") as file:
                config = json.load(file)

            if not isinstance(config, dict):
                raise ValueError(
                    _patch_backup_text(self, "invalid_config")
                )

            custom_paths = []

            for key in (
                "s3_custom_path",
                "ncam_custom_path",
                "s4_custom_path",
            ):
                value = config.get(key)

                if not isinstance(value, str) or not value.strip():
                    raise ValueError(
                        _patch_backup_text(self, "invalid_config_value", key=key)
                    )

                custom_path = Path(
                    value.strip()
                ).expanduser()

                if not custom_path.is_absolute():
                    custom_path = project_dir / custom_path

                custom_path = custom_path.resolve()

                if not is_inside(custom_path, project_dir):
                    raise ValueError(
                        _patch_backup_text(self, "outside_project", custom_path=custom_path)
                    )

                if norm(custom_path) == norm(project_dir):
                    raise ValueError(
                        _patch_backup_text(self, "project_root_forbidden", key=key)
                    )

                if norm(custom_path) not in {
                    norm(path) for path in custom_paths
                }:
                    custom_paths.append(custom_path)

            if len(custom_paths) != 3:
                raise ValueError(
                    _patch_backup_text(self, "distinct_folders")
                )

            # --------------------------------------------------
            # 2. Eindeutiges temporäres Archiv erstellen
            # --------------------------------------------------
            backup_dir.mkdir(parents=True, exist_ok=True)

            fd, temp_name = tempfile.mkstemp(
                prefix="backup_git.",
                suffix=".tmp.zip",
                dir=backup_dir,
            )
            os.close(fd)
            temp_zip = Path(temp_name)

            file_count = 0
            dir_count = 0

            # --------------------------------------------------
            # 3. Projektdateien archivieren
            # --------------------------------------------------
            with zipfile.ZipFile(
                temp_zip,
                mode="w",
                compression=zipfile.ZIP_DEFLATED,
            ) as archive:

                for root, dirs, files in os.walk(
                    project_dir,
                    topdown=True,
                    followlinks=False,
                ):
                    root_path = Path(root)
                    filtered_dirs = []

                    for dirname in dirs:
                        candidate = root_path / dirname

                        # s3-/s4-Ordner und geschützte Standardordner ausschließen.
                        if is_excluded_dir(dirname):
                            continue

                        if any(
                            norm(candidate) == norm(custom_path)
                            or is_inside(candidate, custom_path)
                            for custom_path in custom_paths
                        ):
                            continue

                        if candidate.is_symlink():
                            continue

                        filtered_dirs.append(dirname)

                    # Verzeichnisliste vor dem Abstieg einschränken.
                    dirs[:] = filtered_dirs

                    # Verzeichnismetadaten einschließlich Modus sichern.
                    for dirname in filtered_dirs:
                        candidate = root_path / dirname

                        relative_path = candidate.relative_to(
                            project_dir
                        ).as_posix()

                        if add_to_archive(
                            archive, candidate, relative_path
                        ):
                            dir_count += 1

                    for filename in files:
                        source_file = root_path / filename

                        # Symlinks und spezielle Dateitypen überspringen.
                        if source_file.is_symlink():
                            continue

                        if not is_inside(source_file, project_dir):
                            continue

                        if any(
                            is_inside(source_file, custom_path)
                            for custom_path in custom_paths
                        ):
                            continue

                        relative_path = source_file.relative_to(
                            project_dir
                        )
                        relative_parts = relative_path.parts

                        if any(
                            (
                                part.casefold().rstrip(' .')
                                in excluded_names
                                or part.casefold().rstrip(' .')
                                .startswith('.speedy-provision-')
                            )
                            for part in relative_parts
                        ):
                            continue

                        # Backup-Dateien niemals selbst archivieren.
                        if (
                            norm(source_file) == norm(backup_zip)
                            or source_file == temp_zip
                        ):
                            continue

                        if add_to_archive(
                            archive,
                            source_file,
                            relative_path.as_posix(),
                        ):
                            file_count += 1

            # --------------------------------------------------
            # 4. Archiv und Dateirechte überprüfen
            # --------------------------------------------------
            with zipfile.ZipFile(temp_zip, "r") as archive:
                bad_file = archive.testzip()

                if bad_file is not None:
                    raise RuntimeError(
                        _patch_backup_text(self, "zip_check_failed", bad_file=bad_file)
                    )

                for info in archive.infolist():
                    # Alle Einträge müssen Unix-Modi enthalten.
                    if info.create_system != 3:
                        raise RuntimeError(
                            _patch_backup_text(self, "unix_metadata_missing", filename=info.filename)
                        )

                    mode = (info.external_attr >> 16) & 0xFFFF

                    if not mode:
                        raise RuntimeError(
                            _patch_backup_text(self, "permissions_missing", filename=info.filename)
                        )

            # --------------------------------------------------
            # 5. Erst jetzt das bisherige Backup ersetzen
            # --------------------------------------------------
            os.replace(temp_zip, backup_zip)
            temp_zip = None

            QMessageBox.information(
                self,
                _patch_backup_text(self, "backup_success_title"),
                _patch_backup_text(self, "backup_success_body", backup_zip=backup_zip, dir_count=dir_count, file_count=file_count),
            )

            if hasattr(self, "log_message"):
                self.log_message(
                    f"Backup erstellt: {backup_zip} "
                    f"({file_count} Dateien, {dir_count} Verzeichnisse)"
                )

            return True

        except Exception as exc:
            # Nur das neue temporäre Archiv entfernen.
            # Das bisherige Backup wird nicht absichtlich verändert.
            if temp_zip is not None:
                try:
                    temp_zip.unlink(missing_ok=True)
                except OSError:
                    pass

            QMessageBox.critical(
                self,
                _patch_backup_text(self, "backup_failed_title"),
                _patch_backup_text(self, "backup_failed_body", exc=exc),
            )

            if hasattr(self, "log_message"):
                self.log_message(f"Backup-Fehler: {exc}")

            return False

    def _has_project_write_access(self, project_dir):
        """Prüft, ob der aktuelle Prozess im Projektordner schreiben darf."""
        import os
        import tempfile
        from pathlib import Path

        project_dir = Path(project_dir)

        try:
            with tempfile.NamedTemporaryFile(
                prefix=".write_test_",
                dir=str(project_dir),
                delete=True,
            ):
                pass
            return True
        except (OSError, PermissionError):
            return False

    def zip_patch(self, info_widget=None, progress_callback=None):
        """Erstellt ein ZIP des Patches mit Neon-Regenbogen-Progress und Auto-Reset."""

        # --- Final Label ausblenden ---
        if hasattr(self, "hide_final_label"):
            self.hide_final_label()
        elif hasattr(self, "final_label") and self.final_label:
            self.final_label.hide()

        from PyQt6.QtWidgets import QTextEdit, QApplication
        from PyQt6.QtCore import QTimer
        import zipfile
        import os

        # 1. Widget & ProgressBar Setup
        widget = (
            info_widget
            if isinstance(info_widget, QTextEdit)
            else getattr(self, "info_text", None)
        )
        lang = getattr(self, "LANG", "de").lower()[:2]
        is_de = lang == "de"
        pbar = getattr(self, "progress_bar", None)

        # --- Neon-Styles Definition ---
        STYLE_NEON = """
            QProgressBar {{
                border: 2px solid #444444;
                border-radius: 8px;
                background-color: #0A0A0A;
                color: {text_color};
                text-align: center;
                font-weight: 900;
                font-size: 20px;
                min-height: 35px;
            }}
            QProgressBar::chunk {{
                background-color: {chunk_color};
                border-radius: 6px;
            }}
        """
    
        RAINBOW_GRADIENT = (
            "qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0, "
            "stop:0 #FF00FF, stop:0.5 #00FFFF, stop:1 #39FF14)"
        )

        if pbar:
            pbar.setStyleSheet(STYLE_NEON.format(text_color="black", chunk_color=RAINBOW_GRADIENT))
            msg_zip = _patch_rest_text(self, "message_1413_22")
            pbar.setFormat(f"📦 {msg_zip} %p%")
            pbar.setValue(10)
            pbar.show()
            QApplication.processEvents()

        # Hilfsfunktionen
        def get_msg(key, default, **kwargs):
            # Annahme: TEXTS ist global definiert
            template = TEXTS.get(lang, {}).get(key, default)
            try: return template.format(**kwargs)
            except: return template

        def play_zip_sound(success=True):
            if "safe_play" in globals():
                safe_play("complete.oga" if success else "dialog-error.oga")

        # --- Eigentliche ZIP-Logik ---
        try:
            patch_file = globals().get("PATCH_FILE", "oscam-emu.patch")
            zip_file_path = globals().get("ZIP_FILE", "oscam-emu.patch.zip")

            if pbar: pbar.setValue(30)

            if not os.path.exists(patch_file):
                msg = get_msg("patch_file_missing", "Datei nicht gefunden: {path}", path=patch_file)
                if hasattr(self, "append_info"): self.append_info(widget, msg, "error")
                play_zip_sound(False)
                if pbar:
                    pbar.setStyleSheet(STYLE_NEON.format(text_color="#FF0000", chunk_color="#800"))
                    pbar.setValue(100)
                return

            if pbar: pbar.setValue(60)

            # Zippen
            with zipfile.ZipFile(zip_file_path, "w", compression=zipfile.ZIP_DEFLATED) as zipf:
                zipf.write(patch_file, os.path.basename(patch_file))

            if pbar: pbar.setValue(90)

            # Erfolgsmeldung
            msg = get_msg("zip_success", "✅ Patch erfolgreich gepackt: {zip_file}", zip_file=zip_file_path)
            if hasattr(self, "append_info"): self.append_info(widget, msg, "success")
            play_zip_sound(True)

            if pbar:
                done_msg = _patch_rest_text(self, "message_1460_27")
                pbar.setFormat(f"✅ {done_msg}")

        except Exception as e:
            if pbar:
                pbar.setStyleSheet(STYLE_NEON.format(text_color="#FF0000", chunk_color="#800"))
            msg = get_msg("zip_failed", "❌ Fehler beim Zippen: {error}", error=str(e))
            if hasattr(self, "append_info"): self.append_info(widget, msg, "error")
            play_zip_sound(False)

        # --- ABSCHLUSS & AUTO-RESET ---
        if pbar:
            pbar.setValue(100)
        
            def restore_pbar():
                pbar.setValue(0)
                pbar.setFormat("%p%")
                pbar.setStyleSheet("""
                    QProgressBar { 
                        border: 1px solid #444; border-radius: 8px; background-color: #1A1A1A; 
                        color: black; text-align: center; font-weight: bold; 
                    }
                    QProgressBar::chunk { 
                        background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #F37804, stop:1 #FFD700); 
                        border-radius: 8px; 
                    }
                """)

            QTimer.singleShot(3000, restore_pbar)

        if progress_callback:
            try: progress_callback(100)
            except: pass

        QApplication.processEvents()

    def edit_patch_header(self, info_widget=None, progress_callback=None):
        """Öffnet den Header-Editor mit Neon-Regenbogen-Progress, Sound und Sprach-Support."""

        # --- Final Label ausblenden ---
        if hasattr(self, "hide_final_label"):
            self.hide_final_label()
        elif hasattr(self, "final_label") and self.final_label:
            self.final_label.hide()

        import os
        from PyQt6.QtWidgets import (
            QDialog,
            QVBoxLayout,
            QTextEdit,
            QDialogButtonBox,
            QApplication,
        )
        from PyQt6.QtCore import QTimer

        # 1. Sprache & Progress Setup
        lang = str(getattr(self, "LANG", "de")).lower()[:2]
        is_de = lang == "de"
        pbar = getattr(self, "progress_bar", None)

        # Lokalisierte Texte
        T_LOADING = _patch_rest_text(self, "message_1521_20")
        T_SAVED = _patch_rest_text(self, "message_1522_18")
        T_CANCEL = _patch_rest_text(self, "message_1523_19")
        T_TITLE = "Patch-Header Editor"

        # --- Neon-Styles Definition ---
        STYLE_NEON = """
            QProgressBar {{
                border: 2px solid #444444;
                border-radius: 8px;
                background-color: #0A0A0A;
                color: {text_color};
                text-align: center;
                font-weight: 900;
                font-size: 20px;
                min-height: 35px;
            }}
            QProgressBar::chunk {{
                background-color: {chunk_color};
                border-radius: 6px;
            }}
        """
    
        RAINBOW_GRADIENT = (
            "qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0, "
            "stop:0 #FF00FF, stop:0.5 #00FFFF, stop:1 #39FF14)"
        )

        # --- SOUND BEIM ÖFFNEN ---
        if "safe_play" in globals():
            safe_play("service-login.oga")

        if pbar:
            pbar.setStyleSheet(STYLE_NEON.format(text_color="black", chunk_color=RAINBOW_GRADIENT))
            pbar.setFormat(f"📝 {T_LOADING}")
            pbar.setValue(20)
            pbar.show()
            QApplication.processEvents()

        # Pfad zur Datei sicherstellen
        base = getattr(self, "base_dir", os.getcwd())
        p_file = os.path.join(base, "oscam-emu.patch")

        if not os.path.exists(p_file):
            if pbar:
                pbar.setStyleSheet(STYLE_NEON.format(text_color="#FF0000", chunk_color="#800"))
                pbar.setFormat(_patch_rest_text(self, "message_1567_31"))
                pbar.setValue(100)
            if "safe_play" in globals():
                safe_play("dialog-error.oga")
            return

        # 2. Dialog erstellen
        dlg = QDialog(self)
        dlg.setWindowTitle(T_TITLE)
        dlg.resize(900, 700)
        ly = QVBoxLayout(dlg)

        edit = QTextEdit()
        # Matrix-Style: Schwarz mit grüner Schrift
        edit.setStyleSheet(
            "background-color: #000; color: #39FF14; font-family: monospace; font-size: 11pt; border: 1px solid #333;"
        )

        try:
            with open(p_file, "r", encoding="utf-8", errors="ignore") as f:
                edit.setPlainText(f.read())
            if pbar:
                pbar.setValue(60)
        except Exception:
            if pbar: pbar.setValue(0)
            return

        ly.addWidget(edit)

        # --- BUTTONS ---
        bb = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        btn_save = bb.button(QDialogButtonBox.StandardButton.Save)
        if btn_save: btn_save.setText(_patch_rest_text(self, "message_1599_38"))
        btn_cancel = bb.button(QDialogButtonBox.StandardButton.Cancel)
        if btn_cancel: btn_cancel.setText(_patch_rest_text(self, "message_1601_42"))

        bb.accepted.connect(dlg.accept)
        bb.rejected.connect(dlg.reject)
        ly.addWidget(bb)

        if pbar: pbar.setValue(90)

        # 3. Dialog ausführen
        result = dlg.exec()

        if result == QDialog.DialogCode.Accepted:
            try:
                if "safe_play" in globals(): safe_play("complete.oga")

                content = edit.toPlainText()
                with open(p_file, "w", encoding="utf-8") as f:
                    f.write(content)

                if pbar:
                    pbar.setValue(100)
                    pbar.setFormat(f"✅ {T_SAVED}")
            except Exception:
                if "safe_play" in globals(): safe_play("dialog-error.oga")
                if pbar:
                    pbar.setStyleSheet(STYLE_NEON.format(text_color="#FF0000", chunk_color="#800"))
        else:
            if "safe_play" in globals(): safe_play("dialog-error.oga")
            if pbar:
                pbar.setValue(0)
                pbar.setFormat(f"↩️ {T_CANCEL}")

        # 4. AUTO-RESET (nach 3 Sekunden zurück zum Standard Orange/Gold)
        def restore_pbar():
            if pbar:
                pbar.setValue(0)
                pbar.setFormat("%p%")
                pbar.setStyleSheet(
                    """
                    QProgressBar { 
                        border: 1px solid #444; border-radius: 8px; background-color: #1A1A1A; 
                        color: black; text-align: center; font-weight: bold; 
                    }
                    QProgressBar::chunk { 
                        background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #F37804, stop:1 #FFD700); 
                        border-radius: 8px; 
                    }
                """
                )

        QTimer.singleShot(3000, restore_pbar)
        if progress_callback: progress_callback(100)

    def check_patch(self, info_widget=None, progress_callback=None):
        """
        Prüft den erzeugten OSCam-Emu-Patch gegen den aktuellen
        Streamboard-OSCam-Quellcode.

        Der erzeugte Patch besitzt einen eigenen 3-zeiligen Header.
        Dieser Header wird für git apply temporär entfernt.

        Es werden KEINE Änderungen am Repository vorgenommen.
        Es wird ausschließlich ausgeführt:

            git apply --check --binary

        Dadurch wird nur geprüft, ob der Patch sauber anwendbar ist.
        """

        import os
        import tempfile

        from PyQt6.QtWidgets import QApplication

        ui_debug(
            "[PATCH CHECK] check_patch() START",
            flush=True
        )

        # ---------------------------------------------------------
        # Info-Widget bestimmen
        # ---------------------------------------------------------

        if info_widget is None:
            info_widget = getattr(
                self,
                "info_text",
                None
            )

        lang = getattr(
            self,
            "LANG",
            "de"
        ).lower()

        is_de = lang == "de"

        # ---------------------------------------------------------
        # Final-Label ausblenden
        # ---------------------------------------------------------

        if hasattr(self, "hide_final_label"):
            try:
                self.hide_final_label()
            except Exception:
                pass

        # ---------------------------------------------------------
        # Logging
        # ---------------------------------------------------------

        def write_log(text, level="info"):

            print(
                f"[PATCH CHECK] {text}",
                flush=True
            )

            try:
                self.append_info(
                    info_widget,
                    str(text),
                    level
                )

            except Exception as exc:

                print(
                    "[PATCH CHECK] append_info Fehler:",
                    exc,
                    flush=True
                )

                try:
                    if info_widget is not None:
                        info_widget.append(
                            str(text)
                        )
                except Exception:
                    pass

        # ---------------------------------------------------------
        # ProgressBar
        # ---------------------------------------------------------

        pbar = getattr(
            self,
            "progress_bar",
            None
        )

        def update_p(
            value,
            error=False,
            text=None
        ):

            try:

                if pbar:

                    pbar.setValue(
                        int(value)
                    )

                    if error:

                        pbar.setFormat(
                            _patch_direct_text(self, "patch_error")
                        )

                    elif text:

                        pbar.setFormat(
                            str(text)
                        )

                    else:

                        pbar.setFormat(
                            "%p%"
                        )

                    pbar.show()

            except Exception:
                pass

            if progress_callback:

                try:

                    progress_callback(
                        int(value)
                    )

                except Exception:
                    pass

            try:
                QApplication.processEvents()
            except Exception:
                pass

        # ---------------------------------------------------------
        # Sound
        # ---------------------------------------------------------

        def play_check_sound(success=True):

            try:

                if "safe_play" in globals():

                    globals()["safe_play"](
                        "complete.oga"
                        if success
                        else
                        "dialog-error.oga"
                    )

            except Exception:
                pass

        # ---------------------------------------------------------
        # Einheitliche Fehlerbehandlung
        # ---------------------------------------------------------

        def check_failed(message):

            write_log(
                "❌ " + str(message),
                "error"
            )

            update_p(
                100,
                error=True,
                text=(
                    _patch_rest_text(self, "message_1841_20")
                )
            )

            play_check_sound(
                False
            )

            return False

        # ---------------------------------------------------------
        # START
        # ---------------------------------------------------------

        write_log(
            _patch_direct_text(self, "check_started"),
            "info"
        )

        update_p(
            5,
            text=(
                _patch_rest_text(self, "message_1866_16")
            )
        )

        # =========================================================
        # PATCH_FILE
        # =========================================================

        
        patch_file = (
            getattr(self, "PATCH_FILE", None)
            or globals().get("PATCH_FILE")
        )

        if not patch_file:
            try:
                from paths import PATCH_FILE as CONFIG_PATCH_FILE
                patch_file = CONFIG_PATCH_FILE
            except (ImportError, AttributeError):
                patch_file = None

        if not patch_file:
            return check_failed(
                "PATCH_FILE ist nicht konfiguriert. "
                "Der Pfad konnte auch nicht aus paths.py gelesen werden."
            )


        if not patch_file:

            return check_failed(
                "PATCH_FILE ist nicht konfiguriert."
            )

        patch_file = os.path.abspath(
            os.path.expanduser(
                os.path.expandvars(
                    str(patch_file)
                )
            )
        )

        write_log(
            _patch_check_text(self, "patch_file", patch_file=patch_file),
            "info"
        )

        # ---------------------------------------------------------
        # Patch vorhanden?
        # ---------------------------------------------------------

        if not os.path.isfile(
            patch_file
        ):

            return check_failed(
                _patch_check_text(self, "file_missing", patch_file=patch_file)
            )

        # ---------------------------------------------------------
        # Patch-Größe
        # ---------------------------------------------------------

        try:

            patch_size = os.path.getsize(
                patch_file
            )

        except Exception as exc:

            return check_failed(
                _patch_check_text(self, "file_unreadable", exc=exc)
            )

        if patch_size <= 0:

            return check_failed(
                _patch_check_text(self, "file_empty")
            )

        write_log(
            _patch_check_text(self, "file_found"),
            "success"
        )

        write_log(
            _patch_check_text(self, "file_size", size=f"{patch_size:,}".replace(",", ".")),
            "success"
        )

        update_p(
            20,
            text=(
                _patch_rest_text(self, "message_1966_16")
            )
        )

       
        # =========================================================
        # STREAMREPO
        # =========================================================

        streamboard_repo = (
            globals().get("STREAMREPO")
            or getattr(self, "STREAMREPO", None)
        )

        if not streamboard_repo:
            try:
                from paths import STREAMREPO as CONFIG_STREAMREPO
                streamboard_repo = CONFIG_STREAMREPO
            except (ImportError, AttributeError):
                streamboard_repo = None

        if not streamboard_repo:
            try:
                from paths import TEMP_REPO as CONFIG_TEMP_REPO
                streamboard_repo = CONFIG_TEMP_REPO
            except (ImportError, AttributeError):
                streamboard_repo = None

        if not streamboard_repo:
            return check_failed(
                _patch_repository_text(self, "repo_not_configured")
            )

        streamboard_repo = os.path.abspath(
            os.path.expanduser(
                os.path.expandvars(
                    str(streamboard_repo)
                )
            )
        )

        write_log(
            _patch_repository_text(self, "repo_target"),
            "info"
        )

        write_log(
            f"   {streamboard_repo}",
            "info"
        )

        if not os.path.isdir(
            os.path.join(streamboard_repo, ".git")
        ):
            return check_failed(
                _patch_repository_text(self, "repo_invalid", streamboard_repo=streamboard_repo)
            )


        # ---------------------------------------------------------
        # Repository vorhanden?
        # ---------------------------------------------------------

        if not os.path.isdir(
            streamboard_repo
        ):

            return check_failed(
                _patch_repository_text(self, "repo_missing", streamboard_repo=streamboard_repo)
            )

        update_p(
            30,
            text=(
                _patch_rest_text(self, "message_2047_16")
            )
        )

        # =========================================================
        # GIT REPOSITORY PRÜFEN
        # =========================================================

        try:

            write_log(
                _patch_repository_text(self, "repo_checking"),
                "info"
            )

            result = git_command(
                [
                    "rev-parse",
                    "--is-inside-work-tree"
                ],
                cwd=streamboard_repo,
                allowed_returncodes=(0,),
                timeout=60
            )

            if (
                (result.stdout or "")
                .strip()
                .lower()
                != "true"
            ):

                raise RuntimeError(
                    "Das Streamboard-Verzeichnis ist "
                    "kein Git-Repository."
                )

            write_log(
                _patch_repository_text(self, "repo_detected"),
                "success"
            )

        except Exception as exc:

            return check_failed(
                _patch_repository_text(self, "repo_check_failed", exc=exc)
            )

        # =========================================================
        # AKTUELLEN STREAMBOARD-HEAD ERMITTELN
        # =========================================================

        try:

            result = git_command(
                [
                    "rev-parse",
                    "HEAD"
                ],
                cwd=streamboard_repo,
                allowed_returncodes=(0,),
                timeout=60
            )

            streamboard_commit = (
                result.stdout or ""
            ).strip()

            if not streamboard_commit:

                raise RuntimeError(
                    "Streamboard-HEAD konnte "
                    "nicht ermittelt werden."
                )

            write_log(
                _patch_repository_text(self, "current_head"),
                "success"
            )

            write_log(
                f"   {streamboard_commit}",
                "info"
            )

        except Exception as exc:

            return check_failed(
                _patch_repository_text(self, "head_failed", exc=exc)
            )

        update_p(
            40,
            text=(
                _patch_rest_text(self, "message_2148_16")
            )
        )

        # =========================================================
        # PATCH EINLESEN
        # =========================================================

        temporary_patch = None

        try:

            write_log(
                _patch_check_text(self, "reading_file"),
                "info"
            )

            with open(patch_file, "rb") as handle:
                content, skipped = source_patch(
                    handle.read(), gitlinks=indexed_gitlinks(streamboard_repo, find_git_executable())
                )
            if skipped:
                write_log(f"Git submodule changes skipped: {skipped}", "info")

        except Exception as exc:

            return check_failed(
                _patch_check_text(self, "read_failed", exc=exc)
            )

        update_p(
            50,
            text=(
                _patch_rest_text(self, "message_2187_16")
            )
        )

        # =========================================================
        # HEADER ENTFERNEN
        # =========================================================

        marker = re.search(rb"(?m)^diff --git ", content)
        position = marker.start() if marker else -1

        if position < 0:

            return check_failed(
                _patch_check_text(self, "diff_missing")
            )

        header = content[
            :position
        ].strip()

        git_patch = content[
            position:
        ]

        if not git_patch.strip():

            return check_failed(
                _patch_check_text(self, "diff_empty")
            )

        if header:

            write_log(
                _patch_check_text(self, "header_removed"),
                "success"
            )

            write_log(
                _patch_repository_text(self, "diff_position", position=position),
                "info"
            )

        else:

            write_log(
                _patch_check_text(self, "header_missing"),
                "info"
            )

        # =========================================================
        # TEMPORÄRE PATCH-DATEI
        # =========================================================

        try:

            temp_handle = tempfile.NamedTemporaryFile(
                mode="wb",
                suffix=".patch",
                prefix="oscam_patch_check_",
                delete=False
            )

            temporary_patch = temp_handle.name

            try:

                temp_handle.write(
                    git_patch
                )

            finally:

                temp_handle.close()

            temporary_size = os.path.getsize(
                temporary_patch
            )

            if temporary_size <= 0:

                raise RuntimeError(
                    "Temporäre Git-Patch-Datei ist leer."
                )

            write_log(
                _patch_repository_text(self, "temp_created"),
                "success"
            )

            write_log(
                f"   {temporary_patch}",
                "info"
            )

            write_log(
                _patch_repository_text(self, "temp_size", size=f"{temporary_size:,}".replace(",", ".")),
                "info"
            )

        except Exception as exc:

            return check_failed(
                _patch_repository_text(self, "temp_failed", exc=exc)
            )

        update_p(
            65,
            text=(
                _patch_rest_text(self, "message_2311_16")
            )
        )

        # =========================================================
        # GIT APPLY --CHECK
        # =========================================================

        try:

            write_log(
                "",
                "info"
            )

            write_log(
                _patch_repository_text(self, "check_command"),
                "info"
            )

            write_log(
                "   git apply --check --binary",
                "info"
            )

            write_log(
                _patch_repository_text(self, "repo_label"),
                "info"
            )

            write_log(
                f"   {streamboard_repo}",
                "info"
            )

            write_log(
                _patch_repository_text(self, "no_changes"),
                "info"
            )

            result = git_command(
                [
                    "apply",
                    "--check",
                    "--binary",
                    temporary_patch
                ],
                cwd=streamboard_repo,
                allowed_returncodes=(0, 1),
                timeout=600
            )

            stdout = (
                result.stdout or ""
            ).strip()

            stderr = (
                result.stderr or ""
            ).strip()

            update_p(
                85,
                text=(
                    _patch_rest_text(self, "message_2377_20")
                )
            )

            # =====================================================
            # ERFOLG
            # =====================================================

            if result.returncode == 0:

                write_log(
                    "",
                    "info"
                )

                write_log(
                    "════════════════════════════════════════════",
                    "info"
                )

                write_log(
                    _patch_result_text(self, "check_success"),
                    "success"
                )

                write_log(
                    _patch_result_text(self, "patch_applicable"),
                    "success"
                )

                write_log(
                    f"✓ Streamboard-HEAD: "
                    f"{streamboard_commit}",
                    "info"
                )

                write_log(
                    _patch_result_text(self, "git_check_success"),
                    "success"
                )

                if stdout:

                    write_log(
                        stdout,
                        "info"
                    )

                write_log(
                    "════════════════════════════════════════════",
                    "info"
                )

                update_p(
                    100,
                    text=_patch_result_text(self, "patch_ok")
                )

                if pbar:

                    try:

                        pbar.setFormat(
                            _patch_result_text(self, "patch_ok")
                        )

                    except Exception:
                        pass

                play_check_sound(
                    True
                )

                print(
                    "[PATCH CHECK] ERFOLGREICH",
                    flush=True
                )

                return True

            # =====================================================
            # FEHLER
            # =====================================================

            error_text = (
                stderr
                or stdout
                or
                _patch_result_text(self, "git_returncode", code=result.returncode)
            )

            write_log(
                "",
                "info"
            )

            write_log(
                "════════════════════════════════════════════",
                "info"
            )

            write_log(
                _patch_result_text(self, "check_failed"),
                "error"
            )

            write_log(
                _patch_result_text(self, "patch_not_applicable"),
                "error"
            )

            write_log(
                f"Streamboard-HEAD: "
                f"{streamboard_commit}",
                "info"
            )

            write_log(
                "",
                "info"
            )

            write_log(
                _patch_result_text(self, "git_error"),
                "error"
            )

            write_log(
                error_text,
                "error"
            )

            write_log(
                "════════════════════════════════════════════",
                "info"
            )

            update_p(
                100,
                error=True,
                text=_patch_result_text(self, "patch_error")
            )

            if pbar:

                try:

                    pbar.setFormat(
                        _patch_result_text(self, "patch_error")
                    )

                except Exception:
                    pass

            play_check_sound(
                False
            )

            print(
                "[PATCH CHECK] FEHLGESCHLAGEN",
                flush=True
            )

            return False

        except Exception as exc:

            write_log(
                _patch_result_text(self, "execution_error"),
                "error"
            )

            write_log(
                str(exc),
                "error"
            )

            update_p(
                100,
                error=True,
                text=_patch_result_text(self, "patch_error")
            )

            if pbar:

                try:

                    pbar.setFormat(
                        _patch_result_text(self, "patch_error")
                    )

                except Exception:
                    pass

            play_check_sound(
                False
            )

            print(
                "[PATCH CHECK] EXCEPTION:",
                exc,
                flush=True
            )

            return False

        finally:

            # -----------------------------------------------------
            # Temporäre Datei löschen
            # -----------------------------------------------------

            if temporary_patch:

                try:

                    if os.path.isfile(
                        temporary_patch
                    ):

                        os.remove(
                            temporary_patch
                        )

                        print(
                            "[PATCH CHECK] "
                            "Temporäre Patch-Datei gelöscht.",
                            flush=True
                        )

                except Exception as exc:

                    print(
                        "[PATCH CHECK] "
                        "Temporäre Patch-Datei konnte "
                        f"nicht gelöscht werden: {exc}",
                        flush=True
                    )

            ui_debug(
                "[PATCH CHECK] check_patch() ENDE",
                flush=True
            )

    def create_option_button(
        self, key, text, color="#FFFFFF", fg="black", callback=None
    ):
        """
        Erstellt einen stylischen Option-Button für die GUI.
        - key: eindeutiger Button-Key
        - text: Anzeige-Text
        - color: Hintergrundfarbe (Hex)
        - fg: Textfarbe (Hex)
        - callback: Funktion beim Klick, bekommt info_widget + progress_callback übergeben
        """
        btn = icon_button(action_icon(key), text)
        btn.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setMinimumHeight(self.BUTTON_HEIGHT)
        btn.setStyleSheet(
            f"""
            QPushButton {{
                background-color: {color};
                color: {fg};
                border-radius: {self.BUTTON_RADIUS}px;
            }}
            QPushButton:hover {{
                background-color: {self.adjust_color(color, 1.2)};
            }}
            QPushButton:pressed {{
                background-color: {self.adjust_color(color, 0.85)};
            }}
        """
        )

        # Click Event mit info_widget & progress_callback
        if callback:
            btn.clicked.connect(
                lambda checked=False: callback(
                    info_widget=self.info_text, progress_callback=None
                )
            )

        return btn

    def on_header_clicked(self, event):
        """Wird aufgerufen, wenn man auf den blinkenden Balken klickt."""
        if (
            hasattr(self, "pulse_anim")
            and self.pulse_anim.state() == QPropertyAnimation.State.Running
        ):

            # Sofortiges Feedback im Log (Nutzt deine append_info)
            self.append_info(_patch_direct_text(self, "update_started"), "info")

            self.pulse_anim.stop()
            if self.header_container.graphicsEffect():
                self.header_container.setGraphicsEffect(None)

            self.header_label.setText(_patch_direct_text(self, "updating"))

            # Start des Pulls
            self.run_git_pull()

    def apply_patch(self, info_widget=None, progress_callback=None):
        """
        Wendet den OSCam-Emu-Patch auf das konfigurierte
        Streamboard-OSCam-Quellverzeichnis an.

        Das Zielverzeichnis wird ausschließlich über STREAMREPO
        bestimmt.

        Erwartetes Verzeichnis:
            <PLUGIN_DIR>\\streamboard-git
        """

        if hasattr(self, "hide_final_label"):
            try:
                self.hide_final_label()
            except Exception:
                pass

        import os
        from PyQt6.QtWidgets import QApplication

        # ---------------------------------------------------------
        # Info-Widget
        # ---------------------------------------------------------

        info_widget = (
            info_widget
            if info_widget is not None
            else getattr(
                self,
                "info_text",
                None
            )
        )

        # ---------------------------------------------------------
        # Sprache
        # ---------------------------------------------------------

        lang = getattr(
            self,
            "LANG",
            "de"
        ).lower()

        # ---------------------------------------------------------
        # ProgressBar
        # ---------------------------------------------------------

        pbar = getattr(
            self,
            "progress_bar",
            None
        )

        rainbow = (
            "qlineargradient("
            "x1:0, y1:0, x2:1, y2:0, "
            "stop:0.0 #FF0000, "
            "stop:0.2 #FF7F00, "
            "stop:0.4 #FFFF00, "
            "stop:0.6 #00FF00, "
            "stop:0.8 #0000FF, "
            "stop:1.0 #8B00FF"
            ");"
        )

        style_rainbow = f"""
            QProgressBar {{
                text-align: center;
                font-weight: 900;
                border: 2px solid #222;
                border-radius: 6px;
                background-color: #111;
                color: black;
                font-size: 14pt;
            }}

            QProgressBar::chunk {{
                background: {rainbow};
                border-radius: 4px;
            }}
        """

        style_error = """
            QProgressBar {
                text-align: center;
                font-weight: 900;
                border: 2px solid #500;
                border-radius: 6px;
                background-color: #111;
                color: #FF0000;
                font-size: 14pt;
            }

            QProgressBar::chunk {
                background: #800;
                border-radius: 4px;
            }
        """

        def update_p(value, is_err=False):
            """Aktualisiert ProgressBar und optionalen Callback."""

            if pbar:
                try:
                    pbar.setFormat("%p%")
                    pbar.setStyleSheet(
                        style_error
                        if is_err
                        else style_rainbow
                    )
                    pbar.setValue(value)
                    pbar.show()
                except Exception:
                    pass

            if progress_callback:
                try:
                    progress_callback(value)
                except Exception:
                    pass

            try:
                QApplication.processEvents()
            except Exception:
                pass

        def play_apply_sound(success=True):
            """Spielt Abschluss- bzw. Fehlerton."""

            try:
                safe_play = globals().get(
                    "safe_play"
                )

                if safe_play:
                    safe_play(
                        "complete.oga"
                        if success
                        else "dialog-error.oga"
                    )
            except Exception:
                pass

        # =========================================================
        # KONFIGURATION
        # =========================================================

        patch_file = globals().get(
            "PATCH_FILE",
            getattr(
                self,
                "PATCH_FILE",
                ""
            )
        )

        # ---------------------------------------------------------
        # WICHTIG:
        # Das OSCam-Quellverzeichnis kommt ausschließlich
        # aus STREAMREPO.
        # ---------------------------------------------------------

        source_dir = globals().get(
            "STREAMREPO",
            ""
        )

        if not source_dir:
            source_dir = getattr(
                self,
                "STREAMREPO",
                ""
            )

        # ---------------------------------------------------------
        # PATCH_FILE prüfen
        # ---------------------------------------------------------

        if not patch_file:
            self.append_info(
                info_widget,
                _patch_apply_text(self, "patch_not_configured"),
                "error"
            )

            update_p(
                100,
                True
            )

            play_apply_sound(
                False
            )

            return False

        # ---------------------------------------------------------
        # STREAMREPO prüfen
        # ---------------------------------------------------------

        if not source_dir:
            self.append_info(
                info_widget,
                (
                    _patch_apply_text(self, "repository_not_configured")
                ),
                "error"
            )

            update_p(
                100,
                True
            )

            play_apply_sound(
                False
            )

            return False

        # ---------------------------------------------------------
        # Pfade normalisieren
        # ---------------------------------------------------------

        patch_file = os.path.abspath(
            os.path.expanduser(
                os.path.expandvars(
                    str(patch_file)
                )
            )
        )

        source_dir = os.path.abspath(
            os.path.expanduser(
                os.path.expandvars(
                    str(source_dir)
                )
            )
        )

        # ---------------------------------------------------------
        # Start
        # ---------------------------------------------------------

        update_p(10)

        self.append_info(
            info_widget,
            _patch_apply_text(self, "source_directory", source_dir=source_dir),
            "info"
        )

        # ---------------------------------------------------------
        # Patch-Datei prüfen
        # ---------------------------------------------------------

        if not os.path.isfile(
            patch_file
        ):
            msg = self.get_t(
                "patch_file_missing",
                "❌ Patch-Datei fehlt!"
            ).format(
                path=patch_file
            )

            self.append_info(
                info_widget,
                msg,
                "error"
            )

            update_p(
                100,
                True
            )

            play_apply_sound(
                False
            )

            if pbar:
                try:
                    pbar.setFormat(
                        _patch_apply_text(self, "file_missing")
                    )
                except Exception:
                    pass

            return False

        # ---------------------------------------------------------
        # OSCam-Verzeichnis prüfen
        # ---------------------------------------------------------

        if not os.path.isdir(
            source_dir
        ):
            self.append_info(
                info_widget,
                (
                    _patch_apply_text(self, "source_not_found", source_dir=source_dir)
                ),
                "error"
            )

            update_p(
                100,
                True
            )

            play_apply_sound(
                False
            )

            return False

        # =========================================================
        # OSCAM QUELLCODE PRÜFEN
        # =========================================================

        required_files = (
            "Makefile",
            "oscam.c",
            "globals.h"
        )

        missing_files = [
            filename
            for filename in required_files
            if not os.path.isfile(
                os.path.join(
                    source_dir,
                    filename
                )
            )
        ]

        if missing_files:
            self.append_info(
                info_widget,
                (
                    _patch_apply_text(self, "incomplete_source", source_dir=source_dir)
                    + "\n".join(
                        f"• {filename}"
                        for filename in missing_files
                    )
                ),
                "error"
            )

            update_p(
                100,
                True
            )

            play_apply_sound(
                False
            )

            return False

        # ---------------------------------------------------------
        # Logger
        # ---------------------------------------------------------

        def logger(
            text,
            level="info"
        ):
            try:
                self.append_info(
                    info_widget,
                    text,
                    level
                )
            except Exception:
                pass

        # =========================================================
        # STARTMELDUNG
        # =========================================================

        start_msg = self.get_t(
            "executing_git_apply",
            "🚀 Wende Patch an..."
        ).format(
            patch=os.path.basename(
                patch_file
            )
        )

        self.append_info(
            info_widget,
            start_msg,
            "warning"
        )

        self.append_info(
            info_widget,
            _patch_direct_text(self, "target", source_dir=source_dir),
            "info"
        )

        self.append_info(
            info_widget,
            _patch_direct_text(self, "patch", patch_file=patch_file),
            "info"
        )

        update_p(40)

        # =========================================================
        # PATCH ANWENDEN
        # =========================================================

        try:

            self.append_info(
                info_widget,
                _patch_direct_text(self, "git_apply_running"),
                "info"
            )

            from git_manager import git_command

            with temporary_source_patch(
                patch_file, gitlinks=indexed_gitlinks(source_dir, find_git_executable())
            ) as (normalized_patch, skipped):
                if skipped:
                    logger(f"Git submodule changes skipped: {skipped}")
                result = git_command(
                    ["apply", "--binary", normalized_patch],
                    cwd=source_dir,
                    allowed_returncodes=(0, 1),
                )
            code = result.returncode
            if result.stderr:
                logger(result.stderr.strip(), "error" if code else "warning")

            # -----------------------------------------------------
            # ERFOLG
            # -----------------------------------------------------

            if code == 0:

                self.append_info(
                    info_widget,
                    self.get_t(
                        "patch_emu_git_done",
                        _patch_apply_text(self, "apply_success")
                    ),
                    "success"
                )

                self.append_info(
                    info_widget,
                    _patch_direct_text(self, "patched_repository", source_dir=source_dir),
                    "success"
                )

                update_p(100)

                play_apply_sound(
                    True
                )

                if pbar:
                    try:
                        pbar.setFormat(
                            _patch_apply_text(self, "patch_applied")
                        )
                    except Exception:
                        pass

                return True

            # -----------------------------------------------------
            # GIT APPLY FEHLER
            # -----------------------------------------------------

            self.append_info(
                info_widget,
                self.get_t(
                    "patch_emu_git_apply_failed",
                    _patch_apply_text(self, "apply_failed")
                ),
                "error"
            )

            self.append_info(
                info_widget,
                (
                    _patch_direct_text(self, "target_directory", source_dir=source_dir)
                ),
                "error"
            )

            self.append_info(
                info_widget,
                (
                    _patch_apply_text(self, "patch_file", patch_file=patch_file)
                ),
                "error"
            )

            update_p(
                100,
                True
            )

            play_apply_sound(
                False
            )

            if pbar:
                try:
                    pbar.setFormat(
                        _patch_apply_text(self, "apply_error")
                    )
                except Exception:
                    pass

            return False

        # =========================================================
        # SCHWERER FEHLER
        # =========================================================

        except Exception as exc:

            self.append_info(
                info_widget,
                (
                    _patch_apply_text(self, "critical_apply_error", exc=exc)
                ),
                "error"
            )

            update_p(
                100,
                True
            )

            play_apply_sound(
                False
            )

            if pbar:
                try:
                    pbar.setFormat(
                        _patch_apply_text(self, "apply_error")
                    )
                except Exception:
                    pass

            return False

        # =========================================================
        # ABSCHLUSS
        # =========================================================

        finally:

            try:
                QApplication.processEvents()
            except Exception:
                pass

    def select_ncam_patch_path_manually(self):
        """Wählt ausschließlich den Patch-Ordner für S3-NCam-Bonecrew."""
        from PyQt6.QtWidgets import QMessageBox

        is_de = str(getattr(self, "LANG", "de")).lower()[:2] == "de"
        current = getattr(self, "NCAM_PATCH_PATH", "") or getattr(self, "OLD_PATCH_DIR", os.getcwd())
        title = _patch_rest_text(self, "message_3265_16")
        directory = QFileDialog.getExistingDirectory(self, title, current)
        if not directory:
            return
        directory = os.path.normpath(directory)
        if not isinstance(getattr(self, "cfg", None), dict):
            self.cfg = {}
        saved = save_config({"ncam_patch_path": directory}, gui_instance=self, silent=True)
        if saved is False:
            QMessageBox.warning(
                self, _patch_rest_text(self, "message_3275_22"),
                (_patch_rest_text(self, "message_3276_17")) + directory,
            )
            return
        self.NCAM_PATCH_PATH = directory
        self.cfg["ncam_patch_path"] = directory
        QMessageBox.information(
            self, _patch_rest_text(self, "message_3282_18"),
            (_patch_rest_text(self, "message_3283_13")) + directory,
        )

    def select_s4_patch_path_manually(self):
        """Wählt ausschließlich den Patch-Ordner für S4."""
        from PyQt6.QtWidgets import QMessageBox

        is_de = str(getattr(self, "LANG", "de")).lower()[:2] == "de"
        current = getattr(self, "S4_PATCH_PATH", "") or getattr(self, "OLD_PATCH_DIR", os.getcwd())
        title = _patch_rest_text(self, "message_3292_16")
        directory = QFileDialog.getExistingDirectory(self, title, current)
        if not directory:
            return
        directory = os.path.normpath(directory)
        if not isinstance(getattr(self, "cfg", None), dict):
            self.cfg = {}
        saved = save_config({"s4_patch_path": directory}, gui_instance=self, silent=True)
        if saved is False:
            QMessageBox.warning(
                self, _patch_rest_text(self, "message_3302_22"),
                (_patch_rest_text(self, "message_3303_17")) + directory,
            )
            return
        self.S4_PATCH_PATH = directory
        self.cfg["s4_patch_path"] = directory
        QMessageBox.information(
            self, _patch_rest_text(self, "message_3309_18"),
            (_patch_rest_text(self, "message_3310_13")) + directory,
        )

    def copy_patch_to_target(self, target):
        """Kopiert oscam-emu.patch in den gewählten S3-NCam- oder S4-Ordner."""
        import os
        import shutil
        from PyQt6.QtWidgets import QMessageBox
        from paths import PATCH_FILE as CONFIG_PATCH_FILE

        is_de = str(getattr(self, "LANG", "de")).lower()[:2] == "de"

        # Patch-Quelldatei ermitteln
        source = (
            getattr(self, "PATCH_FILE", None)
            or globals().get("PATCH_FILE")
            or CONFIG_PATCH_FILE
        )
        source = os.path.abspath(
            os.path.expanduser(
                os.path.expandvars(str(source))
            )
        )

        # Gespeicherte Konfiguration lesen
        cfg = getattr(self, "cfg", {})
        if not isinstance(cfg, dict):
            cfg = {}

        # Zielordner ermitteln
        if target == "ncam":
            destination_dir = (
                getattr(self, "NCAM_PATCH_PATH", None)
                or globals().get("NCAM_PATCH_PATH")
                or cfg.get("ncam_patch_path", "")
            )
            label = "S3-NCam-Bonecrew"

        elif target == "s4":
            destination_dir = (
                getattr(self, "S4_PATCH_PATH", None)
                or globals().get("S4_PATCH_PATH")
                or cfg.get("s4_patch_path", "")
            )
            label = "S4"

        else:
            return

        destination_dir = (
            os.path.abspath(
                os.path.expanduser(
                    os.path.expandvars(str(destination_dir))
                )
            )
            if destination_dir else ""
        )

        # Quelldatei prüfen
        if not os.path.isfile(source):
            QMessageBox.warning(
                self,
                _patch_rest_text(self, "message_3372_16"),
                _patch_dynamic_text(self, "source_missing", source=source),
            )
            return

        # Zielordner prüfen
        if not destination_dir:
            QMessageBox.warning(
                self,
                _patch_rest_text(self, "message_3383_16"),
                _patch_dynamic_text(self, "select_destination", label=label),
            )
            return

        if not os.path.isdir(destination_dir):
            QMessageBox.warning(
                self,
                _patch_rest_text(self, "message_3393_16"),
                _patch_dynamic_text(self, "destination_missing", destination_dir=destination_dir),
            )
            return

        try:
            destination = os.path.join(
                destination_dir, "oscam-emu.patch"
            )

            skipped = import_source_patch(source, destination, backup=True)
            if skipped:
                self.append_info(
                    getattr(self, "info_text", None),
                    f"Git submodule changes skipped: {skipped}",
                    "info",
                )

            message = (
                _patch_apply_text(self, "copy_log_success", destination=destination, label=label)
            )
            self.append_info(
                getattr(self, "info_text", None),
                f"✅ {message}",
                "success",
            )

            QMessageBox.information(
                self,
                _patch_rest_text(self, "message_3422_16"),
                _patch_dynamic_text(self, "copy_success", message=message, label=label, destination=destination),
            )

        except Exception as exc:
            self.append_info(
                getattr(self, "info_text", None),
                _patch_apply_text(self, "copy_log_error", exc=exc),
                "error",
            )
            QMessageBox.critical(
                self,
                _patch_rest_text(self, "message_3435_16"),
                _patch_dynamic_text(self, "copy_error", exc=exc),
            )

