"""Extracted GUI methods for the OSCam Patch Manager.

This module contains a focused mixin. Runtime dependencies and shared helpers
are imported from gui_support to keep behavior consistent across modules.
"""

from button_icons import action_icon, icon_button
from progress_display import visible_action
from gui_support import *  # noqa: F401,F403 - legacy GUI methods use shared names via globals()
from gui_helpers import _PatchCreateWorker
from sound_routing import play_patch
from ui_components import ui_debug, ui_debug_enabled
from webif_style_texts import text as webif_style_text


_LAYOUT_REST_TEXTS = {'de': {'fix_permissions': 'Rechte reparieren',
        'processing': 'Verarbeite...',
        'done': '✅ OK!',
        'patch_running': 'Patch-Erstellung läuft bereits.',
        'patch_failed': 'Patch-Erstellung fehlgeschlagen: {message}',
        'patch_finished': 'Patch-Erstellung beendet.',
        'patch_revision': 'Patch-Revision: {revision}',
        'revision_missing': 'Keine Patch-Version im Header gefunden.',
        'revision_error': 'Patch-Revision konnte nicht gelesen werden: {error}',
        'apply_title': 'Patch anwenden?',
        'apply_warning': 'Der Patch kann Dateien im Zielprojekt verändern.\n'
                         '\n'
                         'Stelle sicher, dass wichtige Änderungen gesichert sind.\n'
                         'Möchtest du fortfahren?',
        'yes': 'Ja',
        'no': 'Nein',
        'clear_title': 'Patch-Ordner leeren?',
        'clear_warning': 'Diese Aktion kann Dateien im Patch-Ordner löschen.\n'
                         '\n'
                         'Bitte prüfe, ob du benötigte Dateien gesichert hast.\n'
                         'Möchtest du wirklich fortfahren?',
        'clear_folder': 'Patch-Ordner leeren',
        'install_s3_direct': '🚀 Install S3',
        'install_s4_direct': '🚀 Install S4',
        'install_ncam_direct': '🚀 Install NCam-speedy',
        'installation_tools_direct': 'INSTALLATION & TOOLS',
        'check_clicked_direct': '🚨 PATCH CHECK BUTTON WURDE GEDRÜCKT!',
        'check_unavailable_direct': '❌ self.check_patch ist nicht aufrufbar!',
        'check_start_error_direct': '❌ Fehler beim Starten des Patch-Checks:\n{error}',
        'apply_cancel_direct': 'Patch-Anwendung vom Benutzer abgebrochen.',
        'apply_error_direct': 'Patch konnte nicht angewendet werden: {error}',
        'apply_error_title_direct': 'Patch-Fehler',
        'apply_error_dialog_direct': 'Der Patch konnte nicht angewendet werden.\n\n{error}',
        'clean_cancel_direct': 'Bereinigung des Patch-Ordners abgebrochen.',
        'clean_error_direct': 'Patch-Ordner konnte nicht bereinigt werden: {error}',
        'clean_error_title_direct': 'Bereinigungsfehler',
        'clean_error_dialog_direct': 'Der Patch-Ordner konnte nicht bereinigt werden.\n\n{error}'},
 'en': {'fix_permissions': 'Fix Permissions',
        'processing': 'Processing...',
        'done': '✅ Done!',
        'patch_running': 'Patch creation is already running.',
        'patch_failed': 'Patch creation failed: {message}',
        'patch_finished': 'Patch creation finished.',
        'patch_revision': 'Patch revision: {revision}',
        'revision_missing': 'No patch version found in the header.',
        'revision_error': 'Could not read patch revision: {error}',
        'apply_title': 'Apply patch?',
        'apply_warning': 'The patch may modify files in the target project.\n'
                         '\n'
                         'Make sure important changes are backed up.\n'
                         'Do you want to continue?',
        'yes': 'Yes',
        'no': 'No',
        'clear_title': 'Clear patch folder?',
        'clear_warning': 'This action may delete files in the patch folder.\n'
                         '\n'
                         'Make sure you have backed up any files you need.\n'
                         'Do you really want to continue?',
        'clear_folder': 'Clear Patch Folder',
        'install_s3_direct': '🚀 Install S3',
        'install_s4_direct': '🚀 Install S4',
        'install_ncam_direct': '🚀 Install NCam-speedy',
        'installation_tools_direct': 'INSTALLATION & TOOLS',
        'check_clicked_direct': '🚨 PATCH CHECK BUTTON WAS PRESSED!',
        'check_unavailable_direct': '❌ self.check_patch is not callable!',
        'check_start_error_direct': '❌ Error starting the patch check:\n{error}',
        'apply_cancel_direct': 'Patch application cancelled by the user.',
        'apply_error_direct': 'Patch could not be applied: {error}',
        'apply_error_title_direct': 'Patch error',
        'apply_error_dialog_direct': 'The patch could not be applied.\n\n{error}',
        'clean_cancel_direct': 'Patch folder cleanup cancelled.',
        'clean_error_direct': 'Patch folder could not be cleaned: {error}',
        'clean_error_title_direct': 'Cleanup error',
        'clean_error_dialog_direct': 'The patch folder could not be cleaned.\n\n{error}'},
 'it': {'fix_permissions': 'Correggi permessi',
        'processing': 'Elaborazione...',
        'done': '✅ Completato!',
        'patch_running': 'La creazione della patch è già in corso.',
        'patch_failed': 'Creazione della patch non riuscita: {message}',
        'patch_finished': 'Creazione della patch terminata.',
        'patch_revision': 'Revisione della patch: {revision}',
        'revision_missing': "Nessuna versione della patch trovata nell'intestazione.",
        'revision_error': 'Impossibile leggere la revisione della patch: {error}',
        'apply_title': 'Applicare la patch?',
        'apply_warning': 'La patch può modificare i file del progetto di destinazione.\n'
                         '\n'
                         'Assicurati di aver salvato una copia delle modifiche importanti.\n'
                         'Vuoi continuare?',
        'yes': 'Sì',
        'no': 'No',
        'clear_title': 'Svuotare la cartella delle patch?',
        'clear_warning': 'Questa azione può eliminare file dalla cartella delle patch.\n'
                         '\n'
                         'Verifica di aver creato una copia di sicurezza dei file necessari.\n'
                         'Vuoi davvero continuare?',
        'clear_folder': 'Svuota cartella delle patch',
        'install_s3_direct': '🚀 Installa S3',
        'install_s4_direct': '🚀 Installa S4',
        'install_ncam_direct': '🚀 Installa NCam-speedy',
        'installation_tools_direct': 'INSTALLAZIONE E STRUMENTI',
        'check_clicked_direct': '🚨 PULSANTE DI VERIFICA PATCH PREMUTO!',
        'check_unavailable_direct': '❌ self.check_patch non è richiamabile!',
        'check_start_error_direct': "❌ Errore durante l'avvio della verifica della patch:\n{error}",
        'apply_cancel_direct': "Applicazione della patch annullata dall'utente.",
        'apply_error_direct': 'Impossibile applicare la patch: {error}',
        'apply_error_title_direct': 'Errore della patch',
        'apply_error_dialog_direct': 'Impossibile applicare la patch.\n\n{error}',
        'clean_cancel_direct': 'Pulizia della cartella delle patch annullata.',
        'clean_error_direct': 'Impossibile pulire la cartella delle patch: {error}',
        'clean_error_title_direct': 'Errore di pulizia',
        'clean_error_dialog_direct': 'Impossibile pulire la cartella delle patch.\n\n{error}'},
 'gr': {'fix_permissions': 'Διόρθωση δικαιωμάτων',
        'processing': 'Επεξεργασία...',
        'done': '✅ Ολοκληρώθηκε!',
        'patch_running': 'Η δημιουργία του patch βρίσκεται ήδη σε εξέλιξη.',
        'patch_failed': 'Η δημιουργία του patch απέτυχε: {message}',
        'patch_finished': 'Η δημιουργία του patch ολοκληρώθηκε.',
        'patch_revision': 'Αναθεώρηση patch: {revision}',
        'revision_missing': 'Δεν βρέθηκε έκδοση του patch στην κεφαλίδα.',
        'revision_error': 'Δεν ήταν δυνατή η ανάγνωση της αναθεώρησης του patch: {error}',
        'apply_title': 'Εφαρμογή του patch;',
        'apply_warning': 'Το patch μπορεί να τροποποιήσει αρχεία στο έργο προορισμού.\n'
                         '\n'
                         'Βεβαιωθείτε ότι έχετε δημιουργήσει αντίγραφα ασφαλείας των σημαντικών αλλαγών.\n'
                         'Θέλετε να συνεχίσετε;',
        'yes': 'Ναι',
        'no': 'Όχι',
        'clear_title': 'Εκκαθάριση του φακέλου patch;',
        'clear_warning': 'Αυτή η ενέργεια μπορεί να διαγράψει αρχεία από τον φάκελο patch.\n'
                         '\n'
                         'Βεβαιωθείτε ότι έχετε αντίγραφα ασφαλείας των απαραίτητων αρχείων.\n'
                         'Θέλετε πραγματικά να συνεχίσετε;',
        'clear_folder': 'Εκκαθάριση φακέλου patch',
        'install_s3_direct': '🚀 Εγκατάσταση S3',
        'install_s4_direct': '🚀 Εγκατάσταση S4',
        'install_ncam_direct': '🚀 Εγκατάσταση NCam-speedy',
        'installation_tools_direct': 'ΕΓΚΑΤΑΣΤΑΣΗ ΚΑΙ ΕΡΓΑΛΕΙΑ',
        'check_clicked_direct': '🚨 ΠΑΤΗΘΗΚΕ ΤΟ ΚΟΥΜΠΙ ΕΛΕΓΧΟΥ PATCH!',
        'check_unavailable_direct': '❌ Η self.check_patch δεν είναι διαθέσιμη για κλήση!',
        'check_start_error_direct': '❌ Σφάλμα κατά την έναρξη του ελέγχου patch:\n{error}',
        'apply_cancel_direct': 'Η εφαρμογή του patch ακυρώθηκε από τον χρήστη.',
        'apply_error_direct': 'Δεν ήταν δυνατή η εφαρμογή του patch: {error}',
        'apply_error_title_direct': 'Σφάλμα patch',
        'apply_error_dialog_direct': 'Δεν ήταν δυνατή η εφαρμογή του patch.\n\n{error}',
        'clean_cancel_direct': 'Ο καθαρισμός του φακέλου patch ακυρώθηκε.',
        'clean_error_direct': 'Δεν ήταν δυνατός ο καθαρισμός του φακέλου patch: {error}',
        'clean_error_title_direct': 'Σφάλμα καθαρισμού',
        'clean_error_dialog_direct': 'Δεν ήταν δυνατός ο καθαρισμός του φακέλου patch.\n\n{error}'},
 'pl': {'fix_permissions': 'Napraw uprawnienia',
        'processing': 'Przetwarzanie...',
        'done': '✅ Gotowe!',
        'patch_running': 'Tworzenie patcha już trwa.',
        'patch_failed': 'Tworzenie patcha nie powiodło się: {message}',
        'patch_finished': 'Zakończono tworzenie patcha.',
        'patch_revision': 'Rewizja patcha: {revision}',
        'revision_missing': 'Nie znaleziono wersji patcha w nagłówku.',
        'revision_error': 'Nie można odczytać rewizji patcha: {error}',
        'apply_title': 'Zastosować patch?',
        'apply_warning': 'Patch może zmienić pliki w projekcie docelowym.\n'
                         '\n'
                         'Upewnij się, że wykonano kopię zapasową ważnych zmian.\n'
                         'Czy chcesz kontynuować?',
        'yes': 'Tak',
        'no': 'Nie',
        'clear_title': 'Opróżnić folder patchy?',
        'clear_warning': 'Ta operacja może usunąć pliki z folderu patchy.\n'
                         '\n'
                         'Upewnij się, że wykonano kopię zapasową potrzebnych plików.\n'
                         'Czy na pewno chcesz kontynuować?',
        'clear_folder': 'Opróżnij folder patchy',
        'install_s3_direct': '🚀 Zainstaluj S3',
        'install_s4_direct': '🚀 Zainstaluj S4',
        'install_ncam_direct': '🚀 Zainstaluj NCam-speedy',
        'installation_tools_direct': 'INSTALACJA I NARZĘDZIA',
        'check_clicked_direct': '🚨 NACIŚNIĘTO PRZYCISK SPRAWDZANIA PATCHA!',
        'check_unavailable_direct': '❌ Nie można wywołać self.check_patch!',
        'check_start_error_direct': '❌ Błąd podczas uruchamiania sprawdzania patcha:\n{error}',
        'apply_cancel_direct': 'Nakładanie patcha anulowane przez użytkownika.',
        'apply_error_direct': 'Nie udało się nałożyć patcha: {error}',
        'apply_error_title_direct': 'Błąd patcha',
        'apply_error_dialog_direct': 'Nie udało się nałożyć patcha.\n\n{error}',
        'clean_cancel_direct': 'Anulowano czyszczenie folderu patchy.',
        'clean_error_direct': 'Nie udało się wyczyścić folderu patchy: {error}',
        'clean_error_title_direct': 'Błąd czyszczenia',
        'clean_error_dialog_direct': 'Nie udało się wyczyścić folderu patchy.\n\n{error}'},
 'tr': {'fix_permissions': 'İzinleri düzelt',
        'processing': 'İşleniyor...',
        'done': '✅ Tamamlandı!',
        'patch_running': 'Yama oluşturma işlemi zaten devam ediyor.',
        'patch_failed': 'Yama oluşturulamadı: {message}',
        'patch_finished': 'Yama oluşturma işlemi tamamlandı.',
        'patch_revision': 'Yama revizyonu: {revision}',
        'revision_missing': 'Başlıkta yama sürümü bulunamadı.',
        'revision_error': 'Yama revizyonu okunamadı: {error}',
        'apply_title': 'Yama uygulansın mı?',
        'apply_warning': 'Yama, hedef projedeki dosyaları değiştirebilir.\n'
                         '\n'
                         'Önemli değişikliklerin yedeklendiğinden emin olun.\n'
                         'Devam etmek istiyor musunuz?',
        'yes': 'Evet',
        'no': 'Hayır',
        'clear_title': 'Yama klasörü temizlensin mi?',
        'clear_warning': 'Bu işlem yama klasöründeki dosyaları silebilir.\n'
                         '\n'
                         'Gerekli dosyaları yedeklediğinizden emin olun.\n'
                         'Gerçekten devam etmek istiyor musunuz?',
        'clear_folder': 'Yama klasörünü temizle',
        'install_s3_direct': '🚀 S3 kur',
        'install_s4_direct': '🚀 S4 kur',
        'install_ncam_direct': '🚀 NCam-speedy kur',
        'installation_tools_direct': 'KURULUM VE ARAÇLAR',
        'check_clicked_direct': '🚨 YAMA KONTROL DÜĞMESİNE BASILDI!',
        'check_unavailable_direct': '❌ self.check_patch çağrılabilir değil!',
        'check_start_error_direct': '❌ Yama kontrolü başlatılırken hata oluştu:\n{error}',
        'apply_cancel_direct': 'Yama uygulaması kullanıcı tarafından iptal edildi.',
        'apply_error_direct': 'Yama uygulanamadı: {error}',
        'apply_error_title_direct': 'Yama hatası',
        'apply_error_dialog_direct': 'Yama uygulanamadı.\n\n{error}',
        'clean_cancel_direct': 'Yama klasörünü temizleme işlemi iptal edildi.',
        'clean_error_direct': 'Yama klasörü temizlenemedi: {error}',
        'clean_error_title_direct': 'Temizleme hatası',
        'clean_error_dialog_direct': 'Yama klasörü temizlenemedi.\n\n{error}'}}


def _layout_rest_text(owner, text_key, **kwargs):
    language = str(getattr(owner, "LANG", "de") or "de").strip().lower()[:2]
    language = "gr" if language == "el" else language
    texts = _LAYOUT_REST_TEXTS.get(language, _LAYOUT_REST_TEXTS["en"])
    return texts[text_key].format(**kwargs)


_LAYOUT_ACTION_TOOLTIPS = {'git_status': {'de': '🔍 <b>Git Status:</b> Zeigt die neuesten Commits vom Server an.',
                'en': '🔍 <b>Git Status:</b> Shows the latest commits from the server.',
                'it': '🔍 <b>Stato Git:</b> Mostra gli ultimi commit dal server.',
                'gr': '🔍 <b>Κατάσταση Git:</b> Εμφανίζει τα τελευταία commit από τον διακομιστή.',
                'pl': '🔍 <b>Stan Git:</b> Wyświetla najnowsze commity z serwera.',
                'tr': '🔍 <b>Git durumu:</b> Sunucudaki en son commitleri gösterir.'},
 'plugin_update': {'de': '🔄 <b>Update:</b> Sucht nach neuen Versionen für Plugins und Tools.',
                   'en': '🔄 <b>Update:</b> Checks for new versions of plugins and tools.',
                   'it': '🔄 <b>Aggiornamento:</b> Cerca nuove versioni dei plugin e degli strumenti.',
                   'gr': '🔄 <b>Ενημέρωση:</b> Αναζητά νέες εκδόσεις προσθέτων και εργαλείων.',
                   'pl': '🔄 <b>Aktualizacja:</b> Sprawdza nowe wersje wtyczek i narzędzi.',
                   'tr': '🔄 <b>Güncelleme:</b> Eklentilerin ve araçların yeni sürümlerini arar.'},
 'restart_tool': {'de': '♻️ <b>Neustart:</b> Startet den Patch Manager komplett neu.',
                  'en': '♻️ <b>Restart:</b> Restarts the patch manager completely.',
                  'it': '♻️ <b>Riavvio:</b> Riavvia completamente il Patch Manager.',
                  'gr': '♻️ <b>Επανεκκίνηση:</b> Επανεκκινεί πλήρως το Patch Manager.',
                  'pl': '♻️ <b>Restart:</b> Uruchamia ponownie cały Patch Manager.',
                  'tr': '♻️ <b>Yeniden başlat:</b> Patch Manager uygulamasını tamamen yeniden başlatır.'},
 'restart_tool_admin': {'de': '🔐 <b>Admin-Neustart:</b> Startet das Tool mit Administratorrechten.',
                        'en': '🔐 <b>Admin restart:</b> Restarts the tool with elevated privileges.',
                        'it': '🔐 <b>Riavvio come amministratore:</b> Avvia lo strumento con privilegi elevati.',
                        'gr': '🔐 <b>Επανεκκίνηση διαχειριστή:</b> Εκκινεί το εργαλείο με αυξημένα δικαιώματα.',
                        'pl': '🔐 <b>Restart administratora:</b> Uruchamia narzędzie z podwyższonymi '
                              'uprawnieniami.',
                        'tr': '🔐 <b>Yönetici olarak yeniden başlat:</b> Aracı yükseltilmiş yetkilerle başlatır.'},
 'edit_patch_header': {'de': '📝 <b>Header:</b> Bearbeite die Beschreibungs-Daten des Patches.',
                       'en': '📝 <b>Header:</b> Edit the patch description metadata.',
                       'it': '📝 <b>Intestazione:</b> Modifica i dati descrittivi della patch.',
                       'gr': '📝 <b>Κεφαλίδα:</b> Επεξεργάζεται τα περιγραφικά στοιχεία του patch.',
                       'pl': '📝 <b>Nagłówek:</b> Edytuje dane opisowe patcha.',
                       'tr': '📝 <b>Başlık:</b> Patch açıklama bilgilerini düzenler.'},
 'github_emu_config': {'de': '⚙️ <b>Config:</b> GitHub Token und Emu-Einstellungen konfigurieren.',
                       'en': '⚙️ <b>Config:</b> Configure GitHub tokens and Emu settings.',
                       'it': '⚙️ <b>Configurazione:</b> Configura i token GitHub e le impostazioni Emu.',
                       'gr': '⚙️ <b>Ρυθμίσεις:</b> Ρυθμίζει τα token GitHub και τις επιλογές Emu.',
                       'pl': '⚙️ <b>Konfiguracja:</b> Konfiguruje tokeny GitHub i ustawienia Emu.',
                       'tr': '⚙️ <b>Yapılandırma:</b> GitHub tokenlerini ve Emu ayarlarını yapılandırır.'},
 'github_upload_patch': {'de': '⬆️ <b>Upload:</b> Lädt die aktuelle Patch-Datei in dein GitHub Repo.',
                         'en': '⬆️ <b>Upload:</b> Uploads the current patch file to your GitHub repo.',
                         'it': '⬆️ <b>Caricamento:</b> Carica il file patch corrente nel tuo repository GitHub.',
                         'gr': '⬆️ <b>Μεταφόρτωση:</b> Μεταφορτώνει το τρέχον αρχείο patch στο αποθετήριο GitHub '
                               'σας.',
                         'pl': '⬆️ <b>Przesyłanie:</b> Przesyła bieżący plik patcha do Twojego repozytorium '
                               'GitHub.',
                         'tr': '⬆️ <b>Yükleme:</b> Mevcut patch dosyasını GitHub deponuza yükler.'},
 'oscam_emu_git_patch': {'de': '🛠️ <b>Patch Emu:</b> Wendet Änderungen auf das Emu-Git Repository an.',
                         'en': '🛠️ <b>Patch Emu:</b> Applies changes to the Emu-Git repository.',
                         'it': '🛠️ <b>Patch Emu:</b> Applica le modifiche al repository Git Emu.',
                         'gr': '🛠️ <b>Patch Emu:</b> Εφαρμόζει αλλαγές στο αποθετήριο Git Emu.',
                         'pl': '🛠️ <b>Patch Emu:</b> Stosuje zmiany w repozytorium Git Emu.',
                         'tr': '🛠️ <b>Emu patch:</b> Değişiklikleri Emu Git deposuna uygular.'},
 'oscam_emu_git_clear': {'de': '🧹 <b>Clear:</b> Bereinigt das lokale Emu-Verzeichnis (Reset).',
                         'en': '🧹 <b>Clear:</b> Cleans the local Emu directory (reset).',
                         'it': '🧹 <b>Pulizia:</b> Pulisce la directory Emu locale (ripristino).',
                         'gr': '🧹 <b>Καθαρισμός:</b> Καθαρίζει τον τοπικό κατάλογο Emu (επαναφορά).',
                         'pl': '🧹 <b>Czyszczenie:</b> Czyści lokalny katalog Emu (reset).',
                         'tr': '🧹 <b>Temizle:</b> Yerel Emu dizinini temizler (sıfırlama).'},
 's3_menu': {'de': '🚀 <b>S3 Menü:</b> Öffnet das Standard s3_simplebuild Terminal.',
             'en': '🚀 <b>S3 Menu:</b> Opens the standard s3_simplebuild terminal.',
             'it': '🚀 <b>Menu S3:</b> Apre il terminale s3_simplebuild standard.',
             'gr': '🚀 <b>Μενού S3:</b> Ανοίγει το προεπιλεγμένο τερματικό s3_simplebuild.',
             'pl': '🚀 <b>Menu S3:</b> Otwiera standardowy terminal s3_simplebuild.',
             'tr': '🚀 <b>S3 menüsü:</b> Standart s3_simplebuild terminalini açar.'},
 's4_menu': {'de': '🚀 <b>S4 Menü:</b> Öffnet das S4 Simplebuild Terminal.',
             'en': '🚀 <b>S4 Menu:</b> Opens the S4 Simplebuild terminal.',
             'it': '🚀 <b>Menu S4:</b> Apre il terminale S4 Simplebuild.',
             'gr': '🚀 <b>Μενού S4:</b> Ανοίγει το τερματικό S4 Simplebuild.',
             'pl': '🚀 <b>Menu S4:</b> Otwiera terminal S4 Simplebuild.',
             'tr': '🚀 <b>S4 menüsü:</b> S4 Simplebuild terminalini açar.'},
 'ncam_menu': {'de': '🏴\u200d☠️ <b>NCam:</b> Startet das spezialisierte NCam Bonecrew Menü.',
               'en': '🏴\u200d☠️ <b>NCam:</b> Launches the specialized NCam Bonecrew menu.',
               'it': '🏴\u200d☠️ <b>NCam:</b> Avvia il menu specializzato NCam Bonecrew.',
               'gr': '🏴\u200d☠️ <b>NCam:</b> Εκκινεί το εξειδικευμένο μενού NCam Bonecrew.',
               'pl': '🏴\u200d☠️ <b>NCam:</b> Uruchamia specjalistyczne menu NCam Bonecrew.',
               'tr': '🏴\u200d☠️ <b>NCam:</b> Özel NCam Bonecrew menüsünü başlatır.'},
 'fix_perms': {'de': '🔓 <b>Rechte:</b> Fixiert Schreibrechte für alle Ordner/Dateien.',
               'en': '🔓 <b>Rights:</b> Fixes write permissions for all folders/files.',
               'it': '🔓 <b>Permessi:</b> Corregge i permessi di scrittura di tutte le cartelle e dei file.',
               'gr': '🔓 <b>Δικαιώματα:</b> Διορθώνει τα δικαιώματα εγγραφής όλων των φακέλων και αρχείων.',
               'pl': '🔓 <b>Uprawnienia:</b> Naprawia uprawnienia zapisu wszystkich folderów i plików.',
               'tr': '🔓 <b>İzinler:</b> Tüm klasör ve dosyaların yazma izinlerini düzeltir.'},
 'streamboard_checkout': {'de': '📌 <b>Streamboard Revision:</b> Beliebigen Streamboard-Commit als Patch-Basis '
                                'auswählen.',
                          'en': '📌 <b>Streamboard Revision:</b> Select any Streamboard commit as the patch base.',
                          'it': '📌 <b>Revisione Streamboard:</b> Seleziona un commit Streamboard come base della '
                                'patch.',
                          'gr': '📌 <b>Αναθεώρηση Streamboard:</b> Επιλέγει οποιοδήποτε commit Streamboard ως βάση '
                                'του patch.',
                          'pl': '📌 <b>Rewizja Streamboard:</b> Wybiera dowolny commit Streamboard jako podstawę '
                                'patcha.',
                          'tr': '📌 <b>Streamboard revizyonu:</b> Herhangi bir Streamboard commitini patch temeli '
                                'olarak seçer.'},
 'oscam_emu_revision': {'de': '📌 <b>OSCam-Emu Revision:</b> Beliebigen OSCam-Emu-Commit als Patch-Basis '
                              'auswählen.',
                        'en': '📌 <b>OSCam-Emu Revision:</b> Select any OSCam-Emu commit as the patch base.',
                        'it': '📌 <b>Revisione OSCam-Emu:</b> Seleziona un commit OSCam-Emu come base della patch.',
                        'gr': '📌 <b>Αναθεώρηση OSCam-Emu:</b> Επιλέγει οποιοδήποτε commit OSCam-Emu ως βάση του '
                              'patch.',
                        'pl': '📌 <b>Rewizja OSCam-Emu:</b> Wybiera dowolny commit OSCam-Emu jako podstawę patcha.',
                        'tr': '📌 <b>OSCam-Emu revizyonu:</b> Herhangi bir OSCam-Emu commitini patch temeli olarak '
                              'seçer.'},
 'patch_create': {'de': 'Prüft den Git-Patch von der gewählten Revision bis zum lokalen HEAD in streamboard-git. Änderungen vorher committen.',
                  'en': 'Verify a Git patch from the selected revision to local HEAD in streamboard-git. Commit changes first.',
                  'it': 'Verifica la patch dalla revisione scelta a HEAD in streamboard-git. Prima esegui il commit.',
                  'gr': 'Έλεγχος patch από την επιλεγμένη αναθεώρηση έως το HEAD στο streamboard-git. Κάντε πρώτα commit.',
                  'pl': 'Sprawdź łatkę od wybranej rewizji do HEAD w streamboard-git. Najpierw zatwierdź zmiany.',
                  'tr': 'Seçilen revizyondan streamboard-git içindeki HEAD’e kadar yamayı doğrular. Önce değişiklikleri kaydedin.'},
 'patch_check': {'de': 'Prüft, ob der Patch sauber auf den Quellcode anwendbar ist',
                 'en': 'Checks if the patch can be applied cleanly',
                 'it': 'Verifica se la patch può essere applicata correttamente al codice sorgente',
                 'gr': 'Ελέγχει αν το patch μπορεί να εφαρμοστεί σωστά στον πηγαίο κώδικα',
                 'pl': 'Sprawdza, czy patch można poprawnie zastosować do kodu źródłowego',
                 'tr': 'Patchin kaynak koda sorunsuz uygulanıp uygulanamayacağını denetler'},
 'patch_apply': {'de': 'Wendet den Patch permanent auf die OSCam-Sourcen an',
                 'en': 'Applies the patch permanently to OSCam sources',
                 'it': 'Applica definitivamente la patch ai sorgenti OSCam',
                 'gr': 'Εφαρμόζει μόνιμα το patch στον πηγαίο κώδικα OSCam',
                 'pl': 'Stosuje patch na stałe do kodu źródłowego OSCam',
                 'tr': 'Patchi OSCam kaynak koduna kalıcı olarak uygular'},
 'patch_zip': {'de': 'Packt nur oscam-emu-802.patch / oscam-emu-803.patch in oscam-emu.zip und ersetzt eine vorhandene ZIP',
               'en': 'Packs only oscam-emu-802.patch / oscam-emu-803.patch into oscam-emu.zip, replacing the existing ZIP',
               'it': 'Comprimi solo oscam-emu-802.patch / oscam-emu-803.patch in oscam-emu.zip e sostituisci lo ZIP esistente',
               'gr': 'Συμπιέζει μόνο το oscam-emu-802.patch / oscam-emu-803.patch στο oscam-emu.zip και αντικαθιστά το υπάρχον ZIP',
               'pl': 'Pakuje tylko oscam-emu-802.patch / oscam-emu-803.patch do oscam-emu.zip i zastępuje istniejące ZIP',
               'tr': 'Yalnızca oscam-emu-802.patch / oscam-emu-803.patch dosyasını oscam-emu.zip içine ekler ve mevcut ZIP dosyasını değiştirir'},
 'clean_folder': {'de': 'Löscht temporäre Dateien im Patch-Verzeichnis',
                  'en': 'Deletes temporary files in patch directory',
                  'it': 'Elimina i file temporanei nella directory delle patch',
                  'gr': 'Διαγράφει προσωρινά αρχεία από τον κατάλογο patch',
                  'pl': 'Usuwa pliki tymczasowe z katalogu patchy',
                  'tr': 'Patch dizinindeki geçici dosyaları siler'},
 'change_old_dir': {'de': 'Wählt ein anderes Verzeichnis für alte Patches aus',
                    'en': 'Selects a different directory for old patches',
                    'it': "Seleziona un'altra directory per le vecchie patch",
                    'gr': 'Επιλέγει διαφορετικό κατάλογο για τα παλαιά patch',
                    'pl': 'Wybiera inny katalog dla starych patchy',
                    'tr': 'Eski patchler için farklı bir dizin seçer'},
 'exit': {'de': 'Beendet das Programm sicher',
          'en': 'Exit the program safely',
          'it': 'Chiude il programma in modo sicuro',
          'gr': 'Τερματίζει το πρόγραμμα με ασφάλεια',
          'pl': 'Bezpiecznie zamyka program',
          'tr': 'Programı güvenli şekilde kapatır'}}


def _layout_action_tooltip(owner, key, de_text, en_text):
    if key == "patch_renew":
        from patch_choices_text import choice_text
        return choice_text(getattr(owner, "LANG", "de"), "tooltip")
    if key in ("oscam_emu_git_clear", "clean_folder"):
        from patch_automation_text import message
        return message(owner.LANG, "cleanup_scope")
    if key == "seasonal":
        texts = TEXTS[owner.LANG]
        return texts["seasonal_tip"].format(mode=texts["seasonal_" + owner.seasonal.mode])
    if key == "webif_styles":
        return webif_style_text(getattr(owner, "LANG", "en"), "tooltip")
    if key == "patch_automation":
        from patch_automation_text import automation_text

        return automation_text(getattr(owner, "LANG", "en"))[1]
    if key == "oscam_git_sync":
        from oscam_git_sync import TEXT

        language = getattr(owner, "LANG", "en")
        return TEXT.get("el" if language == "gr" else language, TEXT["en"])[1]
    if key == "patch_zip":
        from patch_names import CHOICE
        return CHOICE.get(owner.LANG, CHOICE["en"]) + " · oscam-emu-802.patch / oscam-emu-803.patch → oscam-emu.zip"
    if key == "backup_old":
        return owner.get_t("backup_old_tooltip")
    if key == "source_upload":
        return owner.get_t(key)
    if key == "github_upload_emu":
        from source_review_dialog import selection_tooltip
        return selection_tooltip(owner.LANG)

    language = str(
        getattr(owner, "LANG", "de") or "de"
    ).strip().lower()[:2]

    if language == "el":
        language = "gr"

    if language == "de":
        return de_text

    if language == "en":
        return en_text

    return _LAYOUT_ACTION_TOOLTIPS.get(
        key, {}
    ).get(language, en_text)


class PatchManagerLayoutMixin:
    """Patch Manager Layout"""

    def create_buttons(self):
        self.btn_s3 = icon_button('download', _layout_rest_text(self, "install_s3_direct"))
        self.btn_s4 = icon_button('download', _layout_rest_text(self, "install_s4_direct"))
        self.btn_ncam = icon_button('download', _layout_rest_text(self, "install_ncam_direct"))

    def _responsive_button_height(self):
        """Berechnet eine einheitliche Buttonhöhe (30–50 px) anhand der Bildschirmhöhe."""
        from PyQt6.QtWidgets import QApplication

        app = QApplication.instance()
        screen = self.screen() if hasattr(self, "screen") else None
        if screen is None and app is not None:
            screen = app.primaryScreen()
        screen_height = screen.availableGeometry().height() if screen else 900
        # 720 px -> 30 px, 1080 px -> 40 px, 1440 px -> 50 px.
        return max(30, min(50, int(round(30 + (screen_height - 720) * 20 / 720))))


    def _fit_button_caption(self, btn, limit=None, measure_only=False):
        """Passt die Schrift an, ohne Beschriftung oder Funktion zu ändern."""
        import re
        from PyQt6.QtGui import QFont, QFontMetrics
        from PyQt6.QtWidgets import QStyle, QStyleOptionButton, QPushButton

        text = btn.text()
        if not text or btn.width() <= 1:
            return

        # Eigene Schriftregel entfernen, fremde Styles unverändert lassen.
        current_style = btn.styleSheet()
        base_style = re.sub(
            r"\n/\* OSCAM_CAPTION_BEGIN \*/.*?/\* OSCAM_CAPTION_END \*/",
            "",
            current_style,
            flags=re.S,
        )

        # Die Ausgangsgröße wird bei jedem Durchlauf neu berechnet.
        # Dadurch kann die Schrift nach einem Sprachwechsel wieder wachsen.
        window_width = max(480, self.width())
        max_size = max(10, min(14, int(window_width / 140)))

        parent = btn.parentWidget()
        while parent is not None:
            if parent is getattr(self, "header_widget", None):
                max_size = max(7, min(10, int(window_width / 150)))
                break
            parent = parent.parentWidget()

        if limit is not None:
            max_size = min(max_size, max(7, int(limit)))

        available = btn.contentsRect().width() - 16

        if isinstance(btn, QPushButton):
            option = QStyleOptionButton()
            btn.initStyleOption(option)
            text = option.text
            content = btn.style().subElementRect(
                QStyle.SubElement.SE_PushButtonContents,
                option,
                btn,
            )
            if content.width() > 0:
                available = min(available, content.width() - 8)

        if not btn.icon().isNull():
            available -= btn.iconSize().width() + 6

        available = max(1, available)

        font = QFont(btn.font())
        font.setBold(True)

        chosen = 9
        fits = False

        for size in range(max_size, 8, -1):
            font.setPointSize(size)
            if max(QFontMetrics(font, btn).horizontalAdvance(line) for line in text.splitlines()) <= available:
                chosen = size
                fits = True
                break

        if measure_only:
            return chosen, available, fits

        font.setPointSize(chosen)

        # Lokale CSS-Regel verhindert, dass globale Theme-Regeln
        # die berechnete Schriftgröße wieder überschreiben.
        selector = "QPushButton" if isinstance(btn, QPushButton) else "QToolButton"

        rule = (
            "\n/* OSCAM_CAPTION_BEGIN */\n"
            + selector
            + " { font-size: "
            + str(chosen)
            + "pt; }\n"
            + "/* OSCAM_CAPTION_END */"
        )

        new_style = base_style + rule

        if btn.styleSheet() != new_style:
            btn.setStyleSheet(new_style)

        if btn.font().pointSize() != chosen:
            btn.setFont(font)

        # Vorhandene fachliche Tooltips nicht überschreiben.
        old_generated = getattr(btn, "_caption_generated_tooltip", None)
        tooltip = btn.toolTip()

        if not tooltip or tooltip == old_generated:
            if tooltip != text:
                btn.setToolTip(text)
            btn._caption_generated_tooltip = text

        return chosen, available, fits

    def _fit_button_caption_rows(self, buttons):
        """Gemeinsame Schriftgroesse pro sichtbarer Buttonreihe."""
        groups = {}
        seen = set()

        for btn in buttons:
            try:
                if id(btn) in seen:
                    continue

                seen.add(id(btn))

                if not btn.text() or btn.width() <= 1:
                    continue

                if btn.window() is not self.window():
                    continue

                if not btn.isVisibleTo(self):
                    continue

                result = self._fit_button_caption(
                    btn, measure_only=True
                )

                if result is None:
                    continue

                size, available, fits = result

                parent = btn.parentWidget()
                row = btn.geometry().center().y()

                parent_groups = groups.setdefault(
                    id(parent), []
                )

                for group in parent_groups:
                    if abs(group["row"] - row) <= 4:
                        break
                else:
                    group = {
                        "row": row,
                        "items": [],
                    }
                    parent_groups.append(group)

                group["items"].append((btn, size))

            except RuntimeError:
                continue

        for parent_groups in groups.values():
            for group in parent_groups:
                common_size = min(
                    size for btn, size in group["items"]
                )

                for btn, size in group["items"]:
                    try:
                        self._fit_button_caption(
                            btn, limit=common_size
                        )
                    except RuntimeError:
                        continue


    def _schedule_button_fit(self):
        if getattr(self, "_button_fit_pending", False) or getattr(self, "_fitting_buttons", False):
            return
        self._button_fit_pending = True
        QTimer.singleShot(0, self._flush_button_fit)

    def _flush_button_fit(self):
        # A synchronous DPI fit may already have consumed this request.
        if getattr(self, "_button_fit_pending", False):
            self._fit_all_button_texts()

    def _schedule_header_fit(self):
        if not getattr(self, "_header_fit_pending", False):
            self._header_fit_pending = True
            QTimer.singleShot(0, self._fit_header_controls)

    def _fit_all_button_texts(self):
        self._button_fit_pending = False
        if getattr(self, "_fitting_buttons", False):
            return
        self._fitting_buttons = True
        try:
            self._fit_button_layout()
        finally:
            self._fitting_buttons = False

    def _fit_button_layout(self):
        """Zentriert und skaliert alle Buttons nach jeder Größen-/Textänderung."""
        scaling = getattr(self, "interface_scale", None)
        if scaling is not None and scaling.percent != 100:
            scaling.refresh(baseline=True)
        console = getattr(self, "console_buttons", ())
        repository = getattr(self, "repository_buttons", ())
        managed = set(console + repository)
        caption_buttons = []
        from PyQt6.QtWidgets import QPushButton, QToolButton, QSizePolicy
        from PyQt6.QtGui import QFont, QFontMetrics

        height = self._responsive_button_height()
        buttons = list(self.findChildren(QPushButton)) + list(self.findChildren(QToolButton))
        # Auch eventuell separat verwaltete Buttons berücksichtigen.
        for collection_name in ("all_buttons", "buttons", "option_buttons"):
            collection = getattr(self, collection_name, None)
            values = collection.values() if isinstance(collection, dict) else (collection or [])
            for value in values:
                if isinstance(value, (tuple, list)):
                    value = value[0] if value else None
                if isinstance(value, (QPushButton, QToolButton)):
                    buttons.append(value)

        # Options-Buttons haben eine bewusst gesetzte Mindestbreite. Die bisherige
        # globale setMinimumWidth(0)-Zeile hat diese Vorgabe bei jedem Resize
        # wieder aufgehoben.
        option_button_ids = set()
        option_buttons = getattr(self, "option_buttons", {})
        if isinstance(option_buttons, dict):
            for value in option_buttons.values():
                candidate = value[0] if isinstance(value, (tuple, list)) and value else value
                if isinstance(candidate, (QPushButton, QToolButton)):
                    option_button_ids.add(id(candidate))

        seen = set()
        for btn in buttons:
            try:
                if id(btn) in seen:
                    continue
                seen.add(id(btn))
                if btn.window() is not self.window():
                    continue
                text = " ".join(btn.text().replace("\n", " ").split())
                if text != btn.text():
                    btn.setText(text)
                btn.setFixedHeight(height)
                ancestor = btn.parentWidget()
                is_patch_grid_button = False
                while ancestor is not None:
                    if ancestor.objectName() == "patchBuildPanel":
                        is_patch_grid_button = True
                        break
                    ancestor = ancestor.parentWidget()

                if btn in managed:
                    btn.setMaximumWidth(16777215)
                    btn.setMinimumWidth(0)
                    btn.setSizePolicy(QSizePolicy.Policy.MinimumExpanding, QSizePolicy.Policy.Fixed)
                elif is_patch_grid_button:
                    btn.setMinimumWidth(0)
                    btn.setSizePolicy(
                        QSizePolicy.Policy.Expanding,
                        QSizePolicy.Policy.Fixed,
                    )
                else:
                    if id(btn) in option_button_ids:
                        btn.setMinimumWidth(220)
                    else:
                        btn.setMinimumWidth(0)
                    btn.setSizePolicy(
                        QSizePolicy.Policy.Expanding,
                        QSizePolicy.Policy.Fixed,
                    )

                # Nicht bei jedem Resize dieselbe CSS-Regel erneut anhängen.
                # Das verhinderte zwar keinen sichtbaren Fehler, ließ den
                # Stylesheet-String aber bei jeder Fensteränderung anwachsen.
                style = btn.styleSheet()
                # A declaration list cannot be mixed with a selector rule.
                selector = "QToolButton" if isinstance(btn, QToolButton) else "QPushButton"
                if style.strip() and "{" not in style:
                    style = f"{selector} {{ {style} }}"
                center_rule = "QPushButton, QToolButton { text-align: center; }"
                if "text-align: center;" not in style:
                    btn.setStyleSheet(style + "\n" + center_rule)

                if text and btn not in managed:
                    caption_buttons.append(btn)
                btn.updateGeometry()
            except RuntimeError:
                continue
            except Exception as exc:
                print(f"[_fit_all_button_texts] Button-Anpassung fehlgeschlagen: {exc}")
        # Use a stable base font instead of fitting to the previous geometry.
        # InterfaceScale applies the selected scale once below.
        points = 11
        for btn in managed.union(caption_buttons):
            font = btn.font()
            font.setPointSize(points)
            font.setBold(True)
            btn.setFont(font)
            style = btn.styleSheet()
            if "/* toolbar caption */" not in style:
                selector = "QToolButton" if isinstance(btn, QToolButton) else "QPushButton"
                btn.setStyleSheet(style + f"\n/* toolbar caption */ {selector} {{ font-size: {points}pt; }}")
        ncam = getattr(self, "btn_ncam", None)
        if ncam is not None:
            ncam.setMinimumWidth(ncam.sizeHint().width() + 12)
        if scaling is not None and scaling.percent != 100:
            scaling.refresh()
        status = getattr(self, "status_label", None)
        if (status is not None and getattr(status, "_revision_display", None) == status.text()
                and getattr(self, "_revision_blink_timer", None) is None):
            from gui_helpers import fit_revision_label
            fit_revision_label(status, status._revision_source)
        if scaling is not None:
            # Measure every caption after scaling, then share a single row
            # height across the patch, installation and toolbar sections.
            from PyQt6.QtWidgets import QStyleOptionButton, QStyle
            siblings = set(caption_buttons) | managed
            row_height = round(height * scaling.percent / 100)
            for btn in siblings:
                metrics = btn.fontMetrics()
                lines = btn.text().splitlines() or [""]
                text_height = metrics.height() + (len(lines) - 1) * metrics.lineSpacing()
                text_width = max(metrics.horizontalAdvance(line) for line in lines)
                if not btn.icon().isNull():
                    text_height = max(text_height, btn.iconSize().height())
                    text_width += btn.iconSize().width() + 4
                if isinstance(btn, QPushButton):
                    option = QStyleOptionButton()
                    btn.initStyleOption(option)
                    inner = btn.style().subElementRect(
                        QStyle.SubElement.SE_PushButtonContents, option, btn)
                    text_height += max(0, btn.height() - inner.height())
                    text_width += max(0, btn.width() - inner.width())
                row_height = max(row_height, text_height + 2, btn.sizeHint().height())
                btn.setMinimumWidth(max(btn.minimumWidth(), btn.sizeHint().width(), text_width + 2))
            for btn in siblings:
                btn.setFixedHeight(row_height)
        # Measure in final pixels, including style padding and translated text.
        for button in caption_buttons:
            if id(button) in option_button_ids:
                button.setMinimumWidth(max(button.minimumWidth(), button.sizeHint().width()))
        percent = getattr(scaling, "percent", 100)
        for name, narrow, wide in (("btn_matrix",180,300), ("btn_theme",130,200)):
            action = getattr(self,name,None)
            if action is not None:
                base_width = narrow if self.width() < 1150 else wide
                action.setFixedWidth(max(round(base_width*percent/100),action.minimumWidth(),action.sizeHint().width()))
        header = [getattr(self,n,None) for n in ("header_btn_patch_ncam","header_btn_patch_s4",
                                               "log_button","music_button","weather_button")]
        header = [b for b in header if b is not None]
        if header:
            uniform = max(round(280*percent/100),*(max(b.minimumWidth(),b.sizeHint().width()) for b in header))
            for b in header:
                b.setFixedWidth(uniform)
        if repository:
            # Measure after Qt has rounded the scaled font and icon metrics.
            width = max(btn.sizeHint().width() for btn in repository) + 8
            for col in range(6, 10):
                self.controls_grid.setColumnMinimumWidth(col, width)
        for grid in ("_options_grid_reflow", "_patch_grid_reflow"):
            reflow = getattr(self, grid, None)
            if reflow is not None:
                reflow.reflow()
                reflow.layout.activate()
        # Flush size hints before Qt can paint a new row height in an old
        # grid. Let QScrollArea handle the viewport and scrollbar policies.
        content = getattr(self, "main_content", None)
        if content is not None and content.layout() is not None:
            from PyQt6.QtCore import QCoreApplication, QEvent
            # Only dispatch layout requests for this window. A nested input
            # event loop here could trigger another build or a user action.
            from PyQt6.QtWidgets import QWidget
            for section in reversed(content.findChildren(QWidget)):
                if section.window() is self and section.layout() is not None:
                    QCoreApplication.sendPostedEvents(section,QEvent.Type.LayoutRequest)
            QCoreApplication.sendPostedEvents(content,QEvent.Type.LayoutRequest)
            scroll = self.main_scroll
            required = content.minimumSizeHint().expandedTo(scroll.viewport().size())
            required.setHeight(max(required.height(), content.heightForWidth(required.width())))
            if content.size() != required:
                content.resize(required)
                for name in ("_options_grid_reflow","_patch_grid_reflow"):
                    grid = getattr(self,name,None)
                    if grid is not None:
                        grid.reflow()
                        grid.layout.activate()
            content.layout().activate()


    def create_action_button(
        self,
        parent,
        text,
        color,
        callback,
        all_buttons_list,
        fg="white",
        factor_hover=1.15,
        factor_pressed=0.85,
        min_height=50,
        radius=8,
        action_key=None,
    ):
        btn = icon_button(action_icon(action_key), text, parent)
        btn.setProperty("action_button", True)

        # Farben für Effekte berechnen
        hover_color = (
            self.adjust_color(color, factor_hover)
            if hasattr(self, "adjust_color")
            else color
        )
        pressed_color = (
            self.adjust_color(color, factor_pressed)
            if hasattr(self, "adjust_color")
            else color
        )

        # --- STYLESHEET MIT GLOW-EFFEKT ---
        btn.setStyleSheet(
            f"""
            QPushButton {{
                background-color: {color}; color: {fg}; border-radius: {radius}px;
                border: 1px solid rgba(255,255,255,0.1); padding: 0px 5px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {hover_color};
                border: 1px solid white;
                color: #FFFFFF;
                /* Glow-Effekt Simulation durch Border */
            }} 
            QPushButton:pressed {{
                background-color: {pressed_color};
                border: 1px solid white;
            }} 
        """
        )

        btn.setFixedHeight(45)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)

        # Presentation only: do not infer task completion from a click.
        def enhanced_callback():
            # A confirmation dialog is not a running task. The confirmed
            # shutdown has its own visual sequence after the idle guard.
            if action_key == "exit":
                return callback()
            return visible_action(self, callback, btn.text())

        if callback:
            btn.clicked.connect(enhanced_callback)

        all_buttons_list.append(btn)
        return btn

    def generate_buttons(
        self, parent, button_definitions, all_buttons_list, info_widget=None
    ):
        """Erzeugt Buttons basierend auf Dictionary-Listen (DE/EN tauglich)."""
        buttons = {}
        def_height = getattr(self, "BUTTON_HEIGHT", 50)
        def_radius = getattr(self, "BUTTON_RADIUS", 8)

        for bd in button_definitions:
            # Falls Name "work", "temp" oder "emu" -> Nutze open_custom_folder
            key = bd.get("key", "unknown")
            callback = bd.get("callback", lambda: None)

            btn = self.create_action_button(
                parent=parent,
                text=bd.get("text", "Button"),
                color=bd.get("color", "#444444"),
                callback=callback,
                all_buttons_list=all_buttons_list,
                fg=bd.get("fg", "white"),
                action_key=key,
                min_height=bd.get("min_height", def_height),
                radius=bd.get("radius", def_radius),
            )
            buttons[key] = btn
        return buttons

    def _fit_header_controls(self):
        """Passt die Kopfzeilen-Buttons an die verfügbare Fensterbreite an."""
        self._header_fit_pending = False
        if not hasattr(self, "header_widget"):
            return

        width = max(480, self.width())
        # Schrift wird bei schmalen Fenstern kleiner, aber nicht unlesbar.
        font_size = max(7, min(10, int(width / 150)))
        compact = width < 1450
        gap = 4 if compact else 8

        for layout_name in ("header_layout", "left_header_layout", "right_header_layout"):
            layout = getattr(self, layout_name, None)
            if layout is not None:
                layout.setSpacing(gap)

        # Apply the final scaled geometry atomically. Do not leave an
        # unscaled fixed size in the event queue between resize and paint.
        self._fit_all_button_texts()

    def _fit_header_logo(self):
        """Skaliert das Banner proportional bis zur maximalen Größe."""
        if (
            not hasattr(self, "logo_label")
            or self.original_pixmap is None
        ):
            return

        rect = self.logo_label.contentsRect()
        if rect.width() <= 0 or rect.height() <= 0:
            return

        # Die verfügbare Fläche des Labels bestimmt die Logo-Größe.
        # Keine festen Pixel-Maxima: Das Banner wächst/schrumpft mit der
        # Fenster- und Bildschirmgröße und behält sein Seitenverhältnis.
        self.update_logo(
            width=rect.width(),
            height=rect.height(),
            fill_gap=False,
        )

    def update_logo(self, width=None, height=None, fill_gap=False):
        """Skaliert das Banner auf die vorgegebene Fläche."""
        if (
            not hasattr(self, "logo_label")
            or self.original_pixmap is None
        ):
            return

        if width is None or height is None:
            rect = self.logo_label.contentsRect()
            width = rect.width()
            height = rect.height()

        if width <= 0 or height <= 0:
            return

        aspect_mode = (
            Qt.AspectRatioMode.IgnoreAspectRatio
            if fill_gap
            else Qt.AspectRatioMode.KeepAspectRatio
        )

        scaled_pixmap = self.original_pixmap.scaled(
            width,
            height,
            aspect_mode,
            Qt.TransformationMode.SmoothTransformation,
        )

        self.logo_label.setPixmap(scaled_pixmap)

    def adjust_color(self, hex_color, factor):
        """
        Passt die Helligkeit einer Farbe an.
        factor > 1.0 = heller (Hover), factor < 1.0 = dunkler (Pressed).
        """
        hex_color = hex_color.lstrip("#")

        # Support für 3-stellige Hex-Codes (z.B. #F00 -> #FF0000)
        if len(hex_color) == 3:
            hex_color = "".join([c * 2 for c in hex_color])

        try:
            r = int(hex_color[0:2], 16)
            g = int(hex_color[2:4], 16)
            b = int(hex_color[4:6], 16)
        except ValueError:
            # Fallback falls der Hex-Code ungültig ist
            return "#1E90FF"

        # Farbberechnung mit Clamp (0-255)
        r = max(0, min(255, int(r * factor)))
        g = max(0, min(255, int(g * factor)))
        b = max(0, min(255, int(b * factor)))

        return f"#{r:02X}{g:02X}{b:02X}"

    def _update_stream_revision_button(self):
        """Display a manual selection or the latest local observation, never a previous job."""
        import os
        import subprocess
        from oscam_revision import local_revision
        selected = getattr(self, "selected_streamboard_commit", None)
        result = getattr(self, "_oscam_revision_result", None)
        revision = result.local_rev if result else ""
        # Before the first background result, display only the actual local
        # commit. Never resurrect an old job or replace a missing checkout.
        if selected or (result is None and STREAMREPO and os.path.exists(os.path.join(STREAMREPO, ".git"))):
            try:
                revision = local_revision(STREAMREPO, find_git_executable(), selected)
            except (OSError, RuntimeError, ValueError, subprocess.SubprocessError):
                revision = ""
        self.streamboard_revision_number = revision
        entry = getattr(self, "option_buttons", {}).get("streamboard_checkout")
        if entry:
            btn = entry[0] if isinstance(entry, tuple) else entry
            base = self.get_t("streamboard_checkout", "Streamboard Revision")
            btn.setText(f"{base} ({revision})" if revision else base)
            btn.setProperty("revision_number", revision)
            btn.setProperty("base_text", base)

    def update_revision_button_labels(self):
        """Refresh both labels without replacing a selected revision."""
        self._update_stream_revision_button()
        import os
        import re

        def revision_for(repo_dir, selected_commit=None, cache_attr=None):
            repo_dir = os.path.abspath(str(repo_dir or "").strip())
            commit = str(selected_commit or "").strip()

            if not commit and repo_dir and os.path.isdir(os.path.join(repo_dir, ".git")):
                try:
                    result = git_command(["rev-parse", "HEAD"], cwd=repo_dir)
                    commit = (result.stdout or "").strip()
                except Exception:
                    commit = ""

            revision = ""

            # Die Version wird immer aus globals.h des exakt verwendeten
            # Commits gelesen, nicht aus einer eventuell alten Arbeitsdatei.
            if repo_dir and commit and os.path.isdir(os.path.join(repo_dir, ".git")):
                try:
                    version = str(get_oscam_version(repo_dir, commit) or "").strip()
                except Exception:
                    version = ""

                if version:
                    match = re.search(r"(?:^|[-_.])([0-9]+)$", version)
                    if match:
                        revision = match.group(1)
                    else:
                        # Falls globals.h nur eine reine Revisionsnummer enthält.
                        match = re.fullmatch(r"[0-9]+", version)
                        if match:
                            revision = version

            # Letzten erfolgreichen Wert behalten, damit ein Sprachwechsel
            # oder ein kurzzeitig nicht lesbares Repository die Anzeige nicht
            # verschwinden lässt.
            if revision:
                if cache_attr:
                    setattr(self, cache_attr, revision)
            elif cache_attr:
                revision = str(getattr(self, cache_attr, "") or "").strip()

            return revision

        from paths import EMU_SOURCE_DIR
        emu_dir = EMU_SOURCE_DIR

        emu_revision = revision_for(
            emu_dir,
            (
                getattr(self, "selected_emu_commit", None)
                or getattr(self, "display_emu_commit", None)
            ),
            "emu_revision_number",
        )

        def set_revision(key, base_text, revision):
            entry = getattr(self, "option_buttons", {}).get(key)
            if not entry:
                return

            btn = entry[0] if isinstance(entry, tuple) else entry
            # Beschriftung aus der aktuell gewählten Sprache übernehmen.
            base_text = self.get_t(key, base_text)
            text = base_text
            if revision:
                text = f"{base_text} ({revision})"

            btn.setText(text)
            btn.setProperty("revision_number", revision or "")
            btn.setProperty("base_text", base_text)

        # Die Bezeichnungen sind sprachunabhängig identisch. Wichtig ist,
        # dass nur der Text vor der Klammer übersetzt würde; die Revision
        # selbst bleibt unverändert erhalten.
        set_revision(
            "oscam_emu_revision",
            "OSCam-Emu Revision",
            emu_revision,
        )

    def open_webif_styles(self):
        from themes import DIFF_COLORS
        from webif_style_manager import WebIFStyleManager

        palette_name = self.color_box.currentText() if self.color_box is not None else ""
        WebIFStyleManager(self, DIFF_COLORS.get(palette_name, {})).exec()
        if hasattr(self, "btn_emu_version"):
            self._refresh_patch_settings()

    def show_source_upload(self):
        from source_upload import show_source_upload
        show_source_upload(self)

    def show_emu_source_review(self):
        from source_review_dialog import show_source_review
        show_source_review(self)

    def setup_option_buttons(self, parent_layout):
        """Erstellt die mittleren Buttons mit HTML-Tooltips, Regenbogen-Progress und Sound."""
        from PyQt6.QtWidgets import (
            QGridLayout,
            QWidget,
            QSizePolicy,
            QApplication,
            QPushButton,
        )
        from PyQt6.QtGui import QFont
        from PyQt6.QtCore import QTimer

        # Sprache abrufen
        lang = str(getattr(self, "LANG", "de")).lower()[:2]
        is_de = lang == "de"

        button_defs = [
            (
                "git_status",
                "git_status",
                "#1E90FF",
                self.show_commits,
                "white",
                "🔍 <b>Git Status:</b> Zeigt die neuesten Commits vom Server an.",
                "🔍 <b>Git Status:</b> Shows the latest commits from the server.",
            ),
            (
                "plugin_update",
                "plugin_update",
                "#FF8C00",
                self.plugin_update_button_clicked,
                "white",
                "🔄 <b>Update:</b> Sucht nach neuen Versionen für Plugins und Tools.",
                "🔄 <b>Update:</b> Checks for new versions of plugins and tools.",
            ),
            (
                "restart_tool",
                "restart_tool",
                "#FF4500",
                self.restart_application_with_info,
                "white",
                "♻️ <b>Neustart:</b> Startet den Patch Manager komplett neu.",
                "♻️ <b>Restart:</b> Restarts the patch manager completely.",
            ),
                        (
                "restart_tool_admin",
                "restart_tool_admin",
                "#B22222",
                self.restart_application_elevated,
                "white",
                "🔐 <b>Admin-Neustart:</b> Startet das Tool mit Administratorrechten.",
                "🔐 <b>Admin restart:</b> Restarts the tool with elevated privileges.",
            ),
            (
                "edit_patch_header",
                "edit_patch_header",
                "#32CD32",
                self.edit_patch_header,
                "white",
                "📝 <b>Header:</b> Bearbeite die Beschreibungs-Daten des Patches.",
                "📝 <b>Header:</b> Edit the patch description metadata.",
            ),
            (
                "github_emu_config",
                'github_emu_config_button',
                "#FFA500",
                self.edit_emu_github_config,
                "black",
                "⚙️ <b>Config:</b> GitHub Token und Emu-Einstellungen konfigurieren.",
                "⚙️ <b>Config:</b> Configure GitHub tokens and Emu settings.",
            ),
            (
                "github_upload_patch",
                "github_upload_patch",
                "#1E90FF",
                github_upload_patch_file,
                "white",
                "⬆️ <b>Upload:</b> Lädt die aktuelle Patch-Datei in dein GitHub Repo.",
                "⬆️ <b>Upload:</b> Uploads the current patch file to your GitHub repo.",
            ),
            (
                "source_upload", "source_upload", "#1E90FF", self.show_source_upload, "white", "", "",
            ),
            (
                "github_upload_emu",
                "github_upload_emu",
                "#1E90FF",
                self.show_emu_source_review,
                "white",
                "",
                "",
            ),
            (
                "oscam_emu_git_patch",
                "oscam_emu_git_patch",
                "#32CD32",
                patch_oscam_emu_git,
                "white",
                "🛠️ <b>Patch Emu:</b> Wendet Änderungen auf das Emu-Git Repository an.",
                "🛠️ <b>Patch Emu:</b> Applies changes to the Emu-Git repository.",
            ),
            (
                "oscam_emu_git_clear",
                "oscam_emu_git_clear",
                "#FF4500",
                self.oscam_emu_git_clear,
                "white",
                "🧹 <b>Clear:</b> Bereinigt das lokale Emu-Verzeichnis (Reset).",
                "🧹 <b>Clear:</b> Cleans the local Emu directory (reset).",
            ),
            (
                "s3_menu",
                "S3 Simplebuild",
                "#EAFF00",
                self.start_s3_menu,
                "black",
                "🚀 <b>S3 Menü:</b> Öffnet das Standard s3_simplebuild Terminal.",
                "🚀 <b>S3 Menu:</b> Opens the standard s3_simplebuild terminal.",
            ),
            (
                "s4_menu",
                "S4 Simplebuild",
                "#00E5FF",
                self.start_s4_menu,
                "black",
                "🚀 <b>S4 Menü:</b> Öffnet das S4 Simplebuild Terminal.",
                "🚀 <b>S4 Menu:</b> Opens the S4 Simplebuild terminal.",
            ),
            (
                "ncam_menu",
                "NCam Bonecrew",
                "#FF8C00",
                self.start_ncam_menu,
                "black",
                "🏴‍☠️ <b>NCam:</b> Startet das spezialisierte NCam Bonecrew Menü.",
                "🏴‍☠️ <b>NCam:</b> Launches the specialized NCam Bonecrew menu.",
            ),
            (
                "fix_perms",
                _layout_rest_text(self, "fix_permissions"),
                "#D3D3D3",
                self.fix_all_tool_permissions,
                "black",
                "🔓 <b>Rechte:</b> Fixiert Schreibrechte für alle Ordner/Dateien.",
                "🔓 <b>Rights:</b> Fixes write permissions for all folders/files.",
            ),
            (
                "webif_styles",
                "WebIF Styles",
                "#D3D3D3",
                self.open_webif_styles,
                "black",
                "",
                "",
            ),
            (
                "seasonal", "seasonal", "#D3D3D3", None, "black", "", "",
            ),
            (
                "oscam_git_sync", "GitHub Control Center", "#D3D3D3", self.confirm_oscam_git_sync,
                "black", "", "",
            ),
            (
                "streamboard_checkout",
                "streamboard_checkout",
                "#00BFFF",
                self.checkout_streamboard_revision,
                "white",
                "📌 <b>Streamboard Revision:</b> Beliebigen Streamboard-Commit als Patch-Basis auswählen.",
                "📌 <b>Streamboard Revision:</b> Select any Streamboard commit as the patch base.",
            ),
            (
                "oscam_emu_revision",
                "oscam_emu_revision",
                "#00BFFF",
                self.checkout_emu_revision,
                "white",
                "📌 <b>OSCam-Emu Revision:</b> Beliebigen OSCam-Emu-Commit als Patch-Basis auswählen.",
                "📌 <b>OSCam-Emu Revision:</b> Select any OSCam-Emu commit as the patch base.",
            ),
        ]

        container = QGroupBox(_layout_rest_text(self, "installation_tools_direct"))
        container.setObjectName("installationToolsPanel")
        options_grid = QGridLayout(container)
        options_grid.setAlignment(Qt.AlignmentFlag.AlignTop)
        options_grid.setSpacing(6)
        options_grid.setContentsMargins(10, 12, 10, 10)

        if not hasattr(self, "all_buttons"):
            self.all_buttons = []

        self.option_buttons = getattr(self, "option_buttons", {})

        # Responsive Startaufteilung; wird bei jeder Größenänderung angepasst.
        cols_per_row = 4

        # Einheitliche Höhe
        FLACH_HEIGHT = 40

        # ---------------------------------------------------------
        # BUTTONS ERSTELLEN
        # ---------------------------------------------------------
        for idx, (
            key,
            text_key,
            color,
            callback,
            fg,
            tt_de,
            tt_en,
        ) in enumerate(button_defs):

            raw_text = (
                self.get_t(text_key, text_key)
                if hasattr(self, "get_t")
                else text_key
            )
            if key == "webif_styles":
                raw_text = webif_style_text(self.LANG, "title")

            if key == "patch_automation":
                from patch_automation_text import automation_text

                raw_text = automation_text(self.LANG)[0]

            # -----------------------------------------------------
            # CALLBACK
            # -----------------------------------------------------
            def create_cb(c, k=key):
                def wrapper():
                    pbar = getattr(self, "progress_bar", None)
                    try:
                        if k in ("github_upload_patch", "oscam_emu_git_patch") and self._published_patch_path() is None:
                            return False
                        if hasattr(c, "__self__") or k == "online_patch_dl":
                            return c()
                        callback_func = pbar.setValue if pbar is not None else None
                        return c(
                            gui_instance=self,
                            info_widget=self.info_text,
                            progress_callback=callback_func,
                        )
                    except Exception as e:
                        if "safe_play" in globals():
                            safe_play("dialog-error.oga")
                        if pbar:
                            pbar.set_error_caption(
                                "Fehler – siehe Protokoll" if self.LANG == "de"
                                else "Error – see log")
                        print(f"Fehler bei {k}: {e}")
                        return False

                return wrapper

            # -----------------------------------------------------
            # BUTTON ERSTELLEN
            # -----------------------------------------------------
            btn = self.create_action_button(
                parent=self,
                text=raw_text,
                color=color,
                callback=None if key in ('seasonal', 'source_upload', 'github_upload_emu') else create_cb(callback),
                all_buttons_list=self.all_buttons,
                fg=fg,
                action_key=key,
                min_height=FLACH_HEIGHT,
                radius=getattr(self, "BUTTON_RADIUS", 10),
            )

            if key == "fix_perms":
                self.btn_fix_perms = btn
            if key in ("source_upload", "github_upload_emu"):
                btn.clicked.connect(callback)
            if key == "seasonal":
                self.seasonal.attach(btn, self.color_box)
            if key == "oscam_git_sync":
                btn.hide()

            # -----------------------------------------------------
            # TOOLTIP
            # -----------------------------------------------------
            btn._layout_action_tooltip_data = (
                key, tt_de, tt_en
            )
            btn.setToolTip(
                _layout_action_tooltip(self, key, tt_de, tt_en)
            )

            btn.setStyleSheet(
                btn.styleSheet()
                + f"""
                QToolTip {{
                    background-color: #2b2b2b;
                    color: {color};
                    border: 1px solid {color};
                    border-radius: 5px;
                    padding: 8px;
                    font-size: 10pt;
                }}
                """
            )

            # -----------------------------------------------------
            # WICHTIG:
            # TEXT NICHT UMBRECHEN
            # -----------------------------------------------------
            

            # -----------------------------------------------------
            # BUTTON-GRÖSSE
            # -----------------------------------------------------
            btn.setSizePolicy(
                QSizePolicy.Policy.Expanding,
                QSizePolicy.Policy.Fixed,
            )

            btn.setMinimumWidth(220)
            btn.setMinimumHeight(40)
            btn.setMaximumHeight(45)

            # ---------------------------------------------------------
            # EINZEILIGER BUTTON-TEXT
            # Schrift wird bei langen Namen automatisch kleiner
            # ---------------------------------------------------------
            font = QFont("Segoe UI", 9, QFont.Weight.Bold)
            btn.setFont(font)
            btn.setToolTip(btn.toolTip() or raw_text)


            # -----------------------------------------------------
            # GRID
            # -----------------------------------------------------
            if key == "github_upload_emu":
                # Keep the connected action available to callers, outside the visible grid.
                self.github_upload_emu_button = btn
                btn.hide()
            else:
                row, col = divmod(options_grid.count(), cols_per_row)
                options_grid.addWidget(btn, row, col)

            # Button speichern
            self.option_buttons[key] = (
                btn,
                text_key,
            )

        # ---------------------------------------------------------
        # Die konfigurierten Spalten gleichmäßig verteilen.
        # ---------------------------------------------------------
        for i in range(cols_per_row):
            options_grid.setColumnStretch(i, 1)

        # Responsive Reflow: Buttons bleiben verbunden und werden nur neu angeordnet.
        # Die Reflow-Schwelle an die tatsächliche Mindestbreite der Buttons
        # anlehnen. So nutzt das Grid breite Fenster besser aus, ohne die
        # Buttons unter ihre lesbare Mindestbreite zu drücken.
        self._options_grid_reflow = ResponsiveGridReflow(
            # Drei bis vier ausreichend breite Spalten statt vieler schmaler
            # Spalten; lange Beschriftungen bleiben dadurch lesbar.
            container, options_grid, min_item_width=400, parent=self,
        )

        # ---------------------------------------------------------
        # CONTAINER
        # ---------------------------------------------------------
        parent_layout.addWidget(container)

        # Revisionen direkt im Button anzeigen.
        self.update_revision_button_labels()

    def update_all_texts(self):
        # ---------------------------------------------------------
        # LABELS
        # ---------------------------------------------------------
        self.lang_label.setText(
            TEXTS[self.LANG]["ui.language"]
        )

        self.color_label.setText(
            TEXTS[self.LANG]["color_label"]
        )

        self.commit_label.setText(
            TEXTS[self.LANG]["commit_count_label"]
        )

        self.info_button.setToolTip(
            TEXTS[self.LANG]["ui.info"]
        )

        # ---------------------------------------------------------
        # OPTION BUTTONS
        # ---------------------------------------------------------
        for key, (btn, text_key) in self.option_buttons.items():

            new_text = (webif_style_text(self.LANG, "title") if key == "webif_styles" else
                        self.get_t('github_emu_config_button' if key == 'github_emu_config' else key, text_key))

            if key == "patch_automation":
                from patch_automation_text import automation_text

                new_text = automation_text(self.LANG)[0]

            btn.setText(new_text)
            btn.setProperty("full_text", new_text)
            btn.setProperty("text_key", text_key)

        # Revisions-Suffix nach dem Sprachwechsel wieder ergänzen.
        self.update_revision_button_labels()

        # ---------------------------------------------------------
        # GRID BUTTONS / PATCH AKTIONEN
        # ---------------------------------------------------------
        for key, btn in getattr(self, "buttons", {}).items():

            new_text = self.get_t(key, key)

            # Vollständigen Text setzen
            btn.setText(new_text)

            # Übersetzungsschlüssel speichern
            btn.setProperty("text_key", key)

            # Vollständigen Text zusätzlich speichern
            btn.setProperty("full_text", new_text)

        # ---------------------------------------------------------
        # INFO TEXT
        # ---------------------------------------------------------
        # Die Live-Konsole enthält laufende Systemprüfungen, Git-Status und
        # Diagnosemeldungen. Ein Sprachwechsel darf diesen Inhalt niemals
        # mit dem statischen Übersetzungstext überschreiben. Nur initialen
        # Hilfetext einsetzen, falls die Konsole tatsächlich noch leer ist.
        if (
            hasattr(self, "info_text")
            and self.info_text is not None
            and not self.info_text.document().toPlainText().strip()
            and "info_text" in TEXTS.get(self.LANG, {})
        ):
            self.info_text.setPlainText(TEXTS[self.LANG]["info_text"])

    def _refresh_layout_action_tooltips(self):
        """Aktualisiert vorhandene Aktions-Tooltips."""
        for btn in self.findChildren(QPushButton):
            data = getattr(
                btn, "_layout_action_tooltip_data", None
            )
            if data is None:
                continue
            key, tt_de, tt_en = data
            btn.setToolTip(
                _layout_action_tooltip(
                    self, key, tt_de, tt_en
                )
            )

    def update_buttons_language(self):
        self.github_upload_patch_button.setText(TEXTS[LANG]["github_upload_patch"])
        self.github_upload_emu_button.setText(TEXTS[LANG]["github_upload_emu"])

    def start_verified_patch(self):
        return self._start_patch_create(verified=True)

    def _refresh_patch_settings(self):
        from application_services import ConfigStore
        from paths import CONFIG_FILE
        try:
            saved = ConfigStore(CONFIG_FILE).read()
            profiles = saved.get("webif_styles", {})
            settings = profiles.get("settings", {})
            if not isinstance(settings, dict):
                raise ValueError
        except (AttributeError, OSError, RuntimeError, TypeError, ValueError):
            self.append_info(self.info_text, self.TEXT["choice_invalid"], "error")
            return False
        # Take all job settings from the same read. A missing key retains the
        # active setting, including an explicit False in older profiles.
        from gui_helpers import read_auto_fix
        try:
            auto_fix = read_auto_fix(saved, self.current_config)
        except ValueError:
            self.append_info(self.info_text, self.TEXT["choice_invalid_auto"], "error")
            return False
        for config in (self.current_config, getattr(self, "cfg", None)):
            if isinstance(config, dict):
                config.update(webif_styles=profiles, patch_variant=saved.get("patch_variant"),
                              patch_auto_fix=auto_fix)
                if "emu_version" in saved:
                    config["emu_version"] = saved["emu_version"]
                else:
                    config.pop("emu_version", None)
        self.update_emu_version_button()
        return True

    def _choose_patch_create_mode(self, *, renewal=False):
        from PyQt6.QtWidgets import QLabel, QPushButton, QSizePolicy
        from PyQt6.QtCore import Qt
        from revision_overview import revision_overview, refresh_labels
        from gui_shutdown import closing
        from local_git_diagnostics import show_local_git_diagnostics
        from renew_status_dialog import create_dialog_text, fit_dialog_button
        if closing(self):
            return
        if getattr(self, "_patch_create_worker", None) is not None:
            return self._start_patch_create(git_patch=True)
        lang = getattr(self, "LANG", "de")
        (title, heading_text, classic_label, workflow_label, refresh_label,
         local_label, cancel_label, description) = create_dialog_text(lang)
        from patch_choices_text import choice_text
        if renewal:
            title = choice_text(lang, "renew")
            heading_text = title
            description = choice_text(lang, "tooltip")
        description += "\n" + choice_text(lang, "routing")
        pending = (getattr(self, "_oscam_revision_worker", None) is not None
                   or getattr(self, "_oscam_revision_refresh_pending", False))
        overview = revision_overview(getattr(self, "_oscam_revision_result", None),
                                     lang, pending=pending)
        from emu_compatibility import local_status
        from paths import APP_PATHS
        overview += "\n" + local_status(APP_PATHS.output_dir)
        _, refresh_notice = refresh_labels(lang)
        from gui_screen_fit import AdaptiveDialog
        box = AdaptiveDialog(self)
        box.setWindowTitle(title)
        layout = box.make_content()
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(9)
        heading = QLabel(heading_text, box)
        heading.setWordWrap(True)
        heading.setStyleSheet(f"font-weight: bold; font-size: {max(13, round(18 * box.factor))}px;")
        layout.addWidget(heading)
        details = QLabel(overview + "\n\n" + description, box)
        details.setTextFormat(Qt.TextFormat.PlainText)
        details.setWordWrap(True)
        layout.addWidget(details)
        from patch_repository import add_source_selector
        source_box = add_source_selector(self, box, layout)
        from patch_status import add_overview
        add_overview(self, box, layout)
        layout.addSpacing(8)
        clicked = None

        def select(button):
            nonlocal clicked
            clicked = button
            box.accept()

        def add_choice(caption):
            button = QPushButton(caption, box)
            button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            fit_dialog_button(button)
            button.setAutoDefault(False)
            button.clicked.connect(lambda _checked=False, choice=button: select(choice))
            layout.addWidget(button)
            return button

        standard = add_choice(classic_label + " · EMU 802")
        classic803 = add_choice(classic_label + " · EMU 803")
        workflow = add_choice(workflow_label + " · EMU 802")
        github803 = add_choice(workflow_label + " · EMU 803")
        def show_targets(*_):
            from patch_repository import classic_target
            from workflow_comparison import TARGETS
            from git_patch import target_source, _project_label
            url, branch = target_source(self)
            pin = getattr(self, "selected_emu_commit", None)
            for version, button, online in ((802, standard, workflow), (803, classic803, github803)):
                online.setToolTip(f"{TARGETS[version]} · master")
                try:
                    repo, ref = classic_target(url, branch, version, pin, lang)
                    button.setToolTip(f"{_project_label(repo, lang)} · {ref}")
                except ValueError as exc:
                    button.setToolTip(str(exc))

        source_box.activated.connect(show_targets)
        show_targets()
        refresh = add_choice(refresh_label)
        refresh.setEnabled(not pending)
        diagnostics = add_choice(local_label)
        auto_diff = add_choice("Auto-Diff") if not renewal else None
        status = add_choice(choice_text(lang, "status")) if renewal else None
        cancel = QPushButton(cancel_label, box)
        fit_dialog_button(cancel)
        # Handle these activations once, including keyboard activation and Escape.
        for button in (standard, classic803, workflow, github803, cancel):
            button.setProperty("patch_choice_sound", True)
        cancel.clicked.connect(box.reject)
        layout.addSpacing(4)
        layout.addWidget(cancel)
        cancel.setDefault(True)
        box.fit_content(600)
        box.exec()
        if clicked is None:
            safe_play("warning")
            return
        if clicked in (standard, classic803, workflow, github803):
            safe_play("click")
            if renewal:
                self.append_info(self.info_text, choice_text(lang, "running"), "info")
        if clicked is status:
            from renew_status_dialog import show_renew_status_dialog
            return show_renew_status_dialog(self)
        if clicked is refresh:
            if not closing(self) and getattr(self, "_oscam_revision_worker", None) is None:
                self.start_oscam_update_check()
                self.append_info(self.info_text, refresh_notice, "info")
            return
        if auto_diff is not None and clicked is auto_diff:
            from patch_diff_viewer import PatchDiffViewer
            dialog = PatchDiffViewer(self, language=lang)
            dialog.tabs.setCurrentIndex(2)
            dialog.exec()
            dialog.deleteLater()
            return
        if clicked is diagnostics:
            if not closing(self):
                show_local_git_diagnostics(self, STREAMREPO)
            return
        if clicked is classic803:
            return self._start_patch_create(git_patch=True, requested_emu=803)
        if clicked is github803:
            return self._start_patch_create(git_patch=True, workflow_patch=True, requested_emu=803)
        if clicked is standard:
            return self._start_patch_create(git_patch=True, requested_emu=802)
        if clicked is workflow:
            return self._start_patch_create(git_patch=True, workflow_patch=True, requested_emu=802)

    def _start_patch_create(self, *, verified=False, git_patch=False, renew=False, workflow_patch=False, requested_emu=None):
        if renew:
            from git_patch import renew_standard_patch
            return renew_standard_patch(self)
        from gui_shutdown import closing
        git_patch = git_patch and not verified
        if closing(self):
            return
        if getattr(self, "_cleanup_active", False):
            from patch_automation_text import message
            self.append_info(self.info_text, message(self.LANG, "cleanup_busy"), "warning")
            return
        current = getattr(self, "_patch_create_worker", None)
        if current is not None:
            self.append_info(self.info_text, _layout_rest_text(self, "patch_running"), "warning")
            return current
        if not git_patch and hasattr(self, "show_emu_version_settings"):
            from gui_helpers import PATCH_CHOICES
            if not self._refresh_patch_settings():
                return
            if self.current_config.get("patch_variant") not in PATCH_CHOICES:
                if not self.show_emu_version_settings():
                    return
        bar = self.progress_bar
        bar.setValue(0)
        bar.setFormat("%p%")
        bar.setToolTip("")
        bar.setAccessibleDescription("")
        from patch_status import method_label
        self.append_info(self.info_text, method_label(self.LANG, git_patch, workflow_patch, verified), "info")
        if git_patch and workflow_patch:
            from workflow_comparison import create_workflow_comparison
            worker = _PatchCreateWorker(self, create_workflow_comparison,
                                        git_patch=True, workflow_patch=True)
        elif git_patch:
            from git_patch import create_git_patch
            worker = _PatchCreateWorker(self, create_git_patch, git_patch=True)
        else:
            worker = _PatchCreateWorker(self, create_patch)
        if requested_emu is not None:
            worker.bridge.requested_emu = requested_emu
            if workflow_patch:
                from workflow_comparison import TARGETS, BRANCH
                worker.bridge.git_target = (TARGETS[requested_emu], BRANCH)
            from release_text import label as release_label
            self.append_info(self.info_text, release_label(self.LANG, "selected", version=requested_emu), "info")
        worker.bridge.verified_build = verified

        def failed(message):
            if git_patch:
                play_patch("error")
            detail = str(message).strip() or _layout_rest_text(self, "check_unavailable_direct")
            if verified:
                detail = worker.localized(detail)
            cause = detail.splitlines()[0].removeprefix("❌ ").split(" · make (", 1)[0]
            # Keep the reason in the caption and technical details in the tooltip.
            if " · AutoFix=" in cause:
                cause = cause.split(" · ", 1)[0]
            caption = _layout_rest_text(self, "patch_failed", message=cause)
            bar.setValue(0)
            from oscam_revision import message as localized
            if bar.isVisible() and bar.fontMetrics().horizontalAdvance(caption) > bar.width() - 18:
                caption = localized(getattr(self, "LANG", "de"), "error")
            getattr(bar, "set_error_caption", bar.setFormat)(caption)
            bar.setToolTip(detail)
            bar.setAccessibleDescription(detail)
            if not worker.bridge.last_error:
                self.append_info(self.info_text, caption, "error")

        def done(result):
            if git_patch and worker.bridge.git_patch_notice:
                safe_play("patch_notice")
                notice = worker.bridge.git_patch_notice
                bar.setValue(0)
                bar.setFormat(notice)
                bar.setToolTip(notice)
                bar.setAccessibleDescription(notice)
                return
            if result is not True:
                failed(worker.bridge.last_error)
                return
            if git_patch:
                play_patch("success")
            bar.setValue(100)
            bar.setFormat("%p%")
            from paths import PATCH_FILE
            from portable_patch_files import show_output_details
            path = getattr(worker.bridge, "git_patch_path", None) or PATCH_FILE
            from pathlib import Path
            self.active_patch_name = Path(path).name
            if git_patch or verified:
                bar.setToolTip(path if git_patch else "")
                bar.setAccessibleDescription(path if git_patch else "")
            show_output_details(self, self.info_text, path)

        def clear():
            if getattr(self, "_patch_create_worker", None) is worker:
                self._patch_create_worker = None
                # A job can change the local checkout before an error. Re-read
                # the workspace once after success, rejection or an exception.
                if not git_patch and hasattr(self, "start_oscam_update_check"):
                    self.start_oscam_update_check()

        worker.failed.connect(failed)
        worker.done.connect(done)
        worker.finished.connect(clear)
        worker.finished.connect(worker.deleteLater)
        self._patch_create_worker = worker
        if hasattr(self, "seasonal"):
            self.seasonal.schedule()
            worker.finished.connect(self.seasonal.schedule)
        if git_patch:
            play_patch("start")
        worker.start()
        return worker

    def setup_grid_buttons(self):
            """
            Erstellt die Aktions-Buttons für die Patch-Verwaltung.

            Verwendet ausschließlich das bereits in init_ui()
            erzeugte self.grid_container und self.layout_grid_buttons.

            Der Patch-Check besitzt einen direkten Qt-Signal-Handler,
            damit sicher festgestellt werden kann, ob der Button-Klick
            überhaupt ankommt.
            """

            from PyQt6.QtWidgets import (
                QSizePolicy,
                QApplication,
                QStyle,
            )
            from PyQt6.QtGui import QIcon
            from PyQt6.QtCore import QSize, QTimer

            ui_debug(
                "[GRID SETUP] setup_grid_buttons() START",
                flush=True
            )

            # =========================================================
            # SPRACHE
            # =========================================================

            is_de = (
                getattr(
                    self,
                    "LANG",
                    "de"
                ).lower() == "de"
            )

            # =========================================================
            # GRID CONTAINER
            # =========================================================

            grid_container = getattr(
                self,
                "grid_container",
                None
            )

            if grid_container is None:
                raise RuntimeError(
                    "self.grid_container wurde vor "
                    "setup_grid_buttons() nicht erstellt."
                )

            grid_layout = getattr(
                self,
                "layout_grid_buttons",
                None
            )

            if grid_layout is None:
                raise RuntimeError(
                    "self.layout_grid_buttons wurde vor "
                    "setup_grid_buttons() nicht erstellt."
                )

            ui_debug(
                f"[GRID SETUP] Container vorhanden: "
                f"{grid_container}",
                flush=True
            )

            ui_debug(
                f"[GRID SETUP] Layout vorhanden: "
                f"{grid_layout}",
                flush=True
            )

            # =========================================================
            # ALTE BUTTONS ENTFERNEN
            # =========================================================

            ui_debug(
                "[GRID SETUP] Entferne alte Buttons...",
                flush=True
            )

            while grid_layout.count():

                item = grid_layout.takeAt(0)

                widget = item.widget()

                if widget is not None:

                    try:
                        widget.deleteLater()
                    except Exception:
                        pass

            grid_layout.setHorizontalSpacing(6)
            grid_layout.setVerticalSpacing(6)
            grid_layout.setContentsMargins(8, 16, 8, 8)

            # =========================================================
            # BUTTON CALLBACKS
            # =========================================================

            def callback_patch_create():
                ui_debug("[GRID CALLBACK] patch_create START", flush=True)
                return self._choose_patch_create_mode()

            def callback_patch_renew():
                return self._choose_patch_create_mode(renewal=True)

            def callback_patch_check():

                ui_debug(
                    "",
                    flush=True
                )

                ui_debug(
                    "==================================================",
                    flush=True
                )

                ui_debug(
                    "[PATCH CHECK BUTTON] CLICK EMPFANGEN",
                    flush=True
                )

                ui_debug(
                    "[PATCH CHECK BUTTON] self.check_patch =",
                    getattr(
                        self,
                        "check_patch",
                        None
                    ),
                    flush=True
                )

                ui_debug(
                    "[PATCH CHECK BUTTON] info_text =",
                    getattr(
                        self,
                        "info_text",
                        None
                    ),
                    flush=True
                )

                ui_debug(
                    "[PATCH CHECK BUTTON] progress_bar =",
                    getattr(
                        self,
                        "progress_bar",
                        None
                    ),
                    flush=True
                )

                try:

                    if hasattr(
                        self,
                        "append_info"
                    ):

                        self.append_info(
                            self.info_text,
                            _layout_rest_text(self, "check_clicked_direct"),
                            "info"
                        )

                except Exception as exc:

                    print(
                        "[PATCH CHECK BUTTON] "
                        "append_info Fehler:",
                        repr(exc),
                        flush=True
                    )

                # -----------------------------------------------------
                # check_patch existiert?
                # -----------------------------------------------------

                check_function = getattr(
                    self,
                    "check_patch",
                    None
                )

                if not callable(
                    check_function
                ):

                    print(
                        "[PATCH CHECK BUTTON] "
                        "FEHLER: self.check_patch ist "
                        "nicht aufrufbar!",
                        flush=True
                    )

                    try:

                        self.append_info(
                            self.info_text,
                            _layout_rest_text(self, "check_unavailable_direct"),
                            "error"
                        )

                    except Exception:
                        pass

                    return False

                # -----------------------------------------------------
                # Progress Callback
                # -----------------------------------------------------

                progress_callback = None

                try:

                    if getattr(
                        self,
                        "progress_bar",
                        None
                    ) is not None:

                        progress_callback = (
                            self.progress_bar.setValue
                        )

                except Exception:
                    progress_callback = None

                # -----------------------------------------------------
                # check_patch aufrufen
                # -----------------------------------------------------

                ui_debug(
                    "[PATCH CHECK BUTTON] "
                    "Rufe self.check_patch() auf...",
                    flush=True
                )

                try:

                    result = check_function(
                        self.info_text,
                        progress_callback
                    )

                    ui_debug(
                        "[PATCH CHECK BUTTON] "
                        f"check_patch() Ergebnis: {result!r}",
                        flush=True
                    )

                    ui_debug(
                        "==================================================",
                        flush=True
                    )

                    return result

                except Exception as exc:

                    print(
                        "[PATCH CHECK BUTTON] "
                        "check_patch() EXCEPTION:",
                        repr(exc),
                        flush=True
                    )

                    import traceback

                    traceback.print_exc()

                    try:

                        self.append_info(
                            self.info_text,
                            (
                                _layout_rest_text(self, "check_start_error_direct", error=exc)
                            ),
                            "error"
                        )

                    except Exception:
                        pass

                    return False

            def callback_patch_apply():

                ui_debug(
                    "[GRID CALLBACK] patch_apply START",
                    flush=True
                )

                try:
                    if self.progress_bar:
                        self.progress_bar.setValue(0)
                except Exception:
                    pass

                try:
                    return self.apply_patch(
                        self.info_text,
                        self.progress_bar.setValue
                    )
                except Exception as exc:
                    try:
                        self.append_info(
                            self.info_text,
                            _layout_rest_text(self, "apply_error_direct", error=exc),
                            "error",
                        )
                    except Exception:
                        pass
                    QMessageBox.critical(
                        self,
                        _layout_rest_text(self, "apply_error_title_direct"),
                        _layout_rest_text(self, "apply_error_dialog_direct", error=exc),
                    )
                    return False

            def callback_patch_zip():

                ui_debug(
                    "[GRID CALLBACK] patch_zip START",
                    flush=True
                )

                return self.zip_patch(
                    self.info_text,
                    self.progress_bar.setValue
                )

            def callback_backup_old():

                ui_debug(
                    "[GRID CALLBACK] backup_old START",
                    flush=True
                )

                if self._published_patch_path() is None:
                    return
                return backup_old_patch(
                    self,
                    make_backup=True,
                    info_widget=self.info_text,
                    progress_callback=self.progress_bar.setValue
                )

            def callback_clean_folder():
                from patch_operations import guarded_cleanup
                return guarded_cleanup(self, confirm_clean_folder)

            def confirm_clean_folder():

                ui_debug(
                    "[GRID CALLBACK] clean_folder START",
                    flush=True
                )

                is_de = str(getattr(self, "LANG", "de")).lower().startswith("de")
                confirm = QMessageBox(self)
                confirm.setIcon(QMessageBox.Icon.Warning)
                confirm.setWindowTitle(
                    _layout_rest_text(self, "clear_title")
                )
                from patch_automation_text import message
                from paths import APP_PATHS
                confirm.setText(message(self.LANG, "cleanup_scope"))
                confirm.setInformativeText(str(APP_PATHS.output_dir))
                confirm.setStandardButtons(
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
                )
                confirm.setDefaultButton(QMessageBox.StandardButton.No)
                confirm.button(QMessageBox.StandardButton.Yes).setText(_layout_rest_text(self, "yes"))
                confirm.button(QMessageBox.StandardButton.No).setText(_layout_rest_text(self, "no"))
                answer = confirm.exec()
                if answer != QMessageBox.StandardButton.Yes:
                    try:
                        self.append_info(
                            self.info_text,
                            _layout_rest_text(self, "clean_cancel_direct"),
                            "warning",
                        )
                    except Exception:
                        pass
                    return False

                try:
                    return clean_patch_folder(
                        self,
                        self.info_text,
                        self.progress_bar.setValue,
                        clear_streamboard=True
                    )
                except Exception as exc:
                    try:
                        self.append_info(
                            self.info_text,
                            _layout_rest_text(self, "clean_error_direct", error=exc),
                            "error",
                        )
                    except Exception:
                        pass
                    QMessageBox.critical(
                        self,
                        _layout_rest_text(self, "clean_error_title_direct"),
                        _layout_rest_text(self, "clean_error_dialog_direct", error=exc),
                    )
                    return False

            def callback_change_old_dir():

                ui_debug(
                    "[GRID CALLBACK] change_old_dir START",
                    flush=True
                )

                return self.change_old_patch_dir(
                    self.info_text,
                    self.progress_bar.setValue
                )

            def callback_emu_revision():
                ui_debug(
                    "[GRID CALLBACK] oscam_emu_revision START",
                    flush=True
                )
                return self.checkout_emu_revision()

            def callback_exit():

                ui_debug(
                    "[GRID CALLBACK] exit START",
                    flush=True
                )

                return self.close_with_confirm()

            # =========================================================
            # ACTION-LISTE
            # =========================================================

            grid_actions = [

                (
                    "patch_create",
                    callback_patch_create,
                    _LAYOUT_ACTION_TOOLTIPS["patch_create"]["de"],
                    _LAYOUT_ACTION_TOOLTIPS["patch_create"]["en"],
                ),

                (
                    "patch_renew",
                    callback_patch_renew,
                    "",
                    "",
                ),

                (
                    "patch_check",
                    callback_patch_check,
                    "Prüft, ob der Patch sauber auf den Quellcode anwendbar ist",
                    "Checks if the patch can be applied cleanly",
                ),

                (
                    "patch_apply",
                    callback_patch_apply,
                    "Wendet den Patch permanent auf die OSCam-Sourcen an",
                    "Applies the patch permanently to OSCam sources",
                ),

                (
                    "patch_zip",
                    callback_patch_zip,
                    "Packt alle Patch-Dateien in ein ZIP-Archiv",
                    "Compresses all patch files into a ZIP archive",
                ),

                (
                    "backup_old",
                    callback_backup_old,
                    "",
                    "",
                ),

                (
                    "clean_folder",
                    callback_clean_folder,
                    "Löscht temporäre Dateien im Patch-Verzeichnis",
                    "Deletes temporary files in patch directory",
                ),

                (
                    "change_old_dir",
                    callback_change_old_dir,
                    "Wählt ein anderes Verzeichnis für alte Patches aus",
                    "Selects a different directory for old patches",
                ),

                (
                    "exit",
                    callback_exit,
                    "Beendet das Programm sicher",
                    "Exit the program safely",
                ),
            ]

            # =========================================================
            # BUTTON-SPEICHER
            # =========================================================

            self.buttons = {}

            if not hasattr(
                self,
                "all_buttons"
            ):
                self.all_buttons = []

            cols = 10

            btn_color = "#1E90FF"

            # =========================================================
            # BUTTONS ERZEUGEN
            # =========================================================

            for idx, (
                key,
                func,
                tt_de,
                tt_en
            ) in enumerate(
                grid_actions
            ):

                button_text = self.get_t(
                    key,
                    key
                )

                # -----------------------------------------------------
                # Sonderfall clean_folder
                # -----------------------------------------------------

                if key == "clean_folder":

                    if (
                        button_text == "clean_folder"
                        or
                        button_text.strip()
                        == "Patch-Ordner"
                    ):

                        button_text = (
                            _layout_rest_text(self, "clear_folder")
                        )

                ui_debug(
                    f"[GRID] Erzeuge {key}: "
                    f"{button_text!r}",
                    flush=True
                )

                # -----------------------------------------------------
                # CALLBACK-WRAPPER
                #
                # Wichtig:
                # Kein Lambda.
                # Kein verschachteltes [-1].
                # -----------------------------------------------------

                def grid_callback(
                    checked=False,
                    f=func,
                    k=key
                ):

                    ui_debug(
                        "",
                        flush=True
                    )

                    ui_debug(
                        "--------------------------------------------------",
                        flush=True
                    )

                    ui_debug(
                        f"[GRID SIGNAL] clicked: {k}",
                        flush=True
                    )

                    ui_debug(
                        f"[GRID SIGNAL] checked: {checked}",
                        flush=True
                    )

                    ui_debug(
                        f"[GRID SIGNAL] callback: {f}",
                        flush=True
                    )

                    try:

                        result = self._run_grid_action(
                            k,
                            f
                        )

                        ui_debug(
                            f"[GRID SIGNAL] "
                            f"{k} Ergebnis: {result!r}",
                            flush=True
                        )

                        return result

                    except Exception as exc:

                        print(
                            f"[GRID SIGNAL] "
                            f"{k} EXCEPTION:",
                            repr(exc),
                            flush=True
                        )

                        import traceback

                        traceback.print_exc()

                        return False

                # -----------------------------------------------------
                # BUTTON ERZEUGEN
                # -----------------------------------------------------

                ui_debug(
                    f"[GRID] create_action_button("
                    f"{key})...",
                    flush=True
                )

                btn = self.create_action_button(
                    parent=grid_container,
                    text=button_text,
                    color=btn_color,
                    fg="white",
                    callback=grid_callback,
                    all_buttons_list=self.all_buttons,
                    min_height=46,
                    radius=self.BUTTON_RADIUS,
                    action_key=key,
                )

                # -----------------------------------------------------
                # BUTTON VALIDIEREN
                # -----------------------------------------------------

                if btn is None:

                    print(
                        f"[GRID ERROR] "
                        f"create_action_button({key}) "
                        f"gab None zurück!",
                        flush=True
                    )

                    continue

                ui_debug(
                    f"[GRID] Button Objekt: "
                    f"{btn!r}",
                    flush=True
                )

                ui_debug(
                    f"[GRID] enabled={btn.isEnabled()} "
                    f"visible={btn.isVisible()}",
                    flush=True
                )

                # =====================================================
                # SPEZIALBEHANDLUNG PATCH CHECK
                # =====================================================

                if key == "patch_check" and ui_debug_enabled():

                    print(
                        "[PATCH CHECK] QPushButton wurde erzeugt",
                        flush=True
                    )

                    print(
                        "[PATCH CHECK] objectName:",
                        btn.objectName(),
                        flush=True
                    )

                    print(
                        "[PATCH CHECK] enabled:",
                        btn.isEnabled(),
                        flush=True
                    )

                    print(
                        "[PATCH CHECK] visible:",
                        btn.isVisible(),
                        flush=True
                    )

                    print(
                        "[PATCH CHECK] signalsBlocked:",
                        btn.signalsBlocked(),
                        flush=True
                    )

                    # -------------------------------------------------
                    # DIREKTER SIGNAL-TEST
                    # -------------------------------------------------

                    def patch_check_direct_signal(
                        checked=False
                    ):

                        print(
                            "",
                            flush=True
                        )

                        print(
                            "##################################################",
                            flush=True
                        )

                        print(
                            "[PATCH CHECK DIRECT] "
                            "Qt clicked SIGNAL EMPFANGEN!",
                            flush=True
                        )

                        print(
                            f"[PATCH CHECK DIRECT] checked={checked}",
                            flush=True
                        )

                        print(
                            "##################################################",
                            flush=True
                        )

                    btn.clicked.connect(
                        patch_check_direct_signal
                    )

                    print(
                        "[PATCH CHECK] "
                        "Direktes clicked-Signal verbunden.",
                        flush=True
                    )

                # =====================================================
                # BUTTON-EIGENSCHAFTEN
                # =====================================================

                btn.setProperty(
                    "text_key",
                    key
                )

                btn.setProperty(
                    "full_text",
                    button_text
                )

                btn.setText(
                    button_text
                )

                btn.setSizePolicy(
                    QSizePolicy.Policy.Preferred,
                    QSizePolicy.Policy.Fixed
                )

                btn.setMinimumWidth(0)

                btn.setMinimumHeight(
                    30
                )

                btn.setMaximumHeight(
                    40
                )

                # =====================================================
                # TOOLTIP
                # =====================================================

                btn._layout_action_tooltip_data = (
                    key, tt_de, tt_en
                )
                btn.setToolTip(
                    _layout_action_tooltip(self, key, tt_de, tt_en)
                )

                # =====================================================
                # STYLE
                # =====================================================

                btn.setStyleSheet(
                    btn.styleSheet()
                    +
                    f"""
                    QPushButton {{
                        padding: 8px 10px;
                        text-align: center;
                        border: 1px solid #2d7185;
                        border-radius: 9px;
                        font-weight: 700;
                        min-height: 30px;
                    }}
                    QPushButton:hover {{
                        border: 1px solid #35e6ff;
                        color: #ffffff;
                    }}
                    QPushButton:pressed {{
                        padding-top: 10px;
                        background-color: #123b49;
                    }}

                    QToolTip {{
                    background-color: #202833;
                    color: #EAF6FF;
                    border: 1px solid #00B8D4;
                    border-radius: 4px;
                    padding: 5px;
                    font-size: 10pt;
                    font-weight: bold;
                }}
                                    """
                )

                # =====================================================
                # GRID POSITION
                # =====================================================

                row, col = divmod(
                    idx,
                    cols
                )

                grid_layout.addWidget(
                    btn,
                    row,
                    col
                )

                # =====================================================
                # BUTTON SPEICHERN
                # =====================================================

                self.buttons[
                    key
                ] = btn

                ui_debug(
                    f"[GRID] Button fertig: "
                    f"{key} -> {btn.text()!r}",
                    flush=True
                )

            # =========================================================
            # SPALTEN-STRETCH
            # =========================================================

            for i in range(cols):

                grid_layout.setColumnStretch(
                    i,
                    0
                )

            # Bei schmalen Fenstern weniger Spalten, bei breiten mehr.
            self._patch_grid_reflow = ResponsiveGridReflow(
                grid_container, grid_layout, min_item_width=360, parent=self
            )

            # =========================================================
            # TEXT ANPASSEN
            # =========================================================

            self._schedule_button_fit()

            # =========================================================
            # ABSCHLUSS
            # =========================================================

            ui_debug(
                "[GRID SETUP] "
                f"{len(self.buttons)} Buttons erstellt.",
                flush=True
            )

            ui_debug(
                "[GRID SETUP] "
                "Patch-Check Button:",
                self.buttons.get(
                    "patch_check"
                ),
                flush=True
            )

            ui_debug(
                "[GRID SETUP] setup_grid_buttons() ENDE",
                flush=True
            )

