"""Extracted GUI methods for the OSCam Patch Manager.

This module contains a focused mixin. Runtime dependencies and shared helpers
are imported from gui_support to keep behavior consistent across modules.
"""

from button_icons import icon_button
from windows_msys2_setup import display_platform, display_release
_LOG_SAVE_TEXTS = {'de': {'message_63_18': 'Log speichern',
        'message_64_19': 'Textdateien (*.txt)',
        'message_104_45': 'Gespeichert!',
        'message_110_31': 'Fehler'},
 'en': {'message_63_18': 'Save Log',
        'message_64_19': 'Text Files (*.txt)',
        'message_104_45': 'Saved!',
        'message_110_31': 'Error'},
 'it': {'message_63_18': 'Salva registro',
        'message_64_19': 'File di testo (*.txt)',
        'message_104_45': 'Salvato!',
        'message_110_31': 'Errore'},
 'gr': {'message_63_18': 'Αποθήκευση αρχείου καταγραφής',
        'message_64_19': 'Αρχεία κειμένου (*.txt)',
        'message_104_45': 'Αποθηκεύτηκε!',
        'message_110_31': 'Σφάλμα'},
 'pl': {'message_63_18': 'Zapisz log',
        'message_64_19': 'Pliki tekstowe (*.txt)',
        'message_104_45': 'Zapisano!',
        'message_110_31': 'Błąd'},
 'tr': {'message_63_18': 'Günlüğü kaydet',
        'message_64_19': 'Metin dosyaları (*.txt)',
        'message_104_45': 'Kaydedildi!',
        'message_110_31': 'Hata'}}

def _log_save_text(owner, text_key):
    language = str(
        getattr(owner, "LANG", "de")
    ).strip().lower()[:2]

    if language == "el":
        language = "gr"

    if language not in _LOG_SAVE_TEXTS:
        language = "en"

    return _LOG_SAVE_TEXTS[language][text_key]


from gui_support import *  # noqa: F401,F403 - legacy GUI methods use shared names via globals()


_LOG_UI_TEXTS = {'de': {'ui_1429': 'Build-Übersicht',
        'ui_1430': 'Zusammenfassung aller gefundenen Logs anzeigen.',
        'ui_1432': 'Logs prüfen',
        'ui_1433': 'Prüft einfache Auffälligkeiten, ohne Dateien zu verändern.',
        'ui_1435': 'Duplikate prüfen',
        'ui_1436': 'Byte-identische Logs anhand SHA-256 finden; Dateien bleiben unverändert.',
        'ui_1438': 'Logs vergleichen',
        'ui_1439': 'Genau zwei Logs auswählen und Unterschiede anzeigen.',
        'ui_1441': 'Fehler/Warnungen',
        'ui_1442': 'Erkannte Fehler- und Warnungszeilen des ausgewählten Logs anzeigen.',
        'ui_1444': 'Analysebericht speichern…',
        'ui_1445': 'Einen Textbericht zum ausgewählten Log speichern.',
        'ui_1447': 'Fehlerübersicht exportieren…',
        'ui_1448': 'Fehler-/Warnungstreffer der aktuell gefilterten Logs gesammelt exportieren.',
        'ui_1450': 'Live-Aktualisierung: AUS',
        'ui_1451': 'Automatische Aktualisierung alle 10 Sekunden ein-/ausschalten.',
        'ui_1465': 'CSV exportieren…',
        'ui_1466': 'Aktuell gefilterte Logs als CSV speichern.',
        'ui_1468': 'JSON exportieren…',
        'ui_1470': 'Aktuell gefilterte Logs als JSON exportieren, ohne vorhandene Dateien zu überschreiben.',
        'ui_1475': 'Schließen',
        'ui_1476': 'Build-Log-Verlauf schließen.',
        'ui_1499': 'F5: Aktualisieren · Strg+F: Suche · Enter: Log öffnen · Strg+C: Pfad kopieren',
        'ui_1538': 'Ereignis- und Fehlerhistorie',
        'ui_1543': 'Filter:',
        'ui_1545': 'Alle',
        'ui_1546': 'Fehler',
        'ui_1547': 'Warnungen',
        'ui_1548': 'Erfolge',
        'ui_1551': 'Text suchen…',
        'ui_1596': 'Gefiltert exportieren…',
        'ui_1597': 'Schließen',
        'ui_1600': 'Ereignisse exportieren',
        'ui_1632': 'Systemdiagnose & Build-Logs',
        'ui_1636': 'Nur lesende Prüfung. Es wird kein Build gestartet/abgebrochen und es werden keine Logs '
                   'gelöscht.',
        'ui_1642': 'Diagnose wird vorbereitet …',
        'ui_1918': 'Diagnosebericht speichern',
        'ui_1932': 'Jetzt aktualisieren',
        'ui_1933': 'System, Werkzeuge und Build-Logs erneut lesend prüfen.',
        'ui_1935': 'Bericht speichern…',
        'ui_1936': 'Aktuelle Diagnose als JSON-Datei exportieren.',
        'ui_1938': 'Live-Aktualisierung: AUS',
        'ui_1941': 'Aktualisiert Diagnose und Log-Status alle 5 Sekunden. Startet oder beendet keine Builds.',
        'ui_1952': 'Live-Aktualisierung: EIN',
        'ui_1956': 'Live-Aktualisierung: AUS',
        'ui_1959': 'Schließen',
        'ui_1960': 'Build-Log-Verlauf schließen.',
        'ui_1962': 'Ereignishistorie…',
        'ui_1963': 'Gespeicherte Fehler, Warnungen und Erfolge filtern und exportieren.',
        'live_on': 'Live-Aktualisierung: AN',
        'live_off': 'Live-Aktualisierung: AUS',
        'dialog_421': 'Speichere Log...',
        'dialog_590': 'Text kopieren',
        'dialog_592': 'Schließen',
        'dialog_610': 'BUILD-LOG-ANALYSE',
        'dialog_616': 'BUILD-LOG-ANALYSE',
        'dialog_627': 'BUILD-LOG-ANALYSE',
        'dialog_971': 'Fehler im Build-Log-Verlauf',
        'dialog_972': 'Der Build-Log-Verlauf konnte nicht geöffnet werden. Die Haupt-GUI bleibt geöffnet.\n'
                      '\n',
        'dialog_995': 'BUILD-LOG-VERLAUF',
        'dialog_1006': 'Suche:',
        'dialog_1008': 'Dateiname oder Status…',
        'dialog_1015': 'Nach Fehlern und Warnungen filtern',
        'dialog_1131': 'Fehler im Build-Log-Verlauf',
        'dialog_1132': 'Der Build-Log-Verlauf konnte diesen Schritt nicht ausführen. Die GUI bleibt '
                       'geöffnet.\n'
                       '\n',
        'dialog_1198': '\n'
                       'Inhaltsanalyse wegen des Gesamtlimits von 32 MiB übersprungen; Status und '
                       'Trefferzahlen sind unbekannt.',
        'dialog_1202': '\nInhaltsanalyse begrenzt; Fehler-/Warnungszahlen können unvollständig sein.',
        'dialog_1229': 'Log ansehen: ',
        'dialog_1244': '\n\n[Ansicht gekürzt: nur die ersten 8 MiB werden angezeigt.]',
        'dialog_1249': 'Log konnte nicht gelesen werden: ',
        'dialog_1251': 'Schließen',
        'dialog_1261': 'Hinweis',
        'dialog_1262': 'Bitte genau zwei Logs auswählen (Strg-Klick für Mehrfachauswahl).',
        'dialog_1268': 'Build-Logs vergleichen: ',
        'dialog_1297': 'Datei gekürzt: maximal 2 MiB je Log.',
        'dialog_1301': 'Die Inhalte sind identisch.',
        'dialog_1303': 'Vergleich fehlgeschlagen: ',
        'dialog_1304': 'Schließen',
        'dialog_1311': 'Hinweis',
        'dialog_1312': 'Keine Logs zum Exportieren vorhanden.',
        'dialog_1314': 'Log-Verlauf als CSV speichern',
        'dialog_1324': 'Export erfolgreich',
        'dialog_1326': 'Datei existiert',
        'dialog_1327': 'Datei existiert bereits; bitte anderen Namen wählen.',
        'dialog_1329': 'Exportfehler',
        'dialog_1336': 'Hinweis',
        'dialog_1337': 'Keine Logs zum Exportieren vorhanden.',
        'dialog_1343': 'Log-Verlauf als JSON speichern',
        'dialog_1345': 'JSON-Datei (*.json)',
        'dialog_1379': 'Export erfolgreich',
        'dialog_1380': 'JSON-Export gespeichert unter:\n',
        'dialog_1384': 'Datei existiert',
        'dialog_1385': 'Die Datei existiert bereits. Bitte einen anderen Namen wählen.',
        'dialog_1390': 'Exportfehler',
        'dialog_1391': 'JSON-Export fehlgeschlagen:\n',
        'dialog_1419': 'Identische Build-Logs',
        'dialog_1432': 'Keine byte-identischen Logs gefunden.',
        'dialog_1434': 'Nicht lesbar:',
        'dialog_1437': 'Schließen',
        'dialog_1445': 'Build-Übersicht',
        'status_filter_all': 'Alle Status',
        'status_filter_success': 'Erfolgreich',
        'status_filter_failed': 'Fehlgeschlagen',
        'status_filter_unknown': 'Unbekannt',
        'status_filter_started': 'Gestartet',
        'status_filter_read_error': 'Lesefehler',
        'issue_filter_all': 'Alle Logs',
        'issue_filter_errors': 'Mit Fehlern',
        'issue_filter_errors_warnings': 'Mit Fehlern oder Warnungen',
        'column_file': 'Projekt/Datei',
        'column_status': 'Status',
        'column_modified': 'Geändert',
        'column_size': 'Größe',
        'column_errors': 'Fehler',
        'column_warnings': 'Warnungen',
        'display_scan_limit': 'Unbekannt (Scan-Limit)',
        'display_started': 'Gestartet – Abschluss fehlt',
        'display_failed': 'Fehlgeschlagen ({code})',
        'display_summary': '{visible} von {total} Logs angezeigt · {failed} fehlgeschlagen · {unknown} '
                           'unbekannt',
        'analysis_directory_error': 'Build-Log-Ordner kann nicht gelesen werden: {detail}',
        'analysis_no_logs': 'Keine Build-Logs gefunden. Erwarteter Ordner: {directory}',
        'analysis_read_error': 'Log konnte nicht gelesen werden: {detail}',
        'analysis_success': 'ERFOLGREICH',
        'analysis_failed': 'FEHLGESCHLAGEN',
        'analysis_started': 'GESTARTET – Abschlussmarker fehlt',
        'analysis_exit_success': 'ERFOLGREICH (Exit-Code 0)',
        'analysis_exit_failed': 'FEHLGESCHLAGEN (Exit-Code {code})',
        'analysis_indicators': 'FEHLERHINWEISE GEFUNDEN – Ergebnis nicht bestätigt',
        'analysis_unknown': 'UNBEKANNT – kein eindeutiger Abschlussmarker',
        'analysis_heading': 'BUILD-LOG-Analyse: {filename}',
        'analysis_project': 'Projekt: {project}',
        'analysis_status': 'Status: {status}',
        'analysis_timestamp': 'Analysiert am: {timestamp}',
        'analysis_modified': 'Log geändert: {timestamp}',
        'analysis_start': 'Startzeit: {timestamp}',
        'analysis_completion': 'Abschlusszeile: {detail}',
        'analysis_counts': 'Fehler-Treffer: {errors} | Warnungen: {warnings}',
        'analysis_errors': '--- Fehler ---',
        'analysis_warnings': '--- Warnungen (max. 15) ---',
        'analysis_no_indicators': 'Keine typischen Fehler-/Warnungsmuster gefunden; das ist kein sicherer '
                                  'Erfolgsnachweis.',
        'analysis_full_log': 'Vollständiges Log: {path}',
        'analysis_recent': '--- Weitere aktuelle Logs ---',
        'analysis_recent_success': 'Erfolg',
        'analysis_recent_failed': 'Fehler',
        'analysis_recent_incomplete': 'Abschluss fehlt',
        'analysis_recent_unknown': 'Unbekannt',
        'analysis_recent_unreadable': 'nicht lesbar',
        'analysis_title': 'BUILD-LOG-ANALYSE – {filename}',
        'analysis_line': 'Zeile {number}: {line}',
        'report_2159': 'BUILD-ÜBERSICHT',
        'report_2161': 'Logs gesamt: {total}',
        'report_2162': 'Erfolgreich: {successful}',
        'report_2163': 'Fehlgeschlagen: {failed}',
        'report_2164': 'Gestartet / ohne Abschlussmarker: {started}',
        'report_2165': 'Unbekannter Status: {unknown}',
        'report_2166': 'Lesefehler: {unreadable}',
        'report_2167': 'Erkannte Fehler-Treffer insgesamt: {errors}',
        'report_2168': 'Erkannte Warnungs-Treffer insgesamt: {warnings}',
        'report_2171': 'Neueste Logs:',
        'report_2176': 'Keine Logs gefunden.',
        'report_2177': 'Hinweis: Fehler- und Warnungszahlen beruhen auf Textmustern; sie sind keine '
                       'vollständige Compilerdiagnose.',
        'report_2179': 'Schließen',
        'report_2187': 'Log-Prüfung',
        'report_2204': 'Leere Datei',
        'report_2206': 'Große Datei ({size} Bytes; Inhalt nur teilweise geprüft)',
        'report_2214': 'Letzte Zeile ohne Zeilenumbruch',
        'report_2217': 'Ungültige UTF-8-Sequenzen möglich (kann auch andere Kodierung sein)',
        'report_2220': 'Startmarker ohne Abschlussmarker im geprüften Inhalt',
        'report_2223': 'Prüfung auf 8 MiB begrenzt',
        'report_2226': 'Nicht lesbar: ',
        'report_2230': 'Hinweis: nur die ersten {max_files} Logs geprüft.',
        'report_2232': 'Geprüfte Logs: {checked}\nAuffällige Dateien: {finding_count}\n\n',
        'report_2237': 'Keine Auffälligkeiten nach den einfachen Plausibilitätsprüfungen gefunden. Das '
                       'bestätigt nicht die fachliche Richtigkeit des Logs.',
        'report_2239': 'Schließen',
        'report_success_rate': 'Erfolgsquote bei abgeschlossenen Builds: {success_rate:.1f}%',
        'report_success_rate_unavailable': 'Erfolgsquote: nicht berechenbar (keine abgeschlossenen Builds)',
        'findings_refresh': 'Aktualisieren',
        'findings_refresh_tip': 'Log-Liste neu einlesen (F5).',
        'findings_open_selected': 'Ausgewähltes Log öffnen',
        'findings_open_selected_tip': 'Vorschau des ausgewählten Logs öffnen (Enter).',
        'findings_select_first': 'Bitte zuerst ein Log auswählen.',
        'findings_findings_title': 'Fehler- und Warnungsdetails: ',
        'findings_findings_omitted': '… weitere Treffer ausgelassen …',
        'findings_findings_empty': 'Keine passenden Fehler- oder Warnungszeilen gefunden.',
        'export_analysis_save': 'Analysebericht speichern',
        'export_text_file': 'Textdatei (*.txt)',
        'export_analysis_heading': 'BUILD-LOG-ANALYSEBERICHT',
        'export_file': 'Datei: ',
        'export_path': 'Pfad: ',
        'export_status': 'Status: ',
        'export_modified': 'Geändert: ',
        'export_size': 'Größe: ',
        'export_error_matches': 'Fehler-Treffer: ',
        'export_warning_matches': 'Warnungs-Treffer: ',
        'export_created': 'Erstellt: ',
        'export_generated': 'Erstellt: ',
        'export_findings': 'Fehler- und Warnungszeilen (max. 500):',
        'export_no_matches': 'Keine passenden Zeilen gefunden.',
        'export_saved': 'Bericht gespeichert',
        'export_analysis_saved': 'Analysebericht gespeichert unter:\n',
        'export_analysis_failed': 'Der Analysebericht konnte nicht gespeichert werden:\n',
        'export_no_logs': 'Keine Logs',
        'export_empty_selection': 'Die aktuelle Auswahl enthält keine Logs.',
        'export_digest_save': 'Fehlerübersicht speichern',
        'export_digest_heading': 'BUILD-LOG-FEHLERÜBERSICHT',
        'export_filtered_logs': 'Logs in aktueller Filterauswahl: ',
        'export_digest_note': 'Hinweis: Musterbasierte Erkennung; Treffer sind keine vollständige '
                              'Compilerdiagnose.',
        'export_errors': 'Fehler: ',
        'export_warnings': 'Warnungen: ',
        'export_unreadable': '  Log nicht lesbar: ',
        'export_no_findings': '  Keine passenden Fehler-/Warnungszeilen gefunden.',
        'export_export_complete': 'Export abgeschlossen',
        'export_digest_saved': 'Fehlerübersicht gespeichert:\n',
        'export_digest_failed': 'Fehlerübersicht konnte nicht gespeichert werden:\n',
        'event_saved_log': '✅ Log gespeichert: {path}',
        'event_analysis_stopped': 'BUILD-LOG-Analyse abgebrochen; die GUI bleibt geöffnet. Details: {detail}',
        'event_error_title': 'Fehler',
        'event_history_stopped': 'Build-Log-Verlauf wurde sicher beendet; die Haupt-GUI bleibt geöffnet.\n',
        'event_count': '{visible} Einträge angezeigt · {total} insgesamt',
        'event_filename': 'ereignisse.txt',
        'event_file_exists': 'Die Datei existiert bereits.',
        'diag_s3_install': 'S3-Installation',
        'diag_s3_build': 'S3-Build',
        'diag_ncam_install': 'NCam-Installation',
        'diag_ncam_update': 'NCam-Update',
        'diag_worker_running': 'GUI-BUILD-WORKER LÄUFT',
        'diag_status_unknown': 'STATUS UNBEKANNT',
        'diag_process_candidates': 'SYSTEM-PROZESS-KANDIDATEN GEFUNDEN; GUI-ZUORDNUNG UNBEKANNT',
        'diag_no_worker': 'KEIN VERFOLGTER GUI-BUILD AKTIV',
        'diag_confidence': 'GUI-Workerstatus ist anwendungsspezifisch; gefundene Systemprozesse sind nur '
                           'Hinweise, kein Beweis.',
        'diag_git_missing': 'Git wurde nicht im PATH gefunden. Installation und PATH prüfen.',
        'diag_projects_missing': 'Keiner der erwarteten Projektordner wurde an den geprüften Orten gefunden. '
                                 'Projektpfad/SIMPLEBUILD_DIR prüfen.',
        'diag_log_dir_missing': 'Der Build-Log-Ordner existiert noch nicht oder liegt an einem anderen Ort.',
        'diag_review_errors': 'Fehlerindikatoren in Build-Logs prüfen: ',
        'diag_log_unknown': 'UNBEKANNT',
        'diag_log_success': 'ERFOLGREICH (Marker)',
        'diag_log_failed': 'FEHLGESCHLAGEN (Marker)',
        'diag_log_started': 'GESTARTET, Abschlussmarker fehlt',
        'diag_log_indicators': 'FEHLERHINWEISE gefunden',
        'diag_log_read_error': 'LESEFEHLER',
        'diag_worker_state_running': 'LÄUFT',
        'diag_worker_state_finished': 'BEENDET',
        'diag_worker_state_inactive': 'NICHT AKTIV / UNBEKANNT',
        'diag_summary_incomplete': 'Diagnose konnte nicht vollständig erstellt werden. Details stehen unten.',
        'diag_summary_windows': 'Fehlende Windows-Werkzeuge: {items}',
        'diag_summary_wsl': 'Fehlende WSL-Werkzeuge: {items}',
        'diag_summary_none': 'keine',
        'diag_summary_repos': 'Repository-/Projektordner gefunden: {items}',
        'diag_summary_no_repos': 'keine der geprüften Ordner',
        'diag_summary_logs': 'Build-Logs: {count} gefunden',
        'diag_summary_workers': 'Aktive GUI-Worker: {items}',
        'diag_summary_no_workers': 'keine erkannt',
        'diag_summary_recommendations': 'Empfehlungen: {items}',
        'diag_summary_no_recommendations': 'keine zusätzlichen Hinweise',
        'diag_save_error_title': 'Diagnosefehler',
        'diag_save_error_detail': 'Der Bericht konnte nicht erstellt werden: ',
        'diag_saved': 'Gespeichert',
        'diag_file_exists_detail': 'Die Datei existiert bereits; bitte einen anderen Namen wählen.',
        'rest_directory_unreadable': 'Log-Ordner nicht lesbar',
        'rest_display_limit': 'Anzeige auf die {maximum} neuesten Logs begrenzt; {omitted} ältere Logs '
                              'ausgelassen.',
        'rest_comparison_details': 'ALT: {first}  |  Status: {first_status}\n'
                                   'NEU: {second}  |  Status: {second_status}',
        'rest_duplicate_group': 'Gruppe {number} – identischer Inhalt ({size} Bytes):'},
 'en': {'ui_1429': 'Build summary',
        'ui_1430': 'Show a summary of all discovered logs.',
        'ui_1432': 'Check logs',
        'ui_1433': 'Checks basic log anomalies without modifying files.',
        'ui_1435': 'Find duplicates',
        'ui_1436': 'Find byte-identical logs using SHA-256; files remain unchanged.',
        'ui_1438': 'Compare logs',
        'ui_1439': 'Select exactly two logs to view their differences.',
        'ui_1441': 'Errors/Warnings',
        'ui_1442': 'Show detected error and warning lines from the selected log.',
        'ui_1444': 'Save analysis report…',
        'ui_1445': 'Save a text report for the selected log.',
        'ui_1447': 'Export error digest…',
        'ui_1448': 'Export error/warning matches for the currently filtered logs in one report.',
        'ui_1450': 'Live refresh: OFF',
        'ui_1451': 'Toggle automatic refresh every 10 seconds.',
        'ui_1465': 'Export CSV…',
        'ui_1466': 'Save the currently filtered logs as CSV.',
        'ui_1468': 'Export JSON…',
        'ui_1470': 'Export currently filtered logs as JSON without overwriting existing files.',
        'ui_1475': 'Close',
        'ui_1476': 'Close build log history.',
        'ui_1499': 'F5: Refresh · Ctrl+F: Search · Enter: Open log · Ctrl+C: Copy path',
        'ui_1538': 'Event and error history',
        'ui_1543': 'Level:',
        'ui_1545': 'All',
        'ui_1546': 'Errors',
        'ui_1547': 'Warnings',
        'ui_1548': 'Successes',
        'ui_1551': 'Search text…',
        'ui_1596': 'Export filtered…',
        'ui_1597': 'Close',
        'ui_1600': 'Export events',
        'ui_1632': 'System diagnostics & build logs',
        'ui_1636': 'Read-only checks. No build is started/cancelled and no logs are deleted.',
        'ui_1642': 'Preparing diagnostics …',
        'ui_1918': 'Save diagnostic report',
        'ui_1932': 'Refresh now',
        'ui_1933': 'Re-check system, tools and build logs without modifying them.',
        'ui_1935': 'Save report…',
        'ui_1936': 'Export the current diagnostics as a JSON file.',
        'ui_1938': 'Live refresh: OFF',
        'ui_1941': 'Refreshes diagnostics and log status every 5 seconds. Does not start or stop builds.',
        'ui_1952': 'Live refresh: ON',
        'ui_1956': 'Live refresh: OFF',
        'ui_1959': 'Close',
        'ui_1960': 'Close build log history.',
        'ui_1962': 'Event history…',
        'ui_1963': 'Filter and export saved errors, warnings and successes.',
        'live_on': 'Live refresh: ON',
        'live_off': 'Live refresh: OFF',
        'dialog_421': 'Saving Log...',
        'dialog_590': 'Copy text',
        'dialog_592': 'Close',
        'dialog_610': 'BUILD LOG ANALYSIS',
        'dialog_616': 'BUILD LOG ANALYSIS',
        'dialog_627': 'BUILD LOG ANALYSIS',
        'dialog_971': 'Build log history error',
        'dialog_972': 'Build log history could not be opened. The main GUI will remain open.\n\n',
        'dialog_995': 'BUILD LOG HISTORY',
        'dialog_1006': 'Search:',
        'dialog_1008': 'Filename or status…',
        'dialog_1015': 'Filter by errors and warnings',
        'dialog_1131': 'Build log history error',
        'dialog_1132': 'Build log history could not complete this action. The GUI will remain open.\n\n',
        'dialog_1198': '\nContent scan skipped due to the 32 MiB total limit; status and counts are unknown.',
        'dialog_1202': '\nContent scan was limited; error/warning counts may be incomplete.',
        'dialog_1229': 'View log: ',
        'dialog_1244': '\n\n[Preview truncated: showing only the first 8 MiB.] ',
        'dialog_1249': 'Could not read log: ',
        'dialog_1251': 'Close',
        'dialog_1261': 'Notice',
        'dialog_1262': 'Please select exactly two logs (Ctrl-click to select multiple rows).',
        'dialog_1268': 'Compare build logs: ',
        'dialog_1297': 'File truncated: maximum 2 MiB per log.',
        'dialog_1301': 'The contents are identical.',
        'dialog_1303': 'Comparison failed: ',
        'dialog_1304': 'Close',
        'dialog_1311': 'Notice',
        'dialog_1312': 'No logs available to export.',
        'dialog_1314': 'Save log history as CSV',
        'dialog_1324': 'Export successful',
        'dialog_1326': 'File exists',
        'dialog_1327': 'File already exists; choose another name.',
        'dialog_1329': 'Export error',
        'dialog_1336': 'Notice',
        'dialog_1337': 'No logs available to export.',
        'dialog_1343': 'Save log history as JSON',
        'dialog_1345': 'JSON file (*.json)',
        'dialog_1379': 'Export successful',
        'dialog_1380': 'JSON export saved to:\n',
        'dialog_1384': 'File exists',
        'dialog_1385': 'The file already exists. Please choose another name.',
        'dialog_1390': 'Export error',
        'dialog_1391': 'JSON export failed:\n',
        'dialog_1419': 'Identical build logs',
        'dialog_1432': 'No byte-identical logs found.',
        'dialog_1434': 'Unreadable:',
        'dialog_1437': 'Close',
        'dialog_1445': 'Build summary',
        'status_filter_all': 'All statuses',
        'status_filter_success': 'Successful',
        'status_filter_failed': 'Failed',
        'status_filter_unknown': 'Unknown',
        'status_filter_started': 'Started',
        'status_filter_read_error': 'Read error',
        'issue_filter_all': 'All logs',
        'issue_filter_errors': 'With errors',
        'issue_filter_errors_warnings': 'With errors or warnings',
        'column_file': 'Project/File',
        'column_status': 'Status',
        'column_modified': 'Modified',
        'column_size': 'Size',
        'column_errors': 'Errors',
        'column_warnings': 'Warnings',
        'display_scan_limit': 'Unknown (scan limit)',
        'display_started': 'Started – completion missing',
        'display_failed': 'Failed ({code})',
        'display_summary': 'Showing {visible} of {total} logs · {failed} failed · {unknown} unknown',
        'analysis_directory_error': 'Cannot read build-log directory: {detail}',
        'analysis_no_logs': 'No build logs found. Expected folder: {directory}',
        'analysis_read_error': 'Could not read log: {detail}',
        'analysis_success': 'SUCCESSFUL',
        'analysis_failed': 'FAILED',
        'analysis_started': 'STARTED – completion marker missing',
        'analysis_exit_success': 'SUCCESSFUL (exit code 0)',
        'analysis_exit_failed': 'FAILED (exit code {code})',
        'analysis_indicators': 'ERROR INDICATORS FOUND – outcome not confirmed',
        'analysis_unknown': 'UNKNOWN – no definitive completion marker',
        'analysis_heading': 'BUILD LOG ANALYSIS: {filename}',
        'analysis_project': 'Project: {project}',
        'analysis_status': 'Status: {status}',
        'analysis_timestamp': 'Analyzed at: {timestamp}',
        'analysis_modified': 'Log modified: {timestamp}',
        'analysis_start': 'Start time: {timestamp}',
        'analysis_completion': 'Completion line: {detail}',
        'analysis_counts': 'Error matches: {errors} | Warnings: {warnings}',
        'analysis_errors': '--- Errors ---',
        'analysis_warnings': '--- Warnings (max. 15) ---',
        'analysis_no_indicators': 'No common error/warning patterns found; this does not guarantee success.',
        'analysis_full_log': 'Full log: {path}',
        'analysis_recent': '--- Other recent logs ---',
        'analysis_recent_success': 'Success',
        'analysis_recent_failed': 'Failed',
        'analysis_recent_incomplete': 'Completion missing',
        'analysis_recent_unknown': 'Unknown',
        'analysis_recent_unreadable': 'unreadable',
        'analysis_title': 'BUILD LOG ANALYSIS – {filename}',
        'analysis_line': 'Line {number}: {line}',
        'report_2159': 'BUILD SUMMARY',
        'report_2161': 'Total logs: {total}',
        'report_2162': 'Successful: {successful}',
        'report_2163': 'Failed: {failed}',
        'report_2164': 'Started / missing completion marker: {started}',
        'report_2165': 'Unknown status: {unknown}',
        'report_2166': 'Read errors: {unreadable}',
        'report_2167': 'Detected error matches: {errors}',
        'report_2168': 'Detected warning matches: {warnings}',
        'report_2171': 'Most recent logs:',
        'report_2176': 'No logs found.',
        'report_2177': 'Note: error and warning counts are based on text patterns; they are not a complete '
                       'compiler diagnosis.',
        'report_2179': 'Close',
        'report_2187': 'Log integrity check',
        'report_2204': 'Empty file',
        'report_2206': 'Large file ({size} bytes; content only partially checked)',
        'report_2214': 'Last line has no line ending',
        'report_2217': 'Possible invalid UTF-8 sequences (file may use another encoding)',
        'report_2220': 'Start marker without completion marker in checked content',
        'report_2223': 'Check limited to 8 MiB',
        'report_2226': 'Unreadable: ',
        'report_2230': 'Note: only the first {max_files} logs were checked.',
        'report_2232': 'Logs checked: {checked}\nFiles with findings: {finding_count}\n\n',
        'report_2237': "No issues found by these basic sanity checks. This does not certify the log's "
                       'correctness.',
        'report_2239': 'Close',
        'report_success_rate': 'Success rate for completed builds: {success_rate:.1f}%',
        'report_success_rate_unavailable': 'Success rate: unavailable (no completed builds)',
        'findings_refresh': 'Refresh',
        'findings_refresh_tip': 'Reload the log list (F5).',
        'findings_open_selected': 'Open selected log',
        'findings_open_selected_tip': 'Open a preview of the selected log (Enter).',
        'findings_select_first': 'Please select a log first.',
        'findings_findings_title': 'Error and warning details: ',
        'findings_findings_omitted': '… additional matches omitted …',
        'findings_findings_empty': 'No matching error or warning lines found.',
        'export_analysis_save': 'Save analysis report',
        'export_text_file': 'Text file (*.txt)',
        'export_analysis_heading': 'BUILD LOG ANALYSIS REPORT',
        'export_file': 'File: ',
        'export_path': 'Path: ',
        'export_status': 'Status: ',
        'export_modified': 'Modified: ',
        'export_size': 'Size: ',
        'export_error_matches': 'Error matches: ',
        'export_warning_matches': 'Warning matches: ',
        'export_created': 'Created: ',
        'export_generated': 'Generated: ',
        'export_findings': 'Error and warning lines (max. 500):',
        'export_no_matches': 'No matching lines found.',
        'export_saved': 'Report saved',
        'export_analysis_saved': 'Analysis report saved to:\n',
        'export_analysis_failed': 'Could not save analysis report:\n',
        'export_no_logs': 'No logs',
        'export_empty_selection': 'The current selection contains no logs.',
        'export_digest_save': 'Save error digest',
        'export_digest_heading': 'BUILD LOG ERROR DIGEST',
        'export_filtered_logs': 'Logs in current filtered selection: ',
        'export_digest_note': 'Note: pattern-based detection; matches are not a complete compiler diagnosis.',
        'export_errors': 'Errors: ',
        'export_warnings': 'Warnings: ',
        'export_unreadable': '  Log unreadable: ',
        'export_no_findings': '  No matching error/warning lines found.',
        'export_export_complete': 'Export complete',
        'export_digest_saved': 'Error digest saved:\n',
        'export_digest_failed': 'Could not save error digest:\n',
        'event_saved_log': '✅ Log saved: {path}',
        'event_analysis_stopped': 'BUILD LOG analysis stopped; the GUI will remain open. Details: {detail}',
        'event_error_title': 'Error',
        'event_history_stopped': 'Build log history was stopped safely; the main GUI remains open.\n',
        'event_count': 'Showing {visible} entries · {total} total',
        'event_filename': 'events.txt',
        'event_file_exists': 'That file already exists.',
        'diag_s3_install': 'S3 installation',
        'diag_s3_build': 'S3 build',
        'diag_ncam_install': 'NCam installation',
        'diag_ncam_update': 'NCam update',
        'diag_worker_running': 'GUI BUILD WORKER RUNNING',
        'diag_status_unknown': 'STATUS UNKNOWN',
        'diag_process_candidates': 'SYSTEM PROCESS CANDIDATES FOUND; NOT ATTRIBUTED TO GUI',
        'diag_no_worker': 'NO TRACKED GUI BUILD RUNNING',
        'diag_confidence': 'GUI worker state is application-specific; system process matches are indicators '
                           'only, not proof.',
        'diag_git_missing': 'Git was not found on PATH. Check the installation and PATH.',
        'diag_projects_missing': 'No expected project folders were found in checked locations. Check the '
                                 'project path/SIMPLEBUILD_DIR.',
        'diag_log_dir_missing': 'The build-log directory does not exist yet or is located elsewhere.',
        'diag_review_errors': 'Review error indicators in build logs: ',
        'diag_log_unknown': 'UNKNOWN',
        'diag_log_success': 'SUCCESS (marker)',
        'diag_log_failed': 'FAILED (marker)',
        'diag_log_started': 'STARTED, completion marker missing',
        'diag_log_indicators': 'ERROR INDICATORS FOUND',
        'diag_log_read_error': 'READ ERROR',
        'diag_worker_state_running': 'RUNNING',
        'diag_worker_state_finished': 'FINISHED',
        'diag_worker_state_inactive': 'NOT RUNNING / UNKNOWN',
        'diag_summary_incomplete': 'Diagnostics could not be completed. Details are shown below.',
        'diag_summary_windows': 'Missing Windows tools: {items}',
        'diag_summary_wsl': 'Missing WSL tools: {items}',
        'diag_summary_none': 'none',
        'diag_summary_repos': 'Project/repository folders found: {items}',
        'diag_summary_no_repos': 'none of the checked folders',
        'diag_summary_logs': 'Build logs: {count} found',
        'diag_summary_workers': 'Active GUI workers: {items}',
        'diag_summary_no_workers': 'none detected',
        'diag_summary_recommendations': 'Recommendations: {items}',
        'diag_summary_no_recommendations': 'no additional hints',
        'diag_save_error_title': 'Diagnostic error',
        'diag_save_error_detail': 'The report could not be generated: ',
        'diag_saved': 'Saved',
        'diag_file_exists_detail': 'That file already exists; choose another name.',
        'rest_directory_unreadable': 'Log directory unreadable',
        'rest_display_limit': 'Showing the {maximum} newest logs; omitted {omitted} older logs.',
        'rest_comparison_details': 'FIRST: {first}  |  Status: {first_status}\n'
                                   'SECOND: {second}  |  Status: {second_status}',
        'rest_duplicate_group': 'Group {number} – identical content ({size} bytes):'},
 'it': {'ui_1429': 'Riepilogo compilazioni',
        'ui_1430': 'Mostra un riepilogo di tutti i log trovati.',
        'ui_1432': 'Verifica log',
        'ui_1433': 'Verifica semplici anomalie nei log senza modificare i file.',
        'ui_1435': 'Trova duplicati',
        'ui_1436': 'Trova log identici byte per byte tramite SHA-256; i file restano invariati.',
        'ui_1438': 'Confronta log',
        'ui_1439': 'Seleziona esattamente due log per visualizzare le differenze.',
        'ui_1441': 'Errori/Avvisi',
        'ui_1442': 'Mostra le righe di errore e avviso rilevate nel log selezionato.',
        'ui_1444': 'Salva rapporto di analisi…',
        'ui_1445': 'Salva un rapporto di testo per il log selezionato.',
        'ui_1447': 'Esporta riepilogo errori…',
        'ui_1448': 'Esporta in un unico rapporto gli errori e gli avvisi dei log filtrati.',
        'ui_1450': 'Aggiornamento automatico: OFF',
        'ui_1451': "Attiva o disattiva l'aggiornamento automatico ogni 10 secondi.",
        'ui_1465': 'Esporta CSV…',
        'ui_1466': 'Salva i log attualmente filtrati come CSV.',
        'ui_1468': 'Esporta JSON…',
        'ui_1470': 'Esporta i log filtrati come JSON senza sovrascrivere file esistenti.',
        'ui_1475': 'Chiudi',
        'ui_1476': 'Chiudi la cronologia dei log di compilazione.',
        'ui_1499': 'F5: Aggiorna · Ctrl+F: Cerca · Invio: Apri log · Ctrl+C: Copia percorso',
        'ui_1538': 'Cronologia eventi ed errori',
        'ui_1543': 'Filtro:',
        'ui_1545': 'Tutti',
        'ui_1546': 'Errori',
        'ui_1547': 'Avvisi',
        'ui_1548': 'Operazioni riuscite',
        'ui_1551': 'Cerca testo…',
        'ui_1596': 'Esporta risultati filtrati…',
        'ui_1597': 'Chiudi',
        'ui_1600': 'Esporta eventi',
        'ui_1632': 'Diagnostica di sistema e log di compilazione',
        'ui_1636': 'Controllo in sola lettura. Nessuna compilazione viene avviata o interrotta e nessun log '
                   'viene eliminato.',
        'ui_1642': 'Preparazione diagnostica …',
        'ui_1918': 'Salva rapporto diagnostico',
        'ui_1932': 'Aggiorna ora',
        'ui_1933': 'Verifica nuovamente sistema, strumenti e log senza modificarli.',
        'ui_1935': 'Salva rapporto…',
        'ui_1936': 'Esporta la diagnostica corrente come file JSON.',
        'ui_1938': 'Aggiornamento automatico: OFF',
        'ui_1941': 'Aggiorna diagnostica e stato dei log ogni 5 secondi. Non avvia né interrompe '
                   'compilazioni.',
        'ui_1952': 'Aggiornamento automatico: ON',
        'ui_1956': 'Aggiornamento automatico: OFF',
        'ui_1959': 'Chiudi',
        'ui_1960': 'Chiudi la cronologia dei log di compilazione.',
        'ui_1962': 'Cronologia eventi…',
        'ui_1963': 'Filtra ed esporta errori, avvisi e operazioni riuscite registrati.',
        'live_on': 'Aggiornamento automatico: ON',
        'live_off': 'Aggiornamento automatico: OFF',
        'dialog_421': 'Salvataggio log...',
        'dialog_590': 'Copia testo',
        'dialog_592': 'Chiudi',
        'dialog_610': 'ANALISI LOG DI COMPILAZIONE',
        'dialog_616': 'ANALISI LOG DI COMPILAZIONE',
        'dialog_627': 'ANALISI LOG DI COMPILAZIONE',
        'dialog_971': 'Errore nella cronologia dei log',
        'dialog_972': "Impossibile aprire la cronologia dei log di compilazione. L'interfaccia principale "
                      'rimane aperta.\n'
                      '\n',
        'dialog_995': 'CRONOLOGIA LOG DI COMPILAZIONE',
        'dialog_1006': 'Cerca:',
        'dialog_1008': 'Nome file o stato…',
        'dialog_1015': 'Filtra per errori e avvisi',
        'dialog_1131': 'Errore nella cronologia dei log',
        'dialog_1132': "Impossibile completare questa operazione nella cronologia dei log. L'interfaccia "
                       'rimane aperta.\n'
                       '\n',
        'dialog_1198': '\n'
                       'Analisi del contenuto saltata a causa del limite totale di 32 MiB; stato e conteggi '
                       'sconosciuti.',
        'dialog_1202': '\n'
                       'Analisi del contenuto limitata; i conteggi di errori e avvisi potrebbero essere '
                       'incompleti.',
        'dialog_1229': 'Visualizza log: ',
        'dialog_1244': '\n\n[Anteprima ridotta: vengono mostrati solo i primi 8 MiB.]',
        'dialog_1249': 'Impossibile leggere il log: ',
        'dialog_1251': 'Chiudi',
        'dialog_1261': 'Avviso',
        'dialog_1262': 'Seleziona esattamente due log (Ctrl+clic per la selezione multipla).',
        'dialog_1268': 'Confronta log di compilazione: ',
        'dialog_1297': 'File troncato: massimo 2 MiB per log.',
        'dialog_1301': 'I contenuti sono identici.',
        'dialog_1303': 'Confronto non riuscito: ',
        'dialog_1304': 'Chiudi',
        'dialog_1311': 'Avviso',
        'dialog_1312': "Nessun log disponibile per l'esportazione.",
        'dialog_1314': 'Salva cronologia log come CSV',
        'dialog_1324': 'Esportazione riuscita',
        'dialog_1326': 'File esistente',
        'dialog_1327': 'Il file esiste già; scegli un altro nome.',
        'dialog_1329': 'Errore di esportazione',
        'dialog_1336': 'Avviso',
        'dialog_1337': "Nessun log disponibile per l'esportazione.",
        'dialog_1343': 'Salva cronologia log come JSON',
        'dialog_1345': 'File JSON (*.json)',
        'dialog_1379': 'Esportazione riuscita',
        'dialog_1380': 'Esportazione JSON salvata in:\n',
        'dialog_1384': 'File esistente',
        'dialog_1385': 'Il file esiste già. Scegli un altro nome.',
        'dialog_1390': 'Errore di esportazione',
        'dialog_1391': 'Esportazione JSON non riuscita:\n',
        'dialog_1419': 'Log di compilazione identici',
        'dialog_1432': 'Nessun log identico byte per byte trovato.',
        'dialog_1434': 'Non leggibile:',
        'dialog_1437': 'Chiudi',
        'dialog_1445': 'Riepilogo compilazioni',
        'status_filter_all': 'Tutti gli stati',
        'status_filter_success': 'Riuscito',
        'status_filter_failed': 'Non riuscito',
        'status_filter_unknown': 'Sconosciuto',
        'status_filter_started': 'Avviato',
        'status_filter_read_error': 'Errore di lettura',
        'issue_filter_all': 'Tutti i log',
        'issue_filter_errors': 'Con errori',
        'issue_filter_errors_warnings': 'Con errori o avvisi',
        'column_file': 'Progetto/File',
        'column_status': 'Stato',
        'column_modified': 'Modificato',
        'column_size': 'Dimensione',
        'column_errors': 'Errori',
        'column_warnings': 'Avvisi',
        'display_scan_limit': 'Sconosciuto (limite di scansione)',
        'display_started': 'Avviato – completamento mancante',
        'display_failed': 'Non riuscito ({code})',
        'display_summary': '{visible} di {total} log visualizzati · {failed} non riusciti · {unknown} '
                           'sconosciuti',
        'analysis_directory_error': 'Impossibile leggere la cartella dei log di compilazione: {detail}',
        'analysis_no_logs': 'Nessun log di compilazione trovato. Cartella prevista: {directory}',
        'analysis_read_error': 'Impossibile leggere il log: {detail}',
        'analysis_success': 'RIUSCITO',
        'analysis_failed': 'NON RIUSCITO',
        'analysis_started': 'AVVIATO – indicatore di completamento mancante',
        'analysis_exit_success': 'RIUSCITO (codice di uscita 0)',
        'analysis_exit_failed': 'NON RIUSCITO (codice di uscita {code})',
        'analysis_indicators': 'INDIZI DI ERRORE RILEVATI – esito non confermato',
        'analysis_unknown': 'SCONOSCIUTO – nessun indicatore di completamento univoco',
        'analysis_heading': 'ANALISI LOG DI COMPILAZIONE: {filename}',
        'analysis_project': 'Progetto: {project}',
        'analysis_status': 'Stato: {status}',
        'analysis_timestamp': 'Analizzato il: {timestamp}',
        'analysis_modified': 'Log modificato: {timestamp}',
        'analysis_start': 'Ora di avvio: {timestamp}',
        'analysis_completion': 'Riga di completamento: {detail}',
        'analysis_counts': 'Errori rilevati: {errors} | Avvisi: {warnings}',
        'analysis_errors': '--- Errori ---',
        'analysis_warnings': '--- Avvisi (max. 15) ---',
        'analysis_no_indicators': 'Nessun modello comune di errore o avviso rilevato; ciò non garantisce il '
                                  'successo.',
        'analysis_full_log': 'Log completo: {path}',
        'analysis_recent': '--- Altri log recenti ---',
        'analysis_recent_success': 'Riuscito',
        'analysis_recent_failed': 'Non riuscito',
        'analysis_recent_incomplete': 'Completamento mancante',
        'analysis_recent_unknown': 'Sconosciuto',
        'analysis_recent_unreadable': 'non leggibile',
        'analysis_title': 'ANALISI LOG DI COMPILAZIONE – {filename}',
        'analysis_line': 'Riga {number}: {line}',
        'report_2159': 'RIEPILOGO COMPILAZIONI',
        'report_2161': 'Log totali: {total}',
        'report_2162': 'Riusciti: {successful}',
        'report_2163': 'Non riusciti: {failed}',
        'report_2164': 'Avviati / senza indicatore di completamento: {started}',
        'report_2165': 'Stato sconosciuto: {unknown}',
        'report_2166': 'Errori di lettura: {unreadable}',
        'report_2167': 'Errori rilevati: {errors}',
        'report_2168': 'Avvisi rilevati: {warnings}',
        'report_2171': 'Log più recenti:',
        'report_2176': 'Nessun log trovato.',
        'report_2177': 'Nota: i conteggi di errori e avvisi si basano su modelli testuali; non costituiscono '
                       'una diagnosi completa del compilatore.',
        'report_2179': 'Chiudi',
        'report_2187': 'Verifica integrità dei log',
        'report_2204': 'File vuoto',
        'report_2206': 'File grande ({size} byte; contenuto verificato solo parzialmente)',
        'report_2214': 'Ultima riga senza terminatore di riga',
        'report_2217': "Possibili sequenze UTF-8 non valide (il file potrebbe usare un'altra codifica)",
        'report_2220': 'Indicatore di avvio senza indicatore di completamento nel contenuto verificato',
        'report_2223': 'Verifica limitata a 8 MiB',
        'report_2226': 'Non leggibile: ',
        'report_2230': 'Nota: verificati solo i primi {max_files} log.',
        'report_2232': 'Log verificati: {checked}\nFile con anomalie: {finding_count}\n\n',
        'report_2237': 'Nessuna anomalia rilevata dai controlli di base. Ciò non certifica la correttezza '
                       'del log.',
        'report_2239': 'Chiudi',
        'report_success_rate': 'Percentuale di successo delle compilazioni completate: {success_rate:.1f}%',
        'report_success_rate_unavailable': 'Percentuale di successo: non disponibile (nessuna compilazione '
                                           'completata)',
        'findings_refresh': 'Aggiorna',
        'findings_refresh_tip': "Ricarica l'elenco dei log (F5).",
        'findings_open_selected': 'Apri log selezionato',
        'findings_open_selected_tip': "Apri l'anteprima del log selezionato (Invio).",
        'findings_select_first': 'Seleziona prima un log.',
        'findings_findings_title': 'Dettagli di errori e avvisi: ',
        'findings_findings_omitted': '… ulteriori corrispondenze omesse …',
        'findings_findings_empty': 'Nessuna riga di errore o avviso corrispondente trovata.',
        'export_analysis_save': 'Salva rapporto di analisi',
        'export_text_file': 'File di testo (*.txt)',
        'export_analysis_heading': 'RAPPORTO DI ANALISI DEI LOG DI COMPILAZIONE',
        'export_file': 'File: ',
        'export_path': 'Percorso: ',
        'export_status': 'Stato: ',
        'export_modified': 'Modificato: ',
        'export_size': 'Dimensione: ',
        'export_error_matches': 'Errori rilevati: ',
        'export_warning_matches': 'Avvisi rilevati: ',
        'export_created': 'Creato: ',
        'export_generated': 'Generato: ',
        'export_findings': 'Righe di errore e avviso (max. 500):',
        'export_no_matches': 'Nessuna riga corrispondente trovata.',
        'export_saved': 'Rapporto salvato',
        'export_analysis_saved': 'Rapporto di analisi salvato in:\n',
        'export_analysis_failed': 'Impossibile salvare il rapporto di analisi:\n',
        'export_no_logs': 'Nessun log',
        'export_empty_selection': 'La selezione corrente non contiene log.',
        'export_digest_save': 'Salva riepilogo errori',
        'export_digest_heading': 'RIEPILOGO ERRORI DEI LOG DI COMPILAZIONE',
        'export_filtered_logs': 'Log nella selezione filtrata corrente: ',
        'export_digest_note': 'Nota: rilevamento basato su modelli; le corrispondenze non costituiscono una '
                              'diagnosi completa del compilatore.',
        'export_errors': 'Errori: ',
        'export_warnings': 'Avvisi: ',
        'export_unreadable': '  Log non leggibile: ',
        'export_no_findings': '  Nessuna riga di errore o avviso corrispondente trovata.',
        'export_export_complete': 'Esportazione completata',
        'export_digest_saved': 'Riepilogo errori salvato:\n',
        'export_digest_failed': 'Impossibile salvare il riepilogo errori:\n',
        'event_saved_log': '✅ Log salvato: {path}',
        'event_analysis_stopped': "Analisi del log di compilazione interrotta; l'interfaccia rimane aperta. "
                                  'Dettagli: {detail}',
        'event_error_title': 'Errore',
        'event_history_stopped': 'La cronologia dei log di compilazione è stata chiusa in sicurezza; '
                                 "l'interfaccia principale rimane aperta.\n",
        'event_count': '{visible} voci visualizzate · {total} totali',
        'event_filename': 'eventi.txt',
        'event_file_exists': 'Il file esiste già.',
        'diag_s3_install': 'Installazione S3',
        'diag_s3_build': 'Compilazione S3',
        'diag_ncam_install': 'Installazione NCam',
        'diag_ncam_update': 'Aggiornamento NCam',
        'diag_worker_running': 'PROCESSO DI COMPILAZIONE GUI ATTIVO',
        'diag_status_unknown': 'STATO SCONOSCIUTO',
        'diag_process_candidates': 'POSSIBILI PROCESSI DI SISTEMA TROVATI; ASSOCIAZIONE ALLA GUI NON NOTA',
        'diag_no_worker': 'NESSUNA COMPILAZIONE GUI MONITORATA ATTIVA',
        'diag_confidence': "Lo stato dei processi GUI è specifico dell'applicazione; i processi di sistema "
                           'rilevati sono solo indizi, non prove.',
        'diag_git_missing': "Git non è stato trovato nel PATH. Verificare l'installazione e il PATH.",
        'diag_projects_missing': 'Nessuna cartella di progetto prevista è stata trovata nei percorsi '
                                 'verificati. Controllare il percorso del progetto/SIMPLEBUILD_DIR.',
        'diag_log_dir_missing': 'La cartella dei log di compilazione non esiste ancora o si trova altrove.',
        'diag_review_errors': 'Verificare gli indizi di errore nei log di compilazione: ',
        'diag_log_unknown': 'SCONOSCIUTO',
        'diag_log_success': 'RIUSCITO (indicatore)',
        'diag_log_failed': 'NON RIUSCITO (indicatore)',
        'diag_log_started': 'AVVIATO, indicatore di completamento mancante',
        'diag_log_indicators': 'INDIZI DI ERRORE RILEVATI',
        'diag_log_read_error': 'ERRORE DI LETTURA',
        'diag_worker_state_running': 'IN ESECUZIONE',
        'diag_worker_state_finished': 'TERMINATO',
        'diag_worker_state_inactive': 'NON ATTIVO / SCONOSCIUTO',
        'diag_summary_incomplete': 'Impossibile completare la diagnostica. I dettagli sono riportati di '
                                   'seguito.',
        'diag_summary_windows': 'Strumenti Windows mancanti: {items}',
        'diag_summary_wsl': 'Strumenti WSL mancanti: {items}',
        'diag_summary_none': 'nessuno',
        'diag_summary_repos': 'Cartelle di progetto/repository trovate: {items}',
        'diag_summary_no_repos': 'nessuna delle cartelle verificate',
        'diag_summary_logs': 'Log di compilazione trovati: {count}',
        'diag_summary_workers': 'Worker GUI attivi: {items}',
        'diag_summary_no_workers': 'nessuno rilevato',
        'diag_summary_recommendations': 'Raccomandazioni: {items}',
        'diag_summary_no_recommendations': 'nessuna indicazione aggiuntiva',
        'diag_save_error_title': 'Errore diagnostico',
        'diag_save_error_detail': 'Impossibile generare il rapporto: ',
        'diag_saved': 'Salvato',
        'diag_file_exists_detail': 'Il file esiste già; scegliere un altro nome.',
        'rest_directory_unreadable': 'Cartella dei log non leggibile',
        'rest_display_limit': 'Visualizzati i {maximum} log più recenti; {omitted} log precedenti omessi.',
        'rest_comparison_details': 'PRIMO: {first}  |  Stato: {first_status}\n'
                                   'SECONDO: {second}  |  Stato: {second_status}',
        'rest_duplicate_group': 'Gruppo {number} – contenuto identico ({size} byte):'},
 'gr': {'ui_1429': 'Σύνοψη μεταγλωττίσεων',
        'ui_1430': 'Εμφάνιση σύνοψης όλων των αρχείων καταγραφής που βρέθηκαν.',
        'ui_1432': 'Έλεγχος καταγραφών',
        'ui_1433': 'Έλεγχος βασικών ανωμαλιών χωρίς τροποποίηση αρχείων.',
        'ui_1435': 'Εύρεση διπλοτύπων',
        'ui_1436': 'Εύρεση πανομοιότυπων καταγραφών μέσω SHA-256 χωρίς αλλαγή αρχείων.',
        'ui_1438': 'Σύγκριση καταγραφών',
        'ui_1439': 'Επιλέξτε ακριβώς δύο καταγραφές για εμφάνιση των διαφορών.',
        'ui_1441': 'Σφάλματα/Προειδοποιήσεις',
        'ui_1442': 'Εμφάνιση εντοπισμένων γραμμών σφαλμάτων και προειδοποιήσεων της επιλεγμένης καταγραφής.',
        'ui_1444': 'Αποθήκευση αναφοράς ανάλυσης…',
        'ui_1445': 'Αποθήκευση αναφοράς κειμένου για την επιλεγμένη καταγραφή.',
        'ui_1447': 'Εξαγωγή σύνοψης σφαλμάτων…',
        'ui_1448': 'Εξαγωγή σφαλμάτων και προειδοποιήσεων των φιλτραρισμένων καταγραφών σε μία αναφορά.',
        'ui_1450': 'Αυτόματη ανανέωση: ΑΝΕΝΕΡΓΗ',
        'ui_1451': 'Ενεργοποίηση ή απενεργοποίηση αυτόματης ανανέωσης κάθε 10 δευτερόλεπτα.',
        'ui_1465': 'Εξαγωγή CSV…',
        'ui_1466': 'Αποθήκευση φιλτραρισμένων καταγραφών σε CSV.',
        'ui_1468': 'Εξαγωγή JSON…',
        'ui_1470': 'Εξαγωγή φιλτραρισμένων καταγραφών σε JSON χωρίς αντικατάσταση υπαρχόντων αρχείων.',
        'ui_1475': 'Κλείσιμο',
        'ui_1476': 'Κλείσιμο ιστορικού καταγραφών μεταγλώττισης.',
        'ui_1499': 'F5: Ανανέωση · Ctrl+F: Αναζήτηση · Enter: Άνοιγμα καταγραφής · Ctrl+C: Αντιγραφή '
                   'διαδρομής',
        'ui_1538': 'Ιστορικό συμβάντων και σφαλμάτων',
        'ui_1543': 'Φίλτρο:',
        'ui_1545': 'Όλα',
        'ui_1546': 'Σφάλματα',
        'ui_1547': 'Προειδοποιήσεις',
        'ui_1548': 'Επιτυχίες',
        'ui_1551': 'Αναζήτηση κειμένου…',
        'ui_1596': 'Εξαγωγή φιλτραρισμένων αποτελεσμάτων…',
        'ui_1597': 'Κλείσιμο',
        'ui_1600': 'Εξαγωγή συμβάντων',
        'ui_1632': 'Διαγνωστικός έλεγχος συστήματος και καταγραφές μεταγλώττισης',
        'ui_1636': 'Έλεγχος μόνο για ανάγνωση. Δεν ξεκινά ή διακόπτεται μεταγλώττιση και δεν διαγράφονται '
                   'καταγραφές.',
        'ui_1642': 'Προετοιμασία διαγνωστικού ελέγχου …',
        'ui_1918': 'Αποθήκευση διαγνωστικής αναφοράς',
        'ui_1932': 'Ανανέωση τώρα',
        'ui_1933': 'Επανέλεγχος συστήματος, εργαλείων και καταγραφών χωρίς τροποποιήσεις.',
        'ui_1935': 'Αποθήκευση αναφοράς…',
        'ui_1936': 'Εξαγωγή τρέχοντος διαγνωστικού ελέγχου σε αρχείο JSON.',
        'ui_1938': 'Αυτόματη ανανέωση: ΑΝΕΝΕΡΓΗ',
        'ui_1941': 'Ανανέωση διαγνωστικών και κατάστασης καταγραφών κάθε 5 δευτερόλεπτα. Δεν ξεκινά ή '
                   'διακόπτει μεταγλωττίσεις.',
        'ui_1952': 'Αυτόματη ανανέωση: ΕΝΕΡΓΗ',
        'ui_1956': 'Αυτόματη ανανέωση: ΑΝΕΝΕΡΓΗ',
        'ui_1959': 'Κλείσιμο',
        'ui_1960': 'Κλείσιμο ιστορικού καταγραφών μεταγλώττισης.',
        'ui_1962': 'Ιστορικό συμβάντων…',
        'ui_1963': 'Φιλτράρισμα και εξαγωγή αποθηκευμένων σφαλμάτων, προειδοποιήσεων και επιτυχιών.',
        'live_on': 'Αυτόματη ανανέωση: ΕΝΕΡΓΗ',
        'live_off': 'Αυτόματη ανανέωση: ΑΝΕΝΕΡΓΗ',
        'dialog_421': 'Αποθήκευση καταγραφής...',
        'dialog_590': 'Αντιγραφή κειμένου',
        'dialog_592': 'Κλείσιμο',
        'dialog_610': 'ΑΝΑΛΥΣΗ ΚΑΤΑΓΡΑΦΩΝ ΜΕΤΑΓΛΩΤΤΙΣΗΣ',
        'dialog_616': 'ΑΝΑΛΥΣΗ ΚΑΤΑΓΡΑΦΩΝ ΜΕΤΑΓΛΩΤΤΙΣΗΣ',
        'dialog_627': 'ΑΝΑΛΥΣΗ ΚΑΤΑΓΡΑΦΩΝ ΜΕΤΑΓΛΩΤΤΙΣΗΣ',
        'dialog_971': 'Σφάλμα στο ιστορικό καταγραφών',
        'dialog_972': 'Δεν ήταν δυνατό το άνοιγμα του ιστορικού καταγραφών μεταγλώττισης. Το κύριο παράθυρο '
                      'παραμένει ανοικτό.\n'
                      '\n',
        'dialog_995': 'ΙΣΤΟΡΙΚΟ ΚΑΤΑΓΡΑΦΩΝ ΜΕΤΑΓΛΩΤΤΙΣΗΣ',
        'dialog_1006': 'Αναζήτηση:',
        'dialog_1008': 'Όνομα αρχείου ή κατάσταση…',
        'dialog_1015': 'Φιλτράρισμα κατά σφάλματα και προειδοποιήσεις',
        'dialog_1131': 'Σφάλμα στο ιστορικό καταγραφών',
        'dialog_1132': 'Δεν ήταν δυνατή η ολοκλήρωση της ενέργειας στο ιστορικό καταγραφών. Το παράθυρο '
                       'παραμένει ανοικτό.\n'
                       '\n',
        'dialog_1198': '\n'
                       'Η ανάλυση περιεχομένου παραλείφθηκε λόγω του συνολικού ορίου 32 MiB· άγνωστη '
                       'κατάσταση και πλήθος ευρημάτων.',
        'dialog_1202': '\n'
                       'Περιορισμένη ανάλυση περιεχομένου· οι αριθμοί σφαλμάτων και προειδοποιήσεων '
                       'ενδέχεται να είναι ελλιπείς.',
        'dialog_1229': 'Προβολή καταγραφής: ',
        'dialog_1244': '\n\n[Περικομμένη προεπισκόπηση: εμφανίζονται μόνο τα πρώτα 8 MiB.]',
        'dialog_1249': 'Αδυναμία ανάγνωσης καταγραφής: ',
        'dialog_1251': 'Κλείσιμο',
        'dialog_1261': 'Ειδοποίηση',
        'dialog_1262': 'Επιλέξτε ακριβώς δύο καταγραφές (Ctrl+κλικ για πολλαπλή επιλογή).',
        'dialog_1268': 'Σύγκριση καταγραφών μεταγλώττισης: ',
        'dialog_1297': 'Περικοπή αρχείου: έως 2 MiB ανά καταγραφή.',
        'dialog_1301': 'Τα περιεχόμενα είναι πανομοιότυπα.',
        'dialog_1303': 'Αποτυχία σύγκρισης: ',
        'dialog_1304': 'Κλείσιμο',
        'dialog_1311': 'Ειδοποίηση',
        'dialog_1312': 'Δεν υπάρχουν διαθέσιμες καταγραφές για εξαγωγή.',
        'dialog_1314': 'Αποθήκευση ιστορικού καταγραφών ως CSV',
        'dialog_1324': 'Επιτυχής εξαγωγή',
        'dialog_1326': 'Το αρχείο υπάρχει',
        'dialog_1327': 'Το αρχείο υπάρχει ήδη· επιλέξτε άλλο όνομα.',
        'dialog_1329': 'Σφάλμα εξαγωγής',
        'dialog_1336': 'Ειδοποίηση',
        'dialog_1337': 'Δεν υπάρχουν διαθέσιμες καταγραφές για εξαγωγή.',
        'dialog_1343': 'Αποθήκευση ιστορικού καταγραφών ως JSON',
        'dialog_1345': 'Αρχείο JSON (*.json)',
        'dialog_1379': 'Επιτυχής εξαγωγή',
        'dialog_1380': 'Η εξαγωγή JSON αποθηκεύτηκε στο:\n',
        'dialog_1384': 'Το αρχείο υπάρχει',
        'dialog_1385': 'Το αρχείο υπάρχει ήδη. Επιλέξτε άλλο όνομα.',
        'dialog_1390': 'Σφάλμα εξαγωγής',
        'dialog_1391': 'Αποτυχία εξαγωγής JSON:\n',
        'dialog_1419': 'Πανομοιότυπες καταγραφές μεταγλώττισης',
        'dialog_1432': 'Δεν βρέθηκαν πανομοιότυπες καταγραφές σε επίπεδο byte.',
        'dialog_1434': 'Μη αναγνώσιμο:',
        'dialog_1437': 'Κλείσιμο',
        'dialog_1445': 'Σύνοψη μεταγλωττίσεων',
        'status_filter_all': 'Όλες οι καταστάσεις',
        'status_filter_success': 'Επιτυχής',
        'status_filter_failed': 'Αποτυχημένη',
        'status_filter_unknown': 'Άγνωστη',
        'status_filter_started': 'Εκκινήθηκε',
        'status_filter_read_error': 'Σφάλμα ανάγνωσης',
        'issue_filter_all': 'Όλες οι καταγραφές',
        'issue_filter_errors': 'Με σφάλματα',
        'issue_filter_errors_warnings': 'Με σφάλματα ή προειδοποιήσεις',
        'column_file': 'Έργο/Αρχείο',
        'column_status': 'Κατάσταση',
        'column_modified': 'Τροποποίηση',
        'column_size': 'Μέγεθος',
        'column_errors': 'Σφάλματα',
        'column_warnings': 'Προειδοποιήσεις',
        'display_scan_limit': 'Άγνωστη (όριο σάρωσης)',
        'display_started': 'Εκκινήθηκε – λείπει η ολοκλήρωση',
        'display_failed': 'Αποτυχημένη ({code})',
        'display_summary': 'Εμφανίζονται {visible} από {total} καταγραφές · {failed} αποτυχίες · {unknown} '
                           'άγνωστες',
        'analysis_directory_error': 'Αδυναμία ανάγνωσης φακέλου καταγραφών μεταγλώττισης: {detail}',
        'analysis_no_logs': 'Δεν βρέθηκαν καταγραφές μεταγλώττισης. Αναμενόμενος φάκελος: {directory}',
        'analysis_read_error': 'Αδυναμία ανάγνωσης καταγραφής: {detail}',
        'analysis_success': 'ΕΠΙΤΥΧΗΣ',
        'analysis_failed': 'ΑΠΟΤΥΧΗΜΕΝΗ',
        'analysis_started': 'ΕΚΚΙΝΗΘΗΚΕ – λείπει ο δείκτης ολοκλήρωσης',
        'analysis_exit_success': 'ΕΠΙΤΥΧΗΣ (κωδικός εξόδου 0)',
        'analysis_exit_failed': 'ΑΠΟΤΥΧΗΜΕΝΗ (κωδικός εξόδου {code})',
        'analysis_indicators': 'ΒΡΕΘΗΚΑΝ ΕΝΔΕΙΞΕΙΣ ΣΦΑΛΜΑΤΩΝ – μη επιβεβαιωμένο αποτέλεσμα',
        'analysis_unknown': 'ΑΓΝΩΣΤΗ – χωρίς σαφή δείκτη ολοκλήρωσης',
        'analysis_heading': 'ΑΝΑΛΥΣΗ ΚΑΤΑΓΡΑΦΩΝ ΜΕΤΑΓΛΩΤΤΙΣΗΣ: {filename}',
        'analysis_project': 'Έργο: {project}',
        'analysis_status': 'Κατάσταση: {status}',
        'analysis_timestamp': 'Χρόνος ανάλυσης: {timestamp}',
        'analysis_modified': 'Τροποποίηση καταγραφής: {timestamp}',
        'analysis_start': 'Χρόνος εκκίνησης: {timestamp}',
        'analysis_completion': 'Γραμμή ολοκλήρωσης: {detail}',
        'analysis_counts': 'Ενδείξεις σφαλμάτων: {errors} | Προειδοποιήσεις: {warnings}',
        'analysis_errors': '--- Σφάλματα ---',
        'analysis_warnings': '--- Προειδοποιήσεις (έως 15) ---',
        'analysis_no_indicators': 'Δεν βρέθηκαν συνήθη μοτίβα σφαλμάτων ή προειδοποιήσεων· αυτό δεν εγγυάται '
                                  'την επιτυχία.',
        'analysis_full_log': 'Πλήρης καταγραφή: {path}',
        'analysis_recent': '--- Άλλες πρόσφατες καταγραφές ---',
        'analysis_recent_success': 'Επιτυχία',
        'analysis_recent_failed': 'Αποτυχία',
        'analysis_recent_incomplete': 'Λείπει η ολοκλήρωση',
        'analysis_recent_unknown': 'Άγνωστη',
        'analysis_recent_unreadable': 'μη αναγνώσιμη',
        'analysis_title': 'ΑΝΑΛΥΣΗ ΚΑΤΑΓΡΑΦΩΝ ΜΕΤΑΓΛΩΤΤΙΣΗΣ – {filename}',
        'analysis_line': 'Γραμμή {number}: {line}',
        'report_2159': 'ΣΥΝΟΨΗ ΜΕΤΑΓΛΩΤΤΙΣΕΩΝ',
        'report_2161': 'Σύνολο καταγραφών: {total}',
        'report_2162': 'Επιτυχείς: {successful}',
        'report_2163': 'Αποτυχημένες: {failed}',
        'report_2164': 'Εκκινήθηκαν / χωρίς δείκτη ολοκλήρωσης: {started}',
        'report_2165': 'Άγνωστη κατάσταση: {unknown}',
        'report_2166': 'Σφάλματα ανάγνωσης: {unreadable}',
        'report_2167': 'Ενδείξεις σφαλμάτων: {errors}',
        'report_2168': 'Ενδείξεις προειδοποιήσεων: {warnings}',
        'report_2171': 'Πιο πρόσφατες καταγραφές:',
        'report_2176': 'Δεν βρέθηκαν καταγραφές.',
        'report_2177': 'Σημείωση: οι αριθμοί σφαλμάτων και προειδοποιήσεων βασίζονται σε μοτίβα κειμένου· '
                       'δεν αποτελούν πλήρη διάγνωση του μεταγλωττιστή.',
        'report_2179': 'Κλείσιμο',
        'report_2187': 'Έλεγχος ακεραιότητας καταγραφών',
        'report_2204': 'Κενό αρχείο',
        'report_2206': 'Μεγάλο αρχείο ({size} byte· μερικός έλεγχος περιεχομένου)',
        'report_2214': 'Τελευταία γραμμή χωρίς αλλαγή γραμμής',
        'report_2217': 'Πιθανές μη έγκυρες ακολουθίες UTF-8 (ενδέχεται να χρησιμοποιείται άλλη κωδικοποίηση)',
        'report_2220': 'Δείκτης εκκίνησης χωρίς δείκτη ολοκλήρωσης στο ελεγμένο περιεχόμενο',
        'report_2223': 'Έλεγχος περιορισμένος σε 8 MiB',
        'report_2226': 'Μη αναγνώσιμο: ',
        'report_2230': 'Σημείωση: ελέγχθηκαν μόνο οι πρώτες {max_files} καταγραφές.',
        'report_2232': 'Ελεγμένες καταγραφές: {checked}\nΑρχεία με ευρήματα: {finding_count}\n\n',
        'report_2237': 'Δεν βρέθηκαν προβλήματα στους βασικούς ελέγχους. Αυτό δεν πιστοποιεί την ορθότητα '
                       'της καταγραφής.',
        'report_2239': 'Κλείσιμο',
        'report_success_rate': 'Ποσοστό επιτυχίας ολοκληρωμένων μεταγλωττίσεων: {success_rate:.1f}%',
        'report_success_rate_unavailable': 'Ποσοστό επιτυχίας: μη διαθέσιμο (καμία ολοκληρωμένη '
                                           'μεταγλώττιση)',
        'findings_refresh': 'Ανανέωση',
        'findings_refresh_tip': 'Επαναφόρτωση της λίστας καταγραφών (F5).',
        'findings_open_selected': 'Άνοιγμα επιλεγμένης καταγραφής',
        'findings_open_selected_tip': 'Άνοιγμα προεπισκόπησης της επιλεγμένης καταγραφής (Enter).',
        'findings_select_first': 'Επιλέξτε πρώτα μια καταγραφή.',
        'findings_findings_title': 'Λεπτομέρειες σφαλμάτων και προειδοποιήσεων: ',
        'findings_findings_omitted': '… παραλείφθηκαν επιπλέον ευρήματα …',
        'findings_findings_empty': 'Δεν βρέθηκαν αντίστοιχες γραμμές σφαλμάτων ή προειδοποιήσεων.',
        'export_analysis_save': 'Αποθήκευση αναφοράς ανάλυσης',
        'export_text_file': 'Αρχείο κειμένου (*.txt)',
        'export_analysis_heading': 'ΑΝΑΦΟΡΑ ΑΝΑΛΥΣΗΣ ΚΑΤΑΓΡΑΦΩΝ ΜΕΤΑΓΛΩΤΤΙΣΗΣ',
        'export_file': 'Αρχείο: ',
        'export_path': 'Διαδρομή: ',
        'export_status': 'Κατάσταση: ',
        'export_modified': 'Τροποποίηση: ',
        'export_size': 'Μέγεθος: ',
        'export_error_matches': 'Ενδείξεις σφαλμάτων: ',
        'export_warning_matches': 'Ενδείξεις προειδοποιήσεων: ',
        'export_created': 'Δημιουργήθηκε: ',
        'export_generated': 'Δημιουργήθηκε: ',
        'export_findings': 'Γραμμές σφαλμάτων και προειδοποιήσεων (έως 500):',
        'export_no_matches': 'Δεν βρέθηκαν αντίστοιχες γραμμές.',
        'export_saved': 'Η αναφορά αποθηκεύτηκε',
        'export_analysis_saved': 'Η αναφορά ανάλυσης αποθηκεύτηκε στο:\n',
        'export_analysis_failed': 'Αδυναμία αποθήκευσης της αναφοράς ανάλυσης:\n',
        'export_no_logs': 'Δεν υπάρχουν καταγραφές',
        'export_empty_selection': 'Η τρέχουσα επιλογή δεν περιέχει καταγραφές.',
        'export_digest_save': 'Αποθήκευση σύνοψης σφαλμάτων',
        'export_digest_heading': 'ΣΥΝΟΨΗ ΣΦΑΛΜΑΤΩΝ ΚΑΤΑΓΡΑΦΩΝ ΜΕΤΑΓΛΩΤΤΙΣΗΣ',
        'export_filtered_logs': 'Καταγραφές στην τρέχουσα φιλτραρισμένη επιλογή: ',
        'export_digest_note': 'Σημείωση: ανίχνευση βάσει μοτίβων· τα ευρήματα δεν αποτελούν πλήρη διάγνωση '
                              'του μεταγλωττιστή.',
        'export_errors': 'Σφάλματα: ',
        'export_warnings': 'Προειδοποιήσεις: ',
        'export_unreadable': '  Αδυναμία ανάγνωσης καταγραφής: ',
        'export_no_findings': '  Δεν βρέθηκαν αντίστοιχες γραμμές σφαλμάτων ή προειδοποιήσεων.',
        'export_export_complete': 'Η εξαγωγή ολοκληρώθηκε',
        'export_digest_saved': 'Η σύνοψη σφαλμάτων αποθηκεύτηκε:\n',
        'export_digest_failed': 'Αδυναμία αποθήκευσης της σύνοψης σφαλμάτων:\n',
        'event_saved_log': '✅ Η καταγραφή αποθηκεύτηκε: {path}',
        'event_analysis_stopped': 'Η ανάλυση καταγραφής μεταγλώττισης διακόπηκε· το γραφικό περιβάλλον '
                                  'παραμένει ανοικτό. Λεπτομέρειες: {detail}',
        'event_error_title': 'Σφάλμα',
        'event_history_stopped': 'Η ιστορία καταγραφών μεταγλώττισης τερματίστηκε με ασφάλεια· το κύριο '
                                 'γραφικό περιβάλλον παραμένει ανοικτό.\n',
        'event_count': 'Εμφανίζονται {visible} καταχωρίσεις · {total} συνολικά',
        'event_filename': 'symvanta.txt',
        'event_file_exists': 'Το αρχείο υπάρχει ήδη.',
        'diag_s3_install': 'Εγκατάσταση S3',
        'diag_s3_build': 'Μεταγλώττιση S3',
        'diag_ncam_install': 'Εγκατάσταση NCam',
        'diag_ncam_update': 'Ενημέρωση NCam',
        'diag_worker_running': 'ΕΝΕΡΓΗ ΔΙΕΡΓΑΣΙΑ ΜΕΤΑΓΛΩΤΤΙΣΗΣ GUI',
        'diag_status_unknown': 'ΑΓΝΩΣΤΗ ΚΑΤΑΣΤΑΣΗ',
        'diag_process_candidates': 'ΒΡΕΘΗΚΑΝ ΠΙΘΑΝΕΣ ΔΙΕΡΓΑΣΙΕΣ ΣΥΣΤΗΜΑΤΟΣ· ΑΓΝΩΣΤΗ ΣΥΣΧΕΤΙΣΗ ΜΕ ΤΟ GUI',
        'diag_no_worker': 'ΚΑΜΙΑ ΠΑΡΑΚΟΛΟΥΘΟΥΜΕΝΗ ΜΕΤΑΓΛΩΤΤΙΣΗ GUI ΣΕ ΕΞΕΛΙΞΗ',
        'diag_confidence': 'Η κατάσταση των διεργασιών GUI αφορά την εφαρμογή· οι διεργασίες συστήματος που '
                           'εντοπίστηκαν αποτελούν μόνο ενδείξεις, όχι αποδείξεις.',
        'diag_git_missing': 'Το Git δεν βρέθηκε στο PATH. Ελέγξτε την εγκατάσταση και το PATH.',
        'diag_projects_missing': 'Δεν βρέθηκε κανένας αναμενόμενος φάκελος έργου στις θέσεις που ελέγχθηκαν. '
                                 'Ελέγξτε τη διαδρομή έργου/SIMPLEBUILD_DIR.',
        'diag_log_dir_missing': 'Ο φάκελος καταγραφών μεταγλώττισης δεν υπάρχει ακόμη ή βρίσκεται αλλού.',
        'diag_review_errors': 'Ελέγξτε τις ενδείξεις σφαλμάτων στις καταγραφές μεταγλώττισης: ',
        'diag_log_unknown': 'ΑΓΝΩΣΤΟ',
        'diag_log_success': 'ΕΠΙΤΥΧΙΑ (δείκτης)',
        'diag_log_failed': 'ΑΠΟΤΥΧΙΑ (δείκτης)',
        'diag_log_started': 'ΕΚΚΙΝΗΣΗ, λείπει ο δείκτης ολοκλήρωσης',
        'diag_log_indicators': 'ΒΡΕΘΗΚΑΝ ΕΝΔΕΙΞΕΙΣ ΣΦΑΛΜΑΤΩΝ',
        'diag_log_read_error': 'ΣΦΑΛΜΑ ΑΝΑΓΝΩΣΗΣ',
        'diag_worker_state_running': 'ΣΕ ΕΚΤΕΛΕΣΗ',
        'diag_worker_state_finished': 'ΟΛΟΚΛΗΡΩΘΗΚΕ',
        'diag_worker_state_inactive': 'ΑΝΕΝΕΡΓΟ / ΑΓΝΩΣΤΟ',
        'diag_summary_incomplete': 'Δεν ήταν δυνατή η ολοκλήρωση της διάγνωσης. Οι λεπτομέρειες εμφανίζονται '
                                   'παρακάτω.',
        'diag_summary_windows': 'Εργαλεία Windows που λείπουν: {items}',
        'diag_summary_wsl': 'Εργαλεία WSL που λείπουν: {items}',
        'diag_summary_none': 'κανένα',
        'diag_summary_repos': 'Βρέθηκαν φάκελοι έργων/αποθετηρίων: {items}',
        'diag_summary_no_repos': 'κανένας από τους ελεγμένους φακέλους',
        'diag_summary_logs': 'Βρέθηκαν καταγραφές μεταγλώττισης: {count}',
        'diag_summary_workers': 'Ενεργές εργασίες GUI: {items}',
        'diag_summary_no_workers': 'δεν εντοπίστηκαν',
        'diag_summary_recommendations': 'Συστάσεις: {items}',
        'diag_summary_no_recommendations': 'καμία πρόσθετη υπόδειξη',
        'diag_save_error_title': 'Σφάλμα διάγνωσης',
        'diag_save_error_detail': 'Δεν ήταν δυνατή η δημιουργία της αναφοράς: ',
        'diag_saved': 'Αποθηκεύτηκε',
        'diag_file_exists_detail': 'Το αρχείο υπάρχει ήδη· επιλέξτε άλλο όνομα.',
        'rest_directory_unreadable': 'Ο φάκελος καταγραφών δεν είναι αναγνώσιμος',
        'rest_display_limit': 'Εμφανίζονται οι {maximum} πιο πρόσφατες καταγραφές· παραλείφθηκαν {omitted} '
                              'παλαιότερες.',
        'rest_comparison_details': 'ΠΡΩΤΟ: {first}  |  Κατάσταση: {first_status}\n'
                                   'ΔΕΥΤΕΡΟ: {second}  |  Κατάσταση: {second_status}',
        'rest_duplicate_group': 'Ομάδα {number} – πανομοιότυπο περιεχόμενο ({size} byte):'},
 'pl': {'ui_1429': 'Podsumowanie kompilacji',
        'ui_1430': 'Pokaż podsumowanie wszystkich znalezionych logów.',
        'ui_1432': 'Sprawdź logi',
        'ui_1433': 'Sprawdza podstawowe nieprawidłowości bez modyfikowania plików.',
        'ui_1435': 'Znajdź duplikaty',
        'ui_1436': 'Znajduje identyczne bajtowo logi za pomocą SHA-256; pliki pozostają bez zmian.',
        'ui_1438': 'Porównaj logi',
        'ui_1439': 'Wybierz dokładnie dwa logi, aby wyświetlić różnice.',
        'ui_1441': 'Błędy/Ostrzeżenia',
        'ui_1442': 'Pokaż wykryte wiersze błędów i ostrzeżeń w wybranym logu.',
        'ui_1444': 'Zapisz raport analizy…',
        'ui_1445': 'Zapisz raport tekstowy dla wybranego logu.',
        'ui_1447': 'Eksportuj zestawienie błędów…',
        'ui_1448': 'Eksportuj błędy i ostrzeżenia z filtrowanych logów w jednym raporcie.',
        'ui_1450': 'Automatyczne odświeżanie: WYŁ.',
        'ui_1451': 'Włącz lub wyłącz automatyczne odświeżanie co 10 sekund.',
        'ui_1465': 'Eksportuj CSV…',
        'ui_1466': 'Zapisz aktualnie filtrowane logi jako CSV.',
        'ui_1468': 'Eksportuj JSON…',
        'ui_1470': 'Eksportuj filtrowane logi jako JSON bez nadpisywania istniejących plików.',
        'ui_1475': 'Zamknij',
        'ui_1476': 'Zamknij historię logów kompilacji.',
        'ui_1499': 'F5: Odśwież · Ctrl+F: Szukaj · Enter: Otwórz log · Ctrl+C: Kopiuj ścieżkę',
        'ui_1538': 'Historia zdarzeń i błędów',
        'ui_1543': 'Filtr:',
        'ui_1545': 'Wszystkie',
        'ui_1546': 'Błędy',
        'ui_1547': 'Ostrzeżenia',
        'ui_1548': 'Sukcesy',
        'ui_1551': 'Szukaj tekstu…',
        'ui_1596': 'Eksportuj filtrowane wyniki…',
        'ui_1597': 'Zamknij',
        'ui_1600': 'Eksportuj zdarzenia',
        'ui_1632': 'Diagnostyka systemu i logi kompilacji',
        'ui_1636': 'Kontrola tylko do odczytu. Kompilacje nie są uruchamiane ani przerywane, a logi nie są '
                   'usuwane.',
        'ui_1642': 'Przygotowywanie diagnostyki …',
        'ui_1918': 'Zapisz raport diagnostyczny',
        'ui_1932': 'Odśwież teraz',
        'ui_1933': 'Sprawdź ponownie system, narzędzia i logi bez ich modyfikowania.',
        'ui_1935': 'Zapisz raport…',
        'ui_1936': 'Eksportuj bieżącą diagnostykę jako plik JSON.',
        'ui_1938': 'Automatyczne odświeżanie: WYŁ.',
        'ui_1941': 'Odświeża diagnostykę i stan logów co 5 sekund. Nie uruchamia ani nie zatrzymuje '
                   'kompilacji.',
        'ui_1952': 'Automatyczne odświeżanie: WŁ.',
        'ui_1956': 'Automatyczne odświeżanie: WYŁ.',
        'ui_1959': 'Zamknij',
        'ui_1960': 'Zamknij historię logów kompilacji.',
        'ui_1962': 'Historia zdarzeń…',
        'ui_1963': 'Filtruj i eksportuj zapisane błędy, ostrzeżenia i sukcesy.',
        'live_on': 'Automatyczne odświeżanie: WŁ.',
        'live_off': 'Automatyczne odświeżanie: WYŁ.',
        'dialog_421': 'Zapisywanie logu...',
        'dialog_590': 'Kopiuj tekst',
        'dialog_592': 'Zamknij',
        'dialog_610': 'ANALIZA LOGÓW KOMPILACJI',
        'dialog_616': 'ANALIZA LOGÓW KOMPILACJI',
        'dialog_627': 'ANALIZA LOGÓW KOMPILACJI',
        'dialog_971': 'Błąd historii logów kompilacji',
        'dialog_972': 'Nie można otworzyć historii logów kompilacji. Główne okno pozostaje otwarte.\n\n',
        'dialog_995': 'HISTORIA LOGÓW KOMPILACJI',
        'dialog_1006': 'Szukaj:',
        'dialog_1008': 'Nazwa pliku lub stan…',
        'dialog_1015': 'Filtruj według błędów i ostrzeżeń',
        'dialog_1131': 'Błąd historii logów kompilacji',
        'dialog_1132': 'Nie można wykonać tej operacji w historii logów. Okno pozostaje otwarte.\n\n',
        'dialog_1198': '\n'
                       'Pominięto analizę treści z powodu łącznego limitu 32 MiB; stan i liczba wyników są '
                       'nieznane.',
        'dialog_1202': '\nOgraniczona analiza treści; liczby błędów i ostrzeżeń mogą być niepełne.',
        'dialog_1229': 'Wyświetl log: ',
        'dialog_1244': '\n\n[Skrócony podgląd: wyświetlono tylko pierwsze 8 MiB.]',
        'dialog_1249': 'Nie można odczytać logu: ',
        'dialog_1251': 'Zamknij',
        'dialog_1261': 'Informacja',
        'dialog_1262': 'Wybierz dokładnie dwa logi (Ctrl+klik umożliwia wybór wielu pozycji).',
        'dialog_1268': 'Porównaj logi kompilacji: ',
        'dialog_1297': 'Plik skrócony: maksymalnie 2 MiB na log.',
        'dialog_1301': 'Zawartość jest identyczna.',
        'dialog_1303': 'Porównanie nie powiodło się: ',
        'dialog_1304': 'Zamknij',
        'dialog_1311': 'Informacja',
        'dialog_1312': 'Brak logów do wyeksportowania.',
        'dialog_1314': 'Zapisz historię logów jako CSV',
        'dialog_1324': 'Eksport zakończony pomyślnie',
        'dialog_1326': 'Plik istnieje',
        'dialog_1327': 'Plik już istnieje; wybierz inną nazwę.',
        'dialog_1329': 'Błąd eksportu',
        'dialog_1336': 'Informacja',
        'dialog_1337': 'Brak logów do wyeksportowania.',
        'dialog_1343': 'Zapisz historię logów jako JSON',
        'dialog_1345': 'Plik JSON (*.json)',
        'dialog_1379': 'Eksport zakończony pomyślnie',
        'dialog_1380': 'Eksport JSON zapisano w:\n',
        'dialog_1384': 'Plik istnieje',
        'dialog_1385': 'Plik już istnieje. Wybierz inną nazwę.',
        'dialog_1390': 'Błąd eksportu',
        'dialog_1391': 'Eksport JSON nie powiódł się:\n',
        'dialog_1419': 'Identyczne logi kompilacji',
        'dialog_1432': 'Nie znaleziono identycznych bajtowo logów.',
        'dialog_1434': 'Nieczytelne:',
        'dialog_1437': 'Zamknij',
        'dialog_1445': 'Podsumowanie kompilacji',
        'status_filter_all': 'Wszystkie stany',
        'status_filter_success': 'Zakończono pomyślnie',
        'status_filter_failed': 'Niepowodzenie',
        'status_filter_unknown': 'Nieznany',
        'status_filter_started': 'Rozpoczęto',
        'status_filter_read_error': 'Błąd odczytu',
        'issue_filter_all': 'Wszystkie logi',
        'issue_filter_errors': 'Z błędami',
        'issue_filter_errors_warnings': 'Z błędami lub ostrzeżeniami',
        'column_file': 'Projekt/Plik',
        'column_status': 'Stan',
        'column_modified': 'Zmodyfikowano',
        'column_size': 'Rozmiar',
        'column_errors': 'Błędy',
        'column_warnings': 'Ostrzeżenia',
        'display_scan_limit': 'Nieznany (limit skanowania)',
        'display_started': 'Rozpoczęto – brak zakończenia',
        'display_failed': 'Niepowodzenie ({code})',
        'display_summary': 'Wyświetlono {visible} z {total} logów · niepowodzenia: {failed} · nieznane: '
                           '{unknown}',
        'analysis_directory_error': 'Nie można odczytać folderu logów kompilacji: {detail}',
        'analysis_no_logs': 'Nie znaleziono logów kompilacji. Oczekiwany folder: {directory}',
        'analysis_read_error': 'Nie można odczytać logu: {detail}',
        'analysis_success': 'ZAKOŃCZONO POMYŚLNIE',
        'analysis_failed': 'NIEPOWODZENIE',
        'analysis_started': 'ROZPOCZĘTO – brak znacznika zakończenia',
        'analysis_exit_success': 'ZAKOŃCZONO POMYŚLNIE (kod wyjścia 0)',
        'analysis_exit_failed': 'NIEPOWODZENIE (kod wyjścia {code})',
        'analysis_indicators': 'WYKRYTO OZNAKI BŁĘDÓW – wynik niepotwierdzony',
        'analysis_unknown': 'NIEZNANY – brak jednoznacznego znacznika zakończenia',
        'analysis_heading': 'ANALIZA LOGÓW KOMPILACJI: {filename}',
        'analysis_project': 'Projekt: {project}',
        'analysis_status': 'Stan: {status}',
        'analysis_timestamp': 'Czas analizy: {timestamp}',
        'analysis_modified': 'Modyfikacja logu: {timestamp}',
        'analysis_start': 'Czas rozpoczęcia: {timestamp}',
        'analysis_completion': 'Wiersz zakończenia: {detail}',
        'analysis_counts': 'Wykryte błędy: {errors} | Ostrzeżenia: {warnings}',
        'analysis_errors': '--- Błędy ---',
        'analysis_warnings': '--- Ostrzeżenia (maks. 15) ---',
        'analysis_no_indicators': 'Nie wykryto typowych wzorców błędów ani ostrzeżeń; nie gwarantuje to '
                                  'powodzenia.',
        'analysis_full_log': 'Pełny log: {path}',
        'analysis_recent': '--- Inne najnowsze logi ---',
        'analysis_recent_success': 'Powodzenie',
        'analysis_recent_failed': 'Niepowodzenie',
        'analysis_recent_incomplete': 'Brak zakończenia',
        'analysis_recent_unknown': 'Nieznany',
        'analysis_recent_unreadable': 'nieczytelny',
        'analysis_title': 'ANALIZA LOGÓW KOMPILACJI – {filename}',
        'analysis_line': 'Wiersz {number}: {line}',
        'report_2159': 'PODSUMOWANIE KOMPILACJI',
        'report_2161': 'Łącznie logów: {total}',
        'report_2162': 'Udane: {successful}',
        'report_2163': 'Nieudane: {failed}',
        'report_2164': 'Rozpoczęte / bez znacznika zakończenia: {started}',
        'report_2165': 'Nieznany stan: {unknown}',
        'report_2166': 'Błędy odczytu: {unreadable}',
        'report_2167': 'Wykryte błędy: {errors}',
        'report_2168': 'Wykryte ostrzeżenia: {warnings}',
        'report_2171': 'Najnowsze logi:',
        'report_2176': 'Nie znaleziono logów.',
        'report_2177': 'Uwaga: liczby błędów i ostrzeżeń opierają się na wzorcach tekstowych; nie stanowią '
                       'pełnej diagnostyki kompilatora.',
        'report_2179': 'Zamknij',
        'report_2187': 'Kontrola integralności logów',
        'report_2204': 'Pusty plik',
        'report_2206': 'Duży plik ({size} bajtów; sprawdzono tylko część zawartości)',
        'report_2214': 'Ostatni wiersz bez znaku końca wiersza',
        'report_2217': 'Możliwe nieprawidłowe sekwencje UTF-8 (plik może używać innego kodowania)',
        'report_2220': 'Znacznik rozpoczęcia bez znacznika zakończenia w sprawdzonej zawartości',
        'report_2223': 'Kontrola ograniczona do 8 MiB',
        'report_2226': 'Nieczytelny: ',
        'report_2230': 'Uwaga: sprawdzono tylko pierwsze {max_files} logów.',
        'report_2232': 'Sprawdzone logi: {checked}\nPliki z nieprawidłowościami: {finding_count}\n\n',
        'report_2237': 'Podstawowe kontrole nie wykryły nieprawidłowości. Nie potwierdza to poprawności '
                       'logu.',
        'report_2239': 'Zamknij',
        'report_success_rate': 'Wskaźnik powodzenia zakończonych kompilacji: {success_rate:.1f}%',
        'report_success_rate_unavailable': 'Wskaźnik powodzenia: niedostępny (brak zakończonych kompilacji)',
        'findings_refresh': 'Odśwież',
        'findings_refresh_tip': 'Wczytaj ponownie listę logów (F5).',
        'findings_open_selected': 'Otwórz wybrany log',
        'findings_open_selected_tip': 'Otwórz podgląd wybranego logu (Enter).',
        'findings_select_first': 'Najpierw wybierz log.',
        'findings_findings_title': 'Szczegóły błędów i ostrzeżeń: ',
        'findings_findings_omitted': '… pominięto dalsze dopasowania …',
        'findings_findings_empty': 'Nie znaleziono pasujących wierszy błędów ani ostrzeżeń.',
        'export_analysis_save': 'Zapisz raport analizy',
        'export_text_file': 'Plik tekstowy (*.txt)',
        'export_analysis_heading': 'RAPORT ANALIZY LOGU KOMPILACJI',
        'export_file': 'Plik: ',
        'export_path': 'Ścieżka: ',
        'export_status': 'Status: ',
        'export_modified': 'Zmodyfikowano: ',
        'export_size': 'Rozmiar: ',
        'export_error_matches': 'Wykryte błędy: ',
        'export_warning_matches': 'Wykryte ostrzeżenia: ',
        'export_created': 'Utworzono: ',
        'export_generated': 'Wygenerowano: ',
        'export_findings': 'Wiersze błędów i ostrzeżeń (maks. 500):',
        'export_no_matches': 'Nie znaleziono pasujących wierszy.',
        'export_saved': 'Raport zapisany',
        'export_analysis_saved': 'Raport analizy zapisano w:\n',
        'export_analysis_failed': 'Nie można zapisać raportu analizy:\n',
        'export_no_logs': 'Brak logów',
        'export_empty_selection': 'Bieżący wybór nie zawiera logów.',
        'export_digest_save': 'Zapisz zestawienie błędów',
        'export_digest_heading': 'ZESTAWIENIE BŁĘDÓW LOGÓW KOMPILACJI',
        'export_filtered_logs': 'Logi w bieżącym wyborze filtrowania: ',
        'export_digest_note': 'Uwaga: wykrywanie na podstawie wzorców; wyniki nie stanowią pełnej '
                              'diagnostyki kompilatora.',
        'export_errors': 'Błędy: ',
        'export_warnings': 'Ostrzeżenia: ',
        'export_unreadable': '  Nie można odczytać logu: ',
        'export_no_findings': '  Nie znaleziono pasujących wierszy błędów ani ostrzeżeń.',
        'export_export_complete': 'Eksport zakończony',
        'export_digest_saved': 'Zestawienie błędów zapisano:\n',
        'export_digest_failed': 'Nie można zapisać zestawienia błędów:\n',
        'event_saved_log': '✅ Log zapisany: {path}',
        'event_analysis_stopped': 'Analiza logu kompilacji przerwana; interfejs pozostaje otwarty. '
                                  'Szczegóły: {detail}',
        'event_error_title': 'Błąd',
        'event_history_stopped': 'Historia logów kompilacji została bezpiecznie zamknięta; główny interfejs '
                                 'pozostaje otwarty.\n',
        'event_count': 'Wyświetlono {visible} wpisów · łącznie {total}',
        'event_filename': 'zdarzenia.txt',
        'event_file_exists': 'Plik już istnieje.',
        'diag_s3_install': 'Instalacja S3',
        'diag_s3_build': 'Kompilacja S3',
        'diag_ncam_install': 'Instalacja NCam',
        'diag_ncam_update': 'Aktualizacja NCam',
        'diag_worker_running': 'PROCES KOMPILACJI GUI DZIAŁA',
        'diag_status_unknown': 'STAN NIEZNANY',
        'diag_process_candidates': 'ZNALEZIONO POTENCJALNE PROCESY SYSTEMOWE; POWIĄZANIE Z GUI NIEZNANE',
        'diag_no_worker': 'BRAK AKTYWNEJ MONITOROWANEJ KOMPILACJI GUI',
        'diag_confidence': 'Stan procesów GUI dotyczy aplikacji; wykryte procesy systemowe są jedynie '
                           'wskazówkami, a nie dowodem.',
        'diag_git_missing': 'Nie znaleziono Git w PATH. Sprawdź instalację i PATH.',
        'diag_projects_missing': 'Nie znaleziono oczekiwanych folderów projektu w sprawdzonych '
                                 'lokalizacjach. Sprawdź ścieżkę projektu/SIMPLEBUILD_DIR.',
        'diag_log_dir_missing': 'Folder logów kompilacji jeszcze nie istnieje lub znajduje się w innym '
                                'miejscu.',
        'diag_review_errors': 'Sprawdź oznaki błędów w logach kompilacji: ',
        'diag_log_unknown': 'NIEZNANY',
        'diag_log_success': 'SUKCES (znacznik)',
        'diag_log_failed': 'NIEPOWODZENIE (znacznik)',
        'diag_log_started': 'ROZPOCZĘTO, brak znacznika zakończenia',
        'diag_log_indicators': 'WYKRYTO OZNAKI BŁĘDÓW',
        'diag_log_read_error': 'BŁĄD ODCZYTU',
        'diag_worker_state_running': 'DZIAŁA',
        'diag_worker_state_finished': 'ZAKOŃCZONO',
        'diag_worker_state_inactive': 'NIEAKTYWNY / NIEZNANY',
        'diag_summary_incomplete': 'Nie udało się ukończyć diagnostyki. Szczegóły znajdują się poniżej.',
        'diag_summary_windows': 'Brakujące narzędzia Windows: {items}',
        'diag_summary_wsl': 'Brakujące narzędzia WSL: {items}',
        'diag_summary_none': 'brak',
        'diag_summary_repos': 'Znalezione foldery projektów/repozytoriów: {items}',
        'diag_summary_no_repos': 'brak spośród sprawdzonych folderów',
        'diag_summary_logs': 'Znalezione logi kompilacji: {count}',
        'diag_summary_workers': 'Aktywne zadania GUI: {items}',
        'diag_summary_no_workers': 'nie wykryto',
        'diag_summary_recommendations': 'Zalecenia: {items}',
        'diag_summary_no_recommendations': 'brak dodatkowych wskazówek',
        'diag_save_error_title': 'Błąd diagnostyki',
        'diag_save_error_detail': 'Nie udało się utworzyć raportu: ',
        'diag_saved': 'Zapisano',
        'diag_file_exists_detail': 'Plik już istnieje; wybierz inną nazwę.',
        'rest_directory_unreadable': 'Nie można odczytać folderu logów',
        'rest_display_limit': 'Wyświetlono {maximum} najnowszych logów; pominięto {omitted} starszych.',
        'rest_comparison_details': 'PIERWSZY: {first}  |  Stan: {first_status}\n'
                                   'DRUGI: {second}  |  Stan: {second_status}',
        'rest_duplicate_group': 'Grupa {number} – identyczna zawartość ({size} bajtów):'},
 'tr': {'ui_1429': 'Derleme özeti',
        'ui_1430': 'Bulunan tüm günlüklerin özetini göster.',
        'ui_1432': 'Günlükleri denetle',
        'ui_1433': 'Dosyaları değiştirmeden temel günlük sorunlarını denetler.',
        'ui_1435': 'Yinelenenleri bul',
        'ui_1436': 'SHA-256 ile bayt düzeyinde aynı günlükleri bulur; dosyalar değişmez.',
        'ui_1438': 'Günlükleri karşılaştır',
        'ui_1439': 'Farkları görmek için tam olarak iki günlük seçin.',
        'ui_1441': 'Hatalar/Uyarılar',
        'ui_1442': 'Seçilen günlükte algılanan hata ve uyarı satırlarını göster.',
        'ui_1444': 'Analiz raporunu kaydet…',
        'ui_1445': 'Seçilen günlük için metin raporu kaydet.',
        'ui_1447': 'Hata özetini dışa aktar…',
        'ui_1448': 'Filtrelenen günlüklerdeki hata ve uyarıları tek raporda dışa aktar.',
        'ui_1450': 'Otomatik yenileme: KAPALI',
        'ui_1451': 'Her 10 saniyede otomatik yenilemeyi aç veya kapat.',
        'ui_1465': 'CSV dışa aktar…',
        'ui_1466': 'Filtrelenen günlükleri CSV olarak kaydet.',
        'ui_1468': 'JSON dışa aktar…',
        'ui_1470': 'Filtrelenen günlükleri mevcut dosyaların üzerine yazmadan JSON olarak dışa aktar.',
        'ui_1475': 'Kapat',
        'ui_1476': 'Derleme günlüğü geçmişini kapat.',
        'ui_1499': 'F5: Yenile · Ctrl+F: Ara · Enter: Günlüğü aç · Ctrl+C: Yolu kopyala',
        'ui_1538': 'Olay ve hata geçmişi',
        'ui_1543': 'Filtre:',
        'ui_1545': 'Tümü',
        'ui_1546': 'Hatalar',
        'ui_1547': 'Uyarılar',
        'ui_1548': 'Başarılı işlemler',
        'ui_1551': 'Metin ara…',
        'ui_1596': 'Filtrelenen sonuçları dışa aktar…',
        'ui_1597': 'Kapat',
        'ui_1600': 'Olayları dışa aktar',
        'ui_1632': 'Sistem tanılama ve derleme günlükleri',
        'ui_1636': 'Salt okunur denetim. Derleme başlatılmaz veya durdurulmaz ve günlükler silinmez.',
        'ui_1642': 'Tanılama hazırlanıyor …',
        'ui_1918': 'Tanılama raporunu kaydet',
        'ui_1932': 'Şimdi yenile',
        'ui_1933': 'Sistemi, araçları ve derleme günlüklerini değiştirmeden yeniden denetle.',
        'ui_1935': 'Raporu kaydet…',
        'ui_1936': 'Geçerli tanılamayı JSON dosyası olarak dışa aktar.',
        'ui_1938': 'Otomatik yenileme: KAPALI',
        'ui_1941': 'Tanılama ve günlük durumunu her 5 saniyede yeniler. Derlemeleri başlatmaz veya '
                   'durdurmaz.',
        'ui_1952': 'Otomatik yenileme: AÇIK',
        'ui_1956': 'Otomatik yenileme: KAPALI',
        'ui_1959': 'Kapat',
        'ui_1960': 'Derleme günlüğü geçmişini kapat.',
        'ui_1962': 'Olay geçmişi…',
        'ui_1963': 'Kaydedilen hataları, uyarıları ve başarılı işlemleri filtrele ve dışa aktar.',
        'live_on': 'Otomatik yenileme: AÇIK',
        'live_off': 'Otomatik yenileme: KAPALI',
        'dialog_421': 'Günlük kaydediliyor...',
        'dialog_590': 'Metni kopyala',
        'dialog_592': 'Kapat',
        'dialog_610': 'DERLEME GÜNLÜĞÜ ANALİZİ',
        'dialog_616': 'DERLEME GÜNLÜĞÜ ANALİZİ',
        'dialog_627': 'DERLEME GÜNLÜĞÜ ANALİZİ',
        'dialog_971': 'Derleme günlüğü geçmişi hatası',
        'dialog_972': 'Derleme günlüğü geçmişi açılamadı. Ana arayüz açık kalacak.\n\n',
        'dialog_995': 'DERLEME GÜNLÜĞÜ GEÇMİŞİ',
        'dialog_1006': 'Ara:',
        'dialog_1008': 'Dosya adı veya durum…',
        'dialog_1015': 'Hatalara ve uyarılara göre filtrele',
        'dialog_1131': 'Derleme günlüğü geçmişi hatası',
        'dialog_1132': 'Günlük geçmişinde bu işlem tamamlanamadı. Arayüz açık kalacak.\n\n',
        'dialog_1198': '\n'
                       '32 MiB toplam sınırı nedeniyle içerik taraması atlandı; durum ve eşleşme sayıları '
                       'bilinmiyor.',
        'dialog_1202': '\nİçerik taraması sınırlandırıldı; hata ve uyarı sayıları eksik olabilir.',
        'dialog_1229': 'Günlüğü görüntüle: ',
        'dialog_1244': '\n\n[Önizleme kısaltıldı: yalnızca ilk 8 MiB gösteriliyor.]',
        'dialog_1249': 'Günlük okunamadı: ',
        'dialog_1251': 'Kapat',
        'dialog_1261': 'Bilgi',
        'dialog_1262': 'Tam olarak iki günlük seçin (çoklu seçim için Ctrl+tıklama).',
        'dialog_1268': 'Derleme günlüklerini karşılaştır: ',
        'dialog_1297': 'Dosya kısaltıldı: günlük başına en fazla 2 MiB.',
        'dialog_1301': 'İçerikler aynı.',
        'dialog_1303': 'Karşılaştırma başarısız: ',
        'dialog_1304': 'Kapat',
        'dialog_1311': 'Bilgi',
        'dialog_1312': 'Dışa aktarılabilecek günlük yok.',
        'dialog_1314': 'Günlük geçmişini CSV olarak kaydet',
        'dialog_1324': 'Dışa aktarma başarılı',
        'dialog_1326': 'Dosya mevcut',
        'dialog_1327': 'Dosya zaten mevcut; başka bir ad seçin.',
        'dialog_1329': 'Dışa aktarma hatası',
        'dialog_1336': 'Bilgi',
        'dialog_1337': 'Dışa aktarılabilecek günlük yok.',
        'dialog_1343': 'Günlük geçmişini JSON olarak kaydet',
        'dialog_1345': 'JSON dosyası (*.json)',
        'dialog_1379': 'Dışa aktarma başarılı',
        'dialog_1380': 'JSON dışa aktarımı şuraya kaydedildi:\n',
        'dialog_1384': 'Dosya mevcut',
        'dialog_1385': 'Dosya zaten mevcut. Başka bir ad seçin.',
        'dialog_1390': 'Dışa aktarma hatası',
        'dialog_1391': 'JSON dışa aktarımı başarısız:\n',
        'dialog_1419': 'Aynı derleme günlükleri',
        'dialog_1432': 'Bayt düzeyinde aynı günlük bulunamadı.',
        'dialog_1434': 'Okunamayan:',
        'dialog_1437': 'Kapat',
        'dialog_1445': 'Derleme özeti',
        'status_filter_all': 'Tüm durumlar',
        'status_filter_success': 'Başarılı',
        'status_filter_failed': 'Başarısız',
        'status_filter_unknown': 'Bilinmiyor',
        'status_filter_started': 'Başlatıldı',
        'status_filter_read_error': 'Okuma hatası',
        'issue_filter_all': 'Tüm günlükler',
        'issue_filter_errors': 'Hatalı olanlar',
        'issue_filter_errors_warnings': 'Hata veya uyarı içerenler',
        'column_file': 'Proje/Dosya',
        'column_status': 'Durum',
        'column_modified': 'Değiştirilme',
        'column_size': 'Boyut',
        'column_errors': 'Hatalar',
        'column_warnings': 'Uyarılar',
        'display_scan_limit': 'Bilinmiyor (tarama sınırı)',
        'display_started': 'Başlatıldı – tamamlanma bilgisi eksik',
        'display_failed': 'Başarısız ({code})',
        'display_summary': '{total} günlükten {visible} tanesi gösteriliyor · {failed} başarısız · {unknown} '
                           'bilinmiyor',
        'analysis_directory_error': 'Derleme günlüğü klasörü okunamadı: {detail}',
        'analysis_no_logs': 'Derleme günlüğü bulunamadı. Beklenen klasör: {directory}',
        'analysis_read_error': 'Günlük okunamadı: {detail}',
        'analysis_success': 'BAŞARILI',
        'analysis_failed': 'BAŞARISIZ',
        'analysis_started': 'BAŞLATILDI – tamamlanma işareti eksik',
        'analysis_exit_success': 'BAŞARILI (çıkış kodu 0)',
        'analysis_exit_failed': 'BAŞARISIZ (çıkış kodu {code})',
        'analysis_indicators': 'HATA BELİRTİLERİ BULUNDU – sonuç doğrulanmadı',
        'analysis_unknown': 'BİLİNMİYOR – kesin tamamlanma işareti yok',
        'analysis_heading': 'DERLEME GÜNLÜĞÜ ANALİZİ: {filename}',
        'analysis_project': 'Proje: {project}',
        'analysis_status': 'Durum: {status}',
        'analysis_timestamp': 'Analiz zamanı: {timestamp}',
        'analysis_modified': 'Günlük değiştirilme zamanı: {timestamp}',
        'analysis_start': 'Başlangıç zamanı: {timestamp}',
        'analysis_completion': 'Tamamlanma satırı: {detail}',
        'analysis_counts': 'Hata eşleşmeleri: {errors} | Uyarılar: {warnings}',
        'analysis_errors': '--- Hatalar ---',
        'analysis_warnings': '--- Uyarılar (en fazla 15) ---',
        'analysis_no_indicators': 'Yaygın hata veya uyarı kalıpları bulunmadı; bu, başarıyı garanti etmez.',
        'analysis_full_log': 'Tam günlük: {path}',
        'analysis_recent': '--- Diğer güncel günlükler ---',
        'analysis_recent_success': 'Başarılı',
        'analysis_recent_failed': 'Başarısız',
        'analysis_recent_incomplete': 'Tamamlanma bilgisi eksik',
        'analysis_recent_unknown': 'Bilinmiyor',
        'analysis_recent_unreadable': 'okunamıyor',
        'analysis_title': 'DERLEME GÜNLÜĞÜ ANALİZİ – {filename}',
        'analysis_line': 'Satır {number}: {line}',
        'report_2159': 'DERLEME ÖZETİ',
        'report_2161': 'Toplam günlük: {total}',
        'report_2162': 'Başarılı: {successful}',
        'report_2163': 'Başarısız: {failed}',
        'report_2164': 'Başlatılan / tamamlanma işareti olmayan: {started}',
        'report_2165': 'Bilinmeyen durum: {unknown}',
        'report_2166': 'Okuma hataları: {unreadable}',
        'report_2167': 'Algılanan hata eşleşmeleri: {errors}',
        'report_2168': 'Algılanan uyarı eşleşmeleri: {warnings}',
        'report_2171': 'En son günlükler:',
        'report_2176': 'Günlük bulunamadı.',
        'report_2177': 'Not: hata ve uyarı sayıları metin kalıplarına dayanır; eksiksiz bir derleyici tanısı '
                       'değildir.',
        'report_2179': 'Kapat',
        'report_2187': 'Günlük bütünlüğü denetimi',
        'report_2204': 'Boş dosya',
        'report_2206': 'Büyük dosya ({size} bayt; içerik kısmen denetlendi)',
        'report_2214': 'Son satırda satır sonu eksik',
        'report_2217': 'Olası geçersiz UTF-8 dizileri (dosya başka bir kodlama kullanıyor olabilir)',
        'report_2220': 'Denetlenen içerikte tamamlanma işareti olmayan başlangıç işareti',
        'report_2223': 'Denetim 8 MiB ile sınırlı',
        'report_2226': 'Okunamıyor: ',
        'report_2230': 'Not: yalnızca ilk {max_files} günlük denetlendi.',
        'report_2232': 'Denetlenen günlükler: {checked}\nBulgu içeren dosyalar: {finding_count}\n\n',
        'report_2237': 'Temel kontrollerde sorun bulunmadı. Bu, günlüğün doğruluğunu garanti etmez.',
        'report_2239': 'Kapat',
        'report_success_rate': 'Tamamlanan derlemelerin başarı oranı: %{success_rate:.1f}',
        'report_success_rate_unavailable': 'Başarı oranı: hesaplanamıyor (tamamlanan derleme yok)',
        'findings_refresh': 'Yenile',
        'findings_refresh_tip': 'Günlük listesini yeniden yükle (F5).',
        'findings_open_selected': 'Seçili günlüğü aç',
        'findings_open_selected_tip': 'Seçili günlüğün önizlemesini aç (Enter).',
        'findings_select_first': 'Lütfen önce bir günlük seçin.',
        'findings_findings_title': 'Hata ve uyarı ayrıntıları: ',
        'findings_findings_omitted': '… diğer eşleşmeler atlandı …',
        'findings_findings_empty': 'Eşleşen hata veya uyarı satırı bulunamadı.',
        'export_analysis_save': 'Analiz raporunu kaydet',
        'export_text_file': 'Metin dosyası (*.txt)',
        'export_analysis_heading': 'DERLEME GÜNLÜĞÜ ANALİZ RAPORU',
        'export_file': 'Dosya: ',
        'export_path': 'Yol: ',
        'export_status': 'Durum: ',
        'export_modified': 'Değiştirilme: ',
        'export_size': 'Boyut: ',
        'export_error_matches': 'Hata eşleşmeleri: ',
        'export_warning_matches': 'Uyarı eşleşmeleri: ',
        'export_created': 'Oluşturulma: ',
        'export_generated': 'Oluşturulma: ',
        'export_findings': 'Hata ve uyarı satırları (en fazla 500):',
        'export_no_matches': 'Eşleşen satır bulunamadı.',
        'export_saved': 'Rapor kaydedildi',
        'export_analysis_saved': 'Analiz raporu şuraya kaydedildi:\n',
        'export_analysis_failed': 'Analiz raporu kaydedilemedi:\n',
        'export_no_logs': 'Günlük yok',
        'export_empty_selection': 'Mevcut seçim günlük içermiyor.',
        'export_digest_save': 'Hata özetini kaydet',
        'export_digest_heading': 'DERLEME GÜNLÜĞÜ HATA ÖZETİ',
        'export_filtered_logs': 'Mevcut filtre seçimindeki günlükler: ',
        'export_digest_note': 'Not: desen tabanlı algılama; eşleşmeler tam bir derleyici tanısı değildir.',
        'export_errors': 'Hatalar: ',
        'export_warnings': 'Uyarılar: ',
        'export_unreadable': '  Günlük okunamıyor: ',
        'export_no_findings': '  Eşleşen hata veya uyarı satırı bulunamadı.',
        'export_export_complete': 'Dışa aktarma tamamlandı',
        'export_digest_saved': 'Hata özeti kaydedildi:\n',
        'export_digest_failed': 'Hata özeti kaydedilemedi:\n',
        'event_saved_log': '✅ Günlük kaydedildi: {path}',
        'event_analysis_stopped': 'Derleme günlüğü analizi durduruldu; arayüz açık kalacak. Ayrıntılar: '
                                  '{detail}',
        'event_error_title': 'Hata',
        'event_history_stopped': 'Derleme günlüğü geçmişi güvenli biçimde kapatıldı; ana arayüz açık '
                                 'kalacak.\n',
        'event_count': '{visible} kayıt gösteriliyor · toplam {total}',
        'event_filename': 'olaylar.txt',
        'event_file_exists': 'Dosya zaten mevcut.',
        'diag_s3_install': 'S3 kurulumu',
        'diag_s3_build': 'S3 derlemesi',
        'diag_ncam_install': 'NCam kurulumu',
        'diag_ncam_update': 'NCam güncellemesi',
        'diag_worker_running': 'GUI DERLEME İŞLEMİ ÇALIŞIYOR',
        'diag_status_unknown': 'DURUM BİLİNMİYOR',
        'diag_process_candidates': 'OLASI SİSTEM İŞLEMLERİ BULUNDU; GUI İLE İLİŞKİSİ BİLİNMİYOR',
        'diag_no_worker': 'İZLENEN ETKİN GUI DERLEMESİ YOK',
        'diag_confidence': 'GUI işlem durumu uygulamaya özgüdür; bulunan sistem işlemleri yalnızca '
                           'belirtidir, kanıt değildir.',
        'diag_git_missing': 'Git, PATH içinde bulunamadı. Kurulumu ve PATH ayarını kontrol edin.',
        'diag_projects_missing': 'Kontrol edilen konumlarda beklenen proje klasörleri bulunamadı. Proje '
                                 'yolunu/SIMPLEBUILD_DIR ayarını kontrol edin.',
        'diag_log_dir_missing': 'Derleme günlüğü klasörü henüz mevcut değil veya başka bir konumda.',
        'diag_review_errors': 'Derleme günlüklerindeki hata belirtilerini inceleyin: ',
        'diag_log_unknown': 'BİLİNMİYOR',
        'diag_log_success': 'BAŞARILI (işaret)',
        'diag_log_failed': 'BAŞARISIZ (işaret)',
        'diag_log_started': 'BAŞLATILDI, tamamlanma işareti eksik',
        'diag_log_indicators': 'HATA BELİRTİLERİ BULUNDU',
        'diag_log_read_error': 'OKUMA HATASI',
        'diag_worker_state_running': 'ÇALIŞIYOR',
        'diag_worker_state_finished': 'TAMAMLANDI',
        'diag_worker_state_inactive': 'ETKİN DEĞİL / BİLİNMİYOR',
        'diag_summary_incomplete': 'Tanılama tamamlanamadı. Ayrıntılar aşağıda gösterilmektedir.',
        'diag_summary_windows': 'Eksik Windows araçları: {items}',
        'diag_summary_wsl': 'Eksik WSL araçları: {items}',
        'diag_summary_none': 'yok',
        'diag_summary_repos': 'Bulunan proje/depo klasörleri: {items}',
        'diag_summary_no_repos': 'kontrol edilen klasörlerden hiçbiri',
        'diag_summary_logs': 'Bulunan derleme günlükleri: {count}',
        'diag_summary_workers': 'Etkin GUI görevleri: {items}',
        'diag_summary_no_workers': 'tespit edilmedi',
        'diag_summary_recommendations': 'Öneriler: {items}',
        'diag_summary_no_recommendations': 'ek öneri yok',
        'diag_save_error_title': 'Tanılama hatası',
        'diag_save_error_detail': 'Rapor oluşturulamadı: ',
        'diag_saved': 'Kaydedildi',
        'diag_file_exists_detail': 'Dosya zaten mevcut; başka bir ad seçin.',
        'rest_directory_unreadable': 'Günlük klasörü okunamıyor',
        'rest_display_limit': 'En yeni {maximum} günlük gösteriliyor; {omitted} eski günlük atlandı.',
        'rest_comparison_details': 'BİRİNCİ: {first}  |  Durum: {first_status}\n'
                                   'İKİNCİ: {second}  |  Durum: {second_status}',
        'rest_duplicate_group': 'Grup {number} – aynı içerik ({size} bayt):'}}

def _log_ui_text(owner, text_key):
    lang = str(getattr(owner, "LANG", "de") or "de").strip().lower()[:2]
    if lang == "el":
        lang = "gr"
    if lang not in _LOG_UI_TEXTS:
        lang = "en"
    return _LOG_UI_TEXTS[lang][text_key]


def _log_diagnostic_display_report(owner, report):
    """Translate display-only status values without mutating the report."""
    import copy

    display = copy.deepcopy(report)

    log_status_keys = {
        "UNBEKANNT": "diag_log_unknown",
        "UNKNOWN": "diag_log_unknown",
        "ERFOLGREICH (Marker)": "diag_log_success",
        "SUCCESS (marker)": "diag_log_success",
        "FEHLGESCHLAGEN (Marker)": "diag_log_failed",
        "FAILED (marker)": "diag_log_failed",
        "GESTARTET, Abschlussmarker fehlt": "diag_log_started",
        "STARTED, completion marker missing": "diag_log_started",
        "FEHLERHINWEISE gefunden": "diag_log_indicators",
        "ERROR INDICATORS FOUND": "diag_log_indicators",
        "LESEFEHLER": "diag_log_read_error",
        "READ ERROR": "diag_log_read_error",
    }

    worker_state_keys = {
        "RUNNING": "diag_worker_state_running",
        "FINISHED": "diag_worker_state_finished",
        "NOT RUNNING / UNKNOWN": "diag_worker_state_inactive",
        "STATUS UNKNOWN": "diag_status_unknown",
    }

    for item in display.get("build_logs", []):
        key = log_status_keys.get(item.get("status"))

        if key:
            item["status"] = _log_ui_text(owner, key)

    for item in display.get("process_monitor", {}).get("tracked_gui_workers", []):
        key = worker_state_keys.get(item.get("state"))

        if key:
            item["state"] = _log_ui_text(owner, key)

    return display


def _log_display_status(owner, status):
    """Translate display text without changing stored status values."""
    text = str(status)

    for key, originals in (
        ("status_filter_success", ("Erfolgreich", "Successful")),
        ("status_filter_unknown", ("Unbekannt", "Unknown")),
        ("status_filter_read_error", ("Lesefehler", "Read error")),
        ("display_scan_limit", ("Unbekannt (Scan-Limit)", "Unknown (scan limit)")),
        ("display_started", ("Gestartet – Abschluss fehlt", "Started – completion missing")),
    ):
        if text in originals:
            return _log_ui_text(owner, key)

    for prefix in ("Fehlgeschlagen (", "Failed ("):
        if text.startswith(prefix) and text.endswith(")"):
            code = text[len(prefix):-1]
            return _log_ui_text(owner, "display_failed").format(code=code)

    if text in ("Fehlgeschlagen", "Failed"):
        return _log_ui_text(owner, "status_filter_failed")

    return text

def _log_analysis_status(owner, status):
    """Translate analysis status for display only."""
    for key, originals in (
        ("analysis_success", ("ERFOLGREICH", "SUCCESSFUL")),
        ("analysis_failed", ("FEHLGESCHLAGEN", "FAILED")),
        ("analysis_started", (
            "GESTARTET – Abschlussmarker fehlt",
            "STARTED – completion marker missing",
        )),
        ("analysis_exit_success", (
            "ERFOLGREICH (Exit-Code 0)",
            "SUCCESSFUL (exit code 0)",
        )),
        ("analysis_indicators", (
            "FEHLERHINWEISE GEFUNDEN – Ergebnis nicht bestätigt",
            "ERROR INDICATORS FOUND – outcome not confirmed",
        )),
        ("analysis_unknown", (
            "UNBEKANNT – kein eindeutiger Abschlussmarker",
            "UNKNOWN – no definitive completion marker",
        )),
    ):
        if status in originals:
            return _log_ui_text(owner, key)

    for prefix in ("FEHLGESCHLAGEN (Exit-Code ", "FAILED (exit code "):
        if status.startswith(prefix) and status.endswith(")"):
            code = status[len(prefix):-1]
            return _log_ui_text(owner, "analysis_exit_failed").format(code=code)

    return status



# Keep the original text, rich text and saved log untouched. Only the displayed
# foreground changes, including lines already present when the palette changes.
from functools import lru_cache
from PyQt6.QtCore import QEvent, Qt
from PyQt6.QtGui import QColor, QSyntaxHighlighter, QTextCharFormat


def _log_luminance(rgb):
    def linear(channel):
        v = channel / 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4

    r, g, b, _ = QColor(rgb).getRgb()
    return 0.2126 * linear(r) + 0.7152 * linear(g) + 0.0722 * linear(b)


@lru_cache(maxsize=512)
def _log_foreground(foreground, background):
    """Retain readable theme colors, otherwise aim for at least 4.5:1."""
    surface = _log_luminance(background)

    def readable(rgb):
        ink = _log_luminance(rgb)
        return (max(ink, surface) + 0.05) >= 4.5 * (min(ink, surface) + 0.05)

    if readable(foreground):
        return foreground
    # More distinct hues on light backgrounds than darkened neon yellow/green.
    alternatives = {
        0xffff00: (0x164981, 0xfff480),  # information
        0x00ff00: (0x006433, 0x98ffba),  # success
        0xffa500: (0x884000, 0xffd18a),  # warning
        0xff0000: (0xac1728, 0xff9a9a),  # error
        0xffffff: (0x222930, 0xffffff),
    }
    for candidate in alternatives.get(foreground & 0xffffff, ()):
        if readable(candidate):
            return QColor(candidate).rgb()
    return QColor(0 if readable(0) else 0xffffff).rgb()


class LiveLogContrast(QSyntaxHighlighter):
    """Use the console's effective Qt palette, including WSLg and stylesheet changes."""

    def __init__(self, editor):
        super().__init__(editor)
        viewport = editor.viewport()
        self._palette_colors = self._colors(viewport)
        viewport.installEventFilter(self)
        self.setDocument(editor.document())

    @staticmethod
    def _colors(viewport):
        palette = viewport.palette()
        return palette.base().color().rgb(), palette.text().color().rgb()

    def eventFilter(self, watched, event):
        if event.type() == QEvent.Type.PaletteChange:
            colors = self._colors(watched)
            if colors != self._palette_colors:
                self._palette_colors = colors
                self.rehighlight()
        return False

    def highlightBlock(self, text):
        block = self.currentBlock()
        it = block.begin()
        while not it.atEnd():
            fragment = it.fragment()
            fmt = fragment.charFormat()
            background, foreground = self._palette_colors
            if fmt.background().style() == Qt.BrushStyle.SolidPattern:
                background = fmt.background().color().rgb()
            if fmt.foreground().style() == Qt.BrushStyle.SolidPattern:
                foreground = fmt.foreground().color().rgb()
            adjusted = _log_foreground(foreground, background)
            if adjusted != foreground:
                self.setFormat(fragment.position() - block.position(), fragment.length(), QColor(adjusted))
            it += 1


class PatchManagerLogsMixin:
    """Patch Manager Logs"""

    def export_log(self):
        """Speichert Log als Textdatei mit originalem Sound-Code, Regenbogen und Gold-Reset."""
        import shutil, subprocess, os
        from datetime import datetime
        from PyQt6.QtWidgets import QFileDialog, QApplication
        from PyQt6.QtCore import QTimer

        # --- 1. ORIGINAL SOUND BEIM STARTEN (Klick) ---
        for player in ["paplay", "pw-play", "aplay"]:
            if shutil.which(player):
                start_sound = (
                    "/usr/share/sounds/freedesktop/stereo/message-new-instant.oga"
                )
                if os.path.exists(start_sound):
                    subprocess.Popen(
                        [player, start_sound],
                        stderr=subprocess.DEVNULL,
                        stdout=subprocess.DEVNULL,
                    )
                break

        text = self.info_text.toPlainText()
        if not text.strip():
            return

        lang = str(getattr(self, "LANG", "de")).lower()[:2]
        is_de = lang == "de"
        pbar = getattr(self, "progress_bar", None)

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
            pbar.setFormat("📝 " + (_log_ui_text(self, 'dialog_421')))
            pbar.setValue(30)
            pbar.show()
            QApplication.processEvents()

        # 3. DATEI-DIALOG
        t_title = _log_save_text(self, "message_63_18")
        t_filter = _log_save_text(self, "message_64_19")
        filename = (
            f"oscam_patch_manager_log_{datetime.now().strftime('%Y%m%d_%H%M')}.txt"
        )

        file_path, _ = QFileDialog.getSaveFileName(self, t_title, filename, t_filter)

        if file_path:
            try:
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(text)

                # Erfolgsmeldung im Log-Fenster
                if hasattr(self, "append_info"):
                    self.append_info(
                        self.info_text,
                        (
                            _log_ui_text(self, 'event_saved_log').format(path=file_path)
                        ),
                        "success",
                    )

                # --- 4. ORIGINAL SOUND BEIM ERFOLG ---
                for player in ["paplay", "pw-play", "aplay"]:
                    if shutil.which(player):
                        success_sound = (
                            "/usr/share/sounds/freedesktop/stereo/complete.oga"
                        )
                        if os.path.exists(success_sound):
                            subprocess.Popen(
                                [player, success_sound],
                                stderr=subprocess.DEVNULL,
                                stdout=subprocess.DEVNULL,
                            )
                        break

                if pbar:
                    pbar.setValue(100)
                    pbar.setFormat("✅ " + (_log_save_text(self, "message_104_45")))

            except Exception as e:
                if hasattr(self, "append_info"):
                    self.append_info(
                        self.info_text,
                        f'''❌ {_log_save_text(self, "message_110_31")}: {e}''',
                        "error",
                    )
        else:
            # Abgebrochen
            if pbar:
                pbar.setValue(0)

        # 5. AUTO-RESET ZU DEINEM GOLD-BLINKEN (pbar_idle)
        if hasattr(self, "pbar_idle"):
            QTimer.singleShot(2500, self.pbar_idle)

    def copy_to_clipboard(self):
        """Kopiert den Log in die Zwischenablage."""
        QApplication.clipboard().setText(self.info_text.toPlainText())
        # Einheitlicher Feedback-Ton auf Windows und Linux.
        safe_play("dialog-information.oga")

    def log_message(self, message):
        """Zentrale Funktion: Zeit in ROT, Inhalt in CYAN - sauber untereinander."""
        from datetime import datetime
        from PyQt6.QtCore import QTimer

        now = datetime.now().strftime("%H:%M:%S")

        # 1. Sicherstellen, dass wir eine neue Zeile haben
        self.info_text.append("")

        # 2. HTML-Zeile bauen (Zeit ROT, Nachricht CYAN/Inhalt)
        full_html = f"<span style='color:red;'>[{now}]</span> {message}"

        # 3. Cursor ans Ende und HTML einfügen
        self.info_text.moveCursor(QTextCursor.MoveOperation.End)
        self.info_text.insertHtml(full_html)

        # 4. Automatisch bis ganz nach unten scrollen.
        self.info_text.moveCursor(QTextCursor.MoveOperation.End)

        def _scroll_to_end():
            widget = getattr(self, "info_text", None)
            if widget is not None:
                scrollbar = widget.verticalScrollBar()
                scrollbar.setValue(scrollbar.maximum())

        QTimer.singleShot(0, _scroll_to_end)

    def scroll_to_bottom_smooth(self):
        """Scrollt das Info-Fenster sanft nach unten."""
        from PyQt6.QtCore import QPropertyAnimation, QEasingCurve

        if not hasattr(self, "info_text") or not self.info_text:
            return

        scrollbar = self.info_text.verticalScrollBar()

        # Animation für die Eigenschaft 'value' der Scrollbar
        self.scroll_anim = QPropertyAnimation(scrollbar, b"value")
        self.scroll_anim.setDuration(300)  # Dauer in ms
        self.scroll_anim.setStartValue(scrollbar.value())
        self.scroll_anim.setEndValue(scrollbar.maximum())

        # Eine sanfte Kurve (beschleunigt und bremst ab)
        self.scroll_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.scroll_anim.start()

    def analyze_latest_build_log(self):
        """Crash-safe entry point for the BUILD-LOG analysis button."""
        try:
            return self._analyze_latest_build_log_impl()
        except Exception as exc:
            # Exceptions escaping a PyQt button slot can terminate the whole GUI.
            # Keep this diagnostic action isolated and report the failure in the console.
            import traceback
            is_de = str(getattr(self, "LANG", "de")).lower().startswith("de")
            message = (
                _log_ui_text(self, 'event_analysis_stopped').format(detail=exc)
            )
            try:
                info = getattr(self, "info_text", None)
                if info is not None and hasattr(self, "append_info"):
                    self.append_info(info, message, "error")
                else:
                    print(message)
                print(traceback.format_exc())
            except Exception:
                print(message)
                traceback.print_exc()
            return None

    def _analyze_latest_build_log_impl(self):
        """Analyze recent build logs with project, completion and error indicators."""
        import os
        import re
        from datetime import datetime
        from PyQt6.QtCore import QDateTime
        from PyQt6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QTextEdit, QPushButton, QMessageBox

        is_de = str(getattr(self, "LANG", "de")).lower().startswith("de")

        def show_analysis_window(window_title, body, severity="info"):
            """Display analysis results in a dedicated, read-only window."""
            result_dialog = QDialog(self)
            result_dialog.setWindowTitle(window_title)
            result_dialog.resize(900, 650)
            result_layout = QVBoxLayout(result_dialog)
            heading = QLabel(window_title, result_dialog)
            heading.setWordWrap(True)
            result_layout.addWidget(heading)
            result_text = QTextEdit(result_dialog)
            result_text.setReadOnly(True)
            result_text.setLineWrapMode(QTextEdit.LineWrapMode.NoWrap)
            result_text.setPlainText(str(body))
            result_layout.addWidget(result_text, 1)
            button_row = QHBoxLayout()
            copy_button = icon_button('copy', _log_ui_text(self, 'dialog_590'), result_dialog)
            copy_button.clicked.connect(lambda: QApplication.clipboard().setText(result_text.toPlainText()))
            close_button = icon_button('close', _log_ui_text(self, 'dialog_592'), result_dialog)
            close_button.clicked.connect(result_dialog.accept)
            button_row.addWidget(copy_button)
            button_row.addStretch(1)
            button_row.addWidget(close_button)
            result_layout.addLayout(button_row)
            result_dialog.setModal(True)
            result_dialog.exec()

        log_dir = getattr(self, "build_log_dir", None) or os.path.join(os.path.dirname(os.path.abspath(__file__)), "build_logs")
        try:
            candidates = [
                os.path.join(log_dir, name)
                for name in os.listdir(log_dir)
                if name.lower().endswith(".log") and os.path.isfile(os.path.join(log_dir, name))
            ]
        except OSError as exc:
            message = (_log_ui_text(self, 'analysis_directory_error').format(detail=exc))
            show_analysis_window(_log_ui_text(self, 'dialog_610'), message, "error")
            return

        if not candidates:
            message = (_log_ui_text(self, 'analysis_no_logs').format(directory=log_dir))
            show_analysis_window(_log_ui_text(self, 'dialog_616'), message, "warning")
            return

        candidates.sort(key=os.path.getmtime, reverse=True)
        latest_path = candidates[0]
        try:
            with open(latest_path, "r", encoding="utf-8", errors="replace") as handle:
                content = handle.read()
            lines = content.splitlines()
        except OSError as exc:
            message = (_log_ui_text(self, 'analysis_read_error').format(detail=exc))
            show_analysis_window(_log_ui_text(self, 'dialog_627'), message, "error")
            return

        error_pattern = re.compile(
            r"\b(error:|fatal error:|undefined reference|no such file or directory|"
            r"command not found|cannot find|failed|failure|error\s*\[|make\[[0-9]+\]: \*\*\*)",
            re.IGNORECASE,
        )
        warning_pattern = re.compile(r"\bwarning:|\bdeprecated\b", re.IGNORECASE)
        errors = [(i + 1, line.strip()) for i, line in enumerate(lines) if error_pattern.search(line)]
        warnings = [(i + 1, line.strip()) for i, line in enumerate(lines) if warning_pattern.search(line)]

        exit_matches = re.findall(r"(?:Exit-Code|exit code):\s*(-?\d+)", content, re.IGNORECASE)
        exit_code = exit_matches[-1] if exit_matches else None
        finished_match = re.search(r"SIMPLEBUILD_FINISHED:exit=(-?\d+)", content, re.IGNORECASE)
        started_marker = "SIMPLEBUILD_STARTED" in content
        finished_marker = finished_match is not None
        if finished_marker:
            status_code = finished_match.group(1)
            status = (("ERFOLGREICH" if status_code == "0" else "FEHLGESCHLAGEN") if is_de
                      else ("SUCCESSFUL" if status_code == "0" else "FAILED"))
        elif started_marker:
            status = "GESTARTET – Abschlussmarker fehlt" if is_de else "STARTED – completion marker missing"
        elif exit_code is not None:
            status = (("ERFOLGREICH (Exit-Code 0)" if exit_code == "0" else f"FEHLGESCHLAGEN (Exit-Code {exit_code})") if is_de
                      else ("SUCCESSFUL (exit code 0)" if exit_code == "0" else f"FAILED (exit code {exit_code})"))
        elif errors:
            status = "FEHLERHINWEISE GEFUNDEN – Ergebnis nicht bestätigt" if is_de else "ERROR INDICATORS FOUND – outcome not confirmed"
        else:
            status = "UNBEKANNT – kein eindeutiger Abschlussmarker" if is_de else "UNKNOWN – no definitive completion marker"

        # Extract a likely project label from the log header or filename; never infer success from the name.
        project_match = re.search(r"^\s*(.+?)\s+Build-Log\s*$", content, re.IGNORECASE | re.MULTILINE)
        project = project_match.group(1).strip() if project_match else os.path.basename(latest_path).rsplit("_", 1)[0]
        start_match = re.search(r"^\s*Start:\s*(.+)$", content, re.IGNORECASE | re.MULTILINE)
        finish_match = re.search(r"^.*(?:Simplebuild beendet|Ergebnis):.*$", content, re.IGNORECASE | re.MULTILINE)

        summary = [
            "=" * 54,
            (_log_ui_text(self, 'analysis_heading').format(filename=os.path.basename(latest_path))),
            (_log_ui_text(self, 'analysis_project').format(project=project)),
            (_log_ui_text(self, 'analysis_status').format(status=_log_analysis_status(self, status))),
            (_log_ui_text(self, 'analysis_timestamp').format(timestamp=QDateTime.currentDateTime().toString('yyyy-MM-dd HH:mm:ss'))),
            (_log_ui_text(self, 'analysis_modified').format(timestamp=datetime.fromtimestamp(os.path.getmtime(latest_path)).astimezone().isoformat(timespec='seconds'))),
        ]
        if start_match:
            summary.append((_log_ui_text(self, 'analysis_start').format(timestamp=start_match.group(1).strip())))
        if finish_match:
            summary.append((_log_ui_text(self, 'analysis_completion').format(detail=finish_match.group(0).strip())))
        summary.append((_log_ui_text(self, 'analysis_counts').format(errors=len(errors), warnings=len(warnings))))
        if exit_code is not None:
            summary.append(f"Exit-Code: {exit_code}")
        if errors:
            summary.append(_log_ui_text(self, 'analysis_errors'))
            summary.extend(_log_ui_text(self, 'analysis_line').format(number=number, line=line) for number, line in errors[:25])
        if warnings:
            summary.append(_log_ui_text(self, 'analysis_warnings'))
            summary.extend(_log_ui_text(self, 'analysis_line').format(number=number, line=line) for number, line in warnings[:15])
        if not errors and not warnings:
            summary.append(_log_ui_text(self, 'analysis_no_indicators'))
        summary.append((_log_ui_text(self, 'analysis_full_log').format(path=latest_path)))

        # Compact overview of the next four newest logs helps compare projects without opening files manually.
        if len(candidates) > 1:
            summary.append(_log_ui_text(self, 'analysis_recent'))
            for path in candidates[1:5]:
                try:
                    with open(path, "r", encoding="utf-8", errors="replace") as handle:
                        sample = handle.read()
                    marker = re.search(r"SIMPLEBUILD_FINISHED:exit=(-?\d+)", sample, re.IGNORECASE)
                    exit_found = re.findall(r"(?:Exit-Code|exit code):\s*(-?\d+)", sample, re.IGNORECASE)
                    if marker:
                        state = (_log_ui_text(self, 'analysis_recent_success' if marker.group(1) == "0" else 'analysis_recent_failed'))
                    elif "SIMPLEBUILD_STARTED" in sample:
                        state = _log_ui_text(self, 'analysis_recent_incomplete')
                    elif exit_found:
                        state = (_log_ui_text(self, 'analysis_recent_success' if exit_found[-1] == "0" else 'analysis_recent_failed'))
                    else:
                        state = _log_ui_text(self, 'analysis_recent_unknown')
                    summary.append(f"{os.path.basename(path)} — {state}")
                except OSError:
                    summary.append(f"{os.path.basename(path)} — " + (_log_ui_text(self, 'analysis_recent_unreadable')))
        report_text = "\n".join(summary)
        show_analysis_window(
            (_log_ui_text(self, 'analysis_title').format(filename=os.path.basename(latest_path))),
            report_text,
            "error" if errors or (exit_code is not None and exit_code != "0") else ("warning" if "UNKNOWN" in status.upper() or "UNBEKANNT" in status.upper() or warnings else "info"),
        )

    def append_info(self, *args, **kwargs):
        from PyQt6.QtGui import QTextCursor
        from PyQt6.QtWidgets import QApplication, QTextEdit
        from PyQt6.QtCore import QPropertyAnimation, QEasingCurve, QAbstractAnimation

        # 1. Argumente sicher entpacken
        try:
            if len(args) == 3:
                widget, text, level = args[0], args[1], args[2]
            elif len(args) == 2:
                widget = getattr(self, "info_text", None)
                text, level = args[0], args[1]
            else:
                return
        except:
            return

        if not isinstance(widget, QTextEdit) or widget is None:
            return

        # Infoscreen immer automatisch beim neuesten Eintrag halten.
        scrollbar = widget.verticalScrollBar()

        # 2. Farben & Variablen
        colors = {
            "success": "#00FF00",
            "warning": "orange",
            "error": "red",
            "info": "yellow",
            "white": "white",
            "raw": "transparent",
        }
        lvl_str = str(level).lower()

        # Stream writes can be partial lines. Keep spaces, timestamps, diagnostics
        # and empty lines. Never turn terminal output into rich text.
        is_stream = lvl_str in ("stdout", "stderr")
        event_level = "error" if lvl_str == "stderr" else lvl_str
        if is_stream:
            text = str(text)
            if not text:
                return
            # Qt normalizes CRLF inside a single insertText. Handle split CRLF too.
            if getattr(widget, "_last_stream_cr", None) == lvl_str and text.startswith("\n"):
                text = text[1:]
            widget._last_stream_cr = lvl_str if text.endswith("\r") else None
            if not text:
                return
            cursor = widget.textCursor()
            cursor.movePosition(QTextCursor.MoveOperation.End)
            if not getattr(widget, "_in_log_stream", False) and not cursor.atBlockStart():
                cursor.insertBlock()
            widget._in_log_stream = True
            fmt = QTextCharFormat()
            if lvl_str == "stderr":
                fmt.setForeground(QColor("red"))
            cursor.insertText(text, fmt)
            scrollbar.setValue(scrollbar.maximum())
            if lvl_str == "stdout" or not text.strip():
                return
        else:
            widget._last_stream_cr = None
            widget._in_log_stream = False

        current_color = colors.get(lvl_str, "white")
        do_newline = kwargs.get("newline", True)

        # Persist only noteworthy events; ordinary build output stays in the live
        # console so the event history remains compact. Logging failures must
        # never interfere with the GUI or the original operation.
        if event_level in ("error", "warning", "success"):
            try:
                import json
                import os
                from datetime import datetime
                from pathlib import Path

                from paths import APP_PATHS
                log_root = APP_PATHS.log_dir / "event_history"
                log_root.mkdir(parents=True, exist_ok=True)
                event_file = log_root / "events.jsonl"
                max_bytes = 2 * 1024 * 1024
                if event_file.exists() and event_file.stat().st_size >= max_bytes:
                    backup = log_root / "events.previous.jsonl"
                    try:
                        if backup.exists():
                            backup.unlink()
                        event_file.replace(backup)
                    except OSError:
                        # Continue without rotation if the file is locked.
                        pass
                event = {
                    "timestamp": datetime.now().astimezone().isoformat(timespec="seconds"),
                    "level": event_level,
                    "message": str(text)[:4000],
                }
                with event_file.open("a", encoding="utf-8") as handle:
                    handle.write(json.dumps(event, ensure_ascii=False) + "\n")
            except Exception:
                pass

        
        if is_stream:
            return

        # 3. HTML vorbereiten
        from html import escape as _html_escape

        html_output = ""
        if do_newline and widget.toPlainText().strip() != "":
            html_output += "<br>"

        if lvl_str == "html":
            # Nur für bewusst erzeugte, formatierte HTML-Ausgaben.
            html_output += str(text)
        else:
            # Normale Meldungen bleiben sicherer Klartext.
            safe_text = (
                _html_escape(str(text))
                .replace("\r", "")
                .replace("\n", "<br>")
            )

            important_markers = (
                "Kein Update vorhanden",
                "Plugin ist aktuell",
                "Aktive Konfiguration",
                "Patch Autor:",
                "Repository:",
                "OSCam Git ist aktuell",
                "Git-URL:",
            )
            is_important = any(
                marker.casefold() in str(text).casefold()
                for marker in important_markers
            )

            if lvl_str == "raw":
                html_output += f'<div style="display:inline;">{safe_text}</div>'
            elif is_important:
                # The document inherits the widget font, including pixel-sized fonts.
                html_output += (
                    f'<div style="color:{current_color}; '
                    f'font-weight:700; display:inline;">{safe_text}</div>'
                )
            else:
                html_output += (
                    f'<div style="color:{current_color}; display:inline;">'
                    f'{safe_text}</div>'
                )


        # 4. Am Ende einfügen
        # NIEMALS setHtml()/clear()/setPlainText() verwenden:
        # append_info ist bewusst nicht-destruktiv, damit der komplette
        # große Infoscreen mit allen bisherigen Meldungen sichtbar bleibt.
        cursor = widget.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        widget.setTextCursor(cursor)
        start = cursor.position()
        cursor.insertHtml(html_output)
        # Bind only the newly inserted, verified revision. Older log entries
        # and identical numbers in unrelated messages must not blink.
        revision_html = getattr(self, "_last_oscam_info_html", None)
        if widget is getattr(self, "info_text", None) and revision_html and revision_html in html_output:
            from oscam_revision import matched_online_sources
            result = getattr(self, "_oscam_revision_result", None)
            if matched_online_sources(result):
                number = f"(r{result.remote_rev})"
                position = widget.document().find(number, start)
                if not position.isNull() and position.selectionEnd() <= cursor.position():
                    self._console_revision = (result, position)
                    self._paint_console_revision(getattr(self, "_revision_red", False))

        # 5. Erst nach der Qt-Layout-Aktualisierung zum neuesten Eintrag scrollen.
        from PyQt6.QtCore import QTimer

        def _scroll_to_latest(w=widget):
            if w is None:
                return
            bar = w.verticalScrollBar()
            bar.setValue(bar.maximum())
            w.ensureCursorVisible()
            bar.setValue(bar.maximum())

        QTimer.singleShot(0, _scroll_to_latest)

    def log(self, msg, level="info"):
        """
        Gibt Nachrichten im Infoscreen aus.
        Nutzt die vorhandene append_info Logik, um den THEME-Fehler zu vermeiden.
        """
        from PyQt6.QtGui import QTextCursor
        from PyQt6.QtWidgets import QApplication
        from PyQt6.QtCore import QTimer

        # Wir nutzen deine funktionierende append_info statt dem kaputten THEME-Dictionary
        if hasattr(self, "append_info") and hasattr(self, "info_text"):
            self.append_info(self.info_text, msg, level)
        else:
            # Notfall-Fallback falls append_info nicht erreichbar ist
            self.info_text.append(msg)

        # Sicherstellen, dass das Fenster zum Ende scrollt
        self.info_text.moveCursor(QTextCursor.MoveOperation.End)

        # Nach der Aktualisierung zuverlässig ganz nach unten scrollen.
        def _scroll_log_to_end():
            widget = getattr(self, "info_text", None)
            if widget is not None:
                scrollbar = widget.verticalScrollBar()
                scrollbar.setValue(scrollbar.maximum())

        QTimer.singleShot(0, _scroll_log_to_end)

        # GUI aktualisieren, damit der Text sofort erscheint (wichtig bei Prozessen)
        QApplication.processEvents()

    def open_build_log_history(self):
        """Crash-safe entry point: history errors must never escape a Qt slot."""
        try:
            return self._open_build_log_history_impl()
        except Exception as exc:
            import traceback
            is_de = str(getattr(self, "LANG", LANG)).lower().startswith("de")
            title = _log_ui_text(self, 'dialog_971')
            message = ((_log_ui_text(self, 'dialog_972'))
                       + f"{type(exc).__name__}: {exc}")
            try:
                from PyQt6.QtWidgets import QMessageBox
                QMessageBox.critical(self, title, message)
            except Exception:
                print(message)
            traceback.print_exc()
            return None

    def _open_build_log_history_impl(self):
        """Show a read-only, bilingual overview of existing build logs."""
        import os
        import re
        import csv
        from datetime import datetime
        from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                                     QTableWidget, QTableWidgetItem, QFileDialog, QMessageBox,
                                     QHeaderView, QLineEdit, QComboBox, QTextEdit)
        from PyQt6.QtCore import QTimer

        is_de = str(getattr(self, "LANG", LANG)).lower().startswith("de")
        title = _log_ui_text(self, 'dialog_995')
        dialog = QDialog(self)
        dialog.setWindowTitle(title)
        dialog.resize(1080, 650)
        # Avoid forcing a very wide window on smaller displays; action buttons
        # are already arranged in separate rows below.
        dialog.setMinimumSize(720, 500)
        layout = QVBoxLayout(dialog)
        summary_label = QLabel()
        layout.addWidget(summary_label)
        filter_row = QHBoxLayout()
        search_label = QLabel(_log_ui_text(self, 'dialog_1006'))
        search_input = QLineEdit()
        search_input.setPlaceholderText(_log_ui_text(self, 'dialog_1008'))
        status_filter = QComboBox()
        for filter_id in ("all", "success", "failed", "unknown", "started", "read_error"):
            status_filter.addItem(
                _log_ui_text(self, "status_filter_" + filter_id),
                filter_id
            )
        issue_filter = QComboBox()
        for filter_id in ("all", "errors", "errors_warnings"):
            issue_filter.addItem(
                _log_ui_text(self, "issue_filter_" + filter_id),
                filter_id
            )
        issue_filter.setToolTip(_log_ui_text(self, 'dialog_1015'))
        filter_row.addWidget(search_label)
        filter_row.addWidget(search_input, 1)
        filter_row.addWidget(status_filter)
        filter_row.addWidget(issue_filter)
        layout.addLayout(filter_row)
        headers = [
            _log_ui_text(self, key)
            for key in (
                "column_file", "column_status", "column_modified",
                "column_size", "column_errors", "column_warnings"
            )
        ]
        table = QTableWidget(0, len(headers), dialog)
        table.setHorizontalHeaderLabels(headers)
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        table.setSelectionMode(QTableWidget.SelectionMode.ExtendedSelection)
        table.setAlternatingRowColors(True)
        table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        for col in range(1, len(headers)):
            table.horizontalHeader().setSectionResizeMode(col, QHeaderView.ResizeMode.ResizeToContents)
        layout.addWidget(table, 1)

        def scan_logs():
            log_dir = getattr(self, "build_log_dir", None) or os.path.join(os.path.dirname(os.path.abspath(__file__)), "build_logs")
            rows = []
            try:
                # Collect file metadata once (rather than calling stat repeatedly during sorting).
                # Limit the overview to the newest 500 logs to keep refreshes predictable.
                candidates = []
                for name in os.listdir(log_dir):
                    if not name.lower().endswith(".log"):
                        continue
                    path = os.path.join(log_dir, name)
                    try:
                        stat = os.stat(path)
                        if os.path.isfile(path):
                            candidates.append((stat.st_mtime, name, stat.st_size))
                    except OSError:
                        # Keep inaccessible entries visible if their metadata can no longer be read.
                        candidates.append((0, name, None))
                candidates.sort(key=lambda entry: entry[0], reverse=True)
                max_log_files = 500
                names = [(name, size) for _, name, size in candidates[:max_log_files]]
                omitted_count = max(0, len(candidates) - len(names))
            except OSError as exc:
                return [], f'''{(_log_ui_text(self, "rest_directory_unreadable"))}: {exc}'''
            error_re = re.compile(r"\b(error:|fatal error:|undefined reference|command not found|failed|failure|make\[[0-9]+\]: \*\*\*)", re.I)
            warning_re = re.compile(r"\bwarning:|\bdeprecated\b", re.I)
            # A per-file cap alone could still read several gigabytes when hundreds
            # of logs exist. Bound the complete refresh as well as each individual log.
            total_scan_budget = 32 * 1024 * 1024
            scanned_bytes = 0
            for name, known_size in names:
                path = os.path.join(log_dir, name)
                try:
                    max_scan_bytes = 8 * 1024 * 1024
                    remaining_budget = max(0, total_scan_budget - scanned_bytes)
                    if remaining_budget == 0:
                        rows.append({"file": name, "path": path,
                                     "status": "Unbekannt (Scan-Limit)" if is_de else "Unknown (scan limit)",
                                     "modified": datetime.fromtimestamp(os.path.getmtime(path)).astimezone().strftime("%Y-%m-%d %H:%M:%S"),
                                     "size": known_size if isinstance(known_size, int) else "",
                                     "errors": "", "warnings": "", "scan_truncated": True,
                                     "scan_limited": True})
                        continue
                    # Counts/status are based on the sampled prefix for oversized files.
                    read_limit = min(max_scan_bytes, remaining_budget)
                    with open(path, "rb") as fh:
                        raw_content = fh.read(read_limit)
                    scanned_bytes += len(raw_content)
                    scan_truncated = (isinstance(known_size, int) and known_size > len(raw_content)) or len(raw_content) == read_limit
                    content = raw_content.decode("utf-8", errors="replace")
                    finished = re.findall(r"SIMPLEBUILD_FINISHED:exit=(-?\d+)", content, re.I)
                    exit_codes = re.findall(r"(?:Exit-Code|exit code):\s*(-?\d+)", content, re.I)
                    if finished:
                        code = finished[-1]
                        status = (("Erfolgreich" if code == "0" else f"Fehlgeschlagen ({code})") if is_de else ("Successful" if code == "0" else f"Failed ({code})"))
                    elif "SIMPLEBUILD_STARTED" in content:
                        status = "Gestartet – Abschluss fehlt" if is_de else "Started – completion missing"
                    elif exit_codes:
                        code = exit_codes[-1]
                        status = (("Erfolgreich" if code == "0" else f"Fehlgeschlagen ({code})") if is_de else ("Successful" if code == "0" else f"Failed ({code})"))
                    else:
                        status = "Unbekannt" if is_de else "Unknown"
                    errors = len(error_re.findall(content))
                    warnings = len(warning_re.findall(content))
                    modified = datetime.fromtimestamp(os.path.getmtime(path)).astimezone().strftime("%Y-%m-%d %H:%M:%S")
                    file_size = known_size if isinstance(known_size, int) else os.path.getsize(path)
                    rows.append({"file": name, "path": path, "status": status, "modified": modified,
                                 "size": file_size, "errors": errors, "warnings": warnings,
                                 "scan_truncated": scan_truncated, "scan_limited": False})
                except OSError:
                    rows.append({"file": name, "path": path, "status": "Lesefehler" if is_de else "Read error",
                                 "modified": "", "size": "", "errors": "", "warnings": ""})
            if omitted_count:
                limit_note = (_log_ui_text(self, "rest_display_limit").format(maximum=max_log_files, omitted=omitted_count))
            else:
                limit_note = None
            return rows, limit_note

        current_rows = []
        all_rows = []
        current_problem = None

        def safe_callback(callback, *args):
            """Keep exceptions in Qt signal callbacks from taking down the GUI."""
            try:
                return callback(*args)
            except Exception as exc:
                try:
                    if 'live_timer' in locals():
                        live_timer.stop()
                except Exception:
                    pass
                try:
                    QMessageBox.warning(
                        dialog,
                        _log_ui_text(self, 'dialog_1131'),
                        (_log_ui_text(self, 'dialog_1132'))
                        + f"{type(exc).__name__}: {exc}",
                    )
                except Exception:
                    pass
                return None

        def render_rows():
            nonlocal current_rows
            # Preserve selected log filenames when filters or a refresh rebuild the table.
            previously_selected = set()
            try:
                for selected_index in table.selectionModel().selectedRows():
                    old_row = selected_index.row()
                    if 0 <= old_row < len(current_rows):
                        previously_selected.add(str(current_rows[old_row].get("file", "")))
            except Exception:
                previously_selected = set()
            query = search_input.text().strip().casefold()
            selected_status = status_filter.currentData()
            visible = []
            for item in all_rows:
                haystack = (
                    str(item["file"]) + " " + str(item["status"]) + " "
                    + str(item["path"]) + " "
                    + _log_display_status(self, item["status"])
                ).casefold()
                status_text = str(item["status"]).casefold()
                if query and query not in haystack:
                    continue
                selected_issue = issue_filter.currentData()
                issue_errors = selected_issue == "errors"
                issue_errors_warnings = selected_issue == "errors_warnings"
                try:
                    error_count = int(item.get("errors", 0) or 0)
                    warning_count = int(item.get("warnings", 0) or 0)
                except (TypeError, ValueError):
                    error_count, warning_count = 0, 0
                if issue_errors and error_count <= 0:
                    continue
                if issue_errors_warnings and error_count <= 0 and warning_count <= 0:
                    continue
                if selected_status != "all":
                    if selected_status == "failed":
                        if not ("fehlgeschlagen" in status_text or "failed" in status_text): continue
                    elif selected_status == "success":
                        if not ("erfolgreich" in status_text or "successful" in status_text): continue
                    elif selected_status == "unknown":
                        if not ("unbekannt" in status_text or "unknown" in status_text): continue
                    elif selected_status == "started":
                        if not ("gestartet" in status_text or "started" in status_text): continue
                    elif selected_status == "read_error":
                        if not ("lesefehler" in status_text or "read error" in status_text): continue
                visible.append(item)
            current_rows = visible
            # Batch table painting to reduce flicker and UI overhead when many logs are shown.
            table.setUpdatesEnabled(False)
            try:
                table.setRowCount(len(current_rows))
                for r, item in enumerate(current_rows):
                    values = [item["file"], _log_display_status(self, item["status"]), item["modified"],
                              (f'{item["size"]:,} B' if isinstance(item["size"], int) else str(item["size"])),
                              str(item["errors"]), str(item["warnings"])]
                    for c, value in enumerate(values):
                        cell = QTableWidgetItem(value)
                        if c == 0:
                            tip = item["path"]
                            if item.get("scan_limited"):
                                tip += (_log_ui_text(self, 'dialog_1198'))
                            elif item.get("scan_truncated"):
                                tip += (_log_ui_text(self, 'dialog_1202'))
                            cell.setToolTip(tip)
                        table.setItem(r, c, cell)
                    if str(item.get("file", "")) in previously_selected:
                        table.selectRow(r)
            finally:
                table.setUpdatesEnabled(True)
            failed = sum("fehl" in str(x["status"]).lower() or "fail" in str(x["status"]).lower() for x in current_rows)
            unknown = sum("unbekannt" in str(x["status"]).lower() or "unknown" in str(x["status"]).lower() for x in current_rows)
            summary = _log_ui_text(self, "display_summary").format(
                visible=len(current_rows),
                total=len(all_rows),
                failed=failed,
                unknown=unknown
            )
            if current_problem:
                summary += " — " + current_problem
            summary_label.setText(summary)

        def refresh():
            nonlocal all_rows, current_problem
            all_rows, current_problem = scan_logs()
            render_rows()

        def preview_log(row, column=0):
            if row < 0 or row >= len(current_rows):
                return
            item = current_rows[row]
            preview = QDialog(dialog)
            preview.setWindowTitle((_log_ui_text(self, 'dialog_1229')) + item["file"])
            preview.resize(900, 600)
            preview_layout = QVBoxLayout(preview)
            path_label = QLabel(item["path"])
            path_label.setWordWrap(True)
            preview_layout.addWidget(path_label)
            text_view = QTextEdit(preview)
            text_view.setReadOnly(True)
            try:
                preview_limit = 8 * 1024 * 1024
                with open(item["path"], "rb") as log_file:
                    raw_preview = log_file.read(preview_limit + 1)
                preview_truncated = len(raw_preview) > preview_limit
                preview_text = raw_preview[:preview_limit].decode("utf-8", errors="replace")
                if preview_truncated:
                    preview_text += (_log_ui_text(self, 'dialog_1244'))
                text_view.setPlainText(preview_text)
            except OSError as exc:
                text_view.setPlainText((_log_ui_text(self, 'dialog_1249')) + str(exc))
            preview_layout.addWidget(text_view, 1)
            close_preview = icon_button('close', _log_ui_text(self, 'dialog_1251'))
            close_preview.clicked.connect(preview.accept)
            preview_layout.addWidget(close_preview)
            preview.exec()

        def compare_selected_logs():
            """Compare exactly two selected logs in a separate, read-only diff window."""
            selected_indexes = sorted({index.row() for index in table.selectionModel().selectedRows()})
            if len(selected_indexes) != 2:
                QMessageBox.information(
                    dialog, _log_ui_text(self, 'dialog_1261'),
                    _log_ui_text(self, 'dialog_1262')
                )
                return
            first, second = (current_rows[i] for i in selected_indexes)
            diff_dialog = QDialog(dialog)
            diff_dialog.setWindowTitle((_log_ui_text(self, 'dialog_1268')) + first["file"] + " ↔ " + second["file"])
            diff_dialog.resize(1000, 680)
            diff_layout = QVBoxLayout(diff_dialog)
            details = QLabel(
                (_log_ui_text(self, "rest_comparison_details").format(first=first["file"], first_status=_log_display_status(self, first["status"]), second=second["file"], second_status=_log_display_status(self, second["status"])))
            )
            details.setWordWrap(True)
            diff_layout.addWidget(details)
            diff_view = QTextEdit(diff_dialog)
            diff_view.setReadOnly(True)
            diff_layout.addWidget(diff_view, 1)
            try:
                import difflib
                max_bytes = 2 * 1024 * 1024
                def read_limited(path):
                    with open(path, "rb") as source:
                        data = source.read(max_bytes + 1)
                    truncated = len(data) > max_bytes
                    data = data[:max_bytes]
                    return data.decode("utf-8", errors="replace").splitlines(), truncated
                first_lines, first_truncated = read_limited(first["path"])
                second_lines, second_truncated = read_limited(second["path"])
                diff_lines = list(difflib.unified_diff(
                    first_lines, second_lines,
                    fromfile=first["file"], tofile=second["file"], lineterm=""
                ))
                if first_truncated or second_truncated:
                    diff_lines.append("")
                    diff_lines.append("[" + (_log_ui_text(self, 'dialog_1297')) + "]")
                if diff_lines:
                    diff_view.setPlainText("\n".join(diff_lines))
                else:
                    diff_view.setPlainText(_log_ui_text(self, 'dialog_1301'))
            except OSError as exc:
                diff_view.setPlainText((_log_ui_text(self, 'dialog_1303')) + str(exc))
            close_diff = icon_button('close', _log_ui_text(self, 'dialog_1304'))
            close_diff.clicked.connect(diff_dialog.accept)
            diff_layout.addWidget(close_diff)
            diff_dialog.exec()

        def export_csv():
            if not current_rows:
                QMessageBox.information(dialog, _log_ui_text(self, 'dialog_1311'),
                                        _log_ui_text(self, 'dialog_1312'))
                return
            path, _ = QFileDialog.getSaveFileName(dialog, _log_ui_text(self, 'dialog_1314'),
                                                  "build_log_history.csv", "CSV (*.csv)")
            if not path:
                return
            try:
                with open(path, "x", newline="", encoding="utf-8-sig") as fh:
                    writer = csv.writer(fh, delimiter=";")
                    writer.writerow(headers + [_log_ui_text(self, "export_path").rstrip(": ")])
                    for item in current_rows:
                        writer.writerow([item["file"], _log_display_status(self, item["status"]), item["modified"], item["size"], item["errors"], item["warnings"], item["path"]])
                QMessageBox.information(dialog, _log_ui_text(self, 'dialog_1324'), path)
            except FileExistsError:
                QMessageBox.warning(dialog, _log_ui_text(self, 'dialog_1326'),
                                    _log_ui_text(self, 'dialog_1327'))
            except OSError as exc:
                QMessageBox.critical(dialog, _log_ui_text(self, 'dialog_1329'), str(exc))

        def export_json():
            """Export the currently filtered build-log rows as UTF-8 JSON, without overwriting files."""
            import json
            if not current_rows:
                QMessageBox.information(
                    dialog, _log_ui_text(self, 'dialog_1336'),
                    _log_ui_text(self, 'dialog_1337')
                )
                return
            default_name = "build_log_history.json"
            target, _ = QFileDialog.getSaveFileName(
                dialog,
                _log_ui_text(self, 'dialog_1343'),
                default_name,
                (_log_ui_text(self, 'dialog_1345'))
            )
            if not target:
                return
            from types import SimpleNamespace
            payload = {
                "format_version": 1,
                "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
                "language": "de" if is_de else "en",
                "filters": {
                    "search": search_input.text().strip(),
                    "status": _log_ui_text(
                        SimpleNamespace(LANG="de" if is_de else "en"),
                        "status_filter_" + status_filter.currentData()
                    ),
                    "issues": _log_ui_text(
                        SimpleNamespace(LANG="de" if is_de else "en"),
                        "issue_filter_" + issue_filter.currentData()
                    ),
                },
                "count": len(current_rows),
                "logs": [
                    {
                        "file": item.get("file", ""),
                        "path": item.get("path", ""),
                        "status": item.get("status", ""),
                        "modified": item.get("modified", ""),
                        "size_bytes": item.get("size", ""),
                        "errors": item.get("errors", ""),
                        "warnings": item.get("warnings", ""),
                    }
                    for item in current_rows
                ],
            }
            try:
                # Exclusive creation prevents accidental overwrite of an existing export.
                with open(target, "x", encoding="utf-8", newline="") as output:
                    json.dump(payload, output, ensure_ascii=False, indent=2)
                    output.write("\n")
                QMessageBox.information(
                    dialog,
                    _log_ui_text(self, 'dialog_1379'),
                    (_log_ui_text(self, 'dialog_1380')) + target,
                )
            except FileExistsError:
                QMessageBox.warning(
                    dialog, _log_ui_text(self, 'dialog_1384'),
                    _log_ui_text(self, 'dialog_1385')
                )
            except OSError as exc:
                QMessageBox.critical(
                    dialog, _log_ui_text(self, 'dialog_1390'),
                    (_log_ui_text(self, 'dialog_1391')) + str(exc)
                )

        def find_duplicate_logs():
            """Find byte-identical logs by SHA-256 without changing any files."""
            import hashlib
            # Group by size first to avoid hashing files that cannot be identical.
            size_groups = {}
            unreadable = []
            for item in all_rows:
                size = item.get("size")
                if not isinstance(size, int):
                    continue
                size_groups.setdefault(size, []).append(item)
            candidates = [group for group in size_groups.values() if len(group) > 1]
            digest_groups = {}
            for group in candidates:
                for item in group:
                    try:
                        digest = hashlib.sha256()
                        with open(item["path"], "rb") as source:
                            for chunk in iter(lambda: source.read(1024 * 1024), b""):
                                digest.update(chunk)
                        digest_groups.setdefault((item["size"], digest.hexdigest()), []).append(item)
                    except OSError as exc:
                        unreadable.append(f"{item['file']}: {exc}")
            duplicates = [group for group in digest_groups.values() if len(group) > 1]
            result_dialog = QDialog(dialog)
            result_dialog.setWindowTitle(_log_ui_text(self, 'dialog_1419'))
            result_dialog.resize(800, 500)
            result_layout = QVBoxLayout(result_dialog)
            result_text = QTextEdit(result_dialog)
            result_text.setReadOnly(True)
            lines = []
            if duplicates:
                for number, group in enumerate(duplicates, 1):
                    lines.append((_log_ui_text(self, "rest_duplicate_group").format(number=number, size=group[0]["size"])))
                    lines.extend("  • " + entry["path"] for entry in group)
                    lines.append("")
            else:
                lines.append(_log_ui_text(self, 'dialog_1432'))
            if unreadable:
                lines.extend(["", _log_ui_text(self, 'dialog_1434'), *unreadable])
            result_text.setPlainText("\n".join(lines))
            result_layout.addWidget(result_text, 1)
            close_result = icon_button('close', _log_ui_text(self, 'dialog_1437'))
            close_result.clicked.connect(result_dialog.accept)
            result_layout.addWidget(close_result)
            result_dialog.exec()

        def show_build_summary():
            """Show a compact read-only health summary for the currently scanned logs."""
            summary_dialog = QDialog(dialog)
            summary_dialog.setWindowTitle(_log_ui_text(self, 'dialog_1445'))
            summary_dialog.resize(760, 520)
            summary_layout = QVBoxLayout(summary_dialog)
            summary_text = QTextEdit(summary_dialog)
            summary_text.setReadOnly(True)
            summary_layout.addWidget(summary_text, 1)

            rows = list(all_rows)
            total = len(rows)
            successful = sum("erfolgreich" in str(x.get("status", "")).casefold() or "successful" in str(x.get("status", "")).casefold() for x in rows)
            failed = sum("fehlgeschlagen" in str(x.get("status", "")).casefold() or "failed" in str(x.get("status", "")).casefold() for x in rows)
            started = sum("gestartet" in str(x.get("status", "")).casefold() or "started" in str(x.get("status", "")).casefold() for x in rows)
            unknown = sum("unbekannt" in str(x.get("status", "")).casefold() or "unknown" in str(x.get("status", "")).casefold() for x in rows)
            unreadable = sum("lesefehler" in str(x.get("status", "")).casefold() or "read error" in str(x.get("status", "")).casefold() for x in rows)
            try:
                errors = sum(int(x.get("errors", 0) or 0) for x in rows)
                warnings = sum(int(x.get("warnings", 0) or 0) for x in rows)
            except (TypeError, ValueError):
                errors = warnings = 0
            resolved = successful + failed
            success_rate = (successful / resolved * 100.0) if resolved else None
            lines = [
                _log_ui_text(self, 'report_2159'),
                "=" * 54,
                (_log_ui_text(self, 'report_2161').format(total=total)),
                (_log_ui_text(self, 'report_2162').format(successful=successful)),
                (_log_ui_text(self, 'report_2163').format(failed=failed)),
                (_log_ui_text(self, 'report_2164').format(started=started)),
                (_log_ui_text(self, 'report_2165').format(unknown=unknown)),
                (_log_ui_text(self, 'report_2166').format(unreadable=unreadable)),
                (_log_ui_text(self, 'report_2167').format(errors=errors)),
                (_log_ui_text(self, 'report_2168').format(warnings=warnings)),
                (_log_ui_text(self, 'report_success_rate').format(success_rate=success_rate)) if success_rate is not None else (_log_ui_text(self, 'report_success_rate_unavailable')),
                "",
                (_log_ui_text(self, 'report_2171')),
            ]
            for item in rows[:10]:
                lines.append(f"• {item.get('modified', '')} | {_log_display_status(self, item.get('status', ''))} | {item.get('file', '')}")
            if not rows:
                lines.append(_log_ui_text(self, 'report_2176'))
            lines.extend(["", (_log_ui_text(self, 'report_2177'))])
            summary_text.setPlainText("\n".join(lines))
            close_summary = icon_button('close', _log_ui_text(self, 'report_2179'))
            close_summary.clicked.connect(summary_dialog.accept)
            summary_layout.addWidget(close_summary)
            summary_dialog.exec()

        def check_log_integrity():
            """Perform read-only sanity checks on available log files."""
            result_dialog = QDialog(dialog)
            result_dialog.setWindowTitle(_log_ui_text(self, 'report_2187'))
            result_dialog.resize(900, 560)
            result_layout = QVBoxLayout(result_dialog)
            result_text = QTextEdit(result_dialog)
            result_text.setReadOnly(True)
            result_layout.addWidget(result_text, 1)
            findings = []
            checked = 0
            max_files = 500
            max_bytes = 8 * 1024 * 1024
            for item in all_rows[:max_files]:
                path = item.get("path", "")
                name = item.get("file", os.path.basename(path))
                issues = []
                try:
                    size = os.path.getsize(path)
                    if size == 0:
                        issues.append(_log_ui_text(self, 'report_2204'))
                    if size > max_bytes:
                        issues.append((_log_ui_text(self, 'report_2206').format(size=size)))
                    with open(path, "rb") as fh:
                        data = fh.read(max_bytes + 1)
                    truncated = len(data) > max_bytes
                    data = data[:max_bytes]
                    if data:
                        if not data.endswith((b"\n", b"\r")) and not truncated:
                            issues.append(_log_ui_text(self, 'report_2214'))
                        decoded = data.decode("utf-8", errors="replace")
                        if "\ufffd" in decoded:
                            issues.append(_log_ui_text(self, 'report_2217'))
                        if "SIMPLEBUILD_STARTED" in decoded and not re.search(r"SIMPLEBUILD_FINISHED:exit=-?\d+", decoded, re.I):
                            issues.append(_log_ui_text(self, 'report_2220'))
                        if truncated:
                            issues.append(_log_ui_text(self, 'report_2223'))
                    checked += 1
                except OSError as exc:
                    issues.append((_log_ui_text(self, 'report_2226')) + str(exc))
                if issues:
                    findings.append(name + "\n  " + "\n  ".join(issues) + "\n  " + path)
            if len(all_rows) > max_files:
                findings.append((_log_ui_text(self, 'report_2230').format(max_files=max_files)))
            header = (_log_ui_text(self, 'report_2232').format(checked=checked, finding_count=len(findings)))
            if findings:
                result_text.setPlainText(header + "\n\n".join(findings))
            else:
                result_text.setPlainText(header + (_log_ui_text(self, 'report_2237')))
            close_result = icon_button('close', _log_ui_text(self, 'report_2239'))
            close_result.clicked.connect(result_dialog.accept)
            result_layout.addWidget(close_result)
            result_dialog.exec()

        # Arrange actions in compact, grouped rows instead of one very wide toolbar.
        action_area = QVBoxLayout()
        action_row1 = QHBoxLayout()
        action_row2 = QHBoxLayout()
        action_row3 = QHBoxLayout()
        refresh_button = icon_button('refresh', _log_ui_text(self, 'findings_refresh'))
        refresh_button.setToolTip(_log_ui_text(self, 'findings_refresh_tip'))
        refresh_button.clicked.connect(lambda: safe_callback(refresh))
        search_input.textChanged.connect(lambda _text: safe_callback(render_rows))
        status_filter.currentIndexChanged.connect(lambda _index: safe_callback(render_rows))
        issue_filter.currentIndexChanged.connect(lambda _index: safe_callback(render_rows))
        table.cellDoubleClicked.connect(lambda row, column: safe_callback(preview_log, row, column))
        open_selected_button = icon_button('open', _log_ui_text(self, 'findings_open_selected'))
        open_selected_button.setToolTip(_log_ui_text(self, 'findings_open_selected_tip'))
        def open_selected_log():
            row = table.currentRow()
            if row >= 0:
                preview_log(row, 0)
            else:
                QMessageBox.information(dialog, _log_ui_text(self, 'dialog_1261'),
                                        _log_ui_text(self, 'findings_select_first'))
        open_selected_button.clicked.connect(lambda: safe_callback(open_selected_log))

        def show_log_findings():
            """Show numbered error/warning lines from the selected log without modifying it."""
            row = table.currentRow()
            if row < 0 or row >= len(current_rows):
                QMessageBox.information(
                    dialog, _log_ui_text(self, 'dialog_1261'),
                    _log_ui_text(self, 'findings_select_first')
                )
                return
            item = current_rows[row]
            findings_dialog = QDialog(dialog)
            findings_dialog.setWindowTitle((_log_ui_text(self, 'findings_findings_title')) + item["file"])
            findings_dialog.resize(900, 560)
            findings_layout = QVBoxLayout(findings_dialog)
            findings_path = QLabel(item["path"])
            findings_path.setWordWrap(True)
            findings_layout.addWidget(findings_path)
            findings_text = QTextEdit(findings_dialog)
            findings_text.setReadOnly(True)
            findings_layout.addWidget(findings_text, 1)
            try:
                finding_re = re.compile(
                    r"error:|fatal error:|undefined reference|command not found|\bfailed\b|\bfailure\b|make\[[0-9]+\]: \*\*\*|\bwarning:|\bdeprecated\b",
                    re.I,
                )
                matches = []
                with open(item["path"], "r", encoding="utf-8", errors="replace") as log_file:
                    for line_number, line in enumerate(log_file, 1):
                        if finding_re.search(line):
                            matches.append(f"{line_number}: {line.rstrip()}" )
                            if len(matches) >= 500:
                                matches.append(_log_ui_text(self, 'findings_findings_omitted'))
                                break
                if matches:
                    findings_text.setPlainText("\n".join(matches))
                else:
                    findings_text.setPlainText(_log_ui_text(self, 'findings_findings_empty'))
            except OSError as exc:
                findings_text.setPlainText((_log_ui_text(self, 'dialog_1249')) + str(exc))
            close_findings = icon_button('close', _log_ui_text(self, 'dialog_1251'))
            close_findings.clicked.connect(findings_dialog.accept)
            findings_layout.addWidget(close_findings)
            findings_dialog.exec()

        def save_log_analysis_report():
            """Export a self-contained, read-only analysis report for the selected log."""
            row = table.currentRow()
            if row < 0 or row >= len(current_rows):
                QMessageBox.information(
                    dialog, _log_ui_text(self, 'dialog_1261'),
                    _log_ui_text(self, 'findings_select_first')
                )
                return
            item = current_rows[row]
            default_name = os.path.splitext(os.path.basename(item["file"]))[0] + "_analysis.txt"
            target, _ = QFileDialog.getSaveFileName(
                dialog,
                _log_ui_text(self, 'export_analysis_save'),
                default_name,
                (_log_ui_text(self, 'export_text_file'))
            )
            if not target:
                return
            finding_re = re.compile(
                r"error:|fatal error:|undefined reference|command not found|\bfailed\b|\bfailure\b|make\[[0-9]+\]: \*\*\*|\bwarning:|\bdeprecated\b",
                re.I,
            )
            matches = []
            try:
                with open(item["path"], "r", encoding="utf-8", errors="replace") as log_file:
                    for line_number, line in enumerate(log_file, 1):
                        if finding_re.search(line):
                            matches.append(f"{line_number}: {line.rstrip()}")
                            if len(matches) >= 500:
                                matches.append(_log_ui_text(self, 'findings_findings_omitted'))
                                break
                report_lines = [
                    _log_ui_text(self, 'export_analysis_heading'),
                    "=" * 72,
                    (_log_ui_text(self, 'export_file')) + str(item["file"]),
                    (_log_ui_text(self, 'export_path')) + str(item["path"]),
                    (_log_ui_text(self, 'export_status')) + _log_display_status(self, item["status"]),
                    (_log_ui_text(self, 'export_modified')) + str(item["modified"]),
                    (_log_ui_text(self, 'export_size')) + str(item["size"]),
                    (_log_ui_text(self, 'export_error_matches')) + str(item["errors"]),
                    (_log_ui_text(self, 'export_warning_matches')) + str(item["warnings"]),
                    (_log_ui_text(self, 'export_created')) + datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %Z"),
                    "",
                    (_log_ui_text(self, 'export_findings')),
                    "-" * 72,
                    *(matches or ([_log_ui_text(self, 'export_no_matches')])),
                ]
                # Exclusive creation prevents accidentally overwriting an existing report.
                with open(target, "x", encoding="utf-8-sig", newline="") as report_file:
                    report_file.write("\n".join(report_lines) + "\n")
                QMessageBox.information(
                    dialog, _log_ui_text(self, 'export_saved'),
                    (_log_ui_text(self, 'export_analysis_saved')) + target
                )
            except FileExistsError:
                QMessageBox.warning(
                    dialog, _log_ui_text(self, 'dialog_1384'),
                    _log_ui_text(self, 'dialog_1385')
                )
            except OSError as exc:
                QMessageBox.critical(
                    dialog, _log_ui_text(self, 'dialog_1390'),
                    (_log_ui_text(self, 'export_analysis_failed')) + str(exc)
                )

        def export_filtered_error_digest():
            """Export a compact read-only digest for the currently filtered logs."""
            rows = list(current_rows[:100])
            if not rows:
                QMessageBox.information(
                    dialog, _log_ui_text(self, 'export_no_logs'),
                    _log_ui_text(self, 'export_empty_selection')
                )
                return
            target, _ = QFileDialog.getSaveFileName(
                dialog,
                _log_ui_text(self, 'export_digest_save'),
                "build_error_digest.txt",
                (_log_ui_text(self, 'export_text_file'))
            )
            if not target:
                return
            finding_re = re.compile(
                r"error:|fatal error:|undefined reference|command not found|\bfailed\b|\bfailure\b|make\[[0-9]+\]: \*\*\*|\bwarning:|\bdeprecated\b",
                re.I,
            )
            report = [
                _log_ui_text(self, 'export_digest_heading'),
                "=" * 72,
                (_log_ui_text(self, 'export_filtered_logs')) + str(len(rows)),
                (_log_ui_text(self, 'export_generated')) + datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %Z"),
                (_log_ui_text(self, 'export_digest_note')),
                "",
            ]
            for index, item in enumerate(rows, 1):
                report.extend([
                    f"[{index}] {item.get('file', '')}",
                    (_log_ui_text(self, 'export_path')) + str(item.get("path", "")),
                    (_log_ui_text(self, 'export_status')) + _log_display_status(self, item.get("status", "")),
                    (_log_ui_text(self, 'export_errors')) + str(item.get("errors", "")) + " | " + (_log_ui_text(self, 'export_warnings')) + str(item.get("warnings", "")),
                ])
                matched = []
                try:
                    with open(item["path"], "r", encoding="utf-8", errors="replace") as log_file:
                        for line_number, line in enumerate(log_file, 1):
                            if finding_re.search(line):
                                matched.append(f"  {line_number}: {line.rstrip()}")
                                if len(matched) >= 50:
                                    matched.append('  ' + _log_ui_text(self, 'findings_findings_omitted'))
                                    break
                except (OSError, KeyError) as exc:
                    matched.append((_log_ui_text(self, 'export_unreadable')) + str(exc))
                report.extend(matched or ([_log_ui_text(self, 'export_no_findings')]))
                report.append("")
            try:
                # Exclusive creation avoids overwriting an existing report.
                with open(target, "x", encoding="utf-8-sig", newline="") as output:
                    output.write("\n".join(report) + "\n")
                QMessageBox.information(
                    dialog, _log_ui_text(self, 'export_export_complete'),
                    (_log_ui_text(self, 'export_digest_saved')) + target
                )
            except FileExistsError:
                QMessageBox.warning(
                    dialog, _log_ui_text(self, 'dialog_1384'),
                    _log_ui_text(self, 'dialog_1385')
                )
            except OSError as exc:
                QMessageBox.critical(
                    dialog, _log_ui_text(self, 'dialog_1390'),
                    (_log_ui_text(self, 'export_digest_failed')) + str(exc)
                )

        summary_button = icon_button('file', _log_ui_text(self, 'ui_1429'))
        summary_button.setToolTip(_log_ui_text(self, 'ui_1430'))
        summary_button.clicked.connect(lambda: safe_callback(show_build_summary))
        integrity_button = icon_button('check', _log_ui_text(self, 'ui_1432'))
        integrity_button.setToolTip(_log_ui_text(self, 'ui_1433'))
        integrity_button.clicked.connect(lambda: safe_callback(check_log_integrity))
        duplicates_button = icon_button('copy', _log_ui_text(self, 'ui_1435'))
        duplicates_button.setToolTip(_log_ui_text(self, 'ui_1436'))
        duplicates_button.clicked.connect(lambda: safe_callback(find_duplicate_logs))
        compare_button = icon_button('compare', _log_ui_text(self, 'ui_1438'))
        compare_button.setToolTip(_log_ui_text(self, 'ui_1439'))
        compare_button.clicked.connect(lambda: safe_callback(compare_selected_logs))
        findings_button = icon_button('search', _log_ui_text(self, 'ui_1441'))
        findings_button.setToolTip(_log_ui_text(self, 'ui_1442'))
        findings_button.clicked.connect(lambda: safe_callback(show_log_findings))
        report_button = icon_button('file', _log_ui_text(self, 'ui_1444'))
        report_button.setToolTip(_log_ui_text(self, 'ui_1445'))
        report_button.clicked.connect(lambda: safe_callback(save_log_analysis_report))
        digest_button = icon_button('file', _log_ui_text(self, 'ui_1447'))
        digest_button.setToolTip(_log_ui_text(self, 'ui_1448'))
        digest_button.clicked.connect(lambda: safe_callback(export_filtered_error_digest))
        live_button = icon_button('terminal', _log_ui_text(self, 'ui_1450'))
        live_button.setToolTip(_log_ui_text(self, 'ui_1451'))
        live_timer = QTimer(dialog)
        live_timer.setInterval(10000)
        live_timer.timeout.connect(lambda: safe_callback(refresh))
        live_enabled = {"value": False}
        def toggle_live_refresh():
            live_enabled["value"] = not live_enabled["value"]
            if live_enabled["value"]:
                live_timer.start()
            else:
                live_timer.stop()
            live_button.setText(_log_ui_text(self, 'live_on' if live_enabled['value'] else 'live_off'))
        live_button.clicked.connect(lambda: safe_callback(toggle_live_refresh))
        export_button = icon_button('download', _log_ui_text(self, 'ui_1465'))
        export_button.setToolTip(_log_ui_text(self, 'ui_1466'))
        export_button.clicked.connect(lambda: safe_callback(export_csv))
        json_export_button = icon_button('download', _log_ui_text(self, 'ui_1468'))
        json_export_button.setToolTip(
            _log_ui_text(self, 'ui_1470')
        )
        json_export_button.clicked.connect(lambda: safe_callback(export_json))
        close_button = icon_button('close', _log_ui_text(self, 'ui_1475'))
        close_button.setToolTip(_log_ui_text(self, 'ui_1476'))
        close_button.clicked.connect(dialog.accept)
        dialog.finished.connect(live_timer.stop)
        # Keyboard shortcuts speed up navigation without adding more toolbar buttons.
        try:
            from PyQt6.QtGui import QKeySequence, QShortcut
            refresh_shortcut = QShortcut(QKeySequence("F5"), dialog)
            refresh_shortcut.activated.connect(lambda: safe_callback(refresh))
            find_shortcut = QShortcut(QKeySequence("Ctrl+F"), dialog)
            find_shortcut.activated.connect(search_input.setFocus)
            open_shortcut = QShortcut(QKeySequence("Return"), table)
            open_shortcut.activated.connect(lambda: safe_callback(open_selected_log))
            copy_path_shortcut = QShortcut(QKeySequence("Ctrl+C"), table)
            def copy_selected_log_paths():
                selected = sorted({index.row() for index in table.selectionModel().selectedRows()})
                if not selected:
                    row = table.currentRow()
                    selected = [row] if 0 <= row < len(current_rows) else []
                paths = [str(current_rows[index].get("path", "")) for index in selected
                         if 0 <= index < len(current_rows)]
                if paths:
                    QApplication.clipboard().setText("\n".join(paths))
            copy_path_shortcut.activated.connect(lambda: safe_callback(copy_selected_log_paths))
            table.setToolTip((_log_ui_text(self, 'ui_1499')))
        except Exception:
            pass
        for button in (refresh_button, open_selected_button, compare_button, summary_button):
            button.setMinimumWidth(105)
            button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            action_row1.addWidget(button, 1)
        for button in (integrity_button, duplicates_button, findings_button, report_button):
            button.setMinimumWidth(105)
            button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            action_row2.addWidget(button, 1)
        for button in (digest_button, live_button, export_button, json_export_button, close_button):
            button.setMinimumWidth(105)
            button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            action_row3.addWidget(button, 1)
        action_area.addLayout(action_row1)
        action_area.addLayout(action_row2)
        action_area.addLayout(action_row3)
        layout.addLayout(action_area)
        safe_callback(refresh)
        try:
            dialog.exec()
        except Exception as exc:
            QMessageBox.critical(self, _log_ui_text(self, 'event_error_title'),
                                 (_log_ui_text(self, 'event_history_stopped')) + f"{type(exc).__name__}: {exc}")
        finally:
            live_timer.stop()

    def open_event_history_viewer(self):
        """Zeigt gespeicherte Warnungen, Fehler und Erfolgsmeldungen an."""
        import json
        from pathlib import Path
        from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                                     QLineEdit, QComboBox, QPlainTextEdit,
                                     QPushButton, QFileDialog, QMessageBox)
        is_de = str(getattr(self, "LANG", "de")).lower().startswith("de")
        dialog = QDialog(self)
        dialog.setWindowTitle(_log_ui_text(self, 'ui_1538'))
        dialog.resize(850, 560)
        dialog.setMinimumSize(600, 380)
        layout = QVBoxLayout(dialog)
        filters = QHBoxLayout()
        filters.addWidget(QLabel(_log_ui_text(self, 'ui_1543')))
        level = QComboBox()
        level.addItem(_log_ui_text(self, 'ui_1545'), "all")
        level.addItem(_log_ui_text(self, 'ui_1546'), "error")
        level.addItem(_log_ui_text(self, 'ui_1547'), "warning")
        level.addItem(_log_ui_text(self, 'ui_1548'), "success")
        filters.addWidget(level)
        search = QLineEdit()
        search.setPlaceholderText(_log_ui_text(self, 'ui_1551'))
        filters.addWidget(search, 1)
        layout.addLayout(filters)
        output = QPlainTextEdit()
        output.setReadOnly(True)
        output.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        layout.addWidget(output, 1)
        status = QLabel()
        layout.addWidget(status)
        from paths import APP_PATHS
        event_dir = APP_PATHS.log_dir / "event_history"
        files = [event_dir / "events.previous.jsonl", event_dir / "events.jsonl"]
        records = []
        for file_path in files:
            try:
                with file_path.open("r", encoding="utf-8") as handle:
                    for line in handle:
                        try:
                            item = json.loads(line)
                            if isinstance(item, dict):
                                records.append(item)
                        except (json.JSONDecodeError, TypeError):
                            continue
            except OSError:
                continue
        records.sort(key=lambda item: str(item.get("timestamp", "")), reverse=True)
        visible_text = []
        def refresh_events(*_):
            selected = level.currentData()
            needle = search.text().strip().casefold()
            visible_text.clear()
            for item in records:
                item_level = str(item.get("level", "info")).lower()
                message = str(item.get("message", ""))
                timestamp = str(item.get("timestamp", ""))
                if selected != "all" and item_level != selected:
                    continue
                if needle and needle not in (timestamp + " " + message).casefold():
                    continue
                visible_text.append(f"[{timestamp}] [{item_level.upper()}] {message}")
            output.setPlainText("\n".join(visible_text))
            status.setText((_log_ui_text(self, 'event_count').format(visible=len(visible_text), total=len(records))))
        level.currentIndexChanged.connect(refresh_events)
        search.textChanged.connect(refresh_events)
        buttons = QHBoxLayout()
        export_button = icon_button('download', _log_ui_text(self, 'ui_1596'))
        close_button = icon_button('close', _log_ui_text(self, 'ui_1597'))
        def export_events():
            path, _ = QFileDialog.getSaveFileName(dialog,
                _log_ui_text(self, 'ui_1600'),
                _log_ui_text(self, 'event_filename'), "Text (*.txt)")
            if not path:
                return
            try:
                with open(path, "x", encoding="utf-8") as handle:
                    handle.write("\n".join(visible_text))
            except FileExistsError:
                QMessageBox.warning(dialog, _log_ui_text(self, 'dialog_1384'),
                                    _log_ui_text(self, 'event_file_exists'))
            except OSError as exc:
                QMessageBox.warning(dialog, _log_ui_text(self, 'dialog_1390'), str(exc))
        export_button.clicked.connect(export_events)
        close_button.clicked.connect(dialog.accept)
        buttons.addWidget(export_button)
        buttons.addStretch(1)
        buttons.addWidget(close_button)
        layout.addLayout(buttons)
        refresh_events()
        dialog.exec()

    def open_diagnostics_dialog(self):
        """Read-only system/tool/build-log diagnostics; never starts or cancels builds."""
        import json
        import os
        import platform
        import shutil
        from datetime import datetime
        from PyQt6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTextEdit, QFileDialog, QMessageBox

        is_de = str(getattr(self, "LANG", LANG)).lower().startswith("de")
        dialog = QDialog(self)
        dialog.setWindowTitle(_log_ui_text(self, 'ui_1632'))
        dialog.resize(900, 620)
        layout = QVBoxLayout(dialog)
        intro = QLabel(
            _log_ui_text(self, 'ui_1636')
        )
        intro.setWordWrap(True)
        layout.addWidget(intro)
        summary = QLabel(_log_ui_text(self, 'ui_1642'))
        summary.setWordWrap(True)
        summary.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        summary.setStyleSheet("QLabel { padding: 8px; border: 1px solid palette(mid); border-radius: 4px; }")
        layout.addWidget(summary)
        output = QTextEdit()
        output.setReadOnly(True)
        output.setFont(QFont("Consolas", 10))
        layout.addWidget(output, 1)

        def collect_report():
            report = {"created_at": datetime.now().astimezone().isoformat(), "system": {}, "tools": {}, "build_logs": [], "process_monitor": {}}
            windows_tools = {
                "git": shutil.which("git"),
                "bash": shutil.which("bash"),
                "wsl": shutil.which("wsl") or shutil.which("wsl.exe"),
                "python": shutil.which("python") or shutil.which("python3"),
            }
            wsl_tools = {name: None for name in ("make", "gcc", "g++", "clang")}
            wsl_error = None
            wsl_launcher = windows_tools["wsl"]

            if wsl_launcher:
                try:
                    import subprocess
                    check_script = (
                        'for tool in make gcc g++ clang; do '
                        'printf "%s=" "$tool"; '
                        'command -v "$tool" 2>/dev/null || true; '
                        'done'
                    )
                    result = subprocess.run(
                        [wsl_launcher, "--exec", "bash", "-lc", check_script],
                        capture_output=True, text=True, timeout=15
                    )
                    for line in result.stdout.splitlines():
                        name, separator, path = line.partition("=")
                        if separator and name in wsl_tools and path.strip():
                            wsl_tools[name] = path.strip()
                    if result.returncode != 0:
                        wsl_error = result.stderr.strip() or f"WSL exit code: {result.returncode}"
                except Exception as exc:
                    wsl_error = f"{type(exc).__name__}: {exc}"
            else:
                wsl_error = "WSL launcher not found"

            tool_paths = {**windows_tools, **wsl_tools}
            missing_windows = [name for name, value in windows_tools.items() if not value]
            missing_wsl = [name for name, value in wsl_tools.items() if not value]

            report["system"] = {
                "platform": display_platform(),
                "system": platform.system(),
                "release": display_release(),
                "python": sys.version,
                "executable": sys.executable,
                "cwd": os.getcwd(),
                "windows_tools": windows_tools,
                "wsl_tools": wsl_tools,
                "wsl_error": wsl_error,
                "tools_on_path": tool_paths,
                "available_tool_count": sum(bool(value) for value in tool_paths.values()),
                "missing_windows_tools": missing_windows,
                "missing_wsl_tools": missing_wsl,
                "missing_common_tools": (
                    [f"Windows/{name}" for name in missing_windows]
                    + [f"WSL/{name}" for name in missing_wsl]
                ),
            }
            # Read-only process snapshot. A compiler process alone is only an indicator,
            # not proof that it belongs to this application or one of its builds.
            process_candidates = []
            process_errors = []
            process_keywords = ("make", "gcc", "g++", "cc1", "clang", "cmake", "ninja", "ld", "simplebuild", "build.sh", "arm-linux")
            try:
                import psutil  # Optional dependency; never install it automatically.
                for proc in psutil.process_iter(["pid", "name", "exe"]):
                    try:
                        name = str(proc.info.get("name") or "")
                        exe = str(proc.info.get("exe") or "")
                        haystack = (name + " " + exe).lower()
                        if any(keyword in haystack for keyword in process_keywords):
                            process_candidates.append({"pid": proc.info.get("pid"), "name": name, "executable": exe})
                    except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                        continue
            except ImportError:
                # Standard-library fallback, keeping only matching process rows.
                try:
                    if platform.system().lower() == "windows":
                        result = subprocess.run(["tasklist", "/FO", "CSV", "/NH"], capture_output=True, text=True, timeout=5, check=False)
                        import csv
                        import io
                        for row in csv.reader(io.StringIO(result.stdout or "")):
                            if len(row) >= 2 and any(k in row[0].lower() for k in process_keywords):
                                process_candidates.append({"pid": row[1], "name": row[0], "executable": ""})
                        if result.returncode and not result.stdout:
                            process_errors.append((result.stderr or "tasklist failed")[:300])
                    else:
                        result = subprocess.run(["ps", "-eo", "pid=,comm="], capture_output=True, text=True, timeout=5, check=False)
                        for line in (result.stdout or "").splitlines():
                            parts = line.strip().split(None, 1)
                            if len(parts) == 2 and any(k in parts[1].lower() for k in process_keywords):
                                process_candidates.append({"pid": parts[0], "name": parts[1], "executable": ""})
                        if result.returncode and not result.stdout:
                            process_errors.append((result.stderr or "ps failed")[:300])
                except (OSError, subprocess.SubprocessError) as exc:
                    process_errors.append(str(exc)[:300])
            # Track workers owned by this GUI separately from system-wide process matches.
            tracked_workers = []
            worker_attributes = (
                ("s3_install_worker", _log_ui_text(self, 'diag_s3_install')),
                ("s3_worker", _log_ui_text(self, 'diag_s3_build')),
                ("ncam_worker", _log_ui_text(self, 'diag_ncam_install')),
                ("ncam_update_worker", _log_ui_text(self, 'diag_ncam_update')),
            )
            for attr_name, display_name in worker_attributes:
                worker = getattr(self, attr_name, None)
                if worker is None:
                    continue
                try:
                    running = bool(worker.isRunning()) if callable(getattr(worker, "isRunning", None)) else False
                    finished = bool(worker.isFinished()) if callable(getattr(worker, "isFinished", None)) else not running
                    tracked_workers.append({
                        "name": display_name,
                        "state": "RUNNING" if running else "FINISHED" if finished else "NOT RUNNING / UNKNOWN",
                    })
                except RuntimeError as exc:
                    tracked_workers.append({"name": display_name, "state": "STATUS UNKNOWN", "detail": str(exc)[:200]})

            if any(item.get("state") == "RUNNING" for item in tracked_workers):
                overall_status = _log_ui_text(self, 'diag_worker_running')
            elif process_errors and not process_candidates:
                overall_status = _log_ui_text(self, 'diag_status_unknown')
            elif process_candidates:
                overall_status = _log_ui_text(self, 'diag_process_candidates')
            else:
                overall_status = _log_ui_text(self, 'diag_no_worker')

            report["process_monitor"] = {
                "status": overall_status,
                "tracked_gui_workers": tracked_workers,
                "confidence": _log_ui_text(self, 'diag_confidence'),
                "system_process_candidates": process_candidates[:100],
                "truncated": len(process_candidates) > 100,
                "errors": process_errors,
            }

            # Inspect only directories already present. Do not clone, fetch, checkout or modify Git.
            candidate_roots = []
            for value in (os.environ.get("SIMPLEBUILD_DIR"), r"C:\Simplebuild", os.path.dirname(os.path.abspath(__file__))):
                if value and value not in candidate_roots:
                    candidate_roots.append(value)
            for tool in ("s3_gorgone", "s3_speedy005", "s4", "ncam"):
                matches = []
                for root in candidate_roots:
                    for candidate in (os.path.join(root, tool), root if os.path.basename(root).lower() == tool.lower() else None):
                        if candidate and os.path.isdir(candidate):
                            matches.append({"path": candidate, "git_dir": os.path.exists(os.path.join(candidate, ".git"))})
                report["tools"][tool] = {"found": bool(matches), "locations": matches}
            log_dir = getattr(self, "build_log_dir", None) or os.path.join(os.path.dirname(os.path.abspath(__file__)), "build_logs")
            report["log_directory"] = log_dir
            # Actionable hints are advisory only; diagnostics never modify the system.
            recommendations = []
            missing_tools = [name for name, value in tool_paths.items() if value is None]
            if "git" in missing_tools:
                recommendations.append({
                    "severity": "warning",
                    "code": "GIT_NOT_FOUND",
                    "message": _log_ui_text(self, 'diag_git_missing'),
                })
            if not any(os.path.isdir(os.path.join(root, name)) for root in candidate_roots for name in ("s3_gorgone", "s3_speedy005", "s4", "ncam")):
                recommendations.append({
                    "severity": "warning",
                    "code": "PROJECT_DIRS_NOT_FOUND",
                    "message": _log_ui_text(self, 'diag_projects_missing'),
                })
            if not os.path.isdir(log_dir):
                recommendations.append({
                    "severity": "info",
                    "code": "LOG_DIR_MISSING",
                    "message": _log_ui_text(self, 'diag_log_dir_missing'),
                })
            failed_logs = [item.get("name", "") for item in report.get("build_logs", []) if "FAILED" in str(item.get("status", "")).upper() or "FEHLGESCHLAGEN" in str(item.get("status", "")).upper() or "ERROR" in str(item.get("status", "")).upper() or "FEHLER" in str(item.get("status", "")).upper()]
            if failed_logs:
                recommendations.append({
                    "severity": "warning",
                    "code": "BUILD_LOG_ERRORS",
                    "message": (_log_ui_text(self, 'diag_review_errors')) + ", ".join(failed_logs[:8]),
                })
            report["recommendations"] = recommendations
            try:
                for name in sorted(os.listdir(log_dir), key=lambda n: os.path.getmtime(os.path.join(log_dir, n)) if os.path.isfile(os.path.join(log_dir, n)) else 0, reverse=True):
                    path = os.path.join(log_dir, name)
                    if not os.path.isfile(path) or not name.lower().endswith(".log"):
                        continue
                    status = "UNKNOWN" if not is_de else "UNBEKANNT"
                    try:
                        # Read only the tail of large logs: diagnostics should stay
                        # responsive even when a build log is several hundred MB.
                        max_scan_bytes = 1024 * 1024
                        with open(path, "rb") as f:
                            f.seek(0, os.SEEK_END)
                            file_size = f.tell()
                            scan_size = min(file_size, max_scan_bytes)
                            f.seek(-scan_size, os.SEEK_END)
                            content = f.read(scan_size).decode("utf-8", errors="replace")
                        log_truncated_for_scan = file_size > max_scan_bytes
                        if "SIMPLEBUILD_FINISHED:exit=0" in content:
                            status = "SUCCESS (marker)" if not is_de else "ERFOLGREICH (Marker)"
                        elif "SIMPLEBUILD_FINISHED:exit=" in content:
                            status = "FAILED (marker)" if not is_de else "FEHLGESCHLAGEN (Marker)"
                        elif "SIMPLEBUILD_STARTED" in content:
                            status = "STARTED, completion marker missing" if not is_de else "GESTARTET, Abschlussmarker fehlt"
                        elif any(x in content.lower() for x in ("fatal error:", "undefined reference", "command not found", "make: ***")):
                            status = "ERROR INDICATORS FOUND" if not is_de else "FEHLERHINWEISE gefunden"
                        report["build_logs"].append({"name": name, "path": path, "status": status, "bytes": file_size, "scan_bytes": scan_size, "scan_truncated": log_truncated_for_scan, "modified": datetime.fromtimestamp(os.path.getmtime(path)).astimezone().isoformat()})
                    except OSError as exc:
                        report["build_logs"].append({"name": name, "path": path, "status": "READ ERROR" if not is_de else "LESEFEHLER", "error": str(exc)})
            except OSError as exc:
                report["log_scan_error"] = str(exc)
            return report

        def refresh():
            # A failed optional probe must not close the diagnostics window.
            try:
                report = collect_report()
            except Exception as exc:
                error_text = f"{type(exc).__name__}: {exc}"
                summary.setText(
                    (_log_ui_text(self, 'diag_summary_incomplete'))
                )
                output.setPlainText(error_text)
                return {"created_at": datetime.now().astimezone().isoformat(),
                        "diagnostic_error": error_text, "recommendations": []}
            system = report.get("system", {})
            missing = system.get("missing_common_tools", [])
            repos = report.get("tools", {})
            found_repos = [name for name, data in repos.items() if data.get("found")]
            logs = report.get("build_logs", [])
            running = [item.get("name", "worker") for item in report.get("process_monitor", {}).get("tracked_gui_workers", []) if item.get("state") == "RUNNING"]
            summary_lines = [
                f"Windows: {len(system.get('windows_tools', {})) - len(system.get('missing_windows_tools', []))}/4 | WSL: {len(system.get('wsl_tools', {})) - len(system.get('missing_wsl_tools', []))}/4",
                _log_ui_text(self, "diag_summary_windows").format(items=", ".join(system.get("missing_windows_tools", [])) or _log_ui_text(self, "diag_summary_none")),
                _log_ui_text(self, "diag_summary_wsl").format(items=", ".join(system.get("missing_wsl_tools", [])) or _log_ui_text(self, "diag_summary_none")),
                _log_ui_text(self, "diag_summary_repos").format(items=", ".join(found_repos) if found_repos else _log_ui_text(self, "diag_summary_no_repos")),
                _log_ui_text(self, "diag_summary_logs").format(count=len(logs)),
                _log_ui_text(self, "diag_summary_workers").format(items=", ".join(running) if running else _log_ui_text(self, "diag_summary_no_workers")),
                _log_ui_text(self, "diag_summary_recommendations").format(items=str(len(report.get("recommendations", []))) if report.get("recommendations") else _log_ui_text(self, "diag_summary_no_recommendations")),
            ]
            summary.setText("\n".join(summary_lines))
            output.setPlainText(json.dumps(_log_diagnostic_display_report(self, report), ensure_ascii=False, indent=2))
            return report

        def save_report():
            try:
                report = collect_report()
            except Exception as exc:
                QMessageBox.warning(
                    dialog, _log_ui_text(self, 'diag_save_error_title'),
                    (_log_ui_text(self, 'diag_save_error_detail')) + f"{type(exc).__name__}: {exc}"
                )
                return
            suggested = f"simplebuild_diagnose_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            path, _ = QFileDialog.getSaveFileName(dialog, _log_ui_text(self, 'ui_1918'), suggested, "JSON (*.json)")
            if not path:
                return
            try:
                # Exclusive create avoids overwriting an existing report.
                with open(path, "x", encoding="utf-8") as handle:
                    json.dump(report, handle, ensure_ascii=False, indent=2)
                QMessageBox.information(dialog, _log_ui_text(self, 'diag_saved'), path)
            except FileExistsError:
                QMessageBox.warning(dialog, _log_ui_text(self, 'dialog_1326'), _log_ui_text(self, 'diag_file_exists_detail'))
            except OSError as exc:
                QMessageBox.critical(dialog, _log_ui_text(self, 'event_error_title'), str(exc))

        buttons = QHBoxLayout()
        refresh_button = icon_button('refresh', _log_ui_text(self, 'ui_1932'))
        refresh_button.setToolTip(_log_ui_text(self, 'ui_1933'))
        refresh_button.clicked.connect(refresh)
        save_button = icon_button('save', _log_ui_text(self, 'ui_1935'))
        save_button.setToolTip(_log_ui_text(self, 'ui_1936'))
        save_button.clicked.connect(save_report)
        auto_refresh_button = icon_button('refresh', _log_ui_text(self, 'ui_1938'))
        auto_refresh_button.setCheckable(True)
        auto_refresh_button.setToolTip(
            _log_ui_text(self, 'ui_1941')
        )
        refresh_timer = QTimer(dialog)
        refresh_timer.setInterval(5000)
        refresh_timer.timeout.connect(refresh)

        def toggle_auto_refresh(enabled):
            if enabled:
                refresh_timer.start()
                auto_refresh_button.setText(_log_ui_text(self, 'ui_1952'))
                refresh()
            else:
                refresh_timer.stop()
                auto_refresh_button.setText(_log_ui_text(self, 'ui_1956'))

        auto_refresh_button.toggled.connect(toggle_auto_refresh)
        close_button = icon_button('close', _log_ui_text(self, 'ui_1959'))
        close_button.setToolTip(_log_ui_text(self, 'ui_1960'))
        close_button.clicked.connect(dialog.accept)
        event_history_button = icon_button('clock', _log_ui_text(self, 'ui_1962'))
        event_history_button.setToolTip(_log_ui_text(self, 'ui_1963'))
        event_history_button.clicked.connect(self.open_event_history_viewer)
        buttons.addWidget(event_history_button)
        buttons.addWidget(refresh_button)
        buttons.addWidget(auto_refresh_button)
        buttons.addWidget(save_button)
        buttons.addStretch(1)
        buttons.addWidget(close_button)
        layout.addLayout(buttons)
        refresh()
        dialog.finished.connect(refresh_timer.stop)
        dialog.exec()

