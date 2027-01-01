"""Qt-free command-line entry point for OSCam Patch Manager 3.4.1."""
from __future__ import annotations

import argparse
import json
import locale
import os
from pathlib import Path
import platform
import sys

from application_services import ApplicationServices, ConfigurationError, PatchApplicationError, ServiceError
from paths import APP_PATHS, APP_VERSION, project_backup_dir
from platform_services import PlatformInfo
from rule_updates import RuleError, candidate as rule_candidate
from rule_update_ui import label as rule_label

LANGUAGES = ("de", "en", "it", "pl", "tr", "gr")
MESSAGES = {
    "de": {"title":"OSCam Patch Manager CLI", "version":"Version", "doctor":"Systemdiagnose", "config":"Konfiguration", "sources":"Quellen", "patch":"Patch", "backup":"Sicherungen", "ok":"OK", "missing":"FEHLT", "yes":"Ja", "no":"Nein", "empty":"Keine Einträge.", "source_not_git":"Kein Git-Arbeitsbaum.", "unsafe":"Sicherheitsprüfung fehlgeschlagen", "error":"Fehler", "root":"CLI-Aktionen müssen als normaler Benutzer laufen."},
    "en": {"title":"OSCam Patch Manager CLI", "version":"Version", "doctor":"System diagnosis", "config":"Configuration", "sources":"Sources", "patch":"Patch", "backup":"Backups", "ok":"OK", "missing":"MISSING", "yes":"Yes", "no":"No", "empty":"No entries.", "source_not_git":"Not a Git worktree.", "unsafe":"Security check failed", "error":"Error", "root":"CLI actions must run as a regular user."},
    "it": {"title":"OSCam Patch Manager CLI", "version":"Versione", "doctor":"Diagnostica di sistema", "config":"Configurazione", "sources":"Sorgenti", "patch":"Patch", "backup":"Backup", "ok":"OK", "missing":"MANCANTE", "yes":"Sì", "no":"No", "empty":"Nessuna voce.", "source_not_git":"Non è un'area di lavoro Git.", "unsafe":"Controllo di sicurezza non riuscito", "error":"Errore", "root":"Le azioni CLI devono essere eseguite come utente normale."},
    "pl": {"title":"OSCam Patch Manager CLI", "version":"Wersja", "doctor":"Diagnostyka systemu", "config":"Konfiguracja", "sources":"Źródła", "patch":"Patch", "backup":"Kopie zapasowe", "ok":"OK", "missing":"BRAK", "yes":"Tak", "no":"Nie", "empty":"Brak wpisów.", "source_not_git":"To nie jest katalog roboczy Git.", "unsafe":"Kontrola bezpieczeństwa nie powiodła się", "error":"Błąd", "root":"Polecenia CLI muszą działać jako zwykły użytkownik."},
    "tr": {"title":"OSCam Patch Manager CLI", "version":"Sürüm", "doctor":"Sistem tanılaması", "config":"Yapılandırma", "sources":"Kaynaklar", "patch":"Yama", "backup":"Yedekler", "ok":"Tamam", "missing":"EKSİK", "yes":"Evet", "no":"Hayır", "empty":"Kayıt yok.", "source_not_git":"Git çalışma ağacı değil.", "unsafe":"Güvenlik denetimi başarısız", "error":"Hata", "root":"CLI işlemleri normal kullanıcı olarak çalıştırılmalıdır."},
    "gr": {"title":"OSCam Patch Manager CLI", "version":"Έκδοση", "doctor":"Διαγνωστικός έλεγχος συστήματος", "config":"Ρυθμίσεις", "sources":"Πηγές", "patch":"Patch", "backup":"Αντίγραφα ασφαλείας", "ok":"OK", "missing":"ΛΕΙΠΕΙ", "yes":"Ναι", "no":"Όχι", "empty":"Δεν υπάρχουν εγγραφές.", "source_not_git":"Δεν είναι χώρος εργασίας Git.", "unsafe":"Ο έλεγχος ασφαλείας απέτυχε", "error":"Σφάλμα", "root":"Οι ενέργειες CLI πρέπει να εκτελούνται ως κανονικός χρήστης."},
}

for _lang, _values in {
    'de': ('Build', 'verifizierten OSCam-Testbuild vorschauen/ausführen (temporär, keine Aktivierung)', 'Git-Repository', 'vollständiger Basis-Commit', 'Ziel-Tree', 'EMU-Version 802 oder 803', 'optionale CSS-Datei', 'nur Vorschau; zum Testbuild mit --confirm-token wiederholen'),
    'en': ('Build', 'preview/run a verified disposable OSCam test build (never activated)', 'Git repository', 'full base commit', 'target tree', 'EMU version 802 or 803', 'optional CSS file', 'preview only; repeat with --confirm-token to run'),
    'it': ('Build', 'anteprima/esecuzione di una compilazione OSCam temporanea verificata (mai attivata)', 'repository Git', 'commit base completo', 'albero obiettivo', 'versione EMU 802 o 803', 'file CSS facoltativo', 'solo anteprima; ripetere con --confirm-token per compilare'),
    'pl': ('Build', 'podgląd/uruchomienie zweryfikowanej kompilacji testowej OSCam (bez aktywacji)', 'repozytorium Git', 'pełny commit bazowy', 'docelowe drzewo', 'wersja EMU 802 lub 803', 'opcjonalny plik CSS', 'tylko podgląd; powtórz z --confirm-token, aby uruchomić'),
    'tr': ('Build', 'doğrulanmış geçici OSCam test derlemesini önizle/çalıştır (etkinleştirilmez)', 'Git deposu', 'tam taban commit', 'hedef ağacı', 'EMU sürümü 802 veya 803', 'isteğe bağlı CSS dosyası', 'yalnızca önizleme; derleme için --confirm-token ile tekrarlayın'),
    'gr': ('Build', 'προεπισκόπηση/εκτέλεση επαληθευμένης προσωρινής δοκιμαστικής μεταγλώττισης OSCam (χωρίς ενεργοποίηση)', 'αποθετήριο Git', 'πλήρες commit βάσης', 'δέντρο στόχου', 'έκδοση EMU 802 ή 803', 'προαιρετικό αρχείο CSS', 'μόνο προεπισκόπηση· επανάληψη με --confirm-token για εκτέλεση'),
}.items():
    MESSAGES[_lang]["build"] = _values[0]

for _lang, _text in {'de': 'Nur Vorschau; zum Testbuild mit --confirm-token TOKEN wiederholen.', 'en': 'Preview only; repeat with --confirm-token TOKEN to run the test build.', 'it': 'Solo anteprima; ripetere con --confirm-token TOKEN per eseguire la prova.', 'pl': 'Tylko podgląd; powtórz z --confirm-token TOKEN, aby uruchomić test.', 'tr': 'Yalnızca önizleme; test için --confirm-token TOKEN ile tekrarlayın.', 'gr': 'Μόνο προεπισκόπηση· επαναλάβετε με --confirm-token TOKEN για τη δοκιμή.'}.items():
    MESSAGES[_lang]["build_preview"] = _text


_GITHUB_UPLOAD_TEXTS = {
    "de": {"github_upload":"GitHub-Upload", "github_upload_help":"gepruefte Commit(s) nach Vorschau und Bestaetigung hochladen", "github_upload_preview":"Nur Vorschau. Zum Upload denselben Befehl mit --confirm-token TOKEN und OSCAM_GITHUB_USERNAME/OSCAM_GITHUB_TOKEN wiederholen."},
    "en": {"github_upload":"GitHub upload", "github_upload_help":"upload reviewed commit(s) after preview and confirmation", "github_upload_preview":"Preview only. Repeat with --confirm-token TOKEN and OSCAM_GITHUB_USERNAME/OSCAM_GITHUB_TOKEN to upload."},
    "it": {"github_upload":"Caricamento GitHub", "github_upload_help":"carica commit verificati dopo anteprima e conferma", "github_upload_preview":"Solo anteprima. Ripetere con --confirm-token TOKEN e OSCAM_GITHUB_USERNAME/OSCAM_GITHUB_TOKEN."},
    "pl": {"github_upload":"Przesyłanie do GitHub", "github_upload_help":"wyślij sprawdzone commity po podglądzie i potwierdzeniu", "github_upload_preview":"Tylko podgląd. Aby wysłać, powtórz z --confirm-token TOKEN i OSCAM_GITHUB_USERNAME/OSCAM_GITHUB_TOKEN."},
    "tr": {"github_upload":"GitHub yükleme", "github_upload_help":"önizleme ve onaydan sonra doğrulanmış commitleri yükle", "github_upload_preview":"Yalnızca önizleme. Yüklemek için --confirm-token TOKEN ve OSCAM_GITHUB_USERNAME/OSCAM_GITHUB_TOKEN ile tekrarlayın."},
    "gr": {"github_upload":"Μεταφόρτωση GitHub", "github_upload_help":"μεταφόρτωση ελεγμένων commit μετά από προεπισκόπηση και επιβεβαίωση", "github_upload_preview":"Μόνο προεπισκόπηση. Επαναλάβετε με --confirm-token TOKEN και OSCAM_GITHUB_USERNAME/OSCAM_GITHUB_TOKEN."},
}
for _locale, _values in _GITHUB_UPLOAD_TEXTS.items():
    MESSAGES[_locale].update(_values)


_HELP_TEXT = {
    "de": {"help_lang":"Sprache: de/en/it/pl/tr/gr", "help_json":"JSON-Ausgabe", "help_strict":"Git ab 2.40 mit beiden Merge-Verfahren prüfen", "incompatible_git":"Git nicht kompatibel", "help_config_show":"Konfiguration anzeigen (Geheimnisse werden ausgeblendet)", "help_sources_status":"Git-Status lesend anzeigen", "help_patch_inspect":"Patchdatei begrenzt prüfen und SHA256 anzeigen", "help_backup_list":"Reguläre Sicherungsdateien auflisten"},
    "en": {"help_lang":"Language: de/en/it/pl/tr/gr", "help_json":"emit JSON", "help_strict":"check Git 2.40 or newer and both merge modes", "incompatible_git":"Incompatible Git", "help_config_show":"show configuration (secrets redacted)", "help_sources_status":"read Git status", "help_patch_inspect":"inspect a bounded patch file and show SHA256", "help_backup_list":"list regular backup files"},
    "it": {"help_lang":"Lingua: de/en/it/pl/tr/gr", "help_json":"emetti JSON", "help_strict":"verifica Git 2.40 o successivo e entrambe le modalità di merge", "incompatible_git":"Git non compatibile", "help_config_show":"mostra la configurazione (segreti nascosti)", "help_sources_status":"mostra lo stato Git in sola lettura", "help_patch_inspect":"esamina un patch limitato e mostra SHA256", "help_backup_list":"elenca i file di backup regolari"},
    "pl": {"help_lang":"Język: de/en/it/pl/tr/gr", "help_json":"zwróć JSON", "help_strict":"sprawdź Git w wersji co najmniej 2.40 i oba tryby scalania", "incompatible_git":"Niezgodna wersja Git", "help_config_show":"pokaż konfigurację (sekrety ukryte)", "help_sources_status":"pokaż status Git tylko do odczytu", "help_patch_inspect":"sprawdź ograniczony plik patch i pokaż SHA256", "help_backup_list":"wyświetl zwykłe pliki kopii zapasowych"},
    "tr": {"help_lang":"Dil: de/en/it/pl/tr/gr", "help_json":"JSON çıktısı ver", "help_strict":"Git 2.40 veya daha yeni bir sürümü ve her iki birleştirme yöntemini denetle", "incompatible_git":"Git uyumlu değil", "help_config_show":"yapılandırmayı göster (gizli bilgiler maskelenir)", "help_sources_status":"Git durumunu salt okunur göster", "help_patch_inspect":"sınırlandırılmış yama dosyasını incele ve SHA256 göster", "help_backup_list":"normal yedek dosyalarını listele"},
    "gr": {"help_lang":"Γλώσσα: de/en/it/pl/tr/gr", "help_json":"έξοδος JSON", "help_strict":"έλεγχος του Git 2.40 ή νεότερου και των δύο τρόπων συγχώνευσης", "incompatible_git":"Μη συμβατή έκδοση Git", "help_config_show":"προβολή ρυθμίσεων (απόκρυψη μυστικών)", "help_sources_status":"προβολή κατάστασης Git μόνο για ανάγνωση", "help_patch_inspect":"έλεγχος περιορισμένου patch και εμφάνιση SHA256", "help_backup_list":"λίστα κανονικών αρχείων αντιγράφων"},
}
for _locale, _text in {'de': 'Testbuild in gepruefter temporaerer Quelle; zuerst Vorschau, danach bestaetigter Lauf', 'en': 'test build in verified disposable source; preview then confirmed run', 'it': 'compilazione di prova in sorgente temporanea verificata; prima anteprima, poi conferma', 'pl': 'kompilacja testowa w zweryfikowanym katalogu tymczasowym; najpierw podgląd, potem potwierdzenie', 'tr': 'doğrulanmış geçici kaynakta test derlemesi; önce önizleme, sonra onay', 'gr': 'δοκιμαστική μεταγλώττιση σε επαληθευμένη προσωρινή πηγή· πρώτα προεπισκόπηση, μετά επιβεβαίωση'}.items():
    _HELP_TEXT[_locale]["help_build_test"] = _text
for _locale, _values in _HELP_TEXT.items():
    MESSAGES[_locale].update(_values)

_PHASE4_TEXTS = {
    "de": {"help_config_set":"Wert sicher ändern: erst Vorschau, dann Bestätigungstoken", "help_config_remove":"Wert sicher entfernen: erst Vorschau, dann Bestätigungstoken", "help_config_value":"Wert als JSON (z. B. \"en\", 750, true)", "preview":"Vorschau", "current":"Aktuell", "proposed":"Vorgeschlagen", "remove":"Entfernen", "confirm_token":"Bestätigungstoken", "confirmation_required":"Nur Vorschau. Zum Schreiben denselben Befehl mit --confirm-token TOKEN wiederholen.", "failure_config":"Diese Konfigurationsänderung ist ungültig oder nicht freigegeben.", "failure_integrity":"Die Integritätsprüfung ist fehlgeschlagen.", "failure_conflict":"Die Vorschau ist veraltet oder das Bestätigungstoken ungültig.", "failure_system":"Der Vorgang ist aufgrund eines Systemfehlers fehlgeschlagen."},
    "en": {"help_config_set":"safely change a value: preview first, then confirmation token", "help_config_remove":"safely remove a value: preview first, then confirmation token", "help_config_value":"value encoded as JSON (e.g. \"en\", 750, true)", "preview":"Preview", "current":"Current", "proposed":"Proposed", "remove":"Remove", "confirm_token":"Confirmation token", "confirmation_required":"Preview only. To write, repeat the same command with --confirm-token TOKEN.", "failure_config":"This configuration change is invalid or not permitted.", "failure_integrity":"The integrity check failed.", "failure_conflict":"The preview is stale or the confirmation token is invalid.", "failure_system":"The operation failed because of a system error."},
    "it": {"help_config_set":"modifica sicura: prima anteprima, poi token di conferma", "help_config_remove":"rimozione sicura: prima anteprima, poi token di conferma", "help_config_value":"valore codificato in JSON (es. \"en\", 750, true)", "preview":"Anteprima", "current":"Attuale", "proposed":"Proposto", "remove":"Rimuovi", "confirm_token":"Token di conferma", "confirmation_required":"Solo anteprima. Per scrivere, ripetere lo stesso comando con --confirm-token TOKEN.", "failure_config":"Questa modifica è non valida o non consentita.", "failure_integrity":"Il controllo d'integrità non è riuscito.", "failure_conflict":"L'anteprima è obsoleta o il token di conferma non è valido.", "failure_system":"Operazione non riuscita a causa di un errore di sistema."},
    "pl": {"help_config_set":"bezpieczna zmiana: najpierw podgląd, potem token potwierdzenia", "help_config_remove":"bezpieczne usuwanie: najpierw podgląd, potem token potwierdzenia", "help_config_value":"wartość w formacie JSON (np. \"en\", 750, true)", "preview":"Podgląd", "current":"Bieżące", "proposed":"Proponowane", "remove":"Usuń", "confirm_token":"Token potwierdzenia", "confirmation_required":"Tylko podgląd. Aby zapisać, powtórz polecenie z --confirm-token TOKEN.", "failure_config":"Ta zmiana konfiguracji jest nieprawidłowa lub niedozwolona.", "failure_integrity":"Kontrola integralności nie powiodła się.", "failure_conflict":"Podgląd jest nieaktualny lub token potwierdzenia jest nieprawidłowy.", "failure_system":"Operacja nie powiodła się z powodu błędu systemowego."},
    "tr": {"help_config_set":"güvenli değiştirme: önce önizleme, sonra onay belirteci", "help_config_remove":"güvenli kaldırma: önce önizleme, sonra onay belirteci", "help_config_value":"JSON olarak değer (ör. \"en\", 750, true)", "preview":"Önizleme", "current":"Geçerli", "proposed":"Önerilen", "remove":"Kaldır", "confirm_token":"Onay belirteci", "confirmation_required":"Yalnızca önizleme. Yazmak için aynı komutu --confirm-token TOKEN ile tekrarlayın.", "failure_config":"Bu yapılandırma değişikliği geçersiz veya izinsiz.", "failure_integrity":"Bütünlük denetimi başarısız oldu.", "failure_conflict":"Önizleme eski veya onay belirteci geçersiz.", "failure_system":"İşlem bir sistem hatası nedeniyle başarısız oldu."},
    "gr": {"help_config_set":"ασφαλής αλλαγή: πρώτα προεπισκόπηση, μετά token επιβεβαίωσης", "help_config_remove":"ασφαλής αφαίρεση: πρώτα προεπισκόπηση, μετά token επιβεβαίωσης", "help_config_value":"τιμή σε JSON (π.χ. \"en\", 750, true)", "preview":"Προεπισκόπηση", "current":"Τρέχουσα", "proposed":"Προτεινόμενη", "remove":"Αφαίρεση", "confirm_token":"Token επιβεβαίωσης", "confirmation_required":"Μόνο προεπισκόπηση. Για εγγραφή, επαναλάβετε την εντολή με --confirm-token TOKEN.", "failure_config":"Αυτή η αλλαγή ρυθμίσεων δεν είναι έγκυρη ή δεν επιτρέπεται.", "failure_integrity":"Ο έλεγχος ακεραιότητας απέτυχε.", "failure_conflict":"Η προεπισκόπηση είναι παλιά ή το token επιβεβαίωσης δεν είναι έγκυρο.", "failure_system":"Η λειτουργία απέτυχε λόγω σφάλματος συστήματος."},
}
_PATCH_APPLY_TEXTS = {
    "de": ("Git-Patch sicher anwenden: Vorschau und Bestätigungstoken", "Patchziel prüfen und Änderung vorschauen", "Nur Vorschau. Zum Anwenden denselben Befehl mit --confirm-token TOKEN wiederholen."),
    "en": ("safely apply a Git patch: preview and confirmation token", "validate target and preview patch application", "Preview only. To apply, repeat the same command with --confirm-token TOKEN."),
    "it": ("applica in sicurezza un patch Git: anteprima e token di conferma", "verifica la destinazione e mostra l'anteprima", "Solo anteprima. Per applicare, ripetere con --confirm-token TOKEN."),
    "pl": ("bezpieczne zastosowanie patcha Git: podgląd i token potwierdzenia", "sprawdź cel i wyświetl podgląd", "Tylko podgląd. Aby zastosować, powtórz z --confirm-token TOKEN."),
    "tr": ("Git yamasını güvenle uygula: önizleme ve onay belirteci", "hedefi doğrula ve uygulama önizlemesi yap", "Yalnızca önizleme. Uygulamak için --confirm-token TOKEN ile tekrarlayın."),
    "gr": ("ασφαλής εφαρμογή patch Git: προεπισκόπηση και token", "έλεγχος προορισμού και προεπισκόπηση εφαρμογής", "Μόνο προεπισκόπηση. Για εφαρμογή, επαναλάβετε με --confirm-token TOKEN."),
}
_BACKUP_TEXTS = {
    "de": {"help_backup_create":"sicheres Projektbackup erstellen: Vorschau, Bestätigung und Integritätsprüfung", "help_backup_verify":"Backup-Archiv und CRC prüfen", "backup_preview":"Nur Vorschau. Zum Erstellen denselben Befehl mit --confirm-token TOKEN wiederholen."},
    "en": {"help_backup_create":"create a safe project backup: preview, confirmation and integrity check", "help_backup_verify":"verify backup archive and CRC", "backup_preview":"Preview only. To create, repeat with --confirm-token TOKEN."},
    "it": {"help_backup_create":"crea un backup sicuro: anteprima, conferma e verifica d'integrità", "help_backup_verify":"verifica archivio di backup e CRC", "backup_preview":"Solo anteprima. Per creare, ripetere con --confirm-token TOKEN."},
    "pl": {"help_backup_create":"utwórz bezpieczną kopię: podgląd, potwierdzenie i kontrola integralności", "help_backup_verify":"sprawdź archiwum kopii i CRC", "backup_preview":"Tylko podgląd. Aby utworzyć, powtórz z --confirm-token TOKEN."},
    "tr": {"help_backup_create":"güvenli proje yedeği oluştur: önizleme, onay ve bütünlük denetimi", "help_backup_verify":"yedek arşivini ve CRC'yi doğrula", "backup_preview":"Yalnızca önizleme. Oluşturmak için --confirm-token TOKEN ile tekrarlayın."},
    "gr": {"help_backup_create":"δημιουργία ασφαλούς αντιγράφου: προεπισκόπηση, επιβεβαίωση και έλεγχος", "help_backup_verify":"έλεγχος αρχείου αντιγράφου και CRC", "backup_preview":"Μόνο προεπισκόπηση. Για δημιουργία, επαναλάβετε με --confirm-token TOKEN."},
}
_RESTORE_TEXTS = {
    "de": {"help_backup_restore":"ausgewählte Dateien nach Sicherheitsprüfung wiederherstellen", "help_backup_recover":"unterbrochene Wiederherstellung sicher zurückrollen", "backup_restore_preview":"Nur Vorschau. Zum Wiederherstellen mit --confirm-token TOKEN wiederholen.", "backup_recovery_preview":"Recovery-Vorschau. Zum Rückrollen mit --confirm-token TOKEN bestätigen."},
    "en": {"help_backup_restore":"restore selected files after safety checks", "help_backup_recover":"safely roll back an interrupted restore", "backup_restore_preview":"Preview only. Repeat with --confirm-token TOKEN to restore.", "backup_recovery_preview":"Recovery preview. Confirm rollback with --confirm-token TOKEN."},
    "it": {"help_backup_restore":"ripristina i file selezionati dopo i controlli di sicurezza", "help_backup_recover":"annulla in sicurezza un ripristino interrotto", "backup_restore_preview":"Solo anteprima. Ripetere con --confirm-token TOKEN per ripristinare.", "backup_recovery_preview":"Anteprima di ripristino. Confermare con --confirm-token TOKEN."},
    "pl": {"help_backup_restore":"przywróć wybrane pliki po kontroli bezpieczeństwa", "help_backup_recover":"bezpiecznie wycofaj przerwane przywracanie", "backup_restore_preview":"Tylko podgląd. Powtórz z --confirm-token TOKEN, aby przywrócić.", "backup_recovery_preview":"Podgląd odzyskiwania. Potwierdź wycofanie przez --confirm-token TOKEN."},
    "tr": {"help_backup_restore":"güvenlik kontrollerinden sonra seçili dosyaları geri yükle", "help_backup_recover":"kesilen geri yüklemeyi güvenle geri al", "backup_restore_preview":"Yalnızca önizleme. Geri yüklemek için --confirm-token TOKEN ile tekrarlayın.", "backup_recovery_preview":"Kurtarma önizlemesi. Geri almayı --confirm-token TOKEN ile onaylayın."},
    "gr": {"help_backup_restore":"επαναφορά επιλεγμένων αρχείων μετά από ελέγχους ασφαλείας", "help_backup_recover":"ασφαλής αναίρεση διακοπείσας επαναφοράς", "backup_restore_preview":"Μόνο προεπισκόπηση. Επαναλάβετε με --confirm-token TOKEN για επαναφορά.", "backup_recovery_preview":"Προεπισκόπηση ανάκαμψης. Επιβεβαιώστε με --confirm-token TOKEN."},
}
_UPDATE_TEXTS = {
    "de": {"update":"Aktualisierung", "help_update_stage":"Release signiert laden und privat ablegen; installiert wird nicht", "update_preview":"Nur Vorschau. Zum signierten Download denselben Befehl mit --confirm-token TOKEN wiederholen."},
    "en": {"update":"Update", "help_update_stage":"download and privately stage a signed release; does not install it", "update_preview":"Preview only. To download the signed release, repeat with --confirm-token TOKEN."},
    "it": {"update":"Aggiornamento", "help_update_stage":"scarica e archivia privatamente un release firmato; non installa", "update_preview":"Solo anteprima. Per scaricare il release firmato, ripetere con --confirm-token TOKEN."},
    "pl": {"update":"Aktualizacja", "help_update_stage":"pobierz i prywatnie odłóż podpisane wydanie; bez instalacji", "update_preview":"Tylko podgląd. Aby pobrać podpisane wydanie, powtórz z --confirm-token TOKEN."},
    "tr": {"update":"Güncelleme", "help_update_stage":"imzalı sürümü indirip özel alanda hazırla; kurulum yapmaz", "update_preview":"Yalnızca önizleme. İmzalı sürümü indirmek için --confirm-token TOKEN ile tekrarlayın."},
    "gr": {"update":"Ενημέρωση", "help_update_stage":"λήψη και ιδιωτική αποθήκευση υπογεγραμμένης έκδοσης· χωρίς εγκατάσταση", "update_preview":"Μόνο προεπισκόπηση. Για λήψη, επαναλάβετε με --confirm-token TOKEN."},
}
for _locale, _values in _UPDATE_TEXTS.items():
    MESSAGES[_locale].update(_values)
for _locale, _values in _BACKUP_TEXTS.items():
    MESSAGES[_locale].update(_values)
for _locale, _values in _RESTORE_TEXTS.items():
    MESSAGES[_locale].update(_values)
for _locale, _values in _PATCH_APPLY_TEXTS.items():
    MESSAGES[_locale].update({"help_patch_apply": _values[0], "patch_preview_only": _values[2]})
for _locale, _values in _PHASE4_TEXTS.items():
    MESSAGES[_locale].update(_values)

FIELDS = {
    "de": {"git_version":"Geprüfte Git-Version", "platform":"Plattform", "distribution":"Distribution", "architecture":"Architektur", "python":"Python", "python_implementation":"Python-Implementierung", "wsl":"WSL", "wslg":"WSLg", "display":"Anzeige", "elevated":"Erhöhte Rechte", "executables":"Programme", "status":"Status", "path":"Pfad", "is_git":"Git-Arbeitsbaum", "head":"HEAD", "dirty":"Änderungen", "status_porcelain_v1":"Git-Status", "bytes":"Bytes", "sha256":"SHA256", "diff_headers":"Diff-Header", "is_git_patch":"Git-Patch", "entries":"Einträge", "name":"Name", "version":"Version"},
    "en": {"git_version":"Verified Git version", "platform":"Platform", "distribution":"Distribution", "architecture":"Architecture", "python":"Python", "python_implementation":"Python implementation", "wsl":"WSL", "wslg":"WSLg", "display":"Display", "elevated":"Elevated", "executables":"Executables", "status":"Status", "path":"Path", "is_git":"Git worktree", "head":"HEAD", "dirty":"Changes", "status_porcelain_v1":"Git status", "bytes":"Bytes", "sha256":"SHA256", "diff_headers":"Diff headers", "is_git_patch":"Git patch", "entries":"Entries", "name":"Name", "version":"Version"},
    "it": {"git_version":"Versione Git verificata", "platform":"Piattaforma", "distribution":"Distribuzione", "architecture":"Architettura", "python":"Python", "python_implementation":"Implementazione Python", "wsl":"WSL", "wslg":"WSLg", "display":"Display", "elevated":"Privilegi elevati", "executables":"Eseguibili", "status":"Stato", "path":"Percorso", "is_git":"Worktree Git", "head":"HEAD", "dirty":"Modifiche", "status_porcelain_v1":"Stato Git", "bytes":"Byte", "sha256":"SHA256", "diff_headers":"Header diff", "is_git_patch":"Patch Git", "entries":"Voci", "name":"Nome", "version":"Versione"},
    "pl": {"git_version":"Sprawdzona wersja Git", "platform":"Platforma", "distribution":"Dystrybucja", "architecture":"Architektura", "python":"Python", "python_implementation":"Implementacja Pythona", "wsl":"WSL", "wslg":"WSLg", "display":"Wyświetlanie", "elevated":"Podwyższone uprawnienia", "executables":"Programy", "status":"Stan", "path":"Ścieżka", "is_git":"Repozytorium Git", "head":"HEAD", "dirty":"Zmiany", "status_porcelain_v1":"Stan Git", "bytes":"Bajty", "sha256":"SHA256", "diff_headers":"Nagłówki diff", "is_git_patch":"Patch Git", "entries":"Wpisy", "name":"Nazwa", "version":"Wersja"},
    "tr": {"git_version":"Doğrulanan Git sürümü", "platform":"Platform", "distribution":"Dağıtım", "architecture":"Mimari", "python":"Python", "python_implementation":"Python uygulaması", "wsl":"WSL", "wslg":"WSLg", "display":"Görüntü", "elevated":"Yükseltilmiş yetki", "executables":"Çalıştırılabilirler", "status":"Durum", "path":"Yol", "is_git":"Git çalışma ağacı", "head":"HEAD", "dirty":"Değişiklikler", "status_porcelain_v1":"Git durumu", "bytes":"Bayt", "sha256":"SHA256", "diff_headers":"Diff başlıkları", "is_git_patch":"Git yaması", "entries":"Kayıtlar", "name":"Ad", "version":"Sürüm"},
    "gr": {"git_version":"Επαληθευμένη έκδοση Git", "platform":"Πλατφόρμα", "distribution":"Διανομή", "architecture":"Αρχιτεκτονική", "python":"Python", "python_implementation":"Υλοποίηση Python", "wsl":"WSL", "wslg":"WSLg", "display":"Οθόνη", "elevated":"Αυξημένα δικαιώματα", "executables":"Εκτελέσιμα", "status":"Κατάσταση", "path":"Διαδρομή", "is_git":"Χώρος εργασίας Git", "head":"HEAD", "dirty":"Αλλαγές", "status_porcelain_v1":"Κατάσταση Git", "bytes":"Byte", "sha256":"SHA256", "diff_headers":"Κεφαλίδες diff", "is_git_patch":"Patch Git", "entries":"Εγγραφές", "name":"Όνομα", "version":"Έκδοση"},
}
_PHASE4_FIELDS = {
    "de": {"operation":"Vorgang", "current":"Aktuell", "proposed":"Vorgeschlagen", "remove":"Entfernen", "confirmation_token":"Bestätigungstoken", "confirmation_required":"Bestätigung erforderlich", "changed_keys":"Geänderte Schlüssel", "config":"Konfiguration"},
    "en": {"operation":"Operation", "current":"Current", "proposed":"Proposed", "remove":"Remove", "confirmation_token":"Confirmation token", "confirmation_required":"Confirmation required", "changed_keys":"Changed keys", "config":"Configuration"},
    "it": {"operation":"Operazione", "current":"Attuale", "proposed":"Proposto", "remove":"Rimuovi", "confirmation_token":"Token di conferma", "confirmation_required":"Conferma richiesta", "changed_keys":"Chiavi modificate", "config":"Configurazione"},
    "pl": {"operation":"Operacja", "current":"Bieżące", "proposed":"Proponowane", "remove":"Usuń", "confirmation_token":"Token potwierdzenia", "confirmation_required":"Wymagane potwierdzenie", "changed_keys":"Zmienione klucze", "config":"Konfiguracja"},
    "tr": {"operation":"İşlem", "current":"Geçerli", "proposed":"Önerilen", "remove":"Kaldır", "confirmation_token":"Onay belirteci", "confirmation_required":"Onay gerekli", "changed_keys":"Değiştirilen anahtarlar", "config":"Yapılandırma"},
    "gr": {"operation":"Ενέργεια", "current":"Τρέχουσα", "proposed":"Προτεινόμενη", "remove":"Αφαίρεση", "confirmation_token":"Token επιβεβαίωσης", "confirmation_required":"Απαιτείται επιβεβαίωση", "changed_keys":"Κλειδιά που άλλαξαν", "config":"Ρυθμίσεις"},
}
for _locale, _values in _PATCH_APPLY_TEXTS.items():
    FIELDS[_locale].update({"target": {"de":"Ziel", "en":"Target", "it":"Destinazione", "pl":"Cel", "tr":"Hedef", "gr":"Προορισμός"}[_locale],
                            "patch_sha256": "SHA256 patch", "head": "Git HEAD",
                            "filtered_gitlinks": {"de":"Ausgefilterte Submodule", "en":"Filtered submodules", "it":"Sottomoduli esclusi", "pl":"Pominięte submoduły", "tr":"Ayıklanan alt modüller", "gr":"Εξαιρεμένα υπομονάδες"}[_locale]})
for _locale in LANGUAGES:
    FIELDS[_locale].update({"destination": {"de":"Ziel", "en":"Destination", "it":"Destinazione", "pl":"Cel", "tr":"Hedef", "gr":"Προορισμός"}[_locale],
                            "inventory_sha256": {"de":"SHA256 Inventar", "en":"Inventory SHA256", "it":"SHA256 inventario", "pl":"SHA256 inwentarza", "tr":"Envanter SHA256", "gr":"SHA256 απογραφής"}[_locale],
                            "uncompressed_bytes": {"de":"Entpackte Bytes", "en":"Uncompressed bytes", "it":"Byte non compressi", "pl":"Bajty po rozpakowaniu", "tr":"Açılmış baytlar", "gr":"Αποσυμπιεσμένα byte"}[_locale],
                            "installed": {"de":"Installiert", "en":"Installed", "it":"Installato", "pl":"Zainstalowano", "tr":"Yüklendi", "gr":"Εγκαταστάθηκε"}[_locale]})
for _locale, _values in _PHASE4_FIELDS.items():
    FIELDS[_locale].update(_values)
for _locale, _values in {'de': {'repository': 'Git-Repository', 'git_executable': 'Git-Programm', 'base_commit': 'Basis-Commit', 'target_tree': 'Ziel-Tree', 'patch_sha256': 'Patch-SHA256', 'css_sha256': 'CSS-SHA256', 'mirror_source': 'Mirror-Quelle', 'output_policy': 'Ausgabe', 'binary_sha256': 'Testbinary-SHA256', 'activated': 'Aktiviert'}, 'en': {'repository': 'Git repository', 'git_executable': 'Git executable', 'base_commit': 'Base commit', 'target_tree': 'Target tree', 'patch_sha256': 'Patch SHA256', 'css_sha256': 'CSS SHA256', 'mirror_source': 'Mirror source', 'output_policy': 'Output', 'binary_sha256': 'Test binary SHA256', 'activated': 'Activated'}, 'it': {'repository': 'Repository Git', 'git_executable': 'Eseguibile Git', 'base_commit': 'Commit base', 'target_tree': 'Albero obiettivo', 'patch_sha256': 'SHA256 patch', 'css_sha256': 'SHA256 CSS', 'mirror_source': 'Sorgente mirror', 'output_policy': 'Output', 'binary_sha256': 'SHA256 binario di prova', 'activated': 'Attivato'}, 'pl': {'repository': 'Repozytorium Git', 'git_executable': 'Program Git', 'base_commit': 'Commit bazowy', 'target_tree': 'Drzewo docelowe', 'patch_sha256': 'SHA256 patcha', 'css_sha256': 'SHA256 CSS', 'mirror_source': 'Źródło mirror', 'output_policy': 'Wyjście', 'binary_sha256': 'SHA256 testowego pliku', 'activated': 'Aktywowano'}, 'tr': {'repository': 'Git deposu', 'git_executable': 'Git çalıştırılabilir dosyası', 'base_commit': 'Taban commit', 'target_tree': 'Hedef ağacı', 'patch_sha256': 'Yama SHA256', 'css_sha256': 'CSS SHA256', 'mirror_source': 'Ayna kaynağı', 'output_policy': 'Çıktı', 'binary_sha256': 'Test ikilisi SHA256', 'activated': 'Etkinleştirildi'}, 'gr': {'repository': 'Αποθετήριο Git', 'git_executable': 'Εκτελέσιμο Git', 'base_commit': 'Commit βάσης', 'target_tree': 'Δέντρο στόχου', 'patch_sha256': 'SHA256 patch', 'css_sha256': 'SHA256 CSS', 'mirror_source': 'Πηγή mirror', 'output_policy': 'Έξοδος', 'binary_sha256': 'SHA256 δοκιμαστικού δυαδικού', 'activated': 'Ενεργοποιήθηκε'}}.items():
    FIELDS[_locale].update(_values)

EXIT_OK = 0
EXIT_USAGE = 2
EXIT_PREREQUISITE = 3
EXIT_DENIED = 4
EXIT_SECURITY = EXIT_DENIED  # compatibility alias for existing callers
EXIT_INTEGRITY = 5
EXIT_CONFLICT = 6
EXIT_SYSTEM = 7
_SECRET_WORDS = ("password", "passwd", "token", "secret", "credential", "api_key", "private_key")


def _language(explicit=None):
    if explicit:
        value = explicit.lower()
    else:
        try:
            value = str(APP_PATHS.config_file and ApplicationServices(APP_PATHS).config.read().get("language", ""))
        except Exception:
            value = ""
        if not value:
            value = (os.environ.get("LC_ALL") or os.environ.get("LC_MESSAGES") or os.environ.get("LANG") or "en").split(".", 1)[0]
            value = value.replace("-", "_").split("_", 1)[0].lower()
    if value == "el":
        value = "gr"
    return value if value in LANGUAGES else "en"


def _redact(value):
    if isinstance(value, dict):
        return {key: (item if key == "confirmation_token" else
                      "<redacted>" if any(word in str(key).lower() for word in _SECRET_WORDS) else _redact(item))
                for key, item in value.items()}
    if isinstance(value, list):
        return [_redact(item) for item in value]
    return value


for _locale in LANGUAGES:
    FIELDS[_locale]["gui"] = "Qt / GUI"


def _parser(language):
    from installer_runtime import diagnostic
    m = MESSAGES[language]
    parser = argparse.ArgumentParser(prog="oscam-patch-manager --cli", description=m["title"])
    parser.add_argument("--lang", choices=LANGUAGES, default=language, help=m["help_lang"])
    parser.add_argument("--json", action="store_true", help=m["help_json"])
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("version", help=m["version"])
    doctor = commands.add_parser("doctor", help=m["doctor"])
    doctor.add_argument("--strict", action="store_true", help=m["help_strict"])
    doctor.add_argument("--gui", action="store_true", help=diagnostic(language, "help"))
    config = commands.add_parser("config", help=m["config"])
    config_commands = config.add_subparsers(dest="config_command", required=True)
    config_commands.add_parser("show", help=m["help_config_show"])
    config_set = config_commands.add_parser("set", help=m["help_config_set"])
    config_set.add_argument("key")
    config_set.add_argument("value", help=m["help_config_value"])
    config_set.add_argument("--confirm-token")
    config_remove = config_commands.add_parser("remove", help=m["help_config_remove"])
    config_remove.add_argument("key")
    config_remove.add_argument("--confirm-token")
    sources = commands.add_parser("sources", help=m["sources"])
    source_commands = sources.add_subparsers(dest="sources_command", required=True)
    status = source_commands.add_parser("status", help=m["help_sources_status"])
    status.add_argument("path", nargs="?", type=Path, default=APP_PATHS.workspace_dir)
    rules = commands.add_parser("rules", help=rule_label(language, "title"))
    actions = rules.add_subparsers(dest="rules_action", required=True)
    actions.add_parser("status", help=rule_label(language, "status"))
    install = actions.add_parser("update", help=rule_label(language, "online"))
    install.add_argument("--file", type=Path, help=rule_label(language, "file"))
    install.add_argument("--confirm-token", help=rule_label(language, "confirm"))
    patch = commands.add_parser("patch", help=m["patch"])
    patch_commands = patch.add_subparsers(dest="patch_command", required=True)
    inspect = patch_commands.add_parser("inspect", help=m["help_patch_inspect"])
    inspect.add_argument("path", nargs="?", type=Path, default=None)
    apply_patch = patch_commands.add_parser("apply", help=m["help_patch_apply"])
    apply_patch.add_argument("path", nargs="?", type=Path, default=None)
    apply_patch.add_argument("--target", required=True, type=Path)
    apply_patch.add_argument("--confirm-token")
    backup = commands.add_parser("backup", help=m["backup"])
    backup_sub = backup.add_subparsers(dest="backup_command", required=True)
    listing = backup_sub.add_parser("list", help=m["help_backup_list"])
    listing.add_argument("path", nargs="?", type=Path, default=project_backup_dir(APP_PATHS.install_dir))
    create_backup = backup_sub.add_parser("create", help=m["help_backup_create"])
    create_backup.add_argument("project", type=Path)
    create_backup.add_argument("--confirm-token")
    verify_backup = backup_sub.add_parser("verify", help=m["help_backup_verify"])
    verify_backup.add_argument("archive", type=Path)
    restore_backup = backup_sub.add_parser("restore", help=m["help_backup_restore"])
    restore_backup.add_argument("project", type=Path)
    restore_backup.add_argument("archive", type=Path)
    restore_backup.add_argument("paths", nargs="+")
    restore_backup.add_argument("--confirm-token")
    recover_backup = backup_sub.add_parser("recover", help=m["help_backup_recover"])
    recover_backup.add_argument("project", type=Path)
    recover_backup.add_argument("--confirm-token")
    update = commands.add_parser("update", help=m["update"])
    update_commands = update.add_subparsers(dest="update_command", required=True)
    stage_update = update_commands.add_parser("stage", help=m["help_update_stage"])
    stage_update.add_argument("--current", default=APP_VERSION)
    stage_update.add_argument("--latest")
    stage_update.add_argument("--full", action="store_true")
    stage_update.add_argument("--confirm-token")
    install_update = update_commands.add_parser("install", help=m["help_update_stage"])
    install_update.add_argument("project", type=Path)
    install_update.add_argument("--current", default=APP_VERSION)
    install_update.add_argument("--latest")
    install_update.add_argument("--confirm-token")
    github = commands.add_parser("github", help=m["github_upload"])
    github_commands = github.add_subparsers(dest="github_command", required=True)
    upload_github = github_commands.add_parser("upload", help=m["github_upload_help"])
    upload_github.add_argument("--repo", required=True, type=Path)
    upload_github.add_argument("--remote", required=True)
    upload_github.add_argument("--ref", action="append", required=True, metavar="BRANCH=COMMIT")
    upload_github.add_argument("--confirm-token")
    build = commands.add_parser("build", help=m["build"])
    build_commands = build.add_subparsers(dest="build_command", required=True)
    test_build = build_commands.add_parser("test", help=m["help_build_test"])
    test_build.add_argument("--repo", required=True, type=Path)
    test_build.add_argument("--base", required=True)
    test_build.add_argument("--tree", required=True)
    test_build.add_argument("--patch", required=True, type=Path)
    test_build.add_argument("--version", required=True, type=int, choices=(802, 803))
    test_build.add_argument("--css", type=Path)
    test_build.add_argument("--mirror-source")
    test_build.add_argument("--confirm-token")
    return parser


def _emit(value, *, as_json, language, stream=None):
    stream = stream or sys.stdout
    if as_json:
        print(json.dumps(value, ensure_ascii=False, sort_keys=True), file=stream)
    elif isinstance(value, dict):
        labels = FIELDS[language]
        messages = MESSAGES[language]
        for key, item in value.items():
            if isinstance(item, (dict, list)):
                item = json.dumps(item, ensure_ascii=False, sort_keys=True)
            elif isinstance(item, bool):
                item = messages["yes"] if item else messages["no"]
            if key == "status" and item in ("ok", "missing-git"):
                item = messages["ok"] if item == "ok" else messages["missing"]
            elif key == "status" and item == "missing-gui":
                from installer_runtime import diagnostic
                item = diagnostic(language, "failed")
            elif key == "status" and item == "incompatible-git":
                item = messages["incompatible_git"]
            print(f"{labels.get(key, key)}: {item}", file=stream)
    else:
        print(value, file=stream)


def _run(args, language):
    services = ApplicationServices(APP_PATHS)
    if args.command == "rules":
        if args.rules_action == "status":
            return services.rule_updates.active().summary(), EXIT_OK
        raw = rule_candidate(args.file)
        if raw is None:
            if args.confirm_token is not None:
                raise RuleError("stale")
            return {"status": "unavailable", "message": rule_label(language, "missing")}, EXIT_OK
        result = services.rule_updates.transact(raw, args.confirm_token)
        if args.confirm_token is None and result["operation"] != "current":
            result["confirmation_required"] = rule_label(language, "confirm")
        return result, EXIT_OK
    if args.command == "version":
        return {"version": APP_VERSION}, EXIT_OK
    if args.command == "doctor":
        info = PlatformInfo.detect()
        report = {"platform": info.system, "distribution": info.distribution,
                  "architecture": info.architecture, "python": ".".join(map(str, info.python_version)),
                  "python_implementation": info.python_implementation, "wsl": info.is_wsl,
                  "wslg": info.has_wslg, "display": info.has_display, "elevated": info.elevated,
                  "executables": dict(info.executables)}
        # Default inventory stays passive. Strict mode uses the build service's
        # native Git selector and its disposable, isolated merge tests.
        report["status"] = "ok" if info.executables.get("git") else "missing-git"
        gui_error = ""
        if getattr(args, "gui", False):
            from installer_runtime import gui_diagnostic
            gui_error = gui_diagnostic(language)
            report["gui"] = gui_error or True
        if args.strict:
            from git_compat import select_git
            candidate, rejected = select_git()
            if candidate is None or not candidate.compatible:
                if rejected or candidate is not None or info.executables.get("git"):
                    report["status"] = "incompatible-git"
                return report, EXIT_PREREQUISITE
            report["executables"]["git"] = candidate.path
            report["git_version"] = candidate.version
            report["status"] = "ok"
        if gui_error and report["status"] == "ok":
            report["status"] = "missing-gui"
        return report, EXIT_PREREQUISITE if gui_error and args.strict else EXIT_OK
    if args.command == "config" and args.config_command == "show":
        config = services.config.read(default={})
        return _redact(config), EXIT_OK
    if args.command == "config" and args.config_command in {"set", "remove"}:
        if args.config_command == "set":
            try:
                value = json.loads(args.value)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Configuration value must be valid JSON: {exc.msg}") from exc
            updates, removals = {args.key: value}, ()
        else:
            updates, removals = {}, (args.key,)
        preview = services.configuration.preview(updates, removals=removals)
        if args.confirm_token is None:
            preview["confirmation_required"] = MESSAGES[language]["confirmation_required"]
            return _redact(preview), EXIT_OK
        if not services.configuration.token_matches(preview, args.confirm_token):
            raise ServiceError("conflict", "Confirmation token is invalid or stale; preview again.")
        APP_PATHS.ensure_config_dir()
        result = services.configuration.apply(updates, args.confirm_token, removals=removals)
        return {"status": "ok", "changed_keys": sorted(set(updates) | set(removals)),
                "config": _redact(result)}, EXIT_OK
    if args.command == "sources" and args.sources_command == "status":
        path = args.path.expanduser()
        if not path.is_dir():
            return {"path": str(path), "is_git": False, "error": "directory-missing"}, EXIT_PREREQUISITE
        try:
            head = services.sources.head(path)
            status = services.sources.status(path)
        except ServiceError as exc:
            if exc.code == "source":
                return {"path": str(path), "is_git": False, "error": str(exc)}, EXIT_PREREQUISITE
            raise
        return {"path": str(path), "is_git": True, "head": head,
                "dirty": bool(status), "status_porcelain_v1": status.decode("utf-8", "replace")}, EXIT_OK
    if args.command == "patch" and args.path is None:
        from patch_names import active
        args.path = active(APP_PATHS, None)
    if args.command == "patch" and args.patch_command == "inspect":
        return services.patches.inspect(args.path), EXIT_OK
    if args.command == "patch" and args.patch_command == "apply":
        if args.confirm_token is None:
            preview = services.patch_application.preview(args.path, args.target)
            preview["confirmation_required"] = MESSAGES[language]["patch_preview_only"]
            return preview, EXIT_OK
        result = services.patch_application.apply(args.path, args.target, args.confirm_token)
        return result, EXIT_OK
    if args.command == "backup" and args.backup_command == "list":
        return services.backups.list_regular_files(args.path), EXIT_OK
    if args.command == "backup" and args.backup_command == "create":
        if args.confirm_token is None:
            preview = services.project_backups.preview(args.project)
            preview["confirmation_required"] = MESSAGES[language]["backup_preview"]
            return _redact(preview), EXIT_OK
        result = services.project_backups.create(args.project, args.confirm_token)
        return result, EXIT_OK
    if args.command == "backup" and args.backup_command == "verify":
        return services.project_backups.verify(args.archive), EXIT_OK
    if args.command == "backup" and args.backup_command == "restore":
        if args.confirm_token is None:
            preview = services.project_restore.preview(args.project, args.archive, args.paths)
            preview["confirmation_required"] = MESSAGES[language]["backup_restore_preview"]
            return _redact(preview), EXIT_OK
        return services.project_restore.apply(args.project, args.archive, args.paths,
                                              args.confirm_token), EXIT_OK
    if args.command == "backup" and args.backup_command == "recover":
        if args.confirm_token is None:
            preview = services.project_restore.recovery_preview(args.project)
            preview["confirmation_required"] = MESSAGES[language]["backup_recovery_preview"]
            return _redact(preview), EXIT_OK
        return services.project_restore.recover(args.project, args.confirm_token), EXIT_OK
    if args.command == "build" and args.build_command == "test":
        from git_compat import select_git
        candidate, rejected = select_git()
        if candidate is None:
            details = "; ".join(f"{item.path}: {item.version}" for item in rejected)
            raise ServiceError("prerequisite", "No compatible Git executable is available." + (" " + details if details else ""))
        git = candidate.path
        patch_bytes = services.oscam_build.read_patch(args.patch)
        css_bytes = None
        if args.css is not None:
            from platform_services import read_regular_file_nofollow
            css_bytes = read_regular_file_nofollow(args.css, max_size=4 * 1024 * 1024)
        if args.confirm_token is None:
            preview = services.oscam_build.preview(args.repo, git, args.base, args.tree,
                                                   patch_bytes, args.version, css_bytes,
                                                   args.mirror_source)
            preview["confirmation_required"] = MESSAGES[language]["build_preview"]
            return preview, EXIT_OK
        result = services.oscam_build.run(args.repo, git, args.base, args.tree,
                                          patch_bytes, args.version, args.confirm_token,
                                          css_bytes, args.mirror_source)
        return result, EXIT_OK
    if args.command == "update" and args.update_command == "stage":
        allow_delta = not args.full
        preview = services.update_staging.preview(args.current, args.latest, allow_delta=allow_delta)
        if args.confirm_token is None:
            preview["confirmation_required"] = MESSAGES[language]["update_preview"]
            return _redact(preview), EXIT_OK
        result = services.update_staging.download(
            args.current, args.latest, confirmation_token=args.confirm_token,
            allow_delta=allow_delta,
        )
        return result, EXIT_OK
    if args.command == "github" and args.github_command == "upload":
        refs = {}
        for item in args.ref:
            branch, sep, commit = item.partition("=")
            if not sep or branch in refs:
                raise ServiceError("configuration", "Each --ref must be a unique BRANCH=COMMIT pair.")
            refs[branch] = commit
        preview = services.github_upload.preview(args.repo, args.remote, refs)
        if args.confirm_token is None:
            preview["confirmation_required"] = MESSAGES[language]["github_upload_preview"]
            return _redact(preview), EXIT_OK
        result = services.github_upload.upload(
            args.repo, args.remote, refs, args.confirm_token,
            username=os.environ.get("OSCAM_GITHUB_USERNAME", ""),
            token=os.environ.get("OSCAM_GITHUB_TOKEN", ""),
        )
        return result, EXIT_OK
    if args.command == "update" and args.update_command == "install":
        preview = services.update_installation.preview(args.project, args.current, args.latest)
        if args.confirm_token is None:
            preview["confirmation_required"] = MESSAGES[language]["update_preview"]
            return _redact(preview), EXIT_OK
        protected_dirs = {"cam-verwaltung", "receiver-praxis", "speedy_oscam_build", "speedy_bootstrap", "portable", "backup", ".git",
                          "oscam-emu-git", "streamboard-git", "__pycache__", ".venv", "venv"}
        protected_files = {"Noto_Color_Emoji.zip", "oscam_emu_toolkit2.png",
                           "oscam-patch-generator.png", "speedy_oscam_managert.png",
                           "final-oscam-emu-patch-maker.png", "final-englisch.png",
                           "speedy_banner.png", "README.md", "version.txt", "config.json",
                           "settings.json", "github_config.json", "github_upload_config.json",
                           "install_counter.txt", "oscam_rev.txt"}
        failures = []
        result = services.update_installation.install(
            args.project, args.current, args.latest, args.confirm_token, language=language,
            protected_dirs=protected_dirs, protected_files=protected_files,
            custom_keys=("s3_custom_path", "ncam_custom_path", "s4_custom_path"),
            report_failure=lambda title, detail: failures.append({"title": title, "detail": detail}),
        )
        if failures or not result:
            return {"status": "error", "failures": failures}, EXIT_SYSTEM
        return {"status": "ok", "operation": "update.install", "installed": True}, EXIT_OK
    return {"error": "unsupported-command"}, EXIT_USAGE


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if sys.version_info < (3, 10):
        print("Python 3.10 or later is required.", file=sys.stderr)
        return EXIT_PREREQUISITE
    explicit = None
    for index, value in enumerate(argv):
        if value == "--lang" and index + 1 < len(argv):
            explicit = argv[index + 1]
            break
        if value.startswith("--lang="):
            explicit = value.partition("=")[2]
            break
    language = _language(explicit)
    parser = _parser(language)
    args = parser.parse_args(argv)
    language = args.lang
    m = MESSAGES[language]
    if hasattr(os, "geteuid") and os.geteuid() == 0:
        print(m["root"], file=sys.stderr)
        return EXIT_SECURITY
    try:
        from update_installation import remove_retired_build_files
        remove_retired_build_files()
        result, code = _run(args, language)
        _emit(result, as_json=args.json, language=language)
        return code
    except RuleError as exc:
        print(f"{m['error']}: {rule_label(language, exc.reason)}", file=sys.stderr)
        if exc.reason == "stale":
            return EXIT_CONFLICT
        return EXIT_SYSTEM if exc.reason in ("storage", "network") else EXIT_INTEGRITY
    except ConfigurationError as exc:
        print(f"{m['error']}: {MESSAGES[language]['failure_config']}", file=sys.stderr)
        return EXIT_SECURITY
    except ServiceError as exc:
        if isinstance(exc, PatchApplicationError):
            print(f"{m['error']}: {exc.localized(language)}", file=sys.stderr)
        elif exc.code == "integrity":
            print(f"{m['unsafe']}: {MESSAGES[language]['failure_integrity']}", file=sys.stderr)
        elif exc.code in {"conflict", "recovery_required"}:
            print(f"{m['error']}: {MESSAGES[language]['failure_conflict']}", file=sys.stderr)
        else:
            print(f"{m['error']}: {MESSAGES[language]['failure_system']}", file=sys.stderr)
        if exc.code == "integrity":
            return EXIT_INTEGRITY
        if exc.code in {"conflict", "recovery_required"}:
            return EXIT_CONFLICT
        if exc.code in {"prerequisite", "source"}:
            return EXIT_PREREQUISITE
        return EXIT_SYSTEM
    except (OSError, ValueError) as exc:
        print(f"{m['error']}: {MESSAGES[language]['failure_system']}", file=sys.stderr)
        return EXIT_SYSTEM


if __name__ == "__main__":
    raise SystemExit(main())
