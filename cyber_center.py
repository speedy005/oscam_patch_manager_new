"""Central OSCam Control Center window for OSCam Patch Manager."""

from button_icons import icon_button
from gui_screen_fit import ScreenDialog
from help_view_settings import FONT_LABELS
from control_center_view import (DEFAULT_FONT_PT, MIN_FONT_PT, MAX_FONT_PT,
                                 font_size, preferred_dimensions, fitted_dimensions,
                                 columns_for_width, font_roles)

from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QGridLayout, QFrame,
    QLabel, QPushButton, QMessageBox
)
from PyQt6.QtCore import Qt, QSize, QSettings, QTimer
from pathlib import Path
import os
import psutil


_CYBER_CENTER_DYNAMIC_TEXTS = {'de': {'modules': '10 MODULE',
        'files': '{count} Dateien',
        'conflicts': '{conflicts} Konflikte · {duplicates} Duplikate',
        'scan_errors': ' · {count} Scanfehler',
        'backup_size': '{size:.1f} MB belegt',
        'build_logs': '{count} Build-Logs'},
 'en': {'modules': '10 MODULES',
        'files': '{count} files',
        'conflicts': '{conflicts} conflicts · {duplicates} duplicates',
        'scan_errors': ' · {count} scan errors',
        'backup_size': '{size:.1f} MB used',
        'build_logs': '{count} build logs'},
 'it': {'modules': '10 MODULI',
        'files': '{count} file',
        'conflicts': '{conflicts} conflitti · {duplicates} duplicati',
        'scan_errors': ' · {count} errori di scansione',
        'backup_size': '{size:.1f} MB occupati',
        'build_logs': '{count} log di compilazione'},
 'gr': {'modules': '10 ΕΝΟΤΗΤΕΣ',
        'files': '{count} αρχεία',
        'conflicts': '{conflicts} συγκρούσεις · {duplicates} διπλότυπα',
        'scan_errors': ' · {count} σφάλματα σάρωσης',
        'backup_size': '{size:.1f} MB σε χρήση',
        'build_logs': '{count} αρχεία καταγραφής build'},
 'pl': {'modules': '10 MODUŁÓW',
        'files': '{count} plików',
        'conflicts': '{conflicts} konfliktów · {duplicates} duplikatów',
        'scan_errors': ' · {count} błędów skanowania',
        'backup_size': '{size:.1f} MB zajęte',
        'build_logs': '{count} dzienników kompilacji'},
 'tr': {'modules': '10 MODÜL',
        'files': '{count} dosya',
        'conflicts': '{conflicts} çakışma · {duplicates} yinelenen',
        'scan_errors': ' · {count} tarama hatası',
        'backup_size': '{size:.1f} MB kullanılıyor',
        'build_logs': '{count} derleme günlüğü'}}

def _cyber_center_text(owner, text_key, **kwargs):
    lang = str(getattr(owner, 'language', 'de')).strip().lower()[:2]
    if lang == 'el':
        lang = 'gr'
    texts = _CYBER_CENTER_DYNAMIC_TEXTS.get(lang, _CYBER_CENTER_DYNAMIC_TEXTS['en'])
    return texts[text_key].format(**kwargs)


class CyberCenterDialog(ScreenDialog):
    """Central launcher for the OSCam Control Center modules."""

    MODULES = [
        ("dashboard", "Live-System-Dashboard", "Live system dashboard",
         "CPU, RAM, Festplatte und Netzwerk", "CPU, RAM, disk and network"),
        ("terminal", "Cyber-Terminal", "Cyber terminal",
         "Animierte Systemmeldungen und Status", "Animated system messages and status"),
        ("timemachine", "Update-Zeitmaschine", "Update time machine",
         "Update-Verlauf und Wiederherstellung", "Update history and restore"),
        ("statistics", "Build-Statistik", "Build statistics",
         "Erfolge, Fehler und Build-Zeiten", "Successes, errors and build times"),
        ("notifications", "Smart-Benachrichtigungen", "Smart notifications",
         "Hinweise zu Updates und neuen Commits", "Notices about updates and new commits"),
        ("backup", "Backup-Explorer", "Backup explorer",
         "Backups durchsuchen und wiederherstellen", "Browse and restore backups"),
        ("startup", "Premium-Startanimation", "Premium startup animation",
         "Animierter Systemstart und Systemcheck", "Animated startup and system check"),
        ("compatibility", "Patch-Kompatibilitätsprüfung", "Patch Compatibility Scanner",
         "Patches auf doppelte Änderungen und Konflikte prüfen", "Check patches for duplicate changes and conflicts"),
        ("radar", "Patch Radar – Ampelsystem", "Patch Radar – Traffic Lights",
         "Patch-Varianten automatisch auf Konflikte prüfen", "Automatically scan patch variants for conflicts"),
        ("doctor", "Patch Doctor", "Patch Doctor",
         "Quellen, Commits, Trees und Hunks nur lesend prüfen", "Inspect sources, commits, trees and hunks read-only"),
    ]

    def __init__(self, parent=None, language="de", colors=None):
        super().__init__(parent)

        self.language = str(language).strip().lower()[:2]
        if self.language == "el":
            self.language = "gr"
        if self.language not in ("de", "en", "it", "gr", "pl", "tr"):
            self.language = "en"
        self.colors = colors if isinstance(colors, dict) else {}

        self.setWindowTitle(self._localized_center_title())
        self.setWindowFlag(Qt.WindowType.WindowMaximizeButtonHint, True)
        self.setSizeGripEnabled(True)
        self.settings = QSettings("OSCamPatchManager", "OSCamPatchManager")
        saved_size = self.settings.value("cyber_center/window_size")
        self._preferred_size = (preferred_dimensions(saved_size.width(), saved_size.height())
                                if isinstance(saved_size, QSize) and saved_size.isValid()
                                else (1120, 820))
        self._font_pt = font_size(self.settings.value("cyber_center/font_pt", DEFAULT_FONT_PT))
        self._auto_fitted_size = None
        self._build_ui()
        self._set_text_size(self._font_pt)

        screen = parent.screen() if parent is not None else self.screen()
        if screen is not None:
            area = screen.availableGeometry()
            size = fitted_dimensions(*self._preferred_size, area.width(), area.height())
        else:
            size = self._preferred_size
        self.resize(*size)
        self._auto_fitted_size = size
        if str(self.settings.value("cyber_center/maximized", False)).lower() in ("true", "1"):
            self.setWindowState(self.windowState() | Qt.WindowState.WindowMaximized)
        self.finished.connect(self._save_view_preferences)

        self._system_timer = QTimer(self)
        self._system_timer.timeout.connect(self._refresh_system_tile)
        self._system_timer.start(2000)

        self._scan_timer = QTimer(self)
        self._scan_timer.timeout.connect(self._refresh_scan_tiles)
        self._scan_timer.start(30000)

        self._refresh_system_tile()
        self._refresh_scan_tiles()


    def _localized_center_title(self):
        """Einheitlicher Fenstertitel fuer alle sechs Sprachen."""
        titles = {
            'de': 'OSCam Kontrollzentrum',
            'en': 'OSCam Control Center',
            'it': 'Centro di controllo OSCam',
            'gr': 'Κέντρο ελέγχου OSCam',
            'pl': 'Centrum sterowania OSCam',
            'tr': 'OSCam Kontrol Merkezi',
        }

        lang = str(getattr(self, "language", "en")).strip().lower()[:2]

        if lang == "el":
            lang = "gr"

        return titles.get(lang, titles["en"])

    def _tr(self, german, english):
        fixed = {
            "CYBER OPERATIONS  •  DEINE ZENTRALE KOMMANDOZENTRALE": {
                "en": "CYBER OPERATIONS  •  YOUR CENTRAL COMMAND CENTER",
                "it": "CYBER OPERATIONS  •  IL TUO CENTRO DI COMANDO",
                "gr": "CYBER OPERATIONS  •  ΤΟ ΚΕΝΤΡΙΚΟ ΣΟΥ ΚΕΝΤΡΟ ΕΛΕΓΧΟΥ",
                "pl": "CYBER OPERATIONS  •  TWOJE CENTRUM DOWODZENIA",
                "tr": "CYBER OPERATIONS  •  MERKEZİ KOMUTA KONTROLÜN",
            },
            "SYSTEMÜBERSICHT": {"en": "SYSTEM OVERVIEW", "it": "PANORAMICA DEL SISTEMA", "gr": "ΕΠΙΣΚΟΠΗΣΗ ΣΥΣΤΗΜΑΤΟΣ", "pl": "PRZEGLĄD SYSTEMU", "tr": "SİSTEM GENEL BAKIŞI"},
            "PATCH-MANAGEMENT": {"en": "PATCH MANAGEMENT", "it": "GESTIONE PATCH", "gr": "ΔΙΑΧΕΙΡΙΣΗ PATCH", "pl": "ZARZĄDZANIE PATCHAMI", "tr": "YAMA YÖNETİMİ"},
            "SICHERUNG": {"en": "BACKUP & RESTORE", "it": "BACKUP E RIPRISTINO", "gr": "ΑΝΤΙΓΡΑΦΑ & ΕΠΑΝΑΦΟΡΑ", "pl": "KOPIA ZAPASOWA I PRZYWRACANIE", "tr": "YEDEKLEME VE GERİ YÜKLEME"},
            "AUSWERTUNG": {"en": "ANALYTICS", "it": "STATISTICHE", "gr": "ΣΤΑΤΙΣΤΙΚΑ", "pl": "ANALITYKA", "tr": "ANALİZ"},
            "Daten werden geladen …": {"en": "Loading data …", "it": "Caricamento dati …", "gr": "Φόρτωση δεδομένων …", "pl": "Ładowanie danych …", "tr": "Veriler yükleniyor …"},
            "MODULE & FUNKTIONEN": {"en": "MODULES & FEATURES", "it": "MODULI E FUNZIONI", "gr": "ΕΝΟΤΗΤΕΣ & ΛΕΙΤΟΥΡΓΙΕΣ", "pl": "MODUŁY I FUNKCJE", "tr": "MODÜLLER VE ÖZELLİKLER"},
            "Wähle ein Modul zum Öffnen": {"en": "Select a module to open", "it": "Seleziona un modulo da aprire", "gr": "Επιλέξτε μια ενότητα", "pl": "Wybierz moduł do otwarcia", "tr": "Açmak için bir modül seçin"},
            "OSCAM MODULE": {"en": "OSCAM MODULE", "it": "MODULO OSCAM", "gr": "ΕΝΟΤΗΤΑ OSCAM", "pl": "MODUŁ OSCAM", "tr": "OSCAM MODÜLÜ"},
            "MODUL ÖFFNEN  →": {"en": "OPEN MODULE  →", "it": "APRI MODULO  →", "gr": "ΑΝΟΙΓΜΑ ΕΝΟΤΗΤΑΣ  →", "pl": "OTWÓRZ MODUŁ  →", "tr": "MODÜLÜ AÇ  →"},
            "OSCam Patch Manager  •  Alle zehn Module an einem Ort": {"en": "OSCam Patch Manager  •  All ten modules in one place", "it": "OSCam Patch Manager  •  Tutti e dieci i moduli in un unico posto", "gr": "OSCam Patch Manager  •  Και οι δέκα ενότητες σε ένα μέρος", "pl": "OSCam Patch Manager  •  Wszystkie dziesięć modułów w jednym miejscu", "tr": "OSCam Patch Manager  •  On modül tek yerde"},
            "SCHLIESSEN": {"en": "CLOSE", "it": "CHIUDI", "gr": "ΚΛΕΙΣΙΜΟ", "pl": "ZAMKNIJ", "tr": "KAPAT"},
            "OSCam Control Center schließen": {"en": "Close OSCam Control Center", "it": "Chiudi OSCam Control Center", "gr": "Κλείσιμο OSCam Control Center", "pl": "Zamknij OSCam Control Center", "tr": "OSCam Control Center'ı kapat"},
            "Live-Auslastung": {"en": "Live utilization", "it": "Utilizzo in tempo reale", "gr": "Ζωντανή χρήση πόρων", "pl": "Bieżące wykorzystanie", "tr": "Canlı kullanım"},
            "Keine Builds": {"en": "No builds", "it": "Nessuna compilazione", "gr": "Δεν υπάρχουν builds", "pl": "Brak kompilacji", "tr": "Derleme yok"},
            "Letzter Build: Erfolg": {"en": "Latest build: success", "it": "Ultima compilazione: riuscita", "gr": "Τελευταίο build: επιτυχία", "pl": "Ostatnia kompilacja: sukces", "tr": "Son derleme: başarılı"},
            "Letzter Build: Fehler": {"en": "Latest build: failed", "it": "Ultima compilazione: errore", "gr": "Τελευταίο build: αποτυχία", "pl": "Ostatnia kompilacja: błąd", "tr": "Son derleme: başarısız"},
            "Letzter Build: unvollständig": {"en": "Latest build: incomplete", "it": "Ultima compilazione: incompleta", "gr": "Τελευταίο build: ημιτελές", "pl": "Ostatnia kompilacja: nieukończona", "tr": "Son derleme: tamamlanmadı"},
            "Live-System-Dashboard": {"it": "Dashboard del sistema in tempo reale", "gr": "Ζωντανός πίνακας συστήματος", "pl": "Panel systemowy na żywo", "tr": "Canlı sistem paneli"},
            "Cyber-Terminal": {"it": "Terminale Cyber", "gr": "Cyber τερματικό", "pl": "Terminal Cyber", "tr": "Siber Terminal"},
            "Update-Zeitmaschine": {"it": "Cronologia aggiornamenti", "gr": "Χρονομηχανή ενημερώσεων", "pl": "Maszyna czasu aktualizacji", "tr": "Güncelleme zaman makinesi"},
            "Build-Statistik": {"it": "Statistiche compilazioni", "gr": "Στατιστικά build", "pl": "Statystyki kompilacji", "tr": "Derleme istatistikleri"},
            "Smart-Benachrichtigungen": {"it": "Notifiche intelligenti", "gr": "Έξυπνες ειδοποιήσεις", "pl": "Inteligentne powiadomienia", "tr": "Akıllı bildirimler"},
            "Backup-Explorer": {"it": "Esplora backup", "gr": "Εξερεύνηση αντιγράφων ασφαλείας", "pl": "Eksplorator kopii zapasowych", "tr": "Yedek gezgini"},
            "Premium-Startanimation": {"it": "Animazione di avvio premium", "gr": "Premium κινούμενη εκκίνηση", "pl": "Animacja uruchamiania premium", "tr": "Premium açılış animasyonu"},
            "Patch-Kompatibilitätsprüfung": {"it": "Verifica compatibilità patch", "gr": "Έλεγχος συμβατότητας patch", "pl": "Kontrola zgodności patchy", "tr": "Yama uyumluluk denetimi"},
            "Patch Radar – Ampelsystem": {"it": "Patch Radar – sistema a semaforo", "gr": "Patch Radar – σύστημα φωτεινών ενδείξεων", "pl": "Patch Radar – sygnalizacja świetlna", "tr": "Patch Radar – trafik ışığı sistemi"},
            "Patch Doctor": {"it": "Patch Doctor", "gr": "Patch Doctor", "pl": "Patch Doctor", "tr": "Patch Doctor"},
            "Quellen, Commits, Trees und Hunks nur lesend prüfen": {"en": "Inspect sources, commits, trees and hunks read-only", "it": "Esamina fonti, commit, alberi e hunk in sola lettura", "gr": "Έλεγχος πηγών, commit, δέντρων και hunk μόνο για ανάγνωση", "pl": "Sprawdź źródła, commity, drzewa i hunki tylko do odczytu", "tr": "Kaynakları, commitleri, ağaçları ve hunkları salt okunur inceleyin"},
            "CPU, RAM, Festplatte und Netzwerk": {"it": "CPU, RAM, disco e rete", "gr": "CPU, RAM, δίσκος και δίκτυο", "pl": "CPU, RAM, dysk i sieć", "tr": "CPU, RAM, disk ve ağ"},
            "Animierte Systemmeldungen und Status": {"it": "Messaggi e stato del sistema animati", "gr": "Κινούμενα μηνύματα και κατάσταση συστήματος", "pl": "Animowane komunikaty i stan systemu", "tr": "Animasyonlu sistem mesajları ve durumu"},
            "Update-Verlauf und Wiederherstellung": {"it": "Cronologia aggiornamenti e ripristino", "gr": "Ιστορικό ενημερώσεων και επαναφορά", "pl": "Historia aktualizacji i przywracanie", "tr": "Güncelleme geçmişi ve geri yükleme"},
            "Erfolge, Fehler und Build-Zeiten": {"it": "Successi, errori e tempi di compilazione", "gr": "Επιτυχίες, σφάλματα και χρόνοι build", "pl": "Sukcesy, błędy i czasy kompilacji", "tr": "Başarılar, hatalar ve derleme süreleri"},
            "Hinweise zu Updates und neuen Commits": {"it": "Avvisi su aggiornamenti e nuovi commit", "gr": "Ειδοποιήσεις για ενημερώσεις και νέα commit", "pl": "Informacje o aktualizacjach i nowych commitach", "tr": "Güncellemeler ve yeni commitler hakkında bildirimler"},
            "Backups durchsuchen und wiederherstellen": {"it": "Esplora e ripristina i backup", "gr": "Περιήγηση και επαναφορά αντιγράφων", "pl": "Przeglądaj i przywracaj kopie zapasowe", "tr": "Yedekleri incele ve geri yükle"},
            "Animierter Systemstart und Systemcheck": {"it": "Avvio animato e controllo del sistema", "gr": "Κινούμενη εκκίνηση και έλεγχος συστήματος", "pl": "Animowany start i kontrola systemu", "tr": "Animasyonlu sistem başlangıcı ve denetimi"},
            "Patches auf doppelte Änderungen und Konflikte prüfen": {"it": "Controlla modifiche duplicate e conflitti nelle patch", "gr": "Έλεγχος διπλών αλλαγών και συγκρούσεων στα patch", "pl": "Sprawdź zduplikowane zmiany i konflikty patchy", "tr": "Yamalardaki yinelenen değişiklikleri ve çakışmaları denetle"},
            "Patch-Varianten automatisch auf Konflikte prüfen": {"it": "Controlla automaticamente i conflitti tra varianti patch", "gr": "Αυτόματος έλεγχος συγκρούσεων μεταξύ παραλλαγών patch", "pl": "Automatycznie sprawdzaj konflikty między wariantami patchy", "tr": "Yama varyantlarını çakışmalara karşı otomatik denetle"},
        }
        if self.language == "de":
            return german
        if german in fixed:
            return fixed[german].get(self.language, english)

        import re
        patterns = (
            (r"^(\d+) Dateien$", {
                "en": "{} files", "it": "{} file", "gr": "{} αρχεία",
                "pl": "{} plików", "tr": "{} dosya"
            }),
            (r"^(\d+) Build-Logs$", {
                "en": "{} build logs", "it": "{} log di compilazione",
                "gr": "{} αρχεία καταγραφής build",
                "pl": "{} dzienników kompilacji", "tr": "{} derleme günlüğü"
            }),
            (r"^([0-9.,]+) MB belegt$", {
                "en": "{} MB used", "it": "{} MB utilizzati",
                "gr": "{} MB σε χρήση", "pl": "{} MB zajęte",
                "tr": "{} MB kullanılıyor"
            }),
        )
        for pattern, values in patterns:
            match = re.match(pattern, german)
            if match:
                return values.get(self.language, english).format(match.group(1))

        if "Konflikte" in german and "Duplikate" in german:
            import re
            nums = re.findall(r"\d+", german)
            if len(nums) == 2:
                templates = {
                    "en": "{} conflicts · {} duplicates",
                    "it": "{} conflitti · {} duplicati",
                    "gr": "{} συγκρούσεις · {} διπλότυπα",
                    "pl": "{} konfliktów · {} duplikatów",
                    "tr": "{} çakışma · {} kopya",
                }
                return templates.get(self.language, english).format(*nums)
        if "Scanfehler" in german:
            import re
            num = re.search(r"\d+", german)
            if num:
                templates = {
                    "en": " · {} scan errors", "it": " · {} errori di scansione",
                    "gr": " · {} σφάλματα σάρωσης",
                    "pl": " · {} błędów skanowania",
                    "tr": " · {} tarama hatası",
                }
                return templates.get(self.language, english).format(num.group())
        return english

    def _build_ui(self):
        layout = self.make_content()
        layout.setContentsMargins(26, 22, 26, 22)
        layout.setSpacing(16)

        # Header
        header = QHBoxLayout()
        header.setSpacing(12)

        brand = QVBoxLayout()
        brand.setSpacing(4)

        title = QLabel(self._localized_center_title().upper())
        title.setObjectName("mainTitle")
        title.setWordWrap(True)

        subtitle = QLabel(self._tr(
            "CYBER OPERATIONS  •  DEINE ZENTRALE KOMMANDOZENTRALE",
            "CYBER OPERATIONS  •  YOUR CENTRAL COMMAND CENTER"
        ))
        subtitle.setObjectName("subtitle")
        subtitle.setWordWrap(True)

        brand.addWidget(title)
        brand.addWidget(subtitle)
        header.addLayout(brand)
        header.addStretch(1)

        module_count = QLabel(_cyber_center_text(self, "modules"))
        module_count.setObjectName("moduleCount")
        module_count.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header.addWidget(module_count)

        layout.addLayout(header)

        separator = QFrame()
        separator.setObjectName("cyberSeparator")
        separator.setFixedHeight(2)
        layout.addWidget(separator)

        # Overview tiles – descriptive categories, no fabricated live values.
        overview = QGridLayout()
        overview.setSpacing(12)

        overview_items = [
            ("system", self._tr("SYSTEMÜBERSICHT", "SYSTEM OVERVIEW"), "01"),
            ("patches", self._tr("PATCH-MANAGEMENT", "PATCH MANAGEMENT"), "02"),
            ("backups", self._tr("SICHERUNG", "BACKUP & RESTORE"), "03"),
            ("builds", self._tr("AUSWERTUNG", "ANALYTICS"), "04"),
        ]

        self.overview_values = {}
        self.overview_details = {}

        for index, (key, heading_text, number) in enumerate(overview_items):
            tile = QFrame()
            tile.setObjectName("infoCard")

            tile_layout = QVBoxLayout(tile)
            tile_layout.setContentsMargins(14, 12, 14, 12)
            tile_layout.setSpacing(5)

            number_label = QLabel(number)
            number_label.setObjectName("infoNumber")

            heading = QLabel(heading_text)
            heading.setObjectName("infoHeading")
            heading.setWordWrap(True)

            value = QLabel("—")
            value.setObjectName("infoValue")
            value.setWordWrap(True)

            detail = QLabel(self._tr("Daten werden geladen …", "Loading data …"))
            detail.setObjectName("infoDescription")
            detail.setWordWrap(True)

            tile_layout.addWidget(number_label)
            tile_layout.addWidget(heading)
            tile_layout.addWidget(value)
            tile_layout.addWidget(detail)

            self.overview_values[key] = value
            self.overview_details[key] = detail
            overview.addWidget(tile, 0, index)

        layout.addLayout(overview)

        section_header = QVBoxLayout()

        section_title = QLabel(self._tr(
            "MODULE & FUNKTIONEN",
            "MODULES & FEATURES"
        ))
        section_title.setObjectName("sectionTitle")
        section_title.setWordWrap(True)

        section_hint = QLabel(self._tr(
            "Wähle ein Modul zum Öffnen",
            "Select a module to open"
        ))
        section_hint.setObjectName("sectionHint")
        section_hint.setWordWrap(True)

        section_header.addWidget(section_title)
        section_header.addWidget(section_hint)
        layout.addLayout(section_header)

        # Module cards
        grid = QGridLayout()
        grid.setSpacing(14)

        self.module_buttons = {}

        for index, module in enumerate(self.MODULES):
            key, de_title, en_title, de_desc, en_desc = module
            title = self._tr(de_title, en_title)
            description_text = self._tr(de_desc, en_desc)

            card = QFrame()
            card.setObjectName("cyberCard")
            card.setMinimumHeight(158)
            card.setToolTip(f"{title}\n{description_text}")

            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(16, 13, 16, 14)
            card_layout.setSpacing(8)

            top_row = QHBoxLayout()

            number = QLabel(f"{index + 1:02d}")
            number.setObjectName("cardNumber")

            category = QLabel(self._tr("OSCAM MODULE", "OSCAM MODULE"))
            category.setObjectName("cardCategory")
            category.setWordWrap(True)

            top_row.addWidget(number)
            top_row.addStretch(1)
            top_row.addWidget(category)

            heading = QLabel(title)
            heading.setObjectName("cardHeading")
            heading.setWordWrap(True)

            description = QLabel(description_text)
            description.setObjectName("cardDescription")
            description.setWordWrap(True)

            button = icon_button('open', self._tr(
                "MODUL ÖFFNEN  →",
                "OPEN MODULE  →"
            ))
            button.setObjectName("moduleButton")
            button.setMinimumHeight(36)
            button.setToolTip(f"{title} – {description_text}")
            button.clicked.connect(
                lambda checked=False, module_key=key:
                self._open_module(module_key)
            )

            card_layout.addLayout(top_row)
            card_layout.addWidget(heading)
            card_layout.addWidget(description)
            card_layout.addStretch(1)
            card_layout.addWidget(button)

            grid.addWidget(card, index // 3, index % 3)
            self.module_buttons[key] = button

        layout.addLayout(grid, 1)
        self._cards = [grid.itemAt(i).widget() for i in range(grid.count())]
        self._card_grid = grid
        self._overview = overview
        self._tiles = [overview.itemAt(i).widget() for i in range(overview.count())]
        self._columns = (3, 4)
        self._arrange_cards()

        size_label, smaller_tip, larger_tip, reset_label = FONT_LABELS[self.language]
        self.font_label = QLabel()
        self.font_label.setWordWrap(True)
        self.font_label.setAccessibleName(size_label)
        zoom_row = QHBoxLayout()
        self.font_smaller = QPushButton("A−")
        self.font_smaller.setToolTip(smaller_tip)
        self.font_smaller.setAccessibleName(smaller_tip)
        self.font_smaller.clicked.connect(lambda: self._set_text_size(self._font_pt - 1))
        self.font_larger = QPushButton("A+")
        self.font_larger.setToolTip(larger_tip)
        self.font_larger.setAccessibleName(larger_tip)
        self.font_larger.clicked.connect(lambda: self._set_text_size(self._font_pt + 1))
        self.font_reset = QPushButton(reset_label)
        self.font_reset.clicked.connect(lambda: self._set_text_size(DEFAULT_FONT_PT))
        for button in (self.font_smaller, self.font_larger, self.font_reset):
            zoom_row.addWidget(button)
        zoom_row.addStretch(1)
        # Keep text controls accessible at the top, even in a long single-column view.
        layout.insertWidget(1, self.font_label)
        layout.insertLayout(2, zoom_row)

        footer_row = QVBoxLayout()

        footer = QLabel(self._tr(
            "OSCam Patch Manager  •  Alle zehn Module an einem Ort",
            "OSCam Patch Manager  •  All ten modules in one place"
        ))
        footer.setObjectName("footerLabel")
        footer.setWordWrap(True)

        close_button = icon_button('close', self._tr("SCHLIESSEN", "CLOSE"))
        close_button.setObjectName("closeButton")
        close_button.setMinimumSize(130, 38)
        close_button.setToolTip(self._tr(
            "OSCam Control Center schließen",
            "Close OSCam Control Center"
        ))
        close_button.clicked.connect(self.close)

        footer_row.addWidget(footer)
        footer_row.addWidget(close_button)
        layout.addLayout(footer_row)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, "_cards"):
            self._arrange_cards()

    def _arrange_cards(self):
        # Width in device-independent units. Changing rows preserves focus and connections.
        width = self.width()
        columns = columns_for_width(width, self._font_pt)
        if columns == self._columns:
            return
        self._columns = columns
        for layout, widgets, count in ((self._card_grid, self._cards, columns[0]),
                                       (self._overview, self._tiles, columns[1])):
            for widget in widgets:
                layout.removeWidget(widget)
            for index, widget in enumerate(widgets):
                layout.addWidget(widget, *divmod(index, count))

    def _set_text_size(self, value):
        self._font_pt = font_size(value)
        self.font_label.setText(f"{FONT_LABELS[self.language][0]}: {self._font_pt} pt")
        self.font_smaller.setEnabled(self._font_pt > MIN_FONT_PT)
        self.font_larger.setEnabled(self._font_pt < MAX_FONT_PT)
        self.font_reset.setEnabled(self._font_pt != DEFAULT_FONT_PT)
        self._apply_theme()
        self._arrange_cards()

    def _apply_theme(self):
        sizes = font_roles(self._font_pt)
        bg = self.colors.get("bg", "#14201D")
        fg = self.colors.get("fg", "#DFFF00")
        hover = self.colors.get("hover", "#BFFF00")
        active = self.colors.get("active", "#101815")
        window_bg = self.colors.get("window_bg", "#0D1513")

        self.body.setStyleSheet(f"""
            QDialog, QWidget#scrollBody {{
                background-color: {window_bg};
                color: {fg};
            }}

            QLabel {{
                font-size: {sizes["body"]}pt;
                color: {fg};
                background: transparent;
            }}

            QLabel#mainTitle {{
                color: {fg};
                font-size: {sizes["title"]}pt;
                font-weight: 900;
                letter-spacing: 2px;
            }}

            QLabel#subtitle {{
                color: #8DA69A;
                font-size: {sizes["body"]}pt;
                font-weight: bold;
                letter-spacing: 1px;
            }}

            QLabel#moduleCount {{
                color: {fg};
                background-color: {bg};
                border: 1px solid {hover};
                border-radius: 8px;
                padding: 11px 16px;
                font-size: {sizes["body"]}pt;
                font-weight: bold;
            }}

            QFrame#cyberSeparator {{
                background-color: {hover};
                border: none;
                max-height: 2px;
            }}

            QFrame#infoCard {{
                background-color: #17231F;
                border: 1px solid #30443A;
                border-radius: 9px;
            }}

            QFrame#infoCard:hover {{
                border: 1px solid {hover};
                background-color: #1B2B24;
            }}

            QLabel#infoNumber {{
                color: {hover};
                font-size: {sizes["body"]}pt;
                font-weight: bold;
            }}

            QLabel#infoHeading {{
                color: {fg};
                font-size: {sizes["heading"]}pt;
                font-weight: 900;
            }}

            QLabel#infoValue {{
                color: {hover};
                font-size: {sizes["value"]}pt;
                font-weight: 900;
            }}

            QLabel#infoDescription {{
                color: #9CB0A4;
                font-size: {sizes["body"]}pt;
            }}

            QLabel#sectionTitle {{
                color: {fg};
                font-size: {sizes["heading"]}pt;
                font-weight: 900;
                letter-spacing: 1px;
            }}

            QLabel#sectionHint {{
                color: #81968A;
                font-size: {sizes["body"]}pt;
            }}

            QFrame#cyberCard {{
                background-color: {bg};
                border: 1px solid #30443A;
                border-radius: 10px;
            }}

            QFrame#cyberCard:hover {{
                background-color: #1B2B24;
                border: 1px solid {hover};
            }}

            QLabel#cardNumber {{
                color: {hover};
                font-size: {sizes["number"]}pt;
                font-weight: 900;
            }}

            QLabel#cardCategory {{
                color: #81968A;
                font-size: {sizes["body"]}pt;
                font-weight: bold;
                letter-spacing: 1px;
            }}

            QLabel#cardHeading {{
                color: {fg};
                font-size: {sizes["heading"]}pt;
                font-weight: 900;
            }}

            QLabel#cardDescription {{
                color: #A7B8AE;
                font-size: {sizes["body"]}pt;
            }}

            QPushButton {{
                color: {fg};
                background-color: #1B2B24;
                border: 1px solid #526B5B;
                border-radius: 7px;
                padding: 7px 11px;
                font-size: {sizes["body"]}pt;
                font-weight: bold;
            }}

            QPushButton#moduleButton {{
                text-align: left;
                padding-left: 12px;
            }}

            QPushButton:hover {{
                color: {active};
                background-color: {hover};
                border: 1px solid {hover};
            }}

            QPushButton:pressed {{
                background-color: {active};
                color: {fg};
                border: 2px solid {fg};
            }}

            QPushButton#closeButton {{
                background-color: transparent;
                border: 1px solid #526B5B;
            }}

            QLabel#footerLabel {{
                color: #81968A;
                font-size: {sizes["body"]}pt;
            }}

            QToolTip {{
                color: {fg};
                background-color: {bg};
                border: 1px solid {hover};
                padding: 7px 9px;
                border-radius: 5px;
                font-size: {sizes["body"]}pt;
            }}
        """)

    def _refresh_system_tile(self):
        try:
            cpu = psutil.cpu_percent(interval=None)
            ram = psutil.virtual_memory().percent
            self.overview_values["system"].setText(
                f"CPU {cpu:.0f}%  |  RAM {ram:.0f}%"
            )
            self.overview_details["system"].setText(
                self._tr("Live-Auslastung", "Live utilization")
            )
        except Exception as exc:
            self.overview_values["system"].setText("—")
            self.overview_details["system"].setText(str(exc))

    def _refresh_scan_tiles(self):
        root = Path(__file__).resolve().parent

        # Patch-Auswertung mit derselben Logik wie Patch Radar.
        try:
            from itertools import combinations
            from patch_compatibility_scanner import _parse_patch, _overlap

            variants = [
                ("S3", "s3/support/patches"),
                ("S3 Speedy005", "s3_speedy005/support/patches"),
                ("NCam Bonecrew", "s3_ncam_bonecrew/support/patches"),
                ("S4", "s4/data/patches"),
            ]
            parsed = []
            patch_total = 0
            patch_errors = 0

            for variant, relative in variants:
                folder = root / relative
                if not folder.is_dir():
                    patch_errors += 1
                    continue
                try:
                    files = sorted(
                        item for item in folder.iterdir()
                        if item.is_file()
                        and item.suffix.lower() in (".patch", ".diff")
                    )
                except OSError:
                    patch_errors += 1
                    continue

                patch_total += len(files)
                for path in files:
                    try:
                        parsed.append({
                            "variant": variant,
                            "entries": _parse_patch(path),
                        })
                    except Exception:
                        patch_errors += 1

            conflicts = 0
            duplicates = 0
            for first, second in combinations(parsed, 2):
                if first["variant"] == second["variant"]:
                    continue
                for file_a in first["entries"]:
                    for file_b in second["entries"]:
                        if file_a["path"] != file_b["path"]:
                            continue
                        for hunk_a in file_a["hunks"]:
                            for hunk_b in file_b["hunks"]:
                                if hunk_a["changes"] and hunk_a["changes"] == hunk_b["changes"]:
                                    duplicates += 1
                                elif _overlap(hunk_a, hunk_b):
                                    conflicts += 1

            self.overview_values["patches"].setText(
                _cyber_center_text(self, "files", count=patch_total)
            )
            detail = _cyber_center_text(self, "conflicts", conflicts=conflicts, duplicates=duplicates)
            if patch_errors:
                detail += _cyber_center_text(self, "scan_errors", count=patch_errors)
            self.overview_details["patches"].setText(detail)
        except Exception as exc:
            self.overview_values["patches"].setText("—")
            self.overview_details["patches"].setText(str(exc))

        # Backup-Auswertung anhand der Verzeichnisse des Backup Explorers.
        try:
            backup_sources = (
                "backup", "backups", "patch_sicherungen", "s4/data/backups"
            )
            backup_count = 0
            backup_bytes = 0

            for relative in backup_sources:
                folder = root / relative
                if not folder.is_dir():
                    continue
                for current, directories, filenames in os.walk(folder):
                    current_path = Path(current)
                    depth = len(current_path.relative_to(folder).parts)
                    if depth >= 8:
                        directories[:] = []
                    for filename in filenames:
                        file_path = current_path / filename
                        try:
                            if file_path.is_file():
                                backup_count += 1
                                backup_bytes += file_path.stat().st_size
                        except OSError:
                            pass

            size_mb = backup_bytes / (1024 * 1024)
            self.overview_values["backups"].setText(
                _cyber_center_text(self, "files", count=backup_count)
            )
            self.overview_details["backups"].setText(
                _cyber_center_text(self, "backup_size", size=size_mb)
            )
        except Exception as exc:
            self.overview_values["backups"].setText("—")
            self.overview_details["backups"].setText(str(exc))

        # Build-Status nach denselben Regeln wie BuildStatisticsDialog.
        try:
            import re
            log_dir = root / "build_logs"
            logs = list(log_dir.glob("*.log")) if log_dir.is_dir() else []
            latest_status = self._tr("Keine Builds", "No builds")

            if logs:
                latest = max(logs, key=lambda item: item.stat().st_mtime)
                content = latest.read_text(encoding="utf-8", errors="replace")
                finish = re.search(
                    r"SIMPLEBUILD_FINISHED:exit=(-?\d+)", content
                )

                if finish:
                    successful = int(finish.group(1)) == 0
                    latest_status = self._tr(
                        "Letzter Build: Erfolg" if successful else "Letzter Build: Fehler",
                        "Latest build: success" if successful else "Latest build: failed"
                    )
                elif "numeric argument required" in content or re.search(
                    r"SIMPLEBUILD_FINISHED:exit=\s*(?:\r?$)", content, re.M
                ):
                    latest_status = self._tr(
                        "Letzter Build: Fehler", "Latest build: failed"
                    )
                else:
                    latest_status = self._tr(
                        "Letzter Build: unvollständig",
                        "Latest build: incomplete"
                    )

            self.overview_values["builds"].setText(
                _cyber_center_text(self, "build_logs", count=len(logs))
            )
            self.overview_details["builds"].setText(latest_status)
        except Exception as exc:
            self.overview_values["builds"].setText("—")
            self.overview_details["builds"].setText(str(exc))

    def fit_screen(self, center=False):
        before = (self.width(), self.height())
        super().fit_screen(center=center)
        after = (self.width(), self.height())
        if before != after:
            self._auto_fitted_size = after

    def _save_view_preferences(self, *_):
        maximized = self.isMaximized()
        normal = self.normalGeometry()
        size = (normal.width(), normal.height()) if maximized and normal.isValid() else (self.width(), self.height())
        if size == self._auto_fitted_size:
            size = self._preferred_size
        self.settings.setValue("cyber_center/window_size", QSize(*preferred_dimensions(*size)))
        self.settings.setValue("cyber_center/maximized", maximized)
        self.settings.setValue("cyber_center/font_pt", self._font_pt)
        self.settings.sync()

    def _open_module(self, module_key):
        if module_key == "doctor":
            from patch_doctor_dialog import PatchDoctorDialog

            if not hasattr(self, "_patch_doctor_window") or self._patch_doctor_window is None:
                self._patch_doctor_window = PatchDoctorDialog(
                    self, language=self.language, colors=self.colors,
                )
            self._patch_doctor_window.show()
            self._patch_doctor_window.raise_()
            self._patch_doctor_window.activateWindow()
            return

        if module_key == "radar":
            from patch_radar import PatchRadarDialog

            if not hasattr(self, "_patch_radar_window") or self._patch_radar_window is None:
                self._patch_radar_window = PatchRadarDialog(
                    self,
                    language=self.language,
                    colors=self.colors,
                )

            self._patch_radar_window.refresh_scan()
            self._patch_radar_window.show()
            self._patch_radar_window.raise_()
            self._patch_radar_window.activateWindow()
            return

        if module_key == "compatibility":
            from patch_compatibility_scanner import PatchCompatibilityDialog

            if not hasattr(self, "_compatibility_window") or self._compatibility_window is None:
                self._compatibility_window = PatchCompatibilityDialog(
                    self,
                    language=self.language,
                    colors=self.colors,
                )

            self._compatibility_window.show()
            self._compatibility_window.raise_()
            self._compatibility_window.activateWindow()
            return
        if module_key == "startup":
            from startup_settings import StartupSettingsDialog

            dialog = StartupSettingsDialog(
                self,
                language=self.language,
                colors=self.colors,
            )
            dialog.exec()
            return

        if module_key == "dashboard":
            from system_dashboard import SystemDashboardDialog

            if not hasattr(self, "_dashboard_window") or self._dashboard_window is None:
                self._dashboard_window = SystemDashboardDialog(
                    self,
                    language=self.language,
                    colors=self.colors,
                )

            self._dashboard_window.show()
            self._dashboard_window.raise_()
            self._dashboard_window.activateWindow()
            return

        if module_key == "terminal":
            from cyber_terminal import CyberTerminalDialog

            if not hasattr(self, "_terminal_window") or self._terminal_window is None:
                self._terminal_window = CyberTerminalDialog(
                    self,
                    language=self.language,
                    colors=self.colors,
                )

            self._terminal_window.show()
            self._terminal_window.raise_()
            self._terminal_window.activateWindow()
            return

        if module_key == "timemachine":
            from update_timemachine import UpdateTimeMachineDialog

            if not hasattr(self, "_timemachine_window") or self._timemachine_window is None:
                self._timemachine_window = UpdateTimeMachineDialog(
                    self,
                    language=self.language,
                    colors=self.colors,
                )

            self._timemachine_window.show()
            self._timemachine_window.raise_()
            self._timemachine_window.activateWindow()
            return

        if module_key == "backup":
            from backup_explorer import BackupExplorerDialog

            if not hasattr(self, "_backup_explorer_window") or self._backup_explorer_window is None:
                self._backup_explorer_window = BackupExplorerDialog(
                    self,
                    language=self.language,
                    colors=self.colors,
                )

            self._backup_explorer_window.refresh_backups()
            self._backup_explorer_window.show()
            self._backup_explorer_window.raise_()
            self._backup_explorer_window.activateWindow()
            return

        if module_key == "notifications":
            from smart_notifications import SmartNotificationsDialog

            if not hasattr(self, "_notifications_window") or self._notifications_window is None:
                self._notifications_window = SmartNotificationsDialog(
                    self,
                    language=self.language,
                    colors=self.colors,
                )

            self._notifications_window.refresh_notifications()
            self._notifications_window.show()
            self._notifications_window.raise_()
            self._notifications_window.activateWindow()
            return

        if module_key == "statistics":
            from build_statistics import BuildStatisticsDialog

            if not hasattr(self, "_statistics_window") or self._statistics_window is None:
                self._statistics_window = BuildStatisticsDialog(
                    self,
                    language=self.language,
                    colors=self.colors,
                )

            self._statistics_window.refresh_statistics()
            self._statistics_window.show()
            self._statistics_window.raise_()
            self._statistics_window.activateWindow()
            return

        titles = {
            key: self._tr(de_title, en_title)
            for key, de_title, en_title, _, _ in self.MODULES
        }
        messages = {
            "de": "Das Modul „{title}“ wird in einem der nächsten Schritte integriert.",
            "en": "The module “{title}” will be integrated in a later step.",
            "it": "Il modulo „{title}“ sarà integrato in una fase successiva.",
            "gr": "Η ενότητα „{title}“ θα ενσωματωθεί σε επόμενο στάδιο.",
            "pl": "Moduł „{title}” zostanie zintegrowany w jednym z kolejnych etapów.",
            "tr": "“{title}” modülü sonraki aşamalardan birinde entegre edilecek."
        }
        QMessageBox.information(
            self,
            self._localized_center_title(),
            messages.get(self.language, messages["en"]).format(
                title=titles[module_key]
            )
        )
