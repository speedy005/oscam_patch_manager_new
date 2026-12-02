"""Extracted GUI methods for the OSCam Patch Manager.

This module contains a focused mixin. Runtime dependencies and shared helpers
are imported from gui_support to keep behavior consistent across modules.
"""
from gui_support import *  # noqa: F401,F403 - legacy GUI methods use shared names via globals()


_SETTINGS_REST_TEXTS = {'de': {'commit_count': 'Anzahl Commits:',
        'color': 'Farbe:',
        'save_log': ' Log speichern',
        'copy_log': 'LOG KOPIEREN',
        'copy_log_tip': 'Gesamte sichtbare Konsolenausgabe in die Zwischenablage kopieren',
        'clear_console': 'KONSOLE LEEREN',
        'clear_console_tip': 'Nur die sichtbare Konsolenausgabe leeren; Logdateien bleiben unverändert',
        'analyze_log': 'BUILD-LOG ANALYSIEREN',
        'analyze_log_tip': 'Das neueste Build-Protokoll auf typische Fehler und Warnungen prüfen',
        'diagnostics': 'SYSTEM-DIAGNOSE',
        'diagnostics_tip': 'System, Tool-Verzeichnisse und vorhandene Build-Logs prüfen; startet keinen '
                           'Build',
        'settings': 'Einstellungen',
        'oscam_current': 'OSCam ist aktuell.',
        'github_configuration': 'GitHub Konfiguration',
        'patch_author': 'Patch Autor',
        'load_patches': 'Patches aus Git laden',
        'build_question': '🛠️ Was bauen wir heute?',
        'switching_language': 'Sprache wird angepasst...',
        'checking_permissions': 'Schreibrechte werden geprüft...',
        'loading_texts': 'Texte werden geladen...',
        'updating_ui': 'UI wird aktualisiert...',
        'install_tool': '{display_name} installieren',
        'animation_check': 'Animation & Systemcheck...',
        'tool_status': 'Tool Status',
        'copy_command': 'Befehl kopieren',
        'command_copied': 'Befehl kopiert',
        'fix_permissions': 'Rechte reparieren',
        'create_backup': '💾 Backup erstellen',
        'github_configuration_hyphen': 'GitHub-Konfiguration',
        's3_ncam_path': 'S3-NCam-Bonecrew-Pfad',
        's4_path': 'S4-Pfad',
        'select_s3_ncam_path': 'S3-NCam-Bonecrew-Pfad wählen',
        'select_s4_path': 'S4-Pfad wählen',
        'copy_s3_ncam_patch_tip': 'Kopiert oscam-emu.patch in den konfigurierten '
                                  'S3-NCam-Bonecrew-Patch-Ordner.',
        'copy_s4_patch_tip': 'Kopiert oscam-emu.patch in den konfigurierten S4-Patch-Ordner.',
        'save_log_tip': 'Speichert den aktuellen Log-/Protokollinhalt in einer Datei.',
        'build_log_history': 'BUILD-LOG-VERLAUF',
        'build_log_history_tip': 'Alle Build-Logs nach Status, Zeit und Fehlerhinweisen vergleichen'},
 'en': {'commit_count': 'Commit Count:',
        'color': 'Color:',
        'save_log': ' Save Log',
        'copy_log': 'COPY LOG',
        'copy_log_tip': 'Copy all visible console output to the clipboard',
        'clear_console': 'CLEAR CONSOLE',
        'clear_console_tip': 'Clear only the visible console output; log files remain unchanged',
        'analyze_log': 'ANALYZE BUILD LOG',
        'analyze_log_tip': 'Check the newest build log for common errors and warnings',
        'diagnostics': 'SYSTEM DIAGNOSTICS',
        'diagnostics_tip': 'Check system, tool directories and existing build logs; does not start a build',
        'settings': 'Settings',
        'oscam_current': 'OSCam is up to date.',
        'github_configuration': 'GitHub Configuration',
        'patch_author': 'Patch Author',
        'load_patches': 'Load Patches from Git',
        'build_question': '🛠️ What are we building today?',
        'switching_language': 'Switching language...',
        'checking_permissions': 'Checking write permissions...',
        'loading_texts': 'Loading texts...',
        'updating_ui': 'Updating UI...',
        'install_tool': 'Install {display_name}',
        'animation_check': 'Animation & system check...',
        'tool_status': 'Tool Status',
        'copy_command': 'Copy Command',
        'command_copied': 'Command copied',
        'fix_permissions': 'Fix Permissions',
        'create_backup': '💾 Create Backup',
        'github_configuration_hyphen': 'GitHub Configuration',
        's3_ncam_path': 'S3-NCam-Bonecrew path',
        's4_path': 'S4 path',
        'select_s3_ncam_path': 'Select the S3-NCam-Bonecrew path',
        'select_s4_path': 'Select the S4 path',
        'copy_s3_ncam_patch_tip': 'Copies oscam-emu.patch to the configured S3-NCam-Bonecrew patch folder.',
        'copy_s4_patch_tip': 'Copies oscam-emu.patch to the configured S4 patch folder.',
        'save_log_tip': 'Saves the current log output to a file.',
        'build_log_history': 'BUILD LOG HISTORY',
        'build_log_history_tip': 'Compare all build logs by status, time and error indicators'},
 'it': {'commit_count': 'Numero di commit:',
        'color': 'Colore:',
        'save_log': ' Salva log',
        'copy_log': 'COPIA LOG',
        'copy_log_tip': "Copia negli appunti tutto l'output visibile della console",
        'clear_console': 'SVUOTA CONSOLE',
        'clear_console_tip': "Cancella solo l'output visibile della console; i file di log restano invariati",
        'analyze_log': 'ANALIZZA LOG DI COMPILAZIONE',
        'analyze_log_tip': 'Controlla il log di compilazione più recente per individuare errori e avvisi '
                           'comuni',
        'diagnostics': 'DIAGNOSTICA DI SISTEMA',
        'diagnostics_tip': 'Controlla il sistema, le directory degli strumenti e i log di compilazione '
                           'esistenti; non avvia una compilazione',
        'settings': 'Impostazioni',
        'oscam_current': 'OSCam è aggiornato.',
        'github_configuration': 'Configurazione GitHub',
        'patch_author': 'Autore della patch',
        'load_patches': 'Carica patch da Git',
        'build_question': '🛠️ Cosa compiliamo oggi?',
        'switching_language': 'Cambio della lingua...',
        'checking_permissions': 'Verifica dei permessi di scrittura...',
        'loading_texts': 'Caricamento dei testi...',
        'updating_ui': "Aggiornamento dell'interfaccia...",
        'install_tool': 'Installa {display_name}',
        'animation_check': 'Animazione e controllo del sistema...',
        'tool_status': 'Stato dello strumento',
        'copy_command': 'Copia comando',
        'command_copied': 'Comando copiato',
        'fix_permissions': 'Correggi i permessi',
        'create_backup': '💾 Crea backup',
        'github_configuration_hyphen': 'Configurazione GitHub',
        's3_ncam_path': 'Percorso S3-NCam-Bonecrew',
        's4_path': 'Percorso S4',
        'select_s3_ncam_path': 'Seleziona il percorso S3-NCam-Bonecrew',
        'select_s4_path': 'Seleziona il percorso S4',
        'copy_s3_ncam_patch_tip': 'Copia oscam-emu.patch nella cartella delle patch S3-NCam-Bonecrew '
                                  'configurata.',
        'copy_s4_patch_tip': 'Copia oscam-emu.patch nella cartella delle patch S4 configurata.',
        'save_log_tip': 'Salva il contenuto attuale del log in un file.',
        'build_log_history': 'CRONOLOGIA LOG DI COMPILAZIONE',
        'build_log_history_tip': 'Confronta tutti i log di compilazione per stato, ora e indicatori di '
                                 'errore'},
 'gr': {'commit_count': 'Αριθμός commits:',
        'color': 'Χρώμα:',
        'save_log': ' Αποθήκευση καταγραφής',
        'copy_log': 'ΑΝΤΙΓΡΑΦΗ ΚΑΤΑΓΡΑΦΗΣ',
        'copy_log_tip': 'Αντιγραφή ολόκληρης της ορατής εξόδου της κονσόλας στο πρόχειρο',
        'clear_console': 'ΕΚΚΑΘΑΡΙΣΗ ΚΟΝΣΟΛΑΣ',
        'clear_console_tip': 'Εκκαθάριση μόνο της ορατής εξόδου της κονσόλας· τα αρχεία καταγραφής '
                             'παραμένουν αμετάβλητα',
        'analyze_log': 'ΑΝΑΛΥΣΗ ΚΑΤΑΓΡΑΦΗΣ ΜΕΤΑΓΛΩΤΤΙΣΗΣ',
        'analyze_log_tip': 'Έλεγχος της πιο πρόσφατης καταγραφής μεταγλώττισης για συνηθισμένα σφάλματα και '
                           'προειδοποιήσεις',
        'diagnostics': 'ΔΙΑΓΝΩΣΤΙΚΑ ΣΥΣΤΗΜΑΤΟΣ',
        'diagnostics_tip': 'Έλεγχος συστήματος, καταλόγων εργαλείων και υπαρχουσών καταγραφών μεταγλώττισης· '
                           'δεν ξεκινά μεταγλώττιση',
        'settings': 'Ρυθμίσεις',
        'oscam_current': 'Το OSCam είναι ενημερωμένο.',
        'github_configuration': 'Ρύθμιση GitHub',
        'patch_author': 'Δημιουργός patch',
        'load_patches': 'Φόρτωση patches από το Git',
        'build_question': '🛠️ Τι θα μεταγλωττίσουμε σήμερα;',
        'switching_language': 'Αλλαγή γλώσσας...',
        'checking_permissions': 'Έλεγχος δικαιωμάτων εγγραφής...',
        'loading_texts': 'Φόρτωση κειμένων...',
        'updating_ui': 'Ενημέρωση διεπαφής...',
        'install_tool': 'Εγκατάσταση {display_name}',
        'animation_check': 'Κινούμενα γραφικά και έλεγχος συστήματος...',
        'tool_status': 'Κατάσταση εργαλείου',
        'copy_command': 'Αντιγραφή εντολής',
        'command_copied': 'Η εντολή αντιγράφηκε',
        'fix_permissions': 'Διόρθωση δικαιωμάτων',
        'create_backup': '💾 Δημιουργία αντιγράφου ασφαλείας',
        'github_configuration_hyphen': 'Ρύθμιση GitHub',
        's3_ncam_path': 'Διαδρομή S3-NCam-Bonecrew',
        's4_path': 'Διαδρομή S4',
        'select_s3_ncam_path': 'Επιλογή διαδρομής S3-NCam-Bonecrew',
        'select_s4_path': 'Επιλογή διαδρομής S4',
        'copy_s3_ncam_patch_tip': 'Αντιγράφει το oscam-emu.patch στον ρυθμισμένο φάκελο patches του '
                                  'S3-NCam-Bonecrew.',
        'copy_s4_patch_tip': 'Αντιγράφει το oscam-emu.patch στον ρυθμισμένο φάκελο patches του S4.',
        'save_log_tip': 'Αποθηκεύει το τρέχον περιεχόμενο της καταγραφής σε αρχείο.',
        'build_log_history': 'ΙΣΤΟΡΙΚΟ ΚΑΤΑΓΡΑΦΩΝ ΜΕΤΑΓΛΩΤΤΙΣΗΣ',
        'build_log_history_tip': 'Σύγκριση όλων των καταγραφών μεταγλώττισης βάσει κατάστασης, χρόνου και '
                                 'ενδείξεων σφάλματος'},
 'pl': {'commit_count': 'Liczba commitów:',
        'color': 'Kolor:',
        'save_log': ' Zapisz log',
        'copy_log': 'KOPIUJ LOG',
        'copy_log_tip': 'Kopiuj całą widoczną zawartość konsoli do schowka',
        'clear_console': 'WYCZYŚĆ KONSOLĘ',
        'clear_console_tip': 'Wyczyść tylko widoczną zawartość konsoli; pliki logów pozostają bez zmian',
        'analyze_log': 'ANALIZUJ LOG KOMPILACJI',
        'analyze_log_tip': 'Sprawdź najnowszy log kompilacji pod kątem typowych błędów i ostrzeżeń',
        'diagnostics': 'DIAGNOSTYKA SYSTEMU',
        'diagnostics_tip': 'Sprawdź system, katalogi narzędzi i istniejące logi kompilacji; nie uruchamia '
                           'kompilacji',
        'settings': 'Ustawienia',
        'oscam_current': 'OSCam jest aktualny.',
        'github_configuration': 'Konfiguracja GitHub',
        'patch_author': 'Autor patcha',
        'load_patches': 'Wczytaj patche z Git',
        'build_question': '🛠️ Co dziś kompilujemy?',
        'switching_language': 'Zmiana języka...',
        'checking_permissions': 'Sprawdzanie uprawnień do zapisu...',
        'loading_texts': 'Wczytywanie tekstów...',
        'updating_ui': 'Aktualizowanie interfejsu...',
        'install_tool': 'Zainstaluj {display_name}',
        'animation_check': 'Animacja i sprawdzanie systemu...',
        'tool_status': 'Stan narzędzia',
        'copy_command': 'Kopiuj polecenie',
        'command_copied': 'Polecenie skopiowane',
        'fix_permissions': 'Napraw uprawnienia',
        'create_backup': '💾 Utwórz kopię zapasową',
        'github_configuration_hyphen': 'Konfiguracja GitHub',
        's3_ncam_path': 'Ścieżka S3-NCam-Bonecrew',
        's4_path': 'Ścieżka S4',
        'select_s3_ncam_path': 'Wybierz ścieżkę S3-NCam-Bonecrew',
        'select_s4_path': 'Wybierz ścieżkę S4',
        'copy_s3_ncam_patch_tip': 'Kopiuje oscam-emu.patch do skonfigurowanego folderu patchy '
                                  'S3-NCam-Bonecrew.',
        'copy_s4_patch_tip': 'Kopiuje oscam-emu.patch do skonfigurowanego folderu patchy S4.',
        'save_log_tip': 'Zapisuje bieżącą zawartość logu do pliku.',
        'build_log_history': 'HISTORIA LOGÓW KOMPILACJI',
        'build_log_history_tip': 'Porównaj wszystkie logi kompilacji według stanu, czasu i oznak błędów'},
 'tr': {'commit_count': 'Commit sayısı:',
        'color': 'Renk:',
        'save_log': ' Günlüğü kaydet',
        'copy_log': 'GÜNLÜĞÜ KOPYALA',
        'copy_log_tip': 'Görünen tüm konsol çıktısını panoya kopyala',
        'clear_console': 'KONSOLU TEMİZLE',
        'clear_console_tip': 'Yalnızca görünen konsol çıktısını temizle; günlük dosyaları değişmez',
        'analyze_log': 'DERLEME GÜNLÜĞÜNÜ ANALİZ ET',
        'analyze_log_tip': 'En son derleme günlüğünde yaygın hataları ve uyarıları kontrol et',
        'diagnostics': 'SİSTEM TANILAMA',
        'diagnostics_tip': 'Sistemi, araç dizinlerini ve mevcut derleme günlüklerini kontrol et; derleme '
                           'başlatmaz',
        'settings': 'Ayarlar',
        'oscam_current': 'OSCam güncel.',
        'github_configuration': 'GitHub yapılandırması',
        'patch_author': 'Yama yazarı',
        'load_patches': 'Yamaları Git üzerinden yükle',
        'build_question': '🛠️ Bugün ne derliyoruz?',
        'switching_language': 'Dil değiştiriliyor...',
        'checking_permissions': 'Yazma izinleri kontrol ediliyor...',
        'loading_texts': 'Metinler yükleniyor...',
        'updating_ui': 'Arayüz güncelleniyor...',
        'install_tool': '{display_name} yükle',
        'animation_check': 'Animasyon ve sistem kontrolü...',
        'tool_status': 'Araç durumu',
        'copy_command': 'Komutu kopyala',
        'command_copied': 'Komut kopyalandı',
        'fix_permissions': 'İzinleri düzelt',
        'create_backup': '💾 Yedek oluştur',
        'github_configuration_hyphen': 'GitHub yapılandırması',
        's3_ncam_path': 'S3-NCam-Bonecrew yolu',
        's4_path': 'S4 yolu',
        'select_s3_ncam_path': 'S3-NCam-Bonecrew yolunu seç',
        'select_s4_path': 'S4 yolunu seç',
        'copy_s3_ncam_patch_tip': 'oscam-emu.patch dosyasını yapılandırılmış S3-NCam-Bonecrew yama klasörüne '
                                  'kopyalar.',
        'copy_s4_patch_tip': 'oscam-emu.patch dosyasını yapılandırılmış S4 yama klasörüne kopyalar.',
        'save_log_tip': 'Mevcut günlük içeriğini bir dosyaya kaydeder.',
        'build_log_history': 'DERLEME GÜNLÜĞÜ GEÇMİŞİ',
        'build_log_history_tip': 'Tüm derleme günlüklerini durum, zaman ve hata belirtilerine göre '
                                 'karşılaştır'}}


def _settings_rest_text(language, text_key, **kwargs):
    language = str(language or "de").strip().lower()[:2]
    language = {"el": "gr"}.get(language, language)
    texts = _SETTINGS_REST_TEXTS.get(language, _SETTINGS_REST_TEXTS["en"])
    return texts[text_key].format(**kwargs)


class PatchManagerSettingsMixin:
    """Patch Manager Settings"""

    def change_language(self, index=None):
        """Wechselt die Sprache, aktualisiert die UI und führt die Abschlussanimation aus."""
        import os
        import platform
        import re

        from PyQt6.QtCore import QTimer, QRect, Qt
        from PyQt6.QtGui import QFont, QColor, QPixmap
        from PyQt6.QtWidgets import QApplication, QGroupBox, QLabel

        # Schutz vor mehrfacher Ausführung
        if not getattr(self, "language_box", None):
            return
        if getattr(self, "_block_language_change", False):
            return
        self._block_language_change = True

        pbar = getattr(self, "progress_bar", None)
        finished = {"value": False}

        def log_error(stage, exc):
            print(f"[change_language] {stage}: {exc}")

        def release_lock():
            self._block_language_change = False

        def update_pbar(value, text):
            if pbar is not None:
                pbar.setValue(value)
                pbar.setFormat(f"{text} %p%")
            QApplication.processEvents()

        def strip_icons(text):
            return re.sub(r"^[^\w\s]+", "", str(text)).strip()

        def blink_widget(widget, times=6, interval=300):
            if widget is None:
                return
            widget.show()
            widget.raise_()
            state = {"count": 0}

            def toggle():
                widget.setVisible(not widget.isVisible())
                state["count"] += 1
                if state["count"] < times * 2:
                    QTimer.singleShot(interval, toggle)
                else:
                    widget.setVisible(True)

            toggle()

        def after_animation():
            """Aktualisiert die verbleibenden Labels und startet den Abschluss."""
            try:
                lang_dict = getattr(self, "TEXT", {}) or {}
                is_de = getattr(self, "LANG", "en") == "de"

                if hasattr(self, "commit_label"):
                    self.commit_label.setText(
                        lang_dict.get(
                            "commit_count_label",
                            _settings_rest_text(getattr(self, "LANG", "de"), "commit_count"),
                        )
                    )

                if hasattr(self, "color_label"):
                    self.color_label.setText(
                        lang_dict.get("color_label", _settings_rest_text(getattr(self, "LANG", "de"), "color"))
                    )

                if hasattr(self, "log_button"):
                    self.log_button.setText(
                        lang_dict.get(
                            "log_button_text",
                            _settings_rest_text(getattr(self, "LANG", "de"), "save_log"),
                        )
                    )

                # Live-Konsole: neue Werkzeugbuttons der gewählten Sprache anpassen.
                if hasattr(self, "copy_log_button"):
                    self.copy_log_button.setText(
                        lang_dict.get("copy_log_button", _settings_rest_text(getattr(self, "LANG", "de"), "copy_log"))
                    )
                    self.copy_log_button.setToolTip(
                        lang_dict.get(
                            "copy_log_tooltip",
                            _settings_rest_text(getattr(self, "LANG", "de"), "copy_log_tip"),
                        )
                    )
                if hasattr(self, "clear_console_button"):
                    self.clear_console_button.setText(
                        lang_dict.get("clear_console_button", _settings_rest_text(getattr(self, "LANG", "de"), "clear_console"))
                    )
                    self.clear_console_button.setToolTip(
                        lang_dict.get(
                            "clear_console_tooltip",
                            _settings_rest_text(getattr(self, "LANG", "de"), "clear_console_tip"),
                        )
                    )
                # BUILD-LOG-Analyse und Systemdiagnose ebenfalls live umschalten.
                if hasattr(self, "analyze_build_logs_button"):
                    self.analyze_build_logs_button.setText(
                        lang_dict.get("analyze_build_logs_button", _settings_rest_text(getattr(self, "LANG", "de"), "analyze_log"))
                    )
                    self.analyze_build_logs_button.setToolTip(
                        lang_dict.get("analyze_build_logs_tooltip", _settings_rest_text(getattr(self, "LANG", "de"), "analyze_log_tip"))
                    )
                if hasattr(self, "diagnostics_button"):
                    self.diagnostics_button.setText(
                        lang_dict.get("system_diagnostics_button", _settings_rest_text(getattr(self, "LANG", "de"), "diagnostics"))
                    )
                    self.diagnostics_button.setToolTip(
                        lang_dict.get("system_diagnostics_tooltip", _settings_rest_text(getattr(self, "LANG", "de"), "diagnostics_tip"))
                    )

                if hasattr(self, "header_label"):
                    self.header_label.setText(
                        strip_icons(
                            lang_dict.get(
                                "settings_header",
                                _settings_rest_text(getattr(self, "LANG", "de"), "settings"),
                            )
                        )
                    )

                # OSCam-Status kurz hervorheben
                status_label = getattr(self, "status_label", None)
                if status_label:
                    timestamp = getattr(self, "last_timestamp", "--:--:--")
                    rev = getattr(self, "current_rev", "----")
                    msg = lang_dict.get(
                        "oscam_uptodate",
                        _settings_rest_text(getattr(self, "LANG", "de"), "oscam_current"),
                    )
                    state = {"count": 0}

                    def blink_status():
                        color = "#FF0000" if state["count"] % 2 == 0 else "#00FF00"
                        status_label.setText(
                            f"✅ <span style='font-size:24px;color:#FF0000;font-weight:bold;'>"
                            f"[{timestamp}]</span> "
                            f"<span style='font-size:24px;color:#00FF00;font-weight:bold;'>"
                            f"{msg}</span> "
                            f"<span style='font-size:24px;color:{color};font-weight:bold;'>"
                            f"{rev}</span>"
                        )
                        state["count"] += 1
                        if state["count"] < 6:
                            QTimer.singleShot(300, blink_status)

                    blink_status()

                # Gruppentitel an die gewählte Sprache anpassen
                for box in self.findChildren(QGroupBox):
                    title = box.title()
                    if "Settings" in title or "Einstellungen" in title:
                        box.setTitle(_settings_rest_text(getattr(self, "LANG", "de"), "settings"))
                    if any(term in title for term in ("Configuration", "Konfiguration", "GitHub")):
                        box.setTitle(
                            _settings_rest_text(getattr(self, "LANG", "de"), "github_configuration")
                        )

                if hasattr(self, "btn_modifier"):
                    self.btn_modifier.setText(
                        f'''👤 {strip_icons(lang_dict.get('modifier_button_text', _settings_rest_text(getattr(self, "LANG", "de"), "patch_author")))}'''
                    )

                if hasattr(self, "btn_patch_online"):
                    self.btn_patch_online.setText(
                        f'''🌐 {strip_icons(lang_dict.get('patch_online_download', _settings_rest_text(getattr(self, "LANG", "de"), "load_patches")))}'''
                    )

                # Theme und Tooltips nach den Textänderungen erneut anwenden
                try:
                    if hasattr(self, "apply_global_button_style"):
                        self.apply_global_button_style()
                    if hasattr(self, "_refresh_layout_action_tooltips"):
                        self._refresh_layout_action_tooltips()
                except Exception as exc:
                    log_error("Button-Theme/Tooltips konnten nicht aktualisiert werden", exc)

                # Button-Texte nach der Layout-Neuberechnung anpassen
                try:
                    if hasattr(self, "_fit_all_button_texts"):
                        layout = self.layout()
                        if layout is not None:
                            layout.activate()
                        QTimer.singleShot(0, self._fit_all_button_texts)
                        QTimer.singleShot(250, self._fit_all_button_texts)
                except Exception as exc:
                    log_error("Button-Text-Anpassung fehlgeschlagen", exc)

                # Finales Label vorbereiten und zunächst verstecken
                if hasattr(self, "final_label") and self.final_label:
                    self.final_label.setText(
                        lang_dict.get(
                            "final_label",
                            _settings_rest_text(getattr(self, "LANG", "de"), "build_question"),
                        )
                    )
                    self.final_label.hide()

                # Systemcheck nach dem Sprachwechsel starten
                if hasattr(self, "run_full_system_check"):
                    QTimer.singleShot(
                        200,
                        lambda: self.run_full_system_check(clear_log=True),
                    )

                def final_blink():
                    try:
                        final_geom = pbar.geometry() if pbar is not None else QRect(20, 20, 400, 40)
                        final_label = getattr(self, "final_label", None)

                        if final_label is None:
                            final_label = QLabel(
                                lang_dict.get(
                                    "final_label",
                                    _settings_rest_text(getattr(self, "LANG", "de"), "build_question"),
                                ),
                                self,
                            )
                            self.final_label = final_label

                        final_label.setAlignment(
                            Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignVCenter
                        )
                        final_label.setGeometry(final_geom)
                        final_label.setStyleSheet(
                            "QLabel { border: 2px solid cyan; background-color: black; "
                            "color: cyan; font-weight: bold; font-size: 24px; "
                            "font-family: Arial, Segoe UI, sans-serif; border-radius: 6px; }"
                        )
                        final_label.show()
                        final_label.raise_()

                        blink_colors = ["transparent", "cyan", "transparent", "cyan", "transparent", "cyan"]
                        for delay, color in zip((0, 300, 600, 900, 1200, 1500), blink_colors):
                            QTimer.singleShot(
                                delay,
                                lambda c=color: final_label.setStyleSheet(
                                    "QLabel { border: 2px solid cyan; background-color: black; "
                                    f"color: {c}; font-weight: bold; font-size: 24px; "
                                    "font-family: Arial, Segoe UI, sans-serif; border-radius: 6px; }"
                                ),
                            )

                        if pbar is not None:
                            pbar.setValue(100)
                            pbar.setFormat("✅ OK")
                            QTimer.singleShot(5000, lambda: pbar.setFormat("%p%"))

                        try:
                            if hasattr(self, "hide_language_overlay"):
                                self.hide_language_overlay()
                        except Exception as exc:
                            log_error("Overlay konnte nicht ausgeblendet werden", exc)
                    except Exception as exc:
                        log_error("Abschlussanimation fehlgeschlagen", exc)
                    finally:
                        finished["value"] = True
                        release_lock()

                QTimer.singleShot(500, final_blink)

            except Exception as exc:
                log_error("Fehler beim Abschluss des Sprachwechsels", exc)
                try:
                    if hasattr(self, "hide_language_overlay"):
                        self.hide_language_overlay()
                except Exception as hide_exc:
                    log_error("Overlay konnte nicht ausgeblendet werden", hide_exc)
                finally:
                    finished["value"] = True
                    release_lock()

        try:
            selected = self.language_box.currentText().upper()
            selected_code = selected.strip().lower()[:2]
            self.LANG = (
                selected_code
                if selected_code in ("de", "en", "it", "pl", "tr", "gr")
                else "en"
            )
            # Persist language immediately so it survives a normal restart.
            # Keep both config aliases in sync for older code paths.
            try:
                config_obj = getattr(self, "cfg", None)
                if not isinstance(config_obj, dict):
                    config_obj = getattr(self, "current_config", None)
                if not isinstance(config_obj, dict):
                    config_obj = {}
                config_obj["language"] = self.LANG
                if hasattr(self, "cfg"):
                    self.cfg = config_obj
                if hasattr(self, "current_config"):
                    self.current_config = config_obj
                save_config_func = globals().get("save_config")
                if callable(save_config_func) and not getattr(self, "is_loading", False):
                    save_config_func(config_obj, gui_instance=self, silent=True)
            except Exception as save_exc:
                print(f"[change_language] Sprache konnte nicht gespeichert werden: {save_exc}")
            is_de = self.LANG == "de"

            overlay_text = _settings_rest_text(getattr(self, "LANG", "de"), "switching_language")
            update_pbar(10, f"⏳ {overlay_text}")

            if hasattr(self, "loading_overlay") and hasattr(self, "loading_label"):
                self.loading_overlay.setGeometry(self.rect())
                self.loading_label.setText(overlay_text)
                self.loading_overlay.show()
                self.loading_overlay.raise_()
                QApplication.processEvents()

            safe_play_func = globals().get("safe_play")
            if callable(safe_play_func):
                try:
                    safe_play_func("service-logout.oga")
                except Exception as exc:
                    log_error("Sprachwechsel-Sound fehlgeschlagen", exc)

            # Schreibrechte prüfen/reparieren, falls die Methode vorhanden ist
            perm_text = _settings_rest_text(getattr(self, "LANG", "de"), "checking_permissions")
            update_pbar(25, f"🔐 {perm_text}")
            fix_permissions = getattr(self, "fix_all_tool_permissions", None)
            if callable(fix_permissions):
                try:
                    fix_permissions()
                except Exception as exc:
                    log_error("Rechteprüfung fehlgeschlagen", exc)

            load_text = _settings_rest_text(getattr(self, "LANG", "de"), "loading_texts")
            update_pbar(30, f"⏳ {load_text}")

            all_texts = globals().get("TEXTS", {})
            if not all_texts:
                try:
                    all_texts = ensure_dependencies()
                except Exception as exc:
                    log_error("Sprachdateien konnten nicht geladen werden", exc)
                    all_texts = {}

            self.TEXT = all_texts.get(self.LANG, {})
            # Refresh selection tooltips in the active language.
            for _selection_attr, _selection_key in (
                ('language_box', 'language_box_tooltip'),
                ('color_box', 'color_theme_tooltip'),
                ('commit_spin', 'commit_spin_tooltip'),
            ):
                _selection_widget = getattr(self, _selection_attr, None)
                if _selection_widget is not None:
                    try:
                        _selection_widget.setToolTip(self.TEXT[_selection_key])
                    except (RuntimeError, AttributeError):
                        pass
            lang_dict = self.TEXT

            
            ui_text = _settings_rest_text(getattr(self, "LANG", "de"), "updating_ui")
            update_pbar(50, f"⏳ {ui_text}")

            update_language = getattr(self, "update_language", None)
            if callable(update_language):
                update_language()

            # Alle UI-Texte aktualisieren, einschließlich "Rechte fixen"
            update_ui_texts = getattr(self, "update_ui_texts", None)
            if callable(update_ui_texts):
                try:
                    update_ui_texts()
                except Exception as exc:
                    log_error("UI-Texte konnten nicht aktualisiert werden", exc)


            # Status der Installationsbuttons prüfen und Beschriftung aktualisieren
            button_config = (
                ("btn_s3", "S3", "S3_PATH", "/opt/s3", "s3"),
                ("btn_s4", "S4", "S4_PATH", "/opt/simplebuild4", "s4"),
                ("btn_ncam", "NCam", "NCAM_PATH", "/opt/ncam", "ncam"),
            )

            for btn_attr, display_name, path_attr, default_path, executable in button_config:
                btn = getattr(self, btn_attr, None)
                if btn is None:
                    continue

                exe = executable + (".exe" if platform.system() == "Windows" else "")
                path = getattr(self, path_attr, default_path)
                exists = os.path.exists(os.path.join(path, exe))

                label = (
                    f"{display_name} OK"
                    if exists
                    else (
                        _settings_rest_text(getattr(self, "LANG", "de"), "install_tool", display_name=display_name)
                    )
                )

                # Grün = vorhanden, Orange = fehlt
                color = "#2ecc71" if exists else "#f39c12"
                btn.setText(f"🚀 {label}")
                btn._original_text = f"🚀 {label}"
                btn.setStyleSheet(
                    f"""
                    QPushButton {{
                        text-align: left;
                        padding-left: 8px;
                        font-weight: bold;
                        color: {color};
                        background-color: #3d3d3d;
                        border: 1px solid {color};
                        border-radius: 8px;
                    }}
                    QPushButton:hover {{
                        background-color: {color};
                        color: black;
                    }}
                    """
                )

            try:
                if hasattr(self, "apply_global_button_style"):
                    self.apply_global_button_style()
            except Exception as exc:
                log_error("Installationsbutton-Theme fehlgeschlagen", exc)

            try:
                if hasattr(self, "_fit_all_button_texts"):
                    layout = self.layout()
                    if layout is not None:
                        layout.activate()
                    QTimer.singleShot(0, self._fit_all_button_texts)
                    QTimer.singleShot(250, self._fit_all_button_texts)
            except Exception as exc:
                log_error("Button-Text-Anpassung fehlgeschlagen", exc)

            anim_text = _settings_rest_text(getattr(self, "LANG", "de"), "animation_check")
            update_pbar(80, f"⏳ {anim_text}")

            show_animation = getattr(self, "show_language_animation", None)
            if callable(show_animation):
                show_animation(self.LANG, callback=after_animation)
            else:
                after_animation()

            QApplication.processEvents()

        except Exception as exc:
            log_error("Sprachwechsel fehlgeschlagen", exc)
            try:
                if hasattr(self, "hide_language_overlay"):
                    self.hide_language_overlay()
            except Exception as hide_exc:
                log_error("Overlay konnte nicht ausgeblendet werden", hide_exc)
            finally:
                if not finished["value"]:
                    release_lock()

    def get_language_flag(self):
        """Gibt die passende Flagge zur Systemsprache zurück."""
        try:
            import locale

            # Holen der Sprache (z.B. 'de_DE' oder 'en_US')
            loc = locale.getlocale()[0] or locale.getdefaultlocale()[0] or "en"
            lang = loc[:2].lower()
        except:
            lang = "en"

        # Mapping von Sprachcode zu Flaggen-Emoji
        flags = {
            "de": "🇩🇪",
            "en": "🇺🇸",
            "fr": "🇫🇷",
            "it": "🇮🇹",
            "es": "🇪🇸",
            "ru": "🇷🇺",
            "tr": "🇹🇷",
        }
        return flags.get(lang, "🌐")  # Weltkugel als Fallback

    def toggle_leds(self, enable: bool):
        """
        User-LEDs an/aus, Timer starten/stoppen, Config speichern.
        System-LEDs bleiben statisch.
        """
        # 1. Status synchronisieren
        self.current_config["led_enabled"] = enable
        self.led_enabled = enable  # Hilfsvariable für schnellen Zugriff

        # 2. Timer-Logik
        if hasattr(self, "blink_timer") and self.blink_timer:
            if enable:
                speed = (
                    self.slider_speed.value() if hasattr(self, "slider_speed") else 500
                )

                # Blinken nur in der Range 10ms bis 949ms
                if 10 <= speed < 950:
                    if not self.blink_timer.isActive():
                        self.blink_timer.start(speed)
                else:
                    # Falls Speed auf "Statisch" (>=950) steht
                    self.blink_timer.stop()
                    self.force_user_leds_static()
            else:
                # GLOBAL AUS
                self.blink_timer.stop()
                # WICHTIG: Sofort den statischen (dunklen) Zustand erzwingen
                if hasattr(self, "force_user_leds_static"):
                    self.force_user_leds_static()

        # 3. Permanent speichern (Config-Update)
        if "save_config" in globals():
            save_config({"led_enabled": enable}, gui_instance=self, silent=True)


    def show_tool_help(self, tool_id):
        """Zeigt Status-Infos (Grün) oder Hilfe (Rot) für System-Tools an."""
        from PyQt6.QtWidgets import QMessageBox, QApplication
        import platform
        import shutil

        lang = getattr(self, "LANG", "de").lower()

        # 1. LIVE-CHECK: Ist das Tool installiert?
        path = shutil.which(tool_id)
        # Spezialfälle für PY und QT6, die nicht als binärer Pfad gesucht werden
        is_installed = path is not None or tool_id in ["py", "qt6"]

        # Mapping der Installations-Befehle
        commands = {
            "snd": "sudo apt update && sudo apt install pulseaudio-utils",
            "git": "sudo apt update && sudo apt install git",
            "patch": "sudo apt update && sudo apt install patch",
            "zip": "sudo apt update && sudo apt install zip",
            "gcc": "sudo apt update && sudo apt install build-essential",
            "make": "sudo apt update && sudo apt install make",
            "ssl": "sudo apt update && sudo apt install libssl-dev",
            "usb": "sudo apt update && sudo apt install libusb-1.0-0-dev",
        }

        cmd = commands.get(tool_id, "N/A")
        title = _settings_rest_text(lang, "tool_status")

        # 2. TEXT-ZUSAMMENSTELLUNG (WEICHE)
        if is_installed:
            # FALL: TOOL IST INSTALLIERT (GRÜN)
            tool_path = path if path else "System / Python"
            if lang == "de":
                msg = f"Das Tool <b style='color:#00FF00;'>{tool_id.upper()}</b> ist bereits installiert.<br><br>"
                msg += f"Pfad: <code style='background-color:#222; color:#00ADFF; padding:3px;'>{tool_path}</code>"
            else:
                msg = f"Tool <b style='color:#00FF00;'>{tool_id.upper()}</b> is already installed.<br><br>"
                msg += f"Path: <code style='background-color:#222; color:#00ADFF; padding:3px;'>{tool_path}</code>"
        else:
            # FALL: TOOL FEHLT (ROT)
            if lang == "de":
                msg = f"Das Tool <b style='color:#F37804;'>{tool_id.upper()}</b> wurde nicht im System gefunden.<br><br>"
                if platform.system() == "Linux" and cmd != "N/A":
                    msg += f"Installieren Sie es über das Terminal mit:<br><br><code style='background-color:#222; color:#00FF00; padding:5px;'>{cmd}</code>"
                else:
                    msg += "Bitte installieren Sie das erforderliche Paket manuell."
            else:
                msg = f"Tool <b style='color:#F37804;'>{tool_id.upper()}</b> not found in system.<br><br>"
                if platform.system() == "Linux" and cmd != "N/A":
                    msg += f"Install it via terminal using:<br><br><code style='background-color:#222; color:#00FF00; padding:5px;'>{cmd}</code>"
                else:
                    msg += "Please install the required package manually."

        # 3. MESSAGEBOX KONFIGURIEREN
        box = QMessageBox(self)
        box.setWindowTitle(title)
        # Icon-Weiche: Information bei Grün, Warnung bei Rot
        box.setIcon(
            QMessageBox.Icon.Information if is_installed else QMessageBox.Icon.Warning
        )
        box.setText(msg)

        # Buttons: Kopieren nur anzeigen, wenn das Tool fehlt
        copy_btn = None
        if not is_installed and cmd != "N/A":
            copy_btn = box.addButton(
                _settings_rest_text(lang, "copy_command"),
                QMessageBox.ButtonRole.ActionRole,
            )

        box.addButton(QMessageBox.StandardButton.Ok)
        box.exec()

        # 4. LOGIK FÜR DEN KOPIER-BUTTON
        if copy_btn and box.clickedButton() == copy_btn:
            QApplication.clipboard().setText(cmd)
            if hasattr(self, "append_info"):
                log_msg = f"📋 {tool_id.upper()} " + (
                    _settings_rest_text(lang, "command_copied")
                )
                self.append_info(getattr(self, "info_text", None), log_msg, "status")

    def update_label_only(self, value):
        """
        Aktualisiert Text und Farbe des Speed-Labels beim Programmstart.
        Optimiert für das dunkle UI-Design.
        """
        if not hasattr(self, "lbl_speed_val") or not self.lbl_speed_val:
            return

        # Farbcodes passend zum System-Check
        C_GREEN, C_RED, C_GRAY = "#2ecc71", "#FF0000", "#AAAAAA"

        if value >= 950:
            txt = "STATIC"
            style = f"color: {C_GREEN}; font-weight: bold; font-size: 18px; font-family: 'Segoe UI', sans-serif;"
        elif value <= 50:
            txt = "TURBO"
            style = f"color: {C_RED}; font-weight: bold; font-size: 18px; font-family: 'Segoe UI', sans-serif;"
        else:
            # Zeigt die Millisekunden an, falls kein Extremwert vorliegt
            txt = f"{value}ms"
            style = f"color: {C_GRAY}; font-weight: bold; font-size: 18px; font-family: 'Segoe UI', sans-serif;"

        self.lbl_speed_val.setText(self._localized_led_caption(txt))
        self.lbl_speed_val.setStyleSheet(style)

    def force_leds_static(self):
        """Kombinierte LED-Steuerung: Setzt Status-Farben und Design-Stile ohne Blinken."""
        # 1. Sicherheitscheck
        if not hasattr(self, "status_leds") or not self.status_leds:
            return

        # 2. Design-Modus ermitteln (Matrix oder Standard)
        is_matrix = False
        try:
            # Der Designzustand ist unabhängig von der Anzeigesprache.
            is_matrix = self._matrix_mode_active()
        except:
            is_matrix = False

        # 3. LEDs aktualisieren
        for led in self.status_leds:
            try:
                led.show()  # Sicherstellen, dass sie sichtbar sind

                # Tool-Status ermitteln (Grün wenn vorhanden, sonst Rot)
                exists = getattr(led, "tool_exists", False)

                if is_matrix:
                    # Im Matrix-Modus: Hellgrün für OK, Dunkelgrün/Grau für Fehlend
                    color = "#00FF41" if exists else "#003311"
                    border = "1px solid #00FF41"
                else:
                    # Im Standard-Modus: Kräftiges Rot/Grün
                    color = "#27ae60" if exists else "#c0392b"
                    border = "2px solid #555"

                led.setStyleSheet(
                    f"""
                    background-color: {color}; 
                    border-radius: 6px; 
                    border: {border};
                """
                )
            except:
                continue

    def load_config_from_file(self):
        """Lädt die Konfiguration robust; beschädigtes JSON darf den Start nicht abbrechen."""
        import shutil
        from datetime import datetime

        if not os.path.exists(CONFIG_FILE):
            return {}

        try:
            with open(CONFIG_FILE, "r", encoding="utf-8-sig") as f:
                config = json.load(f)
            if isinstance(config, dict):
                return config
            print(f"[CONFIG] Ungültiges Format in {CONFIG_FILE}: erwartet wurde ein JSON-Objekt.")
            return {}
        except (json.JSONDecodeError, UnicodeDecodeError, OSError) as exc:
            print(f"[CONFIG] Konfigurationsdatei kann nicht gelesen werden: {exc}")
            # Originaldatei sichern und niemals automatisch durch {} ersetzen.
            try:
                stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                backup = f"{CONFIG_FILE}.invalid_{stamp}.bak"
                shutil.copy2(CONFIG_FILE, backup)
                print(f"[CONFIG] Fehlerhafte Datei gesichert unter: {backup}")
                print("[CONFIG] Originaldatei bleibt unverändert. Bitte Sicherung prüfen.")
            except OSError as backup_exc:
                print(f"[CONFIG] Konnte Konfiguration nicht sichern: {backup_exc}")
            return {}



    def _localized_led_caption(self, text):
        """Lokalisiert ausschliesslich sichtbare LED-Statuswerte."""
        keys = {
            "OFF": "led_speed_off_display",
            "STATIC": "led_speed_static_display",
            "TURBO": "led_speed_turbo_display",
        }

        key = keys.get(str(text).strip().upper())

        if key is None:
            return text

        lang = str(getattr(self, "LANG", "de")).strip().lower()[:2]

        if lang == "el":
            lang = "gr"

        return TEXTS.get(lang, TEXTS["en"])[key]

    def _refresh_led_speed_display(self, value=None):
        """Aktualisiert nur die sichtbare LED-Statusanzeige."""
        if value is None:
            cfg = getattr(self, "current_config", None)
            if not isinstance(cfg, dict):
                return
            value = cfg.get("blink_speed")
            if value is None:
                return

        lang = str(getattr(self, "LANG", "de")).lower()[:2]
        if lang == "el":
            lang = "gr"

        lang_dict = TEXTS.get(lang, TEXTS["en"])

        if hasattr(self, "lbl_speed_val"):
            if value <= 0:
                self.lbl_speed_val.setText(lang_dict['led_speed_off_display'])
                self.lbl_speed_val.setStyleSheet(
                    "color: #777; font-weight: bold; font-size: 12px;"
                )
            elif value >= 950:
                self.lbl_speed_val.setText(lang_dict['led_speed_static_display'])
                self.lbl_speed_val.setStyleSheet(
                    "color: #2ecc71; font-weight: bold; font-size: 12px;"
                )
            elif value <= 50:
                self.lbl_speed_val.setText(lang_dict['led_speed_turbo_display'])
                self.lbl_speed_val.setStyleSheet(
                    "color: #FF0000; font-weight: bold; font-size: 12px;"
                )
            else:
                self.lbl_speed_val.setText(f"{value}ms")
                self.lbl_speed_val.setStyleSheet(
                    "color: #aaa; font-weight: bold; font-size: 12px;"
                )


    def update_blink_speed(self, value):
        """
        Nur User-LEDs blinken lassen, System-LEDs bleiben statisch.
        0=OFF, >=950=STATIC, sonst blinkend (nur wenn led_enabled in Config).
        """
        timer = getattr(self, "blink_timer", None)
        if not timer or getattr(self, "is_loading", False):
            return

        # 1. UI Feedback (Texte & Farben des Labels)
        self._refresh_led_speed_display(value)

        # 2. Logik: Soll überhaupt geblinkt werden?
        # Wir prüfen den globalen "An/Aus"-Schalter aus der Config
        is_led_globally_enabled = self.current_config.get("led_enabled", True)
        config_updates = {"blink_speed": value}

        # Bedingung zum STOPPEN:
        # Slider auf 0 ODER Slider auf Max ODER User hat Blinken global deaktiviert
        if value <= 0 or value >= 950 or not is_led_globally_enabled:
            timer.stop()
            if hasattr(self, "force_user_leds_static"):
                self.force_user_leds_static()

            # Nur wenn der Slider selbst auf 0/Max steht, ändern wir led_enabled in der Config
            if value <= 0 or value >= 950:
                config_updates["led_enabled"] = value > 0
        else:
            # Bedingung zum STARTEN/AKTUALISIEREN:
            timer.setInterval(max(10, value))
            if not timer.isActive():
                timer.start()
            config_updates["led_enabled"] = True

        # 3. Speichern & System-Status
        # Falls du die Checkbox in der UI hast, hier ggf. synchronisieren:
        # if hasattr(self, "led_checkbox"): self.led_checkbox.setChecked(config_updates.get("led_enabled", is_led_globally_enabled))

        save_config(config_updates, gui_instance=self, silent=True)

    def set_system_leds_static(self):
        """System-LEDs immer statisch lassen"""
        for led in getattr(self, "status_leds", []):
            led.setStyleSheet("background-color: green; border-radius: 4px;")

    def get_matrix_style(self):
        """Gibt das neon-grüne Matrix-Stylesheet zurück."""
        return """
            QWidget {
                background-color: #0D0D0D;
                color: #00FF41;
                font-family: 'Segoe UI', 'Ubuntu', sans-serif;
            }

            QGroupBox {
                border: 2px solid #008F11;
                border-radius: 8px;
                margin-top: 1ex;
                font-weight: bold;
                color: #00FF41;
            }

            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 4px;
            }

            QTextEdit {
                background-color: #000000;
                border: 1px solid #00FF41;
                color: #00FF41;
                font-family: 'Consolas', 'Ubuntu Mono', monospace;
                font-size: 20px;
            }

            QPushButton {
                background-color: #1A1A1A;
                color: #00FF41;
                border: 1px solid #008F11;
                border-radius: 5px;
                padding: 6px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #008F11;
                color: #000000;
                border: 1px solid #00FF41;
            }

            QPushButton:pressed {
                background-color: #005F0A;
                color: #FFFFFF;
            }

            QPushButton:disabled {
                background-color: #111111;
                color: #555555;
                border-color: #333333;
            }

            QLabel {
                color: #00FF41;
                background: transparent;
                border: none;
            }

            QLineEdit {
                background-color: #1A1A1A;
                border: 1px solid #008F11;
                color: #00FF41;
                padding: 3px;
                selection-background-color: #008F11;
                selection-color: #FFFFFF;
            }

            QProgressBar {
                background-color: #111111;
                border: 1px solid #008F11;
                border-radius: 5px;
                text-align: center;
                color: #FFFFFF;
            }

            QProgressBar::chunk {
                background-color: #008F11;
                border-radius: 3px;
            }

            QSlider::groove:horizontal {
                border: 1px solid #008F11;
                height: 6px;
                background: #000000;
                border-radius: 3px;
            }

            QSlider::handle:horizontal {
                background: #00FF41;
                border: 1px solid #008F11;
                width: 14px;
                height: 14px;
                margin: -5px 0;
                border-radius: 7px;
            }

            QCheckBox, QRadioButton {
                color: #00FF41;
                spacing: 6px;
            }

            QComboBox, QSpinBox, QDoubleSpinBox {
                background-color: #1A1A1A;
                color: #00FF41;
                border: 1px solid #008F11;
                padding: 3px;
            }

            QComboBox QAbstractItemView {
                background-color: #111111;
                color: #00FF41;
                selection-background-color: #008F11;
            }

            QToolTip {
                background-color: #000000;
                color: #00FF41;
                border: 1px solid #008F11;
                border-radius: 4px;
                padding: 5px;
                font-size: 10pt;
                font-weight: bold;
            }
        """

    def _matrix_mode_active(self):
        """Ermittelt den Matrix-Zustand ohne übersetzte Button-Texte."""
        for attr in ("current_config", "cfg"):
            config = getattr(self, attr, None)
            if isinstance(config, dict):
                mode = str(config.get("theme_mode", "")).strip().lower()
                if mode in ("matrix", "standard"):
                    return mode == "matrix"
        return False

    def toggle_matrix(self, force_state=None):
        """
        Schaltet den Matrix-Modus ein oder aus.

        force_state:
            None       -> Modus anhand des internen Zustands umschalten
            "matrix"   -> Matrix-Modus einschalten
            "standard" -> Standarddesign einschalten
        """
        import traceback

        print(
            "DEBUG: toggle_matrix aufgerufen:",
            "force_state =", repr(force_state),
            flush=True
        )

        # 1. Final-Label ausblenden
        try:
            hide_label = getattr(self, "hide_final_label", None)

            if callable(hide_label):
                hide_label()
            else:
                final_label = getattr(self, "final_label", None)
                if final_label is not None:
                    final_label.hide()

        except Exception as exc:
            print(
                f"DEBUG: Final-Label konnte nicht ausgeblendet werden: {exc}",
                flush=True
            )

        # 2. Button prüfen
        btn = getattr(self, "btn_matrix", None)

        if btn is None:
            print(
                "FEHLER: self.btn_matrix ist nicht vorhanden!",
                flush=True
            )
            return

        # 3. Sprache und Übersetzungen
        lang_code = str(getattr(self, "LANG", "de")).lower()
        translations = globals().get("TEXTS", {})

        if not isinstance(translations, dict):
            translations = {}

        t = translations.get(
            lang_code,
            translations.get("en", {})
        )

        if not isinstance(t, dict):
            t = {}

        # 4. Konfiguration absichern
        cfg = getattr(self, "current_config", None)

        if not isinstance(cfg, dict):
            cfg = {}
            self.current_config = cfg

        # 5. Aktuellen Modus bestimmen
        current_mode = str(
            cfg.get("theme_mode", "standard")
        ).strip().lower()

        # Bei normalem Klick entscheidet der interne Designzustand.
        if force_state is None:
            target_mode = (
                "standard" if self._matrix_mode_active() else "matrix"
            )
        else:
            target_mode = str(force_state).strip().lower()

        if target_mode not in ("matrix", "standard"):
            print(
                f"FEHLER: Ungültiger Matrix-Modus: {target_mode!r}",
                flush=True
            )
            return

        print(
            "DEBUG: Zustand vor Umschaltung:",
            "config =", repr(current_mode),
            "| button =", repr(btn.text()),
            "| ziel =", repr(target_mode),
            flush=True
        )

        # 6. Standard-Styles nur einmal sichern
        # So wird der Matrix-Style nicht versehentlich als Standard gespeichert.
        if not hasattr(self, "_standard_stylesheet"):
            self._standard_stylesheet = self.styleSheet()

        header = getattr(self, "header_widget", None)

        if (
            header is not None
            and not hasattr(self, "_standard_header_stylesheet")
        ):
            self._standard_header_stylesheet = header.styleSheet()

        slider = getattr(
            self,
            "blink_slider",
            getattr(self, "slider_speed", None)
        )

        if (
            slider is not None
            and not hasattr(self, "_standard_slider_stylesheet")
        ):
            self._standard_slider_stylesheet = slider.styleSheet()

        is_loading = bool(getattr(self, "is_loading", False))

        # 7. Gewünschten Modus anwenden
        try:
            if target_mode == "matrix":

                # Matrix-Stylesheet holen
                matrix_style_func = getattr(
                    self,
                    "get_matrix_style",
                    None
                )

                if not callable(matrix_style_func):
                    raise AttributeError(
                        "get_matrix_style() fehlt oder ist keine "
                        "Methode von PatchManagerGUI."
                    )

                matrix_style = matrix_style_func()

                if not isinstance(matrix_style, str):
                    raise TypeError(
                        "get_matrix_style() muss einen String zurückgeben."
                    )

                self.setStyleSheet(matrix_style)

                # Button zeigt ab jetzt die Aktion zum Verlassen an
                btn.setText(
                    t.get("matrix_btn_exit", "🔙 EXIT MATRIX")
                )

                cfg["theme_mode"] = "matrix"
                self.current_config = cfg

                # Header anpassen
                if header is not None:
                    header.setStyleSheet("""
                        QWidget {
                            background-color: #000000;
                            color: #00FF41;
                            border: 1px solid #008F11;
                        }
                    """)

                print(
                    "DEBUG: Matrix-Modus AKTIVIERT",
                    "| config =", repr(cfg.get("theme_mode")),
                    "| button =", repr(btn.text()),
                    flush=True
                )

                # Aktivierungsnachricht
                info = getattr(self, "info_text", None)

                if info is not None and not is_loading:
                    sys_tag = t.get("matrix_sys", "System")
                    message = t.get(
                        "matrix_on",
                        "Matrix-Modus aktiviert."
                    )

                    info.append(
                        '<br><span style="color:#00FF41; '
                        'font-family:monospace;">'
                        f'<b>[{sys_tag}]</b> {message}'
                        '</span>'
                    )

                # Optionaler Sound
                safe_play_func = globals().get("safe_play")

                if callable(safe_play_func) and not is_loading:
                    try:
                        safe_play_func("dialog-information.oga")
                    except Exception as exc:
                        print(
                            f"DEBUG: Sound übersprungen: {exc}",
                            flush=True
                        )

            else:

                # Standard-Styles wiederherstellen
                self.setStyleSheet(
                    self._standard_stylesheet
                )

                # Button zeigt wieder die Aktivierungsaktion an
                btn.setText(
                    t.get("matrix_mode", t.get("btn_matrix_on", "📟 MATRIX MODE"))
                )

                cfg["theme_mode"] = "standard"
                self.current_config = cfg

                # Header wiederherstellen
                if header is not None:
                    header.setStyleSheet(
                        self._standard_header_stylesheet
                    )

                # Slider wiederherstellen
                if slider is not None:
                    slider.setStyleSheet(
                        self._standard_slider_stylesheet
                    )

                print(
                    "DEBUG: Standard-Modus AKTIVIERT",
                    "| config =", repr(cfg.get("theme_mode")),
                    "| button =", repr(btn.text()),
                    flush=True
                )

                # Deaktivierungsnachricht
                info = getattr(self, "info_text", None)

                if info is not None and not is_loading:
                    sys_tag = t.get("matrix_sys", "System")
                    message = t.get(
                        "matrix_off",
                        "Matrix-Modus deaktiviert."
                    )

                    info.append(
                        '<br><span style="color:orange; '
                        'font-family:monospace;">'
                        f'<b>[{sys_tag}]</b> {message}'
                        '</span>'
                    )

        except Exception as exc:
            print(
                f"FEHLER beim Umschalten des Matrix-Modus: {exc}",
                flush=True
            )
            traceback.print_exc()
            return

        # 8. Uhr aktualisieren
        analog_clock = getattr(self, "analog_clock", None)

        if analog_clock is not None:
            try:
                analog_clock.update()
            except Exception as exc:
                print(
                    f"DEBUG: Uhr-Aktualisierung fehlgeschlagen: {exc}",
                    flush=True
                )

        # 9. LEDs synchronisieren
        force_leds = getattr(
            self,
            "force_leds_static",
            None
        )

        if callable(force_leds):
            try:
                force_leds()
            except Exception as exc:
                print(
                    f"DEBUG: LED-Aktualisierung fehlgeschlagen: {exc}",
                    flush=True
                )

        # 10. Button-Höhen aktualisieren
        for button in getattr(self, "all_buttons", []):
            try:
                button.setFixedHeight(
                    getattr(self, "BUTTON_HEIGHT", 50)
                )
            except (AttributeError, RuntimeError):
                continue

        # 11. Konfiguration speichern
        if not is_loading:
            save_config_func = globals().get("save_config")

            if callable(save_config_func):
                try:
                    save_config_func(
                        cfg,
                        gui_instance=self,
                        silent=True
                    )
                except Exception as exc:
                    print(
                        "WARNUNG: Konfiguration konnte nicht gespeichert "
                        f"werden: {exc}",
                        flush=True
                    )

        # 12. Endzustand protokollieren
        print(
            "DEBUG: toggle_matrix abgeschlossen:",
            "theme_mode =", repr(cfg.get("theme_mode")),
            "| button_text =", repr(btn.text()),
            flush=True
        )

    def animate_everything(self):
        """Steuert das Blinken von Text und LEDs."""
        self._blink_state = not self._blink_state
        # 2. LEDs blinken lassen (Matrix-Check inklusive)
        is_matrix = self._matrix_mode_active()

        for led in self.status_leds:
            if self._blink_state:
                # AN-Phase
                color = led.base_color if not is_matrix else "#00FF41"
                border = "#FFF" if not is_matrix else "#00FF41"
            else:
                # AUS-Phase (Abgedunkelt)
                color = "#1a532d" if led.tool_exists else "#5a1a14"
                border = "#333"

            led.setStyleSheet(
                f"background-color: {color}; border-radius: 7px; border: 2px solid {border};"
            )

    def get_status_indicator(self, tool_name):
        """Erzeugt ein Widget mit LED-Punkt und Label für den Systemcheck."""
        container = QWidget()
        layout = QHBoxLayout(container)
        layout.setContentsMargins(5, 0, 5, 0)
        layout.setSpacing(6)

        # Die LED (ein Kreis)
        led = QLabel()
        led.setFixedSize(10, 10)

        # Prüfung ob Tool (git, patch, etc.) im Systempfad ist
        exists = shutil.which(tool_name) is not None
        color = "#27ae60" if exists else "#c0392b"  # Grün wenn da, Rot wenn fehlt

        led.setStyleSheet(
            f"""
            background-color: {color}; 
            border-radius: 5px; 
            border: 1px solid rgba(255,255,255,0.3);
        """
        )

        # Das Text-Label daneben
        label = QLabel(tool_name.lower())
        label.setFont(QFont("Monospace", 9))

        layout.addWidget(led)
        layout.addWidget(label)
        return container

    def get_t(self, key, default=None):
        """Zentrale Methode zur Textübersetzung."""
        lang = str(getattr(self, "LANG", "de")).lower()
        # Dictionary für die aktuelle Sprache holen, Fallback auf Englisch
        lang_dict = TEXTS.get(lang, TEXTS.get("en", {}))

        if key in lang_dict:
            return lang_dict[key]

        # Falls Key fehlt, technischen Namen schön machen
        if default:
            return default

        return str(key).replace("_", " ").title()

    def get_gui_settings(self):
        """Sammelt alle aktuellen Einstellungen aus der UI für die Config."""
        return {
            # Falls du ein Eingabefeld/Spinbox für Commits hast:
            "commit_count": (
                self.commit_spin.value()
                if hasattr(self, "commit_spin")
                else getattr(self, "commit_count", 5)
            ),
            # Falls du eine Color-Box (QComboBox) hast:
            "color": (
                self.color_box.currentText()
                if hasattr(self, "color_box")
                else getattr(self, "current_color", "")
            ),
            # Sprache (Wichtig: "language" muss klein geschrieben sein wie in load_config!)
            "language": str(getattr(self, "LANG", "DE")).upper(),
            # Pfad
            "s3_patch_path": getattr(self, "OLD_PATCH_DIR", OLD_PATCH_DIR),
        }

    def show_update_dialog(self, latest_version, current_version):
        """Öffnet das Pop-up Fenster für das verfügbare Update."""

        # --- Final-Label ausblenden ---
        if hasattr(self, "hide_final_label"):
            self.hide_final_label()
        elif hasattr(self, "final_label") and self.final_label:
            self.final_label.hide()
        from PyQt6.QtWidgets import QMessageBox

        txt = getattr(self, "TEXT", {})
        lang = getattr(self, "LANG", "de").lower()

        msg_box = QMessageBox(self)
        msg_box.setIcon(QMessageBox.Icon.Information)
        msg_box.setWindowTitle(txt.get("update_title", "Update"))

        # Text-Inhalt
        msg_text = (
            f"{txt.get('update_msg', 'Update verfügbar')}\n\n"
            f"{txt.get('new_version_label', 'Neu')}: v{latest_version}\n"
            f"{txt.get('old_version_label', 'Installiert')}: v{current_version}"
        )
        msg_box.setText(msg_text)

        # Buttons übersetzen
        msg_box.setStandardButtons(
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        btn_yes = msg_box.button(QMessageBox.StandardButton.Yes)
        if btn_yes:
            btn_yes.setText(txt.get("yes", "Ja"))
        btn_no = msg_box.button(QMessageBox.StandardButton.No)
        if btn_no:
            btn_no.setText(txt.get("no", "Nein"))

        # Sound beim Öffnen des Update-Fensters
        sound_manager = getattr(self, "sound_manager", None)
        if sound_manager and sound_manager.enabled:
            sound_manager.success_sound.play()

        if msg_box.exec() == QMessageBox.StandardButton.Yes:
            if hasattr(self, "plugin_update_action"):
                self.plugin_update_action(latest_version=latest_version)

    def update_ui_texts(self):
        """Aktualisiert Texte, Icons und Tooltips zentral, ohne unnötig Styles anzuhängen."""
        import json
        import os
        import platform

        from PyQt6.QtCore import QSize, QTimer
        from PyQt6.QtWidgets import QApplication, QStyle

        # --------------------------------------------------
        # 1. Abschlussmeldung ausblenden und Sprache bestimmen
        # --------------------------------------------------
        try:
            hide_final = getattr(self, "hide_final_label", None)
            if callable(hide_final):
                hide_final()
            else:
                final_label = getattr(self, "final_label", None)
                if final_label is not None:
                    final_label.hide()
        except Exception as exc:
            print(f"[update_ui_texts] Abschlusslabel konnte nicht ausgeblendet werden: {exc}")

        lang = str(getattr(self, "LANG", "de")).lower()[:2]
        is_de = lang == "de"
        pbar = getattr(self, "progress_bar", None)

        def tr(de_text, en_text):
            return de_text if is_de else en_text

        def apply_button_style(btn, color="#00FFFF", tooltip_color=None):
            """Setzt einen vollständigen, wiederholbar anwendbaren Button-Style."""
            if btn is None:
                return
            tip_color = tooltip_color or color
            btn.setStyleSheet(
                f"""
                QPushButton {{
                    text-align: left;
                    padding-left: 8px;
                    font-weight: bold;
                    color: {color};
                    background-color: #3d3d3d;
                    border: 1px solid {color};
                    border-radius: 8px;
                }}
                QPushButton:hover {{
                    background-color: {color};
                    color: black;
                }}

                QToolTip {{
                    background-color: #202833;
                    color: #EAF6FF;
                    border: 1px solid #00B8D4;
                    border-radius: 5px;
                    padding: 5px;
                    font-size: 10pt;
                }}
                """
            )

        def apply_final_style(btn, text, standard_pixmap):
            if btn is None:
                return
            clean_text = str(text).strip()
            if len(clean_text) > 22 and " " in clean_text:
                clean_text = clean_text.replace(" ", "\n", 1)

            btn.setText(clean_text)
            btn.setIcon(QApplication.style().standardIcon(standard_pixmap))
            btn.setIconSize(QSize(20, 20))
            btn.setMinimumSize(240, 50)
            apply_button_style(btn, "#00FFFF")

        # --------------------------------------------------
        # 2. ProgressBar starten
        # --------------------------------------------------
        if pbar is not None:
            pbar.setValue(20)
            pbar.show()

        # --------------------------------------------------
        # 3. Labels aktualisieren
        # --------------------------------------------------
        labels = [
            ("commit_label", "Anzahl Commits:", "Commit Count:"),
            ("color_label", "Farbe:", "Color:"),
            ("lang_label", "🌐 Sprache:", "🌐 Language:"),
        ]
        for attr, de_text, en_text in labels:
            label = getattr(self, attr, None)
            if label is not None:
                label_key = {
                    "commit_label": "commit_count_label",
                    "color_label": "color_label",
                    "lang_label": "language_label",
                }[attr]
                label.setText(
                    TEXTS.get(lang, TEXTS["en"]).get(
                        label_key, tr(de_text, en_text)
                    )
                )

        # --------------------------------------------------
        # 4. Konfiguration laden und Pfade übernehmen
        # --------------------------------------------------
        is_win = platform.system() == "Windows"
        config_file = globals().get("CONFIG_FILE", "config.json")
        file_cfg = {}

        if os.path.isfile(config_file):
            try:
                with open(config_file, "r", encoding="utf-8") as handle:
                    loaded_cfg = json.load(handle)
                if isinstance(loaded_cfg, dict):
                    file_cfg = loaded_cfg
                else:
                    print("[update_ui_texts] config.json enthält kein JSON-Objekt.")
            except (OSError, json.JSONDecodeError) as exc:
                print(f"[update_ui_texts] Konfiguration konnte nicht geladen werden: {exc}")

        s3_path = file_cfg.get(
            "s3_custom_path",
            getattr(self, "S3_PATH", r"C:\s3" if is_win else "/opt/s3"),
        )
        s4_path = file_cfg.get(
            "s4_custom_path",
            getattr(self, "S4_PATH", r"C:\opt\simplebuild4" if is_win else "/opt/simplebuild4"),
        )
        ncam_path = file_cfg.get(
            "ncam_custom_path",
            getattr(self, "NCAM_PATH", r"C:\opt\ncam" if is_win else "/opt/s3_ncam_bonecrew"),
        )

        self.S3_PATH = os.path.normpath(os.path.expanduser(str(s3_path)))
        self.S4_PATH = os.path.normpath(os.path.expanduser(str(s4_path)))
        self.NCAM_PATH = os.path.normpath(os.path.expanduser(str(ncam_path)))
        self.current_config = file_cfg
        self.cfg = file_cfg

        # --------------------------------------------------
        # 5. S3 / S4 / NCam: Installation erkennen und Tooltips setzen
        # --------------------------------------------------
        def apply_tool_button(btn, current_path, name):
            if btn is None:
                return

            sub_map = {
                "S3": "s3",
                "NCam": "s3_ncam_bonecrew",
                "S4": "simplebuild4",
            }
            sub_folder = sub_map[name]

            if name == "S4":
                possible_names = (
                    "simplebuild", "simplebuild.exe", "s4", "s4.exe",
                    "simplebuild4", "simplebuild4.exe",
                )
            elif name == "NCam":
                possible_names = (
                    "ncam", "ncam.exe", "oscam", "oscam.exe", "s3", "s3.exe",
                )
            else:
                possible_names = ("s3", "s3.exe")

            base = os.path.normpath(os.path.expanduser(str(current_path)))
            exists = False
            for filename in possible_names:
                direct_path = os.path.join(base, filename)
                nested_path = ""
                if os.path.basename(base).lower() != sub_folder.lower():
                    nested_path = os.path.join(base, sub_folder, filename)
                if os.path.isfile(direct_path) or (
                    nested_path and os.path.isfile(nested_path)
                ):
                    exists = True
                    break

            if exists:
                label = f"🚀 {name} OK"
                color = "#2ecc71"
                tip = tr(
                    f"<b>Linksklick:</b> {name}-Menü öffnen<br><b>Rechtsklick:</b> Pfad ändern",
                    f"<b>Left-click:</b> Open {name} menu<br><b>Right-click:</b> Change path",
                )
            else:
                label = f"🚀 {name} {tr('Installieren', 'Install')}"
                color = "#f39c12"
                tip = tr(
                    f"<b>Linksklick:</b> {name}-Installation starten<br><b>Rechtsklick:</b> Ordner wählen",
                    f"<b>Left-click:</b> Start {name} setup<br><b>Right-click:</b> Select folder",
                )

            btn.setText(label)
            btn.setToolTip(tip)
            btn.setToolTipDuration(10000)
            btn.setMinimumSize(320, 50)
            btn._original_text = label
            apply_button_style(btn, color)

        apply_tool_button(getattr(self, "btn_s3", None), self.S3_PATH, "S3")
        apply_tool_button(getattr(self, "btn_s4", None), self.S4_PATH, "S4")
        apply_tool_button(getattr(self, "btn_ncam", None), self.NCAM_PATH, "NCam")

        # --------------------------------------------------
        # 6. Standard-Buttons und Tooltips
        # --------------------------------------------------
        mapping = [
            # 1. Arbeitsordner und lokale Repositories
            (getattr(self, "btn_open_work", None), "Arbeitsordner", "Work Folder",
             QStyle.StandardPixmap.SP_DirIcon,
             "Öffnet den lokalen Patch-Ordner",
             "Opens the local patch folder"),

            (getattr(self, "btn_open_temp", None), "Temp Git Streamboard", "Temp Git Streamboard",
             QStyle.StandardPixmap.SP_DirIcon,
             "Zeigt den lokalen Git-Clone",
             "Shows the local Git clone"),

            (getattr(self, "btn_open_emu", None), "Emu Git Temp", "Emu Git Temp",
             QStyle.StandardPixmap.SP_DirIcon,
             "Öffnet das Repository im Browser",
             "Opens the repository in the browser"),

            # 2. Umgebung prüfen
            (getattr(self, "btn_check_tools", None), "Tools prüfen", "Check Tools",
             QStyle.StandardPixmap.SP_ComputerIcon,
             "Prüft Compiler und Abhängigkeiten",
             "Checks compilers and dependencies"),

            # 3. Repository konfigurieren
            (getattr(self, "btn_repo_url", None), "Oscam Emu URL", "Oscam Emu URL",
             QStyle.StandardPixmap.SP_DriveNetIcon,
             "Ändert die Git-Repository-URL",
             "Changes the Git repository URL"),

            (getattr(self, "btn_modifier", None), "Patch Autor", "Patch Author",
             QStyle.StandardPixmap.SP_FileDialogDetailedView,
             "Ändert den Namen des Patch-Autors",
             "Changes the patch author's name"),

            # 4. Änderungen und Updates prüfen
            (getattr(self, "btn_check_commit", None), "Commit-Prüfung", "Commit Check",
             QStyle.StandardPixmap.SP_BrowserReload,
             "Prüft online auf Updates",
             "Checks online for updates"),

            
            # 5. Dateiberechtigungen reparieren
            (
            getattr(self, "btn_fix_perms", None),
            _settings_rest_text(self.LANG, "fix_permissions"),
            "Fix Permissions",
            QStyle.StandardPixmap.SP_DialogNoButton,
            "🔐 <b>Rechte:</b> Setzt Schreibrechte für Tool-Dateien und Ordner neu.",
            "🔐 <b>Permissions:</b> Resets write permissions for tool files and folders.",
        ),
        ]
        for btn, de_text, en_text, icon, de_tip, en_tip in mapping:
            if btn is not None:
                button_keys = (
                    ("btn_open_work", "open_work_folder_button"),
                    ("btn_open_temp", "open_temp_repo_button"),
                    ("btn_open_emu", "open_emu_git_button"),
                    ("btn_check_tools", "check_tools_button"),
                    ("btn_repo_url", "repo_url_button"),
                    ("btn_modifier", "modifier_button_text"),
                    ("btn_check_commit", "check_commit_button"),
                    ("btn_fix_perms", "fix_permissions"),
                )
                text_key = next(
                    (
                        key for attr, key in button_keys
                        if getattr(self, attr, None) is btn
                    ),
                    None,
                )
                text = TEXTS.get(lang, TEXTS["en"]).get(
                    text_key, tr(de_text, en_text)
                )
                apply_final_style(btn, text, icon)
                btn.setToolTip(tr(de_tip, en_tip))
                btn.setToolTipDuration(10000)


        
        # --------------------------------------------------
        # 7. Grid-Buttons
        # --------------------------------------------------
        if isinstance(getattr(self, "buttons", None), dict):
            # Logische Reihenfolge der Patch-Funktionen
            grid_icons = {
                # 1. Patch erstellen und bearbeiten
                "patch_create": QStyle.StandardPixmap.SP_FileIcon,
                "patch_renew": QStyle.StandardPixmap.SP_BrowserReload,

                # 2. Patch prüfen und anwenden
                "patch_check": QStyle.StandardPixmap.SP_DialogApplyButton,
                "patch_apply": QStyle.StandardPixmap.SP_MediaPlay,

                # 3. Patch exportieren und sichern
                "patch_zip": QStyle.StandardPixmap.SP_DriveFDIcon,
                "backup_old": QStyle.StandardPixmap.SP_DialogSaveButton,

                # 4. Verzeichnisse verwalten
                "change_old_dir": QStyle.StandardPixmap.SP_DirOpenIcon,
                "clean_folder": QStyle.StandardPixmap.SP_TrashIcon,

                # 5. Programm beenden
                "exit": QStyle.StandardPixmap.SP_DialogCloseButton,
            }

            get_t = getattr(self, "get_t", None)

            for key, btn in self.buttons.items():
                if btn is None or key not in grid_icons:
                    continue

                try:
                    text = get_t(key, key) if callable(get_t) else key
                except Exception as exc:
                    print(
                        f"[update_ui_texts] Übersetzung für {key} fehlgeschlagen: {exc}"
                    )
                    text = key

                apply_final_style(btn, text, grid_icons[key])


        # --------------------------------------------------
        # 8. Matrix-Button
        # --------------------------------------------------
        matrix_btn = getattr(self, "btn_matrix", None)
        if matrix_btn is not None:
            matrix_active = self._matrix_mode_active()
            matrix_key = "matrix_btn_exit" if matrix_active else "matrix_mode"
            matrix_btn.setText(
                TEXTS.get(lang, TEXTS["en"])[matrix_key]
            )
            matrix_btn.setMinimumSize(240, 50)
            matrix_btn.setToolTip(
                tr("Verlässt den Matrix-Modus.", "Exits Matrix mode.")
            )
            matrix_btn.setToolTipDuration(10000)
            apply_button_style(matrix_btn, "#00FFFF")

        # --------------------------------------------------
        # 9. Theme auswählen und anwenden
        # --------------------------------------------------
        theme_mode = str(file_cfg.get("theme_mode", "standard")).lower()
        theme_color = str(file_cfg.get("color", "Classics")).lower()
        is_matrix = "matrix" in theme_mode or "matrix" in theme_color

        theme_method = getattr(
            self,
            "enable_matrix_theme" if is_matrix else "enable_standard_theme",
            None,
        )
        if callable(theme_method):
            try:
                theme_method()
            except Exception as exc:
                print(f"[update_ui_texts] Theme konnte nicht angewendet werden: {exc}")

        # --------------------------------------------------
        # 10. Info-Button-Tooltip mit Theme-Farben
        # --------------------------------------------------
        info_btn = getattr(self, "info_button", None) or getattr(self, "btn_info", None)
        if info_btn is not None:
            info_btn.setToolTip(
                tr(
                    "Zeigt Informationen über das OSCam Toolkit an.",
                    "Displays information about the OSCam Toolkit.",
                )
            )
            info_btn.setToolTipDuration(10000)

            if is_matrix:
                tooltip_bg, tooltip_fg, tooltip_border = "#101010", "#00FF00", "#00FF00"
            elif "blue" in theme_color or "blau" in theme_color:
                tooltip_bg, tooltip_fg, tooltip_border = "#202A44", "#FFFFFF", "#4488FF"
            elif "red" in theme_color or "rot" in theme_color:
                tooltip_bg, tooltip_fg, tooltip_border = "#351818", "#FFFFFF", "#FF4444"
            elif "purple" in theme_color or "lila" in theme_color:
                tooltip_bg, tooltip_fg, tooltip_border = "#291A35", "#FFFFFF", "#BB77FF"
            elif "green" in theme_color or "grün" in theme_color:
                tooltip_bg, tooltip_fg, tooltip_border = "#18301F", "#FFFFFF", "#44CC66"
            else:
                tooltip_bg, tooltip_fg, tooltip_border = "#303030", "#FFFFFF", "#777777"

            # Nur den Tooltip-Stil ergänzen; nicht bei jedem Aufruf erneut anhängen.
            info_btn.setStyleSheet(
                f"""
                QToolTip {{
                    background-color: {tooltip_bg};
                    color: {tooltip_fg};
                    border: 1px solid {tooltip_border};
                    border-radius: 5px;
                    padding: 6px;
                    font-size: 10pt;
                }}
                """
            )

        # --------------------------------------------------
        # 11. Button-Text-Fit und ProgressBar abschließen
        # --------------------------------------------------
        fit_buttons = getattr(self, "_fit_all_button_texts", None)
        if callable(fit_buttons):
            QTimer.singleShot(0, fit_buttons)
            QTimer.singleShot(200, fit_buttons)

        if pbar is not None:
            pbar.setValue(100)
            idle_callback = getattr(self, "pbar_idle", None)
            if callable(idle_callback):
                QTimer.singleShot(2000, idle_callback)
            else:
                QTimer.singleShot(2000, pbar.hide)

        QApplication.processEvents()

    def update_language(self):
        """
        Übersetzt alle Buttons, Labels und Header zentral.
        Verhindert 'RuntimeError: wrapped C/C++ object has been deleted'.
        """
        from PyQt6.QtWidgets import QApplication

        # 1. Aktuelle Sprache ermitteln
        lang = str(getattr(self, "LANG", "de")).lower()[:2]
        lang_dict = TEXTS.get(lang, TEXTS.get("en", {}))
        self.TEXT = lang_dict
        self._refresh_led_speed_display()
        # Refresh selection tooltips in the active language.
        for _selection_attr, _selection_key in (
            ('language_box', 'language_box_tooltip'),
            ('color_box', 'color_theme_tooltip'),
            ('commit_spin', 'commit_spin_tooltip'),
        ):
            _selection_widget = getattr(self, _selection_attr, None)
            if _selection_widget is not None:
                try:
                    _selection_widget.setToolTip(self.TEXT[_selection_key])
                except (RuntimeError, AttributeError):
                    pass

        # Helferfunktion für Übersetzungen
        def get_t(key, default=None):
            if key in lang_dict:
                return lang_dict[key]
            return (
                default if default is not None else str(key).replace("_", " ").title()
            )

        # Sicherheits-Check Funktion
        def safe_ui(attr_name, func_name, *args, **kwargs):
            widget = getattr(self, attr_name, None)
            if widget is not None:
                try:
                    # Prüfen ob das Widget noch "lebt"
                    method = getattr(widget, func_name)
                    method(*args, **kwargs)
                except (RuntimeError, AttributeError):
                    pass

        # --- A) GRID & OPTION BUTTONS ---
        if hasattr(self, "buttons") and self.buttons:
            for key, btn in self.buttons.items():
                try:
                    btn.setText(get_t(key))
                except RuntimeError:
                    pass

        if hasattr(self, "option_buttons") and self.option_buttons:
            for key, val in self.option_buttons.items():
                if isinstance(val, (list, tuple)) and len(val) >= 2:
                    try:
                        if key == "plugin_update":
                            continue
                        prefix = "💻 " if "terminal" in str(key).lower() else ""
                        val[0].setText(f"{prefix}{get_t('github_emu_config_button' if key == 'github_emu_config' else key, val[1])}")
                    except RuntimeError:
                        pass
        # Backup-Button übersetzen
        if hasattr(self, "btn_backup_gui"):
            self.btn_backup_gui.setText(
                self.TEXT.get(
                    "backup_button_text",
                    _settings_rest_text(self.LANG, "create_backup")
                )
            )
        # --- B) HEADER (Die Haupt-Fehlerquelle) ---
        safe_ui("controls_header", "setText", get_t("settings_header", _settings_rest_text(lang, "settings")))
        safe_ui(
            "github_header",
            "setText",
            get_t("github_config_header", _settings_rest_text(lang, "github_configuration_hyphen")),
        )

        # --- C) ORDNER-BUTTONS ---
        safe_ui("btn_open_work", "setText", get_t("open_work_folder_button"))
        safe_ui("btn_open_temp", "setText", get_t("open_temp_repo_button"))
        safe_ui("btn_open_emu", "setText", get_t("open_emu_git_button"))

        safe_ui("btn_s3", "setText", get_t("install_s3", "🚀 Install S3"))
        safe_ui("btn_s4", "setText", get_t("install_s4", "🚀 Install S4"))
        safe_ui("btn_ncam", "setText", get_t("install_ncam", "🚀 Install NCam"))

        # --- D) FUNKTIONS-BUTTONS ---
        safe_ui("btn_check_tools", "setText", get_t("check_tools_button"))
        safe_ui("btn_check_commit", "setText", get_t("check_commit_button"))
        safe_ui(
            "btn_patch_online",
            "setText",
            "🌐 " + str(get_t("patch_online_download")),
        )

        # Patch Autor
        current_name = getattr(self, "patch_modifier", "speedy005")
        safe_ui("btn_modifier", "setText", get_t("modifier_button_text"))
        safe_ui(
            "btn_modifier",
            "setToolTip",
            f"{get_t('modifier_button_text')}: {current_name}",
        )

        # Repo URL
        safe_ui("btn_repo_url", "setText", get_t("repo_url_button"))
        safe_ui(
            "btn_repo_url",
            "setToolTip",
            get_t("repo_url_tooltip", "Emu-Repo-URL ändern"),
        )

        # Backup
        safe_ui("btn_backup_gui", "setText", get_t("backup_button_text"))

        # --- PATCH-ORDNER / PATCH-KOPIERBUTTONS ---
        safe_ui("header_btn_s3_ncam", "setText", get_t("patch_folder_s3_ncam", _settings_rest_text(lang, "s3_ncam_path")))
        safe_ui("header_btn_s4", "setText", get_t("patch_folder_s4", _settings_rest_text(lang, "s4_path")))
        safe_ui("header_btn_patch_ncam", "setText", get_t("patch_copy_s3_ncam", "Patch → S3-NCam"))
        safe_ui("header_btn_patch_s4", "setText", get_t("patch_copy_s4", "Patch → S4"))
        safe_ui("header_btn_s3_ncam", "setToolTip", get_t("patch_folder_s3_ncam_tooltip", _settings_rest_text(lang, "select_s3_ncam_path")))
        safe_ui("header_btn_s4", "setToolTip", get_t("patch_folder_s4_tooltip", _settings_rest_text(lang, "select_s4_path")))
        safe_ui(
            "header_btn_patch_ncam",
            "setToolTip",
            _settings_rest_text(lang, "copy_s3_ncam_patch_tip"),
        )
        safe_ui(
            "header_btn_patch_s4",
            "setToolTip",
            _settings_rest_text(lang, "copy_s4_patch_tip"),
        )
        safe_ui(
            "log_button",
            "setToolTip",
            _settings_rest_text(lang, "save_log_tip"),
        )

        # --- E) LABELS & SYSTEM ---
        safe_ui("lang_label", "setText", get_t("language_label", "Sprache:"))
        safe_ui("color_label", "setText", get_t("color_label", "Farbe:"))
        safe_ui("commit_label", "setText", get_t("commit_count_label", "Anzahl Commits:"))

        safe_ui(
            "patch_emu_git_button",
            "setText",
            get_t("patch_emu_git_button", "Patch OSCam Emu"),
        )
        safe_ui(
            "github_upload_patch_button",
            "setText",
            get_t("github_upload_button", "GitHub Upload"),
        )
        safe_ui("clean_emu_button", "setText", get_t("clean_emu_button", "Bereinigen"))
        safe_ui("copy_log_button", "setText", get_t("copy_log_button", _settings_rest_text(lang, "copy_log")))
        safe_ui("analyze_build_logs_button", "setText", get_t("analyze_build_logs_button", _settings_rest_text(lang, "analyze_log")))
        safe_ui("diagnostics_button", "setText", get_t("system_diagnostics_button", _settings_rest_text(lang, "diagnostics")))
        safe_ui("log_history_button", "setText", get_t("build_log_history_button", _settings_rest_text(lang, "build_log_history")))
        safe_ui("clear_console_button", "setText", get_t("clear_console_button", _settings_rest_text(lang, "clear_console")))
        safe_ui("copy_log_button", "setToolTip", get_t("copy_log_tooltip", _settings_rest_text(lang, "copy_log_tip")))
        safe_ui("clear_console_button", "setToolTip", get_t("clear_console_tooltip", _settings_rest_text(lang, "clear_console_tip")))
        safe_ui("analyze_build_logs_button", "setToolTip", get_t("analyze_build_logs_tooltip", _settings_rest_text(lang, "analyze_log_tip")))
        safe_ui("diagnostics_button", "setToolTip", get_t("system_diagnostics_tooltip", _settings_rest_text(lang, "diagnostics_tip")))
        safe_ui("log_history_button", "setToolTip", get_t("build_log_history_tooltip", _settings_rest_text(lang, "build_log_history_tip")))

        

        # Main-window titles and persistent controls.
        safe_ui("console_panel", "setTitle", get_t("console_panel_title"))
        safe_ui("grid_container", "setTitle", get_t("patch_build_title"))
        safe_ui("status_info_label", "setText", get_t("system_status"))
        safe_ui("telemetry_cb", "setText", get_t("stats_checkbox"))
        safe_ui("btn_theme", "setText", get_t("theme_button"))

        from PyQt6.QtWidgets import QGroupBox
        for panel in self.findChildren(QGroupBox):
            if panel.objectName() == "installationToolsPanel":
                panel.setTitle(get_t("installation_tools_title"))

        update_state = getattr(self, "update_plugin_button_state", None)
        if callable(update_state):
            update_state()

        # Tooltips und Hover-Farben nach allen Textänderungen synchronisieren.
        try:
            self.apply_global_button_style()
        except Exception as exc:
            print(f"[update_language] Button-Theme/Tooltips konnten nicht aktualisiert werden: {exc}")

        QApplication.processEvents()

