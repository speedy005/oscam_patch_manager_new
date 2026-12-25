"""Animated Cyber Terminal for OSCam Patch Manager."""

from button_icons import icon_button, set_button_icon

import random
import psutil

from datetime import datetime
from PyQt6.QtCore import QTimer
from PyQt6.QtGui import QTextCursor, QColor, QTextCharFormat
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QTextEdit, QPushButton
)


_CYBER_TERMINAL_CATEGORIES = {'de': {'SYSTEM': 'SYSTEM',
        'CPU': 'CPU',
        'MEMORY': 'SPEICHER',
        'NETWORK': 'NETZWERK',
        'SCAN': 'SCAN',
        'SECURITY': 'SICHERHEIT',
        'BOOT': 'START'},
 'en': {'SYSTEM': 'SYSTEM',
        'CPU': 'CPU',
        'MEMORY': 'MEMORY',
        'NETWORK': 'NETWORK',
        'SCAN': 'SCAN',
        'SECURITY': 'SECURITY',
        'BOOT': 'BOOT'},
 'it': {'SYSTEM': 'SISTEMA',
        'CPU': 'CPU',
        'MEMORY': 'MEMORIA',
        'NETWORK': 'RETE',
        'SCAN': 'SCANSIONE',
        'SECURITY': 'SICUREZZA',
        'BOOT': 'AVVIO'},
 'gr': {'SYSTEM': 'ΣΥΣΤΗΜΑ',
        'CPU': 'CPU',
        'MEMORY': 'ΜΝΗΜΗ',
        'NETWORK': 'ΔΙΚΤΥΟ',
        'SCAN': 'ΣΑΡΩΣΗ',
        'SECURITY': 'ΑΣΦΑΛΕΙΑ',
        'BOOT': 'ΕΚΚΙΝΗΣΗ'},
 'pl': {'SYSTEM': 'SYSTEM',
        'CPU': 'CPU',
        'MEMORY': 'PAMIĘĆ',
        'NETWORK': 'SIEĆ',
        'SCAN': 'SKAN',
        'SECURITY': 'OCHRONA',
        'BOOT': 'START'},
 'tr': {'SYSTEM': 'SİSTEM',
        'CPU': 'CPU',
        'MEMORY': 'BELLEK',
        'NETWORK': 'AĞ',
        'SCAN': 'TARAMA',
        'SECURITY': 'GÜVENLİK',
        'BOOT': 'BAŞLATMA'}}

def _cyber_terminal_language(language):
    lang = str(language).strip().lower()[:2]
    if lang == 'el':
        lang = 'gr'
    return lang if lang in _CYBER_TERMINAL_CATEGORIES else 'en'


def _cyber_terminal_category(language, category):
    lang = _cyber_terminal_language(language)
    return _CYBER_TERMINAL_CATEGORIES[lang].get(category, category)


from module_view_dialog import ModuleViewDialog


class CyberTerminalDialog(ModuleViewDialog):

    def __init__(self, parent=None, language="de", colors=None):
        super().__init__(parent)

        self.language = _cyber_terminal_language(language)
        self.colors = colors if isinstance(colors, dict) else {}
        self.running = True
        self.message_index = 0

        self.messages = [
            ("SYSTEM", "Systemüberwachung initialisiert", "System monitoring initialized"),
            ("CPU", "Prozessorstatus wird geprüft", "Checking processor status"),
            ("MEMORY", "Arbeitsspeicher wird analysiert", "Analyzing memory"),
            ("NETWORK", "Netzwerkstatus wird aktualisiert", "Updating network status"),
            ("SCAN", "Simulierter Cyber-Scan gestartet", "Simulated cyber scan started"),
            ("SCAN", "Simulierter Scan: lokale Statusprüfung", "Simulated scan: local status check"),
            ("SECURITY", "Keine externe Verbindung aufgebaut", "No external connection established"),
            ("SYSTEM", "System läuft ordnungsgemäß", "System operating normally"),
            ("SCAN", "Simulierter Scan abgeschlossen", "Simulated scan completed"),
        ]

        self.setWindowTitle(self.tr("Cyber-Terminal", "Cyber Terminal"))
        self.resize(850, 570)
        self.setMinimumSize(650, 420)

        self.build_ui()
        self.apply_theme()

        self.timer = QTimer(self)
        self.timer.setInterval(1100)
        self.timer.timeout.connect(self.add_event)
        self.timer.start()

        self.add_line("BOOT", "Cyber Terminal gestartet", "Cyber Terminal started")

    def tr(self, de, en):
        translations = {
            "Cyber-Terminal": {
                "it": "Terminal Cyber", "gr": "Cyber Terminal",
                "pl": "Terminal Cyber", "tr": "Siber Terminal",
            },
            "CYBER-TERMINAL": {
                "it": "TERMINALE CYBER", "gr": "CYBER TERMINAL",
                "pl": "TERMINAL CYBER", "tr": "SİBER TERMİNAL",
            },
            "LEEREN": {"it": "SVUOTA", "gr": "ΚΑΘΑΡΙΣΜΟΣ", "pl": "WYCZYŚĆ", "tr": "TEMİZLE"},
            "SCHLIESSEN": {"it": "CHIUDI", "gr": "ΚΛΕΙΣΙΜΟ", "pl": "ZAMKNIJ", "tr": "KAPAT"},
            "AKTIV": {"it": "ATTIVO", "gr": "ΕΝΕΡΓΟ", "pl": "AKTYWNY", "tr": "ETKİN"},
            "PAUSIERT": {"it": "IN PAUSA", "gr": "ΣΕ ΠΑΥΣΗ", "pl": "WSTRZYMANO", "tr": "DURAKLATILDI"},
            "FORTSETZEN": {"it": "RIPRENDI", "gr": "ΣΥΝΕΧΕΙΑ", "pl": "WZNÓW", "tr": "SÜRDÜR"},
            "Systemüberwachung initialisiert": {
                "it": "Monitoraggio del sistema inizializzato",
                "gr": "Η παρακολούθηση συστήματος αρχικοποιήθηκε",
                "pl": "Monitorowanie systemu zainicjowane",
                "tr": "Sistem izleme başlatıldı",
            },
            "Prozessorstatus wird geprüft": {
                "it": "Controllo dello stato del processore",
                "gr": "Έλεγχος κατάστασης επεξεργαστή",
                "pl": "Sprawdzanie stanu procesora",
                "tr": "İşlemci durumu kontrol ediliyor",
            },
            "Arbeitsspeicher wird analysiert": {
                "it": "Analisi della memoria",
                "gr": "Ανάλυση μνήμης",
                "pl": "Analizowanie pamięci",
                "tr": "Bellek analiz ediliyor",
            },
            "Netzwerkstatus wird aktualisiert": {
                "it": "Aggiornamento dello stato della rete",
                "gr": "Ενημέρωση κατάστασης δικτύου",
                "pl": "Aktualizowanie stanu sieci",
                "tr": "Ağ durumu güncelleniyor",
            },
            "Simulierter Cyber-Scan gestartet": {
                "it": "Scansione cyber simulata avviata",
                "gr": "Ξεκίνησε προσομοιωμένη κυβερνοσάρωση",
                "pl": "Uruchomiono symulowane skanowanie cybernetyczne",
                "tr": "Simüle edilmiş siber tarama başlatıldı",
            },
            "Simulierter Scan: lokale Statusprüfung": {
                "it": "Scansione simulata: controllo dello stato locale",
                "gr": "Προσομοιωμένη σάρωση: τοπικός έλεγχος κατάστασης",
                "pl": "Skanowanie symulowane: lokalne sprawdzenie stanu",
                "tr": "Simüle edilmiş tarama: yerel durum kontrolü",
            },
            "Keine externe Verbindung aufgebaut": {
                "it": "Nessuna connessione esterna stabilita",
                "gr": "Δεν δημιουργήθηκε εξωτερική σύνδεση",
                "pl": "Nie nawiązano połączenia zewnętrznego",
                "tr": "Harici bağlantı kurulmadı",
            },
            "System läuft ordnungsgemäß": {
                "it": "Il sistema funziona correttamente",
                "gr": "Το σύστημα λειτουργεί κανονικά",
                "pl": "System działa prawidłowo",
                "tr": "Sistem düzgün çalışıyor",
            },
            "Simulierter Scan abgeschlossen": {
                "it": "Scansione simulata completata",
                "gr": "Η προσομοιωμένη σάρωση ολοκληρώθηκε",
                "pl": "Zakończono skanowanie symulowane",
                "tr": "Simüle edilmiş tarama tamamlandı",
            },
            "Cyber Terminal gestartet": {
                "it": "Terminal Cyber avviato", "gr": "Το Cyber Terminal ξεκίνησε",
                "pl": "Uruchomiono Terminal Cyber", "tr": "Siber Terminal başlatıldı",
            },
            "Terminal fortgesetzt": {
                "it": "Terminale ripreso", "gr": "Το τερματικό συνεχίστηκε",
                "pl": "Wznowiono terminal", "tr": "Terminal sürdürüldü",
            },
            "Terminal pausiert": {
                "it": "Terminale in pausa", "gr": "Το τερματικό τέθηκε σε παύση",
                "pl": "Wstrzymano terminal", "tr": "Terminal duraklatıldı",
            },
        
            'PAUSE': {'it': 'PAUSA', 'gr': 'ΠΑΥΣΗ', 'pl': 'PAUZA', 'tr': 'DURAKLAT'},
        }
        if self.language == "de":
            return de
        if self.language == "en":
            return en
        return translations.get(de, {}).get(self.language, en)

    def build_ui(self):
        root = self.make_content()
        root.setContentsMargins(18, 16, 18, 16)
        root.setSpacing(10)

        title = QLabel(self.tr("CYBER-TERMINAL", "CYBER TERMINAL"))
        title.setStyleSheet("font-size: 23px; font-weight: bold;")
        root.addWidget(title)

        self.status = QLabel()
        root.addWidget(self.status)

        self.output = QTextEdit()
        self.output.setReadOnly(True)
        self.output.setLineWrapMode(QTextEdit.LineWrapMode.NoWrap)
        self.output.setFontFamily("Consolas")
        self.output.setStyleSheet("font-size: 12px;")
        root.addWidget(self.output, 1)

        buttons = QHBoxLayout()

        self.pause_button = icon_button('pause', self.tr("PAUSE", "PAUSE"))
        self.pause_button.clicked.connect(self.toggle_running)

        clear_button = icon_button('trash', self.tr("LEEREN", "CLEAR"))
        clear_button.clicked.connect(self.output.clear)

        close_button = icon_button('close', self.tr("SCHLIESSEN", "CLOSE"))
        close_button.clicked.connect(self.close)

        buttons.addWidget(self.pause_button)
        buttons.addWidget(clear_button)
        buttons.addStretch(1)
        buttons.addWidget(close_button)
        root.addLayout(buttons)

        self.update_status()

    def apply_theme(self):
        bg = self.colors.get("bg", "#101810")
        fg = self.colors.get("fg", "#39FF14")
        hover = self.colors.get("hover", "#00FF41")
        window_bg = self.colors.get("window_bg", "#1A241A")

        self.terminal_bg = bg
        self.terminal_fg = fg
        self.terminal_hover = hover

        self.setStyleSheet(f"""
            QDialog {{ background-color: {window_bg}; color: {fg}; }}
            QLabel {{ color: {fg}; }}
            QTextEdit {{
                background-color: {bg};
                color: {fg};
                border: 1px solid {hover};
                border-radius: 7px;
                padding: 8px;
            }}
            QPushButton {{
                background-color: {bg};
                color: {fg};
                border: 1px solid {hover};
                border-radius: 6px;
                padding: 7px 13px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {hover};
                color: {bg};
            }}
        """)

    def update_status(self):
        cpu = psutil.cpu_percent()
        ram = psutil.virtual_memory().percent
        state = self.tr("AKTIV", "ACTIVE") if self.running else self.tr("PAUSIERT", "PAUSED")

        self.status.setText(
            f"● {state}   |   CPU: {cpu:.1f}%   |   RAM: {ram:.1f}%"
        )

    def add_line(self, category, german, english):
        message = self.tr(german, english)
        timestamp = datetime.now().strftime("%H:%M:%S")

        cursor = self.output.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)

        category_format = QTextCharFormat()
        category_format.setForeground(QColor(self.terminal_hover))
        category_format.setFontWeight(700)

        message_format = QTextCharFormat()
        message_format.setForeground(QColor(self.terminal_fg))

        cursor.insertText(f"[{timestamp}] ", message_format)
        cursor.insertText(f"[{_cyber_terminal_category(self.language, category):<8}] ", category_format)
        cursor.insertText(message + "\n", message_format)

        self.output.setTextCursor(cursor)
        self.output.ensureCursorVisible()

        if self.output.document().blockCount() > 400:
            cursor.movePosition(QTextCursor.MoveOperation.Start)
            cursor.select(QTextCursor.SelectionType.BlockUnderCursor)
            cursor.removeSelectedText()
            cursor.deleteChar()

    def add_event(self):
        category, german, english = self.messages[
            self.message_index % len(self.messages)
        ]
        self.message_index += 1

        self.add_line(category, german, english)
        self.update_status()

    def toggle_running(self):
        self.running = not self.running

        if self.running:
            self.timer.start()
            self.pause_button.setText(self.tr("PAUSE", "PAUSE"))
            set_button_icon(self.pause_button, "pause")
            self.add_line("SYSTEM", "Terminal fortgesetzt", "Terminal resumed")
        else:
            self.timer.stop()
            self.pause_button.setText(self.tr("FORTSETZEN", "RESUME"))
            set_button_icon(self.pause_button, "play")
            self.add_line("SYSTEM", "Terminal pausiert", "Terminal paused")

        self.update_status()

    def closeEvent(self, event):
        self.timer.stop()
        super().closeEvent(event)
