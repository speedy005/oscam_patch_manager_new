"""Extracted GUI methods for the OSCam Patch Manager.

This module contains a focused mixin. Runtime dependencies and shared helpers
are imported from gui_support to keep behavior consistent across modules.
"""
from PyQt6.QtCore import QThread, Qt, pyqtSignal

from gui_shutdown import closing, when_idle, start_owned
from ui_components import ui_debug
from gui_support import *  # noqa: F401,F403 - legacy GUI methods use shared names via globals()




_GUI_ACTION_TEXTS = {'de': {'enabled': 'aktiviert',
        'disabled': 'deaktiviert',
        'stats_title': 'Stats-Einstellung',
        'stats_detail': 'Anonyme Nutzungsstatistik ist jetzt {status}.\n'
                        '\n'
                        'Die Einstellung wird gespeichert und beim nächsten Start beibehalten.',
        'stats_error': 'Stats-Einstellung konnte nicht gespeichert werden: {error}',
        'other_workdir': 'Anderen Arbeitsordner auswählen …',
        'select_workdir': 'Arbeitsordner auswählen',
        'missing_method': "Fehler: Methode '{method}' fehlt!",
        'revision_available': 'Update verfügbar!',
        'revision_banner': '🚀 OSCam-Update verfügbar!',
        'build_today': '🛠️ Was bauen wir heute?',
        'admin_title': 'Administratorrechte erforderlich',
        'admin_question': 'Für das Update fehlen Schreibrechte. Soll das Programm mit '
                          'Administratorrechten neu starten und das Update automatisch fortsetzen?',
        'admin_yes': 'Ja',
        'admin_no': 'Nein',
        'config_error_title': 'Konfigurationsfehler',
        'config_error_detail': 'Das Update wurde aus Sicherheitsgründen nicht gestartet.\n'
                               '\n'
                               'Die drei Ordner aus config.json konnten nicht sicher ermittelt '
                               'werden.\n'
                               '\n'
                               'Details: {error}',
        'update_completed': 'Update erfolgreich abgeschlossen.',
        'update_success_title': 'Update erfolgreich',
        'update_restart_question': 'Das Projekt wurde aktualisiert.\n'
                                   '\n'
                                   'Lokale Konfigurationen und geschützte Ordner wurden erhalten.\n'
                                   '\n'
                                   'Programm jetzt neu starten?',
        'restart_yes': 'Ja',
        'restart_no': 'Nein',
        'restart_process_exit': 'Der neue Prozess wurde sofort beendet (Exit-Code {code}).',
        'restart_failed_title': 'Neustart fehlgeschlagen',
        'restart_failed_detail': 'Die aktualisierte Anwendung konnte nicht neu gestartet werden:\n'
                                 '{error}',
        'update_failed_log': '❌ [{timestamp}] Update fehlgeschlagen: {error}',
        'rollback_start': '↩️ [{timestamp}] Rollback wird ausgeführt...',
        'update_failed_detail': 'Update fehlgeschlagen:\n{error}',
        'rollback_incomplete_detail': '\n'
                                      '\n'
                                      'Rollback nicht vollständig!\n'
                                      'Rollback-Backup:\n'
                                      '{backup_dir}\n'
                                      '\n',
        'rollback_incomplete_log': '⚠️ [{timestamp}] Rollback unvollständig. Backup prüfen: '
                                   '{backup_dir}',
        'rollback_restored': '\n\nDie geänderten Dateien wurden wiederhergestellt.',
        'rollback_completed': '✅ [{timestamp}] Rollback abgeschlossen.',
        'update_error_title': 'Update-Fehler',
        'progress_download': 'GitHub wird heruntergeladen...',
        'progress_zip_check': 'Download abgeschlossen. ZIP wird geprüft...',
        'progress_files_found': '{count} Update-Dateien gefunden.',
        'progress_backup_start': 'Rollback-Backup wird erstellt...',
        'progress_backup_done': 'Rollback-Backup abgeschlossen.',
        'progress_replace': 'Projektdateien werden ersetzt...',
        'progress_install_file': 'Installiere Datei {current}/{total}',
        'config_invalid_object': 'config.json enthält kein gültiges JSON-Objekt.',
        'config_missing_value': "Der Konfigurationswert '{config_key}' fehlt.",
        'config_project_folder': "Der Ordner '{config_key}' verweist auf das gesamte Projekt.",
        'config_parent_folder': "Der Ordner '{config_key}' ist ein übergeordneter Projektordner: "
                                '{custom_path}',
        'config_overlapping_folders': 'Die konfigurierten Ordner überschneiden sich: {custom_path} '
                                      'und {existing_path}',
        'config_distinct_folders': 'Die drei konfigurierten Ordner müssen eindeutig sein.',
        'backup_validation_failed': 'Backup-Prüfung fehlgeschlagen: {bad_file}',
        'backup_config_missing': 'config.json fehlt im Backup. Das bisherige Backup bleibt '
                                 'erhalten.',
        'backup_github_config_missing': 'github_upload_config.json fehlt im Backup. Das bisherige '
                                        'Backup bleibt erhalten.',
        'backup_error_title': 'Backup-Fehler',
        'backup_error_detail': 'Das Backup konnte nicht sicher erstellt werden:\n'
                               '{backup_error}\n'
                               '\n'
                               'Das Update wurde nicht gestartet. Ein eventuell vorhandenes '
                               'backup.zip wurde nicht absichtlich durch ein unvollständiges '
                               'Archiv ersetzt.',
        'archive_empty': 'Das GitHub-Archiv ist leer.',
        'archive_invalid_structure': 'Ungültige Archivstruktur.',
        'archive_unsafe_path': 'Unsicherer Dateipfad im Update: {member}',
        'archive_invalid_path': 'Ungültiger Dateipfad im Update: {member}',
        'archive_outside_project': 'Datei liegt außerhalb des Projektordners: {target}',
        'archive_target_not_file': 'Zielpfad ist keine Datei: {target}',
        'archive_no_project_files': 'Keine aktualisierbaren Projektdateien gefunden.',
        'install_file_failed': 'Datei konnte nicht installiert werden: {target}',
        'offer_update_title': 'Update',
        'offer_update_question': 'Update {latest_version} verfügbar. Jetzt installieren?',
        'command_starting': '🚀 Starte...',
        'command_no_details': 'Der Befehl hat keine weiteren Fehlerdetails ausgegeben.',
        'command_not_found': '❌ Programm/Befehl nicht gefunden: {error}',
        'command_system_error': '❌ Systemfehler beim Ausführen des Befehls: {error}',
        'folder_select': 'Ordner auswählen...',
        'folder_updating': 'Pfade aktualisieren...',
        'folder_changed': '✅ Ordner geändert: {new_dir}',
        'action_saved': 'Gespeichert!',
        'action_cancelled_log': 'ℹ️ Abgebrochen',
        'action_cancelled': 'Abgebrochen',
        'check_updates': 'Prüfe auf Updates...',
        'check_update_available': 'Update verfügbar!',
        'check_up_to_date': '✅ v{current_str} aktuell 100%',
        'action_error': 'Fehler',
        'exit_title': 'Programm beenden',
        'exit_question': 'Möchtest du den OSCam Patch Manager wirklich beenden?',
        'start_update_log': 'Update starten …',
        'folder_change_error': '❌ Fehler: {error}',
        'github_version_log': 'Verfügbare GitHub-Version: v{version}',
        'github_version_error_log': '❌ Fehler beim Abrufen der GitHub-Version: {error}'},
 'en': {'enabled': 'enabled',
        'disabled': 'disabled',
        'stats_title': 'Stats Settings',
        'stats_detail': 'Anonymous usage statistics are now {status}.\n'
                        '\n'
                        'This setting is saved and kept for the next launch.',
        'stats_error': 'Could not save statistics settings: {error}',
        'other_workdir': 'Select another working directory …',
        'select_workdir': 'Select working directory',
        'missing_method': "Error: Method '{method}' is missing!",
        'revision_available': 'Update available!',
        'revision_banner': '🚀 OSCam update available!',
        'build_today': '🛠️ What are we building today?',
        'admin_title': 'Administrator privileges required',
        'admin_question': 'The update requires write access. Restart the application with '
                          'administrator privileges and continue automatically?',
        'admin_yes': 'Yes',
        'admin_no': 'No',
        'config_error_title': 'Configuration error',
        'config_error_detail': 'The update was not started for safety reasons.\n'
                               '\n'
                               'The three directories in config.json could not be determined '
                               'safely.\n'
                               '\n'
                               'Details: {error}',
        'update_completed': 'Update completed successfully.',
        'update_success_title': 'Update successful',
        'update_restart_question': 'The project has been updated.\n'
                                   '\n'
                                   'Local configurations and protected folders were preserved.\n'
                                   '\n'
                                   'Restart the application now?',
        'restart_yes': 'Yes',
        'restart_no': 'No',
        'restart_process_exit': 'The new process terminated immediately (exit code {code}).',
        'restart_failed_title': 'Restart failed',
        'restart_failed_detail': 'The updated application could not be restarted:\n{error}',
        'update_failed_log': '❌ [{timestamp}] Update failed: {error}',
        'rollback_start': '↩️ [{timestamp}] Rolling back...',
        'update_failed_detail': 'Update failed:\n{error}',
        'rollback_incomplete_detail': '\n'
                                      '\n'
                                      'Rollback incomplete!\n'
                                      'Rollback backup:\n'
                                      '{backup_dir}\n'
                                      '\n',
        'rollback_incomplete_log': '⚠️ [{timestamp}] Rollback incomplete. Check backup: '
                                   '{backup_dir}',
        'rollback_restored': '\n\nThe modified files have been restored.',
        'rollback_completed': '✅ [{timestamp}] Rollback completed.',
        'update_error_title': 'Update error',
        'progress_download': 'Downloading from GitHub...',
        'progress_zip_check': 'Download completed. Checking ZIP...',
        'progress_files_found': '{count} update files found.',
        'progress_backup_start': 'Creating rollback backup...',
        'progress_backup_done': 'Rollback backup completed.',
        'progress_replace': 'Replacing project files...',
        'progress_install_file': 'Installing file {current}/{total}',
        'config_invalid_object': 'config.json does not contain a valid JSON object.',
        'config_missing_value': "The configuration value '{config_key}' is missing.",
        'config_project_folder': "The folder '{config_key}' points to the entire project.",
        'config_parent_folder': "The folder '{config_key}' is a parent folder of the project: "
                                '{custom_path}',
        'config_overlapping_folders': 'The configured folders overlap: {custom_path} and '
                                      '{existing_path}',
        'config_distinct_folders': 'The three configured folders must be distinct.',
        'backup_validation_failed': 'Backup validation failed: {bad_file}',
        'backup_config_missing': 'config.json is missing from the backup. The previous backup is '
                                 'retained.',
        'backup_github_config_missing': 'github_upload_config.json is missing from the backup. The '
                                        'previous backup is retained.',
        'backup_error_title': 'Backup error',
        'backup_error_detail': 'The backup could not be created safely:\n'
                               '{backup_error}\n'
                               '\n'
                               'The update was not started. Any existing backup.zip was not '
                               'intentionally replaced with an incomplete archive.',
        'archive_empty': 'The GitHub archive is empty.',
        'archive_invalid_structure': 'Invalid archive structure.',
        'archive_unsafe_path': 'Unsafe file path in update: {member}',
        'archive_invalid_path': 'Invalid file path in update: {member}',
        'archive_outside_project': 'File is outside the project folder: {target}',
        'archive_target_not_file': 'Target path is not a file: {target}',
        'archive_no_project_files': 'No updatable project files found.',
        'install_file_failed': 'File could not be installed: {target}',
        'offer_update_title': 'Update Available',
        'offer_update_question': 'Update {latest_version} available. Install now?',
        'command_starting': '🚀 Starting...',
        'command_no_details': 'The command did not provide additional error details.',
        'command_not_found': '❌ Program/command not found: {error}',
        'command_system_error': '❌ System error while running command: {error}',
        'folder_select': 'Select folder...',
        'folder_updating': 'Updating paths...',
        'folder_changed': '✅ Folder changed: {new_dir}',
        'action_saved': 'Saved!',
        'action_cancelled_log': 'ℹ️ Cancelled',
        'action_cancelled': 'Cancelled',
        'check_updates': 'Checking for updates...',
        'check_update_available': 'Update available!',
        'check_up_to_date': '✅ v{current_str} up-to-date 100%',
        'action_error': 'Error',
        'exit_title': 'Exit',
        'exit_question': 'Do you really want to exit?',
        'start_update_log': 'Starting update …',
        'folder_change_error': '❌ Error: {error}',
        'github_version_log': 'Available GitHub version: v{version}',
        'github_version_error_log': '❌ Error retrieving GitHub version: {error}'},
 'it': {'enabled': 'attivate',
        'disabled': 'disattivate',
        'stats_title': 'Impostazioni statistiche',
        'stats_detail': 'Le statistiche anonime di utilizzo sono ora {status}.\n'
                        '\n'
                        "L'impostazione viene salvata e mantenuta al prossimo avvio.",
        'stats_error': 'Impossibile salvare le impostazioni delle statistiche: {error}',
        'other_workdir': "Seleziona un'altra cartella di lavoro …",
        'select_workdir': 'Seleziona cartella di lavoro',
        'missing_method': "Errore: manca il metodo '{method}'!",
        'revision_available': 'Aggiornamento disponibile!',
        'revision_banner': '🚀 Aggiornamento OSCam disponibile!',
        'build_today': '🛠️ Cosa compiliamo oggi?',
        'admin_title': 'Privilegi di amministratore necessari',
        'admin_question': "L'aggiornamento richiede permessi di scrittura. Riavviare "
                          "l'applicazione con privilegi di amministratore e continuare "
                          'automaticamente?',
        'admin_yes': 'Sì',
        'admin_no': 'No',
        'config_error_title': 'Errore di configurazione',
        'config_error_detail': "L'aggiornamento non è stato avviato per motivi di sicurezza.\n"
                               '\n'
                               'Non è stato possibile identificare in modo sicuro le tre cartelle '
                               'in config.json.\n'
                               '\n'
                               'Dettagli: {error}',
        'update_completed': 'Aggiornamento completato con successo.',
        'update_success_title': 'Aggiornamento riuscito',
        'update_restart_question': 'Il progetto è stato aggiornato.\n'
                                   '\n'
                                   'Le configurazioni locali e le cartelle protette sono state '
                                   'conservate.\n'
                                   '\n'
                                   "Riavviare l'applicazione adesso?",
        'restart_yes': 'Sì',
        'restart_no': 'No',
        'restart_process_exit': 'Il nuovo processo è terminato immediatamente (codice di uscita '
                                '{code}).',
        'restart_failed_title': 'Riavvio non riuscito',
        'restart_failed_detail': "Impossibile riavviare l'applicazione aggiornata:\n{error}",
        'update_failed_log': '❌ [{timestamp}] Aggiornamento non riuscito: {error}',
        'rollback_start': '↩️ [{timestamp}] Ripristino in corso...',
        'update_failed_detail': 'Aggiornamento non riuscito:\n{error}',
        'rollback_incomplete_detail': '\n'
                                      '\n'
                                      'Ripristino incompleto!\n'
                                      'Backup di ripristino:\n'
                                      '{backup_dir}\n'
                                      '\n',
        'rollback_incomplete_log': '⚠️ [{timestamp}] Ripristino incompleto. Controllare il backup: '
                                   '{backup_dir}',
        'rollback_restored': '\n\nI file modificati sono stati ripristinati.',
        'rollback_completed': '✅ [{timestamp}] Ripristino completato.',
        'update_error_title': 'Errore di aggiornamento',
        'progress_download': 'Download da GitHub in corso...',
        'progress_zip_check': 'Download completato. Verifica ZIP in corso...',
        'progress_files_found': 'File di aggiornamento trovati: {count}.',
        'progress_backup_start': 'Creazione del backup di ripristino...',
        'progress_backup_done': 'Backup di ripristino completato.',
        'progress_replace': 'Sostituzione dei file del progetto...',
        'progress_install_file': 'Installazione del file {current}/{total}',
        'config_invalid_object': 'config.json non contiene un oggetto JSON valido.',
        'config_missing_value': "Manca il valore di configurazione '{config_key}'.",
        'config_project_folder': "La cartella '{config_key}' punta all'intero progetto.",
        'config_parent_folder': "La cartella '{config_key}' è una cartella superiore del progetto: "
                                '{custom_path}',
        'config_overlapping_folders': 'Le cartelle configurate si sovrappongono: {custom_path} e '
                                      '{existing_path}',
        'config_distinct_folders': 'Le tre cartelle configurate devono essere distinte.',
        'backup_validation_failed': 'Verifica del backup non riuscita: {bad_file}',
        'backup_config_missing': 'config.json manca nel backup. Il backup precedente viene '
                                 'conservato.',
        'backup_github_config_missing': 'github_upload_config.json manca nel backup. Il backup '
                                        'precedente viene conservato.',
        'backup_error_title': 'Errore di backup',
        'backup_error_detail': 'Impossibile creare il backup in modo sicuro:\n'
                               '{backup_error}\n'
                               '\n'
                               "L'aggiornamento non è stato avviato. Un eventuale backup.zip "
                               'esistente non è stato sostituito intenzionalmente con un archivio '
                               'incompleto.',
        'archive_empty': "L'archivio GitHub è vuoto.",
        'archive_invalid_structure': "Struttura dell'archivio non valida.",
        'archive_unsafe_path': "Percorso file non sicuro nell'aggiornamento: {member}",
        'archive_invalid_path': "Percorso file non valido nell'aggiornamento: {member}",
        'archive_outside_project': 'Il file si trova fuori dalla cartella del progetto: {target}',
        'archive_target_not_file': 'Il percorso di destinazione non è un file: {target}',
        'archive_no_project_files': 'Nessun file di progetto aggiornabile trovato.',
        'install_file_failed': 'Impossibile installare il file: {target}',
        'offer_update_title': 'Aggiornamento disponibile',
        'offer_update_question': 'Aggiornamento {latest_version} disponibile. Installare ora?',
        'command_starting': '🚀 Avvio...',
        'command_no_details': "Il comando non ha fornito ulteriori dettagli sull'errore.",
        'command_not_found': '❌ Programma/comando non trovato: {error}',
        'command_system_error': "❌ Errore di sistema durante l'esecuzione del comando: {error}",
        'folder_select': 'Seleziona cartella...',
        'folder_updating': 'Aggiornamento dei percorsi...',
        'folder_changed': '✅ Cartella modificata: {new_dir}',
        'action_saved': 'Salvato!',
        'action_cancelled_log': 'ℹ️ Annullato',
        'action_cancelled': 'Annullato',
        'check_updates': 'Ricerca aggiornamenti...',
        'check_update_available': 'Aggiornamento disponibile!',
        'check_up_to_date': '✅ v{current_str} aggiornata al 100%',
        'action_error': 'Errore',
        'exit_title': 'Esci dal programma',
        'exit_question': 'Vuoi davvero uscire da OSCam Patch Manager?',
        'start_update_log': 'Avvio aggiornamento …',
        'folder_change_error': '❌ Errore: {error}',
        'github_version_log': 'Versione GitHub disponibile: v{version}',
        'github_version_error_log': '❌ Errore durante il recupero della versione GitHub: {error}'},
 'gr': {'enabled': 'ενεργοποιημένα',
        'disabled': 'απενεργοποιημένα',
        'stats_title': 'Ρυθμίσεις στατιστικών',
        'stats_detail': 'Τα ανώνυμα στατιστικά χρήσης είναι τώρα {status}.\n'
                        '\n'
                        'Η ρύθμιση αποθηκεύεται και διατηρείται στην επόμενη εκκίνηση.',
        'stats_error': 'Αποτυχία αποθήκευσης ρυθμίσεων στατιστικών: {error}',
        'other_workdir': 'Επιλογή άλλου φακέλου εργασίας …',
        'select_workdir': 'Επιλογή φακέλου εργασίας',
        'missing_method': "Σφάλμα: λείπει η μέθοδος '{method}'!",
        'revision_available': 'Διαθέσιμη ενημέρωση!',
        'revision_banner': '🚀 Διαθέσιμη ενημέρωση OSCam!',
        'build_today': '🛠️ Τι θα μεταγλωττίσουμε σήμερα;',
        'admin_title': 'Απαιτούνται δικαιώματα διαχειριστή',
        'admin_question': 'Η ενημέρωση απαιτεί δικαιώματα εγγραφής. Να γίνει επανεκκίνηση της '
                          'εφαρμογής με δικαιώματα διαχειριστή και αυτόματη συνέχιση;',
        'admin_yes': 'Ναι',
        'admin_no': 'Όχι',
        'config_error_title': 'Σφάλμα διαμόρφωσης',
        'config_error_detail': 'Η ενημέρωση δεν ξεκίνησε για λόγους ασφαλείας.\n'
                               '\n'
                               'Δεν ήταν δυνατός ο ασφαλής προσδιορισμός των τριών φακέλων στο '
                               'config.json.\n'
                               '\n'
                               'Λεπτομέρειες: {error}',
        'update_completed': 'Η ενημέρωση ολοκληρώθηκε επιτυχώς.',
        'update_success_title': 'Επιτυχής ενημέρωση',
        'update_restart_question': 'Το έργο ενημερώθηκε.\n'
                                   '\n'
                                   'Οι τοπικές ρυθμίσεις και οι προστατευμένοι φάκελοι '
                                   'διατηρήθηκαν.\n'
                                   '\n'
                                   'Να γίνει τώρα επανεκκίνηση της εφαρμογής;',
        'restart_yes': 'Ναι',
        'restart_no': 'Όχι',
        'restart_process_exit': 'Η νέα διεργασία τερματίστηκε αμέσως (κωδικός εξόδου {code}).',
        'restart_failed_title': 'Αποτυχία επανεκκίνησης',
        'restart_failed_detail': 'Δεν ήταν δυνατή η επανεκκίνηση της ενημερωμένης εφαρμογής:\n'
                                 '{error}',
        'update_failed_log': '❌ [{timestamp}] Αποτυχία ενημέρωσης: {error}',
        'rollback_start': '↩️ [{timestamp}] Επαναφορά σε εξέλιξη...',
        'update_failed_detail': 'Αποτυχία ενημέρωσης:\n{error}',
        'rollback_incomplete_detail': '\n'
                                      '\n'
                                      'Η επαναφορά δεν ολοκληρώθηκε!\n'
                                      'Αντίγραφο ασφαλείας επαναφοράς:\n'
                                      '{backup_dir}\n'
                                      '\n',
        'rollback_incomplete_log': '⚠️ [{timestamp}] Ατελής επαναφορά. Ελέγξτε το αντίγραφο '
                                   'ασφαλείας: {backup_dir}',
        'rollback_restored': '\n\nΤα τροποποιημένα αρχεία αποκαταστάθηκαν.',
        'rollback_completed': '✅ [{timestamp}] Η επαναφορά ολοκληρώθηκε.',
        'update_error_title': 'Σφάλμα ενημέρωσης',
        'progress_download': 'Λήψη από το GitHub...',
        'progress_zip_check': 'Η λήψη ολοκληρώθηκε. Έλεγχος ZIP...',
        'progress_files_found': 'Βρέθηκαν {count} αρχεία ενημέρωσης.',
        'progress_backup_start': 'Δημιουργία αντιγράφου ασφαλείας επαναφοράς...',
        'progress_backup_done': 'Το αντίγραφο ασφαλείας επαναφοράς ολοκληρώθηκε.',
        'progress_replace': 'Αντικατάσταση αρχείων του έργου...',
        'progress_install_file': 'Εγκατάσταση αρχείου {current}/{total}',
        'config_invalid_object': 'Το config.json δεν περιέχει έγκυρο αντικείμενο JSON.',
        'config_missing_value': "Λείπει η τιμή ρύθμισης '{config_key}'.",
        'config_project_folder': "Ο φάκελος '{config_key}' παραπέμπει σε ολόκληρο το έργο.",
        'config_parent_folder': "Ο φάκελος '{config_key}' είναι γονικός φάκελος του έργου: "
                                '{custom_path}',
        'config_overlapping_folders': 'Οι ρυθμισμένοι φάκελοι επικαλύπτονται: {custom_path} και '
                                      '{existing_path}',
        'config_distinct_folders': 'Οι τρεις ρυθμισμένοι φάκελοι πρέπει να είναι διαφορετικοί.',
        'backup_validation_failed': 'Ο έλεγχος του αντιγράφου ασφαλείας απέτυχε: {bad_file}',
        'backup_config_missing': 'Το config.json λείπει από το αντίγραφο ασφαλείας. Το προηγούμενο '
                                 'αντίγραφο διατηρείται.',
        'backup_github_config_missing': 'Το github_upload_config.json λείπει από το αντίγραφο '
                                        'ασφαλείας. Το προηγούμενο αντίγραφο διατηρείται.',
        'backup_error_title': 'Σφάλμα αντιγράφου ασφαλείας',
        'backup_error_detail': 'Δεν ήταν δυνατή η ασφαλής δημιουργία αντιγράφου ασφαλείας:\n'
                               '{backup_error}\n'
                               '\n'
                               'Η ενημέρωση δεν ξεκίνησε. Τυχόν υπάρχον backup.zip δεν '
                               'αντικαταστάθηκε σκόπιμα με ελλιπές αρχείο.',
        'archive_empty': 'Το αρχείο GitHub είναι κενό.',
        'archive_invalid_structure': 'Μη έγκυρη δομή αρχείου.',
        'archive_unsafe_path': 'Μη ασφαλής διαδρομή αρχείου στην ενημέρωση: {member}',
        'archive_invalid_path': 'Μη έγκυρη διαδρομή αρχείου στην ενημέρωση: {member}',
        'archive_outside_project': 'Το αρχείο βρίσκεται εκτός του φακέλου έργου: {target}',
        'archive_target_not_file': 'Η διαδρομή προορισμού δεν είναι αρχείο: {target}',
        'archive_no_project_files': 'Δεν βρέθηκαν αρχεία έργου προς ενημέρωση.',
        'install_file_failed': 'Δεν ήταν δυνατή η εγκατάσταση του αρχείου: {target}',
        'offer_update_title': 'Διαθέσιμη ενημέρωση',
        'offer_update_question': 'Η ενημέρωση {latest_version} είναι διαθέσιμη. Εγκατάσταση τώρα;',
        'command_starting': '🚀 Εκκίνηση...',
        'command_no_details': 'Η εντολή δεν παρείχε επιπλέον λεπτομέρειες σφάλματος.',
        'command_not_found': '❌ Δεν βρέθηκε το πρόγραμμα/η εντολή: {error}',
        'command_system_error': '❌ Σφάλμα συστήματος κατά την εκτέλεση της εντολής: {error}',
        'folder_select': 'Επιλογή φακέλου...',
        'folder_updating': 'Ενημέρωση διαδρομών...',
        'folder_changed': '✅ Ο φάκελος άλλαξε: {new_dir}',
        'action_saved': 'Αποθηκεύτηκε!',
        'action_cancelled_log': 'ℹ️ Ακυρώθηκε',
        'action_cancelled': 'Ακυρώθηκε',
        'check_updates': 'Έλεγχος για ενημερώσεις...',
        'check_update_available': 'Διαθέσιμη ενημέρωση!',
        'check_up_to_date': '✅ v{current_str} ενημερωμένη 100%',
        'action_error': 'Σφάλμα',
        'exit_title': 'Έξοδος από το πρόγραμμα',
        'exit_question': 'Θέλετε πραγματικά να κλείσετε το OSCam Patch Manager;',
        'start_update_log': 'Έναρξη ενημέρωσης …',
        'folder_change_error': '❌ Σφάλμα: {error}',
        'github_version_log': 'Διαθέσιμη έκδοση GitHub: v{version}',
        'github_version_error_log': '❌ Σφάλμα κατά την ανάκτηση της έκδοσης GitHub: {error}'},
 'pl': {'enabled': 'włączone',
        'disabled': 'wyłączone',
        'stats_title': 'Ustawienia statystyk',
        'stats_detail': 'Anonimowe statystyki użytkowania są teraz {status}.\n'
                        '\n'
                        'Ustawienie zostanie zapisane i zachowane przy następnym uruchomieniu.',
        'stats_error': 'Nie można zapisać ustawień statystyk: {error}',
        'other_workdir': 'Wybierz inny katalog roboczy …',
        'select_workdir': 'Wybierz katalog roboczy',
        'missing_method': "Błąd: brak metody '{method}'!",
        'revision_available': 'Dostępna aktualizacja!',
        'revision_banner': '🚀 Dostępna aktualizacja OSCam!',
        'build_today': '🛠️ Co dziś kompilujemy?',
        'admin_title': 'Wymagane uprawnienia administratora',
        'admin_question': 'Aktualizacja wymaga uprawnień do zapisu. Czy uruchomić ponownie '
                          'aplikację z uprawnieniami administratora i automatycznie kontynuować?',
        'admin_yes': 'Tak',
        'admin_no': 'Nie',
        'config_error_title': 'Błąd konfiguracji',
        'config_error_detail': 'Aktualizacja nie została rozpoczęta ze względów bezpieczeństwa.\n'
                               '\n'
                               'Nie można było bezpiecznie ustalić trzech katalogów z '
                               'config.json.\n'
                               '\n'
                               'Szczegóły: {error}',
        'update_completed': 'Aktualizacja zakończona pomyślnie.',
        'update_success_title': 'Aktualizacja udana',
        'update_restart_question': 'Projekt został zaktualizowany.\n'
                                   '\n'
                                   'Zachowano lokalne konfiguracje i chronione foldery.\n'
                                   '\n'
                                   'Czy uruchomić ponownie aplikację?',
        'restart_yes': 'Tak',
        'restart_no': 'Nie',
        'restart_process_exit': 'Nowy proces zakończył się natychmiast (kod wyjścia {code}).',
        'restart_failed_title': 'Ponowne uruchomienie nie powiodło się',
        'restart_failed_detail': 'Nie można ponownie uruchomić zaktualizowanej aplikacji:\n{error}',
        'update_failed_log': '❌ [{timestamp}] Aktualizacja nie powiodła się: {error}',
        'rollback_start': '↩️ [{timestamp}] Trwa przywracanie...',
        'update_failed_detail': 'Aktualizacja nie powiodła się:\n{error}',
        'rollback_incomplete_detail': '\n'
                                      '\n'
                                      'Przywracanie nie zostało ukończone!\n'
                                      'Kopia zapasowa przywracania:\n'
                                      '{backup_dir}\n'
                                      '\n',
        'rollback_incomplete_log': '⚠️ [{timestamp}] Niepełne przywracanie. Sprawdź kopię '
                                   'zapasową: {backup_dir}',
        'rollback_restored': '\n\nZmodyfikowane pliki zostały przywrócone.',
        'rollback_completed': '✅ [{timestamp}] Przywracanie zakończone.',
        'update_error_title': 'Błąd aktualizacji',
        'progress_download': 'Pobieranie z GitHub...',
        'progress_zip_check': 'Pobieranie zakończone. Sprawdzanie ZIP...',
        'progress_files_found': 'Znaleziono pliki aktualizacji: {count}.',
        'progress_backup_start': 'Tworzenie kopii zapasowej do przywracania...',
        'progress_backup_done': 'Tworzenie kopii zapasowej zakończone.',
        'progress_replace': 'Zastępowanie plików projektu...',
        'progress_install_file': 'Instalowanie pliku {current}/{total}',
        'config_invalid_object': 'Plik config.json nie zawiera prawidłowego obiektu JSON.',
        'config_missing_value': "Brakuje wartości konfiguracyjnej '{config_key}'.",
        'config_project_folder': "Folder '{config_key}' wskazuje na cały projekt.",
        'config_parent_folder': "Folder '{config_key}' jest folderem nadrzędnym projektu: "
                                '{custom_path}',
        'config_overlapping_folders': 'Skonfigurowane foldery nakładają się: {custom_path} i '
                                      '{existing_path}',
        'config_distinct_folders': 'Trzy skonfigurowane foldery muszą być różne.',
        'backup_validation_failed': 'Weryfikacja kopii zapasowej nie powiodła się: {bad_file}',
        'backup_config_missing': 'Brak config.json w kopii zapasowej. Poprzednia kopia zostaje '
                                 'zachowana.',
        'backup_github_config_missing': 'Brak github_upload_config.json w kopii zapasowej. '
                                        'Poprzednia kopia zostaje zachowana.',
        'backup_error_title': 'Błąd kopii zapasowej',
        'backup_error_detail': 'Nie udało się bezpiecznie utworzyć kopii zapasowej:\n'
                               '{backup_error}\n'
                               '\n'
                               'Aktualizacja nie została rozpoczęta. Ewentualny istniejący plik '
                               'backup.zip nie został celowo zastąpiony niekompletnym archiwum.',
        'archive_empty': 'Archiwum GitHub jest puste.',
        'archive_invalid_structure': 'Nieprawidłowa struktura archiwum.',
        'archive_unsafe_path': 'Niebezpieczna ścieżka pliku w aktualizacji: {member}',
        'archive_invalid_path': 'Nieprawidłowa ścieżka pliku w aktualizacji: {member}',
        'archive_outside_project': 'Plik znajduje się poza folderem projektu: {target}',
        'archive_target_not_file': 'Ścieżka docelowa nie jest plikiem: {target}',
        'archive_no_project_files': 'Nie znaleziono plików projektu do aktualizacji.',
        'install_file_failed': 'Nie udało się zainstalować pliku: {target}',
        'offer_update_title': 'Dostępna aktualizacja',
        'offer_update_question': 'Aktualizacja {latest_version} jest dostępna. Zainstalować teraz?',
        'command_starting': '🚀 Uruchamianie...',
        'command_no_details': 'Polecenie nie podało dodatkowych szczegółów błędu.',
        'command_not_found': '❌ Nie znaleziono programu/polecenia: {error}',
        'command_system_error': '❌ Błąd systemowy podczas wykonywania polecenia: {error}',
        'folder_select': 'Wybierz folder...',
        'folder_updating': 'Aktualizowanie ścieżek...',
        'folder_changed': '✅ Zmieniono folder: {new_dir}',
        'action_saved': 'Zapisano!',
        'action_cancelled_log': 'ℹ️ Anulowano',
        'action_cancelled': 'Anulowano',
        'check_updates': 'Sprawdzanie aktualizacji...',
        'check_update_available': 'Dostępna aktualizacja!',
        'check_up_to_date': '✅ v{current_str} aktualna w 100%',
        'action_error': 'Błąd',
        'exit_title': 'Zakończ program',
        'exit_question': 'Czy na pewno chcesz zamknąć OSCam Patch Manager?',
        'start_update_log': 'Rozpoczynanie aktualizacji …',
        'folder_change_error': '❌ Błąd: {error}',
        'github_version_log': 'Dostępna wersja GitHub: v{version}',
        'github_version_error_log': '❌ Błąd podczas pobierania wersji GitHub: {error}'},
 'tr': {'enabled': 'etkin',
        'disabled': 'devre dışı',
        'stats_title': 'İstatistik ayarları',
        'stats_detail': 'Anonim kullanım istatistikleri artık {status}.\n'
                        '\n'
                        'Ayar kaydedilir ve sonraki başlatmada korunur.',
        'stats_error': 'İstatistik ayarları kaydedilemedi: {error}',
        'other_workdir': 'Başka bir çalışma klasörü seç …',
        'select_workdir': 'Çalışma klasörü seç',
        'missing_method': "Hata: '{method}' yöntemi eksik!",
        'revision_available': 'Güncelleme mevcut!',
        'revision_banner': '🚀 OSCam güncellemesi mevcut!',
        'build_today': '🛠️ Bugün ne derliyoruz?',
        'admin_title': 'Yönetici yetkileri gerekli',
        'admin_question': 'Güncelleme için yazma izni gerekiyor. Uygulama yönetici yetkileriyle '
                          'yeniden başlatılsın ve güncelleme otomatik olarak sürdürülsün mü?',
        'admin_yes': 'Evet',
        'admin_no': 'Hayır',
        'config_error_title': 'Yapılandırma hatası',
        'config_error_detail': 'Güncelleme güvenlik nedeniyle başlatılmadı.\n'
                               '\n'
                               'config.json dosyasındaki üç klasör güvenli şekilde belirlenemedi.\n'
                               '\n'
                               'Ayrıntılar: {error}',
        'update_completed': 'Güncelleme başarıyla tamamlandı.',
        'update_success_title': 'Güncelleme başarılı',
        'update_restart_question': 'Proje güncellendi.\n'
                                   '\n'
                                   'Yerel yapılandırmalar ve korunan klasörler muhafaza edildi.\n'
                                   '\n'
                                   'Uygulama şimdi yeniden başlatılsın mı?',
        'restart_yes': 'Evet',
        'restart_no': 'Hayır',
        'restart_process_exit': 'Yeni işlem hemen sonlandırıldı (çıkış kodu {code}).',
        'restart_failed_title': 'Yeniden başlatma başarısız',
        'restart_failed_detail': 'Güncellenen uygulama yeniden başlatılamadı:\n{error}',
        'update_failed_log': '❌ [{timestamp}] Güncelleme başarısız: {error}',
        'rollback_start': '↩️ [{timestamp}] Geri alma işlemi yürütülüyor...',
        'update_failed_detail': 'Güncelleme başarısız:\n{error}',
        'rollback_incomplete_detail': '\n'
                                      '\n'
                                      'Geri alma tamamlanamadı!\n'
                                      'Geri alma yedeği:\n'
                                      '{backup_dir}\n'
                                      '\n',
        'rollback_incomplete_log': '⚠️ [{timestamp}] Geri alma tamamlanamadı. Yedeği kontrol edin: '
                                   '{backup_dir}',
        'rollback_restored': '\n\nDeğiştirilen dosyalar geri yüklendi.',
        'rollback_completed': '✅ [{timestamp}] Geri alma tamamlandı.',
        'update_error_title': 'Güncelleme hatası',
        'progress_download': 'GitHub üzerinden indiriliyor...',
        'progress_zip_check': 'İndirme tamamlandı. ZIP denetleniyor...',
        'progress_files_found': '{count} güncelleme dosyası bulundu.',
        'progress_backup_start': 'Geri alma yedeği oluşturuluyor...',
        'progress_backup_done': 'Geri alma yedeği tamamlandı.',
        'progress_replace': 'Proje dosyaları değiştiriliyor...',
        'progress_install_file': 'Dosya yükleniyor: {current}/{total}',
        'config_invalid_object': 'config.json geçerli bir JSON nesnesi içermiyor.',
        'config_missing_value': "'{config_key}' yapılandırma değeri eksik.",
        'config_project_folder': "'{config_key}' klasörü projenin tamamını gösteriyor.",
        'config_parent_folder': "'{config_key}' klasörü projenin üst klasörüdür: {custom_path}",
        'config_overlapping_folders': 'Yapılandırılan klasörler çakışıyor: {custom_path} ve '
                                      '{existing_path}',
        'config_distinct_folders': 'Yapılandırılan üç klasör birbirinden farklı olmalıdır.',
        'backup_validation_failed': 'Yedek doğrulaması başarısız oldu: {bad_file}',
        'backup_config_missing': 'Yedekte config.json eksik. Önceki yedek korunuyor.',
        'backup_github_config_missing': 'Yedekte github_upload_config.json eksik. Önceki yedek '
                                        'korunuyor.',
        'backup_error_title': 'Yedekleme hatası',
        'backup_error_detail': 'Yedek güvenli bir şekilde oluşturulamadı:\n'
                               '{backup_error}\n'
                               '\n'
                               'Güncelleme başlatılmadı. Varsa mevcut backup.zip dosyası kasıtlı '
                               'olarak eksik bir arşivle değiştirilmedi.',
        'archive_empty': 'GitHub arşivi boş.',
        'archive_invalid_structure': 'Geçersiz arşiv yapısı.',
        'archive_unsafe_path': 'Güncellemede güvenli olmayan dosya yolu: {member}',
        'archive_invalid_path': 'Güncellemede geçersiz dosya yolu: {member}',
        'archive_outside_project': 'Dosya proje klasörünün dışında: {target}',
        'archive_target_not_file': 'Hedef yol bir dosya değil: {target}',
        'archive_no_project_files': 'Güncellenebilir proje dosyası bulunamadı.',
        'install_file_failed': 'Dosya yüklenemedi: {target}',
        'offer_update_title': 'Güncelleme mevcut',
        'offer_update_question': '{latest_version} güncellemesi mevcut. Şimdi yüklensin mi?',
        'command_starting': '🚀 Başlatılıyor...',
        'command_no_details': 'Komut ek hata ayrıntısı vermedi.',
        'command_not_found': '❌ Program/komut bulunamadı: {error}',
        'command_system_error': '❌ Komut çalıştırılırken sistem hatası: {error}',
        'folder_select': 'Klasör seç...',
        'folder_updating': 'Yollar güncelleniyor...',
        'folder_changed': '✅ Klasör değiştirildi: {new_dir}',
        'action_saved': 'Kaydedildi!',
        'action_cancelled_log': 'ℹ️ İptal edildi',
        'action_cancelled': 'İptal edildi',
        'check_updates': 'Güncellemeler kontrol ediliyor...',
        'check_update_available': 'Güncelleme mevcut!',
        'check_up_to_date': '✅ v{current_str} %100 güncel',
        'action_error': 'Hata',
        'exit_title': 'Programdan çık',
        'exit_question': 'OSCam Patch Manager uygulamasından gerçekten çıkmak istiyor musunuz?',
        'start_update_log': 'Güncelleme başlatılıyor …',
        'folder_change_error': '❌ Hata: {error}',
        'github_version_log': 'Mevcut GitHub sürümü: v{version}',
        'github_version_error_log': '❌ GitHub sürümü alınırken hata oluştu: {error}'}}


_GUI_ACTION_TEXTS["es"] = dict(_GUI_ACTION_TEXTS["en"],
    admin_title='Se requieren permisos de administrador',
    admin_question='Se necesita permiso de escritura. ¿Reiniciar como administrador y continuar automáticamente?',
    admin_yes='Sí',
    admin_no='No',
    config_error_title='Error de configuración',
    config_error_detail='Por seguridad se canceló la actualización. No se pudieron validar las tres carpetas de config.json. {error}',
    update_completed='Actualización completada.',
    update_success_title='Actualización correcta',
    update_restart_question='Se ha actualizado el programa. Se conservaron la configuración local y las carpetas protegidas. ¿Reiniciar ahora?',
    restart_yes='Sí',
    restart_no='No',
    restart_process_exit='El nuevo proceso terminó de inmediato con código {code}.',
    restart_failed_title='Error al reiniciar',
    restart_failed_detail='No se pudo reiniciar la aplicación actualizada. {error}',
    update_failed_log='❌ [{timestamp}] Error de actualización. {error}',
    rollback_start='↩️ [{timestamp}] Restaurando la versión anterior…',
    update_failed_detail='Error al actualizar. {error}',
    rollback_incomplete_detail='\n\nRestauración incompleta. Copia de seguridad en {backup_dir}\n',
    rollback_incomplete_log='⚠️ [{timestamp}] Restauración incompleta. Compruebe {backup_dir}',
    rollback_restored='\n\nSe restauraron los archivos modificados.\n',
    rollback_completed='✅ [{timestamp}] Restauración completada.',
    update_error_title='Error de actualización',
    progress_download='Descargando desde GitHub…',
    progress_zip_check='Descarga completada. Verificando el ZIP…',
    progress_files_found='Archivos de actualización encontrados: {count}',
    progress_backup_start='Creando copia de seguridad…',
    progress_backup_done='Copia de seguridad completada.',
    progress_replace='Reemplazando archivos del proyecto…',
    progress_install_file='Instalando archivo {current}/{total}',
    config_invalid_object='config.json no contiene un objeto JSON válido.',
    config_missing_value='Falta el valor {config_key}.',
    config_project_folder='La carpeta {config_key} apunta a todo el proyecto.',
    config_parent_folder='La carpeta {config_key} contiene el proyecto. {custom_path}',
    config_overlapping_folders='Las carpetas {custom_path} y {existing_path} se solapan.',
    config_distinct_folders='Las tres carpetas deben ser diferentes.',
    backup_validation_failed='Error al verificar la copia de seguridad. {bad_file}',
    backup_config_missing='Falta config.json en la copia. Se conserva la anterior.',
    backup_github_config_missing='Falta github_upload_config.json en la copia. Se conserva la anterior.',
    backup_error_title='Error de copia de seguridad',
    backup_error_detail='No se pudo crear una copia segura. {backup_error} Se canceló la actualización.',
    archive_empty='El archivo de GitHub está vacío.',
    archive_invalid_structure='Estructura de archivo no válida.',
    archive_unsafe_path='Ruta de actualización insegura. {member}',
    archive_invalid_path='Ruta de actualización no válida. {member}',
    archive_outside_project='El archivo está fuera del proyecto. {target}',
    archive_target_not_file='El destino no es un archivo. {target}',
    archive_no_project_files='No hay archivos del proyecto para actualizar.',
    install_file_failed='No se pudo instalar el archivo {target}.',
    offer_update_title='Actualización disponible',
    offer_update_question='Actualización {latest_version} disponible. ¿Instalar ahora?',
    check_updates='Buscando actualizaciones…',
    check_update_available='Hay una actualización disponible.',
    check_up_to_date='✅ v{current_str} al día 100%',
    start_update_log='Iniciando actualización…',
    github_version_log='Versión disponible en GitHub: v{version}',
    github_version_error_log='❌ Error al consultar la versión en GitHub. {error}',
)
_GUI_ACTION_TEXTS["pt"] = dict(_GUI_ACTION_TEXTS["en"],
    admin_title='São necessárias permissões de administrador',
    admin_question='É necessário acesso de escrita. Reiniciar como administrador e continuar automaticamente?',
    admin_yes='Sim',
    admin_no='Não',
    config_error_title='Erro de configuração',
    config_error_detail='Por segurança, a atualização foi cancelada. Não foi possível validar as três pastas de config.json. {error}',
    update_completed='Atualização concluída.',
    update_success_title='Atualização concluída',
    update_restart_question='O programa foi atualizado. A configuração local e as pastas protegidas foram preservadas. Reiniciar agora?',
    restart_yes='Sim',
    restart_no='Não',
    restart_process_exit='O novo processo terminou de imediato com o código {code}.',
    restart_failed_title='Falha ao reiniciar',
    restart_failed_detail='Não foi possível reiniciar a aplicação atualizada. {error}',
    update_failed_log='❌ [{timestamp}] Falha na atualização. {error}',
    rollback_start='↩️ [{timestamp}] A restaurar a versão anterior…',
    update_failed_detail='Falha ao atualizar. {error}',
    rollback_incomplete_detail='\n\nRestauro incompleto. Cópia de segurança em {backup_dir}\n',
    rollback_incomplete_log='⚠️ [{timestamp}] Restauro incompleto. Verifique {backup_dir}',
    rollback_restored='\n\nOs ficheiros alterados foram restaurados.\n',
    rollback_completed='✅ [{timestamp}] Restauro concluído.',
    update_error_title='Erro de atualização',
    progress_download='A transferir do GitHub…',
    progress_zip_check='Transferência concluída. A verificar o ZIP…',
    progress_files_found='Ficheiros de atualização encontrados: {count}',
    progress_backup_start='A criar cópia de segurança…',
    progress_backup_done='Cópia de segurança concluída.',
    progress_replace='A substituir ficheiros do projeto…',
    progress_install_file='A instalar o ficheiro {current}/{total}',
    config_invalid_object='config.json não contém um objeto JSON válido.',
    config_missing_value='Falta o valor {config_key}.',
    config_project_folder='A pasta {config_key} aponta para todo o projeto.',
    config_parent_folder='A pasta {config_key} contém o projeto. {custom_path}',
    config_overlapping_folders='As pastas {custom_path} e {existing_path} sobrepõem-se.',
    config_distinct_folders='As três pastas têm de ser distintas.',
    backup_validation_failed='Falha ao verificar a cópia de segurança. {bad_file}',
    backup_config_missing='Falta config.json na cópia. A cópia anterior foi mantida.',
    backup_github_config_missing='Falta github_upload_config.json na cópia. A cópia anterior foi mantida.',
    backup_error_title='Erro na cópia de segurança',
    backup_error_detail='Não foi possível criar uma cópia segura. {backup_error} A atualização foi cancelada.',
    archive_empty='O arquivo do GitHub está vazio.',
    archive_invalid_structure='Estrutura de arquivo inválida.',
    archive_unsafe_path='Caminho de atualização inseguro. {member}',
    archive_invalid_path='Caminho de atualização inválido. {member}',
    archive_outside_project='O ficheiro está fora do projeto. {target}',
    archive_target_not_file='O destino não é um ficheiro. {target}',
    archive_no_project_files='Não há ficheiros do projeto para atualizar.',
    install_file_failed='Não foi possível instalar o ficheiro {target}.',
    offer_update_title='Atualização disponível',
    offer_update_question='Atualização {latest_version} disponível. Instalar agora?',
    check_updates='A procurar atualizações…',
    check_update_available='Existe uma atualização disponível.',
    check_up_to_date='✅ v{current_str} atualizada 100%',
    start_update_log='A iniciar a atualização…',
    github_version_log='Versão disponível no GitHub: v{version}',
    github_version_error_log='❌ Erro ao obter a versão no GitHub. {error}',
)


def _gui_action_text(owner, key, **kwargs):
    lang = str(owner if isinstance(owner, str) else getattr(owner, "LANG", "de")).strip().lower()[:2]
    if lang == "el":
        lang = "gr"
    return _GUI_ACTION_TEXTS.get(
        lang, _GUI_ACTION_TEXTS["en"]
    )[key].format(**kwargs)


def _read_update_version():
    import time
    from signed_updates import VERSION_URL, _download, _version

    return _version(_download(f"{VERSION_URL}?t={int(time.time())}", 128).decode("ascii"))[0]


class _UpdateTask(QThread):
    progress = pyqtSignal(int, str)
    log = pyqtSignal(str, str)

    def __init__(self, owner, action):
        super().__init__(owner)
        self.setObjectName("oscam-update-worker")
        self.action = action
        self.result = None
        self.error = None
        self.failure_detail = None

    def report_failure(self, title, detail):
        self.failure_detail = (title, detail)

    def checkpoint(self):
        if self.isInterruptionRequested():
            from signed_updates import UpdateVerificationError

            raise UpdateVerificationError("Update interrupted.")

    def run(self):
        try:
            self.result = self.action(self)
        except Exception as error:
            self.error = error


class PatchManagerActionsMixin:
    """Patch Manager Actions"""

    def _run_grid_action(self, key, func):
        """Führt eine Grid-Aktion nach einem echten Button-Klick aus."""

        ui_debug(f"[GRID CLICK] START: {key}", flush=True)

        # ---------------------------------------------------------
        # Aktiven Button setzen
        # ---------------------------------------------------------
        try:
            self.set_active_button(key)
            ui_debug(f"[GRID CLICK] set_active_button OK: {key}", flush=True)
        except Exception as e:
            print(
                f"[GRID CLICK] set_active_button Fehler bei {key}: {e}",
                flush=True
            )

        # ---------------------------------------------------------
        # Callback prüfen
        # ---------------------------------------------------------
        if func is None:
            print(
                f"[GRID CLICK] FEHLER: Kein Callback für {key}",
                flush=True
            )
            return

        ui_debug(
            f"[GRID CLICK] Callback: {getattr(func, '__name__', repr(func))}",
            flush=True
        )

        # ---------------------------------------------------------
        # Aktion ausführen
        # ---------------------------------------------------------
        try:
            result = func()

            ui_debug(
                f"[GRID CLICK] ENDE: {key} -> {result!r}",
                flush=True
            )

            return result

        except Exception as e:
            print(
                f"[GRID CLICK] Aktion {key} fehlgeschlagen: {e}",
                flush=True
            )

            import traceback
            traceback.print_exc()

            return None

    def smooth_progress(pbar, start, end, duration=500):
        """
        Animiert die ProgressBar von start bis end in `duration` ms.
        """
        steps = max(abs(end - start), 1)
        interval = duration // steps
        value = start

        def update():
            nonlocal value
            if value >= end:
                timer.stop()
                return
            value += 1
            pbar.setValue(value)

        timer = QTimer()
        timer.timeout.connect(update)
        timer.start(interval)

    def animate_status_bar(self):
        """Wechselt den Zustand der User-LEDs für den Blink-Effekt mit Theme-Support.
        System-Status LEDs bleiben immer statisch.
        """
        # --- 0. NOTBREMSE: Verhindert Blinken beim Start ---
        if getattr(self, "is_loading", False):
            return

        if not hasattr(self, "user_leds") or not self.user_leds:
            return

        # Blink-Status umschalten
        self._blink_state = getattr(self, "_blink_state", False)
        self._blink_state = not self._blink_state

        # 1️⃣ Theme-Check
        is_matrix = self.current_config.get("theme_mode") == "matrix"

        # 2️⃣ Farben & Rahmen definieren
        if self._blink_state:
            # AN-Zustand
            color = "#00FF41" if is_matrix else "cyan"
            border = "1px solid #008F11" if is_matrix else "1px solid white"
        else:
            # AUS-Zustand
            color = "#002200" if is_matrix else "#222"
            border = "1px solid #004400" if is_matrix else "1px solid #444"

        # 3️⃣ Stylesheet auf User-LEDs anwenden
        style = f"background-color: {color}; border-radius: 5px; border: {border};"
        for led in self.user_leds:
            try:
                led.setStyleSheet(style)
            except:
                continue

    def _run_blink_sequence(self):
        """Führt genau 10 Farbwechsel (5 Blinks) aus und stoppt dann."""
        pbar = getattr(self, "progress_bar", None)
        if not pbar:
            return

        # Prüfen, ob wir fertig sind (10 Toggles = 5 Mal blinken)
        if self.blink_count >= 10:
            self.idle_blink_timer.stop()
            # Finaler "Steady" Style (Kein Grau!)
            self._apply_pbar_style(final=True)
            return

        # Farbwechsel
        self.blink_count += 1
        is_on = self.blink_count % 2 == 0
        self._apply_pbar_style(is_on)

    def _apply_pbar_style(self, is_on=True, final=False):
        """Hilfsfunktion für das Styling ohne Code-Duplikate."""
        pbar = getattr(self, "progress_bar", None)

        # Mode erkennen
        current_style = self.styleSheet()
        is_matrix = "#00ff00" in current_style.lower()

        if is_matrix:
            color = "#00FF00" if is_on else "#002200"
            bg = "#050505"
            border = "#00FF00"
        else:
            # Gold-Modus: Gold vs. Dunkel-Orange
            color = "#050504" if is_on else "#8B4513"
            bg = "#111111"
            border = "#444"

        # Falls wir fertig sind, setzen wir die Textfarbe fest auf Gold/Grün
        if final:
            color = "#0BF641" if not is_matrix else "#00FF00"

        pbar.setStyleSheet(
            f"""
            QProgressBar {{ 
                border: 2px solid {border}; border-radius: 8px; background-color: {bg}; 
                color: {color}; text-align: center; font-weight: 900; font-size: 20px; 
            }}
            QProgressBar::chunk {{ background: transparent; }}
        """
        )

    def on_telemetry_changed(self, checked):
        """Schaltet Stats um und speichert den Zustand dauerhaft."""
        try:
            checked = bool(checked)
            try:
                save_setting("allow_telemetry", checked)
            except Exception:
                from PyQt6.QtCore import QSignalBlocker
                with QSignalBlocker(self.telemetry_cb):
                    self.telemetry_cb.setChecked(not checked)
                raise
            for profile in (getattr(self, "current_config", None), getattr(self, "cfg", None)):
                if isinstance(profile, dict):
                    profile["allow_telemetry"] = checked
            is_de = str(getattr(self, "LANG", "de")).lower().startswith("de")
            status = _gui_action_text(self, "enabled" if checked else "disabled")
            if hasattr(self, "info_text") and self.info_text is not None:
                message = f"Stats: {status}"
                if hasattr(self, "append_info"):
                    self.append_info(self.info_text, message, "success")
                else:
                    self.info_text.append(message)
            print(f"Stats {status}; allow_telemetry={checked}")
            # Die Status-Infobox wird bei jeder Änderung angezeigt.
            title = _gui_action_text(self, "stats_title")
            detail = (
                _gui_action_text(self, "stats_detail", status=status)
            )
            QMessageBox.information(self, title, detail)
        except Exception as exc:
            print(_gui_action_text(self, "stats_error", error=exc))
            try:
                QMessageBox.warning(self, "Stats", str(exc))
            except Exception:
                pass

    def init_button_signals(self):
        """Verknüpft Ordner- und Funktions-Buttons."""
        import os
        from PyQt6.QtCore import Qt
        from PyQt6.QtWidgets import QMenu, QFileDialog
        from config_manager import save_config
        from local_git_diagnostics import application_directory, show_local_git_diagnostics
        from portable_navigation import navigation_text, open_existing_directory
        from paths import STREAMREPO, PATCH_EMU_GIT_DIR, WORK_DIR as MANAGED_WORK_DIR

        path_map = {
            "btn_open_temp": getattr(
                self, "TEMP_REPO", STREAMREPO
            ),
            "btn_open_emu": getattr(
                self, "PATCH_EMU_GIT_DIR",
                PATCH_EMU_GIT_DIR
            ),
        }

        # Program directory navigation only; preserve the managed working directory.
        work_button = getattr(self, "btn_open_work", None)
        if work_button:
            try:
                work_button.clicked.disconnect()
            except (TypeError, RuntimeError):
                pass

            work_button.clicked.connect(
                lambda checked=False: open_existing_directory(self, application_directory())
            )

            work_button.setContextMenuPolicy(
                Qt.ContextMenuPolicy.CustomContextMenu
            )

            # Vorherige Kontextmenü-Verbindung möglichst entfernen
            try:
                work_button.customContextMenuRequested.disconnect()
            except (TypeError, RuntimeError):
                pass

            def choose_work_dir(position):
                menu = QMenu(work_button)
                labels = navigation_text(getattr(self, "LANG", "en"))
                action_active = menu.addAction(labels[0])
                action_review = menu.addAction(labels[1])
                menu.addSeparator()
                action_choose = menu.addAction(
                    _gui_action_text(self, "other_workdir")
                )
                selected = menu.exec(work_button.mapToGlobal(position))

                if selected == action_active:
                    open_existing_directory(self, getattr(self, "WORK_DIR", MANAGED_WORK_DIR))
                    return
                if selected == action_review:
                    show_local_git_diagnostics(self, STREAMREPO)
                    return
                if selected != action_choose:
                    return

                current_dir = getattr(self, "WORK_DIR", str(application_directory()))
                folder = QFileDialog.getExistingDirectory(
                    self,
                    _gui_action_text(self, "select_workdir"),
                    current_dir
                )

                if not folder:
                    return

                folder = os.path.normpath(folder)
                if save_config({"work_dir": folder}, gui_instance=self, silent=True):
                    self.WORK_DIR = folder
                else:
                    QMessageBox.warning(work_button, _gui_action_text(self, "config_error_title"),
                                        _gui_action_text(self, "folder_change_error", error=folder))

            work_button.customContextMenuRequested.connect(choose_work_dir)

        # Temp-Repo und EMU-Repo
        for btn_name, path in path_map.items():
            btn = getattr(self, btn_name, None)
            if not btn:
                continue

            try:
                btn.clicked.disconnect()
            except (TypeError, RuntimeError):
                pass

            btn.clicked.connect(
                lambda checked=False, p=path: self.open_custom_folder(p)
            )
            btn.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
            try:
                btn.customContextMenuRequested.disconnect()
            except (TypeError, RuntimeError):
                pass

            def show_portable_folder(position, button=btn, button_name=btn_name):
                labels = navigation_text(getattr(self, "LANG", "en"))
                menu = QMenu(button)
                action = menu.addAction(labels[2])
                if menu.exec(button.mapToGlobal(position)) == action:
                    folder = "streamboard-git" if button_name == "btn_open_temp" else "oscam-emu-git"
                    open_existing_directory(self, self.app_paths.workspace_dir / folder)

            btn.customContextMenuRequested.connect(show_portable_folder)

        # Funktions-Buttons
        func_names = {
            "btn_check_tools": "run_full_system_check",
            "restart_tool_button": "restart_app",
            "clean_emu_button": "oscam_emu_git_clear",
            "patch_emu_git_button": "run_patch_process",
            "btn_edit_patch": "edit_patch_header",
        }

        for btn_attr, method_name in func_names.items():
            btn = getattr(self, btn_attr, None)
            method = getattr(self, method_name, None)

            if btn and method:
                try:
                    btn.clicked.disconnect()
                except (TypeError, RuntimeError):
                    pass
                btn.clicked.connect(method)
            elif btn:
                btn.setEnabled(False)
                btn.setToolTip(
                    _gui_action_text(self, "missing_method", method=method_name)
                )

    def on_update_check_finished(self, update_available=False, new_rev=None, refresh_only=False):
            from oscam_revision import (message, online_only_status, online_only_info_html,
                                        source_badge, mirror_status, comparison_reason)
            from gui_helpers import fit_revision_label
            from translations import TEXTS as revision_texts
            lang = str(getattr(self, "LANG", "en")).lower()[:2]
            lang = "gr" if lang == "el" else lang
            if lang not in revision_texts:
                lang = "en"
            result = getattr(self, "_oscam_revision_result", None)
            # Ein identisches Ergebnis darf den laufenden Takt nicht überschreiben.
            if getattr(self, "_revision_blink_timer", None) is not None:
                if self._blink_result == result and self._blink_language == lang:
                    return
                self._stop_revision_blink()
            badge = source_badge(result, lang)
            if result is None or (result.state in ("current", "update") and not badge):
                # Never fall through to the legacy green success text without two verified heads.
                from oscam_revision import RevisionResult
                result = RevisionResult("invalid")
            # Compare the immutable result, never the translated, timestamped HTML.
            log_change = not refresh_only and result != getattr(self, "_last_logged_revision", None)
            if log_change:
                self._last_logged_revision = result
                self._pending_oscam_info_html = self._pending_revision_update_line = None
                self._last_oscam_info_html = None
            if result.state not in ("current", "update"):
                reason = comparison_reason(result, lang)
                text = f"OSCam · {reason}"
                if result.state in ("history", "local") and result.remote and result.remote_rev:
                    # A verified upstream does not imply a matching local HEAD.
                    text += " · "
                    if result.local and result.local_rev:
                        text += f"r{result.local_rev} · {result.local[:10]} → "
                    text += f"{message(lang, 'base')} · r{result.remote_rev} · {result.remote[:10]}"
                elif result.remote:
                    text += " · " + result.display()
                online_text = online_only_status(result, lang)
                preview = mirror_status(result, lang)
                if preview:
                    text, color, icon, severity = preview[0], "#ffaa00", "ℹ", "info"
                elif online_text is not None:
                    text, color, icon, severity = online_text, "#00FF00", "ℹ", "info"
                else:
                    color, icon, severity = "#ffaa00", "⚠", "warning"
                label = getattr(self, "status_label", None)
                if label is not None:
                    fit_revision_label(label, badge if badge is not None else
                                       f'<span style="color:{color}">{icon} {text}</span>')
                    tooltip = preview[1] if preview else text
                    if result.local and result.remote:
                        tooltip += "\n" + message(lang, "commits").format(local=result.local, remote=result.remote)
                    heads = getattr(result, "heads", ())
                    if len(heads) == 2 and heads[0] != heads[1]:
                        tooltip += f"\nStreamboard · {heads[0]}\nGitHub · {heads[1]}"
                    label.setToolTip(tooltip)
                    label.show()
                log_html = None
                if online_text is not None:
                    from datetime import datetime
                    timestamp = datetime.now().strftime("%H:%M:%S")
                    log_html = online_only_info_html(
                        result, lang, timestamp, 100,
                    )
                self._last_oscam_info_html = log_html or f'<div style="color:{color}">{icon} {text}</div>'
                if getattr(self, "_pending_oscam_info_html", None):
                    self._pending_oscam_info_html = self._last_oscam_info_html
                if log_change:
                    if getattr(self, "_system_check_display_finished", False):
                        if log_html is not None:
                            self.append_info(getattr(self, "info_text", None), log_html, "html")
                        else:
                            self.append_info(getattr(self, "info_text", None), text, severity)
                    else:
                        self._pending_oscam_info_html = self._last_oscam_info_html
                if badge and not refresh_only and hasattr(self, "_maybe_start_revision_blink"):
                    self._maybe_start_revision_blink()
                return

            from datetime import datetime

            txt = revision_texts[lang]
            timestamp = datetime.now().strftime("%H:%M:%S")
            self.last_timestamp = timestamp  # Für Sprachwechsel speichern!

            # Keep the remote revision separate until a local Git read confirms it.
            old_rev = result.local_rev if result else getattr(self, "current_rev", "?")
            summary = result.display() if result else f"r{old_rev} → r{new_rev}"
            if result and getattr(self, "status_label", None) is not None:
                self.status_label.setToolTip(message(lang, "commits").format(local=result.local, remote=result.remote))

            self.last_remote_rev = new_rev

            # OSCam-Revision-Update am Ende des Systemchecks ausgeben.
            if update_available and new_rev and log_change:
                import html

                revision_line = (
                    '<div style="width:100%; text-align:left; margin:6px 0; '
                    'font-family:Arial,Segoe UI,sans-serif; '
                    'font-size:26px; font-weight:bold; color:#FFAA00;">'
                    f'🚀 [{html.escape(timestamp)}] {html.escape(_gui_action_text(self, "revision_available"))} '
                    f'({html.escape(summary)})'
                    '</div>'
                )

                if getattr(self, "_system_check_display_finished", False):
                    if hasattr(self, "append_info") and getattr(self, "info_text", None):
                        self.append_info(self.info_text, revision_line, "html")
                    self._pending_revision_update_line = None
                else:
                    self._pending_revision_update_line = revision_line

            # --- System Sound Helper ---
            def play_system_sound(sound_type="info"):
                safe_play = globals().get("safe_play")
                if safe_play:
                    sounds = {
                        "update": "dialog-information.oga",
                        "error": "dialog-error.oga",
                        "beep": "bell.oga",
                    }
                    safe_play(sounds.get(sound_type, "complete.oga"))

            # --- Status Label ---
            status_label = getattr(self, "status_label", None)
            msg = txt["oscam_uptodate"]

            def set_status_ui():
                if status_label:
                    fit_revision_label(status_label, badge)
                    status_label.show()

            if update_available:
                set_status_ui()
                if log_change:
                    play_system_sound("update")

            else:
                set_status_ui()

                # Status und aktuell ausgewählte OSCam-Git-URL im großen Infoscreen anzeigen.
                # Nicht die Origin-URL von TEMP_REPO verwenden: Diese kann von der
                # in der GUI ausgewählten OSCam-Quelle abweichen.
                git_url = message(lang, "unknown")

                try:
                    selected_url = get_selected_stream_repo_url()
                    if selected_url:
                        git_url = str(selected_url).strip() or message(lang, "unknown")
                except Exception:
                    pass

                # Fallback: URL des lokalen Streamboard-Repositories, falls die
                # GUI-Konfiguration keine ausgewählte Quelle liefern konnte.
                if git_url == message(lang, "unknown"):
                    try:
                        origin = git_command(
                            ["remote", "get-url", "origin"],
                            cwd=TEMP_REPO,
                            allowed_returncodes=(0, 1),
                        )
                        git_url = (origin.stdout or "").strip() or message(lang, "unknown")
                    except Exception:
                        pass

                import html

                # Status zusätzlich im großen Infoscreen anzeigen.
                # HTML-Inhalte sicher maskieren; die Git-URL bleibt erhalten.
                oscam_info_html = (
                    f'<div style="width:100%; text-align:left;">'
                    f'<span style="font-size:26px; font-weight:bold; color:#00FF00;">'
                    f'✅ [{html.escape(str(timestamp))}] '
                    f'{html.escape(str(msg))} </span>'
                    f'<span style="font-size:26px; font-weight:bold; color:#F70606;">'
                    f'(r{html.escape(str(old_rev))})</span><br>'
                    f'<span style="font-size:36px; font-weight:bold; color:#FF0000;">'
                    f'{html.escape(message(lang, "source"))} · </span>'
                    f'<span style="font-size:36px; font-weight:bold; color:#00FF00;">'
                    f'{html.escape(str(git_url))}</span>'
                    f'</div>'
                )

                self._last_oscam_info_html = oscam_info_html
                if getattr(self, "_pending_oscam_info_html", None):
                    self._pending_oscam_info_html = self._last_oscam_info_html

                if log_change:
                    if getattr(self, "_system_check_display_finished", False):
                        self.append_info(
                            getattr(self, "info_text", None),
                            oscam_info_html,
                            "html",
                        )
                    else:
                        self._pending_oscam_info_html = oscam_info_html


                if log_change and not new_rev:
                    play_system_sound("error")

            if not refresh_only and hasattr(self, "_maybe_start_revision_blink"):
                self._maybe_start_revision_blink()


    def trigger_alert_animation(self, widget):
        """Lässt ein Widget dezent rot pulsieren."""
        effect = QGraphicsColorizeEffect(widget)
        widget.setGraphicsEffect(effect)

        self.pulse_anim = QPropertyAnimation(effect, b"color")
        self.pulse_anim.setDuration(1200)
        self.pulse_anim.setStartValue(QColor(Qt.GlobalColor.transparent))
        self.pulse_anim.setEndValue(QColor(255, 50, 50))  # Softes Rot
        self.pulse_anim.setEasingCurve(QEasingCurve.Type.InOutQuad)
        self.pulse_anim.setLoopCount(-1)  # Unendlich
        self.pulse_anim.start()

    def upload_progress_with_speed(self, current, total):
        """Aktualisiert Progressbar und zeigt Live-Speed im Log an."""
        import time

        # Initialisierung beim ersten Aufruf
        if not hasattr(self, "_upload_start_time") or current <= 0:
            self._upload_start_time = time.time()
            self._last_printed_second = 0

        # Progressbar füllen
        if total > 0:
            percent = int((current / total) * 100)
            self.progress_bar.setValue(percent)

        # Geschwindigkeit berechnen (alle 0.5 Sekunden aktualisieren)
        elapsed = time.time() - self._upload_start_time
        if elapsed > 0.5:
            speed_kb = (current / 1024) / elapsed
            speed_text = (
                f"🚀 Upload: {speed_kb:.2f} KB/s ({current/1024:.1f} KB übertragen)"
            )

            # Schreibt die Info in das Log-Fenster (überschreibt die letzte Zeile nicht,
            # aber wir können eine Status-Zeile im GUI-Label nutzen oder im Log-Anhängen)
            if int(elapsed) > self._last_printed_second:
                self.append_info(self.info_text, speed_text, "info")
                self._last_printed_second = int(elapsed)

    def update_in_progress(self):
        return getattr(self, "_update_task", None) is not None or getattr(self, "_update_restarting", False)

    def cancel_update(self):
        worker = getattr(self, "_update_task", None)
        if worker is not None:
            worker.requestInterruption()

    def _start_update_task(self, action, completed, *, progress=None):
        if closing(self) or self.update_in_progress():
            return False
        worker = _UpdateTask(self, action)
        self._update_task = worker
        queued = Qt.ConnectionType.QueuedConnection
        if progress is not None:
            worker.progress.connect(progress, queued)
        worker.log.connect(self._update_log, queued)

        def finish():
            self._update_task = None
            try:
                if closing(self) and progress is None:
                    self._update_dialog_active = False
                    return
                if progress is not None and not worker.isInterruptionRequested():
                    ok = worker.result and worker.error is None and worker.failure_detail is None
                    safe_play("success" if ok else "error")
                if worker.failure_detail is not None:
                    self._update_failure(*worker.failure_detail)
                result = worker.result
                if progress is not None and (worker.failure_detail is not None or worker.isInterruptionRequested()):
                    result = None
                completed(result, worker.error)
            finally:
                worker.action = None
                worker.deleteLater()

        worker.finished.connect(finish, queued)
        if progress is not None:
            safe_play("start")
        worker.start()
        return True

    def _update_log(self, message, level):
        window = getattr(self, "_installation_window", None)
        if window is not None:
            window.append_event(str(message))

    def _update_failure(self, title, detail):
        window=getattr(self,"_installation_window",None)
        if window is None:
            QMessageBox.critical(self, title, detail)
            return
        window.append_event(str(title)+"\n"+str(detail))
        window.show()
        window.raise_()

    def plugin_update_action(self, latest_version=None, progress_callback=None):
        """Start the existing signed update transaction off the GUI thread."""
        from pathlib import Path

        if closing(self) or self.update_in_progress() or getattr(self, "_update_authorizing", False):
            return False
        project_dir = Path(__file__).resolve().parent
        self._update_authorizing = True
        try:
            if not self._has_project_write_access(project_dir):
                msg_box = QMessageBox(self)
                msg_box.setWindowTitle(
                    _gui_action_text(self, "admin_title")
                )
                msg_box.setText(
                    _gui_action_text(self, "admin_question")
                )

                yes_button = msg_box.addButton(
                    _gui_action_text(self, "admin_yes"),
                    QMessageBox.ButtonRole.YesRole,
                )
                no_button = msg_box.addButton(
                    _gui_action_text(self, "admin_no"),
                    QMessageBox.ButtonRole.NoRole,
                )

                msg_box.setDefaultButton(yes_button)
                msg_box.setEscapeButton(no_button)
                msg_box.exec()

                if msg_box.clickedButton() != yes_button:
                    return False

                restart_result = self.restart_application_elevated(
                    perform_update=True
                )

                if restart_result != "already_elevated":
                    return False

        finally:
            self._update_authorizing = False

        # The release builder reads these literal path policies from this method.
        protected_dirs = {
            "speedy_oscam_build",
            "speedy_bootstrap",
            "portable",
            "backup",
            ".git",
            "oscam-emu-git",
            "streamboard-git",
            "__pycache__",
            ".venv",
            "venv",
        }

        protected_files = {
            "Noto_Color_Emoji.zip",
            "oscam_emu_toolkit2.png",
            "oscam-patch-generator.png",
            "speedy_oscam_managert.png",
            "final-oscam-emu-patch-maker.png",
            "final-englisch.png",
            "speedy_banner.png",
            "README.md",
            "version.txt",
            "config.json",
            "settings.json",
            "github_config.json",
            "github_upload_config.json",
            "install_counter.txt",
            "oscam_rev.txt",
        }

        custom_keys = (
            "s3_custom_path",
            "ncam_custom_path",
            "s4_custom_path",
        )

        language = str(getattr(self, "LANG", "de"))

        from update_changelog import installation_window
        from release_text import label as release_label
        window = installation_window(self, language, latest_version)
        self._installation_window = window

        def finish_window():
            self._installation_window = None
            window.close()
            window.deleteLater()

        def present_progress(value, message):
            window.advance(value)
            timestamp = QTime.currentTime().toString("HH:mm:ss")
            self._update_log(f"🔄 [{timestamp}] {release_label(language, 'update')} {value}% – {message}", "info")

        def complete(success, error):
            if error is not None:
                self._update_failure(
                    _gui_action_text(language, "update_error_title"),
                    _gui_action_text(language, "update_failed_detail", error=error),
                )
            if not success or error is not None:
                self._installation_window = None
                window.finished.connect(window.deleteLater)
                window.show()
                return
            finish_window()
            if not closing(self):
                self._offer_update_restart()

        started = self._start_update_task(
            lambda worker: self._perform_plugin_update(
                project_dir, latest_version, APP_VERSION, language,
                protected_dirs, protected_files, custom_keys, worker.progress.emit,
                worker.report_failure, worker.log.emit, worker.checkpoint,
            ),
            complete, progress=present_progress,
        )
        if not started:
            finish_window()
        return started

    def _offer_update_restart(self):
        from PyQt6.QtWidgets import QApplication, QMessageBox
        from first_start import restart_gui

        self._update_log(_gui_action_text(self, "update_completed"), "success")
        msg_box = QMessageBox(self)
        msg_box.setIcon(QMessageBox.Icon.Question)
        msg_box.setWindowTitle(
            _gui_action_text(self, "update_success_title")
        )
        msg_box.setText(
            _gui_action_text(self, "update_restart_question")
        )

        yes_btn = msg_box.addButton(
            _gui_action_text(self, "restart_yes"),
            QMessageBox.ButtonRole.YesRole,
        )
        msg_box.addButton(
            _gui_action_text(self, "restart_no"),
            QMessageBox.ButtonRole.NoRole,
        )

        msg_box.setDefaultButton(yes_btn)
        msg_box.exec()

        should_restart = msg_box.clickedButton() == yes_btn

        if should_restart:
            def launch():
                try:
                    self._update_process = restart_gui()
                except Exception as restart_error:
                    QMessageBox.critical(
                        self, _gui_action_text(self, "restart_failed_title"),
                        _gui_action_text(self, "restart_failed_detail", error=restart_error),
                    )
                    return False

                self._update_restarting = True
                def finish_restart():
                    self.close()  # closeEvent stops the controller and syncs QSettings
                    QApplication.quit()
                manager = getattr(self, "sound_manager", None)
                if manager is not None:
                    try:
                        manager.finish_with_exit(finish_restart)
                        return
                    except (OSError, RuntimeError):
                        # The replacement is already waiting for this process to exit.
                        pass
                finish_restart()

            return when_idle(self, launch)

    @staticmethod
    def _perform_plugin_update(project_dir, latest_version, current_version, language,
                               protected_dirs, protected_files, custom_keys,
                               update_progress, report_failure, report_log, checkpoint):
        """Use the shared Qt-free update installation service."""
        from application_services import UpdateInstallationService
        service = UpdateInstallationService()
        preview = service.preview(project_dir, current_version, latest_version)
        return service.install(
            project_dir, current_version, latest_version, preview["confirmation_token"],
            language=language, protected_dirs=protected_dirs,
            protected_files=protected_files, custom_keys=custom_keys,
            update_progress=update_progress, report_failure=report_failure,
            report_log=report_log, checkpoint=checkpoint, text=_gui_action_text,
        )

    def ask_for_update(self, latest_version):
        """Fragt nach Update mit Sound und bereitet die Regenbogen-Bar vor."""
        from PyQt6.QtCore import QTimer
        from update_changelog import confirm_update

        if self.update_in_progress():
            return

        pbar = getattr(self, "progress_bar", None)
        if "safe_play" in globals():
            safe_play("dialog-information.oga")

        if confirm_update(
            self, latest_version, _gui_action_text(self, "offer_update_title"),
            _gui_action_text(self, "offer_update_question", latest_version=latest_version),
        ):
            # Regenbogen-Style sofort anwenden
            if pbar:
                rainbow = (
                    "qlineargradient(x1:0, y1:0, x2:1, y2:0, "
                    "stop:0.0 #FF0000, stop:0.2 #FF7F00, stop:0.4 #FFFF00, "
                    "stop:0.6 #00FF00, stop:0.8 #0000FF, stop:1.0 #8B00FF);"
                )
                pbar.setStyleSheet(
                    f"QProgressBar {{ text-align: center; font-weight: 900; color: black; background: #111; border: 2px solid #222; }} "
                    f"QProgressBar::chunk {{ background: {rainbow}; }}"
                )
                pbar.setFormat(_gui_action_text(self, "command_starting"))
                pbar.setValue(5)
                pbar.show()

            QTimer.singleShot(200, lambda: self.plugin_update_action(latest_version))

    @staticmethod
    def start_update(self):
        print(_gui_action_text(self, "start_update_log"))

    def run_background_task(self, fn, *args, **kwargs):
        """Startet eine Funktion im Hintergrund und steuert die Progressbar"""
        self.progress_bar.setValue(0)
        self.progress_bar.show()

        self.worker = TaskWorker(fn, *args, **kwargs)
        self.worker.progress.connect(self.progress_bar.setValue)
        self.worker.info.connect(
            lambda txt, lvl: self.append_info(self.info_text, txt, lvl)
        )
        start_owned(self, self.worker)

    def run_command(self, cmd, cwd=None):
        """Führt Befehle aus und gibt das Ergebnis als String zurück."""
        import subprocess

        try:
            if isinstance(cmd, str):
                import shlex
                command = shlex.split(cmd, posix=(os.name != "nt"))
            else:
                command = list(cmd)

            result = subprocess.run(
                command,
                cwd=cwd,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                shell=False,
                check=False,
            )

            stdout = (result.stdout or "").strip()
            stderr = (result.stderr or "").strip()
            if result.returncode != 0:
                # Diagnose enthält Exit-Code und bevorzugt stderr; einige Tools
                # schreiben ihre Fehlermeldung allerdings nach stdout.
                detail = stderr or stdout
                if not detail:
                    detail = (
                        _gui_action_text(self, "command_no_details")
                    )
                command_text = " ".join(str(part) for part in command)
                is_de = getattr(self, "current_language", "DE") == "DE"
                if is_de:
                    message = (
                        f"❌ Befehlsfehler (Exit-Code {result.returncode}): "
                        f"{command_text}\n{detail}"
                    )
                    if cwd:
                        message += f"\nArbeitsverzeichnis: {cwd}"
                else:
                    message = (
                        f"❌ Command failed (exit code {result.returncode}): "
                        f"{command_text}\n{detail}"
                    )
                    if cwd:
                        message += f"\nWorking directory: {cwd}"
                self.log(message, "error")
                return ""

            return stdout
        except FileNotFoundError as e:
            is_de = getattr(self, "current_language", "DE") == "DE"
            message = (
                _gui_action_text(self, "command_not_found", error=e)
            )
            self.log(message, "error")
            return ""
        except Exception as e:
            is_de = getattr(self, "current_language", "DE") == "DE"
            message = (
                _gui_action_text(self, "command_system_error", error=e)
            )
            self.log(message, "error")
            return ""

    def change_old_patch_dir(self, info_widget=None, progress_callback=None):
        """
        Ändert den Speicherort des alten Patch-Ordners mit Neon-Regenbogen-Progress.
        Text bleibt am Ende 3 Sekunden stehen, bevor der Balken zurückgesetzt wird.
        """

        # --- Final Label ausblenden ---
        if hasattr(self, "hide_final_label"):
            self.hide_final_label()
        elif hasattr(self, "final_label") and self.final_label:
            self.final_label.hide()
        
        from PyQt6.QtWidgets import QFileDialog, QApplication
        from PyQt6.QtCore import QTimer
        import json, os

        widget = info_widget or getattr(self, "info_text", None)
        lang = str(getattr(self, "LANG", "de")).lower()[:2]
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

        # -------------------------------
        # Helper-Funktionen
        # -------------------------------
        def log(text, level="info"):
            if widget and hasattr(self, "append_info"):
                self.append_info(widget, text, level)

        def set_progress(val, text=None):
            if not pbar: return
            pbar.setStyleSheet(STYLE_NEON.format(text_color="black", chunk_color=RAINBOW_GRADIENT))
            pbar.show()
            pbar.setValue(val)
            if text: pbar.setFormat(text)
            QApplication.processEvents()
            if progress_callback:
                try: progress_callback(val)
                except: pass

        def finalize_pbar(text, visible_seconds=3):
            if not pbar: return
            pbar.setStyleSheet(STYLE_NEON.format(text_color="black", chunk_color=RAINBOW_GRADIENT))
            pbar.setValue(100)
            pbar.setFormat(text)
        
            # Nach 3 Sekunden Chunk transparent, Value auf 0
            QTimer.singleShot(visible_seconds * 1000, lambda: pbar.setStyleSheet(
                STYLE_NEON.format(text_color="black", chunk_color="transparent")
            ))
            QTimer.singleShot(visible_seconds * 1000, lambda: pbar.setValue(0))
            if progress_callback:
                QTimer.singleShot(visible_seconds * 1000, lambda: progress_callback(0))

        # -------------------------------
        # START
        # -------------------------------
        if pbar:
            set_progress(10, "📂 " + (_gui_action_text(self, "folder_select")))

        # Nutzt Standard-Pfad falls OLD_PATCH_DIR nicht gesetzt
        start_dir = getattr(self, "OLD_PATCH_DIR", os.path.dirname(os.path.realpath(__file__)))
        from live_console import label
        new_dir = QFileDialog.getExistingDirectory(self, label(self, 3), start_dir)

        if new_dir:
            if pbar:
                set_progress(50, "🔄 " + (_gui_action_text(self, "folder_updating")))
        
            try:
                from config_manager import _update_preferences
                current_cfg = _update_preferences(CONFIG_FILE, {"s3_patch_path": new_dir})
                # Pfade aktualisieren
                self.OLD_PATCH_DIR = new_dir
                self.OLD_PATCH_FILE = os.path.join(new_dir, "oscam-emu.patch")
                self.ALT_PATCH_FILE = os.path.join(new_dir, "oscam-emu.patch.alt")
                self.PATCH_MANAGER_OLD = os.path.join(new_dir, "oscam_patch_manager_old.py")
                self.CONFIG_OLD = os.path.join(new_dir, "config_old.json")
                self.GITHUB_CONFIG_OLD = os.path.join(new_dir, "github_upload_config_old.json")

                self.cfg = current_cfg
                self.current_config = current_cfg

                success_msg = _gui_action_text(self, "folder_changed", new_dir=new_dir)
                log(success_msg, "success")
                if pbar:
                    finalize_pbar("✅ " + (_gui_action_text(self, "action_saved")))
                if "safe_play" in globals():
                    safe_play("complete.oga")

            except Exception as e:
                log(_gui_action_text(self, "folder_change_error", error=e), "error")
                if pbar:
                    finalize_pbar("❌ " + str(e))
                if "safe_play" in globals():
                    safe_play("dialog-error.oga")
        else:
            log(_gui_action_text(self, "action_cancelled_log"), "info")
            if pbar:
                finalize_pbar("ℹ️ " + (_gui_action_text(self, "action_cancelled")))

    def update_plugin_button_state(self):
        """Aktualisiert den Text und die Farbe des Update-Buttons."""
        btn_data = self.option_buttons.get("plugin_update")
        if not btn_data:
            return
        btn = btn_data[0]

        lang = str(getattr(self, "LANG", "de")).lower()
        t = TEXTS.get(lang, TEXTS.get("de", {}))

        cv = APP_VERSION.lstrip("v")
        lv = (getattr(self, "latest_version", cv) or cv)

        if Version(lv) > Version(cv):
            txt = t.get("state_plugin_update_available", "Update: {current} → {latest}")
            btn.setText(txt.format(current=cv, latest=lv))
            btn.setStyleSheet(
                "background-color: #d35400; color: white; font-weight: bold;"
            )
        else:
            txt = t.get("state_plugin_uptodate", "v{version} aktuell")
            btn.setText(txt.format(version=cv))
            btn.setStyleSheet(
                "background-color: #1E90FF; color: white; font-weight: bold;"
            )

    def fetch_latest_version(self):
        """Vergleicht lokale APP_VERSION mit version.txt auf GitHub"""
        import requests
        from packaging.version import Version

        widget = getattr(self, "info_text", None)

        def log(text_key, level="info", **kwargs):
            text_template = TEXTS.get(self.LANG, TEXTS["en"]).get(text_key, text_key)
            text = text_template.format(**kwargs)

            if isinstance(widget, QTextEdit):
                self.append_info(widget, text, level)
                QApplication.processEvents()
            else:
                print(f"[{level.upper()}] {text}")

        try:
            url = "https://raw.githubusercontent.com/speedy005/oscam_patch_manager_new/master/version.txt"
            resp = requests.get(url, timeout=10)
            resp.raise_for_status()

            latest = resp.text.strip()
            self.latest_version = latest

            if Version(latest) > Version(APP_VERSION):
                log("github_version_available", "info", version=latest)
                self.ask_for_update(latest)  # 👈 wichtig
            else:
                log("update_current_version", "success", version=APP_VERSION)

        except Exception as e:
            log("github_version_fetch_failed", "warning", error=str(e))

    def fetch_latest_github_version(self):
        """
        Holt die neueste Version von GitHub (version.txt) und aktualisiert self.latest_version.
        """
        try:
            import requests

            url = "https://raw.githubusercontent.com/speedy005/oscam_patch_manager_new/master/version.txt"
            resp = requests.get(url, timeout=10)
            resp.raise_for_status()
            version = resp.text.strip().lstrip("v")  # "v1.4.7" → "1.4.7"
            self.latest_version = version

            self.append_info(
                self.info_text, _gui_action_text(self, "github_version_log", version=version), "info"
            )

            # Button-Zustand aktualisieren
            self.update_plugin_button_state()
            return version

        except Exception as e:
            self.append_info(
                self.info_text,
                _gui_action_text(self, "github_version_error_log", error=e),
                "error",
            )
            self.latest_version = None
            self.update_plugin_button_state()
            return None

    def plugin_update_button_clicked(
        self, checked=False, info_widget=None, progress_callback=None
    ):
        """
        Geprüfter Update-Callback mit Regenbogen-Progress und schwarzem Text (DE/EN).
        Zentrierte Log-Ausgabe und korrekte URL-Verarbeitung.
        Erzwingt Ja/Nein Buttons passend zur gewählten Sprache.
        """

        if self.update_in_progress():
            return False

        # --- Final Label sofort ausblenden ---
        if hasattr(self, "hide_final_label"):
            self.hide_final_label()
        elif hasattr(self, "final_label") and self.final_label:
            self.final_label.hide()
        from PyQt6.QtWidgets import QTextEdit
        from PyQt6.QtGui import QTextCursor
        import re

        # --- 1. SPRACHE & PROGRESSBAR SETUP ---
        lang_key = getattr(self, "LANG", "de").lower()
        is_de = lang_key == "de"
        widget = info_widget or getattr(self, "info_text", None)
        pbar = getattr(self, "progress_bar", None)

        if pbar:
            rainbow = (
                "qlineargradient(x1:0, y1:0, x2:1, y2:0, "
                "stop:0.0 #FF0000, stop:0.2 #FF7F00, stop:0.4 #FFFF00, "
                "stop:0.6 #00FF00, stop:0.8 #0000FF, stop:1.0 #8B00FF);"
            )
            pbar.setStyleSheet(
                f"""
                QProgressBar {{
                    text-align: center; font-weight: bold; border: 2px solid #222;
                    border-radius: 6px; background-color: #111; color: black; font-size: 11pt;
                }}
                QProgressBar::chunk {{ background-color: {rainbow}; border-radius: 4px; }}
                """
            )
            msg_check = _gui_action_text(self, "check_updates")
            pbar.setFormat(f"{msg_check} %p%")
            pbar.setValue(0)
            pbar.show()

        # Version-Klasse (Fallback)
        try:
            from packaging.version import Version
        except ImportError:

            class Version:
                def __init__(self, v):
                    self.v = [int(x) for x in re.findall(r"\d+", str(v))]

                def __gt__(self, other):
                    return self.v > other.v

                def __lt__(self, other):
                    return self.v < other.v

                def __eq__(self, other):
                    return self.v == other.v

        def log(text_key, level="info", **kwargs):
            lang_dict = (
                globals()
                .get("TEXTS", {})
                .get(lang_key, globals().get("TEXTS", {}).get("en", {}))
            )
            text_template = lang_dict.get(text_key, text_key)

            try:
                safe_kwargs = {
                    "current": APP_VERSION,
                    "latest": getattr(self, "latest_version", "???"),
                }
                safe_kwargs.update(kwargs)
                text = text_template.format(**safe_kwargs)
            except:
                text = text_template

            if isinstance(widget, QTextEdit):
                self.append_info(widget, text, level)
    
        log("update_check_start", "info")
        if pbar:
            pbar.setValue(20)

        def completed(latest_str, error):
            try:
                if error is not None:
                    raise error
                current_str = (
                    APP_VERSION
                    .strip()
                    .lower()
                    .replace("v", "")
                    .strip()
                )

                self.latest_version = latest_str
                v_latest = Version(latest_str)
                v_current = Version(current_str)

                if pbar:
                    pbar.setValue(60)

                # --- 3. VERGLEICH & MESSAGEBOX ---
                if v_latest > v_current:
                    safe_play("info")
                    log("update_found", "warning", latest=latest_str, current=current_str)

                    if pbar:
                        pbar.setValue(80)
                        msg_up = _gui_action_text(self, "check_update_available")
                        pbar.setFormat(f"✨ {msg_up} (v{latest_str})")

                    lang_dict = globals().get("TEXTS", {}).get(lang_key, {})
                    msg_title = lang_dict.get("update_box_title", "Update")
                    msg_body = lang_dict.get("update_box_msg", "Update?").format(
                        latest=latest_str, current=current_str
                    )

                    from update_changelog import confirm_update

                    if confirm_update(self, latest_str, msg_title, msg_body):
                        if hasattr(self, "plugin_update_action"):
                            self.plugin_update_action(latest_version=latest_str)
                    else:
                        log("update_declined", "info")
                        if pbar:
                            pbar.setValue(100)
                else:
                    # Aktuell
                    if pbar:
                        pbar.setFormat(
                            _gui_action_text(self, "check_up_to_date", current_str=current_str)
                        )
                        pbar.setValue(100)
                    safe_play("success")
                    log("update_no_update", "success")

            except Exception as e:
                error_label = _gui_action_text(self, "action_error")
                safe_play("error")
                log("update_fail", "error", error=str(e))
                if pbar:
                    pbar.setStyleSheet("QProgressBar { color: red; font-weight: bold; }")
                    pbar.setFormat(f"❌ {error_label}: {str(e)[:50]}")
                    pbar.setValue(100)

            # Timer zum Aufräumen
            from PyQt6.QtCore import QTimer

            QTimer.singleShot(
                4000,
                lambda: None if self.update_in_progress() else (
                    self.pbar_idle()
                    if hasattr(self, "pbar_idle")
                    else (pbar.hide() if pbar else None)
                ),
            )

            # UI Color Fix für Hover-Effekte
            if hasattr(self, "repaint_ui_colors"):
                self.repaint_ui_colors()

        return self._start_update_task(lambda worker: _read_update_version(), completed)

    def check_for_update_on_start(self):
        """
        Vervollständigt den Log voll übersetzbar.
        Finalisiert den System-Check mit der korrekten Konfiguration aus der JSON.
        """
        import sys

        if ("--perform-update" in sys.argv or self.update_in_progress()
                or getattr(self, "_update_dialog_active", False)):
            return
        self._update_dialog_active = True

        # Nutzen der im Skript definierten Version-Klasse als Fallback
        try:
            from packaging.version import Version
        except ImportError:
            Version = globals().get("Version")

        txt = getattr(self, "TEXT", {})

        # --- ZENTRALE FORMATIERUNG ---
        SZ_BIG = "30px"  # Orange Titel
        SZ_NORM = "24px"  # Standard-Inhalte
        F_FAMILY = "'Arial', sans-serif"

        C_ORANGE = "#F37804"
        C_GREEN = "#00FF00"
        C_BLUE = "#00ADFF"
        C_LINE = "#808080"

        def completed(latest_v, error):
            try:
                if error is not None:
                    raise error
                current_v = APP_VERSION.strip().lstrip("v")

                output = []

                # --- LOGIK: VERSION VERGLEICHEN ---
                is_new = False
                try:
                    is_new = Version(latest_v) > Version(current_v)
                except Exception:
                    is_new = latest_v != current_v

                if is_new:
                    # --- FALL: UPDATE VERFÜGBAR ---
                    label = txt.get("new_version_available", "Update verfügbar")
                    output.append(
                        f'<span style="font-family:{F_FAMILY}; font-size:{SZ_BIG}; color:{C_ORANGE}"><b>➔ {label}: v{latest_v}</b></span>'
                    )

                    if hasattr(self, "btn_update"):
                        btn_tpl = txt.get("upd_btn_new", "Update verfügbar: v{v}")
                        btn_txt = btn_tpl.format(v=latest_v, latest=latest_v)
                        self.btn_update.setText(btn_txt)
                        # WICHTIG: Farbe setzen, aber Größe stabil halten (Fixed-Policy vorausgesetzt)
                        self.btn_update.setStyleSheet(
                            f"color: {C_ORANGE}; font-weight: bold; border: 1px solid {C_ORANGE}; border-radius: 5px;"
                        )
            
                
                # --- FALL: KEIN UPDATE ---
                else:
                    output.append(
                        f'<div style="font-family:{F_FAMILY}; font-size:{SZ_NORM}; '
                        f'color:{C_GREEN}; text-align:left;"><b>'
                        f'{txt.get("no_update_found", "Kein Update vorhanden....")}'
                        f'</b></div>'
                    )

                    upd_ok_msg = txt.get("upd_ok", "Plugin ist aktuell")
                    output.append(
                        f'<div style="font-family:{F_FAMILY}; font-size:{SZ_NORM}; '
                        f'color:{C_BLUE}; text-align:left;"><b>'
                        f'✅ {upd_ok_msg} (Version: {current_v})'
                        f'</b></div>'
                    )

                    if hasattr(self, "btn_update"):
                        btn_curr_tpl = txt.get("upd_btn_current", "v{v} (Aktuell)")
                        btn_curr_txt = btn_curr_tpl.format(v=current_v, current=current_v)
                        self.btn_update.setText(btn_curr_txt)
                        self.btn_update.setStyleSheet(
                            "color: #00FF00; font-weight: bold; "
                            "border: 1px solid #00FF00; border-radius: 5px;"
                        )

                # --- KONFIGURATIONS-BLOCK ---
                output.append(
                    f'<div style="color:{C_LINE}; text-align:left;">{"-" * 45}</div>'
                )
                output.append(
                    f'<div style="font-family:{F_FAMILY}; font-size:{SZ_BIG}; '
                    f'color:{C_ORANGE}; text-align:left;"><b>'
                    f'{txt.get("active_conf", "🛠️ Aktive Konfiguration:")}'
                    f'</b></div>'
                )

                # Sicherer Zugriff auf Config
                cfg_obj = getattr(self, "cfg", {})
                from html import escape
                from patch_status import display_author
                author = escape(display_author(
                    getattr(self, "patch_modifier", "") or cfg_obj.get("patch_modifier"), self.LANG
                ))
                repo_url = cfg_obj.get(
                    "EMUREPO",
                    getattr(self, "EMUREPO", "https://github.com/speedy005/Oscam-emu.git"),
                )

                output.append(
                    f'<div style="font-family:{F_FAMILY}; font-size:{SZ_NORM}; '
                    f'color:{C_GREEN}; text-align:left;"><b>'
                    f'👤 {txt.get("patch_author", "Patch Autor")}: {author}'
                    f'</b></div>'
                )
                output.append(
                    f'<div style="font-family:{F_FAMILY}; font-size:{SZ_NORM}; '
                    f'color:{C_BLUE}; text-align:left;"><b>'
                    f'🌐 {txt.get("repository", "Repository")}: {escape(str(repo_url))}'
                    f'</b></div>'
                )
                output.append(
                    f'<div style="color:{C_LINE}; text-align:left;">{"-" * 45}</div>'
                )

                # OSCam-Status direkt unter der Abschluss-Trennlinie anzeigen
                oscam_html = getattr(self, "_pending_oscam_info_html", None)
                if oscam_html:
                    output.append(oscam_html)
                    self._pending_oscam_info_html = None

                # Log ausgeben
                if hasattr(self, "append_info") and hasattr(self, "info_text"):
                    self.append_info(self.info_text, "\n".join(output), "html")

                if is_new:
                    self.show_update_dialog(latest_v, current_v)

                # This check compares application versions, not OSCam revisions.
                if is_new:
                    from datetime import datetime
                    import html

                    timestamp = datetime.now().strftime("%H:%M:%S")
                    versions = txt.get("state_plugin_update_available", "{current} → {latest}").format(
                        current=f"v{current_v}", latest=f"v{latest_v}"
                    )
                    revision_line = (
                        '<div style="width:100%; text-align:left; margin:6px 0; '
                        'font-family:Arial,Segoe UI,sans-serif; '
                        'font-size:26px; font-weight:bold; color:#FFAA00;">'
                        f'🚀 [{html.escape(timestamp)}] {html.escape(versions)}'
                        '</div>'
                    )
                    if hasattr(self, "append_info") and getattr(self, "info_text", None):
                        self.append_info(self.info_text, revision_line, "html")

            except Exception as e:
                if "safe_play" in globals():
                    safe_play("dialog-error.oga")

                from html import escape
                reason = str(e) or type(e).__name__
                template = txt.get("update_error")
                err_lbl = escape(template.format(error=reason) if template else
                                 _gui_action_text(self, "update_failed_detail", error=reason))
                if hasattr(self, "append_info"):
                    self.append_info(
                        self.info_text,
                        f'<span style="font-family:{F_FAMILY}; '
                        f'font-size:{SZ_NORM}; color:red;"><b>'
                        f'➔ {err_lbl}</b></span>',
                        "html",
                    )
            finally:
                from PyQt6.QtCore import QTimer
                QTimer.singleShot(
                    1000, lambda: setattr(self, "_update_dialog_active", False)
                )


        if not self._start_update_task(lambda worker: _read_update_version(), completed):
            self._update_dialog_active = False

    def on_button_clicked(self, key, func):
        self.set_active_button(key)
        self.run_action(func)

    def close_with_confirm(self):
        """
        Zeigt eine sprachabhängige Bestätigungsabfrage beim Beenden.
        Speichert die aktuelle Konfiguration und beendet anschließend die Anwendung.
        """
        if closing(self):
            return

        from PyQt6.QtWidgets import QApplication, QMessageBox

        # ------------------------------------------------------------
        # Sprache ermitteln
        # ------------------------------------------------------------
        lang = str(
            getattr(self, "LANG", "de")
        ).lower().strip()

        # Nur die Sprache vor dem Länder-/Regionscode verwenden:
        # z.B. "de_DE" -> "de"
        lang = lang.split("_")[0].split("-")[0]

        # ------------------------------------------------------------
        # Übersetzung sicher laden
        # ------------------------------------------------------------
        texts = globals().get("TEXTS", {})

        if not isinstance(texts, dict):
            texts = {}

        t = texts.get(lang)

        if not isinstance(t, dict):
            t = texts.get("en", {})

        if not isinstance(t, dict):
            t = {}

        # ------------------------------------------------------------
        # Texte mit Fallbacks
        # ------------------------------------------------------------
        title = t.get(
            "exit",
            _gui_action_text(self, "exit_title")
        )

        question = t.get(
            "exit_question",
            (
                _gui_action_text(self, "exit_question")
            )
        )

        yes_text = t.get(
            "yes",
            _gui_action_text(self, "admin_yes")
        )

        no_text = t.get(
            "no",
            _gui_action_text(self, "admin_no")
        )

        # ------------------------------------------------------------
        # Bestätigungsdialog
        # ------------------------------------------------------------
        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Icon.Question)
        msg.setWindowTitle(str(title))
        msg.setText(str(question))

        yes_button = msg.addButton(
            str(yes_text),
            QMessageBox.ButtonRole.YesRole
        )

        no_button = msg.addButton(
            str(no_text),
            QMessageBox.ButtonRole.NoRole
        )

        msg.setDefaultButton(no_button)

        msg.exec()

        # ------------------------------------------------------------
        # Nur bei "Ja" wirklich beenden
        # ------------------------------------------------------------
        if msg.clickedButton() != yes_button:
            return

        # ------------------------------------------------------------
        return when_idle(self, self._confirmed_exit)

    def _confirmed_exit(self):
        from PyQt6.QtWidgets import QApplication
        from exit_animation import animate_exit

        if getattr(self, "_exit_animation", None) is not None:
            return
        # The existing when_idle guard has already waited for background jobs.
        # Save the configuration before starting the visual closing sweep.
        self.is_closing = True
        save_config({"last_session_exit": "success"}, silent=True)

        try:
            sound_manager = getattr(self, "sound_manager", None)
            if sound_manager and sound_manager.enabled:
                sound_manager.exit_sound.play()
        except Exception as e:
            print(f"[WARN] Exit sound failed: {e}")

        try:
            # Even with muted audio, leave time for the visual closing sweep.
            animate_exit(self, QApplication.quit)
        except Exception as e:
            print(f"[WARN] Exit animation failed: {e}")
            QApplication.quit()
