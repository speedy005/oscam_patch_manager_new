"""Extracted GUI methods for the OSCam Patch Manager.

This module contains a focused mixin. Runtime dependencies and shared helpers
are imported from gui_support to keep behavior consistent across modules.
"""
from PyQt6.QtCore import QThread, Qt, pyqtSignal

from gui_shutdown import closing, when_idle, resume, start_owned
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
        'speedy_unexpected_result': 'Unerwartetes Ergebnis der Speedy-Bereitstellung',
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
        'speedy_unexpected_result': 'Unexpected Speedy provisioning result',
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
        'speedy_unexpected_result': 'Risultato imprevisto della predisposizione di Speedy',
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
        'speedy_unexpected_result': 'Μη αναμενόμενο αποτέλεσμα προετοιμασίας του Speedy',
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
        'speedy_unexpected_result': 'Nieoczekiwany wynik przygotowania Speedy',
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
        'speedy_unexpected_result': 'Beklenmeyen Speedy hazırlama sonucu',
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
            save_setting("allow_telemetry", checked)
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

        path_map = {
            "btn_open_temp": getattr(
                self, "TEMP_REPO", os.path.join(os.getcwd(), "oscam-svn")
            ),
            "btn_open_emu": getattr(
                self, "PATCH_EMU_GIT_DIR",
                os.path.join(os.getcwd(), "oscam-emu-patch")
            ),
        }

        # Arbeitsordner: immer den aktuell gespeicherten Wert verwenden
        work_button = getattr(self, "btn_open_work", None)
        if work_button:
            try:
                work_button.clicked.disconnect()
            except (TypeError, RuntimeError):
                pass

            work_button.clicked.connect(
                lambda checked=False: self.open_custom_folder(
                    getattr(self, "WORK_DIR", os.getcwd())
                )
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
                action_choose = menu.addAction(
                    _gui_action_text(self, "other_workdir")
                )
                selected = menu.exec(work_button.mapToGlobal(position))

                if selected != action_choose:
                    return

                current_dir = getattr(self, "WORK_DIR", os.getcwd())
                folder = QFileDialog.getExistingDirectory(
                    self,
                    _gui_action_text(self, "select_workdir"),
                    current_dir
                )

                if not folder:
                    return

                folder = os.path.normpath(folder)
                self.WORK_DIR = folder

                if not isinstance(getattr(self, "current_config", None), dict):
                    self.current_config = {}

                self.current_config["work_dir"] = folder

                save_config(
                    self.current_config,
                    gui_instance=self,
                    silent=True
                )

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

            if hasattr(self, "_play_sys_sound"):
                btn.clicked.connect(
                    lambda checked=False: self._play_sys_sound("standard")
                )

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
            from oscam_revision import message
            from gui_helpers import fit_revision_label
            from translations import TEXTS as revision_texts
            lang = str(getattr(self, "LANG", "en")).lower()[:2]
            lang = "gr" if lang == "el" else lang
            if lang not in revision_texts:
                lang = "en"
            result = getattr(self, "_oscam_revision_result", None)
            if result and result.state not in ("current", "update"):
                reason = message(getattr(self, "LANG", "en"), result.state)
                text = f"OSCam · {reason}"
                if result.remote:
                    text += " · " + result.display()
                label = getattr(self, "status_label", None)
                if label is not None:
                    fit_revision_label(label, f'<span style="color:#ffaa00">⚠ {text}</span>')
                    label.setToolTip(text)
                    label.show()
                self._last_oscam_info_html = f'<div style="color:#ffaa00">⚠ {text}</div>'
                if not refresh_only:
                    if getattr(self, "_system_check_display_finished", False):
                        self.append_info(getattr(self,"info_text",None), text, "warning")
                    else:
                        self._pending_oscam_info_html = self._last_oscam_info_html
                return

            # Animationen ausschließlich beim ersten regulären Start-Check ausführen.
            run_startup_animation = (
                not refresh_only
                and not getattr(self, "_startup_animation_done", False)
            )
            if run_startup_animation:
                self._startup_animation_done = True

            """
            Aktualisiert das UI:
            - Status Label (Update / aktuell)
            - Neongrün-Blinken der Revision (3 Mal)
            - ProgressBar bleibt unverändert
            - Am Ende: Label "Was bauen wir heute?" in Kasten
            """

            from datetime import datetime
            from PyQt6.QtCore import QTimer, Qt
            from PyQt6.QtWidgets import QLabel

            # Hide final label if exists
            if not refresh_only and hasattr(self, "hide_final_label"):
                self.hide_final_label()
            elif not refresh_only and hasattr(self, "final_label") and self.final_label:
                self.final_label.hide()

            txt = revision_texts[lang]
            timestamp = datetime.now().strftime("%H:%M:%S")
            self.last_timestamp = timestamp  # Für Sprachwechsel speichern!

            # 1. Die alte Revision für die Anzeige zwischenspeichern
            old_rev = getattr(self, "current_rev", "11943")

            # --- Revisions-Sound nur beim roten Aufblinken ---
            sound_manager = getattr(self, "sound_manager", None)

            def blink_revision(color):
                set_status_ui(color)

                if color == C_BLINK and sound_manager and sound_manager.enabled:
                
                    sound_manager.play_revision()

            # 2. Die neue Revision für die Zukunft speichern
            if update_available and new_rev and not result:
                self.current_rev = new_rev
            summary = result.display() if result else f"r{old_rev} → r{new_rev}"
            if result and getattr(self, "status_label", None) is not None:
                self.status_label.setToolTip(message(lang, "commits").format(local=result.local, remote=result.remote))

            self.last_remote_rev = new_rev

            # OSCam-Revision-Update am Ende des Systemchecks ausgeben.
            if update_available and new_rev and not refresh_only:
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

            # --- Zentrale Farben & Schriftarten ---
            C_TIME = "#FF0000"
            F_TIME = "Arial, Segoe UI, sans-serif"
            F_TIME_SIZE = "26px"
            F_TIME_WEIGHT = "bold"

            C_REV = "#00FF00"
            F_REV = "Arial, Segoe UI, sans-serif"
            F_REV_SIZE = "26px"
            F_REV_WEIGHT = "bold"

            C_BLINK = "#F70606"
            C_FINAL_COLOR = "cyan"
            BG_FINAL_LABEL = "black"
            F_FINAL_LABEL = "Arial, Segoe UI, sans-serif"
            F_FINAL_LABEL_SIZE = "26px"
            F_FINAL_LABEL_WEIGHT = "bold"
            FINAL_LABEL_BORDER_RADIUS = 6

            # Nachrichten
            MSG_UPTODATE_COLOR = "#00FF00"
            MSG_UPTODATE_FONT = "Arial, Segoe UI, sans-serif"
            MSG_UPTODATE_SIZE = "26px"
            MSG_UPTODATE_WEIGHT = "bold"

            MSG_UPDATE_COLOR = "#FFAA00"
            MSG_UPDATE_FONT = "Arial, Segoe UI, sans-serif"
            MSG_UPDATE_SIZE = "26px"
            MSG_UPDATE_WEIGHT = "bold"

            # --- System Sound Helper ---
            def play_system_sound(sound_type="info"):
                safe_play = globals().get("safe_play")
                if safe_play:
                    sounds = {
                        "update": "dialog-information.oga",
                        "uptodate": "complete.oga",
                        "beep": "bell.oga",
                    }
                    safe_play(sounds.get(sound_type, "complete.oga"))

            # --- Status Label ---
            status_label = getattr(self, "status_label", None)
            msg = txt["oscam_uptodate"]

            status_language = getattr(self, "LANG", None)

            def set_status_ui(rev_color=C_REV, opacity=1.0):
                if (result is not getattr(self, "_oscam_revision_result", None)
                        or status_language != getattr(self, "LANG", None)):
                    return
                if status_label and update_available:
                    fit_revision_label(status_label,
                        f"🚀 <span style='color:{C_TIME};font-size:{F_TIME_SIZE};'>[{timestamp}]</span> "
                        f"<span style='color:{MSG_UPDATE_COLOR};font-size:{MSG_UPDATE_SIZE};'><b>{title}</b></span> "
                        f"<span style='color:{rev_color};font-size:{F_REV_SIZE};'>({summary})</span>")
                    status_label.show()
                    return
                if status_label:
                    html = (
                        f"✅ <span style='font-size:{F_TIME_SIZE}; font-family:{F_TIME}; color:{C_TIME}; font-weight:{F_TIME_WEIGHT};'>[{timestamp}]</span> "
                        f"<span style='font-size:{MSG_UPTODATE_SIZE}; font-family:{MSG_UPTODATE_FONT}; font-weight:{MSG_UPTODATE_WEIGHT}; color:{MSG_UPTODATE_COLOR};'>{msg}</span> "
                        f"<span style='color:{rev_color}; opacity:{opacity}; font-size:{F_REV_SIZE}; font-family:{F_REV}; font-weight:{F_REV_WEIGHT};'>(r{old_rev})</span>"
                    )
                    fit_revision_label(status_label, html)
                    status_label.show()

            if update_available:
                title = txt["oscam_update_found"]
            
                set_status_ui()
                if not refresh_only:
                    play_system_sound("update")

                # --- Blink-Sequenz 3x ---
                delays = [300, 600, 900, 1200, 1500, 1800]
                blink_colors = [
                    "transparent",
                    C_BLINK,
                    "transparent",
                    C_BLINK,
                    "transparent",
                    C_BLINK,
                ]
                for i, delay in enumerate(delays if run_startup_animation else []):
                    QTimer.singleShot(
                        delay,
                        lambda c=blink_colors[i]: blink_revision(c)
                    )

        
                # --- Rote Abschlussmeldung synchron zur Revisionsanimation ---
                try:
                    pbar = getattr(self, "progress_bar", None)

                    if pbar is not None and run_startup_animation:
                        is_de = str(getattr(self, "LANG", "de")).lower().startswith("de")
                        final_text = (
                            _gui_action_text(self, "revision_banner")
                        )

                        label = getattr(self, "final_label", None)
                        if label is None:
                            label = QLabel(self)
                            label.setObjectName("final_label")
                            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                            self.final_label = label

                        label.setText(final_text)
                        pos = pbar.mapTo(self, pbar.rect().topLeft())
                        label.setGeometry(pos.x(), pos.y(), pbar.width(), pbar.height())

                        def set_update_message_color(color):
                            current = getattr(self, "final_label", None)
                            if current is None or not current.isVisible():
                                return
                            current.setStyleSheet(
                                "QLabel { background-color: black;"
                                f" color: {color}; border: 2px solid #F70606;"
                                " border-radius: 6px;"
                                " font-family: Arial, Segoe UI, sans-serif;"
                                " font-size: 20px; font-weight: bold; }"
                            )

                        label.show()
                        label.raise_()
                        set_update_message_color("transparent")

                        blink_colors = [
                            "transparent", "#F70606",
                            "transparent", "#F70606",
                            "transparent", "#F70606",
                        ]

                        for delay, color in zip(
                            (300, 600, 900, 1200, 1500, 1800),
                            blink_colors,
                        ):
                            QTimer.singleShot(
                                delay,
                                lambda c=color: set_update_message_color(c),
                            )

                        QTimer.singleShot(
                            1900,
                            lambda: set_update_message_color("#F70606"),
                        )

                except Exception as exc:
                    print(f"[UPDATE-MESSAGE-BLINK] Fehler: {exc!r}", flush=True)

            else:
                # --- Up-to-date ---
                # --- Finale Meldung parallel zum Revisions-Blinken anzeigen ---
                try:
                    pbar = getattr(self, "progress_bar", None)

                    if pbar is not None and run_startup_animation:
                        is_de = str(getattr(self, "LANG", "de")).lower().startswith("de")
                        final_text = (
                            _gui_action_text(self, "build_today")
                        )

                        # Label sicher erstellen und über dem Fortschrittsbalken anzeigen
                        label = getattr(self, "final_label", None)
                        if label is None:
                            label = QLabel(self)
                            label.setObjectName("final_label")
                            label.setAlignment(
                                Qt.AlignmentFlag.AlignCenter
                            )
                            self.final_label = label

                        label.setText(final_text)
                        pbar_pos = pbar.mapTo(self, pbar.rect().topLeft())
                        label.setGeometry(
                            pbar_pos.x(),
                            pbar_pos.y(),
                            pbar.width(),
                            pbar.height(),
                        )
                        label.setStyleSheet(
                            "QLabel {"
                            " background-color: black;"
                            " color: cyan;"
                            " border: 2px solid cyan;"
                            " border-radius: 6px;"
                            " font-family: Arial, Segoe UI, sans-serif;"
                            " font-size: 20px;"
                            " font-weight: bold;"
                            "}"
                        )
                        label.show()
                        label.raise_()

                        # Meldung synchron mit der Revisionsnummer exakt 3x blinken lassen
                        old_timer = getattr(self, "_final_message_blink_timer", None)
                        if old_timer is not None:
                            old_timer.stop()
                            old_timer.deleteLater()
                            self._final_message_blink_timer = None

                        # Gleiche Zeitpunkte und Farben wie bei der Revisionsanimation
                        blink_delays = [300, 600, 900, 1200, 1500, 1800]
                        blink_colors = [
                            "transparent",
                            "cyan",
                            "transparent",
                            "cyan",
                            "transparent",
                            "cyan",
                        ]

                        def set_final_message_color(color):
                            label = getattr(self, "final_label", None)
                            if label is None or not label.isVisible():
                                return

                            label.setStyleSheet(
                                "QLabel {"
                                " background-color: black;"
                                f" color: {color};"
                                " border: 2px solid #F70606;"
                                " border-radius: 6px;"
                                " font-family: Arial, Segoe UI, sans-serif;"
                                " font-size: 20px;"
                                " font-weight: bold;"
                                "}"
                            )

                        # Blinkphase mit der Revisionsnummer synchronisieren
                        set_final_message_color("transparent")
                        for delay, color in zip(blink_delays, blink_colors):
                            QTimer.singleShot(
                                delay,
                                lambda c=color: set_final_message_color(c),
                            )
                        # Nach der Animation die Meldung dauerhaft sichtbar lassen
                        QTimer.singleShot(
                            1900,
                            lambda: set_final_message_color("cyan"),
                        )

                except Exception as exc:
                    print(
                        f"[FINAL-MESSAGE-BLINK] Fehler: {exc!r}",
                        flush=True,
                    )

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
                    f'<span style="font-size:26px; font-weight:bold; color:#FF0000;">'
                    f'(r{html.escape(str(old_rev))})</span><br>'
                    f'<span style="font-size:{36 * getattr(getattr(self, "interface_scale", None), "percent", 100) / 100:g}px; font-weight:bold; color:#FF0000;">'
                    f'{html.escape(message(lang, "source"))} · </span>'
                    f'<span style="font-size:{36 * getattr(getattr(self, "interface_scale", None), "percent", 100) / 100:g}px; font-weight:bold; color:#00FF00;">'
                    f'{html.escape(str(git_url))}</span>'
                    f'</div>'
                )

                self._last_oscam_info_html = oscam_info_html

                if not refresh_only:
                    if getattr(self, "_system_check_display_finished", False):
                        self.append_info(
                            getattr(self, "info_text", None),
                            oscam_info_html,
                            "html",
                        )
                    else:
                        self._pending_oscam_info_html = oscam_info_html


                if not refresh_only:
                    play_system_sound("uptodate" if new_rev else "error")

                # --- Blink-Sequenz für Revision ---
                delays = [300, 600, 900, 1200, 1500, 1800]
                blink_colors = [
                    "transparent",
                    C_BLINK,
                    "transparent",
                    C_BLINK,
                    "transparent",
                    C_BLINK,
                ]
                for i, delay in enumerate(delays if run_startup_animation else []):
                    QTimer.singleShot(
                        delay,
                        lambda c=blink_colors[i]: blink_revision(c)
                    )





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
                if worker.failure_detail is not None:
                    self._update_failure(*worker.failure_detail)
                completed(worker.result, worker.error)
            finally:
                worker.action = None
                worker.deleteLater()

        worker.finished.connect(finish, queued)
        worker.start()
        return True

    def _update_log(self, message, level):
        info = getattr(self, "info_text", None)
        if info is not None:
            self.append_info(info, message, level)

    def _update_failure(self, title, detail):
        QMessageBox.critical(self, title, detail)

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

        def present_progress(value, message):
            if progress_callback:
                progress_callback(value, message)
            pbar = getattr(self, "progress_bar", None)
            if pbar is not None:
                pbar.setValue(value)
                pbar.setFormat(message)
            timestamp = QTime.currentTime().toString("HH:mm:ss")
            self._update_log(f"🔄 [{timestamp}] Update {value}% – {message}", "info")

        def complete(success, error):
            if error is not None:
                self._update_failure(
                    _gui_action_text(language, "update_error_title"),
                    _gui_action_text(language, "update_failed_detail", error=error),
                )
            elif success and not closing(self):
                self._offer_update_restart()

        return self._start_update_task(
            lambda worker: self._perform_plugin_update(
                project_dir, latest_version, APP_VERSION, language,
                protected_dirs, protected_files, custom_keys, worker.progress.emit,
                worker.report_failure, worker.log.emit, worker.checkpoint,
            ),
            complete, progress=present_progress,
        )

    def _offer_update_restart(self):
        from PyQt6.QtCore import QTimer
        from PyQt6.QtWidgets import QApplication, QMessageBox
        import os
        import subprocess
        import sys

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
            if getattr(sys, "frozen", False):
                command = [sys.executable, *sys.argv[1:]]
                app_path = sys.executable
            else:
                script_path = os.path.abspath(sys.argv[0])
                command = [
                    sys.executable,
                    script_path,
                    *sys.argv[1:],
                ]
                app_path = script_path

            popen_kwargs = {
                "cwd": os.path.dirname(app_path) or None,
                "close_fds": True,
            }

            if os.name == "nt":
                popen_kwargs["creationflags"] = getattr(
                    subprocess,
                    "CREATE_NEW_PROCESS_GROUP",
                    0,
                )
            else:
                popen_kwargs["start_new_session"] = True

            def launch():
                try:
                    process = subprocess.Popen(command, **popen_kwargs)

                except Exception as restart_error:
                    QMessageBox.critical(
                        self, _gui_action_text(self, "restart_failed_title"),
                        _gui_action_text(self, "restart_failed_detail", error=restart_error),
                    )
                    return False

                def check_restart():
                    self._update_restarting = False
                    if process.poll() is None:
                        QApplication.quit()
                    else:
                        resume(self)
                        error = _gui_action_text(self, "restart_process_exit", code=process.returncode)
                        QMessageBox.critical(
                            self, _gui_action_text(self, "restart_failed_title"),
                            _gui_action_text(self, "restart_failed_detail", error=error),
                        )

                self._update_restarting = True
                QTimer.singleShot(1000, check_restart)

            return when_idle(self, launch)

    @staticmethod
    def _perform_plugin_update(project_dir, latest_version, current_version, language,
                               protected_dirs, protected_files, custom_keys,
                               update_progress, report_failure, report_log, checkpoint):
        """Verify and install files without accessing any GUI object."""
        import json
        import os
        import shutil
        import stat
        import tempfile
        import time
        import zipfile
        from io import BytesIO
        from pathlib import Path, PurePosixPath

        config_file = project_dir / "config.json"

        # Einheitliche Pfadbehandlung, insbesondere unter Windows.
        def normalized_path(path):
            return os.path.normcase(
                os.path.abspath(os.fspath(path))
            )

        project_norm = normalized_path(project_dir)

        def is_inside(path, parent):
            """True, wenn path gleich parent ist oder darunter liegt."""
            try:
                return os.path.commonpath(
                    [normalized_path(path), normalized_path(parent)]
                ) == normalized_path(parent)
            except (ValueError, OSError):
                return False

        # --------------------------------------------------
        # 2. Konfigurierte Ordner sicher ermitteln
        # --------------------------------------------------
        protected_custom_paths = []

        try:
            with config_file.open("r", encoding="utf-8") as file:
                config = json.load(file)

            if not isinstance(config, dict):
                raise ValueError(
                    _gui_action_text(language, "config_invalid_object")
                )

            for key in custom_keys:
                value = config.get(key)

                if not isinstance(value, str) or not value.strip():
                    raise ValueError(
                        _gui_action_text(language, "config_missing_value", config_key=key)
                    )

                custom_path = Path(value.strip()).expanduser()

                if not custom_path.is_absolute():
                    custom_path = project_dir / custom_path

                custom_path = custom_path.resolve()

                # Projektordner selbst und übergeordnete Ordner ablehnen.
                if normalized_path(custom_path) == project_norm:
                    raise ValueError(
                        _gui_action_text(language, "config_project_folder", config_key=key)
                    )

                if is_inside(project_dir, custom_path):
                    raise ValueError(
                        _gui_action_text(language, "config_parent_folder", config_key=key, custom_path=custom_path)
                    )

                # Externe Build-Verzeichnisse sind erlaubt.
                # Sie bleiben durch is_protected() vollständig geschützt.
                for existing_path in protected_custom_paths:
                    if (
                        is_inside(custom_path, existing_path)
                        or is_inside(existing_path, custom_path)
                    ):
                        raise ValueError(
                            _gui_action_text(language, "config_overlapping_folders", custom_path=custom_path, existing_path=existing_path)
                        )

                protected_custom_paths.append(custom_path)

            if len(protected_custom_paths) != 3:
                raise ValueError(
                    _gui_action_text(language, "config_distinct_folders")
                )

        except (OSError, ValueError, TypeError, json.JSONDecodeError) as exc:
            report_failure(
                _gui_action_text(language, "config_error_title"),
                _gui_action_text(language, "config_error_detail", error=exc),
            )
            return False

        # --------------------------------------------------
        # 3. Zentrale Schutzprüfung für Backup und Update
        # --------------------------------------------------
        def is_protected(path, *, for_backup=False, verified_version=False):
            path = Path(path)

            try:
                relative = path.relative_to(project_dir)
            except ValueError:
                return True

            # Geschützte Standardordner überall im relativen Pfad.
            # Geschützte Standardordner und alle Ordner mit s3 oder s4
            # im Namen schützen – sowohl beim Backup als auch beim Update.
            protected_dir_names = {
                name.casefold() for name in protected_dirs
            }

            if any(
                (part.casefold().rstrip(' .') in {
                    "speedy_oscam_build",
                    "speedy_bootstrap",
                } or part.casefold().rstrip(' .').startswith('.speedy-provision-'))
                for part in relative.parts
            ):
                return True

            if any(
                part.casefold() in protected_dir_names
                or "s3" in part.casefold()
                or "s4" in part.casefold()
                for part in relative.parts[:-1]
            ):
                return True

            # Die drei konfigurierten Ordner samt Inhalt schützen.
            for custom_path in protected_custom_paths:
                if is_inside(path, custom_path):
                    return True

            # Bestimmte Dateien nicht sichern oder überschreiben.
            # config.json wird beim Update geschützt, aber im Backup gesichert.
            protected_file_names = {
                name.casefold() for name in protected_files
            }

            if for_backup:
                protected_file_names.discard("config.json")
                protected_file_names.discard("github_upload_config.json")

            # The signed top-level version marker is updated and backed up as
            # part of the transaction. It stays protected from deletion lists.
            if relative.as_posix() == "version.txt" and (for_backup or verified_version):
                return False

            if path.name.casefold() in protected_file_names:
                return True

            # INI-Dateien grundsätzlich erhalten.
            if path.suffix.casefold() == ".ini":
                return True

            return False

        try:
            from signed_updates import (
                DELETION_MEMBER, download_verified_update, matching_deletion, read_deletions,
            )

            download_label = _gui_action_text(language, "progress_download")
            update_progress(5, download_label)
            previous_mib = -1

            def download_progress(received, total):
                nonlocal previous_mib
                mib = received // (1024 * 1024)
                if mib == previous_mib:
                    return
                previous_mib = mib
                size = f"{received / (1024 * 1024):.1f} MiB"
                if total:
                    size += f" / {total / (1024 * 1024):.1f} MiB"
                update_progress(5 + min(2, 2 * received // total) if total else 5,
                                f"{download_label} ({size})")
            update_archive = download_verified_update(
                current_version, latest_version,
                allow_delta=(project_dir / "speedy_oscam_build").is_dir()
                or (project_dir / "speedy_bootstrap").is_dir(),
                progress=download_progress, checkpoint=checkpoint,
            )
            with zipfile.ZipFile(BytesIO(update_archive), "r") as archive:
                deletions = read_deletions(archive, installed_version=current_version)
                from conflict_rules import verify_update_rules
                from signed_updates import PACKAGE_ROOT, RELEASE_PUBLIC_KEY

                verify_update_rules(project_dir, archive, PACKAGE_ROOT + "/", deletions,
                                    RELEASE_PUBLIC_KEY)
            pending_deletions = []
            for name, digest in deletions.items():
                target = matching_deletion(project_dir, name, digest, is_protected)
                if target is not None:
                    pending_deletions.append((name, digest, target))

            update_progress(8, _gui_action_text(language, "progress_zip_check"))
        except Exception as error:
            report_failure(
                _gui_action_text(language, "update_error_title"),
                _gui_action_text(language, "update_failed_detail", error=error),
            )
            return False

        # --------------------------------------------------
        # 5. Dauerhaftes Backup sicher erstellen
        # --------------------------------------------------
        persistent_backup_dir = project_dir / "backup"
        persistent_backup_zip = persistent_backup_dir / "backup.zip"
        backup_temp_zip = None

        try:
            checkpoint()
            persistent_backup_dir.mkdir(parents=True, exist_ok=True)

            fd, backup_temp_name = tempfile.mkstemp(
                prefix="backup.",
                suffix=".tmp.zip",
                dir=persistent_backup_dir,
            )
            os.close(fd)

            backup_temp_zip = Path(backup_temp_name)

            # os.walk mit topdown=True ist entscheidend:
            # Geschützte Verzeichnisse werden aus dirs entfernt,
            # bevor os.walk diese Verzeichnisse betreten kann.
            with zipfile.ZipFile(
                backup_temp_zip,
                mode="w",
                compression=zipfile.ZIP_DEFLATED,
            ) as backup_archive:

                for root, dirs, files in os.walk(
                    project_dir,
                    topdown=True,
                    followlinks=False,
                ):
                    root_path = Path(root)

                    filtered_dirs = []

                    for dirname in dirs:
                        candidate = root_path / dirname
                        # Alle Ordner ausschließen, deren Name s3 oder s4 enthält.
                        dirname_lower = dirname.casefold()

                        if "s3" in dirname_lower or "s4" in dirname_lower:
                            continue
                        # Standardordner ausschließen.
                        if dirname.casefold() in {
                            name.casefold() for name in protected_dirs
                        }:
                            continue

                        # Konfigurierte Ordner vor dem Betreten ausschließen.
                        if any(
                            normalized_path(candidate)
                            == normalized_path(custom_path)
                            for custom_path in protected_custom_paths
                        ):
                            continue

                        # Keine Verzeichnis-Symlinks verfolgen.
                        if candidate.is_symlink():
                            continue

                        filtered_dirs.append(dirname)

                    dirs[:] = filtered_dirs

                    for filename in files:
                        checkpoint()
                        source_file = root_path / filename

                        # Keine Datei-Symlinks oder externen Ziele archivieren.
                        if source_file.is_symlink():
                            continue

                        if not is_inside(source_file, project_dir):
                            continue

                        # Zusätzliche Schutzprüfung, bevor die Datei gelesen wird.
                        if is_protected(source_file, for_backup=True):
                            continue

                        relative_path = source_file.relative_to(project_dir)

                        backup_archive.write(
                            source_file,
                            arcname=relative_path.as_posix(),
                        )

            # Integrität des ZIP-Archivs prüfen.
            with zipfile.ZipFile(backup_temp_zip, "r") as backup_archive:
                bad_file = backup_archive.testzip()

                if bad_file is not None:
                    raise RuntimeError(
                        _gui_action_text(language, "backup_validation_failed", bad_file=bad_file)
                    )

                backup_contents = set(backup_archive.namelist())

                if "config.json" not in backup_contents:
                    raise RuntimeError(
                        _gui_action_text(language, "backup_config_missing")
                    )

                github_config_file = project_dir / "github_upload_config.json"
                if (
                    github_config_file.is_file()
                    and "github_upload_config.json" not in backup_contents
                ):
                    raise RuntimeError(
                        _gui_action_text(language, "backup_github_config_missing")
                    )

            # Erst jetzt das bisherige Backup ersetzen.
            checkpoint()
            os.replace(backup_temp_zip, persistent_backup_zip)

        except Exception as backup_error:
            if backup_temp_zip is not None:
                try:
                    backup_temp_zip.unlink(missing_ok=True)
                except OSError:
                    pass

            report_failure(
                _gui_action_text(language, "backup_error_title"),
                _gui_action_text(language, "backup_error_detail", backup_error=backup_error),
            )
            return False

        # --------------------------------------------------
        # 6. Temporäres Rollback-Backup
        # --------------------------------------------------
        backup_dir = Path(tempfile.mkdtemp(prefix="oscam_backup_"))

        backup_files = []
        new_files = []
        deleted_files = []
        rollback_errors = []
        update_committed = False

        speedy_component_hashes = {
            "run_speedy.py":
                '3994417574217b2ab8fedc6fbe1b248576d5a027e24775bd138bb880eec7d05c',
            "speedy-installer.pyz":
                '5e9ba5730230ec61e69cb5d93d26e20fb9ff2c1095d668ac31e9ba02d9798a7f',
        }

        try:
            from speedy_provision import provision_speedy_components

            with zipfile.ZipFile(BytesIO(update_archive), "r") as archive:
                members = archive.namelist()

                file_members = [
                    member for member in members
                    if member != DELETION_MEMBER and not member.endswith("/")
                ]

                if not file_members:
                    raise RuntimeError(_gui_action_text(language, "archive_empty"))

                # GitHub-Archive müssen genau einen gemeinsamen Stammordner haben.
                first_parts = PurePosixPath(
                    file_members[0].replace("\\", "/")
                ).parts

                if not first_parts:
                    raise RuntimeError(_gui_action_text(language, "archive_invalid_structure"))

                root_name = first_parts[0]
                updates = []

                for member in file_members:
                    normalized_member = member.replace("\\", "/")
                    member_path = PurePosixPath(normalized_member)
                    parts = member_path.parts

                    if (
                        not parts
                        or parts[0] != root_name
                        or member_path.is_absolute()
                        or ".." in parts
                        or any(":" in part for part in parts)
                    ):
                        raise RuntimeError(
                            _gui_action_text(language, "archive_unsafe_path", member=member)
                        )

                    relative_parts = parts[1:]

                    if not relative_parts:
                        continue

                    relative_name = PurePosixPath(*relative_parts)

                    if any(part in ("", ".", "..") for part in relative_parts):
                        raise RuntimeError(
                            _gui_action_text(language, "archive_invalid_path", member=member)
                        )

                    if any(
                        (part.casefold().rstrip(" .") in {
                            "speedy_oscam_build",
                            "speedy_bootstrap",
                        } or part.casefold().rstrip(' .').startswith('.speedy-provision-'))
                        for part in relative_parts
                    ):
                        continue

                    target = (
                        project_dir / Path(*relative_parts)
                    ).resolve()

                    if not is_inside(target, project_dir):
                        raise RuntimeError(
                            _gui_action_text(language, "archive_outside_project", target=target)
                        )

                    # Geschützte Verzeichnisse und Dateien nie aktualisieren.
                    if is_protected(
                        target, verified_version=relative_name.as_posix() == "version.txt"
                    ):
                        continue

                    if target.exists() and not target.is_file():
                        raise RuntimeError(
                            _gui_action_text(language, "archive_target_not_file", target=target)
                        )

                    updates.append((member, target))

                if not updates:
                    raise RuntimeError(
                        _gui_action_text(language, "archive_no_project_files")
                    )

                update_progress(
                    23,
                    _gui_action_text(language, "progress_files_found", count=len(updates)),
                )

                # --------------------------------------------------
                # 9. Vorhandene Dateien für Rollback sichern
                # --------------------------------------------------
                update_progress(25, _gui_action_text(language, "progress_backup_start"))

                for _, target in updates:
                    checkpoint()
                    if target.is_file():
                        backup_file = backup_dir / target.relative_to(project_dir)
                        backup_file.parent.mkdir(parents=True, exist_ok=True)

                        shutil.copy2(target, backup_file)
                        backup_files.append((target, backup_file))
                    else:
                        new_files.append(target)

                deletion_backups = []
                for name, digest, target in pending_deletions:
                    checkpoint()
                    if matching_deletion(project_dir, name, digest, is_protected) is None:
                        continue
                    backup_file = backup_dir / target.relative_to(project_dir)
                    backup_file.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(target, backup_file)
                    deletion_backups.append((name, digest, target, backup_file))

                update_progress(35, _gui_action_text(language, "progress_backup_done"))

                # --------------------------------------------------
                # 10. Update installieren
                # --------------------------------------------------
                update_progress(40, _gui_action_text(language, "progress_replace"))

                for index, (member, target) in enumerate(updates):
                    checkpoint()
                    relative_target = target.relative_to(project_dir)

                    # Vorhandene WAV-Dateien im sounds-Ordner erhalten.
                    if (
                        target.is_file()
                        and target.suffix.lower() == ".wav"
                        and "sounds" in relative_target.parts
                    ):
                        continue

                    target.parent.mkdir(parents=True, exist_ok=True)

                    temp_fd, temp_name = tempfile.mkstemp(
                        prefix=".oscam-update-",
                        suffix=".tmp",
                        dir=target.parent,
                    )
                    temp_target = Path(temp_name)

                    try:
                        with os.fdopen(temp_fd, "wb") as destination:
                            with archive.open(member, "r") as source:
                                shutil.copyfileobj(source, destination)
                            if os.name == "posix" and target.suffix == ".sh":
                                entry = archive.getinfo(member)
                                mode = entry.external_attr >> 16
                                if entry.create_system == 3 and mode & stat.S_IXUSR:
                                    os.fchmod(destination.fileno(), 0o755)

                        replace_error = None

                        for attempt in range(4):
                            try:
                                os.replace(temp_target, target)
                                replace_error = None
                                break

                            except PermissionError as exc:
                                replace_error = exc

                                print(
                                    f"[UPDATE DEBUG] Versuch {attempt + 1}/4: "
                                    f"{exc!r}; Ziel={target}"
                                )

                                if attempt < 3:
                                    time.sleep(0.5 * (attempt + 1))

                        if replace_error is not None:
                            raise replace_error

                    finally:
                        try:
                            if temp_target.exists():
                                temp_target.unlink()
                        except OSError:
                            pass

                    if not target.is_file():
                        raise RuntimeError(
                            _gui_action_text(language, "install_file_failed", target=target)
                        )

                    progress = 40 + int(
                        50 * (index + 1) / len(updates)
                    )

                    update_progress(
                        progress,
                        _gui_action_text(language, "progress_install_file", current=index + 1, total=len(updates)),
                    )

                for name, digest, target, backup_file in deletion_backups:
                    checkpoint()
                    if matching_deletion(project_dir, name, digest, is_protected) is not None:
                        target.unlink()
                        deleted_files.append((target, backup_file))

                checkpoint()
                speedy_result = provision_speedy_components(
                    project_dir,
                    archive,
                    root_name,
                    speedy_component_hashes,
                )

                if speedy_result not in (
                    "provisioned",
                    "existing_preserved",
                    "legacy_preserved",
                    "legacy_migrated",
                ):
                    raise RuntimeError(
                        _gui_action_text(language, "speedy_unexpected_result")
                    )

                update_committed = True

            shutil.rmtree(backup_dir, ignore_errors=True)
            update_progress(100, _gui_action_text(language, "update_success_title"))
            return True

        except Exception as error:
            if update_committed:
                shutil.rmtree(backup_dir, ignore_errors=True)
                print(
                    "[UPDATE] Post-commit notification error:",
                    repr(error),
                )
                return True

            # --------------------------------------------------
            # 12. Fehler: Rollback versuchen
            # --------------------------------------------------
            timestamp = QTime.currentTime().toString("HH:mm:ss")

            if report_log is not None:
                report_log(
                    _gui_action_text(language, "update_failed_log", timestamp=timestamp, error=error),
                    "error",
                )
                report_log(
                    _gui_action_text(language, "rollback_start", timestamp=timestamp),
                    "warning",
                )

            # Neu angelegte Dateien entfernen.
            for target in reversed(new_files):
                try:
                    if target.exists() and target.is_file():
                        target.unlink()
                except Exception as rollback_error:
                    rollback_errors.append(
                        f"{target}: {rollback_error}"
                    )

            # Vorhandene Dateien wiederherstellen.
            for target, backup_file in reversed(backup_files + deleted_files):
                try:
                    if backup_file.exists():
                        target.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(backup_file, target)
                except Exception as rollback_error:
                    rollback_errors.append(
                        f"{target}: {rollback_error}"
                    )

            details = _gui_action_text(language, "update_failed_detail", error=error)

            if rollback_errors:
                details += (
                    _gui_action_text(language, "rollback_incomplete_detail", backup_dir=backup_dir)
                    + "\n".join(rollback_errors)
                )

                if report_log is not None:
                    report_log(
                        _gui_action_text(language, "rollback_incomplete_log", timestamp=timestamp, backup_dir=backup_dir),
                        "error",
                    )
            else:
                details += (
                    _gui_action_text(language, "rollback_restored")
                )

                shutil.rmtree(backup_dir, ignore_errors=True)

                if report_log is not None:
                    report_log(
                        _gui_action_text(language, "rollback_completed", timestamp=timestamp),
                        "success",
                    )

            report_failure(
                _gui_action_text(language, "update_error_title"),
                details,
            )

            return False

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
        start_dir = getattr(self, "OLD_PATCH_DIR", os.getcwd())
        new_dir = QFileDialog.getExistingDirectory(self, "Select S3 Patch Folder", start_dir)

        if new_dir:
            if pbar:
                set_progress(50, "🔄 " + (_gui_action_text(self, "folder_updating")))
        
            # Pfade aktualisieren
            self.OLD_PATCH_DIR = new_dir
            self.OLD_PATCH_FILE = os.path.join(new_dir, "oscam-emu.patch")
            self.ALT_PATCH_FILE = os.path.join(new_dir, "oscam-emu.altpatch")
            self.PATCH_MANAGER_OLD = os.path.join(new_dir, "oscam_patch_manager_old.py")
            self.CONFIG_OLD = os.path.join(new_dir, "config_old.json")
            self.GITHUB_CONFIG_OLD = os.path.join(new_dir, "github_upload_config_old.json")

            # Config sicher aktualisieren: aktuelle Datei laden und nur
            # den geänderten Wert ergänzen.
            try:
                config_path = CONFIG_FILE
                current_cfg = {}

                if os.path.isfile(config_path):
                    with open(config_path, "r", encoding="utf-8") as f:
                        loaded = json.load(f)
                    if isinstance(loaded, dict):
                        current_cfg = loaded

                current_cfg["s3_patch_path"] = new_dir

                from config_manager import _write_config_with_webif
                _write_config_with_webif(config_path, current_cfg)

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
            colors = {
                "success": "green",
                "warning": "orange",
                "error": "red",
                "info": "gray",
            }
            color = colors.get(level, "gray")
            text_template = TEXTS[LANG].get(text_key, text_key)
            text = text_template.format(**kwargs)

            if isinstance(widget, QTextEdit):
                widget.append(f'<span style="color:{color}">{text}</span>')
                widget.moveCursor(QTextCursor.MoveOperation.End)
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
            colors = {
                "success": "#00FF00",
                "warning": "orange",
                "error": "red",
                "info": "#00ADFF",
            }
            color = colors.get(level, "gray")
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
                widget.append(
                    f'<div style="text-align:center;"><span style="color:{color}"><b>{text}</b></span></div>'
                )
                widget.moveCursor(QTextCursor.MoveOperation.End)
    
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
                    log("update_no_update", "success")

            except Exception as e:
                error_label = _gui_action_text(self, "action_error")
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
                author = cfg_obj.get(
                    "patch_modifier", getattr(self, "patch_modifier", "speedy005")
                )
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
                    f'🌐 {txt.get("repository", "Repository")}: {repo_url}'
                    f'</b></div>'
                )
                output.append(
                    f'<div style="color:{C_LINE}; text-align:left;">{"-" * 45}</div>'
                )

                # OSCam-Status direkt unter der Abschluss-Trennlinie anzeigen
                self._oscam_info_in_update_block = False
                oscam_html = (
                    getattr(self, "_last_oscam_info_html", None)
                    or getattr(self, "_pending_oscam_info_html", None)
                )
                if oscam_html:
                    output.append(oscam_html)
                    self._oscam_info_in_update_block = True

                # Log ausgeben
                if hasattr(self, "append_info") and hasattr(self, "info_text"):
                    self.append_info(self.info_text, "\n".join(output), "html")

                # Abschluss-Sound
                if "safe_play" in globals():
                    safe_play("complete.oga")

                if is_new:
                    self.show_update_dialog(latest_v, current_v)

                # Update-Revision als allerletzten Logeintrag anzeigen.
                if is_new:
                    from datetime import datetime
                    import html

                    timestamp = datetime.now().strftime("%H:%M:%S")
                    revision_line = (
                        '<div style="width:100%; text-align:left; margin:6px 0; '
                        'font-family:Arial,Segoe UI,sans-serif; '
                        'font-size:26px; font-weight:bold; color:#FFAA00;">'
                        f'🚀 [{html.escape(timestamp)}] '
                        f'Update verfügbar! (r{html.escape(str(getattr(self, "current_rev", "unbekannt")))} '
                        f'→ r{html.escape(str(latest_v))})'
                        '</div>'
                    )
                    if hasattr(self, "append_info") and getattr(self, "info_text", None):
                        self.append_info(self.info_text, revision_line, "html")

            except Exception as e:
                if "safe_play" in globals():
                    safe_play("dialog-error.oga")

                err_lbl = txt.get("update_error", "Update-Check fehlgeschlagen")
                if hasattr(self, "append_info"):
                    self.append_info(
                        self.info_text,
                        f'<span style="font-family:{F_FAMILY}; '
                        f'font-size:{SZ_NORM}; color:red;"><b>'
                        f'➔ {err_lbl}: {e}</b></span>',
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
        # Aktuelle GUI-Werte speichern
        # ------------------------------------------------------------
        exit_updates = {
            "s3_custom_path": getattr(
                self,
                "S3_PATH",
                r"C:\s3"
            ),

            "ncam_custom_path": getattr(
                self,
                "NCAM_PATH",
                r"C:\opt\ncam"
            ),

            "s4_custom_path": getattr(
                self,
                "S4_PATH",
                r"C:\opt\simplebuild4"
            ),

            "last_session_exit": "success",
        }

        # ------------------------------------------------------------
        # Bereits vorhandene Konfiguration übernehmen
        # ------------------------------------------------------------
        old_cfg = getattr(
            self,
            "cfg",
            getattr(
                self,
                "current_config",
                {}
            )
        )

        if isinstance(old_cfg, dict):
            for key in (
                "color",
                "language",
                "commit_count",
                "theme_mode",
                "blink_speed",
                "led_enabled",
                "EMUREPO",
                "patch_modifier",
                "s3_patch_path",
            ):
                if key in old_cfg:
                    exit_updates[key] = old_cfg[key]

        # ------------------------------------------------------------
        # Konfiguration speichern
        # ------------------------------------------------------------
        try:
            save_config_func = globals().get("save_config")

            if callable(save_config_func):
                self.is_closing = True

                save_config_func(
                    exit_updates,
                    gui_instance=self,
                    silent=True
                )

        except Exception as e:
            print(
                f"[WARN] Config save failed: {e}"
            )

        
        # ------------------------------------------------------------
        # Beenden-Sound
        # ------------------------------------------------------------
        try:
            sound_manager = getattr(self, "sound_manager", None)

            if sound_manager and sound_manager.enabled:
                sound_manager.exit_sound.play()

                # Sound kurz abspielen lassen, bevor die Anwendung schließt
                QTimer.singleShot(800, QApplication.quit)
            else:
                QApplication.quit()

        except Exception as e:
            print(f"[WARN] Exit sound failed: {e}")
            QApplication.quit()

