
from button_icons import icon_button
import zipfile
import os
import stat
import json
import tempfile
import shutil
from pathlib import Path, PurePosixPath
from datetime import datetime

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QComboBox, QLineEdit, QTreeWidget, QTreeWidgetItem,
    QTextEdit, QSplitter, QMessageBox, QAbstractItemView
)


class UpdateTimeMachineDialog(QDialog):
    def __init__(self, parent=None, language="de", colors=None):
        super().__init__(parent)

        self.language = str(language).strip().lower()[:2]
        if self.language == 'el':
            self.language = 'gr'
        if self.language not in ('de', 'en', 'it', 'gr', 'pl', 'tr'):
            self.language = 'en'
        self.is_de = self.language == "de"
        self.colors = colors or {}
        self.project_dir = Path(__file__).resolve().parent
        self.backup_dir = self.project_dir / "backup"
        self.archives = {}

        self.setWindowTitle(
            self.tr('Update-Zeitmaschine', 'Update Time Machine')
        )
        self.resize(1050, 700)
        self.setMinimumSize(760, 500)

        self._build_ui()
        self._apply_theme()
        self.refresh_archives()

    def tr(self, de, en):
        lang = str(self.language).lower()
        if lang == 'de':
            return de
        if lang == 'en':
            return en
        translations = {'UPDATE-ZEITMASCHINE – Sicherungen durchsuchen': {'it': 'CRONOLOGIA AGGIORNAMENTI – Sfoglia backup',
                                                           'gr': 'ΙΣΤΟΡΙΚΟ ΕΝΗΜΕΡΩΣΕΩΝ – Περιήγηση στα αντίγραφα',
                                                           'pl': 'HISTORIA AKTUALIZACJI – Przeglądaj kopie',
                                                           'tr': 'GÜNCELLEME GEÇMİŞİ – Yedeklere göz at'},
         'Vorhandene Sicherungen und deren Dateien anzeigen. Die Archive werden dabei nicht verändert.': {'it': 'Visualizza '
                                                                                                                'i '
                                                                                                                'backup '
                                                                                                                'esistenti '
                                                                                                                'e i '
                                                                                                                'relativi '
                                                                                                                'file. '
                                                                                                                'Gli '
                                                                                                                'archivi '
                                                                                                                'non '
                                                                                                                'verranno '
                                                                                                                'modificati.',
                                                                                                          'gr': 'Προβολή '
                                                                                                                'υπαρχόντων '
                                                                                                                'αντιγράφων '
                                                                                                                'και '
                                                                                                                'αρχείων. '
                                                                                                                'Τα '
                                                                                                                'αρχεία '
                                                                                                                'δεν '
                                                                                                                'θα '
                                                                                                                'τροποποιηθούν.',
                                                                                                          'pl': 'Przeglądaj '
                                                                                                                'istniejące '
                                                                                                                'kopie '
                                                                                                                'i '
                                                                                                                'ich '
                                                                                                                'pliki. '
                                                                                                                'Archiwa '
                                                                                                                'nie '
                                                                                                                'zostaną '
                                                                                                                'zmienione.',
                                                                                                          'tr': 'Mevcut '
                                                                                                                'yedekleri '
                                                                                                                've '
                                                                                                                'dosyalarını '
                                                                                                                'görüntüleyin. '
                                                                                                                'Arşivler '
                                                                                                                'değiştirilmeyecek.'},
         'Aktualisieren': {'it': 'Aggiorna', 'gr': 'Ανανέωση', 'pl': 'Odśwież', 'tr': 'Yenile'},
         'Dateien suchen ...': {'it': 'Cerca file ...',
                                'gr': 'Αναζήτηση αρχείων ...',
                                'pl': 'Szukaj plików ...',
                                'tr': 'Dosya ara ...'},
         'Dateiname / Pfad': {'it': 'Nome file / Percorso',
                              'gr': 'Όνομα αρχείου / Διαδρομή',
                              'pl': 'Nazwa pliku / Ścieżka',
                              'tr': 'Dosya adı / Yol'},
         'Größe': {'it': 'Dimensione', 'gr': 'Μέγεθος', 'pl': 'Rozmiar', 'tr': 'Boyut'},
         'Archivdatum': {'it': 'Data archivio',
                         'gr': 'Ημερομηνία αρχείου',
                         'pl': 'Data archiwum',
                         'tr': 'Arşiv tarihi'},
         'Dateivorschau': {'it': 'Anteprima file',
                           'gr': 'Προεπισκόπηση αρχείου',
                           'pl': 'Podgląd pliku',
                           'tr': 'Dosya önizlemesi'},
         'Wähle links eine Datei aus.': {'it': 'Seleziona un file a sinistra.',
                                         'gr': 'Επιλέξτε ένα αρχείο αριστερά.',
                                         'pl': 'Wybierz plik po lewej.',
                                         'tr': 'Soldan bir dosya seçin.'},
         'Auswahl wiederherstellen': {'it': 'Ripristina selezione',
                                      'gr': 'Επαναφορά επιλογής',
                                      'pl': 'Przywróć zaznaczenie',
                                      'tr': 'Seçimi geri yükle'},
         'Schließen': {'it': 'Chiudi', 'gr': 'Κλείσιμο', 'pl': 'Zamknij', 'tr': 'Kapat'},
         'Automatische Update-Sicherung': {'it': 'Backup automatico aggiornamento',
                                           'gr': 'Αυτόματο αντίγραφο ενημέρωσης',
                                           'pl': 'Automatyczna kopia aktualizacji',
                                           'tr': 'Otomatik güncelleme yedeği'},
         'Manuelle Git-Sicherung': {'it': 'Backup Git manuale',
                                    'gr': 'Χειροκίνητο αντίγραφο Git',
                                    'pl': 'Ręczna kopia Git',
                                    'tr': 'Manuel Git yedeği'},
         'Backup-Fehler': {'it': 'Errore backup',
                           'gr': 'Σφάλμα αντιγράφου ασφαλείας',
                           'pl': 'Błąd kopii zapasowej',
                           'tr': 'Yedekleme hatası'},
         'Keine Sicherungen gefunden.': {'it': 'Nessun backup trovato.',
                                         'gr': 'Δεν βρέθηκαν αντίγραφα ασφαλείας.',
                                         'pl': 'Nie znaleziono kopii zapasowych.',
                                         'tr': 'Yedek bulunamadı.'},
         'Dateien': {'it': 'file', 'gr': 'αρχεία', 'pl': 'pliki', 'tr': 'dosyalar'},
         'Hinweis': {'it': 'Informazione', 'gr': 'Πληροφορίες', 'pl': 'Informacja', 'tr': 'Bilgi'},
         'Bitte zuerst Dateien auswählen.': {'it': 'Seleziona prima i file.',
                                             'gr': 'Επιλέξτε πρώτα αρχεία.',
                                             'pl': 'Najpierw wybierz pliki.',
                                             'tr': 'Önce dosyaları seçin.'},
         'Sicherheitsprüfung': {'it': 'Controllo di sicurezza',
                                'gr': 'Έλεγχος ασφαλείας',
                                'pl': 'Kontrola bezpieczeństwa',
                                'tr': 'Güvenlik denetimi'},
         'Die Schutzregeln konnten nicht sicher geladen werden. Wiederherstellung wurde abgebrochen.\n\n': {'it': 'Impossibile '
                                                                                                                  'verificare '
                                                                                                                  'le '
                                                                                                                  'regole '
                                                                                                                  'di '
                                                                                                                  'protezione. '
                                                                                                                  'Ripristino '
                                                                                                                  'annullato.\n'
                                                                                                                  '\n',
                                                                                                            'gr': 'Δεν '
                                                                                                                  'ήταν '
                                                                                                                  'δυνατή '
                                                                                                                  'η '
                                                                                                                  'επαλήθευση '
                                                                                                                  'των '
                                                                                                                  'κανόνων '
                                                                                                                  'προστασίας. '
                                                                                                                  'Η '
                                                                                                                  'επαναφορά '
                                                                                                                  'ακυρώθηκε.\n'
                                                                                                                  '\n',
                                                                                                            'pl': 'Nie '
                                                                                                                  'można '
                                                                                                                  'zweryfikować '
                                                                                                                  'reguł '
                                                                                                                  'ochrony. '
                                                                                                                  'Przywracanie '
                                                                                                                  'anulowano.\n'
                                                                                                                  '\n',
                                                                                                            'tr': 'Koruma '
                                                                                                                  'kuralları '
                                                                                                                  'doğrulanamadı. '
                                                                                                                  'Geri '
                                                                                                                  'yükleme '
                                                                                                                  'iptal '
                                                                                                                  'edildi.\n'
                                                                                                                  '\n'},
         'Folgende Dateien werden wiederhergestellt:\n\n': {'it': 'Verranno ripristinati i seguenti file:\n\n',
                                                            'gr': 'Θα επαναφερθούν τα ακόλουθα αρχεία:\n\n',
                                                            'pl': 'Zostaną przywrócone następujące pliki:\n\n',
                                                            'tr': 'Aşağıdaki dosyalar geri yüklenecek:\n\n'},
         '\n\nVorhandene Zieldateien werden vorher in einer separaten Sicherheitskopie gesichert.\nFortfahren?': {'it': '\n'
                                                                                                                        '\n'
                                                                                                                        'I '
                                                                                                                        'file '
                                                                                                                        'di '
                                                                                                                        'destinazione '
                                                                                                                        'esistenti '
                                                                                                                        'verranno '
                                                                                                                        'prima '
                                                                                                                        'salvati '
                                                                                                                        'in '
                                                                                                                        'un '
                                                                                                                        'backup '
                                                                                                                        'separato.\n'
                                                                                                                        'Continuare?',
                                                                                                                  'gr': '\n'
                                                                                                                        '\n'
                                                                                                                        'Τα '
                                                                                                                        'υπάρχοντα '
                                                                                                                        'αρχεία '
                                                                                                                        'προορισμού '
                                                                                                                        'θα '
                                                                                                                        'αποθηκευτούν '
                                                                                                                        'πρώτα '
                                                                                                                        'σε '
                                                                                                                        'ξεχωριστό '
                                                                                                                        'αντίγραφο '
                                                                                                                        'ασφαλείας.\n'
                                                                                                                        'Συνέχεια;',
                                                                                                                  'pl': '\n'
                                                                                                                        '\n'
                                                                                                                        'Istniejące '
                                                                                                                        'pliki '
                                                                                                                        'docelowe '
                                                                                                                        'zostaną '
                                                                                                                        'najpierw '
                                                                                                                        'zapisane '
                                                                                                                        'w '
                                                                                                                        'osobnej '
                                                                                                                        'kopii '
                                                                                                                        'bezpieczeństwa.\n'
                                                                                                                        'Kontynuować?',
                                                                                                                  'tr': '\n'
                                                                                                                        '\n'
                                                                                                                        'Mevcut '
                                                                                                                        'hedef '
                                                                                                                        'dosyalar '
                                                                                                                        'önce '
                                                                                                                        'ayrı '
                                                                                                                        'bir '
                                                                                                                        'güvenlik '
                                                                                                                        'yedeğine '
                                                                                                                        'kaydedilecek.\n'
                                                                                                                        'Devam '
                                                                                                                        'edilsin '
                                                                                                                        'mi?'},
         'Wiederherstellung bestätigen': {'it': 'Conferma ripristino',
                                          'gr': 'Επιβεβαίωση επαναφοράς',
                                          'pl': 'Potwierdź przywracanie',
                                          'tr': 'Geri yüklemeyi onayla'},
         'Ja': {'it': 'Sì', 'gr': 'Ναι', 'pl': 'Tak', 'tr': 'Evet'},
         'Nein': {'it': 'No', 'gr': 'Όχι', 'pl': 'Nie', 'tr': 'Hayır'},
         'Wiederherstellung fehlgeschlagen. ': {'it': 'Ripristino non riuscito. ',
                                                'gr': 'Η επαναφορά απέτυχε. ',
                                                'pl': 'Przywracanie nie powiodło się. ',
                                                'tr': 'Geri yükleme başarısız. '},
         'Wiederherstellung abgeschlossen': {'it': 'Ripristino completato',
                                             'gr': 'Η επαναφορά ολοκληρώθηκε',
                                             'pl': 'Przywracanie zakończone',
                                             'tr': 'Geri yükleme tamamlandı'},
         'Wiederherstellungsfehler': {'it': 'Errore di ripristino',
                                      'gr': 'Σφάλμα επαναφοράς',
                                      'pl': 'Błąd przywracania',
                                      'tr': 'Geri yükleme hatası'},
         'Datei': {'it': 'File', 'gr': 'Αρχείο', 'pl': 'Plik', 'tr': 'Dosya'},
         'Komprimiert': {'it': 'Compresso', 'gr': 'Συμπιεσμένο', 'pl': 'Skompresowany', 'tr': 'Sıkıştırılmış'},
         'Keine Textvorschau für diesen Dateityp.': {'it': 'Nessuna anteprima testuale per questo tipo di file.',
                                                     'gr': 'Δεν υπάρχει προεπισκόπηση κειμένου για αυτόν τον τύπο '
                                                           'αρχείου.',
                                                     'pl': 'Brak podglądu tekstowego dla tego typu pliku.',
                                                     'tr': 'Bu dosya türü için metin önizlemesi yok.'},
         'Datei ist größer als 256 KB. Vorschau aus Sicherheits- und Performancegründen ausgelassen.': {'it': 'Il '
                                                                                                              'file '
                                                                                                              'supera '
                                                                                                              '256 '
                                                                                                              'KB. '
                                                                                                              'Anteprima '
                                                                                                              'omessa '
                                                                                                              'per '
                                                                                                              'sicurezza '
                                                                                                              'e '
                                                                                                              'prestazioni.',
                                                                                                        'gr': 'Το '
                                                                                                              'αρχείο '
                                                                                                              'υπερβαίνει '
                                                                                                              'τα '
                                                                                                              '256 '
                                                                                                              'KB. Η '
                                                                                                              'προεπισκόπηση '
                                                                                                              'παραλείφθηκε '
                                                                                                              'για '
                                                                                                              'λόγους '
                                                                                                              'ασφαλείας '
                                                                                                              'και '
                                                                                                              'απόδοσης.',
                                                                                                        'pl': 'Plik '
                                                                                                              'przekracza '
                                                                                                              '256 '
                                                                                                              'KB. '
                                                                                                              'Podgląd '
                                                                                                              'pominięto '
                                                                                                              'ze '
                                                                                                              'względów '
                                                                                                              'bezpieczeństwa '
                                                                                                              'i '
                                                                                                              'wydajności.',
                                                                                                        'tr': 'Dosya '
                                                                                                              '256 '
                                                                                                              "KB'den "
                                                                                                              'büyük. '
                                                                                                              'Güvenlik '
                                                                                                              've '
                                                                                                              'performans '
                                                                                                              'nedeniyle '
                                                                                                              'önizleme '
                                                                                                              'atlandı.'},
         'Datei enthält Binärdaten.': {'it': 'Il file contiene dati binari.',
                                       'gr': 'Το αρχείο περιέχει δυαδικά δεδομένα.',
                                       'pl': 'Plik zawiera dane binarne.',
                                       'tr': 'Dosya ikili veri içeriyor.'},
         'Vorschau fehlgeschlagen: ': {'it': 'Anteprima non riuscita: ',
                                       'gr': 'Αποτυχία προεπισκόπησης: ',
                                       'pl': 'Podgląd nie powiódł się: ',
                                       'tr': 'Önizleme başarısız: '},
         '{value} Dateien geladen.': {'it': '{value} file caricati.',
                                      'gr': 'Φορτώθηκαν {value} αρχεία.',
                                      'pl': 'Wczytano pliki: {value}.',
                                      'tr': '{value} dosya yüklendi.'},
         '{value} Dateien angezeigt.': {'it': '{value} file visualizzati.',
                                        'gr': 'Εμφανίζονται {value} αρχεία.',
                                        'pl': 'Wyświetlono pliki: {value}.',
                                        'tr': '{value} dosya görüntüleniyor.'},
         '\n\n{value} vorhandene Datei(en) werden nach deiner Bestätigung überschrieben.': {'it': '\n'
                                                                                                  '\n'
                                                                                                  '{value} file '
                                                                                                  'esistenti '
                                                                                                  'verranno '
                                                                                                  'sovrascritti dopo '
                                                                                                  'la conferma.',
                                                                                            'gr': '\n'
                                                                                                  '\n'
                                                                                                  '{value} υπάρχοντα '
                                                                                                  'αρχεία θα '
                                                                                                  'αντικατασταθούν '
                                                                                                  'μετά την '
                                                                                                  'επιβεβαίωση.',
                                                                                            'pl': '\n'
                                                                                                  '\n'
                                                                                                  'Istniejące pliki '
                                                                                                  '({value}) zostaną '
                                                                                                  'nadpisane po '
                                                                                                  'potwierdzeniu.',
                                                                                            'tr': '\n'
                                                                                                  '\n'
                                                                                                  'Onaydan sonra '
                                                                                                  'mevcut {value} '
                                                                                                  'dosyanın üzerine '
                                                                                                  'yazılacak.'},
         '{value} Datei(en) wurden wiederhergestellt.': {'it': '{value} file ripristinati.',
                                                         'gr': 'Επαναφέρθηκαν {value} αρχεία.',
                                                         'pl': 'Przywrócono pliki: {value}.',
                                                         'tr': '{value} dosya geri yüklendi.'},
         'Update-Zeitmaschine': {'it': 'Cronologia aggiornamenti',
                                 'gr': 'Ιστορικό ενημερώσεων',
                                 'pl': 'Historia aktualizacji',
                                 'tr': 'Güncelleme geçmişi'},
         'config.json ist kein JSON-Objekt.': {'it': 'config.json non è un oggetto JSON.',
                                               'gr': 'Το config.json δεν είναι αντικείμενο JSON.',
                                               'pl': 'config.json nie jest obiektem JSON.',
                                               'tr': 'config.json bir JSON nesnesi değil.'},
         'Ungültiger Schutzpfad: {key}': {'it': 'Percorso protetto non valido: {key}',
                                          'gr': 'Μη έγκυρη προστατευμένη διαδρομή: {key}',
                                          'pl': 'Nieprawidłowa ścieżka chroniona: {key}',
                                          'tr': 'Geçersiz koruma yolu: {key}'},
         'Ungültiger oder doppelter Schutzpfad: {key}': {'it': 'Percorso protetto non valido o duplicato: {key}',
                                                         'gr': 'Μη έγκυρη ή διπλή προστατευμένη διαδρομή: {key}',
                                                         'pl': 'Nieprawidłowa lub powielona ścieżka chroniona: {key}',
                                                         'tr': 'Geçersiz veya yinelenen koruma yolu: {key}'},
         'Die drei Schutzpfade konnten nicht ermittelt werden.': {'it': 'Impossibile determinare i tre percorsi '
                                                                        'protetti.',
                                                                  'gr': 'Δεν ήταν δυνατός ο προσδιορισμός των τριών '
                                                                        'προστατευμένων διαδρομών.',
                                                                  'pl': 'Nie można ustalić trzech chronionych '
                                                                        'ścieżek.',
                                                                  'tr': 'Üç koruma yolu belirlenemedi.'},
         'Ungültiger Archiveintrag: {name}': {'it': 'Voce di archivio non valida: {name}',
                                              'gr': 'Μη έγκυρη καταχώριση αρχείου: {name}',
                                              'pl': 'Nieprawidłowy wpis archiwum: {name}',
                                              'tr': 'Geçersiz arşiv girdisi: {name}'},
         'Ungültiger Pfad: {name}': {'it': 'Percorso non valido: {name}',
                                     'gr': 'Μη έγκυρη διαδρομή: {name}',
                                     'pl': 'Nieprawidłowa ścieżka: {name}',
                                     'tr': 'Geçersiz yol: {name}'},
         'Unsicherer ZIP-Pfad: {name}': {'it': 'Percorso ZIP non sicuro: {name}',
                                         'gr': 'Μη ασφαλής διαδρομή ZIP: {name}',
                                         'pl': 'Niebezpieczna ścieżka ZIP: {name}',
                                         'tr': 'Güvenli olmayan ZIP yolu: {name}'},
         'Geschützter Speedy-Pfad: {name}': {'it': 'Percorso Speedy protetto: {name}',
                                             'gr': 'Προστατευμένη διαδρομή Speedy: {name}',
                                             'pl': 'Chroniona ścieżka Speedy: {name}',
                                             'tr': 'Korunan Speedy yolu: {name}'},
         'Geschützter Ordner: {name}': {'it': 'Cartella protetta: {name}',
                                        'gr': 'Προστατευμένος φάκελος: {name}',
                                        'pl': 'Chroniony folder: {name}',
                                        'tr': 'Korunan klasör: {name}'},
         'Geschützte Datei: {name}': {'it': 'File protetto: {name}',
                                      'gr': 'Προστατευμένο αρχείο: {name}',
                                      'pl': 'Chroniony plik: {name}',
                                      'tr': 'Korunan dosya: {name}'},
         'Symbolischer Link nicht erlaubt: {name}': {'it': 'Collegamento simbolico non consentito: {name}',
                                                     'gr': 'Δεν επιτρέπεται συμβολικός σύνδεσμος: {name}',
                                                     'pl': 'Niedozwolone dowiązanie symboliczne: {name}',
                                                     'tr': 'Sembolik bağlantıya izin verilmiyor: {name}'},
         'Symbolischer Link im Zielpfad: {name}': {'it': 'Collegamento simbolico nel percorso di destinazione: '
                                                         '{name}',
                                                   'gr': 'Συμβολικός σύνδεσμος στη διαδρομή προορισμού: {name}',
                                                   'pl': 'Dowiązanie symboliczne w ścieżce docelowej: {name}',
                                                   'tr': 'Hedef yolda sembolik bağlantı: {name}'},
         'Konfigurierter Schutzordner: {name}': {'it': 'Cartella protetta configurata: {name}',
                                                 'gr': 'Ρυθμισμένος προστατευμένος φάκελος: {name}',
                                                 'pl': 'Skonfigurowany folder chroniony: {name}',
                                                 'tr': 'Yapılandırılmış korumalı klasör: {name}'},
         'Zieldatei ist keine reguläre Datei: {name}': {'it': 'La destinazione non è un file regolare: {name}',
                                                        'gr': 'Ο προορισμός δεν είναι κανονικό αρχείο: {name}',
                                                        'pl': 'Plik docelowy nie jest zwykłym plikiem: {name}',
                                                        'tr': 'Hedef normal bir dosya değil: {name}'},
         'Sicherheitskopie ist beschädigt.': {'it': 'La copia di sicurezza è danneggiata.',
                                              'gr': 'Το αντίγραφο ασφαλείας είναι κατεστραμμένο.',
                                              'pl': 'Kopia bezpieczeństwa jest uszkodzona.',
                                              'tr': 'Güvenlik yedeği bozuk.'},
         '\nRollback-Fehler: ': {'it': '\nErrori di rollback: ',
                                 'gr': '\nΣφάλματα αναίρεσης: ',
                                 'pl': '\nBłędy wycofywania: ',
                                 'tr': '\nGeri alma hataları: '},
         '\nSicherheitskopie: {safety_path}': {'it': '\nCopia di sicurezza: {safety_path}',
                                               'gr': '\nΑντίγραφο ασφαλείας: {safety_path}',
                                               'pl': '\nKopia bezpieczeństwa: {safety_path}',
                                               'tr': '\nGüvenlik yedeği: {safety_path}'},
         '\n\nSicherheitskopie:\n{safety_path}': {'it': '\n\nCopia di sicurezza:\n{safety_path}',
                                                  'gr': '\n\nΑντίγραφο ασφαλείας:\n{safety_path}',
                                                  'pl': '\n\nKopia bezpieczeństwa:\n{safety_path}',
                                                  'tr': '\n\nGüvenlik yedeği:\n{safety_path}'},
         '\n… und {count} weitere': {'it': '\n… e altri {count}',
                                     'gr': '\n… και {count} ακόμη',
                                     'pl': '\n… i jeszcze {count}',
                                     'tr': '\n… ve {count} tane daha'}}
        return translations.get(de, {}).get(lang, en)

    def _build_ui(self):
        layout = QVBoxLayout(self)

        header = QLabel(
            self.tr(
                "UPDATE-ZEITMASCHINE – Sicherungen durchsuchen",
                "UPDATE TIME MACHINE – Browse backups"
            )
        )
        header.setStyleSheet("font-size: 19px; font-weight: bold;")
        layout.addWidget(header)

        description = QLabel(
            self.tr(
                "Vorhandene Sicherungen und deren Dateien anzeigen. "
                "Die Archive werden dabei nicht verändert.",
                "Browse existing backups and their files. "
                "The archives will not be modified."
            )
        )
        description.setWordWrap(True)
        layout.addWidget(description)

        controls = QHBoxLayout()

        self.archive_combo = QComboBox()
        self.archive_combo.currentIndexChanged.connect(self._load_archive)
        controls.addWidget(self.archive_combo, 1)

        self.refresh_button = icon_button('refresh', self.tr("Aktualisieren", "Refresh"))
        self.refresh_button.clicked.connect(self.refresh_archives)
        controls.addWidget(self.refresh_button)

        layout.addLayout(controls)

        self.archive_info = QLabel()
        self.archive_info.setWordWrap(True)
        layout.addWidget(self.archive_info)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(
            self.tr("Dateien suchen ...", "Search files ...")
        )
        self.search_input.textChanged.connect(self._filter_files)
        layout.addWidget(self.search_input)

        splitter = QSplitter(Qt.Orientation.Horizontal)

        self.file_tree = QTreeWidget()
        self.file_tree.setColumnCount(3)
        self.file_tree.setHeaderLabels([
            self.tr("Dateiname / Pfad", "Filename / Path"),
            self.tr("Größe", "Size"),
            self.tr("Archivdatum", "Archive date"),
        ])
        self.file_tree.setAlternatingRowColors(True)
        self.file_tree.setSelectionMode(
            QAbstractItemView.SelectionMode.ExtendedSelection
        )
        self.file_tree.currentItemChanged.connect(self._show_preview)
        self.file_tree.setSortingEnabled(True)
        splitter.addWidget(self.file_tree)

        preview_panel = QVBoxLayout()
        preview_title = QLabel(self.tr("Dateivorschau", "File preview"))
        preview_title.setStyleSheet("font-weight: bold;")
        preview_panel.addWidget(preview_title)

        self.preview = QTextEdit()
        self.preview.setReadOnly(True)
        self.preview.setPlaceholderText(
            self.tr(
                "Wähle links eine Datei aus.",
                "Select a file on the left."
            )
        )
        preview_panel.addWidget(self.preview)

        preview_widget = QDialog()
        preview_widget.setLayout(preview_panel)
        splitter.addWidget(preview_widget)
        splitter.setSizes([600, 400])

        layout.addWidget(splitter, 1)

        footer = QHBoxLayout()
        self.status_label = QLabel()
        footer.addWidget(self.status_label, 1)

        self.restore_button = icon_button('refresh', 
            self.tr("Auswahl wiederherstellen", "Restore selection")
        )
        self.restore_button.clicked.connect(self._restore_selected)
        footer.addWidget(self.restore_button)

        close_button = icon_button('close', self.tr("Schließen", "Close"))
        close_button.clicked.connect(self.close)
        footer.addWidget(close_button)

        layout.addLayout(footer)

    def _apply_theme(self):
        bg = self.colors.get("window_bg", self.colors.get("bg", "#20242b"))
        fg = self.colors.get("fg", "#eeeeee")
        hover = self.colors.get("hover", "#3b4655")
        active = self.colors.get("active", "#52657a")

        self.setStyleSheet(f"""
            QDialog {{
                background-color: {bg};
                color: {fg};
            }}
            QLabel {{
                color: {fg};
            }}
            QLineEdit, QComboBox, QTreeWidget, QTextEdit {{
                background-color: {self.colors.get("bg", bg)};
                color: {fg};
                border: 1px solid {hover};
                border-radius: 5px;
                padding: 5px;
            }}
            QPushButton {{
                background-color: {hover};
                color: {fg};
                border: 1px solid {active};
                border-radius: 5px;
                padding: 7px 12px;
            }}
            QPushButton:hover {{
                background-color: {active};
            }}
            QHeaderView::section {{
                background-color: {hover};
                color: {fg};
                padding: 5px;
                border: 1px solid {active};
            }}
        """)

    @staticmethod
    def _format_size(size):
        value = float(size)
        for unit in ("B", "KB", "MB", "GB", "TB"):
            if value < 1024 or unit == "TB":
                return f"{value:.1f} {unit}"
            value /= 1024

    def refresh_archives(self):
        self.archive_combo.blockSignals(True)
        self.archive_combo.clear()
        self.archives.clear()

        definitions = [
            (
                "backup.zip",
                self.tr("Automatische Update-Sicherung", "Automatic update backup")
            ),
            (
                "backup_git.zip",
                self.tr("Manuelle Git-Sicherung", "Manual Git backup")
            ),
        ]

        found = []

        for filename, label in definitions:
            path = self.backup_dir / filename
            if not path.is_file():
                continue

            try:
                stat = path.stat()
                with zipfile.ZipFile(path, "r") as archive:
                    entries = [
                        item for item in archive.infolist()
                        if not item.is_dir()
                    ]

                timestamp = datetime.fromtimestamp(stat.st_mtime)
                self.archives[filename] = {
                    "path": path,
                    "label": label,
                    "size": stat.st_size,
                    "timestamp": timestamp,
                    "entries": entries,
                }

                found.append(filename)
                self.archive_combo.addItem(
                    f"{label} – {timestamp:%d.%m.%Y %H:%M:%S} "
                    f"({self._format_size(stat.st_size)})",
                    filename
                )

            except (OSError, zipfile.BadZipFile, RuntimeError) as exc:
                QMessageBox.warning(
                    self,
                    self.tr("Backup-Fehler", "Backup error"),
                    f"{filename}\n\n{exc}"
                )

        self.archive_combo.blockSignals(False)

        if found:
            self.archive_combo.setCurrentIndex(0)
            self._load_archive()
        else:
            self.file_tree.clear()
            self.archive_info.setText(
                self.tr(
                    "Keine Sicherungen gefunden.",
                    "No backups found."
                )
            )
            self.preview.clear()
            self.status_label.setText("")

    def _load_archive(self, *_):
        filename = self.archive_combo.currentData()
        if not filename or filename not in self.archives:
            return

        data = self.archives[filename]
        self.file_tree.clear()
        self.preview.clear()

        self.archive_info.setText(
            f"{data['label']} | {data['timestamp']:%d.%m.%Y %H:%M:%S} "
            f"| {self._format_size(data['size'])} "
            f"| {len(data['entries'])} "
            f"{self.tr('Dateien', 'files')}"
        )

        for entry in data["entries"]:
            timestamp = datetime(
                *entry.date_time
            ).strftime("%d.%m.%Y %H:%M:%S")

            item = QTreeWidgetItem([
                entry.filename,
                self._format_size(entry.file_size),
                timestamp,
            ])
            item.setData(0, Qt.ItemDataRole.UserRole, entry.filename)
            item.setData(1, Qt.ItemDataRole.UserRole, entry.file_size)
            self.file_tree.addTopLevelItem(item)

        self._filter_files()
        self.status_label.setText(
            self.tr('{value} Dateien geladen.', '{value} files loaded.').format(value=len(data['entries']))
        )

    def _filter_files(self, *_):
        query = self.search_input.text().strip().casefold()
        visible = 0

        for index in range(self.file_tree.topLevelItemCount()):
            item = self.file_tree.topLevelItem(index)
            matches = query in item.text(0).casefold()
            item.setHidden(not matches)
            if matches:
                visible += 1

        self.status_label.setText(
            self.tr('{value} Dateien angezeigt.', '{value} files displayed.').format(value=visible)
        )

    def _restore_selected(self):
        selected = self.file_tree.selectedItems()
        if not selected:
            QMessageBox.information(
                self, self.tr("Hinweis", "Information"),
                self.tr("Bitte zuerst Dateien auswählen.",
                        "Please select files first.")
            )
            return

        archive_name = self.archive_combo.currentData()
        data = self.archives.get(archive_name)
        if not data:
            return

        project = self.project_dir.resolve()
        protected_dirs = {
            "speedy_oscam_build",
            "speedy_bootstrap",
            "backup", ".git", "oscam-emu-git", "streamboard-git",
            "__pycache__", ".venv", "venv",
        }
        protected_files = {
            "noto_color_emoji.zip", "oscam_emu_toolkit2.png",
            "oscam-patch-generator.png", "speedy_oscam_managert.png",
            "final-oscam-emu-patch-maker.png", "final-englisch.png",
            "speedy_banner.png", "readme.md", "version.txt",
            "config.json", "settings.json", "github_config.json",
            "install_counter.txt", "oscam_rev.txt",
        }

        try:
            with (project / "config.json").open("r", encoding="utf-8") as f:
                config = json.load(f)
            if not isinstance(config, dict):
                raise ValueError(self.tr('config.json ist kein JSON-Objekt.', 'config.json is not a JSON object.'))

            custom_paths = []
            for key in ("s3_custom_path", "ncam_custom_path", "s4_custom_path"):
                value = config.get(key)
                if not isinstance(value, str) or not value.strip():
                    raise ValueError(self.tr('Ungültiger Schutzpfad: {key}', 'Invalid protected path: {key}').format(key=key))

                custom = Path(value.strip()).expanduser()
                if not custom.is_absolute():
                    custom = project / custom
                custom = custom.resolve(strict=False)
                custom.relative_to(project)

                if custom == project or custom in custom_paths:
                    raise ValueError(self.tr('Ungültiger oder doppelter Schutzpfad: {key}', 'Invalid or duplicate protected path: {key}').format(key=key))
                custom_paths.append(custom)

            if len(custom_paths) != 3:
                raise ValueError(self.tr('Die drei Schutzpfade konnten nicht ermittelt werden.', 'The three protected paths could not be determined.'))

        except Exception as exc:
            QMessageBox.critical(
                self, self.tr("Sicherheitsprüfung", "Security check"),
                self.tr(
                    "Die Schutzregeln konnten nicht sicher geladen werden. "
                    "Wiederherstellung wurde abgebrochen.\n\n",
                    "Protected paths could not be verified. "
                    "Restore was cancelled.\n\n"
                ) + str(exc)
            )
            return

        try:
            with zipfile.ZipFile(data["path"], "r") as source:
                infos = {item.filename: item for item in source.infolist()}
                jobs = []

                for item in selected:
                    name = item.data(0, Qt.ItemDataRole.UserRole)
                    info = infos.get(name)
                    if info is None or info.is_dir():
                        raise ValueError(self.tr('Ungültiger Archiveintrag: {name}', 'Invalid archive entry: {name}').format(name=name))

                    if "\\" in name or "\x00" in name:
                        raise ValueError(self.tr('Ungültiger Pfad: {name}', 'Invalid path: {name}').format(name=name))

                    rel = PurePosixPath(name)
                    if (
                        rel.is_absolute()
                        or not rel.parts
                        or ".." in rel.parts
                        or ":" in rel.parts[0]
                    ):
                        raise ValueError(self.tr('Unsicherer ZIP-Pfad: {name}', 'Unsafe ZIP path: {name}').format(name=name))

                    if any(
                        (part.casefold().rstrip(' .') in {'speedy_oscam_build', 'speedy_bootstrap'} or part.casefold().rstrip(' .').startswith('.speedy-provision-'))
                        for part in rel.parts
                    ):
                        raise ValueError(self.tr('Geschützter Speedy-Pfad: {name}', 'Protected Speedy path: {name}').format(name=name))

                    if any(
                        part.casefold() in protected_dirs
                        or "s3" in part.casefold()
                        or "s4" in part.casefold()
                        for part in rel.parts[:-1]
                    ):
                        raise ValueError(self.tr('Geschützter Ordner: {name}', 'Protected folder: {name}').format(name=name))

                    if (
                        rel.name.casefold() in protected_files
                        or rel.suffix.casefold() == ".ini"
                    ):
                        raise ValueError(self.tr('Geschützte Datei: {name}', 'Protected file: {name}').format(name=name))

                    mode = info.external_attr >> 16
                    if stat.S_ISLNK(mode):
                        raise ValueError(self.tr('Symbolischer Link nicht erlaubt: {name}', 'Symbolic link not allowed: {name}').format(name=name))

                    destination = project.joinpath(*rel.parts)
                    destination_resolved = destination.resolve(strict=False)
                    destination_resolved.relative_to(project)

                    cursor = project
                    for part in rel.parts:
                        cursor = cursor / part
                        if cursor.is_symlink():
                            raise ValueError(self.tr('Symbolischer Link im Zielpfad: {name}', 'Symbolic link in destination path: {name}').format(name=name))

                    if any(
                        destination_resolved == custom
                        or custom in destination_resolved.parents
                        for custom in custom_paths
                    ):
                        raise ValueError(self.tr('Konfigurierter Schutzordner: {name}', 'Configured protected folder: {name}').format(name=name))

                    if destination.exists() and not destination.is_file():
                        raise ValueError(self.tr('Zieldatei ist keine reguläre Datei: {name}', 'Destination is not a regular file: {name}').format(name=name))

                    jobs.append((name, info, destination, destination.exists()))

                if not jobs:
                    return

                existing = [job for job in jobs if job[3]]
                names = "\n".join(
                    f"• {job[0]}" for job in jobs[:15]
                )
                if len(jobs) > 15:
                    names += self.tr('\n… und {count} weitere', '\n… and {count} more').format(count=len(jobs) - 15)

                question = self.tr(
                    "Folgende Dateien werden wiederhergestellt:\n\n",
                    "The following files will be restored:\n\n"
                ) + names

                if existing:
                    question += self.tr('\n\n{value} vorhandene Datei(en) werden nach deiner Bestätigung überschrieben.', '\n\n{value} existing file(s) will be overwritten after your confirmation.').format(value=len(existing))

                question += self.tr(
                    "\n\nVorhandene Zieldateien werden vorher in einer "
                    "separaten Sicherheitskopie gesichert.\nFortfahren?",
                    "\n\nExisting target files will first be saved in a "
                    "separate safety backup.\nContinue?"
                )

                confirm = QMessageBox(self)
                confirm.setIcon(QMessageBox.Icon.Question)
                confirm.setWindowTitle(
                    self.tr("Wiederherstellung bestätigen", "Confirm restore")
                )
                confirm.setText(question)

                yes_button = confirm.addButton(
                    self.tr("Ja", "Yes"),
                    QMessageBox.ButtonRole.YesRole
                )
                no_button = confirm.addButton(
                    self.tr("Nein", "No"),
                    QMessageBox.ButtonRole.NoRole
                )
                confirm.setDefaultButton(no_button)
                confirm.exec()

                if confirm.clickedButton() != yes_button:
                    return

                self.backup_dir.mkdir(parents=True, exist_ok=True)
                safety_path = None

                if existing:
                    stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
                    fd, temp_name = tempfile.mkstemp(
                        prefix="restore_safety_", suffix=".tmp",
                        dir=self.backup_dir
                    )
                    os.close(fd)
                    temp_safety = Path(temp_name)
                    safety_path = self.backup_dir / f"restore_safety_{stamp}.zip"

                    try:
                        with zipfile.ZipFile(
                            temp_safety, "w", zipfile.ZIP_DEFLATED,
                            compresslevel=1
                        ) as safety:
                            for name, info, destination, existed in existing:
                                safety.write(destination, arcname=name)

                        with zipfile.ZipFile(temp_safety, "r") as check:
                            if check.testzip() is not None:
                                raise RuntimeError(self.tr('Sicherheitskopie ist beschädigt.', 'Safety backup is corrupted.'))

                        os.replace(temp_safety, safety_path)
                    except Exception:
                        temp_safety.unlink(missing_ok=True)
                        raise

                changed = []

                def atomic_copy(reader, destination):
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    fd, temp_name = tempfile.mkstemp(
                        prefix=".timemachine_", suffix=".tmp",
                        dir=destination.parent
                    )
                    temp_file = Path(temp_name)
                    try:
                        with os.fdopen(fd, "wb") as output:
                            shutil.copyfileobj(reader, output, 1024 * 1024)
                            output.flush()
                            os.fsync(output.fileno())
                        os.replace(temp_file, destination)
                    except Exception:
                        temp_file.unlink(missing_ok=True)
                        raise

                try:
                    for name, info, destination, existed in jobs:
                        with source.open(info, "r") as member:
                            atomic_copy(member, destination)
                        changed.append((name, destination, existed))

                except Exception:
                    rollback_errors = []
                    if safety_path and safety_path.exists():
                        try:
                            with zipfile.ZipFile(safety_path, "r") as safety:
                                for name, destination, existed in reversed(changed):
                                    if existed:
                                        with safety.open(name, "r") as member:
                                            atomic_copy(member, destination)
                                    else:
                                        destination.unlink(missing_ok=True)
                        except Exception as rollback_error:
                            rollback_errors.append(str(rollback_error))
                    else:
                        for name, destination, existed in reversed(changed):
                            if not existed:
                                destination.unlink(missing_ok=True)

                    detail = self.tr(
                        "Wiederherstellung fehlgeschlagen. ",
                        "Restore failed. "
                    ) + str(__import__("sys").exc_info()[1])
                    if rollback_errors:
                        detail += self.tr('\nRollback-Fehler: ', '\nRollback errors: ') + "; ".join(rollback_errors)
                    if safety_path:
                        detail += self.tr('\nSicherheitskopie: {safety_path}', '\nSafety backup: {safety_path}').format(safety_path=safety_path)
                    raise RuntimeError(detail)

                QMessageBox.information(
                    self,
                    self.tr("Wiederherstellung abgeschlossen", "Restore complete"),
                    self.tr('{value} Datei(en) wurden wiederhergestellt.', '{value} file(s) were restored.').format(value=len(jobs)) + (
                        self.tr('\n\nSicherheitskopie:\n{safety_path}', '\n\nSafety backup:\n{safety_path}').format(safety_path=safety_path)
                        if safety_path else ""
                    )
                )
                self.refresh_archives()

        except Exception as exc:
            QMessageBox.critical(
                self,
                self.tr("Wiederherstellungsfehler", "Restore error"),
                str(exc)
            )

    def _show_preview(self, current, previous=None):
        self.preview.clear()

        if current is None:
            return

        filename = current.data(0, Qt.ItemDataRole.UserRole)
        archive_name = self.archive_combo.currentData()

        if not filename or archive_name not in self.archives:
            return

        data = self.archives[archive_name]
        entry = next(
            (item for item in data["entries"]
             if item.filename == filename),
            None
        )

        if entry is None:
            return

        details = [
            f"{self.tr('Datei', 'File')}: {filename}",
            f"{self.tr('Größe', 'Size')}: {self._format_size(entry.file_size)}",
            f"{self.tr('Komprimiert', 'Compressed')}: "
            f"{self._format_size(entry.compress_size)}",
            f"{self.tr('CRC32', 'CRC32')}: {entry.CRC:08X}",
            "",
        ]

        suffix = Path(filename).suffix.casefold()
        text_extensions = {
            ".py", ".txt", ".md", ".json", ".ini", ".cfg",
            ".conf", ".xml", ".html", ".css", ".js", ".log",
            ".yaml", ".yml", ".sh", ".bat", ".php", ".csv",
        }

        if suffix not in text_extensions:
            details.append(
                self.tr(
                    "Keine Textvorschau für diesen Dateityp.",
                    "No text preview for this file type."
                )
            )
        elif entry.file_size > 256 * 1024:
            details.append(
                self.tr(
                    "Datei ist größer als 256 KB. Vorschau aus Sicherheits- "
                    "und Performancegründen ausgelassen.",
                    "File exceeds 256 KB. Preview omitted for safety "
                    "and performance."
                )
            )
        else:
            try:
                with zipfile.ZipFile(data["path"], "r") as archive:
                    raw = archive.read(filename)

                if b"\x00" in raw:
                    details.append(
                        self.tr(
                            "Datei enthält Binärdaten.",
                            "File contains binary data."
                        )
                    )
                else:
                    details.append(
                        raw.decode("utf-8", errors="replace")
                    )

            except (OSError, KeyError, zipfile.BadZipFile, RuntimeError) as exc:
                details.append(
                    self.tr("Vorschau fehlgeschlagen: ", "Preview failed: ")
                    + str(exc)
                )

        self.preview.setPlainText("\n".join(details))
