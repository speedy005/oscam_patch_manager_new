"""Extracted GUI methods for the OSCam Patch Manager.

This module contains a focused mixin. Runtime dependencies and shared helpers
are imported from gui_support to keep behavior consistent across modules.
"""

from button_icons import icon_button
from gui_support import *  # noqa: F401,F403 - legacy GUI methods use shared names via globals()



_CORE_REST_TEXTS = {'de': {'core_107': 'Lädt verfügbare Patches aus dem Git-Repository und zeigt deren Versionen an.',
        'core_112': 'Anonyme Nutzungsstatistik aktivieren oder deaktivieren.',
        'core_117': 'Speichert den aktuellen Log-/Protokollinhalt in einer Datei.',
        'core_122': 'Ändert den Namen des Patch-Autors.',
        'core_127': 'Zeigt oder ändert die URL des OSCam-Emu-Repositories.',
        'core_132': 'Öffnet den Arbeitsordner.',
        'core_136': 'Öffnet den lokalen temporären Git-Clone.',
        'core_140': 'Öffnet das OSCam-Emu-Repository.',
        'core_144': 'Prüft Compiler und benötigte Abhängigkeiten.',
        'core_148': 'Prüft den aktuellen Git-Commit.',
        'core_152': 'Wählt den Patch-Ordner für S3/NCam aus.',
        'core_156': 'Wählt den S4-Patch-Ordner aus.',
        'core_160': 'Kopiert den Patch in den konfigurierten S3/NCam-Ordner.',
        'core_164': 'Kopiert den Patch in den konfigurierten S4-Ordner.',
        'core_168': 'Linksklick: S3 öffnen/starten. Rechtsklick: Installationspfad ändern.',
        'core_172': 'Linksklick: S4 öffnen/starten. Rechtsklick: Installationspfad ändern.',
        'core_176': 'Linksklick: NCam öffnen/starten. Rechtsklick: Installationspfad ändern.',
        'core_180': 'Zeigt Informationen zum Programm.',
        'core_184': 'Schaltet den Matrix-Modus um.',
        'core_188': 'Öffnet oder ändert die OSCam-Quellrepository-URL.',
        'core_192': 'Verwaltet das OSCam-Emu-Git-Repository und den Patch.',
        'core_196': 'Lädt den aktuellen Patch zu GitHub hoch.',
        'core_200': 'Bereinigt das lokale OSCam-Emu-Git-Repository.',
        'core_213': 'Aktion: {label}',
        'core_215': 'Aktion ausführen',
        'core_346': 'Helles Design',
        'core_374': 'Dunkles Design',
        'core_398': 'SYSTEM MATRIX...',
        'core_443': 'Zeigt Informationen über das OSCam Toolkit an.',
        'core_539': 'Hauptautor:',
        'core_545': 'Emu-Patch:',
        'core_550': 'Lizenz:',
        'core_567': 'OSCam-Quellrepository',
        'core_589': 'Unbekannt',
        'core_610': '© 2026 speedy005 - Alle Rechte vorbehalten.',
        'core_623': 'Schließen',
        'checkout_1022': 'STREAMREPO ist nicht definiert.',
        'checkout_1037': 'Git wurde nicht gefunden.',
        'checkout_1078': 'Das Streamboard-Arbeitsverzeichnis enthält lokale Änderungen.\n'
                         '\n'
                         'Bitte zuerst committen/stashen oder den Ordner bereinigen.\n'
                         'Es werden von diesem Dialog keine Dateien gelöscht.',
        'checkout_1106': 'Wähle einen Commit aus oder gib einen vollständigen Git-SHA ein.\n'
                         'Der ausgewählte Commit wird detached ausgecheckt und für die Patch-Erstellung '
                         'verwendet.',
        'checkout_1117': 'Repository für Commit-Liste:',
        'checkout_1182': 'Aktuell ausgewählt: {current}',
        'checkout_1192': 'Vollständigen 40-stelligen Commit-SHA eingeben',
        'checkout_1199': 'Commit-Liste aktualisieren',
        'checkout_1212': 'OK',
        'checkout_1216': 'Abbrechen',
        'checkout_1300': 'Keine Branches im ausgewählten Repository gefunden.',
        'checkout_1397': 'Bitte einen Commit auswählen oder eine SHA eingeben.',
        'checkout_1407': 'Es muss eine vollständige 40-stellige Git-SHA eingegeben werden.',
        'checkout_1434': 'Der gewünschte Commit konnte nicht aus Streamboard geladen werden.',
        'checkout_1451': 'Der ausgewählte Commit konnte nicht exakt ausgecheckt werden.',
        'checkout_1466': 'Streamboard Basis: {short_sha}',
        'checkout_1487': 'Commit erfolgreich ausgewählt:\n'
                         '\n'
                         '{selected}\n'
                         '\n'
                         'Dieser Commit wird bei der nächsten Patch-Erstellung als Basis verwendet.',
        'checkout_1582': 'PATCH_EMU_GIT_DIR ist nicht definiert.',
        'checkout_1597': 'Git wurde nicht gefunden.',
        'checkout_1662': 'Das OSCam-Emu-Arbeitsverzeichnis enthält lokale Änderungen.\n'
                         '\n'
                         'Bitte zuerst committen/stashen oder den Ordner bereinigen.\n'
                         'Es werden von diesem Dialog keine Dateien gelöscht.',
        'checkout_1785': 'Wähle einen OSCam-Emu-Commit aus oder gib einen vollständigen 40-stelligen Git-SHA '
                         'ein.',
        'checkout_1798': 'Aktuell ausgewählt: {current}',
        'checkout_1816': 'Vollständigen 40-stelligen Commit-SHA eingeben',
        'checkout_1823': 'Commit-Liste aktualisieren',
        'checkout_1838': 'OK',
        'checkout_1842': 'Abbrechen',
        'checkout_1983': 'Bitte einen Commit auswählen oder eine SHA eingeben.',
        'checkout_1993': 'Es muss eine vollständige 40-stellige Git-SHA eingegeben werden.',
        'checkout_2016': 'Der gewünschte OSCam-Emu-Commit konnte nicht aus dem Repository geladen werden.',
        'checkout_2035': 'Der ausgewählte OSCam-Emu-Commit konnte nicht exakt ausgecheckt werden.',
        'checkout_2051': 'OSCam-Emu Basis: {short_sha}',
        'checkout_2067': 'Commit erfolgreich ausgewählt:\n'
                         '\n'
                         '{selected}\n'
                         '\n'
                         'Dieser Commit wird bei der nächsten Patch-Erstellung als OSCam-Emu-Basis '
                         'verwendet.'},
 'en': {'core_107': 'Loads available patches from the Git repository and shows their versions.',
        'core_112': 'Enable or disable anonymous usage statistics.',
        'core_117': 'Saves the current log output to a file.',
        'core_122': 'Changes the patch author name.',
        'core_127': 'Shows or changes the OSCam-Emu repository URL.',
        'core_132': 'Opens the working folder.',
        'core_136': 'Opens the local temporary Git clone.',
        'core_140': 'Opens the OSCam-Emu repository.',
        'core_144': 'Checks compilers and required dependencies.',
        'core_148': 'Checks the current Git commit.',
        'core_152': 'Selects the S3/NCam patch folder.',
        'core_156': 'Selects the S4 patch folder.',
        'core_160': 'Copies the patch to the configured S3/NCam folder.',
        'core_164': 'Copies the patch to the configured S4 folder.',
        'core_168': 'Left-click: open/start S3. Right-click: change installation path.',
        'core_172': 'Left-click: open/start S4. Right-click: change installation path.',
        'core_176': 'Left-click: open/start NCam. Right-click: change installation path.',
        'core_180': 'Shows information about the application.',
        'core_184': 'Toggles Matrix mode.',
        'core_188': 'Opens or changes the OSCam source repository URL.',
        'core_192': 'Manages the OSCam-Emu Git repository and patch.',
        'core_196': 'Uploads the current patch to GitHub.',
        'core_200': 'Cleans the local OSCam-Emu Git repository.',
        'core_213': 'Action: {label}',
        'core_215': 'Perform action',
        'core_346': 'Light Mode',
        'core_374': 'Dark Mode',
        'core_398': 'MATRIX ACTIVE',
        'core_443': 'Displays information about the OSCam Toolkit.',
        'core_539': 'Main Author:',
        'core_545': 'Emu Patch:',
        'core_550': 'License:',
        'core_567': 'OSCam source repository',
        'core_589': 'Unknown',
        'core_610': '© 2026 speedy005 - All rights reserved.',
        'core_623': 'Close',
        'checkout_1022': 'STREAMREPO is not defined.',
        'checkout_1037': 'Git was not found.',
        'checkout_1078': 'The Streamboard working tree contains local changes.\n'
                         '\n'
                         'Please commit/stash them or clean the repository first.\n'
                         'This dialog will not delete any files.',
        'checkout_1106': 'Select a commit or enter a full Git SHA.\n'
                         'The selected commit will be checked out detached and used as the patch base.',
        'checkout_1117': 'Repository for commit list:',
        'checkout_1182': 'Currently selected: {current}',
        'checkout_1192': 'Enter full 40-character commit SHA',
        'checkout_1199': 'Refresh commit list',
        'checkout_1212': 'OK',
        'checkout_1216': 'Cancel',
        'checkout_1300': 'No branches found in the selected repository.',
        'checkout_1397': 'Please select a commit or enter a SHA.',
        'checkout_1407': 'A complete 40-character Git SHA is required.',
        'checkout_1434': 'The requested commit could not be fetched from Streamboard.',
        'checkout_1451': 'The selected commit could not be checked out exactly.',
        'checkout_1466': 'Streamboard base: {short_sha}',
        'checkout_1487': 'Commit selected successfully:\n'
                         '\n'
                         '{selected}\n'
                         '\n'
                         'This commit will be used as the base for the next patch.',
        'checkout_1582': 'PATCH_EMU_GIT_DIR is not defined.',
        'checkout_1597': 'Git was not found.',
        'checkout_1662': 'The OSCam-Emu working tree contains local changes.\n'
                         '\n'
                         'Please commit/stash them or clean the repository first.\n'
                         'This dialog will not delete any files.',
        'checkout_1785': 'Select an OSCam-Emu commit or enter a full 40-character Git SHA.',
        'checkout_1798': 'Currently selected: {current}',
        'checkout_1816': 'Enter full 40-character commit SHA',
        'checkout_1823': 'Refresh commit list',
        'checkout_1838': 'OK',
        'checkout_1842': 'Cancel',
        'checkout_1983': 'Please select a commit or enter a SHA.',
        'checkout_1993': 'A complete 40-character Git SHA is required.',
        'checkout_2016': 'The requested OSCam-Emu commit could not be fetched from the repository.',
        'checkout_2035': 'The selected OSCam-Emu commit could not be checked out exactly.',
        'checkout_2051': 'OSCam-Emu base: {short_sha}',
        'checkout_2067': 'Commit selected successfully:\n'
                         '\n'
                         '{selected}\n'
                         '\n'
                         'This commit will be used as the OSCam-Emu base for the next patch.'},
 'it': {'core_107': 'Carica le patch disponibili dal repository Git e ne mostra le versioni.',
        'core_112': 'Attiva o disattiva le statistiche di utilizzo anonime.',
        'core_117': 'Salva il contenuto attuale del log in un file.',
        'core_122': "Modifica il nome dell'autore della patch.",
        'core_127': "Mostra o modifica l'URL del repository OSCam-Emu.",
        'core_132': 'Apre la cartella di lavoro.',
        'core_136': 'Apre il clone Git locale temporaneo.',
        'core_140': 'Apre il repository OSCam-Emu.',
        'core_144': 'Controlla i compilatori e le dipendenze necessarie.',
        'core_148': 'Controlla il commit Git corrente.',
        'core_152': 'Seleziona la cartella delle patch S3/NCam.',
        'core_156': 'Seleziona la cartella delle patch S4.',
        'core_160': 'Copia la patch nella cartella S3/NCam configurata.',
        'core_164': 'Copia la patch nella cartella S4 configurata.',
        'core_168': 'Clic sinistro: apri/avvia S3. Clic destro: modifica il percorso di installazione.',
        'core_172': 'Clic sinistro: apri/avvia S4. Clic destro: modifica il percorso di installazione.',
        'core_176': 'Clic sinistro: apri/avvia NCam. Clic destro: modifica il percorso di installazione.',
        'core_180': 'Mostra informazioni sul programma.',
        'core_184': 'Attiva o disattiva la modalità Matrix.',
        'core_188': "Apre o modifica l'URL del repository sorgente OSCam.",
        'core_192': 'Gestisce il repository Git OSCam-Emu e la patch.',
        'core_196': 'Carica la patch corrente su GitHub.',
        'core_200': 'Pulisce il repository Git locale OSCam-Emu.',
        'core_213': 'Azione: {label}',
        'core_215': 'Esegui azione',
        'core_346': 'Tema chiaro',
        'core_374': 'Tema scuro',
        'core_398': 'MATRIX ATTIVA',
        'core_443': 'Mostra informazioni su OSCam Toolkit.',
        'core_539': 'Autore principale:',
        'core_545': 'Patch Emu:',
        'core_550': 'Licenza:',
        'core_567': 'Repository sorgente OSCam',
        'core_589': 'Sconosciuto',
        'core_610': '© 2026 speedy005 - Tutti i diritti riservati.',
        'core_623': 'Chiudi',
        'checkout_1022': 'STREAMREPO non è definito.',
        'checkout_1037': 'Git non è stato trovato.',
        'checkout_1078': 'La directory di lavoro Streamboard contiene modifiche locali.\n'
                         '\n'
                         'Esegui prima un commit o uno stash oppure pulisci il repository.\n'
                         'Questa finestra non eliminerà alcun file.',
        'checkout_1106': 'Seleziona un commit o inserisci uno SHA Git completo.\n'
                         'Il commit selezionato verrà estratto in modalità detached HEAD e utilizzato come '
                         'base della patch.',
        'checkout_1117': "Repository per l'elenco dei commit:",
        'checkout_1182': 'Selezione attuale: {current}',
        'checkout_1192': 'Inserisci lo SHA completo del commit di 40 caratteri',
        'checkout_1199': 'Aggiorna elenco dei commit',
        'checkout_1212': 'OK',
        'checkout_1216': 'Annulla',
        'checkout_1300': 'Nessun branch trovato nel repository selezionato.',
        'checkout_1397': 'Seleziona un commit o inserisci uno SHA.',
        'checkout_1407': 'È necessario inserire uno SHA Git completo di 40 caratteri.',
        'checkout_1434': 'Impossibile recuperare il commit richiesto da Streamboard.',
        'checkout_1451': 'Impossibile eseguire il checkout esatto del commit selezionato.',
        'checkout_1466': 'Base Streamboard: {short_sha}',
        'checkout_1487': 'Commit selezionato correttamente:\n'
                         '\n'
                         '{selected}\n'
                         '\n'
                         'Questo commit verrà utilizzato come base per la prossima creazione della patch.',
        'checkout_1582': 'PATCH_EMU_GIT_DIR non è definito.',
        'checkout_1597': 'Git non è stato trovato.',
        'checkout_1662': 'La directory di lavoro OSCam-Emu contiene modifiche locali.\n'
                         '\n'
                         'Esegui prima un commit o uno stash oppure pulisci il repository.\n'
                         'Questa finestra non eliminerà alcun file.',
        'checkout_1785': 'Seleziona un commit OSCam-Emu o inserisci uno SHA Git completo di 40 caratteri.',
        'checkout_1798': 'Selezione attuale: {current}',
        'checkout_1816': 'Inserisci lo SHA completo del commit di 40 caratteri',
        'checkout_1823': 'Aggiorna elenco dei commit',
        'checkout_1838': 'OK',
        'checkout_1842': 'Annulla',
        'checkout_1983': 'Seleziona un commit o inserisci uno SHA.',
        'checkout_1993': 'È necessario inserire uno SHA Git completo di 40 caratteri.',
        'checkout_2016': 'Impossibile recuperare dal repository il commit OSCam-Emu richiesto.',
        'checkout_2035': 'Impossibile eseguire il checkout esatto del commit OSCam-Emu selezionato.',
        'checkout_2051': 'Base OSCam-Emu: {short_sha}',
        'checkout_2067': 'Commit selezionato correttamente:\n'
                         '\n'
                         '{selected}\n'
                         '\n'
                         'Questo commit verrà utilizzato come base OSCam-Emu per la prossima creazione della '
                         'patch.'},
 'gr': {'core_107': 'Φορτώνει τα διαθέσιμα patches από το αποθετήριο Git και εμφανίζει τις εκδόσεις τους.',
        'core_112': 'Ενεργοποίηση ή απενεργοποίηση ανώνυμων στατιστικών χρήσης.',
        'core_117': 'Αποθηκεύει το τρέχον περιεχόμενο της καταγραφής σε αρχείο.',
        'core_122': 'Αλλάζει το όνομα του δημιουργού του patch.',
        'core_127': 'Εμφανίζει ή αλλάζει το URL του αποθετηρίου OSCam-Emu.',
        'core_132': 'Ανοίγει τον φάκελο εργασίας.',
        'core_136': 'Ανοίγει τον προσωρινό τοπικό κλώνο Git.',
        'core_140': 'Ανοίγει το αποθετήριο OSCam-Emu.',
        'core_144': 'Ελέγχει τους μεταγλωττιστές και τις απαιτούμενες εξαρτήσεις.',
        'core_148': 'Ελέγχει το τρέχον commit Git.',
        'core_152': 'Επιλέγει τον φάκελο patches του S3/NCam.',
        'core_156': 'Επιλέγει τον φάκελο patches του S4.',
        'core_160': 'Αντιγράφει το patch στον ρυθμισμένο φάκελο S3/NCam.',
        'core_164': 'Αντιγράφει το patch στον ρυθμισμένο φάκελο S4.',
        'core_168': 'Αριστερό κλικ: άνοιγμα/εκκίνηση S3. Δεξί κλικ: αλλαγή διαδρομής εγκατάστασης.',
        'core_172': 'Αριστερό κλικ: άνοιγμα/εκκίνηση S4. Δεξί κλικ: αλλαγή διαδρομής εγκατάστασης.',
        'core_176': 'Αριστερό κλικ: άνοιγμα/εκκίνηση NCam. Δεξί κλικ: αλλαγή διαδρομής εγκατάστασης.',
        'core_180': 'Εμφανίζει πληροφορίες για το πρόγραμμα.',
        'core_184': 'Ενεργοποιεί ή απενεργοποιεί τη λειτουργία Matrix.',
        'core_188': 'Ανοίγει ή αλλάζει το URL του αποθετηρίου πηγαίου κώδικα OSCam.',
        'core_192': 'Διαχειρίζεται το αποθετήριο Git OSCam-Emu και το patch.',
        'core_196': 'Μεταφορτώνει το τρέχον patch στο GitHub.',
        'core_200': 'Καθαρίζει το τοπικό αποθετήριο Git OSCam-Emu.',
        'core_213': 'Ενέργεια: {label}',
        'core_215': 'Εκτέλεση ενέργειας',
        'core_346': 'Φωτεινό θέμα',
        'core_374': 'Σκούρο θέμα',
        'core_398': 'MATRIX ΕΝΕΡΓΟ',
        'core_443': 'Εμφανίζει πληροφορίες για το OSCam Toolkit.',
        'core_539': 'Κύριος δημιουργός:',
        'core_545': 'Patch Emu:',
        'core_550': 'Άδεια χρήσης:',
        'core_567': 'Αποθετήριο πηγαίου κώδικα OSCam',
        'core_589': 'Άγνωστο',
        'core_610': '© 2026 speedy005 - Με επιφύλαξη παντός δικαιώματος.',
        'core_623': 'Κλείσιμο',
        'checkout_1022': 'Το STREAMREPO δεν έχει οριστεί.',
        'checkout_1037': 'Δεν βρέθηκε το Git.',
        'checkout_1078': 'Ο κατάλογος εργασίας Streamboard περιέχει τοπικές αλλαγές.\n'
                         '\n'
                         'Κάνε πρώτα commit ή stash ή καθάρισε το αποθετήριο.\n'
                         'Αυτός ο διάλογος δεν θα διαγράψει αρχεία.',
        'checkout_1106': 'Επίλεξε ένα commit ή εισήγαγε ένα πλήρες Git SHA.\n'
                         'Το επιλεγμένο commit θα γίνει checkout σε κατάσταση detached HEAD και θα '
                         'χρησιμοποιηθεί ως βάση του patch.',
        'checkout_1117': 'Αποθετήριο για τη λίστα commits:',
        'checkout_1182': 'Τρέχουσα επιλογή: {current}',
        'checkout_1192': 'Εισήγαγε το πλήρες SHA του commit με 40 χαρακτήρες',
        'checkout_1199': 'Ανανέωση λίστας commits',
        'checkout_1212': 'OK',
        'checkout_1216': 'Ακύρωση',
        'checkout_1300': 'Δεν βρέθηκαν branches στο επιλεγμένο αποθετήριο.',
        'checkout_1397': 'Επίλεξε ένα commit ή εισήγαγε ένα SHA.',
        'checkout_1407': 'Απαιτείται πλήρες Git SHA με 40 χαρακτήρες.',
        'checkout_1434': 'Δεν ήταν δυνατή η ανάκτηση του ζητούμενου commit από το Streamboard.',
        'checkout_1451': 'Δεν ήταν δυνατό το ακριβές checkout του επιλεγμένου commit.',
        'checkout_1466': 'Βάση Streamboard: {short_sha}',
        'checkout_1487': 'Το commit επιλέχθηκε επιτυχώς:\n'
                         '\n'
                         '{selected}\n'
                         '\n'
                         'Αυτό το commit θα χρησιμοποιηθεί ως βάση για την επόμενη δημιουργία patch.',
        'checkout_1582': 'Το PATCH_EMU_GIT_DIR δεν έχει οριστεί.',
        'checkout_1597': 'Δεν βρέθηκε το Git.',
        'checkout_1662': 'Ο κατάλογος εργασίας OSCam-Emu περιέχει τοπικές αλλαγές.\n'
                         '\n'
                         'Κάνε πρώτα commit ή stash ή καθάρισε το αποθετήριο.\n'
                         'Αυτός ο διάλογος δεν θα διαγράψει αρχεία.',
        'checkout_1785': 'Επίλεξε ένα commit OSCam-Emu ή εισήγαγε ένα πλήρες Git SHA με 40 χαρακτήρες.',
        'checkout_1798': 'Τρέχουσα επιλογή: {current}',
        'checkout_1816': 'Εισήγαγε το πλήρες SHA του commit με 40 χαρακτήρες',
        'checkout_1823': 'Ανανέωση λίστας commits',
        'checkout_1838': 'OK',
        'checkout_1842': 'Ακύρωση',
        'checkout_1983': 'Επίλεξε ένα commit ή εισήγαγε ένα SHA.',
        'checkout_1993': 'Απαιτείται πλήρες Git SHA με 40 χαρακτήρες.',
        'checkout_2016': 'Δεν ήταν δυνατή η ανάκτηση του ζητούμενου commit OSCam-Emu από το αποθετήριο.',
        'checkout_2035': 'Δεν ήταν δυνατό το ακριβές checkout του επιλεγμένου commit OSCam-Emu.',
        'checkout_2051': 'Βάση OSCam-Emu: {short_sha}',
        'checkout_2067': 'Το commit επιλέχθηκε επιτυχώς:\n'
                         '\n'
                         '{selected}\n'
                         '\n'
                         'Αυτό το commit θα χρησιμοποιηθεί ως βάση OSCam-Emu για την επόμενη δημιουργία '
                         'patch.'},
 'pl': {'core_107': 'Wczytuje dostępne patche z repozytorium Git i wyświetla ich wersje.',
        'core_112': 'Włącz lub wyłącz anonimowe statystyki użytkowania.',
        'core_117': 'Zapisuje bieżącą zawartość logu do pliku.',
        'core_122': 'Zmienia nazwę autora patcha.',
        'core_127': 'Wyświetla lub zmienia adres URL repozytorium OSCam-Emu.',
        'core_132': 'Otwiera folder roboczy.',
        'core_136': 'Otwiera tymczasowy lokalny klon Git.',
        'core_140': 'Otwiera repozytorium OSCam-Emu.',
        'core_144': 'Sprawdza kompilatory i wymagane zależności.',
        'core_148': 'Sprawdza bieżący commit Git.',
        'core_152': 'Wybiera folder patchy S3/NCam.',
        'core_156': 'Wybiera folder patchy S4.',
        'core_160': 'Kopiuje patch do skonfigurowanego folderu S3/NCam.',
        'core_164': 'Kopiuje patch do skonfigurowanego folderu S4.',
        'core_168': 'Lewy przycisk: otwórz/uruchom S3. Prawy przycisk: zmień ścieżkę instalacji.',
        'core_172': 'Lewy przycisk: otwórz/uruchom S4. Prawy przycisk: zmień ścieżkę instalacji.',
        'core_176': 'Lewy przycisk: otwórz/uruchom NCam. Prawy przycisk: zmień ścieżkę instalacji.',
        'core_180': 'Wyświetla informacje o programie.',
        'core_184': 'Przełącza tryb Matrix.',
        'core_188': 'Otwiera lub zmienia adres URL repozytorium źródłowego OSCam.',
        'core_192': 'Zarządza repozytorium Git OSCam-Emu i patchem.',
        'core_196': 'Przesyła bieżący patch do GitHub.',
        'core_200': 'Czyści lokalne repozytorium Git OSCam-Emu.',
        'core_213': 'Akcja: {label}',
        'core_215': 'Wykonaj akcję',
        'core_346': 'Jasny motyw',
        'core_374': 'Ciemny motyw',
        'core_398': 'MATRIX AKTYWNY',
        'core_443': 'Wyświetla informacje o OSCam Toolkit.',
        'core_539': 'Główny autor:',
        'core_545': 'Patch Emu:',
        'core_550': 'Licencja:',
        'core_567': 'Repozytorium źródłowe OSCam',
        'core_589': 'Nieznane',
        'core_610': '© 2026 speedy005 - Wszelkie prawa zastrzeżone.',
        'core_623': 'Zamknij',
        'checkout_1022': 'STREAMREPO nie jest zdefiniowane.',
        'checkout_1037': 'Nie znaleziono Git.',
        'checkout_1078': 'Katalog roboczy Streamboard zawiera lokalne zmiany.\n'
                         '\n'
                         'Najpierw wykonaj commit lub stash albo wyczyść repozytorium.\n'
                         'To okno nie usunie żadnych plików.',
        'checkout_1106': 'Wybierz commit lub wpisz pełny Git SHA.\n'
                         'Wybrany commit zostanie pobrany do drzewa roboczego w trybie detached HEAD i użyty '
                         'jako baza patcha.',
        'checkout_1117': 'Repozytorium dla listy commitów:',
        'checkout_1182': 'Aktualnie wybrano: {current}',
        'checkout_1192': 'Wpisz pełny 40-znakowy SHA commita',
        'checkout_1199': 'Odśwież listę commitów',
        'checkout_1212': 'OK',
        'checkout_1216': 'Anuluj',
        'checkout_1300': 'Nie znaleziono gałęzi w wybranym repozytorium.',
        'checkout_1397': 'Wybierz commit lub wpisz SHA.',
        'checkout_1407': 'Wymagany jest pełny 40-znakowy Git SHA.',
        'checkout_1434': 'Nie udało się pobrać żądanego commita ze Streamboard.',
        'checkout_1451': 'Nie udało się wykonać dokładnego checkoutu wybranego commita.',
        'checkout_1466': 'Baza Streamboard: {short_sha}',
        'checkout_1487': 'Pomyślnie wybrano commit:\n'
                         '\n'
                         '{selected}\n'
                         '\n'
                         'Ten commit zostanie użyty jako baza podczas następnego tworzenia patcha.',
        'checkout_1582': 'PATCH_EMU_GIT_DIR nie jest zdefiniowane.',
        'checkout_1597': 'Nie znaleziono Git.',
        'checkout_1662': 'Katalog roboczy OSCam-Emu zawiera lokalne zmiany.\n'
                         '\n'
                         'Najpierw wykonaj commit lub stash albo wyczyść repozytorium.\n'
                         'To okno nie usunie żadnych plików.',
        'checkout_1785': 'Wybierz commit OSCam-Emu lub wpisz pełny 40-znakowy Git SHA.',
        'checkout_1798': 'Aktualnie wybrano: {current}',
        'checkout_1816': 'Wpisz pełny 40-znakowy SHA commita',
        'checkout_1823': 'Odśwież listę commitów',
        'checkout_1838': 'OK',
        'checkout_1842': 'Anuluj',
        'checkout_1983': 'Wybierz commit lub wpisz SHA.',
        'checkout_1993': 'Wymagany jest pełny 40-znakowy Git SHA.',
        'checkout_2016': 'Nie udało się pobrać żądanego commita OSCam-Emu z repozytorium.',
        'checkout_2035': 'Nie udało się wykonać dokładnego checkoutu wybranego commita OSCam-Emu.',
        'checkout_2051': 'Baza OSCam-Emu: {short_sha}',
        'checkout_2067': 'Pomyślnie wybrano commit:\n'
                         '\n'
                         '{selected}\n'
                         '\n'
                         'Ten commit zostanie użyty jako baza OSCam-Emu podczas następnego tworzenia '
                         'patcha.'},
 'tr': {'core_107': 'Git deposundaki mevcut yamaları yükler ve sürümlerini gösterir.',
        'core_112': 'Anonim kullanım istatistiklerini etkinleştir veya devre dışı bırak.',
        'core_117': 'Mevcut günlük içeriğini bir dosyaya kaydeder.',
        'core_122': 'Yama yazarının adını değiştirir.',
        'core_127': 'OSCam-Emu deposunun URL adresini gösterir veya değiştirir.',
        'core_132': 'Çalışma klasörünü açar.',
        'core_136': 'Geçici yerel Git klonunu açar.',
        'core_140': 'OSCam-Emu deposunu açar.',
        'core_144': 'Derleyicileri ve gerekli bağımlılıkları kontrol eder.',
        'core_148': "Mevcut Git commit'ini kontrol eder.",
        'core_152': 'S3/NCam yama klasörünü seçer.',
        'core_156': 'S4 yama klasörünü seçer.',
        'core_160': 'Yamayı yapılandırılmış S3/NCam klasörüne kopyalar.',
        'core_164': 'Yamayı yapılandırılmış S4 klasörüne kopyalar.',
        'core_168': 'Sol tıklama: S3 aç/başlat. Sağ tıklama: kurulum yolunu değiştir.',
        'core_172': 'Sol tıklama: S4 aç/başlat. Sağ tıklama: kurulum yolunu değiştir.',
        'core_176': 'Sol tıklama: NCam aç/başlat. Sağ tıklama: kurulum yolunu değiştir.',
        'core_180': 'Program hakkında bilgi gösterir.',
        'core_184': 'Matrix modunu açar veya kapatır.',
        'core_188': 'OSCam kaynak deposunun URL adresini açar veya değiştirir.',
        'core_192': 'OSCam-Emu Git deposunu ve yamayı yönetir.',
        'core_196': "Mevcut yamayı GitHub'a yükler.",
        'core_200': 'Yerel OSCam-Emu Git deposunu temizler.',
        'core_213': 'İşlem: {label}',
        'core_215': 'İşlemi gerçekleştir',
        'core_346': 'Açık tema',
        'core_374': 'Koyu tema',
        'core_398': 'MATRIX ETKİN',
        'core_443': 'OSCam Toolkit hakkında bilgi gösterir.',
        'core_539': 'Ana yazar:',
        'core_545': 'Emu yaması:',
        'core_550': 'Lisans:',
        'core_567': 'OSCam kaynak deposu',
        'core_589': 'Bilinmiyor',
        'core_610': '© 2026 speedy005 - Tüm hakları saklıdır.',
        'core_623': 'Kapat',
        'checkout_1022': 'STREAMREPO tanımlanmamış.',
        'checkout_1037': 'Git bulunamadı.',
        'checkout_1078': 'Streamboard çalışma dizininde yerel değişiklikler var.\n'
                         '\n'
                         'Önce commit veya stash yapın ya da depoyu temizleyin.\n'
                         'Bu iletişim kutusu hiçbir dosyayı silmez.',
        'checkout_1106': 'Bir commit seçin veya tam Git SHA değerini girin.\n'
                         'Seçilen commit detached HEAD durumunda checkout edilecek ve yama temeli olarak '
                         'kullanılacaktır.',
        'checkout_1117': 'Commit listesi için depo:',
        'checkout_1182': 'Şu anda seçili: {current}',
        'checkout_1192': '40 karakterli tam commit SHA değerini girin',
        'checkout_1199': 'Commit listesini yenile',
        'checkout_1212': 'Tamam',
        'checkout_1216': 'İptal',
        'checkout_1300': 'Seçilen depoda dal bulunamadı.',
        'checkout_1397': 'Bir commit seçin veya SHA değerini girin.',
        'checkout_1407': '40 karakterli tam Git SHA değeri gereklidir.',
        'checkout_1434': 'İstenen commit Streamboard üzerinden alınamadı.',
        'checkout_1451': 'Seçilen commit tam olarak checkout edilemedi.',
        'checkout_1466': 'Streamboard temeli: {short_sha}',
        'checkout_1487': 'Commit başarıyla seçildi:\n'
                         '\n'
                         '{selected}\n'
                         '\n'
                         'Bu commit bir sonraki yama oluşturma işleminde temel olarak kullanılacaktır.',
        'checkout_1582': 'PATCH_EMU_GIT_DIR tanımlanmamış.',
        'checkout_1597': 'Git bulunamadı.',
        'checkout_1662': 'OSCam-Emu çalışma dizininde yerel değişiklikler var.\n'
                         '\n'
                         'Önce commit veya stash yapın ya da depoyu temizleyin.\n'
                         'Bu iletişim kutusu hiçbir dosyayı silmez.',
        'checkout_1785': "Bir OSCam-Emu commit'i seçin veya 40 karakterli tam Git SHA değerini girin.",
        'checkout_1798': 'Şu anda seçili: {current}',
        'checkout_1816': '40 karakterli tam commit SHA değerini girin',
        'checkout_1823': 'Commit listesini yenile',
        'checkout_1838': 'Tamam',
        'checkout_1842': 'İptal',
        'checkout_1983': 'Bir commit seçin veya SHA değerini girin.',
        'checkout_1993': '40 karakterli tam Git SHA değeri gereklidir.',
        'checkout_2016': "İstenen OSCam-Emu commit'i depodan alınamadı.",
        'checkout_2035': "Seçilen OSCam-Emu commit'i tam olarak checkout edilemedi.",
        'checkout_2051': 'OSCam-Emu temeli: {short_sha}',
        'checkout_2067': 'Commit başarıyla seçildi:\n'
                         '\n'
                         '{selected}\n'
                         '\n'
                         'Bu commit bir sonraki yama oluşturma işleminde OSCam-Emu temeli olarak '
                         'kullanılacaktır.'}}


def _core_rest_text(language, text_key, **kwargs):
    lang = str(language or "de").strip().lower()[:2]
    if lang == "el":
        lang = "gr"
    if lang not in _CORE_REST_TEXTS:
        lang = "en"
    return _CORE_REST_TEXTS[lang][text_key].format(**kwargs)



_CORE_DIRECT_TEXTS = {'de': {'light_mode': '☀️ Heller Modus', 'dark_mode': '🌓 Dunkler Modus', 'matrix_mode': '📟 Matrix-Modus', 'mit_license': 'MIT-Lizenz', 'checkout_error': 'Fehler:\n{error}', 'emu_branch_missing': 'OSCam-Emu Branch konnte nicht gefunden werden: {branch}', 'statistics_tooltip': 'Anonyme Nutzungsstatistik aktivieren oder deaktivieren.'}, 'en': {'light_mode': '☀️ Light Mode', 'dark_mode': '🌓 Dark Mode', 'matrix_mode': '📟 Matrix Mode', 'mit_license': 'MIT License', 'checkout_error': 'Error:\n{error}', 'emu_branch_missing': 'OSCam-Emu branch could not be found: {branch}', 'statistics_tooltip': 'Enable or disable anonymous usage statistics.'}, 'it': {'light_mode': '☀️ Modalità chiara', 'dark_mode': '🌓 Modalità scura', 'matrix_mode': '📟 Modalità Matrix', 'mit_license': 'Licenza MIT', 'checkout_error': 'Errore:\n{error}', 'emu_branch_missing': 'Impossibile trovare il branch OSCam-Emu: {branch}', 'statistics_tooltip': 'Attiva o disattiva le statistiche di utilizzo anonime.'}, 'gr': {'light_mode': '☀️ Φωτεινή λειτουργία', 'dark_mode': '🌓 Σκοτεινή λειτουργία', 'matrix_mode': '📟 Λειτουργία Matrix', 'mit_license': 'Άδεια MIT', 'checkout_error': 'Σφάλμα:\n{error}', 'emu_branch_missing': 'Δεν βρέθηκε ο κλάδος OSCam-Emu: {branch}', 'statistics_tooltip': 'Ενεργοποίηση ή απενεργοποίηση ανώνυμων στατιστικών χρήσης.'}, 'pl': {'light_mode': '☀️ Tryb jasny', 'dark_mode': '🌓 Tryb ciemny', 'matrix_mode': '📟 Tryb Matrix', 'mit_license': 'Licencja MIT', 'checkout_error': 'Błąd:\n{error}', 'emu_branch_missing': 'Nie znaleziono gałęzi OSCam-Emu: {branch}', 'statistics_tooltip': 'Włącz lub wyłącz anonimowe statystyki użytkowania.'}, 'tr': {'light_mode': '☀️ Açık mod', 'dark_mode': '🌓 Koyu mod', 'matrix_mode': '📟 Matrix modu', 'mit_license': 'MIT Lisansı', 'checkout_error': 'Hata:\n{error}', 'emu_branch_missing': 'OSCam-Emu dalı bulunamadı: {branch}', 'statistics_tooltip': 'Anonim kullanım istatistiklerini etkinleştir veya devre dışı bırak.'}}

def _core_direct_text(owner, text_key, **kwargs):
    language = str(getattr(owner, "LANG", "de") or "de").strip().lower()[:2]
    if language == "el":
        language = "gr"
    if language not in _CORE_DIRECT_TEXTS:
        language = "en"
    return _CORE_DIRECT_TEXTS[language][text_key].format(**kwargs)


class PatchManagerCoreMixin:
    """Patch Manager Core"""

    def __init__(self):
        super().__init__()

    def pbar_idle(self):
        """
        Pulsier-Logik für die ProgressBar im Leerlauf.
        Features: Akku-Erkennung, Sleep-Timer (10 Min), Dynamic Style.
        """
        import psutil
        from PyQt6.QtCore import QVariantAnimation, QEasingCurve, QTimer

        pb = getattr(self, "progress_bar", None)
        if not pb or pb.value() > 0:
            return

        # 1. Energie-Status & Geschwindigkeit festlegen
        battery = psutil.sensors_battery()
        is_on_battery = battery.power_plugged is False if battery else False
        duration = 2800 if is_on_battery else 1500  # Langsamer im Akku-Modus

        # 2. Alte Animation & Timer säubern
        if hasattr(self, "_idle_anim"):
            self._idle_anim.stop()
        if hasattr(self, "_idle_sleep_timer"):
            self._idle_sleep_timer.stop()

        # 3. Sleep-Timer: Schaltet Animation nach 10 Min Inaktivität aus
        self._idle_sleep_timer = QTimer(self)
        self._idle_sleep_timer.setSingleShot(True)
        self._idle_sleep_timer.timeout.connect(
            lambda: self._idle_anim.stop() if hasattr(self, "_idle_anim") else None
        )
        self._idle_sleep_timer.start(600000)  # 10 Minuten (600.000 ms)

        # 4. Animation erstellen
        self._idle_anim = QVariantAnimation(self)
        self._idle_anim.setStartValue(30)  # Start-Helligkeit
        self._idle_anim.setEndValue(85)  # Ziel-Helligkeit
        self._idle_anim.setDuration(duration)
        self._idle_anim.setEasingCurve(QEasingCurve.Type.InOutSine)
        self._idle_anim.setLoopCount(-1)

        def update_style(value):
            if pb.value() == 0:
                color = current_diff_colors.get("fg", "#00FF00")
                pb.setStyleSheet(
                    f"""
                    QProgressBar {{
                        border: 1px solid {color};
                        border-radius: 8px;
                        background-color: #000;
                        text-align: center;
                        color: {color};
                        font-weight: bold;
                    }}
                    QProgressBar::chunk {{
                        background-color: {color};
                        opacity: {value / 100.0};
                        border-radius: 7px;
                    }}
                """
                )
            else:
                self._idle_anim.stop()  # Sofort-Stop bei Fortschritt

        self._idle_anim.valueChanged.connect(update_style)
        self._idle_anim.start()

    def apply_global_button_style(self, text_color=None):
        """Wendet das aktuelle Farbschema auf alle QPushButtons an; Stats bleibt unberührt."""
        from PyQt6.QtWidgets import QPushButton
        from PyQt6.QtCore import Qt

        global current_diff_colors
        colors = globals().get("current_diff_colors", {}) or {}
        # Ein explizit übergebener Textfarbwert wird absichtlich ignoriert, wenn
        # ein gültiges Theme existiert: so gewinnt immer das ausgewählte Schema.
        fg = colors.get("fg", colors.get("text", text_color or "#FFFFFF"))
        bg = colors.get("bg", "#2F2F2F")
        hover = colors.get("hover", "#444444")
        active = colors.get("active", "#222222")
        is_de = str(getattr(self, "LANG", "de")).lower().startswith("de")

        # Widget-Attribute finden, damit Tooltips bei jedem Sprachwechsel neu
        # gesetzt werden und keine Texte der vorherigen Sprache zurückbleiben.
        attr_by_id = {}
        try:
            for attr_name, value in vars(self).items():
                if isinstance(value, QPushButton):
                    attr_by_id[id(value)] = attr_name
        except Exception:
            pass

        tooltip_texts = {
            "btn_patch_online": (
                _core_rest_text(getattr(self, "LANG", "de"), "core_107")
            ),
            "telemetry_cb": (
                _core_rest_text(getattr(self, "LANG", "de"), "core_112")
            ),
            "log_button": (
                _core_rest_text(getattr(self, "LANG", "de"), "core_117")
            ),
            "btn_modifier": (
                _core_rest_text(getattr(self, "LANG", "de"), "core_122")
            ),
            "btn_repo_url": (
                _core_rest_text(getattr(self, "LANG", "de"), "core_127")
            ),
            "btn_open_work": (
                _core_rest_text(getattr(self, "LANG", "de"), "core_132")
            ),
            "btn_open_temp": (
                _core_rest_text(getattr(self, "LANG", "de"), "core_136")
            ),
            "btn_open_emu": (
                _core_rest_text(getattr(self, "LANG", "de"), "core_140")
            ),
            "btn_check_tools": (
                _core_rest_text(getattr(self, "LANG", "de"), "core_144")
            ),
            "btn_check_commit": (
                _core_rest_text(getattr(self, "LANG", "de"), "core_148")
            ),
            "header_btn_s3_ncam": (
                _core_rest_text(getattr(self, "LANG", "de"), "core_152")
            ),
            "header_btn_s4": (
                _core_rest_text(getattr(self, "LANG", "de"), "core_156")
            ),
            "header_btn_patch_ncam": (
                _core_rest_text(getattr(self, "LANG", "de"), "core_160")
            ),
            "header_btn_patch_s4": (
                _core_rest_text(getattr(self, "LANG", "de"), "core_164")
            ),
            "btn_s3": (
                _core_rest_text(getattr(self, "LANG", "de"), "core_168")
            ),
            "btn_s4": (
                _core_rest_text(getattr(self, "LANG", "de"), "core_172")
            ),
            "btn_ncam": (
                _core_rest_text(getattr(self, "LANG", "de"), "core_176")
            ),
            "info_button": (
                _core_rest_text(getattr(self, "LANG", "de"), "core_180")
            ),
            "matrix_btn": (
                _core_rest_text(getattr(self, "LANG", "de"), "core_184")
            ),
            "oscam_source_button": (
                _core_rest_text(getattr(self, "LANG", "de"), "core_188")
            ),
            "patch_emu_git_button": (
                _core_rest_text(getattr(self, "LANG", "de"), "core_192")
            ),
            "github_upload_patch_button": (
                _core_rest_text(getattr(self, "LANG", "de"), "core_196")
            ),
            "clean_emu_button": (
                _core_rest_text(getattr(self, "LANG", "de"), "core_200")
            ),
        }

        install_buttons = (
            getattr(self, "btn_s3", None),
            getattr(self, "btn_s4", None),
            getattr(self, "btn_ncam", None),
        )
        for btn in self.findChildren(QPushButton):
            try:
                attr_name = attr_by_id.get(id(btn), "")
                label = btn.text().replace("&", "").replace("\n", " ").strip()
                label = " ".join(label.split())
                if attr_name in tooltip_texts:
                    tooltip = tooltip_texts[attr_name]
                elif label:
                    tooltip = (_core_rest_text(getattr(self, "LANG", "de"), "core_213", label=label))
                else:
                    tooltip = (_core_rest_text(getattr(self, "LANG", "de"), "core_215"))
                if btn is getattr(self, "buttons", {}).get("backup_old"):
                    btn.setToolTip(self.get_t("backup_old_tooltip"))
                elif getattr(btn, "_layout_action_tooltip_data", ())[0:1] == ("github_upload_emu",):
                    btn.setToolTip(self.get_t("github_upload_emu_tooltip"))
                elif btn not in install_buttons and btn is not getattr(self, "btn_emu_version", None):
                    btn.setToolTip(tooltip)
                btn.setToolTipDuration(10000)
                btn.setCursor(Qt.CursorShape.PointingHandCursor)

                if self._style_patch_automation_button(btn, bg, fg, hover, active):
                    continue

                # Ein einheitliches Theme für alle Buttons. Stats bleibt ein
                # Toggle: aktiv rote Schrift, inaktiv die Theme-Textfarbe.
                if btn is getattr(self, "telemetry_cb", None):
                    btn.setStyleSheet(f"""
                        QPushButton {{ color: {fg}; background-color: {bg};
                            border: 2px solid {fg}; border-radius: 8px;
                            padding: 3px 8px; font-weight: bold; }}
                        QPushButton:hover {{ color: {fg}; background-color: {hover};
                            border: 2px solid {fg}; }}
                        QPushButton:checked {{ color: #FF0000; background-color: {bg};
                            border: 2px solid #FF0000; }}
                        QPushButton:checked:hover {{ color: #FF0000;
                            background-color: {hover}; border: 2px solid #FF0000; }}
                        QPushButton:pressed {{ background-color: {active}; }}
                        QPushButton:disabled {{ color: #777777; background-color: {active}; }}
                        QToolTip {{ color: {fg}; background-color: {bg};
                            border: 2px solid {fg}; padding: 5px; }}
                    """)
                else:
                    btn.setStyleSheet(f"""
                        QPushButton {{ color: {fg}; background-color: {bg};
                            border: 2px solid {fg}; border-radius: 8px;
                            padding: 5px; font-weight: bold; }}
                        QPushButton:hover {{ color: {fg}; background-color: {hover};
                            border: 2px solid {fg}; }}
                        QPushButton:pressed {{ color: {fg}; background-color: {active};
                            border: 2px solid {fg}; }}
                        QPushButton:disabled {{ color: #777777; background-color: {active}; }}
                        QToolTip {{ color: {fg}; background-color: {bg};
                            border: 2px solid {fg}; padding: 5px; }}
                    """)
            except RuntimeError:
                continue



    def force_user_leds_static(self):
        """User-LEDs statisch setzen (NUR User-LEDs, Farbe passt sich dem Theme an!)"""
        global current_diff_colors

        # 1. Aktuelle Akzentfarbe (z.B. Gold oder Matrix-Grün) holen
        fg = current_diff_colors.get("fg", "#EAFF00")

        # 2. Status prüfen: Sollen die LEDs leuchten (AN) oder schlafen (AUS)?
        is_enabled = getattr(self, "current_config", {}).get("led_enabled", True)

        if not is_enabled:
            # Falls AUS: Akzentfarbe auf 20% Helligkeit dimmen (deine neue Funktion!)
            target_color = self.adjust_color(fg, 0.2)
            border_color = "#111"
        else:
            # Falls AN: Volle Akzentfarbe (aber statisch, kein Blinken)
            target_color = fg
            border_color = "#555"

        # 3. Timer sofort stoppen (Wichtig gegen Ghost-Blinking)
        if hasattr(self, "blink_timer"):
            self.blink_timer.stop()

        # 4. Stylesheet auf alle User-LEDs anwenden
        for led in getattr(self, "user_leds", []):
            try:
                led.setStyleSheet(
                    f"""
                    QLabel {{
                        background-color: {target_color};
                        border: 1px solid {border_color};
                        border-radius: 4px;
                    }}
                """
                )
            except:
                continue

        # Internen Status zurücksetzen
        self._blink_state = False

    def toggle_theme(self):
        """
        Schaltet zwischen Light, Dark und Matrix Mode um, aktualisiert die UI
        und speichert die Auswahl dauerhaft in der Config-Datei.
        """

        # --- Final Label ausblenden, falls sichtbar ---
        if hasattr(self, "hide_final_label"):
            self.hide_final_label()
        elif hasattr(self, "final_label") and self.final_label:
            self.final_label.hide()
        import json

        # Aktuellen Modus aus den globalen Variablen holen (geladen durch load_config)
        current_mode = globals().get("THEME_MODE", "standard")
        lang = getattr(self, "LANG", "de").lower()

        # 1. Logik für den Wechsel (Rotation: Standard -> Dark -> Matrix -> zurück)
        if current_mode == "standard":
            new_mode = "dark"
        elif current_mode == "dark":
            new_mode = "matrix"
        else:
            new_mode = "standard"

        # 2. Globale Variable sofort aktualisieren
        globals()["THEME_MODE"] = new_mode

        # 3. THEMEN ANWENDEN
        if new_mode == "standard":
            # --- LIGHT MODE ---
            self.setStyleSheet("background-color: #F5F5F5; color: #222;")
            self.info_text.setStyleSheet(
                "background-color: #FFFFFF; color: #222; border: 1px solid #CCC; border-radius: 5px;"
            )
            if hasattr(self, "header_widget"):
                self.header_widget.setStyleSheet(
                    "background-color: #E0E0E0; border: 1px solid #BBB; border-radius: 10px;"
                )
            self.btn_theme.setStyleSheet(
                "background-color: #DDD; color: #222; border: 1px solid #BBB; border-radius: 4px; font-size: 10px;"
            )
            self.btn_theme.setText(_core_direct_text(self, "light_mode"))

            pbar = getattr(self, "progress_bar", None)
            if pbar and pbar.value() <= 0:
                pbar.setStyleSheet(
                    "QProgressBar { text-align: center; border: 1px solid #BBB; border-radius: 5px; background-color: #EEE; color: #222; }"
                )
                pbar.setFormat(_core_rest_text(lang, "core_346"))

        elif new_mode == "dark":
            # --- DARK MODE ---
            self.setStyleSheet("background-color: #2F2F2F; color: #EEE;")
            self.info_text.setStyleSheet(
                "background-color: #000000; color: #FFFFFF; border: 1px solid #444; border-radius: 5px;"
            )
            if hasattr(self, "header_widget"):
                self.header_widget.setStyleSheet(
                    "background-color: #2F2F2F; border: 1px solid #444; border-radius: 10px;"
                )
            self.btn_theme.setStyleSheet(
                "background-color: #3D3D3D; color: #EEE; border: 1px solid #555; border-radius: 4px; font-size: 10px;"
            )
            self.btn_theme.setText(_core_direct_text(self, "dark_mode"))

            pbar = getattr(self, "progress_bar", None)
            if pbar and pbar.value() <= 0:
                rainbow = (
                    "qlineargradient(x1:0, y1:0, x2:1, y2:0, "
                    "stop:0.0 #FF0000, stop:0.2 #FF7F00, stop:0.4 #FFFF00, "
                    "stop:0.6 #00FF00, stop:0.8 #0000FF, stop:1.0 #8B00FF)"
                )
                pbar.setStyleSheet(
                    f"QProgressBar {{ text-align: center; border: 2px solid #222; border-radius: 6px; background-color: #111; color: black; font-weight: bold; }}"
                    f"QProgressBar::chunk {{ background: {rainbow}; border-radius: 4px; }}"
                )
                pbar.setFormat(_core_rest_text(lang, "core_374"))

        elif new_mode == "matrix":
            # --- MATRIX MODE ---
            # Klassisches Hacker-Grün auf Schwarz
            self.setStyleSheet("background-color: #000000; color: #00FF00;")
            self.info_text.setStyleSheet(
                "background-color: #000000; color: #00FF00; border: 1px solid #00FF00; border-radius: 5px; font-family: 'Courier New';"
            )
            if hasattr(self, "header_widget"):
                self.header_widget.setStyleSheet(
                    "background-color: #000000; border: 1px solid #00FF00; border-radius: 10px;"
                )
            self.btn_theme.setStyleSheet(
                "background-color: #000000; color: #00FF00; border: 1px solid #00FF00; border-radius: 4px; font-size: 10px;"
            )
            self.btn_theme.setText(_core_direct_text(self, "matrix_mode"))

            pbar = getattr(self, "progress_bar", None)
            if pbar and pbar.value() <= 0:
                pbar.setStyleSheet(
                    "QProgressBar { text-align: center; border: 1px solid #00FF00; border-radius: 5px; background-color: #000; color: #00FF00; }"
                    "QProgressBar::chunk { background-color: #008800; }"
                )
                pbar.setFormat(_core_rest_text(lang, "core_398"))

        # 4. SPEICHERN IN DATEI (Persistenz)
        try:
            # Nutzt die CONFIG_FILE Konstante aus dem globalen Scope
            config_path = globals().get("CONFIG_FILE", "config.json")
            if os.path.exists(config_path):
                with open(config_path, "r", encoding="utf-8") as f:
                    cfg = json.load(f)

                cfg["theme_mode"] = new_mode

                from config_manager import _write_config_with_webif
                _write_config_with_webif(config_path, cfg)
        except Exception as e:
            print(f"⚠️ Fehler beim Speichern des Themes: {e}")


    def show_info(self):
        """Zeigt das Info-Fenster mit sprachabhängigen Texten und Theme-Farben."""
        from PyQt6.QtWidgets import (
            QApplication,
            QDialog,
            QVBoxLayout,
            QHBoxLayout,
            QFormLayout,
            QLabel,
            QGroupBox,
            QPushButton,
            QStyle,
        )
        from PyQt6.QtGui import QFont
        from PyQt6.QtCore import Qt

        lang = str(getattr(self, "LANG", "de")).lower()[:2]
        is_de = lang == "de"
        t = TEXTS.get(lang, TEXTS.get("en", {}))

        # --------------------------------------------------
        # Info-Button: Tooltip sicherstellen
        # --------------------------------------------------
        info_btn = getattr(self, "btn_info", None)

        if info_btn is not None:
            info_btn.setToolTip(
                _core_rest_text(getattr(self, "LANG", "de"), "core_443")
            )
            info_btn.setToolTipDuration(10000)

            # Sicherstellen, dass der Button die Methode öffnet.
            try:
                info_btn.clicked.disconnect(self.show_info)
            except (TypeError, RuntimeError):
                pass

            info_btn.clicked.connect(self.show_info)

        # --------------------------------------------------
        # Dialog erstellen
        # --------------------------------------------------
        info_dialog = QDialog(self)
        info_dialog.setWindowTitle(
            t.get("info_title", "About OSCam Emu Toolkit")
        )
        info_dialog.resize(450, 410)
        info_dialog.setMinimumHeight(390)
        info_dialog.setMaximumHeight(450)

        # --------------------------------------------------
        # Farben aus dem aktuellen Theme laden
        # --------------------------------------------------
        colors = globals().get("current_diff_colors", {})

        bg_color = colors.get("bg", "#FFFFFF")
        text_color = colors.get("text", "#000000")
        border_col = colors.get("border", "#888888")
        active_color = colors.get("active", "#e0e0e0")

        info_dialog.setStyleSheet(
            f"""
            QDialog {{
                background-color: {bg_color};
            }}
            """
        )

        layout = QVBoxLayout(info_dialog)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # --------------------------------------------------
        # Header
        # --------------------------------------------------
        header_layout = QHBoxLayout()

        icon_label = QLabel()
        icon = QApplication.style().standardIcon(
            QStyle.StandardPixmap.SP_MessageBoxInformation
        )
        icon_label.setPixmap(icon.pixmap(64, 64))

        title_vbox = QVBoxLayout()

        title_label = QLabel("OSCam Emu Patch Manager")
        title_label.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        title_label.setStyleSheet("color: #0000FF;")

        version_label = QLabel(f"Version {APP_VERSION}")
        version_label.setStyleSheet("color: #666666;")

        title_vbox.addWidget(title_label)
        title_vbox.addWidget(version_label)

        header_layout.addWidget(icon_label)
        header_layout.addLayout(title_vbox)
        header_layout.addStretch()

        layout.addLayout(header_layout)

        # --------------------------------------------------
        # Credits / Authors
        # --------------------------------------------------
        credits_title = t.get("credits_label", "Credits / Authors")
        credits_group = QGroupBox(credits_title)

        credits_group.setStyleSheet(
            f"""
            QGroupBox {{
                color: {text_color};
                border: 1px solid {border_col};
                margin-top: 10px;
                font-weight: bold;
            }}
            """
        )

        credits_layout = QFormLayout(credits_group)

        author_label = QLabel(
            _core_rest_text(getattr(self, "LANG", "de"), "core_539")
        )
        author_val = QLabel("<b>speedy005</b>")
        author_val.setStyleSheet("color: #008000;")

        emu_label = QLabel(
            _core_rest_text(getattr(self, "LANG", "de"), "core_545")
        )
        emu_val = QLabel("OSCam-Emu Team")
        emu_val.setStyleSheet("color: #0000FF;")

        license_label = QLabel(_core_rest_text(getattr(self, "LANG", "de"), "core_550"))
        lic_val = QLabel(_core_direct_text(self, "mit_license"))
        lic_val.setStyleSheet("color: #FF0000;")

        for label in (author_label, emu_label, license_label):
            label.setStyleSheet(f"color: {text_color};")

        credits_layout.addRow(author_label, author_val)
        credits_layout.addRow(emu_label, emu_val)
        credits_layout.addRow(license_label, lic_val)

        layout.addWidget(credits_group)

        # --------------------------------------------------
        # OSCam-Quellrepository
        # --------------------------------------------------
        source_title = (
            _core_rest_text(getattr(self, "LANG", "de"), "core_567")
        )

        source_group = QGroupBox(source_title)
        source_group.setStyleSheet(
            f"""
            QGroupBox {{
                color: {text_color};
                border: 1px solid {border_col};
                margin-top: 10px;
                font-weight: bold;
            }}
            """
        )

        source_layout = QVBoxLayout(source_group)

        try:
            active_source = get_selected_stream_repo_name()
        except Exception:
            active_source = _core_rest_text(getattr(self, "LANG", "de"), "core_589")

        try:
            active_url = get_selected_stream_repo_url()
        except Exception:
            active_url = ""

        source_label = QLabel(f"{active_source}\n{active_url}")
        source_label.setWordWrap(True)
        source_label.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        source_label.setStyleSheet(f"color: {text_color};")

        source_layout.addWidget(source_label)
        layout.addWidget(source_group)

        # --------------------------------------------------
        # Copyright
        # --------------------------------------------------
        copy_label = QLabel(
            _core_rest_text(getattr(self, "LANG", "de"), "core_610")
        )
        copy_label.setFont(QFont("Arial", 8))
        copy_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        copy_label.setStyleSheet(f"color: {text_color};")

        layout.addWidget(copy_label)

        # --------------------------------------------------
        # Schließen-Button
        # --------------------------------------------------
        close_btn = icon_button('close', t.get("close", _core_rest_text(getattr(self, "LANG", "de"), "core_623")))
        close_btn.setMinimumHeight(40)

        button_radius = getattr(self, "BUTTON_RADIUS", 8)

        close_btn.setStyleSheet(
            f"""
            QPushButton {{
                border-radius: {button_radius}px;
                background-color: {active_color};
                color: #0000FF;
                font-weight: bold;
                border: 1px solid {border_col};
                padding: 6px;
            }}
            QPushButton:hover {{
                border: 1px solid #0000FF;
            }}
            """
        )

        close_btn.clicked.connect(info_dialog.accept)
        layout.addWidget(close_btn)

        # Dialog modal anzeigen
        info_dialog.exec()



    def resizeEvent(self, event):
        """
        Zentrale Steuerung für die UI-Skalierung bei Auflösungsänderung.
        Passt Header, Logo, Schriftgrößen und Overlay an.
        """
        QWidget.resizeEvent(self, event)

        # Responsive Breiten für Status- und Einstellungsleiste:
        # feste Pixelbreiten waren auf schmalen Fenstern unnötig platzintensiv.
        try:
            compact = self.width() < 1150
            if hasattr(self, "status_info_label"):
                self.status_info_label.setFixedWidth(145 if compact else 220)
                self.status_info_label.setStyleSheet(
                    "color: #FF0000; font-size: %dpx; font-weight: bold; border: none; background: transparent;"
                    % (16 if compact else 22)
                )
            if hasattr(self, "btn_matrix"):
                self.btn_matrix.setFixedWidth(180 if compact else 300)
            if hasattr(self, "btn_theme"):
                self.btn_theme.setFixedWidth(130 if compact else 200)
            if hasattr(self, "slider_speed"):
                self.slider_speed.setFixedWidth(75 if compact else 110)
            if hasattr(self, "lbl_speed_val"):
                self.lbl_speed_val.setFixedWidth(65 if compact else 85)
            if hasattr(self, "language_box"):
                self.language_box.setFixedWidth(65 if compact else 80)
            if hasattr(self, "color_label"):
                self.color_label.setFixedWidth(85 if compact else 120)
            if hasattr(self, "color_box"):
                self.color_box.setFixedWidth(95 if compact else 120)
            if hasattr(self, "commit_label"):
                self.commit_label.setFixedWidth(100 if compact else 140)
            if hasattr(self, "commit_spin"):
                self.commit_spin.setFixedWidth(65 if compact else 75)
        except RuntimeError:
            # Widgets können während des Schließens bereits zerstört sein.
            pass

        # Buttonhöhen und Beschriftungen bei jeder Fenstergrößenänderung neu berechnen.
        QTimer.singleShot(0, self._fit_all_button_texts)

        # 1. Header-Steuerelemente responsiv anpassen
        if hasattr(self, "header_widget"):
            QTimer.singleShot(0, self._fit_header_controls)

        # 2. Dynamische Schriftgrößen berechnen
        dynamic_size = max(10, int(self.width() / 90))

        button_font = QFont(
            "Arial", dynamic_size, QFont.Weight.Bold
        )
        label_font = QFont(
            "Arial", max(9, dynamic_size - 1)
        )
        clock_font = QFont(
            "Arial",
            max(12, int(dynamic_size * 0.9)),
            QFont.Weight.Bold,
        )

        # 3. Alle Buttons aktualisieren
        for btn in getattr(self, "all_buttons", []):
            btn.setFont(button_font)


        # 4. Aktions-Grid aktualisieren
        for btn in getattr(self, "buttons", {}).values():
            btn.setFont(button_font)

        # 5. Uhr aktualisieren
        
        # Uhr und Datum immer gleich groß und fett
        clock_date_font = QFont(
            "Segoe UI",
            max(12, int(dynamic_size * 0.9)),
            QFont.Weight.Bold,
        )

        if hasattr(self, "digital_clock"):
            self.digital_clock.setFont(clock_date_font)

        if hasattr(self, "date_label"):
            self.date_label.setFont(clock_date_font)


        # 6. Header-Labels aktualisieren
        if hasattr(self, "lang_label"):
            self.lang_label.setFont(label_font)

        if hasattr(self, "color_label"):
            self.color_label.setFont(label_font)

        if hasattr(self, "commit_label"):
            self.commit_label.setFont(label_font)

        # 7. Logo einmal nach der Layout-Aktualisierung skalieren
        if (
            hasattr(self, "logo_label")
            and getattr(self, "original_pixmap", None) is not None
        ):
            QTimer.singleShot(0, self._fit_header_logo)

        # 8. Info-Text aktualisieren
        if hasattr(self, "info_text"):
            text_font = QFont(
                "Courier", max(10, dynamic_size)
            )
            self.info_text.setFont(text_font)

        # 9. Lade-Overlay auf Fenstergröße halten
        if getattr(self, "loading_overlay", None):
            self.loading_overlay.setGeometry(self.rect())


    def checkout_streamboard_revision(self):
        """
        Wählt eine beliebige Streamboard-Git-Revision aus und checkt sie
        im lokalen STREAMREPO als detached HEAD aus.

        Wichtig:
        - Es werden keine untracked Dateien gelöscht.
        - Bei einem nicht sauberen Working Tree wird der Vorgang abgebrochen.
        - Ein Commit kann aus der Liste gewählt oder als SHA manuell eingegeben werden.
        - Die Auswahl wird in self.selected_streamboard_commit gespeichert und
          anschließend von create_patch() als Patch-Basis verwendet.
        """
        import os
        import re
        import subprocess

        from PyQt6.QtWidgets import (
            QApplication,
            QComboBox,
            QDialog,
            QDialogButtonBox,
            QLabel,
            QLineEdit,
            QListWidget,
            QListWidgetItem,
            QMessageBox,
            QPushButton,
            QVBoxLayout,
        )

        lang = str(getattr(self, "LANG", "de")).lower()[:2]
        is_de = lang == "de"

        texts = getattr(self, "TEXT", {}) or {}

        def tr(key, de_fallback, en_fallback):
            return texts.get(key) or (
                de_fallback if is_de else en_fallback
            )

        stream_dir = os.path.abspath(
            globals().get("STREAMREPO", "")
        )
        stream_choices = dict(STREAM_REPO_CHOICES)
        stream_url = str(get_selected_stream_repo_url()).strip()

        
        if stream_url not in stream_choices.values():
            stream_choices[tr(
                "current_source",
                "Aktuelle Quelle",
                "Current Source"
            )] = stream_url


        if not stream_dir:
            QMessageBox.critical(
                self,
                "Streamboard",
                _core_rest_text(getattr(self, "LANG", "de"), "checkout_1022")
            )
            return False

        try:
            git = find_git_executable()
        except Exception:
            git = None

        if not git:
            QMessageBox.critical(
                self,
                "Git",
                _core_rest_text(getattr(self, "LANG", "de"), "checkout_1037")
            )
            return False

        def git_run(args, cwd=stream_dir, check=True, timeout=1200):
            result = subprocess.run(
                [git] + list(args),
                cwd=cwd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout,
            )
            out = (result.stdout or "").strip()
            err = (result.stderr or "").strip()
            if check and result.returncode != 0:
                raise RuntimeError(err or out or "Git command failed")
            return out

        try:
            # Repository bei Bedarf anlegen/klonen.
            if not os.path.isdir(stream_dir) or not os.path.isdir(
                os.path.join(stream_dir, ".git")
            ):
                ensure_git_repository(
                    stream_dir,
                    stream_url,
                    description="Streamboard",
                    clone_timeout=1200,
                )

            # Sicherheitsprüfung: niemals uncommitted Änderungen überschreiben.
            status = git_run(["status", "--porcelain"], timeout=60)
            if status:
                QMessageBox.warning(
                    self,
                    "Streamboard",
                    _core_rest_text(getattr(self, "LANG", "de"), "checkout_1078")
                )
                return False

            dialog = QDialog(self)
            dialog.setModal(True)
            dialog.resize(900, 620)
            
            dialog.setWindowTitle(
                tr(
                    "select_revision",
                    "Streamboard Git-Revision auswählen",
                    "Select Streamboard Git Revision"
                )
            )


            layout = QVBoxLayout(dialog)

            info = QLabel(
                _core_rest_text(getattr(self, "LANG", "de"), "checkout_1106")
            )
            info.setWordWrap(True)
            layout.addWidget(info)
            repo_label = QLabel(
                _core_rest_text(getattr(self, "LANG", "de"), "checkout_1117")
            )
            layout.addWidget(repo_label)

            repo_combo = QComboBox(dialog)
            repo_names = list(stream_choices.keys())
            selected_repo_name = next(
                (
                    name for name, url in stream_choices.items()
                    if url == stream_url
                ),
                repo_names[0] if repo_names else "",
            )
            repo_combo.addItems(repo_names)
            if selected_repo_name:
                repo_combo.setCurrentText(selected_repo_name)

            # Git-Quellenauswahl passend zum aktiven GUI-Theme hervorheben.
            colors = globals().get("current_diff_colors", {}) or {}
            bg = colors.get("bg", "#2F2F2F")
            fg = colors.get("fg", colors.get("text", "#FFFFFF"))
            hover = colors.get("hover", "#444444")
            active = colors.get("active", "#666666")

            repo_combo.setStyleSheet(f"""
                QComboBox {{
                    background-color: {active};
                    color: {fg};
                    border: 2px solid {hover};
                    border-radius: 7px;
                    padding: 6px 10px;
                    min-height: 30px;
                    font-weight: 700;
                }}
                QComboBox:hover {{
                    border: 2px solid {fg};
                }}
                QComboBox QAbstractItemView {{
                    background-color: {bg};
                    color: {fg};
                    border: 1px solid {hover};
                    selection-background-color: {hover};
                    selection-color: {fg};
                    outline: none;
                }}
                QComboBox QAbstractItemView::item {{
                    padding: 7px 10px;
                    min-height: 26px;
                }}
                QComboBox QAbstractItemView::item:selected {{
                    background-color: {active};
                    color: {fg};
                    border-left: 3px solid {hover};
                }}
                QComboBox QAbstractItemView::item:hover {{
                    background-color: {hover};
                    color: {fg};
                }}
            """)

            layout.addWidget(repo_combo)
            current = getattr(self, "selected_streamboard_commit", "")
            if current:
                current_label = QLabel(
                    _core_rest_text(getattr(self, "LANG", "de"), "checkout_1182", current=current)
                )
                layout.addWidget(current_label)

            commit_list = QListWidget(dialog)
            layout.addWidget(commit_list)

            sha_edit = QLineEdit(dialog)
            sha_edit.setPlaceholderText(
                _core_rest_text(getattr(self, "LANG", "de"), "checkout_1192")
            )
            layout.addWidget(sha_edit)

            refresh_button = icon_button('refresh', 
                _core_rest_text(getattr(self, "LANG", "de"), "checkout_1199")
            )
            layout.addWidget(refresh_button)

            
            buttons = QDialogButtonBox(
                QDialogButtonBox.StandardButton.Ok
                | QDialogButtonBox.StandardButton.Cancel,
                parent=dialog,
            )

            buttons.button(
                QDialogButtonBox.StandardButton.Ok
            ).setText(_core_rest_text(getattr(self, "LANG", "de"), "checkout_1212"))

            buttons.button(
                QDialogButtonBox.StandardButton.Cancel
            ).setText(_core_rest_text(getattr(self, "LANG", "de"), "checkout_1216"))

            layout.addWidget(buttons)

            layout.addWidget(buttons)

            def use_list_selection():
                item = commit_list.currentItem()
                if item is not None:
                    sha_edit.setText(str(item.data(0x0100)))

            commit_list.itemDoubleClicked.connect(
                lambda _item: use_list_selection()
            )
            commit_list.currentItemChanged.connect(
                lambda _current, _previous: use_list_selection()
            )

            # Refresh schließt den Dialog nicht. Die Liste wird neu aufgebaut.
            
            def refresh_list():
                try:
                    if git_run(["status", "--porcelain"], timeout=60):
                        QMessageBox.warning(
                            dialog,
                            "Streamboard",
                            tr(
                                "working_tree_not_clean",
                                "Arbeitsverzeichnis ist nicht sauber.",
                                "Working tree is not clean."
                            )
                        )
                        return

                    selected_name = repo_combo.currentText()
                    selected_url = str(
                        stream_choices.get(selected_name, "")
                    ).strip()

                    if not selected_url:
                        raise RuntimeError(
                            tr(
                                "no_repository_url",
                                "Für die ausgewählte Quelle ist keine URL definiert.",
                                "No URL is defined for the selected source."
                            )
                        )

                    # Getrennte lokale Referenzen für beide Quellen.
                    source_key = (
                        "speedy"
                        if "speedy" in selected_name.casefold()
                        else "streamboard"
                    )
                    remote_prefix = (
                        f"refs/remotes/revision-picker/{source_key}"
                    )

                    commit_list.clear()
                    sha_edit.clear()

                    # Alle Branches der ausgewählten Quelle aktualisieren.
                    git_run(
                        [
                            "fetch",
                            "--prune",
                            "--force",
                            selected_url,
                            f"+refs/heads/*:{remote_prefix}/*",
                        ],
                        timeout=1200,
                    )

                    refs_output = git_run(
                        [
                            "for-each-ref",
                            "--format=%(refname)",
                            remote_prefix,
                        ],
                        timeout=60,
                    )

                    if not refs_output:
                        raise RuntimeError(
                            _core_rest_text(getattr(self, "LANG", "de"), "checkout_1300")
                        )

                    commits_by_sha = {}

                    for ref in refs_output.splitlines():
                        ref = ref.strip()
                        if not ref:
                            continue

                        branch_name = ref.removeprefix(
                            remote_prefix + "/"
                        )

                        fresh = git_run(
                            [
                                "log",
                                ref,
                                "-100",
                                "--date=format:%Y-%m-%d %H:%M",
                                "--format=%H%x09%ad%x09%s",
                            ],
                            timeout=120,
                        )

                        for line in fresh.splitlines():
                            parts = line.split("\t", 2)
                            if len(parts) != 3:
                                continue

                            sha, date_text, subject = parts
                            sha = sha.lower()

                            if not re.fullmatch(r"[0-9a-f]{40}", sha):
                                continue

                            commits_by_sha.setdefault(
                                sha,
                                (sha, date_text, branch_name, subject)
                            )

                    commits = sorted(
                        commits_by_sha.values(),
                        key=lambda item: item[1],
                        reverse=True,
                    )

                    for sha, date_text, branch_name, subject in commits:
                        item = QListWidgetItem(
                            f"{date_text}  [{branch_name}]  "
                            f"{sha[:12]}  {subject}"
                        )
                        item.setData(0x0100, sha)
                        commit_list.addItem(item)

                except Exception as exc:
                    QMessageBox.critical(
                        dialog,
                        "Git",
                        str(exc),
                    )

            refresh_button.clicked.connect(refresh_list)
            repo_combo.currentTextChanged.connect(
                lambda _name: refresh_list()
            )
            refresh_list()
            buttons.accepted.connect(dialog.accept)
            buttons.rejected.connect(dialog.reject)

            if dialog.exec() != QDialog.DialogCode.Accepted:
                return False
            stream_url = str(
                stream_choices.get(repo_combo.currentText(), "")
            ).strip()

            
            if not stream_url:
                QMessageBox.warning(
                    self,
                    "Streamboard",
                    tr(
                        "no_repository_url",
                        "Für das ausgewählte Repository fehlt die URL.",
                        "The selected repository has no URL."
                    )
                )
                return False

                
            selected = sha_edit.text().strip()
            if not selected:
                QMessageBox.warning(
                    self,
                    "Streamboard",
                    _core_rest_text(getattr(self, "LANG", "de"), "checkout_1397")
                )
                return False

            if not re.fullmatch(r"[0-9a-fA-F]{40}", selected):
                QMessageBox.warning(
                    self,
                    "Streamboard",
                    _core_rest_text(getattr(self, "LANG", "de"), "checkout_1407")
                )
                return False

            selected = selected.lower()

            # Commit bei manueller Eingabe explizit vom Streamboard-Server holen.
            local_selected = git_run(
                ["rev-parse", "--verify", selected + "^{commit}"],
                check=False,
                timeout=60,
            )
            if local_selected != selected:
                git_run(
                    ["fetch", stream_url, selected],
                    timeout=1200,
                )
                local_selected = git_run(
                    ["rev-parse", "--verify", selected + "^{commit}"],
                    check=False,
                    timeout=60,
                )

            if local_selected != selected:
                raise RuntimeError(
                    _core_rest_text(getattr(self, "LANG", "de"), "checkout_1434")
                )

            # Exakt diesen Commit auschecken. Kein Reset --hard und kein git clean.
            git_run(
                ["checkout", "--detach", selected],
                timeout=1200,
            )

            checked_out = git_run(
                ["rev-parse", "HEAD"],
                timeout=60,
            )
            if checked_out != selected:
                raise RuntimeError(
                    _core_rest_text(getattr(self, "LANG", "de"), "checkout_1451")
                )

            self.selected_streamboard_commit = selected
            self.selected_streamboard_commit_repo_url = stream_url
            self.display_streamboard_commit = selected
            self.update_revision_button_labels()
            # Commit und Herkunft für bestehende Helfer verfügbar machen.
            globals()["SELECTED_STREAMBOARD_COMMIT"] = selected
            globals()["SELECTED_STREAMBOARD_COMMIT_REPO_URL"] = stream_url

            # Button/Status optisch aktualisieren, falls vorhanden.
            status_text = (
                _core_rest_text(getattr(self, "LANG", "de"), "checkout_1466", short_sha=selected[:12])
            )
            try:
                if hasattr(self, "info_text"):
                    self.info_text.append(
                        f"<b>✅ {status_text}</b>"
                    )
                    self.info_text.ensureCursorVisible()
            except Exception:
                pass

            try:
                QApplication.processEvents()
            except Exception:
                pass

            QMessageBox.information(
                self,
                "Streamboard",
                _core_rest_text(getattr(self, "LANG", "de"), "checkout_1487", selected=selected)
            )
            return True

        except Exception as exc:
            print("[STREAMBOARD CHECKOUT] Fehler:", repr(exc), flush=True)
            try:
                QMessageBox.critical(
                    self,
                    "Streamboard Git",
                    _core_direct_text(self, "checkout_error", error=exc)
                )
            except Exception:
                pass
            return False

    def checkout_emu_revision(self):
        """
        Wählt eine beliebige OSCam-Emu-Git-Revision aus und checkt sie
        im lokalen PATCH_EMU_GIT_DIR als detached HEAD aus.

        Das Verhalten entspricht dem Streamboard-Revisionsdialog:
        - letzte 100 Commits anzeigen
        - Commit per Liste oder vollständiger SHA auswählen
        - Commit-Liste aktualisieren
        - Auswahl in self.selected_emu_commit speichern
        - Auswahl wird beim nächsten Patchlauf als exakte OSCam-Emu-Basis verwendet
        """
        import os
        import re
        import subprocess

        from PyQt6.QtWidgets import (
            QApplication,
            QComboBox,
            QDialog,
            QDialogButtonBox,
            QLabel,
            QLineEdit,
            QListWidget,
            QListWidgetItem,
            QMessageBox,
            QPushButton,
            QVBoxLayout,
        )

        lang = str(getattr(self, "LANG", "de")).lower()[:2]
        is_de = lang == "de"

        texts = getattr(self, "TEXT", {}) or {}

        def tr(key, de_fallback, en_fallback):
            return texts.get(key) or (
                de_fallback if is_de else en_fallback
            )

        from paths import EMU_SOURCE_DIR

        emu_dir = os.path.abspath(EMU_SOURCE_DIR)

        # Die aktive OSCam-Emu-URL kommt aus der bestehenden GUI-Konfiguration.
        try:
            emu_url, emu_branch = get_emu_repository_config()
        except Exception:
            emu_url = globals().get(
                "EMUREPO_URL",
                "https://github.com/oscam-mirror/oscam-emu.git"
            )
            emu_branch = "master"

        emu_url = str(emu_url or "").strip()
        emu_branch = str(emu_branch or "master").strip() or "master"
        emu_repo_choices = {
            "OSCam-EMU Mirror": "https://github.com/oscam-mirror/oscam-emu.git",
            "speedy005 OSCam-EMU": "https://github.com/speedy005/Oscam-emu.git",
        }

        
        if emu_url not in emu_repo_choices.values():
            emu_repo_choices[tr(
                "current_source",
                "Aktuelle Quelle",
                "Current Source"
            )] = emu_url

        if not emu_dir:
            QMessageBox.critical(
                self,
                "OSCam-Emu",
                _core_rest_text(getattr(self, "LANG", "de"), "checkout_1582")
            )
            return False

        try:
            git = find_git_executable()
        except Exception:
            git = None

        if not git:
            QMessageBox.critical(
                self,
                "Git",
                _core_rest_text(getattr(self, "LANG", "de"), "checkout_1597")
            )
            return False

        def git_run(args, cwd=emu_dir, check=True, timeout=1200):
            result = subprocess.run(
                [git] + list(args),
                cwd=cwd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout,
            )
            out = (result.stdout or "").strip()
            err = (result.stderr or "").strip()
            if check and result.returncode != 0:
                raise RuntimeError(err or out or "Git command failed")
            return out

        try:
            # Repository bei Bedarf mit der aktuell konfigurierten URL anlegen.
            if not os.path.isdir(emu_dir) or not os.path.isdir(
                os.path.join(emu_dir, ".git")
            ):
                ensure_git_repository(
                    emu_dir,
                    emu_url,
                    description="OSCam-Emu",
                    clone_timeout=1200,
                )

            # Das lokale OSCam-Emu-Repository immer an die aktuell über
            # "Repo URL" ausgewählte Quelle anbinden.
            #
            # WICHTIG: sync_emu_origin() ist ein lokaler Helfer innerhalb
            # von create_patch() und steht in diesem GUI-Dialog nicht zur
            # Verfügung. Deshalb wird die Origin-URL hier direkt
            # synchronisiert. So entsteht kein "name ... is not defined".
            current_origin = git_run(
                ["remote", "get-url", "origin"],
                check=False,
                timeout=60,
            ).strip()

            if not current_origin:
                git_run(
                    ["remote", "add", "origin", emu_url],
                    timeout=60,
                )
            elif current_origin.rstrip("/") != emu_url.rstrip("/"):
                git_run(
                    ["remote", "set-url", "origin", emu_url],
                    timeout=60,
                )

            # Keine lokalen Änderungen überschreiben.
            status = git_run(["status", "--porcelain"], timeout=60)
            if status:
                QMessageBox.warning(
                    self,
                    "OSCam-Emu",
                    _core_rest_text(getattr(self, "LANG", "de"), "checkout_1662")
                )
                return False

            # Den konfigurierten Branch aktualisieren und als Remote-Referenz bereitstellen.
            git_run(["fetch", "origin", emu_branch], timeout=1200)

            remote_ref = f"origin/{emu_branch}"
            if not git_run(
                ["rev-parse", "--verify", remote_ref],
                check=False,
                timeout=60,
            ):
                raise RuntimeError(
                    _core_direct_text(self, "emu_branch_missing", branch=emu_branch)
                )

            commits_raw = git_run(
                [
                    "log",
                    remote_ref,
                    "-100",
                    "--date=format:%Y-%m-%d %H:%M",
                    "--format=%H%x09%ad%x09%s",
                ],
                timeout=120,
            )

            commits = []
            for line in commits_raw.splitlines():
                parts = line.split("\t", 2)
                if len(parts) != 3:
                    continue
                sha, date_text, subject = parts
                if not re.fullmatch(r"[0-9a-fA-F]{40}", sha):
                    continue
                commits.append((sha.lower(), date_text, subject))

            
            dialog = QDialog(self)
            dialog.setWindowTitle(
                tr(
                    "select_revision",
                    "OSCam-Emu Revision auswählen",
                    "Select OSCam-Emu Revision"
                )
            )
            dialog.resize(850, 600)

            layout = QVBoxLayout(dialog)
            repo_label = QLabel(
                tr(
                    "select_repository",
                    "Git-Repository für die Commit-Liste:",
                    "Git repository for the commit list:"
                )
            )
            layout.addWidget(repo_label)


            repo_combo = QComboBox(dialog)

            for repo_name, repo_url in emu_repo_choices.items():
                repo_combo.addItem(repo_name, repo_url)

            current_index = repo_combo.findData(emu_url)
            if current_index >= 0:
                repo_combo.setCurrentIndex(current_index)


            # Git-Quellenauswahl passend zum aktiven GUI-Theme hervorheben.
            colors = globals().get("current_diff_colors", {}) or {}
            bg = colors.get("bg", "#2F2F2F")
            fg = colors.get("fg", colors.get("text", "#FFFFFF"))
            hover = colors.get("hover", "#444444")
            active = colors.get("active", "#666666")

            repo_combo.setStyleSheet(f"""
                QComboBox {{
                    background-color: {active};
                    color: {fg};
                    border: 2px solid {hover};
                    border-radius: 7px;
                    padding: 6px 10px;
                    min-height: 30px;
                    font-weight: 700;
                }}
                QComboBox:hover {{
                    border: 2px solid {fg};
                }}
                QComboBox QAbstractItemView {{
                    background-color: {bg};
                    color: {fg};
                    border: 1px solid {hover};
                    selection-background-color: {hover};
                    selection-color: {fg};
                    outline: none;
                }}
                QComboBox QAbstractItemView::item {{
                    padding: 7px 10px;
                    min-height: 26px;
                }}
                QComboBox QAbstractItemView::item:selected {{
                    background-color: {active};
                    color: {fg};
                    border-left: 3px solid {hover};
                }}
                QComboBox QAbstractItemView::item:hover {{
                    background-color: {hover};
                    color: {fg};
                }}
            """)

            layout.addWidget(repo_combo)
            info = QLabel(
                _core_rest_text(getattr(self, "LANG", "de"), "checkout_1785")
            )
            info.setWordWrap(True)
            layout.addWidget(info)

            current = getattr(self, "selected_emu_commit", "")
            if current:
                current_label = QLabel(
                    _core_rest_text(getattr(self, "LANG", "de"), "checkout_1798", current=current)
                )
                layout.addWidget(current_label)

            commit_list = QListWidget(dialog)
            layout.addWidget(commit_list)

            for sha, date_text, subject in commits:
                item = QListWidgetItem(
                    f"{date_text}  {sha[:12]}  {subject}"
                )
                item.setData(0x0100, sha)
                commit_list.addItem(item)

            sha_edit = QLineEdit(dialog)
            sha_edit.setPlaceholderText(
                _core_rest_text(getattr(self, "LANG", "de"), "checkout_1816")
            )
            layout.addWidget(sha_edit)

            refresh_button = icon_button('refresh', 
                _core_rest_text(getattr(self, "LANG", "de"), "checkout_1823")
            )
            layout.addWidget(refresh_button)

            
            buttons = QDialogButtonBox(
                QDialogButtonBox.StandardButton.Ok
                | QDialogButtonBox.StandardButton.Cancel,
                parent=dialog,
            )

            buttons.button(
                QDialogButtonBox.StandardButton.Ok
            ).setText(_core_rest_text(getattr(self, "LANG", "de"), "checkout_1838"))

            buttons.button(
                QDialogButtonBox.StandardButton.Cancel
            ).setText(_core_rest_text(getattr(self, "LANG", "de"), "checkout_1842"))

            layout.addWidget(buttons)


            def use_list_selection():
                item = commit_list.currentItem()
                if item is not None:
                    sha_edit.setText(str(item.data(0x0100)))

            commit_list.itemDoubleClicked.connect(
                lambda _item: use_list_selection()
            )
            commit_list.currentItemChanged.connect(
                lambda _current, _previous: use_list_selection()
            )

            
            def refresh_list():
                try:
                    if git_run(["status", "--porcelain"], timeout=60):
                        
                        QMessageBox.warning(
                            dialog,
                            "OSCam-Emu",
                            tr(
                                "working_tree_not_clean",
                                "Arbeitsverzeichnis ist nicht sauber.",
                                "Working tree is not clean."
                            )
                        )

                        return

                    selected_url = str(
                        repo_combo.currentData() or ""
                    ).strip()

                    
                    if not selected_url:
                        raise RuntimeError(
                            tr(
                                "no_repository_url",
                                "Keine Repository-URL ausgewählt.",
                                "No repository URL selected."
                            )
                        )


                    remote_ref = "refs/remotes/revision-picker/emu"

                    
                    git_run(
                        [
                            "fetch",
                            "--force",
                            selected_url,
                            f"+refs/heads/{emu_branch}:{remote_ref}",
                        ],
                        timeout=1200,
                    )


                    fresh = git_run(
                        [
                            "log",
                            remote_ref,
                            "-100",
                            "--date=format:%Y-%m-%d %H:%M",
                            "--format=%H%x09%ad%x09%s",
                        ],
                        timeout=120,
                    )

                    commit_list.clear()
                    sha_edit.clear()
                    local_seen = set()

                    for line in fresh.splitlines():
                        parts = line.split("\t", 2)
                        if len(parts) != 3:
                            continue

                        sha, date_text, subject = parts
                        if not re.fullmatch(r"[0-9a-fA-F]{40}", sha):
                            continue

                        sha = sha.lower()
                        if sha in local_seen:
                            continue
                        local_seen.add(sha)

                        item = QListWidgetItem(
                            f"{date_text}  {sha[:12]}  {subject}"
                        )
                        item.setData(0x0100, sha)
                        commit_list.addItem(item)

                except Exception as exc:
                    QMessageBox.critical(
                        dialog,
                        "Git",
                        str(exc),
                    )

            refresh_button.clicked.connect(refresh_list)
            repo_combo.currentIndexChanged.connect(
                lambda _index: refresh_list()
            )

            buttons.accepted.connect(dialog.accept)
            buttons.rejected.connect(dialog.reject)

            if dialog.exec() != QDialog.DialogCode.Accepted:
                return False

            selected = sha_edit.text().strip().lower()

            selected_emu_url = str(
                repo_combo.currentData() or ""
            ).strip()

                
            if not selected_emu_url:
                QMessageBox.warning(
                    self,
                    "OSCam-Emu",
                    tr(
                        "select_repository_prompt",
                        "Bitte ein Repository auswählen.",
                        "Please select a repository."
                    )
                )
                return False

                

            if not selected:
                QMessageBox.warning(
                    self,
                    "OSCam-Emu",
                    _core_rest_text(getattr(self, "LANG", "de"), "checkout_1983")
                )
                return False

            if not re.fullmatch(r"[0-9a-f]{40}", selected):
                QMessageBox.warning(
                    self,
                    "OSCam-Emu",
                    _core_rest_text(getattr(self, "LANG", "de"), "checkout_1993")
                )
                return False

            # Manuell eingegebene SHA bei Bedarf direkt vom aktiven OSCam-Emu-Remote holen.
            local_selected = git_run(
                ["rev-parse", "--verify", selected + "^{commit}"],
                check=False,
                timeout=60,
            )

            
            if local_selected != selected:
                git_run(
                    ["fetch", selected_emu_url, selected],
                    timeout=1200,
                )


            if local_selected != selected:
                raise RuntimeError(
                    _core_rest_text(getattr(self, "LANG", "de"), "checkout_2016")
                )

            # Exakt diesen Commit auschecken.
            git_run(
                ["checkout", "--detach", selected],
                timeout=1200,
            )

            checked_out = git_run(
                ["rev-parse", "HEAD"],
                check=False,
                timeout=60,
            )

            if checked_out != selected:
                raise RuntimeError(
                    _core_rest_text(getattr(self, "LANG", "de"), "checkout_2035")
                )

            # Commit und das dazugehörige Repository gemeinsam merken.
            # Eine Revision darf später niemals versehentlich mit einer
            # anderen OSCam-Emu-Repo-URL verwendet werden.
            self.selected_emu_commit = selected
            self.selected_emu_commit_repo_url = selected_emu_url
            self.display_emu_commit = selected
            globals()["SELECTED_EMU_COMMIT"] = selected
            globals()["SELECTED_EMU_COMMIT_REPO_URL"] = selected_emu_url
            self.update_revision_button_labels()

            status_text = (
                _core_rest_text(getattr(self, "LANG", "de"), "checkout_2051", short_sha=selected[:12])
            )

            try:
                if hasattr(self, "info_text"):
                    self.info_text.append(f"<b>✅ {status_text}</b>")
                    self.info_text.ensureCursorVisible()
                QApplication.processEvents()
            except Exception:
                pass

            QMessageBox.information(
                self,
                "OSCam-Emu",
                _core_rest_text(getattr(self, "LANG", "de"), "checkout_2067", selected=selected)
            )
            return True

        except Exception as exc:
            print("[OSCAM-EMU CHECKOUT] Fehler:", repr(exc), flush=True)
            try:
                QMessageBox.critical(
                    self,
                    "OSCam-Emu Git",
                    _core_direct_text(self, "checkout_error", error=exc)
                )
            except Exception:
                pass
            return False

    def set_active_button(self, active_key):
        self.active_button_key = active_key

        # Ursprüngliche Button-Styles einmalig sichern
        if not hasattr(self, "_grid_button_original_styles"):
            self._grid_button_original_styles = {
                key: btn.styleSheet()
                for key, btn in self.buttons.items()
                if btn is not None
            }

        for key, btn in self.buttons.items():
            if btn is None:
                continue

            btn.setFixedHeight(45)

            if key == active_key:
                btn.setStyleSheet(
                    f"""
                    QPushButton {{
                        background-color: #00FF00;
                        color: #000000;
                        border-radius: {self.BUTTON_RADIUS}px;
                        min-height: 45px;
                        max-height: 45px;
                        border: 2px solid white;
                        padding: 0px 5px;
                        font-weight: bold;
                    }}
                    """
                )
            else:
                # Ursprüngliche Umrandung und Formatierung wiederherstellen
                original_style = self._grid_button_original_styles.get(key, "")
                btn.setStyleSheet(original_style)


    def _style_patch_automation_button(self, button, background, foreground, hover, pressed):
        action = getattr(button, "_layout_action_tooltip_data", ())[0:1]
        if action not in (("oscam_git_sync",), ("patch_automation",)):
            return False
        from gui_layout import _layout_action_tooltip

        button.setToolTip(_layout_action_tooltip(self, action[0], "", ""))
        button.setStyleSheet(f"""
            QPushButton {{
                color: {foreground};
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                            stop:0 {hover}, stop:1 {background});
                border: 1px solid {foreground}; border-radius: 10px;
                padding: 2px 6px; min-height: 35px; font-weight: 700;
            }}
            QPushButton:hover {{ background: {hover}; border: 2px solid {foreground}; }}
            QPushButton:pressed {{ background: {pressed}; border: 2px inset {foreground}; }}
            QPushButton:disabled {{ background: {pressed}; color: #777777; }}
            QToolTip {{ background: {background}; color: {foreground};
                        border: 1px solid {foreground}; padding: 5px; }}
        """)
        return True

    def repaint_ui_colors(self):
        """
        Wendet das aktuell gewählte Farbschema auf die normalen GUI-Elemente an.

        Individuelle Buttons wie:
        - Grid-Buttons
        - S3
        - S4
        - NCam

        werden nicht überschrieben.

        Zusätzlich wird die Farbauswahl-ComboBox (color_box)
        vollständig an das aktuell gewählte Farbschema angepasst.
        """

        from PyQt6.QtWidgets import (
            QPushButton,
            QCheckBox,
            QComboBox,
            QListView,
        )
        from PyQt6.QtGui import QColor

        global current_diff_colors

        # ============================================================
        # 1. AKTUELLE THEME-FARBEN
        # ============================================================

        text_color = current_diff_colors.get(
            "fg",
            current_diff_colors.get(
                "text",
                "#FFFFFF"
            )
        )

        bg_color = current_diff_colors.get(
            "bg",
            "#2F2F2F"
        )

        hover_color = current_diff_colors.get(
            "hover",
            "#444444"
        )

        active_color = current_diff_colors.get(
            "active",
            "#666666"
        )

        # ============================================================
        # 2. INDIVIDUELLE BUTTONS SCHÜTZEN
        # ============================================================

        protected_buttons = {
            "btn_s3",
            "btn_s4",
            "btn_ncam",
        }

        # ============================================================
        # 3. GRID-BUTTONS SCHÜTZEN
        # ============================================================

        grid_buttons = set()

        if hasattr(self, "buttons") and isinstance(
            self.buttons,
            dict
        ):
            try:
                grid_buttons = {
                    btn
                    for btn in self.buttons.values()
                    if btn is not None
                }

            except Exception:
                grid_buttons = set()

        # ============================================================
        # 4. NORMALE BUTTONS
        # ============================================================

        for btn in self.findChildren(QPushButton):

            try:

                if btn in grid_buttons or btn.objectName() in protected_buttons:
                    continue

                if self._style_patch_automation_button(
                    btn, bg_color, text_color, hover_color, active_color
                ):
                    continue

                # Alle Buttons erhalten dasselbe aktive Farbschema.
                # Der Stats-Button wird weiter unten mit seinem Toggle-Zustand gestylt.
                btn.setGraphicsEffect(None)
                if not btn.toolTip().strip():
                    label = btn.text().replace("&", "").strip() or btn.objectName() or "Button"
                    btn.setToolTip(label)
                btn.setCursor(Qt.CursorShape.PointingHandCursor)

                btn.setStyleSheet(
                    f"""
                    QPushButton {{
                        background-color: {bg_color};
                        color: {text_color};
                        border-radius: 10px;
                        font-weight: 700;
                        padding: 2px 6px;
                        border: 1px solid {text_color};
                        min-height: 35px;
                    }}

                    QPushButton:hover {{
                        background-color: {hover_color};
                        color: {text_color};
                        border: 1px solid {text_color};
                    }}

                    QPushButton:pressed {{
                        background-color: {active_color};
                        color: {text_color};
                        border: 2px solid {text_color};
                    }}

                    QPushButton:disabled {{
                        background-color: {active_color};
                        color: #777777;
                        border: 1px solid #555555;
                    }}
                    """
                )

            except RuntimeError:
                continue

        # ============================================================
        # 5. STATS-TOGGLE: aktiviert = rote Schrift, deaktiviert = Theme
        # ============================================================
        cb = getattr(self, "telemetry_cb", None)
        if cb:
            try:
                if not cb.toolTip().strip():
                    cb.setToolTip(_core_direct_text(self, "statistics_tooltip"))
                cb.setStyleSheet(f"""
                    QPushButton {{ background-color: {bg_color}; color: {text_color};
                                  border-radius: 10px; font-weight: 700; padding: 2px 12px;
                                  border: 1px solid {text_color}; min-height: 35px; }}
                    QPushButton:hover {{ background-color: {hover_color}; color: {text_color};
                                         border: 2px solid {text_color}; }}
                    QPushButton:checked {{ color: #FF0000; background-color: {bg_color};
                                           border: 2px solid #FF0000; }}
                    QPushButton:checked:hover {{ color: #FF0000; background-color: {hover_color};
                                                 border: 2px solid #FF0000; }}
                    QPushButton:pressed {{ background-color: {active_color}; }}
                """)
            except RuntimeError:
                pass

        # ============================================================
        # 6. FARB-AUSWAHLBOX / COMBOBOX
        # ============================================================

        color_box = getattr(
            self,
            "color_box",
            None
        )

        if color_box:

            try:

                # ----------------------------------------------------
                # Haupt-ComboBox
                # ----------------------------------------------------

                color_box.setStyleSheet(
                    f"""
                    QComboBox {{
                        background-color: {bg_color};
                        color: {text_color};
                        border: 1px solid {text_color};
                        border-radius: 8px;
                        padding: 5px 10px;
                        min-height: 35px;
                        font-weight: 700;
                    }}

                    QComboBox:hover {{
                        background-color: {hover_color};
                        color: {text_color};
                        border: 1px solid {text_color};
                    }}

                    QComboBox:focus {{
                        background-color: {bg_color};
                        color: {text_color};
                        border: 1px solid {text_color};
                    }}

                    QComboBox:on {{
                        background-color: {bg_color};
                        color: {text_color};
                    }}

                    QComboBox:disabled {{
                        background-color: {active_color};
                        color: #777777;
                        border: 1px solid #555555;
                    }}

                    QComboBox::drop-down {{
                        background-color: {bg_color};
                        border: none;
                        width: 30px;
                        subcontrol-origin: padding;
                        subcontrol-position: top right;
                    }}

                    QComboBox::drop-down:hover {{
                        background-color: {hover_color};
                    }}

                    QComboBox::down-arrow {{
                        width: 10px;
                        height: 10px;
                    }}

                    QComboBox QAbstractItemView {{
                        background-color: {bg_color};
                        color: {text_color};
                        border: 1px solid {text_color};
                        selection-background-color: {hover_color};
                        selection-color: {text_color};
                        outline: none;
                        padding: 2px;
                    }}

                    QComboBox QAbstractItemView::item {{
                        background-color: {bg_color};
                        color: {text_color};
                        padding: 7px 10px;
                        min-height: 25px;
                    }}

                    QComboBox QAbstractItemView::item:hover {{
                        background-color: {hover_color};
                        color: {text_color};
                    }}

                    QComboBox QAbstractItemView::item:selected {{
                        background-color: {hover_color};
                        color: {text_color};
                    }}

                    QComboBox QAbstractItemView::item:selected:hover {{
                        background-color: {active_color};
                        color: {text_color};
                    }}
                    """
                )

                # ----------------------------------------------------
                # Wichtig:
                #
                # Bei bestimmten Qt-Styles wird das Popup als separates
                # View-Widget behandelt. Deshalb setzen wir zusätzlich
                # den View direkt.
                # ----------------------------------------------------

                try:

                    view = color_box.view()

                    if view:

                        view.setStyleSheet(
                            f"""
                            QListView {{
                                background-color: {bg_color};
                                color: {text_color};
                                border: 1px solid {text_color};
                                outline: none;
                                padding: 2px;
                            }}

                            QListView::item {{
                                background-color: {bg_color};
                                color: {text_color};
                                padding: 7px 10px;
                                min-height: 25px;
                            }}

                            QListView::item:hover {{
                                background-color: {hover_color};
                                color: {text_color};
                            }}

                            QListView::item:selected {{
                                background-color: {hover_color};
                                color: {text_color};
                            }}

                            QListView::item:selected:hover {{
                                background-color: {active_color};
                                color: {text_color};
                            }}
                            """
                        )

                except (
                    RuntimeError,
                    AttributeError
                ):
                    pass

            except RuntimeError:
                pass

        # ============================================================
        # 7. PROGRESS BAR
        # ============================================================

        pb = getattr(
            self,
            "progress_bar",
            None
        )

        if pb:

            try:

                if pb.value() == 0:

                    if hasattr(
                        self,
                        "pbar_idle"
                    ):
                        self.pbar_idle()

                else:

                    if hasattr(
                        self,
                        "_idle_anim"
                    ):
                        self._idle_anim.stop()

            except RuntimeError:
                pass

        # ============================================================
        # 8. LABELS & HEADER
        # ============================================================

        labels = [
            "lang_label",
            "color_label",
            "commit_label",
            "github_header",
            "header_label",
            "status_label",
        ]

        for lbl_name in labels:

            lbl = getattr(
                self,
                lbl_name,
                None
            )

            if not lbl:
                continue

            try:

                is_header = (
                    "header"
                    in lbl_name
                )

                label_bg = (
                    bg_color
                    if is_header
                    else "transparent"
                )

                lbl.setStyleSheet(
                    f"""
                    QLabel {{
                        color: {text_color};
                        font-weight: 700;
                        font-size: 18px;
                        background-color: {label_bg};
                        border: none;
                    }}
                    """
                )

            except RuntimeError:
                pass

        # ============================================================
        # 9. HAUPTFENSTER-HINTERGRUND
        # ============================================================

        try:

            self.setAutoFillBackground(
                True
            )

            palette = self.palette()

            palette.setColor(
                self.backgroundRole(),
                QColor(bg_color)
            )

            self.setPalette(
                palette
            )

        except (
            RuntimeError,
            AttributeError,
            TypeError
        ):
            pass

        # ============================================================
        # 10. PROGRESSBAR IDLE NACH THEME-ÄNDERUNG
        # ============================================================

        try:

            if (
                pb
                and pb.value() == 0
                and hasattr(
                    self,
                    "pbar_idle"
                )
            ):
                self.pbar_idle()

        except RuntimeError:
            pass

        # ============================================================
        # 11. GUI NEU ZEICHNEN
        # ============================================================

        try:

            self.update()
            self.repaint()

        except RuntimeError:
            pass

    def run_action(self, action_func):
        """
        Führt eine Aktion aus, zeigt Fortschritt in der ProgressBar und Meldungen im Info-Widget.
        action_func: Funktion, die (info_widget, progress_callback) als Parameter akzeptiert
        """
        lang = getattr(self, "LANG", LANG)  # aktuelle GUI-Sprache

        try:
            # Progress starten
            self.progress.setValue(0)
            self.progress.setStyleSheet(
                f"QProgressBar::chunk {{background-color:{current_diff_colors['bg']};}}"
            )

            # Aktion ausführen
            action_func(
                info_widget=self.info_text, progress_callback=self.progress.setValue
            )

            # Fortschritt abschließen
            self.progress.setValue(100)

        except Exception as e:
            # Fehler im Info-Widget ausgeben, sprachabhängig
            error_text = (
                TEXTS[lang]
                .get("generic_error", "❌ Fehler: {error}")
                .format(error=str(e))
            )
            self.append_info(self.info_text, error_text, "error")
            self.progress.setValue(0)


