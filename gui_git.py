"""Extracted GUI methods for the OSCam Patch Manager.

This module contains a focused mixin. Runtime dependencies and shared helpers
are imported from gui_support to keep behavior consistent across modules.
"""
_GIT_REST_TEXTS = {'de': {'message_293': 'Git hat keine Fehlerdetails ausgegeben.',
        'message_313': 'Git wurde nicht gefunden. Bitte Git installieren.',
        'message_330': 'Bereite Commit-Anzeige vor...',
        'message_339': 'Lade Commits...',
        'message_373': 'Prüfe lokales Repository...',
        'message_403': '📁 Lokales Git-Repository gefunden.',
        'message_412': 'Lese lokale Commits...',
        'message_438': '❌ Git-Fehler',
        'message_459': '⚠ TEMP_REPO existiert, ist aber kein gültiges Git-Repository.',
        'message_469': '🌐 Verwende Online-Repository.',
        'message_479': '🌐 Kein lokales Repository gefunden.',
        'message_500': 'Klone Repository...',
        'message_528': 'Unbekannter Fehler beim Klonen.',
        'message_542': '❌ Clone Fehler',
        'message_557': 'Repository geladen...',
        'message_564': '✅ Repository erfolgreich geklont.',
        'message_576': 'Lese Online-Commits...',
        'message_599': 'Unbekannter Git-Fehler.',
        'message_613': '❌ Fehler',
        'message_630': 'Verarbeite Commits...',
        'message_648': '⚠ Keine Commits gefunden.',
        'message_657': '⚠ Keine Commits',
        'message_682': 'Commits erfolgreich geladen',
        'message_695': '✅ Commits geladen',
        'message_704': '✅ Fertig!',
        'message_746': '🧹 Temporäres Repository gelöscht.',
        'message_871': '✅ Ordner geleert',
        'message_895': 'Ordner bereits leer.',
        'message_899': 'ℹ️ Bereits leer',
        'message_908': '❌ Fehler',
        'message_1308': 'Patch Autor',
        'message_1309': 'Name des Autors:',
        'message_1310': 'Speichere Autor...',
        'message_1311': 'Autor geändert!',
        'message_1312': 'Abgebrochen',
        'message_1359': 'Abbrechen',
        'message_1776': '🔍 Prüfe Streamboard...',
        'message_1784': '🌐 Verbinde mit Streamboard...',
        'message_298': 'Git-Befehl fehlgeschlagen (Exit-Code {code}): {detail}',
        'unknown_error': 'Unbekannter Fehler',
        'local_git_error': '❌ Git-Fehler: {detail}',
        'temporary_directory': '📂 Temporäres Verzeichnis: {directory}',
        'clone_error': '❌ Fehler beim Klonen: {detail}',
        'read_commits_error': '❌ Fehler beim Lesen der Commits: {detail}',
        'general_error': '❌ Fehler: {detail}',
        'cleanup_error': '⚠ Cleanup-Fehler: {detail}',
        'revision_save_error': 'Fehler beim Speichern der Revision: {detail}',
        'commit_count_saved': 'Commit-Anzahl auf {count} gesetzt (gespeichert)',
        'commit_count_save_error': '❌ Fehler beim Speichern der Commit-Anzahl: {detail}',
        'git_stderr_error': 'Git Fehler: {detail}',
        'unexpected_git_error': 'Unerwarteter Fehler: {detail}',
        'system_current': ' System aktuell',
        'update_failed_header': ' Update Fehler!',
        'error_header': ' Fehler!',
        'config_ready_status': 'Bereit',
        'config_saved_status': 'Gespeichert!',
        'repository_update_success': 'OSCam Repo wurde erfolgreich aktualisiert!',
        'config_loading_status': 'Konfiguration wird geladen...',
        'revision_updated_direct': 'OSCam-Revision aktualisiert: {revision}',
        'git_error_direct': '❌ Fehler: {e}'},
 'en': {'message_293': 'Git did not provide error details.',
        'message_313': 'Git was not found. Please install Git.',
        'message_330': 'Preparing commit display...',
        'message_339': 'Loading commits...',
        'message_373': 'Checking local repository...',
        'message_403': '📁 Local Git repository found.',
        'message_412': 'Reading local commits...',
        'message_438': '❌ Git error',
        'message_459': '⚠ TEMP_REPO exists but is not a valid Git repository.',
        'message_469': '🌐 Using online repository.',
        'message_479': '🌐 No local repository found.',
        'message_500': 'Cloning repository...',
        'message_528': 'Unknown clone error.',
        'message_542': '❌ Clone error',
        'message_557': 'Repository loaded...',
        'message_564': '✅ Repository cloned successfully.',
        'message_576': 'Reading online commits...',
        'message_599': 'Unknown Git error.',
        'message_613': '❌ Error',
        'message_630': 'Processing commits...',
        'message_648': '⚠ No commits found.',
        'message_657': '⚠ No commits',
        'message_682': 'Commits loaded successfully',
        'message_695': '✅ Commits loaded',
        'message_704': '✅ Done!',
        'message_746': '🧹 Temporary repository removed.',
        'message_871': '✅ Folder cleared',
        'message_895': 'Folder already empty.',
        'message_899': 'ℹ️ Already empty',
        'message_908': '❌ Error',
        'message_1308': 'Patch Author',
        'message_1309': 'Author Name:',
        'message_1310': 'Saving Author...',
        'message_1311': 'Author changed!',
        'message_1312': 'Cancelled',
        'message_1359': 'Cancel',
        'message_1776': 'Checking Streamboard...',
        'message_1784': '🌐 Connecting to Streamboard...',
        'message_298': 'Git command failed (exit code {code}): {detail}',
        'unknown_error': 'Unknown error',
        'local_git_error': '❌ Git error: {detail}',
        'temporary_directory': '📂 Temporary directory: {directory}',
        'clone_error': '❌ Error while cloning: {detail}',
        'read_commits_error': '❌ Error while reading commits: {detail}',
        'general_error': '❌ Error: {detail}',
        'cleanup_error': '⚠ Cleanup error: {detail}',
        'revision_save_error': 'Error saving revision: {detail}',
        'commit_count_saved': 'Commit count set to {count} (saved)',
        'commit_count_save_error': '❌ Error saving commit count: {detail}',
        'git_stderr_error': 'Git error: {detail}',
        'unexpected_git_error': 'Unexpected error: {detail}',
        'system_current': ' System up to date',
        'update_failed_header': ' Update error!',
        'error_header': ' Error!',
        'config_ready_status': 'Ready',
        'config_saved_status': 'Saved!',
        'repository_update_success': 'OSCam repository updated successfully!',
        'config_loading_status': 'Loading configuration...',
        'revision_updated_direct': 'OSCam revision updated: {revision}',
        'git_error_direct': '❌ Error: {e}'},
 'it': {'message_293': "Git non ha fornito dettagli sull'errore.",
        'message_313': 'Git non trovato. Installare Git.',
        'message_330': 'Preparazione della visualizzazione dei commit...',
        'message_339': 'Caricamento dei commit...',
        'message_373': 'Verifica del repository locale...',
        'message_403': '📁 Repository Git locale trovato.',
        'message_412': 'Lettura dei commit locali...',
        'message_438': '❌ Errore Git',
        'message_459': '⚠ TEMP_REPO esiste, ma non è un repository Git valido.',
        'message_469': '🌐 Utilizzo del repository online.',
        'message_479': '🌐 Nessun repository locale trovato.',
        'message_500': 'Clonazione del repository...',
        'message_528': 'Errore sconosciuto durante la clonazione.',
        'message_542': '❌ Errore di clonazione',
        'message_557': 'Repository caricato...',
        'message_564': '✅ Repository clonato correttamente.',
        'message_576': 'Lettura dei commit online...',
        'message_599': 'Errore Git sconosciuto.',
        'message_613': '❌ Errore',
        'message_630': 'Elaborazione dei commit...',
        'message_648': '⚠ Nessun commit trovato.',
        'message_657': '⚠ Nessun commit',
        'message_682': 'Commit caricati correttamente',
        'message_695': '✅ Commit caricati',
        'message_704': '✅ Completato!',
        'message_746': '🧹 Repository temporaneo eliminato.',
        'message_871': '✅ Cartella svuotata',
        'message_895': 'Cartella già vuota.',
        'message_899': 'ℹ️ Già vuota',
        'message_908': '❌ Errore',
        'message_1308': 'Autore della patch',
        'message_1309': "Nome dell'autore:",
        'message_1310': 'Salvataggio autore...',
        'message_1311': 'Autore modificato!',
        'message_1312': 'Annullato',
        'message_1359': 'Annulla',
        'message_1776': '🔍 Verifica di Streamboard...',
        'message_1784': '🌐 Connessione a Streamboard...',
        'message_298': 'Comando Git non riuscito (codice di uscita {code}): {detail}',
        'unknown_error': 'Errore sconosciuto',
        'local_git_error': '❌ Errore Git: {detail}',
        'temporary_directory': '📂 Cartella temporanea: {directory}',
        'clone_error': '❌ Errore durante la clonazione: {detail}',
        'read_commits_error': '❌ Errore durante la lettura dei commit: {detail}',
        'general_error': '❌ Errore: {detail}',
        'cleanup_error': '⚠ Errore durante la pulizia: {detail}',
        'revision_save_error': 'Errore durante il salvataggio della revisione: {detail}',
        'commit_count_saved': 'Numero di commit impostato su {count} (salvato)',
        'commit_count_save_error': '❌ Errore durante il salvataggio del numero di commit: {detail}',
        'git_stderr_error': 'Errore Git: {detail}',
        'unexpected_git_error': 'Errore imprevisto: {detail}',
        'system_current': ' Sistema aggiornato',
        'update_failed_header': ' Errore di aggiornamento!',
        'error_header': ' Errore!',
        'config_ready_status': 'Pronto',
        'config_saved_status': 'Salvato!',
        'repository_update_success': 'Repository OSCam aggiornato correttamente!',
        'config_loading_status': 'Caricamento della configurazione...',
        'revision_updated_direct': 'Revisione OSCam aggiornata: {revision}',
        'git_error_direct': '❌ Errore: {e}'},
 'gr': {'message_293': 'Το Git δεν παρείχε λεπτομέρειες σφάλματος.',
        'message_313': 'Το Git δεν βρέθηκε. Εγκαταστήστε το Git.',
        'message_330': 'Προετοιμασία προβολής commit...',
        'message_339': 'Φόρτωση commit...',
        'message_373': 'Έλεγχος τοπικού αποθετηρίου...',
        'message_403': '📁 Βρέθηκε τοπικό αποθετήριο Git.',
        'message_412': 'Ανάγνωση τοπικών commit...',
        'message_438': '❌ Σφάλμα Git',
        'message_459': '⚠ Το TEMP_REPO υπάρχει, αλλά δεν είναι έγκυρο αποθετήριο Git.',
        'message_469': '🌐 Χρήση διαδικτυακού αποθετηρίου.',
        'message_479': '🌐 Δεν βρέθηκε τοπικό αποθετήριο.',
        'message_500': 'Κλωνοποίηση αποθετηρίου...',
        'message_528': 'Άγνωστο σφάλμα κατά την κλωνοποίηση.',
        'message_542': '❌ Σφάλμα κλωνοποίησης',
        'message_557': 'Το αποθετήριο φορτώθηκε...',
        'message_564': '✅ Το αποθετήριο κλωνοποιήθηκε επιτυχώς.',
        'message_576': 'Ανάγνωση διαδικτυακών commit...',
        'message_599': 'Άγνωστο σφάλμα Git.',
        'message_613': '❌ Σφάλμα',
        'message_630': 'Επεξεργασία commit...',
        'message_648': '⚠ Δεν βρέθηκαν commit.',
        'message_657': '⚠ Χωρίς commit',
        'message_682': 'Τα commit φορτώθηκαν επιτυχώς',
        'message_695': '✅ Τα commit φορτώθηκαν',
        'message_704': '✅ Ολοκληρώθηκε!',
        'message_746': '🧹 Το προσωρινό αποθετήριο διαγράφηκε.',
        'message_871': '✅ Ο φάκελος αδειάστηκε',
        'message_895': 'Ο φάκελος είναι ήδη κενός.',
        'message_899': 'ℹ️ Ήδη κενός',
        'message_908': '❌ Σφάλμα',
        'message_1308': 'Συντάκτης patch',
        'message_1309': 'Όνομα συντάκτη:',
        'message_1310': 'Αποθήκευση συντάκτη...',
        'message_1311': 'Ο συντάκτης άλλαξε!',
        'message_1312': 'Ακυρώθηκε',
        'message_1359': 'Ακύρωση',
        'message_1776': '🔍 Έλεγχος Streamboard...',
        'message_1784': '🌐 Σύνδεση στο Streamboard...',
        'message_298': 'Η εντολή Git απέτυχε (κωδικός εξόδου {code}): {detail}',
        'unknown_error': 'Άγνωστο σφάλμα',
        'local_git_error': '❌ Σφάλμα Git: {detail}',
        'temporary_directory': '📂 Προσωρινός φάκελος: {directory}',
        'clone_error': '❌ Σφάλμα κατά την κλωνοποίηση: {detail}',
        'read_commits_error': '❌ Σφάλμα κατά την ανάγνωση των commit: {detail}',
        'general_error': '❌ Σφάλμα: {detail}',
        'cleanup_error': '⚠ Σφάλμα εκκαθάρισης: {detail}',
        'revision_save_error': 'Σφάλμα κατά την αποθήκευση της αναθεώρησης: {detail}',
        'commit_count_saved': 'Ο αριθμός commit ορίστηκε σε {count} (αποθηκεύτηκε)',
        'commit_count_save_error': '❌ Σφάλμα κατά την αποθήκευση του αριθμού commit: {detail}',
        'git_stderr_error': 'Σφάλμα Git: {detail}',
        'unexpected_git_error': 'Μη αναμενόμενο σφάλμα: {detail}',
        'system_current': ' Το σύστημα είναι ενημερωμένο',
        'update_failed_header': ' Σφάλμα ενημέρωσης!',
        'error_header': ' Σφάλμα!',
        'config_ready_status': 'Έτοιμο',
        'config_saved_status': 'Αποθηκεύτηκε!',
        'repository_update_success': 'Το αποθετήριο OSCam ενημερώθηκε επιτυχώς!',
        'config_loading_status': 'Φόρτωση διαμόρφωσης...',
        'revision_updated_direct': 'Η αναθεώρηση OSCam ενημερώθηκε: {revision}',
        'git_error_direct': '❌ Σφάλμα: {e}'},
 'pl': {'message_293': 'Git nie podał szczegółów błędu.',
        'message_313': 'Nie znaleziono Git. Zainstaluj Git.',
        'message_330': 'Przygotowywanie widoku commitów...',
        'message_339': 'Wczytywanie commitów...',
        'message_373': 'Sprawdzanie lokalnego repozytorium...',
        'message_403': '📁 Znaleziono lokalne repozytorium Git.',
        'message_412': 'Odczytywanie lokalnych commitów...',
        'message_438': '❌ Błąd Git',
        'message_459': '⚠ TEMP_REPO istnieje, ale nie jest prawidłowym repozytorium Git.',
        'message_469': '🌐 Używanie repozytorium online.',
        'message_479': '🌐 Nie znaleziono lokalnego repozytorium.',
        'message_500': 'Klonowanie repozytorium...',
        'message_528': 'Nieznany błąd podczas klonowania.',
        'message_542': '❌ Błąd klonowania',
        'message_557': 'Repozytorium wczytane...',
        'message_564': '✅ Repozytorium sklonowano pomyślnie.',
        'message_576': 'Odczytywanie commitów online...',
        'message_599': 'Nieznany błąd Git.',
        'message_613': '❌ Błąd',
        'message_630': 'Przetwarzanie commitów...',
        'message_648': '⚠ Nie znaleziono commitów.',
        'message_657': '⚠ Brak commitów',
        'message_682': 'Commity wczytano pomyślnie',
        'message_695': '✅ Wczytano commity',
        'message_704': '✅ Gotowe!',
        'message_746': '🧹 Usunięto tymczasowe repozytorium.',
        'message_871': '✅ Opróżniono folder',
        'message_895': 'Folder jest już pusty.',
        'message_899': 'ℹ️ Już pusty',
        'message_908': '❌ Błąd',
        'message_1308': 'Autor poprawki',
        'message_1309': 'Nazwa autora:',
        'message_1310': 'Zapisywanie autora...',
        'message_1311': 'Zmieniono autora!',
        'message_1312': 'Anulowano',
        'message_1359': 'Anuluj',
        'message_1776': '🔍 Sprawdzanie Streamboard...',
        'message_1784': '🌐 Łączenie ze Streamboard...',
        'message_298': 'Polecenie Git nie powiodło się (kod wyjścia {code}): {detail}',
        'unknown_error': 'Nieznany błąd',
        'local_git_error': '❌ Błąd Git: {detail}',
        'temporary_directory': '📂 Folder tymczasowy: {directory}',
        'clone_error': '❌ Błąd podczas klonowania: {detail}',
        'read_commits_error': '❌ Błąd podczas odczytu commitów: {detail}',
        'general_error': '❌ Błąd: {detail}',
        'cleanup_error': '⚠ Błąd podczas czyszczenia: {detail}',
        'revision_save_error': 'Błąd podczas zapisywania rewizji: {detail}',
        'commit_count_saved': 'Ustawiono liczbę commitów na {count} (zapisano)',
        'commit_count_save_error': '❌ Błąd podczas zapisywania liczby commitów: {detail}',
        'git_stderr_error': 'Błąd Git: {detail}',
        'unexpected_git_error': 'Nieoczekiwany błąd: {detail}',
        'system_current': ' System aktualny',
        'update_failed_header': ' Błąd aktualizacji!',
        'error_header': ' Błąd!',
        'config_ready_status': 'Gotowe',
        'config_saved_status': 'Zapisano!',
        'repository_update_success': 'Repozytorium OSCam zostało pomyślnie zaktualizowane!',
        'config_loading_status': 'Wczytywanie konfiguracji...',
        'revision_updated_direct': 'Zaktualizowano rewizję OSCam: {revision}',
        'git_error_direct': '❌ Błąd: {e}'},
 'tr': {'message_293': 'Git hata ayrıntısı vermedi.',
        'message_313': 'Git bulunamadı. Lütfen Git yükleyin.',
        'message_330': 'Commit görünümü hazırlanıyor...',
        'message_339': 'Commitler yükleniyor...',
        'message_373': 'Yerel depo kontrol ediliyor...',
        'message_403': '📁 Yerel Git deposu bulundu.',
        'message_412': 'Yerel commitler okunuyor...',
        'message_438': '❌ Git hatası',
        'message_459': '⚠ TEMP_REPO mevcut ancak geçerli bir Git deposu değil.',
        'message_469': '🌐 Çevrimiçi depo kullanılıyor.',
        'message_479': '🌐 Yerel depo bulunamadı.',
        'message_500': 'Depo klonlanıyor...',
        'message_528': 'Klonlama sırasında bilinmeyen hata.',
        'message_542': '❌ Klonlama hatası',
        'message_557': 'Depo yüklendi...',
        'message_564': '✅ Depo başarıyla klonlandı.',
        'message_576': 'Çevrimiçi commitler okunuyor...',
        'message_599': 'Bilinmeyen Git hatası.',
        'message_613': '❌ Hata',
        'message_630': 'Commitler işleniyor...',
        'message_648': '⚠ Commit bulunamadı.',
        'message_657': '⚠ Commit yok',
        'message_682': 'Commitler başarıyla yüklendi',
        'message_695': '✅ Commitler yüklendi',
        'message_704': '✅ Tamamlandı!',
        'message_746': '🧹 Geçici depo silindi.',
        'message_871': '✅ Klasör boşaltıldı',
        'message_895': 'Klasör zaten boş.',
        'message_899': 'ℹ️ Zaten boş',
        'message_908': '❌ Hata',
        'message_1308': 'Yama yazarı',
        'message_1309': 'Yazar adı:',
        'message_1310': 'Yazar kaydediliyor...',
        'message_1311': 'Yazar değiştirildi!',
        'message_1312': 'İptal edildi',
        'message_1359': 'İptal',
        'message_1776': '🔍 Streamboard kontrol ediliyor...',
        'message_1784': '🌐 Streamboard bağlantısı kuruluyor...',
        'message_298': 'Git komutu başarısız oldu (çıkış kodu {code}): {detail}',
        'unknown_error': 'Bilinmeyen hata',
        'local_git_error': '❌ Git hatası: {detail}',
        'temporary_directory': '📂 Geçici klasör: {directory}',
        'clone_error': '❌ Klonlama sırasında hata: {detail}',
        'read_commits_error': '❌ Commitler okunurken hata: {detail}',
        'general_error': '❌ Hata: {detail}',
        'cleanup_error': '⚠ Temizleme hatası: {detail}',
        'revision_save_error': 'Revizyon kaydedilirken hata: {detail}',
        'commit_count_saved': 'Commit sayısı {count} olarak ayarlandı (kaydedildi)',
        'commit_count_save_error': '❌ Commit sayısı kaydedilirken hata: {detail}',
        'git_stderr_error': 'Git hatası: {detail}',
        'unexpected_git_error': 'Beklenmeyen hata: {detail}',
        'system_current': ' Sistem güncel',
        'update_failed_header': ' Güncelleme hatası!',
        'error_header': ' Hata!',
        'config_ready_status': 'Hazır',
        'config_saved_status': 'Kaydedildi!',
        'repository_update_success': 'OSCam deposu başarıyla güncellendi!',
        'config_loading_status': 'Yapılandırma yükleniyor...',
        'revision_updated_direct': 'OSCam revizyonu güncellendi: {revision}',
        'git_error_direct': '❌ Hata: {e}'}}

def _git_rest_text(owner, text_key, **values):
    language = str(
        getattr(owner, "LANG", "de")
    ).strip().lower()[:2]

    if language == "el":
        language = "gr"

    if language not in _GIT_REST_TEXTS:
        language = "en"

    return _GIT_REST_TEXTS[language][text_key].format(**values)


from gui_support import *  # noqa: F401,F403 - legacy GUI methods use shared names via globals()


class PatchManagerGitMixin:
    """Patch Manager Git"""

    def show_commits(self, info_widget=None, progress_callback=None, num_commits=None):
        """
        Zeigt die letzten Commits an.

        Ablauf:
        1. TEMP_REPO prüfen.
        2. Wenn TEMP_REPO ein gültiges Git-Repository ist:
           -> lokale Commits lesen.
        3. Wenn TEMP_REPO nicht existiert oder kein Git-Repository ist:
           -> Repository temporär online klonen.
        4. Commits anzeigen.
        5. Progressbar und Sound aktualisieren.
        6. Temporäres Repository immer wieder löschen.

        Unterstützt:
        - PyQt6 QTextEdit
        - QSpinBox / QDoubleSpinBox / Integer für num_commits
        - Deutsch / Englisch
        - progress_callback
        - Regenbogen-Progressbar
        - Fehlerstatus
        """

        # ------------------------------------------------------------
        # Final Label verstecken
        # ------------------------------------------------------------
        if hasattr(self, "hide_final_label"):
            try:
                self.hide_final_label()
            except Exception:
                pass

        # ------------------------------------------------------------
        # Imports
        # ------------------------------------------------------------
        from PyQt6.QtWidgets import QTextEdit, QApplication

        import os
        import tempfile
        import shutil
        import subprocess

        # ------------------------------------------------------------
        # Sprache
        # ------------------------------------------------------------
        lang = getattr(self, "LANG", "de").lower()
        is_de = lang.startswith("de")

        # ------------------------------------------------------------
        # Info-Widget bestimmen
        # ------------------------------------------------------------
        if not isinstance(info_widget, QTextEdit):
            info_widget = getattr(self, "info_text", None)

        # ------------------------------------------------------------
        # Progressbar
        # ------------------------------------------------------------
        pbar = getattr(self, "progress_bar", None)

        # ------------------------------------------------------------
        # Anzahl Commits bestimmen
        #
        # Erlaubt:
        #   num_commits = 10
        #   num_commits = QSpinBox
        #   num_commits = None -> self.commit_spin
        # ------------------------------------------------------------
        try:
            if hasattr(num_commits, "value") and callable(num_commits.value):
                total_commits = int(num_commits.value())

            elif num_commits is not None:
                total_commits = int(num_commits)

            else:
                commit_spin = getattr(self, "commit_spin", None)

                if hasattr(commit_spin, "value") and callable(commit_spin.value):
                    total_commits = int(commit_spin.value())
                else:
                    total_commits = 10

        except (TypeError, ValueError):
            total_commits = 10

        # Sinnvolle Grenzen
        total_commits = max(1, min(total_commits, 1000))

        # ------------------------------------------------------------
        # Hilfsfunktion: Logging
        # ------------------------------------------------------------
        def log(text, level="info"):
            try:
                if info_widget is not None and hasattr(self, "append_info"):
                    self.append_info(info_widget, text, level)
                else:
                    print(f"[{level.upper()}] {text}")
            except Exception:
                print(f"[{level.upper()}] {text}")

        # ------------------------------------------------------------
        # Hilfsfunktion: Progressbar
        # ------------------------------------------------------------
        def set_progress(value, text=None, is_err=False):
            if pbar is None:
                return

            try:
                value = max(0, min(100, int(value)))

                rainbow = (
                    "qlineargradient("
                    "x1:0, y1:0, x2:1, y2:0,"
                    "stop:0 #FF0000,"
                    "stop:0.2 #FF7F00,"
                    "stop:0.4 #FFFF00,"
                    "stop:0.6 #00FF00,"
                    "stop:0.8 #0000FF,"
                    "stop:1 #8B00FF"
                    ")"
                )

                if is_err:
                    style = """
                        QProgressBar {
                            text-align: center;
                            font-weight: bold;
                            border: 2px solid #500;
                            border-radius: 6px;
                            background-color: #111;
                            color: #FF0000;
                            font-size: 15pt;
                        }

                        QProgressBar::chunk {
                            background-color: #800;
                            border-radius: 4px;
                        }
                    """
                else:
                    style = f"""
                        QProgressBar {{
                            text-align: center;
                            font-weight: bold;
                            border: 2px solid #222;
                            border-radius: 6px;
                            background-color: #111;
                            color: black;
                            font-size: 15pt;
                        }}

                        QProgressBar::chunk {{
                            background: {rainbow};
                            border-radius: 4px;
                        }}
                    """

                pbar.setStyleSheet(style)
                pbar.setValue(value)

                if text:
                    pbar.setFormat(str(text))
                else:
                    pbar.setFormat("%p%")

                pbar.show()

                QApplication.processEvents()

                if progress_callback:
                    try:
                        progress_callback(value)
                    except Exception:
                        pass

            except Exception as e:
                print(f"[WARNING] Progressbar error: {e}")

        # ------------------------------------------------------------
        # Hilfsfunktion: Progressbar am Ende
        # ------------------------------------------------------------
        def finalize_pbar(text, visible_seconds=3):
            if pbar is None:
                return

            try:
                pbar.setValue(100)
                pbar.setFormat(str(text))
                pbar.show()

                QApplication.processEvents()

                def reset_progress():
                    try:
                        pbar.setStyleSheet(
                            """
                            QProgressBar {
                                text-align: center;
                                font-weight: bold;
                                border: 2px solid #222;
                                border-radius: 6px;
                                background-color: #111;
                                color: black;
                                font-size: 15pt;
                            }

                            QProgressBar::chunk {
                                background-color: transparent;
                            }
                            """
                        )

                        pbar.setValue(0)
                        pbar.setFormat("%p%")

                        if progress_callback:
                            try:
                                progress_callback(0)
                            except Exception:
                                pass

                    except Exception:
                        pass

                QTimer.singleShot(
                    int(visible_seconds * 1000),
                    reset_progress
                )

            except Exception:
                pass

        # ------------------------------------------------------------
        # Hilfsfunktion: Sound
        # ------------------------------------------------------------
        def play_commit_sound(success=True):
            try:
                sound_file = (
                    "message-new-instant.oga"
                    if success
                    else
                    "dialog-error.oga"
                )

                if "safe_play" in globals():
                    safe_play(sound_file)

                elif hasattr(self, "safe_play"):
                    self.safe_play(sound_file)

            except Exception:
                pass

        # ------------------------------------------------------------
        # Hilfsfunktion: Git-Befehl
        # ------------------------------------------------------------
        def run_git_command(args, cwd=None):
            """
            Führt einen Git-Befehl aus und gibt:
                success, stdout, stderr
            zurück.
            """

            try:
                result = subprocess.run(
                    args,
                    cwd=cwd,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    check=False,
                )

                stdout = result.stdout.strip()
                stderr = result.stderr.strip()

                # Fehlerdiagnose: Exit-Code und verständlicher Fallback,
                # damit fehlgeschlagene Git-Schritte leichter erkennbar sind.
                if result.returncode != 0:
                    detail = stderr or stdout or (
                        _git_rest_text(self, "message_293")
                    )
                    stderr = (
                        _git_rest_text(self, "message_298", code=result.returncode, detail=detail)
                    )

                return (
                    result.returncode == 0,
                    stdout,
                    stderr,
                )

            except FileNotFoundError:
                return (
                    False,
                    "",
                    _git_rest_text(self, "message_313"),
                )

            except Exception as e:
                return (
                    False,
                    "",
                    str(e),
                )

        # ------------------------------------------------------------
        # START
        # ------------------------------------------------------------
        set_progress(
            5,
            _git_rest_text(self, "message_330")
        )

        log(
            TEXTS.get(lang, {}).get(
                "loading_commits",
                _git_rest_text(self, "message_339")
            ),
            "warning",
        )

        # ------------------------------------------------------------
        # Repository-Daten
        # ------------------------------------------------------------
        repo_url = "https://git.streamboard.tv/common/oscam.git"
        branch = "master"

        temp_dir = None
        output = ""

        # ------------------------------------------------------------
        # TEMP_REPO aus globals / self holen
        # ------------------------------------------------------------
        try:
            local_repo = TEMP_REPO
        except NameError:
            local_repo = getattr(self, "TEMP_REPO", None)

        # ------------------------------------------------------------
        # Prüfen, ob TEMP_REPO gültig ist
        # ------------------------------------------------------------
        local_repo_valid = False

        if local_repo and os.path.isdir(local_repo):

            set_progress(
                15,
                _git_rest_text(self, "message_373")
            )

            success, stdout, stderr = run_git_command(
                [
                    "git",
                    "-C",
                    local_repo,
                    "rev-parse",
                    "--is-inside-work-tree",
                ]
            )

            if success and stdout.lower() == "true":
                local_repo_valid = True

        # ============================================================
        # HAUPTVERARBEIT
        # ============================================================
        try:

            # ========================================================
            # FALL 1: Lokales Git-Repository
            # ========================================================
            if local_repo_valid:

                log(
                    _git_rest_text(self, "message_403"),
                    "info",
                )

                set_progress(
                    35,
                    _git_rest_text(self, "message_412")
                )

                success, stdout, stderr = run_git_command(
                    [
                        "git",
                        "-C",
                        local_repo,
                        "log",
                        f"-n{total_commits}",
                        "--oneline",
                    ]
                )

                if not success:

                    log(
                        _git_rest_text(self, "local_git_error", detail=stderr or _git_rest_text(self, "unknown_error")),
                        "error",
                    )

                    set_progress(
                        100,
                        _git_rest_text(self, "message_438"),
                        is_err=True,
                    )

                    play_commit_sound(False)
                    return

                output = stdout

            # ========================================================
            # FALL 2: Kein gültiges lokales Repository
            #         -> Online Clone
            # ========================================================
            else:

                if local_repo and os.path.exists(local_repo):

                    log(
                        _git_rest_text(self, "message_459"),
                        "warning",
                    )

                    log(
                        _git_rest_text(self, "message_469"),
                        "info",
                    )

                else:

                    log(
                        _git_rest_text(self, "message_479"),
                        "info",
                    )

                # ----------------------------------------------------
                # Temporäres Verzeichnis erstellen
                # ----------------------------------------------------
                temp_dir = tempfile.mkdtemp(
                    prefix="oscam_git_"
                )

                log(
                    _git_rest_text(self, "temporary_directory", directory=temp_dir),
                    "info",
                )

                set_progress(
                    35,
                    _git_rest_text(self, "message_500")
                )

                # ----------------------------------------------------
                # Online Clone
                # ----------------------------------------------------
                success, stdout, stderr = run_git_command(
                    [
                        "git",
                        "clone",
                        "--depth",
                        str(total_commits),
                        "--branch",
                        branch,
                        repo_url,
                        temp_dir,
                    ]
                )

                if not success:

                    error_text = (
                        stderr
                        or stdout
                        or (
                            _git_rest_text(self, "message_528")
                        )
                    )

                    log(
                        _git_rest_text(self, "clone_error", detail=error_text),
                        "error",
                    )

                    set_progress(
                        100,
                        _git_rest_text(self, "message_542"),
                        is_err=True,
                    )

                    play_commit_sound(False)
                    return

                # ----------------------------------------------------
                # Clone erfolgreich
                # ----------------------------------------------------
                set_progress(
                    65,
                    _git_rest_text(self, "message_557")
                )

                log(
                    _git_rest_text(self, "message_564"),
                    "success",
                )

                # ----------------------------------------------------
                # Commits lesen
                # ----------------------------------------------------
                set_progress(
                    75,
                    _git_rest_text(self, "message_576")
                )

                success, stdout, stderr = run_git_command(
                    [
                        "git",
                        "-C",
                        temp_dir,
                        "log",
                        f"-n{total_commits}",
                        "--oneline",
                    ]
                )

                if not success:

                    error_text = (
                        stderr
                        or stdout
                        or (
                            _git_rest_text(self, "message_599")
                        )
                    )

                    log(
                        _git_rest_text(self, "read_commits_error", detail=error_text),
                        "error",
                    )

                    set_progress(
                        100,
                        _git_rest_text(self, "message_613"),
                        is_err=True,
                    )

                    play_commit_sound(False)
                    return

                output = stdout

            # ========================================================
            # AUSGABE VERARBEITEN
            # ========================================================
            set_progress(
                90,
                _git_rest_text(self, "message_630")
            )

            lines = [
                line.strip()
                for line in output.splitlines()
                if line.strip()
            ]

            # --------------------------------------------------------
            # Keine Commits
            # --------------------------------------------------------
            if not lines:

                log(
                    _git_rest_text(self, "message_648"),
                    "warning",
                )

                set_progress(
                    100,
                    _git_rest_text(self, "message_657"),
                    is_err=True,
                )

                play_commit_sound(False)

                return

            # --------------------------------------------------------
            # Commits anzeigen
            # --------------------------------------------------------
            for line in lines:
                log(
                    f"• {line}",
                    "info"
                )

            # --------------------------------------------------------
            # Erfolg
            # --------------------------------------------------------
            loaded_text = TEXTS.get(lang, {}).get(
                "commits_loaded",
                _git_rest_text(self, "message_682")
            )

            log(
                f"✅ {loaded_text} ({len(lines)})",
                "success",
            )

            set_progress(
                100,
                _git_rest_text(self, "message_695")
            )

            play_commit_sound(True)

            finalize_pbar(
                _git_rest_text(self, "message_704"),
                visible_seconds=3
            )

        # ============================================================
        # ALLGEMEINER FEHLER
        # ============================================================
        except Exception as e:

            error_text = str(e)

            log(
                _git_rest_text(self, "general_error", detail=error_text),
                "error"
            )

            set_progress(
                100,
                _git_rest_text(self, "general_error", detail=error_text),
                is_err=True
            )

            play_commit_sound(False)

        # ============================================================
        # CLEANUP
        # ============================================================
        finally:

            if temp_dir and os.path.exists(temp_dir):

                try:

                    shutil.rmtree(
                        temp_dir,
                        ignore_errors=True
                    )

                    log(
                        _git_rest_text(self, "message_746"),
                        "info",
                    )

                except Exception as cleanup_error:

                    log(
                        _git_rest_text(self, "cleanup_error", detail=cleanup_error),
                        "warning",
                    )

    def oscam_emu_git_clear(self, info_widget=None, progress_callback=None):
        from patch_operations import guarded_cleanup
        return guarded_cleanup(self, lambda: self._confirmed_emu_clear(info_widget, progress_callback))

    def _confirmed_emu_clear(self, info_widget, progress_callback):
        """Zentrales Logging für die Emu-Git Bereinigung – mit Neon-Regenbogen & Abschluss-Puls."""

        from PyQt6.QtWidgets import QApplication, QMessageBox
        from PyQt6.QtCore import QTimer

        # Sicherheitsabfrage vor jeder Änderung
        lang_confirm = str(getattr(self, "LANG", "de")).lower()[:2]
        confirm_box = QMessageBox(self)
        confirm_box.setWindowTitle("OSCam-Emu Git")
        confirm_translations = {
            'de': ('Möchtest du die lokalen OSCam-Emu-Repositorys (inklusive oscam-emu-source) und die Patch-Dateien wirklich löschen?', 'Ja', 'Nein'),
            'en': ('Do you really want to delete the local OSCam-Emu repositories (including oscam-emu-source) and patch files?', 'Yes', 'No'),
            'it': ('Vuoi davvero eliminare i repository OSCam-Emu locali (incluso oscam-emu-source) e i file delle patch?', 'Sì', 'No'),
            'gr': ('Θέλεις πραγματικά να διαγράψεις τα τοπικά αποθετήρια OSCam-Emu (συμπεριλαμβανομένου του oscam-emu-source) και τα αρχεία patch;', 'Ναι', 'Όχι'),
            'pl': ('Czy na pewno chcesz usunąć lokalne repozytoria OSCam-Emu (w tym oscam-emu-source) oraz pliki patchy?', 'Tak', 'Nie'),
            'tr': ('Yerel OSCam-Emu depolarını (oscam-emu-source dahil) ve yama dosyalarını gerçekten silmek istiyor musunuz?', 'Evet', 'Hayır'),
        }
        confirm_text, yes_text, no_text = confirm_translations.get(
            lang_confirm, confirm_translations["en"]
        )
        from patch_automation_text import message
        confirm_box.setText(confirm_text)
        confirm_box.setInformativeText(message(lang_confirm, "cleanup_scope").format(repo="oscam-emu-source"))
        yes_button = confirm_box.addButton(
            yes_text,
            QMessageBox.ButtonRole.YesRole,
        )
        no_button = confirm_box.addButton(
            no_text,
            QMessageBox.ButtonRole.NoRole,
        )
        confirm_box.setDefaultButton(no_button)
        confirm_box.exec()

        if confirm_box.clickedButton() != yes_button:
            return

        from PyQt6.QtCore import QTimer

        # --- Final Label verstecken ---
        if hasattr(self, "hide_final_label"):
            self.hide_final_label()

        info_widget = info_widget or getattr(self, "info_text", None)
        lang = getattr(self, "LANG", "de").lower()[:2]
        pbar = getattr(self, "progress_bar", None)

        # --- Neon-Styles ---
        STYLE_BASE = """
            QProgressBar {{
                border: 2px solid #444444;
                border-radius: 8px;
                background-color: {bg_color};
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

        # --- Hilfsfunktion für ProgressBar Updates ---
        def update_p(val, is_err=False, text=None):
            if pbar:
                chunk = "qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0, stop:0 #800, stop:1 #F00)" if is_err else RAINBOW_GRADIENT
                t_color = "#FF0000" if is_err else "black"
            
                pbar.setStyleSheet(STYLE_BASE.format(bg_color="#0A0A0A", text_color=t_color, chunk_color=chunk))
                pbar.setValue(val)
                pbar.setFormat(text if text else f"{val}%")
                pbar.show()
            if progress_callback:
                try: progress_callback(val)
                except: pass
            QApplication.processEvents()

        try:
            # --- Bereinigung starten ---
            update_p(50)
            # Die zentrale Funktion wirklich ausführen. Der frühere Fallback
            # meldete Erfolg, obwohl keine Bereinigung stattgefunden hatte.
            from patch_operations import clean_patch_folder

            result = clean_patch_folder(
                gui_instance=self,
                info_widget=info_widget,
                progress_callback=progress_callback,
                clear_emu_source=True,
            )

            # --- Ergebnis auswerten ---
            if result is True or result == "success":
                bar_txt = _git_rest_text(self, "message_871")

                # Sanfter Grüner Puls am Ende
                def pulse_green(times=4):
                    state = {"i": 0}

                    def toggle():
                        # Wechselt zwischen Neon-Grün und dem dunklen Hintergrund
                        bg = "#39FF14" if state["i"] % 2 == 0 else "#0A0A0A"
                        if pbar:
                            pbar.setStyleSheet(STYLE_BASE.format(bg_color=bg, text_color="black", chunk_color=RAINBOW_GRADIENT))
                    
                        state["i"] += 1
                        if state["i"] < times * 2:
                            QTimer.singleShot(200, toggle)
                        else:
                            if pbar: pbar.setFormat(bar_txt)

                    toggle()

                pulse_green()
                update_p(100)

            elif result == "not_found":
                update_p(100, text=message(lang_confirm, "cleanup_empty"))
            else:
                update_p(100, is_err=True, text=_git_rest_text(self, "message_908"))

        except Exception as e:
            if hasattr(self, "append_info"):
                self.append_info(info_widget, _git_rest_text(self, "git_error_direct", e=e), "error")
            bar_txt = _git_rest_text(self, "message_908")
            update_p(100, is_err=True, text=bar_txt)

        finally:
            QApplication.processEvents()

    def get_local_revision(self):
        """
        Liefert die aktuelle OSCam-Revision.

        Priorität:

        1. Aktueller Streamboard-Git-Stand aus TEMP_REPO
        2. oscam_rev.txt neben dem Patch Manager
        3. "?" wenn keine Revision ermittelt werden kann

        WICHTIG:

            TEMP_REPO
                = OSCam / Streamboard

            PATCH_EMU_GIT_DIR
                = OSCam-Emu

        Deshalb darf für die aktuelle OSCam-Revision
        NICHT PATCH_EMU_GIT_DIR verwendet werden.
        """

        import os
        import re

        # ============================================================
        # 1. AKTUELLEN STREAMBOARD-GIT-STAND VERWENDEN
        # ============================================================

        try:

            repo_dir = TEMP_REPO

            git_dir = os.path.join(
                repo_dir,
                ".git"
            )

            if os.path.isdir(git_dir):

                # ----------------------------------------------------
                # HEAD des Streamboard-Repositories
                # ----------------------------------------------------

                commit = git_commit_id(
                    repo_dir,
                    "HEAD"
                )

                # ----------------------------------------------------
                # OSCam-Version aus globals.h
                # ----------------------------------------------------

                version = get_oscam_version(
                    repo_dir,
                    commit
                )

                if version:

                    version_text = str(
                        version
                    ).strip()

                    # ------------------------------------------------
                    # Beispiel:
                    #
                    # 2.26.09-11968
                    #
                    # Ergebnis:
                    #
                    # 11968
                    # ------------------------------------------------

                    match = re.search(
                        r"-(\d+)$",
                        version_text
                    )

                    if match:

                        revision = match.group(1)

                        if revision.isdigit():

                            # ----------------------------------------
                            # Aktuelle Revision auch lokal speichern
                            # ----------------------------------------

                            try:
                                self.save_local_revision(
                                    revision
                                )
                            except Exception:
                                pass

                            return revision

        except Exception:
            pass

        # ============================================================
        # 2. oscam_rev.txt ALS FALLBACK
        # ============================================================

        try:

            script_dir = os.path.dirname(
                os.path.realpath(__file__)
            )

            rev_file = os.path.join(
                script_dir,
                "oscam_rev.txt"
            )

            if os.path.isfile(rev_file):

                with open(
                    rev_file,
                    "r",
                    encoding="utf-8"
                ) as f:

                    content = f.read().strip()

                # ----------------------------------------------------
                # Nur reine Zahlen akzeptieren
                # ----------------------------------------------------

                if content.isdigit():

                    return content

        except Exception:
            pass

        # ============================================================
        # 3. KEIN WERT VERFÜGBAR
        # ============================================================

        return "?"

    def get_latest_remote_revision(self):
        """
        Ermittelt die aktuelle OSCam-Revision.

        Priorität:
        1. Streamboard OSCam Git
        2. GitHub-Fallback speedy005/oscam-git

        Bei Nichterreichbarkeit wird automatisch die nächste
        Quelle verwendet.
        """

        import os
        import re
        import subprocess
        import tempfile

        sources = [
            (
                "Streamboard",
                "https://git.streamboard.tv/common/oscam.git"
            ),
            (
                "GitHub-Fallback",
                "https://github.com/speedy005/oscam-git.git"
            ),
        ]

        for source_name, repo_url in sources:

            temp_dir = None

            try:
                print(
                    f"[REVISION] Prüfe {source_name}: {repo_url}",
                    flush=True
                )

                temp_dir = tempfile.TemporaryDirectory(
                    prefix="oscam_revision_"
                )

                repo_dir = temp_dir.name

                result = subprocess.run(
                    [
                        "git",
                        "clone",
                        "--depth", "1",
                        "--no-tags",
                        repo_url,
                        repo_dir
                    ],
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=1200
                )

                if result.returncode != 0:
                    raise RuntimeError(
                        result.stderr.strip()
                        or "Git-Clone fehlgeschlagen."
                    )

                commit = git_commit_id(
                    repo_dir,
                    "HEAD"
                )

                version = get_oscam_version(
                    repo_dir,
                    commit
                )

                if not version:
                    raise RuntimeError(
                        "Keine OSCam-Version im Commit gefunden."
                    )

                match = re.search(
                    r"-(\d+)$",
                    str(version).strip()
                )

                if not match:
                    raise RuntimeError(
                        f"Ungültige OSCam-Version: {version}"
                    )

                revision = match.group(1)

                if not revision.isdigit():
                    raise RuntimeError(
                        "Ungültige Revisionsnummer."
                    )

                print(
                    f"[REVISION] Erfolgreich: {source_name} "
                    f"Revision {revision}",
                    flush=True
                )

                return revision

            except Exception as exc:
                print(
                    f"[REVISION] {source_name} fehlgeschlagen: {exc}",
                    flush=True
                )

                print(
                    "[REVISION] Versuche nächste Quelle ...",
                    flush=True
                )

            finally:
                if temp_dir is not None:
                    temp_dir.cleanup()

        print(
            "[REVISION] FEHLER: Keine Quelle erreichbar!",
            flush=True
        )

        return None

    def save_local_revision(self, revision):
        """
        Speichert die aktuelle OSCam-Revision in:

            <Plugin-Verzeichnis>/oscam_rev.txt

        Nicht os.getcwd() verwenden, da das Arbeitsverzeichnis
        beim Start der Anwendung ein anderes Verzeichnis sein kann.
        """

        import os

        try:

            # ========================================================
            # Revision validieren
            # ========================================================

            revision = str(
                revision
            ).strip()

            if not revision.isdigit():

                return False

            # ========================================================
            # Immer Plugin-Verzeichnis verwenden
            # ========================================================

            script_dir = os.path.dirname(
                os.path.realpath(__file__)
            )

            rev_file = os.path.join(
                script_dir,
                "oscam_rev.txt"
            )

            # ========================================================
            # Speichern
            # ========================================================

            with open(
                rev_file,
                "w",
                encoding="utf-8",
                newline="\n"
            ) as f:

                f.write(
                    revision
                )

            return True

        except Exception as e:

            print(
                _git_rest_text(self, "revision_save_error", detail=e)
            )

    def start_oscam_update_check(self):
        """Startet die OSCam-Revisionsprüfung ohne die GUI zu blockieren."""

        from gui_shutdown import closing
        if closing(self):
            return
        # Auch nach Thread-Ende kann das alte Ergebnis noch in der Qt-Queue liegen.
        if getattr(self, "_oscam_revision_worker", None) is not None:
            self._oscam_revision_refresh_pending = True
            return

        worker = OSCamRevisionCheckWorker(
            parent=self, language=getattr(self, "LANG", "en"), repo=TEMP_REPO
        )
        self._oscam_revision_worker = worker
        worker.setObjectName("oscam-revision-check")
        worker.checked.connect(self._finish_oscam_update_check)
        worker.finished.connect(self._revision_worker_finished)
        worker.finished.connect(worker.deleteLater)
        worker.start()

    def _revision_worker_finished(self):
        self._oscam_revision_worker = None
        if getattr(self, "_oscam_revision_refresh_pending", False):
            self._oscam_revision_refresh_pending = False
            self.start_oscam_update_check()

    def _finish_oscam_update_check(self, result):
        from gui_shutdown import closing
        if closing(self) or getattr(self, "_oscam_revision_refresh_pending", False):
            return
        self._oscam_revision_result = result
        self.current_rev = result.local_rev or "?"
        self.last_remote_rev = result.remote_rev or None
        self._oscam_update_available = (result.state == "update"
                                        if result.state in ("update", "current") else None)
        self._oscam_check_completed = True
        self._last_oscam_info_html = self._pending_oscam_info_html = None
        self._pending_revision_update_line = None
        if result.local_rev:
            self.save_local_revision(result.local_rev)
        self.on_update_check_finished(self._oscam_update_available, self.last_remote_rev)

    def change_modifier_name(self):
        """Öffnet Autor-Dialog mit Regenbogen-Progress, Sound und DE/EN Support."""

        # --- Final-Label ausblenden ---
        if hasattr(self, "hide_final_label"):
            self.hide_final_label()
        elif hasattr(self, "final_label") and self.final_label:
            self.final_label.hide()
        from PyQt6.QtWidgets import QInputDialog, QLineEdit, QApplication
        from PyQt6.QtCore import QTimer

        # 1. SETUP & SPRACHE
        current_author = getattr(self, "patch_modifier", "speedy005")
        lang = str(getattr(self, "LANG", "de")).lower()[:2]
        is_de = lang == "de"
        pbar = getattr(self, "progress_bar", None)

        # Lokalisierte Texte
        T_TITLE = _git_rest_text(self, "message_1308")
        T_LABEL = _git_rest_text(self, "message_1309")
        T_SAVING = _git_rest_text(self, "message_1310")
        T_DONE = _git_rest_text(self, "message_1311")
        T_CANCEL = _git_rest_text(self, "message_1312")

        # RESET-FUNKTION (Zurück zu Orange/Gold)
        def restore_style():
            if pbar:
                pbar.setValue(0)
                pbar.setFormat("%p%")
                pbar.setStyleSheet(
                    """
                    QProgressBar { border: 1px solid #444; border-radius: 8px; background-color: #1A1A1A; 
                    color: black; text-align: center; font-weight: bold; }
                    QProgressBar::chunk { background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #F37804, stop:1 #FFD700); border-radius: 8px; }
                """
                )

        # --- SOUND BEIM ÖFFNEN ---
        if "safe_play" in globals():
            safe_play("dialog-information.oga")

        # 2. REGENBOGEN-PROGRESS STARTEN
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
                    border-radius: 6px; background-color: #111; color: black; font-size: 15pt;
                }}
                QProgressBar::chunk {{ background-color: {rainbow}; border-radius: 4px; }}
            """
            )
            pbar.setFormat(f"👤 {T_SAVING} %p%")
            pbar.setValue(20)
            pbar.show()
            QApplication.processEvents()

        # 3. DIALOG KONFIGURIEREN
        dialog = QInputDialog(self)
        dialog.setWindowTitle(T_TITLE)
        dialog.setLabelText(T_LABEL)
        dialog.setTextValue(current_author)
        dialog.setOkButtonText("OK")
        dialog.setCancelButtonText(_git_rest_text(self, "message_1359"))

        if dialog.exec():
            new_name = dialog.textValue().strip()
            if new_name:
                if pbar:
                    pbar.setValue(60)
                self.patch_modifier = new_name

                if hasattr(self, "cfg"):
                    self.cfg["patch_modifier"] = self.patch_modifier
                    try:
                        if "save_config" in globals():
                            globals()["save_config"](self.cfg, gui_instance=self)

                        if hasattr(self, "update_language"):
                            self.update_language()

                        # --- ERFOLG ---
                        if "safe_play" in globals():
                            safe_play("complete.oga")
                        if pbar:
                            pbar.setValue(100)
                            pbar.setFormat(f"✅ {T_DONE}")
                            QApplication.processEvents()

                    except Exception as e:
                        if "safe_play" in globals():
                            safe_play("dialog-error.oga")
                        if pbar:
                            pbar.setStyleSheet(
                                "QProgressBar { color: red; font-weight: 900; }"
                            )

                # Auto-Reset nach Erfolg
                QTimer.singleShot(3000, restore_style)
        else:
            # --- 4. SPEZIELLER ABBRUCH-ABLAUF ---
            if "safe_play" in globals():
                safe_play("dialog-warning.oga")

            if pbar:
                # Erst auf 100% füllen (Regenbogen)
                pbar.setValue(100)
                pbar.setFormat("100%")
                pbar.repaint()
                QApplication.processEvents()

                # Nach 400ms: Auf 0 setzen und rote Meldung zeigen
                def show_cancel_msg():
                    pbar.setValue(0)
                    pbar.setFormat(f"❌ {T_CANCEL}")
                    # Rotes Highlight für den Fehler/Abbruch
                    pbar.setStyleSheet(
                        f"""
                        QProgressBar {{ 
                            text-align: center; color: red; font-weight: 900; 
                            font-size: 15pt; border: 2px solid red; background: #111; 
                        }}
                    """
                    )
                    pbar.repaint()
                    QApplication.processEvents()
                    # Nach weiteren 2 Sekunden endgültiger Reset zu Orange/Gold
                    QTimer.singleShot(2000, restore_style)

                QTimer.singleShot(400, show_cancel_msg)

    def commit_value_changed(self, value):
        """Speichert die Commit-Anzahl über den zentralen Config-Manager."""
        try:
            value = max(1, min(int(value), 1000))
            saved = save_config(
                {"commit_count": value},
                gui_instance=self,
                silent=True,
            )
            if not saved:
                raise RuntimeError("Die Konfiguration konnte nicht gespeichert werden.")

            self.append_info(
                self.info_text,
                _git_rest_text(self, "commit_count_saved", count=value),
                "success",
            )
        except Exception as exc:
            self.append_info(
                self.info_text,
                _git_rest_text(self, "commit_count_save_error", detail=exc),
                "error",
            )

    def run_git_pull(self):
        """Führt das Git-Update aus und nutzt die vorhandene append_info Logik."""
        try:
            # Git Pull ausführen und Output abfangen
            process = subprocess.run(
                ["git", "-C", TEMP_REPO, "pull"],
                capture_output=True,
                text=True,
                check=True,
            )

            # OSCam-Revision nach erfolgreichem Git-Pull aktualisieren
            revision = self.get_local_revision()

            if revision and str(revision).isdigit():
                self.append_info(
                    _git_rest_text(self, "revision_updated_direct", revision=revision),
                    "success",
                )

            self.header_label.setText(_git_rest_text(self, "system_current"))

            # Erfolgsmeldung in den Infoscreen (Level 'success' für Grün)
            self.append_info(_git_rest_text(self, "repository_update_success"), "success")

            # Falls Git Änderungen meldet, diese als 'white' oder 'raw' anzeigen
            if process.stdout and "Already up to date" not in process.stdout:
                self.append_info(process.stdout.strip(), "white")
            self.start_oscam_update_check()

        except subprocess.CalledProcessError as e:
            self.header_label.setText(_git_rest_text(self, "update_failed_header"))
            # Fehlermeldung in den Infoscreen (Level 'error' für Rot)
            self.append_info(_git_rest_text(self, "git_stderr_error", detail=e.stderr.strip()), "error")

        except Exception as e:
            self.header_label.setText(_git_rest_text(self, "error_header"))
            self.append_info(_git_rest_text(self, "unexpected_git_error", detail=str(e)), "error")

    def log_to_info(self, message, color="white"):
        """Hilfsmethode zum Schreiben in den Infoscreen (QTextEdit)."""
        # Falls dein QTextEdit 'infoscreen' heißt:
        timestamp = QDateTime.currentDateTime().toString("hh:mm:ss")
        html_text = f'<span style="color:gray;">[{timestamp}]</span> <span style="color:{color};">{message}</span>'
        self.infoscreen.append(html_text)
        # Automatisch nach unten scrollen
        self.infoscreen.moveCursor(QTextCursor.MoveOperation.End)

    def check_for_new_commit(self):
            """
            Prüft den aktuellsten Commit von Streamboard.

            Der Netzwerk/Git-Check läuft in einem QThread,
            damit die PyQt-Oberfläche nicht einfriert.

            Repository:
                https://git.streamboard.tv/common/oscam.git
            Branch:
                master
            """

            from PyQt6.QtCore import QThread, pyqtSignal
            from PyQt6.QtWidgets import QMessageBox, QApplication
            import subprocess

            # ---------------------------------------------------------
            # Final Label verstecken
            # ---------------------------------------------------------
            if hasattr(self, "hide_final_label"):
                self.hide_final_label()

            # ---------------------------------------------------------
            # Sprache
            # ---------------------------------------------------------
            lang = getattr(self, "LANG", "de").lower()
            self.TEXT = globals().get("TEXTS", {}).get(lang, {})
            is_de = lang.startswith("de")

            # ---------------------------------------------------------
            # ProgressBar
            # ---------------------------------------------------------
            pbar = getattr(self, "progress_bar", None)

            rainbow = (
                "qlineargradient("
                "x1:0, y1:0, x2:1, y2:0, "
                "stop:0 #FF0000, "
                "stop:0.2 #FF7F00, "
                "stop:0.4 #FFFF00, "
                "stop:0.6 #00FF00, "
                "stop:0.8 #0000FF, "
                "stop:1 #8B00FF)"
            )

            def set_progress(value, text=None):
                if pbar is None:
                    return

                pbar.setStyleSheet(
                    f"""
                    QProgressBar {{
                        text-align: center;
                        font-weight: bold;
                        border: 2px solid #222;
                        border-radius: 6px;
                        background-color: #111;
                        color: black;
                        font-size: 15pt;
                    }}

                    QProgressBar::chunk {{
                        background-color: {rainbow};
                        border-radius: 4px;
                    }}
                    """
                )

                pbar.setValue(value)

                if text is not None:
                    pbar.setFormat(text)

                pbar.show()
                QApplication.processEvents()

            def finalize_pbar(text, visible_seconds=3):
                if pbar is None:
                    return

                pbar.setStyleSheet(
                    f"""
                    QProgressBar {{
                        text-align: center;
                        font-weight: bold;
                        border: 2px solid #222;
                        border-radius: 6px;
                        background-color: #111;
                        color: black;
                        font-size: 15pt;
                    }}

                    QProgressBar::chunk {{
                        background-color: {rainbow};
                        border-radius: 4px;
                    }}
                    """
                )

                pbar.setValue(100)
                pbar.setFormat(text)

                from PyQt6.QtCore import QTimer

                def clear_bar():
                    if pbar is None:
                        return

                    pbar.setStyleSheet(
                        """
                        QProgressBar {
                            text-align: center;
                            font-weight: bold;
                            border: 2px solid #222;
                            border-radius: 6px;
                            background-color: #111;
                            color: black;
                            font-size: 15pt;
                        }

                        QProgressBar::chunk {
                            background-color: transparent;
                        }
                        """
                    )

                    pbar.setValue(0)
                    pbar.setFormat("")

                QTimer.singleShot(
                    visible_seconds * 1000,
                    clear_bar
                )

            # ---------------------------------------------------------
            # Git Worker
            # ---------------------------------------------------------
            class CommitWorker(QThread):

                success = pyqtSignal(str)
                error = pyqtSignal(str)

            
                def run(self):
                    sources = [
                        (
                            "Streamboard",
                            "https://git.streamboard.tv/common/oscam.git"
                        ),
                        (
                            "GitHub-Fallback",
                            "https://github.com/speedy005/oscam-git"
                        ),
                    ]

                    errors = []

                    for source_name, repo_url in sources:
                        try:
                            print(
                                f"[COMMIT] Prüfe Quelle: {repo_url}",
                                flush=True
                            )

                            result = subprocess.run(
                                [
                                    "git",
                                    "ls-remote",
                                    repo_url,
                                    "refs/heads/master"
                                ],
                                capture_output=True,
                                text=True,
                                encoding="utf-8",
                                errors="replace",
                                timeout=10
                            )

                            if result.returncode != 0:
                                error_text = (
                                    result.stderr.strip()
                                    or "git ls-remote fehlgeschlagen."
                                )

                                errors.append(
                                    f"{source_name}: {error_text}"
                                )

                                print(
                                    f"[COMMIT] Quelle fehlgeschlagen: "
                                    f"{source_name}: {error_text}",
                                    flush=True
                                )
                                continue

                            output = result.stdout.strip()
                            parts = output.split()

                            if not parts:
                                errors.append(
                                    f"{source_name}: Kein Commit-Hash erhalten."
                                )
                                continue

                            commit_hash = parts[0].strip().lower()

                            if (
                                len(commit_hash) != 40
                                or any(
                                    c not in "0123456789abcdef"
                                    for c in commit_hash
                                )
                            ):
                                errors.append(
                                    f"{source_name}: Ungültiger Commit-Hash."
                                )
                                continue

                            print(
                                f"[COMMIT] Erfolgreiche Quelle: {source_name}",
                                flush=True
                            )
                            print(
                                f"[COMMIT] Remote-HEAD: {commit_hash}",
                                flush=True
                            )

                            if source_name != "Streamboard":
                                print(
                                    "[COMMIT] Streamboard nicht erreichbar. "
                                    "Ersatzquelle wurde verwendet.",
                                    flush=True
                                )

                            self.success.emit(commit_hash)
                            return

                        except subprocess.TimeoutExpired:
                            error_text = (
                                f"{source_name}: Zeitlimit von 10 Sekunden "
                                "überschritten."
                            )

                            errors.append(error_text)

                            print(
                                f"[COMMIT] TIMEOUT: {repo_url}",
                                flush=True
                            )

                        except FileNotFoundError:
                            self.error.emit(
                                "Git wurde nicht gefunden. "
                                "Bitte prüfen, ob Git installiert ist."
                            )
                            return

                        except Exception as e:
                            errors.append(f"{source_name}: {e}")

                            print(
                                f"[COMMIT] Fehler bei {source_name}: {e}",
                                flush=True
                            )

                    self.error.emit(
                        "Keine OSCam-Quelle konnte abgefragt werden:\n"
                        + "\n".join(errors)
                    )


            # ---------------------------------------------------------
            # Progress starten
            # ---------------------------------------------------------
            if pbar:
                set_progress(
                    10,
                    _git_rest_text(self, "message_1776")
                )

                set_progress(
                    30,
                    _git_rest_text(self, "message_1784")
                )

            # ---------------------------------------------------------
            # Worker erzeugen
            # ---------------------------------------------------------
            worker = CommitWorker(self)

            # Referenz behalten, damit Python den Thread nicht
            # vorzeitig freigibt.
            self._commit_check_worker = worker

            # ---------------------------------------------------------
            # Erfolgreicher Check
            # ---------------------------------------------------------
        
      
            def commit_received(newest_hash):

                try:
                    if pbar:
                        set_progress(75)

                    # -------------------------------------------------
                    # NEUER COMMIT VON STREAMBOARD
                    # -------------------------------------------------
                    new_hash = str(
                        newest_hash
                    ).strip().lower()

                    # -------------------------------------------------
                    # BISHERIGER AKTUELLER COMMIT AUS CONFIG
                    # -------------------------------------------------
                    old_hash = str(
                        self.cfg.get(
                            "last_stream_commit",
                            ""
                        )
                    ).strip().lower()

                    # -------------------------------------------------
                    # ANZEIGE
                    # -------------------------------------------------
                    new_display = (
                        new_hash[:8]
                        if new_hash
                        else "---"
                    )

                    old_display = (
                        old_hash[:8]
                        if old_hash
                        else "---"
                    )

                    # -------------------------------------------------
                    # TEXTE
                    # -------------------------------------------------
                    msg_new = self.TEXT.get(
                        "check_commit_new_found",
                        "Neuer Commit gefunden!"
                    )

                    msg_up = self.TEXT.get(
                        "check_commit_up_to_date",
                        "Kein neuer Commit vorhanden."
                    )

                    lbl_new = self.TEXT.get(
                        "check_commit_new_hash",
                        "Neu:"
                    )

                    lbl_old = self.TEXT.get(
                        "check_commit_old_hash",
                        "Alt:"
                    )

                    # -------------------------------------------------
                    # PRÜFEN
                    # -------------------------------------------------
                    is_new_commit = (
                        new_hash != old_hash
                    )

                    print(
                        "[COMMIT] Streamboard:",
                        new_hash,
                        flush=True
                    )

                    print(
                        "[COMMIT] bisher last_stream_commit:",
                        old_hash,
                        flush=True
                    )

                    print(
                        "[COMMIT] neuer Commit:",
                        is_new_commit,
                        flush=True
                    )

                    # =================================================
                    # NEUER COMMIT
                    # =================================================
                    if is_new_commit:

                        safe_play(
                            "complete.oga"
                        )

                        self.log_message(
                            "<span style='color:cyan;'>"
                            f"🆕 {msg_new} "
                            f"({new_display})"
                            "</span>"
                        )

                        info_text = (
                            f"{msg_new}\n\n"
                            f"{lbl_new} {new_display}\n"
                            f"{lbl_old} {old_display}"
                        )

                    # =================================================
                    # KEIN NEUER COMMIT
                    # =================================================
                    else:

                        safe_play(
                            "dialog-information.oga"
                        )

                        self.log_message(
                            "<span style='color:cyan;'>"
                            f"ℹ️ {msg_up} "
                            f"({new_display})"
                            "</span>"
                        )

                        info_text = (
                            f"{msg_up}\n\n"
                            f"{lbl_new} {new_display}\n"
                            f"{lbl_old} {old_display}"
                        )

                    # -------------------------------------------------
                    # DIALOG
                    # -------------------------------------------------
                    QMessageBox.information(
                        self,
                        self.TEXT.get(
                            "check_commit_title",
                            "OSCam Commit-Check"
                        ),
                        info_text
                    )

                
                    # =================================================
                    # COMMIT-HISTORIE AKTUALISIEREN
                    # NUR wenn tatsächlich ein neuer Commit vorhanden ist
                    # =================================================

                    if is_new_commit:

                        # Bisheriger aktueller Commit wird zum vorherigen
                        self.cfg[
                            "previous_stream_commit"
                        ] = old_hash

                        # Neuer Streamboard-Commit wird aktuell
                        self.cfg[
                            "last_stream_commit"
                        ] = new_hash

                        print(
                            "[COMMIT] Neuer Commit erkannt",
                            flush=True
                        )

                        print(
                            "[COMMIT] previous_stream_commit:",
                            self.cfg[
                                "previous_stream_commit"
                            ],
                            flush=True
                        )

                        print(
                            "[COMMIT] last_stream_commit:",
                            self.cfg[
                                "last_stream_commit"
                            ],
                            flush=True
                        )

                        # -------------------------------------------------
                        # CONFIG NUR BEI NEUEM COMMIT SPEICHERN
                        # -------------------------------------------------
                        save_config_func = globals().get(
                            "save_config"
                        )

                        if not save_config_func:
                            raise RuntimeError(
                                "save_config wurde nicht gefunden."
                            )

                        result = save_config_func(
                            self.cfg,
                            gui_instance=self,
                            silent=True
                        )

                        print(
                            "[COMMIT] save_config:",
                            result,
                            flush=True
                        )

                    else:

                        print(
                            "[COMMIT] Kein neuer Commit - "
                            "Historie bleibt unverändert.",
                            flush=True
                        )


                    # -------------------------------------------------
                    # CONFIG SPEICHERN
                    # -------------------------------------------------
                    save_config_func = globals().get(
                        "save_config"
                    )

                    if not save_config_func:
                        raise RuntimeError(
                            "save_config wurde nicht gefunden."
                        )

                    result = save_config_func(
                        self.cfg,
                        gui_instance=self,
                        silent=True
                    )

                    print(
                        "[COMMIT] save_config:",
                        result,
                        flush=True
                    )

                    # -------------------------------------------------
                    # PROGRESS
                    # -------------------------------------------------
                    if pbar:

                        if is_new_commit:

                            finalize_pbar(
                                f"🆕 {msg_new}",
                                3
                            )

                        else:

                            finalize_pbar(
                                f"✅ {msg_up}",
                                3
                            )

                except Exception as e:

                    safe_play(
                        "dialog-error.oga"
                    )

                    error_text = str(e)

                    self.log_message(
                        "<span style='color:red;'>"
                        f"❌ {error_text}"
                        "</span>"
                    )

                    QMessageBox.critical(
                        self,
                        self.TEXT.get(
                            "check_commit_title",
                            "OSCam Commit-Check"
                        ),
                        error_text
                    )

                    if pbar:
                        finalize_pbar(
                            "❌ Fehler"
                        )






            # ---------------------------------------------------------
            # Fehler vom Worker
            # ---------------------------------------------------------
            def commit_error(error_text):

                safe_play(
                    "dialog-error.oga"
                )

                err_lbl = self.TEXT.get(
                    "check_commit_error",
                    "Fehler beim Check:"
                )

                self.log_message(
                    "<span style='color:red;'>"
                    f"❌ {err_lbl} {error_text}"
                    "</span>"
                )

                QMessageBox.critical(
                    self,
                    self.TEXT.get(
                        "check_commit_title",
                        "OSCam Commit-Check"
                    ),
                    f"{err_lbl}\n{error_text}"
                )

                if pbar:
                    finalize_pbar(
                        "❌ Fehler"
                    )

            # ---------------------------------------------------------
            # Signale verbinden
            # ---------------------------------------------------------
            worker.success.connect(
                commit_received
            )

            worker.error.connect(
                commit_error
            )

            # ---------------------------------------------------------
            # Thread nach Ende aufräumen
            # ---------------------------------------------------------
            def worker_finished():
                self._commit_check_worker = None

            worker.finished.connect(
                worker_finished
            )

            # ---------------------------------------------------------
            # Start
            # ---------------------------------------------------------
            worker.start()

    def check_emu_credentials(self):
        cfg = load_github_config()
        if not all([cfg.get("emu_repo_url"), cfg.get("username"), cfg.get("token")]):
            lang = getattr(self, "LANG", LANG)
            self.append_info(
                self.info_text,
                TEXTS[lang].get(
                    "github_emu_credentials_missing", "GitHub-Emu-Zugangsdaten fehlen!"
                ),
                "warning",
            )

    def edit_emu_github_config(self, info_widget=None, progress_callback=None):
        """
        Öffnet den GitHub-Konfigurationsdialog mit Regenbogen-ProgressBar,
        schwarzer Schrift, Sound und zweisprachigem UI.
        """
        from PyQt6.QtWidgets import QFormLayout, QLabel, QDialogButtonBox, QApplication
        from PyQt6.QtCore import QTimer

        # --- Final Label verstecken ---
        if hasattr(self, "hide_final_label"):
            self.hide_final_label()

        widget = info_widget or getattr(self, "info_text", None)
        pbar = getattr(self, "progress_bar", None)
        current_lang = str(getattr(self, "LANG", "de")).lower()[:2]
        is_de = current_lang == "de"

        # --- Styles ---
        rainbow = (
            "qlineargradient(x1:0, y1:0, x2:1, y2:0, "
            "stop:0.0 #FF0000, stop:0.2 #FF7F00, stop:0.4 #FFFF00, "
            "stop:0.6 #00FF00, stop:0.8 #0000FF, stop:1.0 #8B00FF);"
        )
        style_rainbow = f"""
            QProgressBar {{
                text-align: center;
                font-weight: bold;
                border: 2px solid #222;
                border-radius: 6px;
                background-color: #111;
                color: black;
                font-size: 11pt;
            }}
            QProgressBar::chunk {{
                background-color: {rainbow};
                border-radius: 4px;
            }}
        """
        style_fade = """
            QProgressBar {
                text-align: center;
                font-weight: bold;
                border: 2px solid #222;
                border-radius: 6px;
                background-color: #111;
                color: black;
                font-size: 11pt;
            }
            QProgressBar::chunk { background-color: transparent; }
        """

        # --- Helper-Funktionen ---
        def set_progress(val, txt=None):
            if pbar:
                pbar.setStyleSheet(style_rainbow)
                pbar.setValue(val)
                pbar.setFormat(txt if txt else "%p%")
                pbar.show()
            if progress_callback:
                try:
                    progress_callback(val)
                except:
                    pass
            QApplication.processEvents()

        def finalize_pbar(text, visible_seconds=3):
            if pbar:
                pbar.setValue(100)
                pbar.setFormat(text)
                QTimer.singleShot(
                    visible_seconds * 1000, lambda: pbar.setStyleSheet(style_fade)
                )
                QTimer.singleShot(visible_seconds * 1000, lambda: pbar.setValue(0))
                if progress_callback:
                    QTimer.singleShot(
                        visible_seconds * 1000, lambda: progress_callback(0)
                    )

        def play_sound(action="open"):
            if "safe_play" in globals():
                sound_map = {"open": "dialog-information.oga", "save": "complete.oga"}
                safe_play(sound_map.get(action, "complete.oga"))

        def get_txt(key, default=""):
            lang_pkg = TEXTS.get(current_lang, TEXTS.get("de", {}))
            return lang_pkg.get(key, default)

        # --- Start Progress ---
        set_progress(
            20,
            "⏳ "
            + (
                get_txt("loading_config", "Konfiguration wird geladen...") if is_de else _git_rest_text(self, "config_loading_status")
            ),
        )
        play_sound("open")

        dialog = GithubConfigDialog(self)
        set_progress(50)

        # UI Texte anpassen
        layout = dialog.layout()
        if isinstance(layout, QFormLayout):
            mapping = [
                (dialog.patch_repo, "patch_repo_label", "Patch Repo:"),
                (dialog.patch_branch, "patch_branch_label", "Patch Branch:"),
                (dialog.emu_repo, "emu_repo_label", "EMU Repo:"),
                (dialog.emu_branch, "emu_branch_label", "EMU Branch:"),
                (dialog.username, "github_username_label", "GitHub User:"),
                (dialog.token, "github_token_label", "Token:"),
                (dialog.user_name, "github_user_name_label", "Git Name:"),
                (dialog.user_email, "github_user_email_label", "Git Email:"),
            ]
            for field, key, default in mapping:
                label = layout.labelForField(field)
                if label and isinstance(label, QLabel):
                    label.setText(get_txt(key, default))

        # Buttons anpassen
        button_box = dialog.findChild(QDialogButtonBox)
        if button_box:
            save_btn = button_box.button(QDialogButtonBox.StandardButton.Save)
            cancel_btn = button_box.button(QDialogButtonBox.StandardButton.Cancel)
            if save_btn:
                save_btn.setText(get_txt("save", "Speichern"))
            if cancel_btn:
                cancel_btn.setText(get_txt("cancel", "Abbrechen"))

        set_progress(
            80, "🔧 " + (get_txt("config_ready", "Bereit") if is_de else _git_rest_text(self, "config_ready_status"))
        )

        # --- Dialog ausführen ---
        if dialog.exec():
            msg = get_txt("github_config_saved", "GitHub Konfiguration gespeichert.")
            self.append_info(widget, msg, "success")
            play_sound("save")
            finalize_pbar(
                "✅ " + (get_txt("saved", "Gespeichert!") if is_de else _git_rest_text(self, "config_saved_status"))
            )
        else:
            finalize_pbar("%p%")

