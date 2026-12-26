"""Extracted GUI methods for the OSCam Patch Manager.

This module contains a focused mixin. Runtime dependencies and shared helpers
are imported from gui_support to keep behavior consistent across modules.
"""
from gui_shutdown import closing, when_idle, start_owned
from gui_support import *  # noqa: F401,F403 - legacy GUI methods use shared names via globals()
from PyQt6.QtCore import pyqtSlot


_BUILD_MENU_TEXTS = {
    'de': {
        's3_variant': 'S3-Variante: {tool}',
        'target': 'Zielordner: {path}',
        's3_wsl_error': 'WSL2-Einrichtung oder S3-Start fehlgeschlagen:\n{error}',
        's3_executable': '{variant}: Ausführbare Datei nicht gefunden oder nicht ausführbar:\n{path}',
        's3_save_error': 'Der S3-Pfad konnte nicht gespeichert werden.',
        's4_menu': '🚀 S4 Menü: {path}',
        's4_missing': '❌ Fehler: SimpleBuild 4 Startdatei nicht gefunden!',
        'ncam_menu': '🚀 NCam Menü: {path}',
        'ncam_missing': '❌ NCam nicht gefunden in: {path}',
        'folder_opening': 'Öffne Ordner...',
        'folder_opened': 'Ordner offen!',
        'check_start': 'System-Check...',
        'check_done': 'Check bereit!',
        'check_error': 'Fehler!',
        'check_initializing': 'Starte System-Check... [{timestamp}]',
        'check_tools_ready': '✅ Alle benötigten System-Tools sind bereit.',
        'check_missing_tools': '⚠️ Fehlende Tools: {tools}',
        'check_exception': '❌ Check-Fehler: {error}',
        'system_ready': '✅ System bereit',
        'admin_information': 'Hinweis',
        'admin_already': 'Das Tool läuft bereits mit Administratorrechten.',
        'admin_title': 'Administratorrechte',
        'admin_question': 'Das Tool mit erhöhten Rechten neu starten?',
        'admin_yes': 'Ja',
        'admin_no': 'Nein',
        'admin_unavailable': 'Nicht verfügbar',
        'admin_pkexec_missing': 'pkexec ist nicht installiert. Bitte installiere PolicyKit oder starte das Tool über deine Systemverwaltung mit Root-Rechten.',
        'admin_unsupported': 'Nicht unterstützt',
        'admin_platform': 'Diese Plattform wird nicht unterstützt.',
        'restart_failed': 'Neustart fehlgeschlagen',
        'restarting': '🔄 Neustart...',
        'folder_path_empty': 'Der Ordnerpfad ist leer.',
        'folder_explorer_missing': 'Windows Explorer wurde nicht gefunden.',
        'folder_not_exists': 'Der Ordner existiert nicht: {folder}',
        'folder_open_error_title': 'Fehler beim Öffnen des Ordners',
        'folder_open_error': 'Der Ordner konnte nicht geöffnet werden:\n{error}',
    },
    'en': {
        's3_variant': 'S3 variant: {tool}',
        'target': 'Destination folder: {path}',
        's3_wsl_error': 'WSL2 setup or S3 startup failed:\n{error}',
        's3_executable': '{variant}: Executable file not found or not executable:\n{path}',
        's3_save_error': 'The S3 path could not be saved.',
        's4_menu': '🚀 S4 menu: {path}',
        's4_missing': '❌ Error: SimpleBuild 4 executable not found!',
        'ncam_menu': '🚀 NCam menu: {path}',
        'ncam_missing': '❌ NCam not found in: {path}',
        'folder_opening': 'Opening folder...',
        'folder_opened': 'Folder opened!',
        'check_start': 'System Check...',
        'check_done': 'Check ready!',
        'check_error': 'Error!',
        'check_initializing': 'Starting system check... [{timestamp}]',
        'check_tools_ready': '✅ All required tools are ready.',
        'check_missing_tools': '⚠️ Missing tools: {tools}',
        'check_exception': '❌ Check error: {error}',
        'system_ready': '✅ System ready',
        'admin_information': 'Information',
        'admin_already': 'The application is already running with administrator privileges.',
        'admin_title': 'Administrator privileges',
        'admin_question': 'Restart the application with elevated privileges?',
        'admin_yes': 'Yes',
        'admin_no': 'No',
        'admin_unavailable': 'Unavailable',
        'admin_pkexec_missing': 'pkexec is unavailable. Install PolicyKit or start the application with root privileges.',
        'admin_unsupported': 'Unsupported',
        'admin_platform': 'This platform is not supported.',
        'restart_failed': 'Restart failed',
        'restarting': '🔄 Restarting...',
        'folder_path_empty': 'The folder path is empty.',
        'folder_explorer_missing': 'Windows Explorer was not found.',
        'folder_not_exists': 'The folder does not exist: {folder}',
        'folder_open_error_title': 'Error opening folder',
        'folder_open_error': 'The folder could not be opened:\n{error}',
    },
    'it': {
        's3_variant': 'Variante S3: {tool}',
        'target': 'Cartella di destinazione: {path}',
        's3_wsl_error': 'Configurazione WSL2 o avvio di S3 non riuscito:\n{error}',
        's3_executable': '{variant}: File eseguibile non trovato o non eseguibile:\n{path}',
        's3_save_error': 'Impossibile salvare il percorso S3.',
        's4_menu': '🚀 Menu S4: {path}',
        's4_missing': '❌ Errore: File di avvio di SimpleBuild 4 non trovato!',
        'ncam_menu': '🚀 Menu NCam: {path}',
        'ncam_missing': '❌ NCam non trovato in: {path}',
        'folder_opening': 'Apertura cartella...',
        'folder_opened': 'Cartella aperta!',
        'check_start': 'Controllo del sistema...',
        'check_done': 'Controllo completato!',
        'check_error': 'Errore!',
        'check_initializing': 'Avvio controllo del sistema... [{timestamp}]',
        'check_tools_ready': '✅ Tutti gli strumenti necessari sono pronti.',
        'check_missing_tools': '⚠️ Strumenti mancanti: {tools}',
        'check_exception': '❌ Errore di controllo: {error}',
        'system_ready': '✅ Sistema pronto',
        'admin_information': 'Informazione',
        'admin_already': "L'applicazione è già in esecuzione con privilegi di amministratore.",
        'admin_title': 'Privilegi di amministratore',
        'admin_question': "Riavviare l'applicazione con privilegi elevati?",
        'admin_yes': 'Sì',
        'admin_no': 'No',
        'admin_unavailable': 'Non disponibile',
        'admin_pkexec_missing': "pkexec non è disponibile. Installare PolicyKit o avviare l'applicazione con privilegi di root.",
        'admin_unsupported': 'Non supportato',
        'admin_platform': 'Questa piattaforma non è supportata.',
        'restart_failed': 'Riavvio non riuscito',
        'restarting': '🔄 Riavvio...',
        'folder_path_empty': 'Il percorso della cartella è vuoto.',
        'folder_explorer_missing': 'Esplora file di Windows non trovato.',
        'folder_not_exists': 'La cartella non esiste: {folder}',
        'folder_open_error_title': "Errore durante l'apertura della cartella",
        'folder_open_error': 'Impossibile aprire la cartella:\n{error}',
    },
    'gr': {
        's3_variant': 'Παραλλαγή S3: {tool}',
        'target': 'Φάκελος προορισμού: {path}',
        's3_wsl_error': 'Αποτυχία ρύθμισης WSL2 ή εκκίνησης S3:\n{error}',
        's3_executable': '{variant}: Το εκτελέσιμο αρχείο δεν βρέθηκε ή δεν είναι εκτελέσιμο:\n{path}',
        's3_save_error': 'Δεν ήταν δυνατή η αποθήκευση της διαδρομής S3.',
        's4_menu': '🚀 Μενού S4: {path}',
        's4_missing': '❌ Σφάλμα: Δεν βρέθηκε το αρχείο εκκίνησης του SimpleBuild 4!',
        'ncam_menu': '🚀 Μενού NCam: {path}',
        'ncam_missing': '❌ Το NCam δεν βρέθηκε στη διαδρομή: {path}',
        'folder_opening': 'Άνοιγμα φακέλου...',
        'folder_opened': 'Ο φάκελος άνοιξε!',
        'check_start': 'Έλεγχος συστήματος...',
        'check_done': 'Ο έλεγχος ολοκληρώθηκε!',
        'check_error': 'Σφάλμα!',
        'check_initializing': 'Έναρξη ελέγχου συστήματος... [{timestamp}]',
        'check_tools_ready': '✅ Όλα τα απαραίτητα εργαλεία είναι έτοιμα.',
        'check_missing_tools': '⚠️ Εργαλεία που λείπουν: {tools}',
        'check_exception': '❌ Σφάλμα ελέγχου: {error}',
        'system_ready': '✅ Το σύστημα είναι έτοιμο',
        'admin_information': 'Πληροφορίες',
        'admin_already': 'Η εφαρμογή εκτελείται ήδη με δικαιώματα διαχειριστή.',
        'admin_title': 'Δικαιώματα διαχειριστή',
        'admin_question': 'Επανεκκίνηση της εφαρμογής με αυξημένα δικαιώματα;',
        'admin_yes': 'Ναι',
        'admin_no': 'Όχι',
        'admin_unavailable': 'Μη διαθέσιμο',
        'admin_pkexec_missing': 'Το pkexec δεν είναι διαθέσιμο. Εγκαταστήστε το PolicyKit ή εκκινήστε την εφαρμογή με δικαιώματα root.',
        'admin_unsupported': 'Δεν υποστηρίζεται',
        'admin_platform': 'Αυτή η πλατφόρμα δεν υποστηρίζεται.',
        'restart_failed': 'Η επανεκκίνηση απέτυχε',
        'restarting': '🔄 Επανεκκίνηση...',
        'folder_path_empty': 'Η διαδρομή του φακέλου είναι κενή.',
        'folder_explorer_missing': 'Η Εξερεύνηση των Windows δεν βρέθηκε.',
        'folder_not_exists': 'Ο φάκελος δεν υπάρχει: {folder}',
        'folder_open_error_title': 'Σφάλμα ανοίγματος φακέλου',
        'folder_open_error': 'Δεν ήταν δυνατό το άνοιγμα του φακέλου:\n{error}',
    },
    'pl': {
        's3_variant': 'Wariant S3: {tool}',
        'target': 'Folder docelowy: {path}',
        's3_wsl_error': 'Konfiguracja WSL2 lub uruchomienie S3 nie powiodło się:\n{error}',
        's3_executable': '{variant}: Nie znaleziono pliku wykonywalnego lub nie można go uruchomić:\n{path}',
        's3_save_error': 'Nie udało się zapisać ścieżki S3.',
        's4_menu': '🚀 Menu S4: {path}',
        's4_missing': '❌ Błąd: Nie znaleziono pliku startowego SimpleBuild 4!',
        'ncam_menu': '🚀 Menu NCam: {path}',
        'ncam_missing': '❌ Nie znaleziono NCam w: {path}',
        'folder_opening': 'Otwieranie folderu...',
        'folder_opened': 'Folder otwarty!',
        'check_start': 'Sprawdzanie systemu...',
        'check_done': 'Sprawdzanie zakończone!',
        'check_error': 'Błąd!',
        'check_initializing': 'Rozpoczynanie sprawdzania systemu... [{timestamp}]',
        'check_tools_ready': '✅ Wszystkie wymagane narzędzia są gotowe.',
        'check_missing_tools': '⚠️ Brakujące narzędzia: {tools}',
        'check_exception': '❌ Błąd sprawdzania: {error}',
        'system_ready': '✅ System gotowy',
        'admin_information': 'Informacja',
        'admin_already': 'Aplikacja działa już z uprawnieniami administratora.',
        'admin_title': 'Uprawnienia administratora',
        'admin_question': 'Uruchomić ponownie aplikację z podwyższonymi uprawnieniami?',
        'admin_yes': 'Tak',
        'admin_no': 'Nie',
        'admin_unavailable': 'Niedostępne',
        'admin_pkexec_missing': 'pkexec jest niedostępny. Zainstaluj PolicyKit lub uruchom aplikację z uprawnieniami root.',
        'admin_unsupported': 'Nieobsługiwane',
        'admin_platform': 'Ta platforma nie jest obsługiwana.',
        'restart_failed': 'Ponowne uruchomienie nie powiodło się',
        'restarting': '🔄 Ponowne uruchamianie...',
        'folder_path_empty': 'Ścieżka folderu jest pusta.',
        'folder_explorer_missing': 'Nie znaleziono Eksploratora Windows.',
        'folder_not_exists': 'Folder nie istnieje: {folder}',
        'folder_open_error_title': 'Błąd otwierania folderu',
        'folder_open_error': 'Nie można otworzyć folderu:\n{error}',
    },
    'tr': {
        's3_variant': 'S3 varyantı: {tool}',
        'target': 'Hedef klasör: {path}',
        's3_wsl_error': 'WSL2 kurulumu veya S3 başlatma işlemi başarısız:\n{error}',
        's3_executable': '{variant}: Çalıştırılabilir dosya bulunamadı veya çalıştırılamıyor:\n{path}',
        's3_save_error': 'S3 yolu kaydedilemedi.',
        's4_menu': '🚀 S4 menüsü: {path}',
        's4_missing': '❌ Hata: SimpleBuild 4 başlatma dosyası bulunamadı!',
        'ncam_menu': '🚀 NCam menüsü: {path}',
        'ncam_missing': '❌ NCam şu konumda bulunamadı: {path}',
        'folder_opening': 'Klasör açılıyor...',
        'folder_opened': 'Klasör açıldı!',
        'check_start': 'Sistem denetleniyor...',
        'check_done': 'Denetim tamamlandı!',
        'check_error': 'Hata!',
        'check_initializing': 'Sistem denetimi başlatılıyor... [{timestamp}]',
        'check_tools_ready': '✅ Gerekli tüm sistem araçları hazır.',
        'check_missing_tools': '⚠️ Eksik araçlar: {tools}',
        'check_exception': '❌ Denetim hatası: {error}',
        'system_ready': '✅ Sistem hazır',
        'admin_information': 'Bilgi',
        'admin_already': 'Uygulama zaten yönetici ayrıcalıklarıyla çalışıyor.',
        'admin_title': 'Yönetici ayrıcalıkları',
        'admin_question': 'Uygulama yükseltilmiş ayrıcalıklarla yeniden başlatılsın mı?',
        'admin_yes': 'Evet',
        'admin_no': 'Hayır',
        'admin_unavailable': 'Kullanılamıyor',
        'admin_pkexec_missing': "pkexec kullanılamıyor. PolicyKit'i yükleyin veya uygulamayı root ayrıcalıklarıyla başlatın.",
        'admin_unsupported': 'Desteklenmiyor',
        'admin_platform': 'Bu platform desteklenmiyor.',
        'restart_failed': 'Yeniden başlatma başarısız',
        'restarting': '🔄 Yeniden başlatılıyor...',
        'folder_path_empty': 'Klasör yolu boş.',
        'folder_explorer_missing': 'Windows Gezgini bulunamadı.',
        'folder_not_exists': 'Klasör mevcut değil: {folder}',
        'folder_open_error_title': 'Klasör açma hatası',
        'folder_open_error': 'Klasör açılamadı:\n{error}',
    },
}


def _build_menu_text(owner, key, **kwargs):
    language = str(
        getattr(owner, "LANG", "de")
    ).strip().lower()[:2]

    if language == "el":
        language = "gr"

    return _BUILD_MENU_TEXTS.get(
        language, _BUILD_MENU_TEXTS["en"]
    )[key].format(**kwargs)


class PatchManagerInstallationMixin:
    """Patch Manager Installation"""


    def on_s3_repository_changed(self, repo_name):
        try:
            if repo_name not in self.s3_repository_options:
                return

            self.selected_s3_repository = repo_name

            if not isinstance(getattr(self, "current_config", None), dict):
                self.current_config = load_config()

            self.current_config["s3_repository_name"] = repo_name

            success = save_config(
                {"s3_repository_name": repo_name},
                gui_instance=self,
                silent=True
            )

            if not success:
                print("Fehler: S3-Repository konnte nicht gespeichert werden.")

        except Exception as exc:
            import traceback
            print(f"Fehler bei der S3-Git-Auswahl: {exc}")
            traceback.print_exc()

    def start_s3_installation(self):
        s3_texts = TEXTS.get(
            str(getattr(self, "LANG", "en")).lower()[:2],
            TEXTS.get("en", {}),
        )
        repo_name = self.s3_repo_combo.currentText()
        repo_url = self.s3_repo_combo.currentData()

        if not repo_url:
            QMessageBox.warning(
                self,
                s3_texts["s3_dialog_title"],
                s3_texts["s3_select_repository"],
            )
            return

        if (
            self.s3_install_worker is not None
            and self.s3_install_worker.isRunning()
        ):
            QMessageBox.information(
                self,
                s3_texts["s3_dialog_title"],
                s3_texts["s3_already_running"],
            )
            return

        self.selected_s3_repository = repo_name

        try:
            success = save_config(
                {"s3_repository_name": repo_name},
                gui_instance=self,
                silent=True
            )
            if not success:
                raise RuntimeError("S3-Repository konnte nicht gespeichert werden.")
        except Exception as e:
            QMessageBox.warning(
                self,
                s3_texts["s3_config_title"],
                s3_texts["s3_config_save_error"].format(error=str(e)),
            )

        # Build-Log für genau diesen S3-Start vorbereiten. Der S3-Button
        # startet S3InstallWorker (kein externes Terminal über open_terminal);
        # deshalb müssen die vom Worker gesendeten Log-Signale hier in eine
        # Datei geschrieben werden.
        try:
            log_dir = getattr(self, "build_log_dir", None)
            if not log_dir:
                log_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build_logs")
                os.makedirs(log_dir, exist_ok=True)
                self.build_log_dir = log_dir
            else:
                os.makedirs(log_dir, exist_ok=True)
            stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            self.s3_build_log_file = os.path.join(log_dir, f"S3_build_{stamp}.log")
            with open(self.s3_build_log_file, "w", encoding="utf-8") as log_file:
                log_file.write(f"S3 Build-Log gestartet: {datetime.now().isoformat(timespec='seconds')}\n")
                log_file.write(f"Repository: {repo_name}\nURL: {repo_url}\nZielpfad: {self.S3_PATH}\n\n")
            print(f"[BUILD-LOG] S3-Logdatei: {self.s3_build_log_file}")
        except Exception as log_error:
            self.s3_build_log_file = None
            print(f"[BUILD-LOG] S3-Logdatei konnte nicht erstellt werden: {log_error}")

        self.s3_install_worker = S3InstallWorker(
            base_target_dir=self.S3_PATH,
            repo_url=repo_url,
            project_name=repo_name,
            language=getattr(self, "LANG", "en"),
        )

        self.s3_install_worker.finished_signal.connect(
            self.on_s3_install_finished
        )

        self.s3_install_worker.log_signal.connect(
            self.append_s3_install_log
        )

        start_owned(self, self.s3_install_worker)

    def on_s3_install_finished(self, success, message):
        s3_texts = TEXTS.get(
            str(getattr(self, "LANG", "en")).lower()[:2],
            TEXTS.get("en", {}),
        )
        if success:
            QMessageBox.information(
                self,
                s3_texts["s3_success_title"],
                message,
            )
        else:
            QMessageBox.critical(
                self,
                s3_texts["s3_error_title"],
                message,
            )

        self.update_ui_texts()

    def append_s3_install_log(self, message):
        """Zeigt Worker-Meldungen an und schreibt sie in das aktive S3-Log."""
        line = f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] [S3] {message}"
        print(line)
        log_path = getattr(self, "s3_build_log_file", None)
        if log_path:
            try:
                with open(log_path, "a", encoding="utf-8", errors="replace") as log_file:
                    log_file.write(line + "\n")
                    log_file.flush()
            except OSError as log_error:
                print(f"[BUILD-LOG] Schreiben fehlgeschlagen ({log_path}): {log_error}")

    @pyqtSlot(str)
    def _system_check_append_html(self, fragment):
        """Append one worker result to the large info screen on the GUI thread."""
        if not fragment:
            return

        widget = getattr(self, "info_text", None)
        if widget is None:
            return

        buffer = getattr(self, "_system_check_html", None)
        if buffer is None:
            buffer = []
            self._system_check_html = buffer
        buffer.append(fragment)

        # Append only the new fragment. Replacing the complete document with
        # setHtml() for every worker signal can cause later status rows to be
        # lost when fragments contain independent HTML blocks/styles.
        # This slot is invoked in the GUI thread through the queued Qt signal.
        try:
            cursor = widget.textCursor()
            cursor.movePosition(QTextCursor.MoveOperation.End)
            cursor.insertHtml(fragment)
            widget.setTextCursor(cursor)
            widget.ensureCursorVisible()
        except Exception as exc:
            # Safe fallback keeps diagnostics visible if rich-text insertion
            # fails for an unusual fragment.
            print(f"[system-check] HTML-Ausgabe fehlgeschlagen: {exc}")
            widget.append(fragment)

    @pyqtSlot(int, str)
    def _system_check_update_progress(self, value, text):
        """Update the progress bar safely from the GUI thread."""
        pbar = getattr(self, "progress_bar", None)
        if pbar is None:
            return
        value = max(0, min(100, int(value)))
        pbar.setValue(value)
        pbar.setFormat(f"{text}   %p%")

    @pyqtSlot(str)
    def _system_check_append_error(self, message):
        """Display worker errors in the same info screen as the check output."""
        t = TEXTS.get(
            str(getattr(self, "LANG", "en")).lower()[:2],
            TEXTS.get("en", {}),
        )
        safe_message = (str(message).replace("&", "&amp;")
                        .replace("<", "&lt;").replace(">", "&gt;"))
        self._system_check_append_html(
            "<br><div style='text-align:center;color:#FF0000;"
            "font-family:Arial Black;font-size:18pt;'>"
            f"❌ {t['system_check_error']}<br>{safe_message}</div>"
        )
        self._system_check_had_error = True

    def run_full_system_check(self, clear_log=True):
        """
        Startet den Systemcheck ohne die GUI zu blockieren.

        Alle langsamen/blockierenden Operationen laufen im Worker-Thread.
        Die GUI wird ausschließlich über Qt-Signale aktualisiert.
        """

        from PyQt6.QtCore import QThread

        # ------------------------------------------------------------
        # Doppelstart verhindern
        # ------------------------------------------------------------

        if closing(self) or getattr(self, "_checking_active", False):
            return

        self._checking_active = True
        self.is_loading = True

        # ------------------------------------------------------------
        # UI vorbereiten
        # ------------------------------------------------------------

        if hasattr(self, "hide_final_label"):
            try:
                self.hide_final_label()
            except Exception:
                pass
        elif hasattr(self, "final_label"):
            try:
                if self.final_label:
                    self.final_label.hide()
            except Exception:
                pass

        if clear_log and hasattr(self, "log_window"):
            try:
                self.log_window.clear()
            except Exception:
                pass

        widget = getattr(self, "info_text", None)
        pbar = getattr(self, "progress_bar", None)

        if widget is None:
            self.is_loading = False
            self._checking_active = False
            return

        # ------------------------------------------------------------
        # Progressbar
        # ------------------------------------------------------------

        if pbar:

            pbar.setRange(0, 100)
            pbar.setValue(0)
            pbar.setTextVisible(True)

            pbar.setStyleSheet(
                """
                QProgressBar {
                    border: 2px solid #444444;
                    border-radius: 8px;
                    background-color: #0A0A0A;
                    color: black;
                    text-align: center;
                    font-weight: 900;
                    font-size: 20px;
                    min-height: 35px;
                }

                QProgressBar::chunk {
                    background-color: qlineargradient(
                        spread:pad,
                        x1:0,
                        y1:0,
                        x2:1,
                        y2:0,
                        stop:0 #FF00FF,
                        stop:0.5 #00FFFF,
                        stop:1 #39FF14
                    );
                    border-radius: 6px;
                }
                """
            )

            t = TEXTS.get(
                str(getattr(self, "LANG", "en")).lower()[:2],
                TEXTS.get("en", {}),
            )
            pbar.setFormat(
                f"{t['system_check_initializing']}   %p%"
            )
            pbar.show()

        # ------------------------------------------------------------
        # Info-Widget leeren
        # ------------------------------------------------------------

        if clear_log:
            widget.setHtml("")

        # ------------------------------------------------------------
        # HTML-Puffer und Startstatus
        # ------------------------------------------------------------

        self._system_check_html = []
        self._system_check_had_error = False
        self._system_check_append_html(
            "<div style='text-align:center;color:#00ADFF;"
            "font-family:Arial,sans-serif;font-size:16pt;font-weight:bold;'>"
            f"{TEXTS.get(str(getattr(self, 'LANG', 'en')).lower()[:2], TEXTS.get('en', {}))['system_check_running']}</div>"
        )

        # ------------------------------------------------------------
        # Worker / Thread erstellen
        # ------------------------------------------------------------

        self._system_check_thread = QThread(self)
        self._system_check_thread.setObjectName("oscam-system-check")

        # ------------------------------------------------------------
        # Eingestellte Repo-URL aus deiner Anwendung holen
        #
        # Passe die Attributnamen hier nur an, falls deine URL anders
        # gespeichert wird.
        # ------------------------------------------------------------

        repo_url = ""

        possible_repo_attributes = (
            "repo_url",
            "repository_url",
            "github_repo_url",
            "REPO_URL",
            "GITHUB_REPO_URL",
            "repo",
        )

        for attr_name in possible_repo_attributes:

            try:
                value = getattr(
                    self,
                    attr_name,
                    "",
                )

                if isinstance(value, str) and value.strip():
                    repo_url = value.strip()
                    break

            except Exception:
                pass

        # ------------------------------------------------------------
        # Worker
        # ------------------------------------------------------------

        self._system_check_worker = SystemCheckWorker(
            lang=getattr(
                self,
                "LANG",
                "de",
            ),
            repo_url=repo_url,
        )

        self._system_check_worker.moveToThread(
            self._system_check_thread
        )

        # ------------------------------------------------------------
        # Signale
        # ------------------------------------------------------------

        # Connect to QObject slots (rather than local closures) so Qt queues
        # every widget update from the worker thread onto the GUI thread.
        self._system_check_worker.html.connect(self._system_check_append_html)
        self._system_check_worker.progress.connect(self._system_check_update_progress)
        self._system_check_worker.error.connect(self._system_check_append_error)

        self._system_check_thread.finished.connect(
            self._system_check_finished
        )

        # ------------------------------------------------------------
        # Worker nach Beendigung aufräumen
        # ------------------------------------------------------------

        self._system_check_worker.finished.connect(
            self._system_check_thread.quit
        )

        self._system_check_worker.finished.connect(
            self._system_check_worker.deleteLater
        )

        self._system_check_thread.finished.connect(
            self._system_check_thread.deleteLater
        )

        # ------------------------------------------------------------
        # Thread starten
        # ------------------------------------------------------------

        self._system_check_thread.started.connect(
            self._system_check_worker.run
        )
        self._check_audio = clear_log or getattr(self, "_startup_audio", True)
        if clear_log and hasattr(self, "sound_manager"):
            self.sound_manager.check_sound("start")

        self._system_check_thread.start()

    def _system_check_finished(self):
        """
        Wird nach erfolgreichem oder fehlerhaftem Worker-Ende
        im GUI-Thread ausgeführt.
        """
        # Only the native thread's finished signal releases these references.
        self._system_check_thread = None
        self._system_check_worker = None
        if closing(self):
            self._checking_active = self.is_loading = False
            return
        if getattr(self, "_check_audio", True) and hasattr(self, "sound_manager"):
            failed = getattr(self, "_system_check_had_error", False)
            self.sound_manager.check_sound("error" if failed else "success")
        pbar = getattr(
            self,
            "progress_bar",
            None,
        )

        if pbar:
            pbar.setValue(100)

            t = TEXTS.get(
                str(getattr(self, "LANG", "en")).lower()[:2],
                TEXTS.get("en", {}),
            )
            pbar.setFormat(
                f"{t['system_check_completed']}   %p%"
            )

        # ------------------------------------------------------------
        # Status zurücksetzen
        # ------------------------------------------------------------

        self.is_loading = False
        self._checking_active = False

        # ------------------------------------------------------------
        # Vorhandene Update-Prüfung beibehalten
        #
        # Wichtig:
        # Sie läuft jetzt NACH dem Systemcheck.
        # ------------------------------------------------------------

        try:
            self.check_for_update_on_start()
        except Exception as e:
            widget = getattr(
                self,
                "info_text",
                None,
            )

            if widget:
                widget.append(
                    "<br>"
                    "<span style='"
                    "color:#F57A08;"
                    "font-weight:bold;"
                    "'>"
                    f"{TEXTS.get(str(getattr(self, 'LANG', 'en')).lower()[:2], TEXTS.get('en', {}))['update_check_warning']} {e}"
                    "</span>"
                )



    def fix_all_tool_permissions(self, **kwargs):
        """Setzt rekursiv Schreibrechte mit ProgressBar, Sound und Sprachprüfung."""
        import os
        from PyQt6.QtWidgets import QApplication

        # --- START SOUND & SPRACHE ---
        if "safe_play" in globals():
            safe_play("dialog-information.oga")

        # Aktuelle Sprache live ermitteln
        lang = str(getattr(self, "LANG", "de")).lower()[:2]
        t = TEXTS.get(lang, TEXTS.get("en", {}))
        
        base_path = os.path.dirname(os.path.realpath(__file__))
        pbar = getattr(self, "progress_bar", None)

        start_msg = f"{t['permission_fix_start']} {base_path}"
        if hasattr(self, "info_text"):
            self.info_text.append(start_msg)
        QApplication.processEvents()

        # 1. Dateien zählen (mit Ausschluss von .git für Speed & Stabilität)
        all_items = []
        exclude_dirs = {".git", "__pycache__", ".github"}
        
        try:
            for root, dirs, files in os.walk(base_path):
                # Verzeichnisse im Set ausschließen
                dirs[:] = [d for d in dirs if d not in exclude_dirs]
                
                for name in dirs + files:
                    all_items.append(os.path.join(root, name))
                
                QApplication.processEvents() # Verhindert "Keine Rückmeldung"
        except Exception as e:
            if hasattr(self, "info_text"):
                self.info_text.append(f"<span style='color:red'>{t['permission_fix_error']} {e}</span>")

        total = len(all_items)
        if total == 0:
            if pbar: pbar.hide()
            return

        # 2. Rechte setzen
        count = 0
        for path in all_items:
            try:
                # 0o777 für Ordner, 0o666 für Dateien
                os.chmod(path, 0o777 if os.path.isdir(path) else 0o666)
                count += 1
                
                # Progress Update
                if pbar and count % 2 == 0:
                    val = int((count / total) * 100)
                    pbar.setValue(val)
                    msg = t["permission_fix_progress"]
                    pbar.setFormat(f"🔐 {msg} {val}%")
                    QApplication.processEvents() 
            except:
                continue

        # 3. ABSCHLUSS
        if pbar:
            pbar.setValue(100)
            pbar.setFormat(t["permission_fix_completed"])
        
        if "safe_play" in globals():
            safe_play("complete.oga")

        final_msg = t["permission_fix_done"].format(count=count)
        if hasattr(self, "info_text"):
            self.info_text.append(f"<span style='color:#39FF14'><b>{final_msg}</b></span>")
            self.info_text.ensureCursorVisible()

    def check_ncam_updates(self):
        """
        Startet den Update-Check für NCam Bonecrew.
        Arbeitet plattformübergreifend (Linux/Windows) mit NCAM_PATH.
        """
        import os

        # Remote Git-URL (Beispiel)
        ncam_git_url = "https://github.com/speedy005/NCam-speedy_dany"

        # Lokaler Pfad
        local_path = getattr(self, "NCAM_PATH", "/opt/s3_ncam_bonecrew_test")
        if not os.path.exists(local_path):
            print(f"[NCAM] Lokaler Pfad existiert nicht: {local_path}")
            return

        # Worker starten (OSCUpdateWorker plattformunabhängig implementiert)
        self.ncam_update_worker = OSCamUpdateWorker(ncam_git_url, local_path, language=getattr(self, "LANG", "en"))
        self.ncam_update_worker.status_signal.connect(self.on_ncam_update_status)
        start_owned(self, self.ncam_update_worker)

    def on_ncam_update_status(self, update_available, remote_hash):
        """Reagiert auf das Ergebnis des NCam-Update-Checks."""
        from PyQt6.QtWidgets import QPushButton

        btn = getattr(self, "btn_ncam", None)
        if not btn:
            return

        ncam_texts = TEXTS.get(
            str(getattr(self, "LANG", "en")).lower()[:2],
            TEXTS.get("en", {}),
        )

        if update_available:
            print(f"[NCAM] Update verfügbar! Neuer Hash: {remote_hash[:7]}")
            btn.setText(ncam_texts["ncam_update_available"])
            btn.setStyleSheet(
                "background-color: orange; color: black; font-weight: bold; border-radius: 8px;"
            )
        else:
            print("[NCAM] Aktuell.")
            btn.setText(ncam_texts["ncam_up_to_date"])
            btn.setStyleSheet(
                "background-color: #00FF00; color: black; font-weight: bold; border-radius: 8px;"
            )

        # Auch nach einer asynchronen NCam-Statusänderung gilt das ausgewählte
        # Farbschema für alle Buttons; der Status-Text bleibt dabei erhalten.
        try:
            if hasattr(self, "apply_global_button_style"):
                self.apply_global_button_style()
        except Exception as exc:
            print(f"[NCAM] Globales Button-Theme konnte nicht angewendet werden: {exc}")

        # Animation beenden, ohne einen zusätzlichen Ton auszulösen
        def finish_blink():
            if sound_manager:
                sound_manager.revision_timer.stop()

        QTimer.singleShot(2200, finish_blink)


        # Sound erst nach Abschluss der Animation stoppen
        def finish_blink():
            if sound_manager:
                sound_manager.stop_revision_blink_sound()

        QTimer.singleShot(2200, finish_blink)

    def hide_final_label(self):
        """Blendet das finale Status-Label aus."""
        if hasattr(self, "final_label") and self.final_label:
            self.final_label.hide()
            from PyQt6.QtWidgets import QApplication

            QApplication.processEvents()

    def auto_detect_ncam_path(self):
        """Sucht den NCam Bonecrew Pfad automatisch auf Linux & Windows."""
        if hasattr(self, "hide_final_label"):
            self.hide_final_label()

        is_win = platform.system() == "Windows"
        project = "s3_ncam_bonecrew_test"
    
        # Basis-Pfade definieren
        if is_win:
            base_candidates = ["C:\\opt", "D:\\opt", os.path.expanduser("~")]
        else:
            base_candidates = ["/opt", os.path.expanduser("~")]

        search_paths = [os.path.join(b, project) for b in base_candidates]
        search_paths.append(os.path.dirname(os.path.realpath(__file__)))

        # Suche nach der 's3' Datei (mit .exe unter Windows)
        binary = "s3.exe" if is_win else "s3"
    
        for p in search_paths:
            full_binary_path = os.path.normpath(os.path.join(p, binary))
            if os.path.exists(full_binary_path):
                self.NCAM_PATH = os.path.normpath(p)
                print(f"[AUTO-DETECT] NCam gefunden: {self.NCAM_PATH}")
                return True
            
        print("[AUTO-DETECT] NCam konnte nicht gefunden werden.")
        return False

    def auto_detect_s3_path(self):
        """Sucht S3 Installation automatisch auf Linux & Windows."""
        is_win = platform.system() == "Windows"
        binary = "s3.exe" if is_win else "s3"

        # Standard-Installationsorte
        if is_win:
            candidates = ["C:\\s3", "C:\\opt\\s3", os.path.join(os.path.expanduser("~"), "s3")]
        else:
            candidates = ["/opt/s3", "/usr/local/bin", "/usr/bin", os.path.expanduser("~/s3")]

        for c in candidates:
            # 1. Pfad ist ein Ordner, der die Binary enthält
            if os.path.isdir(c) and os.path.exists(os.path.join(c, binary)):
                self.S3_PATH = os.path.normpath(c)
                return True
            # 2. Pfad ist direkt die Binary selbst
            if os.path.isfile(c) and (c.endswith(binary)):
                self.S3_PATH = os.path.normpath(os.path.dirname(c))
                return True

        return False

    def auto_detect_s4_path(self):
        """Sucht SimpleBuild 4 Installation automatisch auf Linux & Windows."""
        is_win = platform.system() == "Windows"
        binary = "s4.exe" if is_win else "s4"

        # Standard-Installationsorte für SimpleBuild 4
        if is_win:
            candidates = [
                "C:\\simplebuild4", 
                "C:\\opt\\simplebuild4", 
                os.path.join(os.path.expanduser("~"), "simplebuild4")
            ]
        else:
            candidates = [
                "/opt/simplebuild4", 
                "/usr/local/bin", 
                "/usr/bin", 
                os.path.expanduser("~/simplebuild4")
            ]

        for c in candidates:
            # 1. Pfad ist ein Ordner, der die Binary enthält
            if os.path.isdir(c) and os.path.exists(os.path.join(c, binary)):
                self.S4_PATH = os.path.normpath(c)
                return True
            # 2. Pfad ist direkt die Binary selbst
            if os.path.isfile(c) and (c.endswith(binary)):
                self.S4_PATH = os.path.normpath(os.path.dirname(c))
                return True

        return False

    def find_existing_path(possible_paths):
        """Prüft eine Liste von Pfaden und gibt den ersten existierenden zurück."""
        import os

        for path in possible_paths:
            try:
                # Prüft, ob der Pfad existiert
                if os.path.exists(path):
                    # Wenn es ein Verzeichnis ist, prüfen ob es Dateien enthält
                    if os.path.isdir(path):
                        if os.listdir(path):
                            return path
                    # Wenn es eine Datei ist, direkt zurückgeben
                    else:
                        return path
            except Exception:
                continue
        return None

    def select_ncam_path_manually(self):
        """Dialog zur manuellen Auswahl des NCam Bonecrew Pfads."""
        from PyQt6.QtWidgets import QFileDialog, QMessageBox
        import os, platform

        t = TEXTS.get(
            str(getattr(self, "LANG", "en")).lower()[:2],
            TEXTS.get("en", {}),
        )

        is_win = platform.system() == "Windows"
        default_start = "C:\\opt\\ncam" if is_win else "/opt/s3_ncam_bonecrew"
        start_path = getattr(self, "NCAM_PATH", default_start)
        
        chosen_dir = QFileDialog.getExistingDirectory(self, t["ncam_manual_hint"], start_path)
        if not chosen_dir:
            return

        chosen_dir = os.path.normpath(chosen_dir)
        sub_folder = "s3_ncam_bonecrew"

        # KORREKTUR: Flexibler Check für Windows (s3 und s3.exe abdecken)
        possible_exes = ["s3", "s3.exe"] if is_win else ["s3"]
        exists = False

        for exe in possible_exes:
            path_direct = os.path.join(chosen_dir, exe)
            path_sub = os.path.join(chosen_dir, sub_folder, exe)

            if os.path.exists(path_direct) or os.path.exists(path_sub):
                # Wenn der User den Basis-Ordner gewählt hat, hängen wir den Unterordner an
                if os.path.exists(path_sub) and not chosen_dir.lower().endswith(sub_folder.lower()):
                    chosen_dir = os.path.join(chosen_dir, sub_folder)
                exists = True
                break

        if exists:
            self.NCAM_PATH = os.path.normpath(chosen_dir)
            save_config({"ncam_custom_path": self.NCAM_PATH}, gui_instance=self)
            
            if hasattr(self, "update_ui_texts"):
                self.update_ui_texts()
                
            QMessageBox.information(self, t["ncam_manual_success_title"], f"{t['ncam_manual_ok']}:\n{self.NCAM_PATH}")
        else:
            QMessageBox.warning(self, t["ncam_manual_error_title"], t["ncam_manual_error"])

    def start_ncam_install(self):
        """Startet die NCam Installation."""
        from PyQt6.QtWidgets import QFileDialog
        import os, platform
        
        if hasattr(self, "hide_final_label"):
            self.hide_final_label()

        ncam_texts = TEXTS.get(str(getattr(self, "LANG", "en")).lower()[:2], TEXTS.get("en", {}))
        default_start = "C:\\" if platform.system() == "Windows" else "/opt"
        start_path = getattr(self, "NCAM_PATH", default_start)

        chosen_dir = QFileDialog.getExistingDirectory(
            self, 
            ncam_texts["ncam_install_folder_hint"],
            start_path
        )

        if not chosen_dir:
            return 

        self.NCAM_PATH = os.path.normpath(chosen_dir)
    
        try:
            os.makedirs(self.NCAM_PATH, exist_ok=True)
            self.btn_ncam.setEnabled(False)
            self.btn_ncam.setText(ncam_texts["ncam_busy"])

            # Nutzt den dedizierten NCam-Worker
            self.ncam_worker = NcamBonecrewInstallWorker(self.NCAM_PATH, language=getattr(self, "LANG", "en"))
            self.ncam_worker.finished_signal.connect(self.on_ncam_finished)
            start_owned(self, self.ncam_worker)
        except Exception as e:
            self.on_ncam_finished(False, ncam_texts["ncam_folder_error"].format(error=str(e)))

    def on_ncam_finished(self, success, message):
        """Nach Abschluss des Workers für NCam."""
        import os
        from PyQt6.QtWidgets import QMessageBox

        ncam_texts = TEXTS.get(str(getattr(self, "LANG", "en")).lower()[:2], TEXTS.get("en", {}))
        self.btn_ncam.setEnabled(True)

        if success:
            # 1. Pfad-Logik: Der Worker nutzt jetzt "s3_ncam_bonecrew"
            sub_folder = "s3_ncam_bonecrew"
            
            # Wir prüfen, ob der aktuelle NCAM_PATH den Unterordner bereits enthält
            current_base = getattr(self, "NCAM_PATH", "")
            if not current_base.lower().endswith(sub_folder.lower()):
                new_path = os.path.normpath(os.path.join(current_base, sub_folder))
            else:
                new_path = os.path.normpath(current_base)

            # 2. Instanz-Variable und Config permanent aktualisieren
            self.NCAM_PATH = new_path
            # Speichert den Pfad in der json, damit er beim nächsten Start direkt da ist
            save_config({"ncam_custom_path": self.NCAM_PATH}, gui_instance=self)

            # 3. Visuelles Feedback bei Erfolg
            self.btn_ncam.setStyleSheet(
                """
                QPushButton {
                    background-color: green;
                    color: white;
                    font-weight: bold;
                    border-radius: 5px;
                    text-align: center;
                }
                """
            )
            self.btn_ncam.setText(ncam_texts["ncam_done"])

            # UI-Texte aktualisieren, falls die Funktion existiert
            if hasattr(self, "update_ui_texts"):
                self.update_ui_texts()

            QMessageBox.information(
                self,
                ncam_texts["ncam_dialog_title"],
                f"{message}\n\n{ncam_texts[chr(110)+chr(99)+chr(97)+chr(109)+chr(95)+chr(112)+chr(97)+chr(116)+chr(104)+chr(95)+chr(108)+chr(97)+chr(98)+chr(101)+chr(108)]}: {self.NCAM_PATH}"
            )
        else:
            # Fehler-Zustand: Roter Button
            self.btn_ncam.setStyleSheet(
                """
                QPushButton {
                    background-color: #e74c3c;
                    color: white;
                    font-weight: bold;
                    border-radius: 5px;
                    text-align: center;
                }
                """
            )
            self.btn_ncam.setText(ncam_texts["ncam_error_status"])

            QMessageBox.critical(
                self,
                ncam_texts["ncam_dialog_title"],
                message
            )

            # Standard-Buttontext wiederherstellen
            if hasattr(self, "update_ui_texts"):
                self.update_ui_texts()

    def select_s4_path_manually(self, pos=None):
        """
        Dialog zur manuellen Auswahl des SimpleBuild 4 Pfads.
        Validiert flexibel auf 'simplebuild' und setzt den Pfad direkt auf den Zielordner.
        """
        from PyQt6.QtWidgets import QFileDialog, QMessageBox
        import os, platform

        t = TEXTS.get(str(getattr(self, "LANG", "en")).lower()[:2], TEXTS.get("en", {}))

        is_win = platform.system() == "Windows"

        # Startpfad ermitteln (Fallback auf sinnvollen OS-Standard)
        default_start = "C:\\opt" if is_win else "/opt"
        start_path = getattr(self, "S4_PATH", default_start)
        if not os.path.exists(start_path):
            start_path = os.path.expanduser("~")

        chosen_dir = QFileDialog.getExistingDirectory(self, t["s4_browse_hint"], start_path)

        if not chosen_dir:
            return  # Abbruch durch den Nutzer

        chosen_dir = os.path.normpath(chosen_dir)
        sub_folder = "simplebuild4"
        possible_exes = ["simplebuild", "simplebuild.exe", "s4", "s4.exe"]
        
        final_path = None

        # Schleife prüft beide Ebenen separat
        for exe in possible_exes:
            path_direct = os.path.join(chosen_dir, exe)
            path_sub = os.path.join(chosen_dir, sub_folder, exe)
            
            # Fall A: User steht direkt im Ordner 'simplebuild4'
            if os.path.exists(path_direct):
                final_path = chosen_dir
                break
            # Fall B: User hat den übergeordneten Ordner gewählt
            elif os.path.exists(path_sub):
                final_path = os.path.join(chosen_dir, sub_folder)
                break

        if final_path:
            # Wir erzwingen, dass der Pfad sauber im Speicher landet
            self.S4_PATH = os.path.normpath(final_path)
            
            # Zentrales Speichern in der Config
            if "save_config" in globals():
                save_config({"s4_custom_path": self.S4_PATH}, gui_instance=self, silent=True)
                
            # UI direkt aktualisieren, damit der Button sofort grün wird ("S4 OK")
            if hasattr(self, "update_ui_texts"):
                self.update_ui_texts()
                
            QMessageBox.information(self, "OK", f"{t['ok']}:\n{self.S4_PATH}")
        else:
            QMessageBox.warning(self, t["s4_path_error_title"], t["s4_path_error_message"])

    def start_s4_install(self):
        """Startet die SimpleBuild 4 Installation über Worker, Pfad wählbar und OS-optimiert."""
        import os, platform
        from PyQt6.QtWidgets import QFileDialog, QMessageBox, QInputDialog

        if hasattr(self, "hide_final_label"):
            self.hide_final_label()

        s4_texts = TEXTS.get(str(getattr(self, "LANG", "en")).lower()[:2], TEXTS.get("en", {}))
        is_win = platform.system() == "Windows"

        # 1. Intelligenten Startpfad für den Dialog wählen
        # Falls S4_PATH noch nicht gesetzt ist, nehmen wir einen sinnvollen Standard
        default_base = "C:\\opt" if is_win else "/opt"
        start_path = getattr(self, "S4_PATH", os.path.expanduser("~"))
    
        # Falls der aktuelle Pfad nicht existiert, nimm die Basis
        if not os.path.exists(start_path):
            start_path = default_base if os.path.exists(default_base) else os.path.expanduser("~")

        chosen_dir = QFileDialog.getExistingDirectory(
            self,
            s4_texts["s4_install_folder_hint"],
            start_path,
        )

        if not chosen_dir:
            return  # Abbruch durch Nutzer

        # --- WINDOWS & VM FIX: Pfad normalisieren ---
        # Macht aus / und \ den jeweils richtigen Trenner für das OS
        self.S4_PATH = os.path.normpath(chosen_dir)

        try:
            # Ordner erstellen (Dank deines Admin-Elevators klappt das auch auf C:\)
            os.makedirs(self.S4_PATH, exist_ok=True)
        
            # Test-Schreibzugriff (nur um sicherzugehen)
            test_file = os.path.join(self.S4_PATH, ".permissions_test")
            with open(test_file, "w") as f:
                f.write("test")
            os.remove(test_file)

        except Exception as e:
            QMessageBox.critical(
                self,
                s4_texts["s4_write_error_title"],
                s4_texts["s4_write_error_message"].format(error=str(e))
            )
            return

        # 🚨 FIX: Den neu gewählten Pfad sofort dauerhaft in der config.json sichern 🚨
        if "save_config" in globals():
            save_config({"s4_custom_path": self.S4_PATH}, gui_instance=self, silent=True)

        # 2. UI Feedback mit korrekter deutscher Übersetzung
        self.btn_s4.setEnabled(False)
        busy_text = TEXTS.get(str(getattr(self, "LANG", "en")).lower()[:2], TEXTS.get("en", {}))["s4_installing"]
        self.btn_s4.setText(busy_text)
    
        if hasattr(self, "log"): # Falls deine GUI eine Log-Funktion hat
           self.log("s4_patch_create_clone_start", "info") 

        # 3. Worker starten
        self.s4_worker = S4InstallWorker(self.S4_PATH, language=getattr(self, "LANG", "en"))
        self.s4_worker.finished_signal.connect(self.on_s4_finished)
        start_owned(self, self.s4_worker)

    def on_s4_finished(self, success, message):
        """Nach Abschluss des Workers für SimpleBuild 4."""
        import os
        from PyQt6.QtWidgets import QMessageBox

        s4_texts = TEXTS.get(str(getattr(self, "LANG", "en")).lower()[:2], TEXTS.get("en", {}))
        self.btn_s4.setEnabled(True)

        if success:
            # 1. Pfad-Logik: Der Worker hat den spezifischen Unterordner erstellt
            sub_folder = "simplebuild4"
            
            # Wir prüfen, ob der aktuelle S4_PATH den Unterordner bereits enthält
            current_base = getattr(self, "S4_PATH", "")
            if not current_base.lower().endswith(sub_folder.lower()):
                new_path = os.path.normpath(os.path.join(current_base, sub_folder))
            else:
                new_path = os.path.normpath(current_base)

            # 2. Instanz-Variable und Config permanent aktualisieren
            self.S4_PATH = new_path
            # Speichert den Pfad in der json, damit er beim nächsten Start direkt da ist
            if "save_config" in globals():
                save_config({"s4_custom_path": self.S4_PATH}, gui_instance=self, silent=True)
            
            # 3. Visuelles Feedback über die zentrale UI-Logik steuern
            # Das sorgt für den korrekten "S4 OK" Text und das perfekte grüne Design
            if hasattr(self, "update_ui_texts"):
                self.update_ui_texts()

            QMessageBox.information(
                self, 
                s4_texts["s4_dialog_title"], 
                f"{message}\n\n{s4_texts[chr(115)+chr(52)+chr(95)+chr(112)+chr(97)+chr(116)+chr(104)+chr(95)+chr(108)+chr(97)+chr(98)+chr(101)+chr(108)]}: {self.S4_PATH}"
            )
        else:
            # Fehler-Zustand: Wir updaten das UI, damit der Button orange bleibt (bereit für neuen Versuch)
            if hasattr(self, "update_ui_texts"):
                self.update_ui_texts()
                
            QMessageBox.critical(
                self, 
                s4_texts["s4_dialog_title"], 
                message
            )

    def select_s3_path_manually(self):
        """Dialog zur manuellen Auswahl des S3-Pfads."""
        from PyQt6.QtWidgets import QFileDialog, QMessageBox
        import os
        import platform
        import traceback

        from translations import TEXTS
        t = TEXTS.get(str(getattr(self, "LANG", "de")).lower()[:2], TEXTS["en"])

        hint = t["s3_path_hint"]
        ok_text = t["s3_path_set"]
        err_title = t["s3_path_error_title"]
        err_msg = t["s3_path_not_found"]

        is_win = platform.system() == "Windows"
        default_start = "C:\\s3" if is_win else "/opt/s3"
        start_path = getattr(self, "S3_PATH", default_start)

        if not os.path.exists(start_path):
            start_path = os.path.expanduser("~")

        chosen_dir = QFileDialog.getExistingDirectory(
            self, hint, start_path
        )

        if not chosen_dir:
            return

        chosen_dir = os.path.normpath(chosen_dir)

        # Ausführbare Datei direkt oder im Unterordner s3 suchen
        found_path = None

        for exe in ("s3.exe", "s3"):
            direct = os.path.join(chosen_dir, exe)
            sub = os.path.join(chosen_dir, "s3", exe)

            if os.path.isfile(direct):
                found_path = chosen_dir
                break

            if os.path.isfile(sub):
                found_path = os.path.join(chosen_dir, "s3")
                break

        if found_path is None:
            QMessageBox.warning(self, err_title, err_msg)
            return

        old_path = getattr(self, "S3_PATH", default_start)
        self.S3_PATH = os.path.normpath(found_path)

        try:
            # Nur den Pfad speichern; keine unnötigen UI-Effekte auslösen.
            success = save_config(
                {"s3_custom_path": self.S3_PATH},
                gui_instance=None,
                silent=True
            )

            if not success:
                self.S3_PATH = old_path
                QMessageBox.critical(
                    self,
                    err_title,
                    t["s3_path_save_error"]
                )
                return

            # Die gespeicherte Konfiguration mit der GUI synchronisieren.
            if not isinstance(getattr(self, "current_config", None), dict):
                self.current_config = {}

            self.current_config["s3_custom_path"] = self.S3_PATH

            if hasattr(self, "update_ui_texts"):
                self.update_ui_texts()

            QMessageBox.information(
                self, "OK", f"{ok_text}:\n{self.S3_PATH}"
            )

        except Exception as exc:
            traceback.print_exc()

            QMessageBox.critical(
                self,
                err_title,
                f"{t['s3_path_set_error']}:\n{exc}"
            )

    def start_s3_install(self):
        """Startet die S3 Installation über Worker, Pfad wählbar und OS-optimiert."""
        import os, platform
        from PyQt6.QtWidgets import QFileDialog, QMessageBox, QInputDialog

        if hasattr(self, "hide_final_label"):
            self.hide_final_label()

        from translations import TEXTS
        t = TEXTS.get(str(getattr(self, "LANG", "de")).lower()[:2], TEXTS["en"])
        is_win = platform.system() == "Windows"

        # 1. Intelligenten Startpfad für den Dialog wählen
        # Falls S3_PATH noch nicht gesetzt ist, nehmen wir einen sinnvollen Standard
        default_base = "C:\\opt" if is_win else "/opt"
        start_path = getattr(self, "S3_PATH", os.path.expanduser("~"))
    
        # Falls der aktuelle Pfad nicht existiert, nimm die Basis
        if not os.path.exists(start_path):
            start_path = default_base if os.path.exists(default_base) else os.path.expanduser("~")

        chosen_dir = QFileDialog.getExistingDirectory(
            self,
            t["s3_install_folder_hint"],
            start_path,
        )

        if not chosen_dir:
            return  # Abbruch durch Nutzer

        # Nicht den Repository-Unterordner "support" als Installationsbasis
        # verwenden. Wenn .../s3/support gewählt wurde, auf .../s3 gehen;
        # andernfalls den Ordner oberhalb von support als Basis nehmen.
        chosen_path = os.path.normpath(chosen_dir)
        if os.path.basename(chosen_path).lower() == "support":
            parent_path = os.path.dirname(chosen_path)
            if os.path.basename(parent_path).lower() == "s3":
                chosen_path = parent_path
            else:
                chosen_path = os.path.dirname(chosen_path)

        # S3_PATH bezeichnet den gemeinsamen Basisordner; der Worker legt
        # das Repository direkt in <Basisordner>/s3 ab.
        self.S3_PATH = os.path.normpath(chosen_path)

        try:
            # Ordner erstellen (Dank deines Admin-Elevators klappt das auch auf C:\)
            os.makedirs(self.S3_PATH, exist_ok=True)
        
            # Test-Schreibzugriff (nur um sicherzugehen)
            test_file = os.path.join(self.S3_PATH, ".permissions_test")
            with open(test_file, "w") as f:
                f.write("test")
            os.remove(test_file)

        except Exception as e:
            QMessageBox.critical(
                self,
                t["s3_write_error_title"],
                t["s3_write_error"].format(error=str(e))
            )
            return

        # 2. UI Feedback
        self.btn_s3.setEnabled(False)
        # Nutze ein Icon oder Text-Update
        busy_text = t["s3_busy"]
        self.btn_s3.setText(busy_text)
    
        if hasattr(self, "log"): # Falls deine GUI eine Log-Funktion hat
            self.log("patch_create_clone_start", "info") 

        # 3. Worker starten
        # WICHTIG: Der S3InstallWorker muss intern os.path.join nutzen!
        # Repository auswählen
        repositories = list(S3InstallWorker.REPOSITORIES.keys())

        selected_repo, ok = QInputDialog.getItem(
            self,
            t["s3_repo_title"],
            t["s3_repo_prompt"],
            repositories,
            0,
            False,
        )

        if not ok or not selected_repo:
            self.btn_s3.setEnabled(True)
            self.update_ui_texts()
            return

        # Ausgewählte Repository-URL ermitteln
        repo_url = S3InstallWorker.REPOSITORIES[selected_repo]

        # Build-Logging am tatsächlich verwendeten S3-Button aktivieren.
        # Der Button ist mit start_s3_install() verbunden (nicht mit
        # start_s3_installation()). Deshalb muss das Log hier angelegt werden.
        from datetime import datetime
        try:
            log_dir = getattr(self, "build_log_dir", None)
            if not log_dir:
                log_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build_logs")
                self.build_log_dir = log_dir
            os.makedirs(log_dir, exist_ok=True)
            stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            self.s3_build_log_file = os.path.join(log_dir, f"S3_build_{stamp}.log")
            with open(self.s3_build_log_file, "w", encoding="utf-8") as log_file:
                log_file.write(f"S3 Build-Log gestartet: {datetime.now().isoformat(timespec='seconds')}\n")
                log_file.write(f"Repository: {selected_repo}\nURL: {repo_url}\nZielpfad: {self.S3_PATH}\n")
                log_file.write("Status: S3-Worker wurde angefordert.\n\n")
            print(f"[BUILD-LOG] S3-Logdatei: {self.s3_build_log_file}")
        except Exception as log_error:
            self.s3_build_log_file = None
            print(f"[BUILD-LOG] S3-Logdatei konnte nicht erstellt werden: {log_error}")

        # Worker mit dem ausgewählten Repository starten
        self.s3_worker = S3InstallWorker(
            base_target_dir=self.S3_PATH,
            repo_url=repo_url,
            project_name=selected_repo,
            sub_folder="s3",
            parent=self,
            language=getattr(self, "LANG", "en"),
        )

        self.s3_worker.finished_signal.connect(self.on_s3_finished)
        # Falls der Worker Logmeldungen bereitstellt, dauerhaft in dieselbe
        # Datei schreiben. Nicht jeder Worker besitzt dieses Signal.
        if hasattr(self.s3_worker, "log_signal"):
            self.s3_worker.log_signal.connect(self.append_s3_install_log)
        start_owned(self, self.s3_worker)

    def on_s3_finished(self, success, message):
        """Nach Abschluss des Workers für S3."""
        from PyQt6.QtWidgets import QMessageBox

        is_de = getattr(self, "LANG", "de") == "de"
        log_path = getattr(self, "s3_build_log_file", None)
        if log_path:
            try:
                with open(log_path, "a", encoding="utf-8") as log_file:
                    log_file.write(f"\n[{datetime.now().isoformat(timespec='seconds')}] Ergebnis: {'ERFOLG' if success else 'FEHLER'}\n")
                    log_file.write(str(message) + "\n")
            except OSError as log_error:
                print(f"[BUILD-LOG] Abschluss konnte nicht geschrieben werden: {log_error}")
        self.btn_s3.setEnabled(True)

        # Visuelles Feedback über die zentrale UI-Logik steuern.
        # Das sucht nach der s3 Binary und setzt das perfekte grüne oder orange Design auf.
        if hasattr(self, "update_ui_texts"):
            self.update_ui_texts()

        if success:
            QMessageBox.information(
                self, 
                TEXTS.get(str(getattr(self, "LANG", "en")).lower()[:2], TEXTS.get("en", {})).get("s3_worker_dialog_title", "S3 Installation"), 
                message
            )
        else:
            QMessageBox.critical(
                self, 
                TEXTS.get(str(getattr(self, "LANG", "en")).lower()[:2], TEXTS.get("en", {})).get("s3_worker_dialog_title", "S3 Installation"), 
                message
            )


        from PyQt6.QtCore import QTimer

    def check_git_installed():
        """Prüft, ob Git im System-Pfad verfügbar ist."""
        git_path = shutil.which("git")
        if git_path:
            print(f"[SYSTEM] Git gefunden: {git_path}")
            return True
        else:
            print("[!] FEHLER: Git ist nicht installiert oder nicht im PATH.")
            return False

    def open_custom_folder(self, path):
        """Öffnet Ordner mit Regenbogen-Progress und Sound beim Start & Ende."""

        # --- Final Label ausblenden ---
        if hasattr(self, "hide_final_label"):
            self.hide_final_label()
        elif hasattr(self, "final_label") and self.final_label:
            self.final_label.hide()
        import os, platform, subprocess
        from PyQt6.QtWidgets import QApplication
        from PyQt6.QtCore import QTimer

        # --- 1. SOUND BEIM ÖFFNEN (Start) ---
        if "safe_play" in globals():
            safe_play("service-login.oga")

        # Setup & Sprach-Check
        pbar = getattr(self, "progress_bar", None)
        lang = str(getattr(self, "LANG", "de")).lower()[:2]
        is_de = lang == "de"

        T_OPEN = _build_menu_text(self, 'folder_opening')
        T_DONE = _build_menu_text(self, 'folder_opened')

        if pbar:
            # REGENBOGEN-PROGRESS Setup
            rainbow = (
                "qlineargradient(x1:0, y1:0, x2:1, y2:0, "
                "stop:0.0 #FF0000, stop:0.2 #FF7F00, stop:0.4 #FFFF00, "
                "stop:0.6 #00FF00, stop:0.8 #0000FF, stop:1.0 #8B00FF);"
            )
            pbar.setStyleSheet(
                f"""
                QProgressBar {{
                    text-align: center; font-weight: 700; border: 2px solid #222;
                    border-radius: 6px; background-color: #111; color: black; font-size: 15pt;
                }}
                QProgressBar::chunk {{ background-color: {rainbow}; border-radius: 4px; }}
            """
            )
            pbar.setFormat(f"📂 {T_OPEN} %p%")
            pbar.setValue(20)
            pbar.show()
            QApplication.processEvents()

        # 2. Ordner-Logik: Windows und WSL unterstützen
        try:
            import shutil
            raw_path = os.path.expanduser(str(path or '').strip())
            if not raw_path:
                raise ValueError(_build_menu_text(self, 'folder_path_empty'))
            is_windows_path = len(raw_path) >= 3 and raw_path[1] == ':' and (raw_path[2] in ('\\', '/')) or raw_path.startswith('\\\\')
            is_wsl = platform.system() == 'Linux' and ('microsoft' in platform.release().lower() or 'WSL_DISTRO_NAME' in os.environ)
            if is_wsl:
                explorer = shutil.which('explorer.exe') or '/mnt/c/Windows/explorer.exe'
                if not os.path.isfile(explorer):
                    raise FileNotFoundError(_build_menu_text(self, 'folder_explorer_missing'))
                if is_windows_path:
                    result = subprocess.run(['wslpath', '-u', raw_path], capture_output=True, text=True, check=True)
                    linux_path = result.stdout.strip()
                else:
                    linux_path = os.path.abspath(raw_path)
                if not os.path.isdir(linux_path):
                    raise FileNotFoundError(_build_menu_text(self, 'folder_not_exists', folder=linux_path))
                result = subprocess.run(['wslpath', '-w', linux_path], capture_output=True, text=True, check=True)
                windows_path = result.stdout.strip()
                subprocess.Popen([explorer, windows_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            else:
                folder = os.path.abspath(raw_path)
                if not os.path.isdir(folder):
                    raise FileNotFoundError(_build_menu_text(self, 'folder_not_exists', folder=folder))
                if platform.system() == 'Windows':
                    os.startfile(folder)
                elif platform.system() == 'Linux':
                    subprocess.Popen(['xdg-open', folder])
                else:
                    subprocess.Popen(['open', folder])
            if pbar:
                pbar.setValue(100)
        except Exception as exc:
            QMessageBox.warning(self, _build_menu_text(self, 'folder_open_error_title'), _build_menu_text(self, 'folder_open_error', error=str(exc)))
            if 'safe_play' in globals():
                safe_play('dialog-error.oga')
            if pbar:
                pbar.setValue(0)
        else:
            if 'safe_play' in globals():
                safe_play('complete.oga')
            if pbar:
                pbar.setValue(100)
                pbar.setFormat(f'✅ {T_DONE} 100%')

        # 3. AUTO-RESET (3 Sekunden) -> Zurück zu Orange/Gold
        if pbar:

            def restore_pbar():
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

            QTimer.singleShot(3000, restore_pbar)

    def start_s3_menu(self):
        """Startet das gewählte S3-Menü unter Windows/WSL2 oder Linux."""

        if hasattr(self, "hide_final_label"):
            self.hide_final_label()
        elif hasattr(self, "final_label") and self.final_label:
            self.final_label.hide()

        import os
        import shutil
        import platform

        s3_exec = None
        is_de = getattr(self, "LANG", "de") == "de"
        is_win = platform.system() == "Windows"

        # ---------------------------------------------------------
        # WINDOWS: Variante auswählen und über WSL2 starten
        # ---------------------------------------------------------
        
        if is_win:
            from PyQt6.QtWidgets import QApplication, QMessageBox
            from windows_msys2_setup import prepare_tool, launch_tool_menu

            # Aktuelle Sprache sicher aus TEXTS laden
            lang = str(getattr(self, "LANG", "de")).lower()[:2]
            T = TEXTS.get(lang, TEXTS.get("de", {}))

            choice = QMessageBox(self)
            choice.setWindowTitle(
                T.get("s3_choice_title", "S3 Simplebuild auswählen")
            )
            choice.setText(
                T.get(
                    "s3_choice_text",
                    "Welches S3-Menü möchtest du starten?",
                )
            )
            choice.setInformativeText(
                T.get(
                    "s3_choice_info",
                    "Gorgone verwendet den Ordner 's3'.\n"
                    "Speedy005 verwendet den Ordner 's3_speedy005'.",
                )
            )

            gorgone_btn = choice.addButton(
                T.get("s3_choice_gorgone", "S3 Gorgone"),
                QMessageBox.ButtonRole.AcceptRole,
            )
            speedy_btn = choice.addButton(
                T.get("s3_choice_speedy005", "S3 Speedy005"),
                QMessageBox.ButtonRole.ActionRole,
            )
            choice.addButton(
                T.get("button_cancel", "Abbrechen"),
                QMessageBox.ButtonRole.RejectRole,
            )

            choice.exec()
            selected = choice.clickedButton()

            if selected not in (gorgone_btn, speedy_btn):
                return


            try:
                def _setup_log(line):
                    if hasattr(self, "info_text") and self.info_text:
                        safe_line = (
                            str(line)
                            .replace("&", "&amp;")
                            .replace("<", "&lt;")
                            .replace(">", "&gt;")
                        )
                        self.info_text.append(safe_line)
                    QApplication.processEvents()

                # Fester Projektpfad: nicht aus S3_PATH ableiten,
                # weil dieser Pfad aus der alten Konfiguration stammen kann.
                project_dir = os.path.dirname(os.path.abspath(__file__))

                if selected is gorgone_btn:
                    tool_name = "s3"
                    folder_name = "s3"
                else:
                    tool_name = "s3_speedy005"
                    folder_name = "s3_speedy005"

                variant_path = os.path.join(project_dir, folder_name)

                _setup_log(_build_menu_text(self, 's3_variant', tool=tool_name))
                _setup_log(_build_menu_text(self, 'target', path=variant_path))

                # Vorhandenes Ziel niemals automatisch umbenennen,
                # löschen oder auf ein anderes Repository umstellen.
                s3_path = str(
                    prepare_tool(
                        tool_name,
                        variant_path,
                        log=_setup_log,
                     language=getattr(self, 'LANG', 'de'))
                )

                self.S3_PATH = s3_path

                if not isinstance(
                    getattr(self, "current_config", None), dict
                ):
                    self.current_config = {}

                self.current_config["s3_custom_path"] = s3_path

                if "save_config" in globals():
                    save_config(
                        {"s3_custom_path": s3_path},
                        gui_instance=self,
                        silent=True,
                    )

                launch_tool_menu(
                    tool_name,
                    s3_path,
                    log=_setup_log,
                 language=getattr(self, 'LANG', 'de'))
                return

            except Exception as exc:
                QMessageBox.critical(
                    self,
                    "S3 / WSL2",
                    _build_menu_text(self, 's3_wsl_error', error=str(exc)),
                )
                return

        # ---------------------------------------------------------
        # LINUX: Auswahl zwischen Gorgone und Speedy005
        from PyQt6.QtWidgets import QMessageBox

        lang = str(getattr(self, "LANG", "de")).lower()[:2]
        T = TEXTS.get(lang, TEXTS.get("de", {}))

        choice = QMessageBox(self)
        choice.setWindowTitle(
            T.get("s3_choice_title", "S3 Simplebuild auswählen")
        )
        choice.setText(
            T.get("s3_choice_text", "Welches S3-Menü möchtest du starten?")
        )
        choice.setInformativeText(
            T.get(
                "s3_choice_info",
                "Gorgone verwendet den Ordner 's3'.\n"
                "Speedy005 verwendet den Ordner 's3_speedy005'."
            )
        )

        gorgone_btn = choice.addButton(
            T.get("s3_choice_gorgone", "S3 Gorgone"),
            QMessageBox.ButtonRole.AcceptRole
        )
        speedy_btn = choice.addButton(
            T.get("s3_choice_speedy005", "S3 Speedy005"),
            QMessageBox.ButtonRole.ActionRole
        )
        choice.addButton(
            T.get("button_cancel", "Abbrechen"),
            QMessageBox.ButtonRole.RejectRole
        )

        choice.exec()
        selected = choice.clickedButton()

        if selected not in (gorgone_btn, speedy_btn):
            return

        if selected is gorgone_btn:
            s3_path = "/opt/s3_neu"
            variant_name = "S3 Gorgone"
        else:
            s3_path = "/opt/s3_speedy005"
            variant_name = "S3 Speedy005"

        s3_exec = os.path.join(s3_path, "s3")

        if not os.path.isfile(s3_exec) or not os.access(s3_exec, os.X_OK):
            QMessageBox.warning(
                self,
                "S3 Simplebuild",
                _build_menu_text(self, 's3_executable', variant=variant_name, path=s3_exec)
            )
            return

        old_path = getattr(self, "S3_PATH", "/opt/s3")

        success = save_config(
            {"s3_custom_path": s3_path},
            gui_instance=None,
            silent=True
        )

        if not success:
            QMessageBox.warning(
                self,
                "S3 Simplebuild",
                _build_menu_text(self, 's3_save_error')
            )
            return

        self.S3_PATH = s3_path

        if not isinstance(getattr(self, "current_config", None), dict):
            self.current_config = {}

        self.current_config["s3_custom_path"] = s3_path

        if hasattr(self, "append_info"):
            self.append_info(f"{variant_name}: {s3_exec}")

        self.open_terminal(s3_path=s3_exec, use_sudo=True)

    def start_s4_menu(self):
        """Startet SimpleBuild 4 unter Windows in WSL2 und unter Linux nativ."""

        # --- Final Label ausblenden ---
        if hasattr(self, "hide_final_label"):
            self.hide_final_label()
        elif hasattr(self, "final_label") and self.final_label:
            self.final_label.hide()
        
        import os, shutil, platform, subprocess

        s4_exec = None
        is_de = getattr(self, "LANG", "de") == "de"
        is_win = platform.system() == "Windows"

        # 1. Basis-Pfad holen für S4
        default_start = "C:\\opt\\simplebuild4" if is_win else "/opt/simplebuild4"
        s4_path = getattr(self, "S4_PATH", default_start)
        if is_win:
            try:
                from windows_msys2_setup import prepare_tool
                from PyQt6.QtWidgets import QApplication, QMessageBox
                def _setup_log(line):
                    if hasattr(self, "info_text") and self.info_text:
                        self.info_text.append(str(line).replace("&", "&amp;").replace("<", "&lt;"))
                    QApplication.processEvents()
                s4_path = str(prepare_tool("s4", s4_path, log=_setup_log, language=getattr(self, 'LANG', 'de')))
                self.S4_PATH = s4_path
                if "save_config" in globals():
                    save_config({"s4_custom_path": self.S4_PATH}, gui_instance=self, silent=True)
                from windows_msys2_setup import launch_tool_menu
                launch_tool_menu("s4", s4_path, log=_setup_log, language=getattr(self, 'LANG', 'de'))
                return
            except Exception as exc:
                from translations import TEXTS
                t = TEXTS.get(str(getattr(self, "LANG", "de")).lower()[:2], TEXTS["en"])
                QMessageBox.critical(
                    self,
                    t["s4_wsl2_error_title"],
                    t["s4_wsl2_error"].format(error=str(exc))
                )
                return
        sub_folder = "simplebuild4"

        # Mögliche Dateinamen für das S4 Skript
        possible_names = ["simplebuild", "simplebuild.exe", "s4", "s4.exe"]
        possible_paths = []

        # Suchliste aufbauen
        for name in possible_names:
            possible_paths.append(os.path.join(s4_path, name))
            possible_paths.append(os.path.join(s4_path, sub_folder, name))

        # System-Fallbacks
        if is_win:
            possible_paths.extend([
                "C:\\opt\\simplebuild4\\simplebuild",
                "C:\\opt\\simplebuild4\\simplebuild.exe",
                "C:\\s4\\simplebuild",
                "C:\\s4\\simplebuild.exe",
                os.path.join(os.path.expanduser("~"), "Downloads", "simplebuild4", "s4")
            ])
        else:
            possible_paths.extend([
                "/opt/simplebuild4/simplebuild",
                "/opt/s4/simplebuild",
                os.path.expanduser("~/simplebuild4/simplebuild"),
                shutil.which("simplebuild"),
                shutil.which("s4"),
            ])

        # 2. Den ersten Treffer validieren
        for path in possible_paths:
            if path and os.path.exists(path) and not os.path.isdir(path):
                if is_win or os.access(path, os.X_OK):
                    s4_exec = os.path.normpath(path)
                
                    if sub_folder in path.lower() and not s4_path.lower().endswith(sub_folder.lower()):
                       self.S4_PATH = os.path.normpath(os.path.join(s4_path, sub_folder))
                       if "save_config" in globals():
                            save_config({"s4_custom_path": self.S4_PATH}, gui_instance=self, silent=True)
                    break

        # 3. Ausführung
        if s4_exec:
            if hasattr(self, "append_info") and hasattr(self, "info_text"):
                msg = _build_menu_text(self, 's4_menu', path=s4_exec)
                self.append_info(self.info_text, msg, "info")

            # --- BC FIX FÜR DIE GLOBALEN USER-PROFILEDATEIEN ---
            # --- FORCIERTER BASH-AUFRUF UNTER WINDOWS ---
            if is_win:
                # Suchen nach Git Bash oder MSYS2 Bash
                bash_executable = None
                for potential_bash in [
                    os.environ.get("MSYS2_BASH", r"C:\msys64\usr\bin\bash.exe"),
                    os.path.join(os.environ.get("MSYS2_ROOT", r"C:\msys64"), "usr", "bin", "bash.exe"),
                    r"C:\tools\msys64\usr\bin\bash.exe",
                ]:
                    if potential_bash and os.path.exists(potential_bash):
                        bash_executable = potential_bash
                        break
                
                if bash_executable:
                    # Unix-konforme Pfade erzeugen
                    s4_unix = s4_exec.replace("\\", "/")
                    exec_dir = os.path.dirname(s4_exec).replace("\\", "/")
                    
                    # Startet ein neues, echtes Konsolenfenster direkt in der Bash mit dem Menü-Parameter
                    # Dadurch interpretiert Windows die Datei niemals wieder als Python-Datei!
                    from windows_msys2_setup import bash_environment
                    s4_cmd = (f'export MSYSTEM=UCRT64; export PATH=/ucrt64/bin:/usr/bin:/bin; '
                              f'cd "{exec_dir}" || exit 2; ./{os.path.basename(s4_unix)} menu; exec bash -i')
                    subprocess.Popen(
                        [bash_executable, "--login", "-i", "-c", s4_cmd],
                        env=bash_environment(), creationflags=subprocess.CREATE_NEW_CONSOLE
                    )
                    return

            # Normaler Linux-Start oder Fallback, falls oben keine Bash gefunden wurde
            self.open_terminal(s3_path=s4_exec, use_sudo=not is_win)
            
        else:
            err_msg = (
                _build_menu_text(self, 's4_missing')
            )
            if hasattr(self, "info_text") and self.info_text:
                self.info_text.append(f'<br><span style="color:red;"><b>{err_msg}</b></span>')

            self.open_terminal()

    def start_ncam_menu(self):
        """Startet NCam Bonecrew unter Windows in WSL2 und unter Linux nativ."""

        # --- Final Label ausblenden ---
        if hasattr(self, "hide_final_label"):
            self.hide_final_label()
        elif hasattr(self, "final_label") and self.final_label:
            self.final_label.hide()

        import os, shutil, platform, subprocess, urllib.request, tarfile

        is_de = getattr(self, "LANG", "de") == "de"
        is_win = platform.system() == "Windows"

        # 1. Pfade ermitteln für NCam / S3
        default_start = "C:\\opt\\ncam" if is_win else "/opt/s3_ncam_bonecrew"
        ncam_path = getattr(self, "NCAM_PATH", default_start)
        if is_win:
            try:
                from windows_msys2_setup import prepare_tool
                from PyQt6.QtWidgets import QApplication, QMessageBox
                def _setup_log(line):
                    if hasattr(self, "info_text") and self.info_text:
                        self.info_text.append(str(line).replace("&", "&amp;").replace("<", "&lt;"))
                    QApplication.processEvents()
                ncam_path = str(prepare_tool("ncam", ncam_path, log=_setup_log, language=getattr(self, 'LANG', 'de')))
                self.NCAM_PATH = ncam_path
                if "save_config" in globals():
                    save_config({"ncam_custom_path": self.NCAM_PATH}, gui_instance=self, silent=True)
                from windows_msys2_setup import launch_tool_menu
                launch_tool_menu("ncam", ncam_path, log=_setup_log, language=getattr(self, 'LANG', 'de'))
                return
            except Exception as exc:
                from translations import TEXTS
                t = TEXTS.get(str(getattr(self, "LANG", "de")).lower()[:2], TEXTS["en"])
                QMessageBox.critical(
                    self,
                    t["ncam_wsl2_error_title"],
                    t["ncam_wsl2_error"].format(error=str(exc))
                )
                return
        sub_folder = "s3_ncam_bonecrew"

        possible_names = ["s3", "s3.exe"] if is_win else ["s3"]
        ncam_exec = None

        for name in possible_names:
            path_direct = os.path.join(ncam_path, name)
            path_sub = os.path.join(ncam_path, sub_folder, name)

            if os.path.exists(path_direct) and not os.path.isdir(path_direct):
                ncam_exec = os.path.normpath(path_direct)
                break
            elif os.path.exists(path_sub) and not os.path.isdir(path_sub):
                ncam_exec = os.path.normpath(path_sub)
                if sub_folder in path_sub.lower() and not ncam_path.lower().endswith(sub_folder.lower()):
                    self.NCAM_PATH = os.path.normpath(os.path.join(ncam_path, sub_folder))
                    if "save_config" in globals():
                        save_config({"ncam_custom_path": self.NCAM_PATH}, gui_instance=self, silent=True)
                break

        # 2. Ausführung
        if ncam_exec:
            if hasattr(self, "append_info") and hasattr(self, "info_text"):
                msg = _build_menu_text(self, 'ncam_menu', path=ncam_exec)
                self.append_info(self.info_text, msg, "info")

            # --- BC FIX ÜBER DIE GLOBALEN USER-PROFILEDATEIEN ---
            # Startet Terminal exakt wie das funktionierende S3-Menü
            self.open_terminal(s3_path=ncam_exec, use_sudo=not is_win)
        else:
            err_msg = _build_menu_text(self, 'ncam_missing', path=ncam_path)
            if hasattr(self, "info_text") and self.info_text:
                self.info_text.append(f'<br><span style="color:orange;"><b>{err_msg}</b></span>')

    def find_s3_executable(self):
        """Sucht automatisch nach der s3-Startdatei an bekannten Orten."""
        import os, shutil, platform

        is_win = platform.system() == "Windows"
        
        # 1. Prüfen, ob s3 global im System-PATH bekannt ist
        system_path = shutil.which("s3")
        if system_path:
            return system_path

        # 2. Dynamische Liste der wahrscheinlichsten Verzeichnisse generieren
        search_dirs = []

        # Füge die aktuell in der Instanz konfigurierten Pfade als höchste Priorität hinzu
        for path_attr in ["S3_PATH", "NCAM_PATH", "S4_PATH"]:
            current_val = getattr(self, path_attr, None)
            if current_val:
                search_dirs.append(current_val)

        # Standard-Fallback-Verzeichnisse für Linux und Windows
        if is_win:
            search_dirs.extend([
                "C:\\s3",
                "C:\\opt\\ncam",
                "C:\\opt\\s4",
                "C:\\opt\\s3",
            ])
        else:
            search_dirs.extend([
                "/opt/s3",
                "/opt/s3_ncam_bonecrew",
                "/opt/s4",
                os.path.expanduser("~/s3"),
                os.path.expanduser("~/simplebuild"),
                "/var/lib/s3",
            ])

        # Unterordner-Strukturen, die von den Workern angelegt werden
        sub_folders = ["", "s3", "s3_ncam_bonecrew", "s4"]
        
        # Mögliche Dateinamen (S4 nutzt simplebuild/s4, die anderen s3)
        possible_exes = ["s3", "s3.exe", "s4", "s4.exe", "simplebuild", "simplebuild.exe"]

        # 3. Such-Schleife über alle Pfad-Kombinationen
        for base_dir in search_dirs:
            if not base_dir or not os.path.exists(base_dir):
                continue
                
            for sub in sub_folders:
                for exe in possible_exes:
                    full_path = os.path.normpath(os.path.join(base_dir, sub, exe))
                    
                    if os.path.exists(full_path) and not os.path.isdir(full_path):
                        # Rechteprüfung: os.X_OK nur auf Linux/macOS erzwingen
                        if is_win or os.access(full_path, os.X_OK):
                            return full_path

        return None  # Nichts gefunden

    def manual_tool_check(self):
        """System-Check mit Regenbogen-Progress, Sound und DE/EN Support."""

        # --- Final-Label ausblenden ---
        if hasattr(self, "hide_final_label"):
            self.hide_final_label()
        elif hasattr(self, "final_label") and self.final_label:
            self.final_label.hide()
        import time, shutil, os, platform
        from datetime import datetime
        from PyQt6.QtWidgets import QApplication
        from PyQt6.QtCore import QTimer

        # 1. Doppelklick-Sperre & Setup
        now_ts = time.time()
        if hasattr(self, "_last_check_run") and (now_ts - self._last_check_run) < 0.5:
            return
        self._last_check_run = now_ts

        lang = str(getattr(self, "LANG", "de")).lower()[:2]
        is_de = lang == "de"
        pbar = getattr(self, "progress_bar", None)
        timestamp = datetime.now().strftime("%H:%M:%S")

        # Lokalisierte Texte
        T_START = _build_menu_text(self, 'check_start')
        T_DONE = _build_menu_text(self, 'check_done')
        T_ERR = _build_menu_text(self, 'check_error')

        # --- SOUND BEIM ÖFFNEN (Start) ---
        if "safe_play" in globals():
            safe_play("service-login.oga")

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
                    text-align: center; font-weight: 700; border: 2px solid #222;
                    border-radius: 6px; background-color: #111; color: black; font-size: 15pt;
                }}
                QProgressBar::chunk {{ background-color: {rainbow}; border-radius: 4px; }}
            """
            )
            pbar.setFormat(f"🛠️ {T_START} %p%")
            pbar.setValue(20)
            pbar.show()
            QApplication.processEvents()

        try:
            self.info_text.clear()
            msg_init = (
                _build_menu_text(self, 'check_initializing', timestamp=timestamp)
            )
            self.append_info(msg_init, "info")

            if pbar:
                pbar.setValue(50)

            # 3. Tools prüfen
            required_tools = ["git", "python3"]
            if platform.system() != "Windows":
                required_tools.extend(["patch", "zip"])

            missing = [t for t in required_tools if shutil.which(t) is None]

            if not missing:
                self.append_info(
                    (
                        _build_menu_text(self, 'check_tools_ready')
                    ),
                    "success",
                )

                # --- SOUND BEI ERFOLG ---
                if "safe_play" in globals():
                    safe_play("complete.oga")

                if pbar:
                    pbar.setValue(100)
                    pbar.setFormat(f"✅ {T_DONE} 100%")

                # Folgeschritte ausführen
                if hasattr(self, "check_for_plugin_update"):
                    self.check_for_plugin_update()
                if hasattr(self, "show_start_config"):
                    self.show_start_config()
            else:
                # --- SOUND BEI WARNUNG ---
                if "safe_play" in globals():
                    safe_play("dialog-error.oga")
                missing_str = ", ".join(missing)
                self.append_info(
                    (
                        _build_menu_text(self, 'check_missing_tools', tools=missing_str)
                    ),
                    "warning",
                )
                if pbar:
                    pbar.setValue(0)

        except Exception as e:
            if "safe_play" in globals():
                safe_play("dialog-error.oga")
            self.append_info(_build_menu_text(self, 'check_exception', error=str(e)), "error")
            if pbar:
                pbar.setStyleSheet("QProgressBar { color: red; font-weight: 700; }")

        # 4. AUTO-RESET (3 Sekunden) -> Zurück zu Orange/Gold Style
        if pbar:

            def restore_style():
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

            QTimer.singleShot(3000, restore_style)

    def show_start_config(self):
        """Entfernt alle Textanzeigen und setzt nur noch den ProgressBar-Abschluss."""
        from PyQt6.QtWidgets import QApplication
        from PyQt6.QtCore import QTimer

        # --- 1. PROGRESSBAR ABSCHLUSS-TEXT ---
        pbar = getattr(self, "progress_bar", None)
        if pbar:
            lang = getattr(self, "LANG", "de").lower()
            is_de = lang == "de"
            ready_txt = _build_menu_text(self, 'system_ready')

            pbar.setValue(100)
            pbar.setFormat(f"{ready_txt}")

            # CSS für gute Lesbarkeit auf dem Regenbogen-Balken
            pbar.setStyleSheet(
                pbar.styleSheet() + " QProgressBar { color: black; font-weight: bold; }"
            )

        QApplication.processEvents()

        # --- 2. SOUND & TIMER ---
        if "safe_play" in globals():
            safe_play("complete.oga")

        # Nach 3 Sek. wird der Balken durch pbar_idle geleert/versteckt
        if hasattr(self, "pbar_idle"):
            QTimer.singleShot(500, self.pbar_idle)

    def open_terminal(self, **kwargs):
        """Öffnet Terminal (S3, S4 oder NCam) mit Sudo-Support, Regenbogen-Progress und Sound."""
        if hasattr(self, "hide_final_label"):
            self.hide_final_label()
        elif hasattr(self, "final_label") and self.final_label:
            self.final_label.hide()

        import subprocess, platform, shutil, os
        from PyQt6.QtWidgets import QApplication
        from PyQt6.QtCore import QTimer

        # 1. PARAMETER RAUSHOLEN & SOFORT RADIKAL BEREINIGEN
        s3_path_raw = kwargs.get("s3_path")
        use_sudo = kwargs.get("use_sudo", False)
        lang = str(getattr(self, "LANG", "de")).strip().lower()[:2]
        is_de = lang == "de"

        _terminal_texts = {'de': {'menu': '{project} Menü wird gestartet...',
                'opening': 'Terminal wird geöffnet...',
                'done': 'Terminal geöffnet – Build läuft extern',
                'directory': 'Arbeitsverzeichnis nicht gefunden: {path}',
                'file': 'Startdatei nicht gefunden: {path}',
                'path_error': 'Pfadfehler',
                'error': 'Fehler!',
                'exception': 'Fehler: {error}',
                'missing': 'Datei fehlt',
                'permission': 'Keine Ausführungsrechte',
                'not_executable': 'Startdatei ist nicht ausführbar: {path} (Tipp: chmod +x {quoted})',
                'no_terminal': 'Kein Terminal-Emulator gefunden oder gestartet.',
                'no_msys2': 'MSYS2 Bash nicht gefunden. Bitte MSYS2_ROOT oder MSYS2_BASH prüfen.',
                'log_path': 'Protokoll: {path}. ',
                'terminal_started': '{project}: Terminal geöffnet. Arbeitsverzeichnis: {directory}. Build-Ausgabe '
                                    'und Exit-Code erscheinen im externen Terminal. {log}Dieser Status bestätigt nur '
                                    'den Terminalstart.',
                'shell_header': '{project} Build-Log',
                'shell_start': 'Start: {time}',
                'shell_directory': 'Arbeitsverzeichnis: {path}',
                'shell_no_recording': 'Hinweis: util-linux script nicht gefunden; kein Log-Mitschnitt.',
                'shell_missing_msys2': 'FEHLER: MSYS2-Programm script fehlt; Build-Ausgabe wird nicht '
                                       'mitgeschnitten.',
                'shell_missing_linux': 'FEHLER: util-linux script fehlt; Build-Ausgabe wird nicht mitgeschnitten.',
                'shell_finished': 'Simplebuild beendet (Exit-Code: %s)',
                'shell_log': 'Protokoll: {path}'},
         'en': {'menu': 'Starting {project} menu...',
                'opening': 'Opening terminal...',
                'done': 'Terminal opened – build runs externally',
                'directory': 'Working directory not found: {path}',
                'file': 'Startup file not found: {path}',
                'path_error': 'Path error',
                'error': 'Error!',
                'exception': 'Error: {error}',
                'missing': 'File missing',
                'permission': 'Not executable',
                'not_executable': 'Startup file is not executable: {path} (tip: chmod +x {quoted})',
                'no_terminal': 'No terminal emulator found or started.',
                'no_msys2': 'MSYS2 Bash not found. Please check MSYS2_ROOT or MSYS2_BASH.',
                'log_path': 'Log: {path}. ',
                'terminal_started': '{project}: terminal opened. Working directory: {directory}. Build output and '
                                    'exit code appear in the external terminal. {log}This status confirms only that '
                                    'the terminal started.',
                'shell_header': '{project} build log',
                'shell_start': 'Start: {time}',
                'shell_directory': 'Working directory: {path}',
                'shell_no_recording': 'Note: util-linux script not found; no log recording.',
                'shell_missing_msys2': 'ERROR: MSYS2 script program is missing; build output will not be recorded.',
                'shell_missing_linux': 'ERROR: util-linux script is missing; build output will not be recorded.',
                'shell_finished': 'Simplebuild finished (exit code: %s)',
                'shell_log': 'Log: {path}'},
         'it': {'menu': 'Avvio del menu {project}...',
                'opening': 'Apertura del terminale...',
                'done': 'Terminale aperto – compilazione in esecuzione esterna',
                'directory': 'Directory di lavoro non trovata: {path}',
                'file': 'File di avvio non trovato: {path}',
                'path_error': 'Errore di percorso',
                'error': 'Errore!',
                'exception': 'Errore: {error}',
                'missing': 'File mancante',
                'permission': 'Non eseguibile',
                'not_executable': 'Il file di avvio non è eseguibile: {path} (suggerimento: chmod +x {quoted})',
                'no_terminal': 'Nessun emulatore di terminale trovato o avviato.',
                'no_msys2': 'Bash di MSYS2 non trovato. Controllare MSYS2_ROOT o MSYS2_BASH.',
                'log_path': 'Registro: {path}. ',
                'terminal_started': "{project}: terminale aperto. Directory di lavoro: {directory}. L'output della "
                                    'compilazione e il codice di uscita vengono mostrati nel terminale esterno. '
                                    "{log}Questo stato conferma soltanto l'avvio del terminale.",
                'shell_header': 'Registro di compilazione {project}',
                'shell_start': 'Avvio: {time}',
                'shell_directory': 'Directory di lavoro: {path}',
                'shell_no_recording': 'Nota: util-linux script non trovato; nessuna registrazione.',
                'shell_missing_msys2': "ERRORE: manca il programma script di MSYS2; l'output della compilazione non "
                                       'verrà registrato.',
                'shell_missing_linux': "ERRORE: manca util-linux script; l'output della compilazione non verrà "
                                       'registrato.',
                'shell_finished': 'Simplebuild terminato (codice di uscita: %s)',
                'shell_log': 'Registro: {path}'},
         'gr': {'menu': 'Εκκίνηση μενού {project}...',
                'opening': 'Άνοιγμα τερματικού...',
                'done': 'Το τερματικό άνοιξε – η μεταγλώττιση εκτελείται εξωτερικά',
                'directory': 'Ο κατάλογος εργασίας δεν βρέθηκε: {path}',
                'file': 'Το αρχείο εκκίνησης δεν βρέθηκε: {path}',
                'path_error': 'Σφάλμα διαδρομής',
                'error': 'Σφάλμα!',
                'exception': 'Σφάλμα: {error}',
                'missing': 'Το αρχείο λείπει',
                'permission': 'Χωρίς δικαιώματα εκτέλεσης',
                'not_executable': 'Το αρχείο εκκίνησης δεν είναι εκτελέσιμο: {path} (συμβουλή: chmod +x {quoted})',
                'no_terminal': 'Δεν βρέθηκε ή δεν ξεκίνησε εξομοιωτής τερματικού.',
                'no_msys2': 'Δεν βρέθηκε το MSYS2 Bash. Ελέγξτε τα MSYS2_ROOT ή MSYS2_BASH.',
                'log_path': 'Αρχείο καταγραφής: {path}. ',
                'terminal_started': '{project}: το τερματικό άνοιξε. Κατάλογος εργασίας: {directory}. Η έξοδος '
                                    'μεταγλώττισης και ο κωδικός εξόδου εμφανίζονται στο εξωτερικό τερματικό. '
                                    '{log}Αυτή η κατάσταση επιβεβαιώνει μόνο την εκκίνηση του τερματικού.',
                'shell_header': 'Αρχείο καταγραφής μεταγλώττισης {project}',
                'shell_start': 'Έναρξη: {time}',
                'shell_directory': 'Κατάλογος εργασίας: {path}',
                'shell_no_recording': 'Σημείωση: δεν βρέθηκε το util-linux script. Δεν γίνεται καταγραφή.',
                'shell_missing_msys2': 'ΣΦΑΛΜΑ: λείπει το πρόγραμμα script του MSYS2. Η έξοδος μεταγλώττισης δεν '
                                       'καταγράφεται.',
                'shell_missing_linux': 'ΣΦΑΛΜΑ: λείπει το util-linux script. Η έξοδος μεταγλώττισης δεν '
                                       'καταγράφεται.',
                'shell_finished': 'Το Simplebuild ολοκληρώθηκε (κωδικός εξόδου: %s)',
                'shell_log': 'Αρχείο καταγραφής: {path}'},
         'pl': {'menu': 'Uruchamianie menu {project}...',
                'opening': 'Otwieranie terminala...',
                'done': 'Terminal otwarty – kompilacja działa zewnętrznie',
                'directory': 'Nie znaleziono katalogu roboczego: {path}',
                'file': 'Nie znaleziono pliku startowego: {path}',
                'path_error': 'Błąd ścieżki',
                'error': 'Błąd!',
                'exception': 'Błąd: {error}',
                'missing': 'Brak pliku',
                'permission': 'Brak uprawnień do wykonania',
                'not_executable': 'Plik startowy nie jest wykonywalny: {path} (wskazówka: chmod +x {quoted})',
                'no_terminal': 'Nie znaleziono lub nie uruchomiono emulatora terminala.',
                'no_msys2': 'Nie znaleziono MSYS2 Bash. Sprawdź MSYS2_ROOT lub MSYS2_BASH.',
                'log_path': 'Dziennik: {path}. ',
                'terminal_started': '{project}: terminal otwarty. Katalog roboczy: {directory}. Wynik kompilacji i '
                                    'kod wyjścia pojawią się w zewnętrznym terminalu. {log}Ten stan potwierdza '
                                    'wyłącznie uruchomienie terminala.',
                'shell_header': 'Dziennik kompilacji {project}',
                'shell_start': 'Rozpoczęcie: {time}',
                'shell_directory': 'Katalog roboczy: {path}',
                'shell_no_recording': 'Uwaga: nie znaleziono util-linux script; brak zapisu dziennika.',
                'shell_missing_msys2': 'BŁĄD: brak programu script w MSYS2; wynik kompilacji nie będzie zapisywany.',
                'shell_missing_linux': 'BŁĄD: brak util-linux script; wynik kompilacji nie będzie zapisywany.',
                'shell_finished': 'Simplebuild zakończony (kod wyjścia: %s)',
                'shell_log': 'Dziennik: {path}'},
         'tr': {'menu': '{project} menüsü başlatılıyor...',
                'opening': 'Terminal açılıyor...',
                'done': 'Terminal açıldı – derleme harici olarak çalışıyor',
                'directory': 'Çalışma dizini bulunamadı: {path}',
                'file': 'Başlatma dosyası bulunamadı: {path}',
                'path_error': 'Yol hatası',
                'error': 'Hata!',
                'exception': 'Hata: {error}',
                'missing': 'Dosya eksik',
                'permission': 'Çalıştırma izni yok',
                'not_executable': 'Başlatma dosyası çalıştırılamıyor: {path} (ipucu: chmod +x {quoted})',
                'no_terminal': 'Terminal öykünücüsü bulunamadı veya başlatılamadı.',
                'no_msys2': 'MSYS2 Bash bulunamadı. MSYS2_ROOT veya MSYS2_BASH değerini kontrol edin.',
                'log_path': 'Günlük: {path}. ',
                'terminal_started': '{project}: terminal açıldı. Çalışma dizini: {directory}. Derleme çıktısı ve '
                                    'çıkış kodu harici terminalde görüntülenir. {log}Bu durum yalnızca terminalin '
                                    'başlatıldığını doğrular.',
                'shell_header': '{project} derleme günlüğü',
                'shell_start': 'Başlangıç: {time}',
                'shell_directory': 'Çalışma dizini: {path}',
                'shell_no_recording': 'Not: util-linux script bulunamadı; günlük kaydı yapılmayacak.',
                'shell_missing_msys2': 'HATA: MSYS2 script programı eksik; derleme çıktısı kaydedilmeyecek.',
                'shell_missing_linux': 'HATA: util-linux script eksik; derleme çıktısı kaydedilmeyecek.',
                'shell_finished': 'Simplebuild sona erdi (çıkış kodu: %s)',
                'shell_log': 'Günlük: {path}'}}

        def _terminal_text(key, **kwargs):
            language = "gr" if lang == "el" else lang
            return _terminal_texts.get(
                language, _terminal_texts["en"]
            )[key].format(**kwargs)

        pbar = getattr(self, "progress_bar", None)

        # FIX: Alle eventuell mitgelieferten Anführungszeichen sofort entfernen,
        # bevor irgendeine Pfadfunktion (dirname/basename) darauf zugreift!
        s3_path = None
        if s3_path_raw:
            s3_path = str(s3_path_raw).replace('"', '').strip()

        # Erweiterte Erkennung für S3, S4 und NCam
        s3_path_lower = s3_path.lower() if s3_path else ""
        if "ncam" in s3_path_lower:
            proj_name = "NCam"
        elif "s4" in s3_path_lower or "simplebuild" in s3_path_lower:
            proj_name = "S4"
        else:
            proj_name = "S3"

        T_LOAD = (
            _terminal_text("menu", project=proj_name)
            if s3_path
            else _terminal_text("opening")
        )
        # Das Öffnen des Menüs ist kein abgeschlossener Build. Die Anzeige
        # darf daher nicht fälschlich einen erfolgreichen Build suggerieren.
        T_DONE = _terminal_text("done")

        # Vorabprüfung: bekannte Startdateien und Arbeitsverzeichnis validieren,
        # bevor ein externes Terminal geöffnet wird. Unter Windows wird der Pfad
        # später durch MSYS2/WSL verarbeitet; dort keine Linux-Rechteprüfung.
        if s3_path and platform.system() == "Linux":
            start_dir = os.path.dirname(s3_path) or os.path.dirname(os.path.realpath(__file__))
            if not os.path.isdir(start_dir):
                raise_msg = (
                    _terminal_text("directory", path=start_dir)
                )
                if hasattr(self, "append_info") and getattr(self, "info_text", None):
                    self.append_info(self.info_text, f"❌ {raise_msg}", "error")
                if pbar:
                    pbar.setValue(0)
                    pbar.setFormat("❌ " + _terminal_text("path_error"))
                return
            if not os.path.isfile(s3_path):
                raise_msg = (
                    _terminal_text("file", path=s3_path)
                )
                if hasattr(self, "append_info") and getattr(self, "info_text", None):
                    self.append_info(self.info_text, f"❌ {raise_msg}", "error")
                if pbar:
                    pbar.setValue(0)
                    pbar.setFormat("❌ " + (_terminal_text("missing")))
                return
            if not os.access(s3_path, os.X_OK):
                raise_msg = (
                    _terminal_text("not_executable", path=s3_path, quoted=shlex.quote(s3_path))
                )
                if hasattr(self, "append_info") and getattr(self, "info_text", None):
                    self.append_info(self.info_text, f"❌ {raise_msg}", "error")
                if pbar:
                    pbar.setValue(0)
                    pbar.setFormat("❌ " + (_terminal_text("permission")))
                return

        if "safe_play" in globals():
            safe_play("service-login.oga")

        # 2. PROGRESSBAR STYLE (REGENBOGEN)
        if pbar:
            rainbow = "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0.0 #FF0000, stop:0.2 #FF7F00, stop:0.4 #FFFF00, stop:0.6 #00FF00, stop:0.8 #0000FF, stop:1.0 #8B00FF);"
            pbar.setStyleSheet(
                f"QProgressBar {{ text-align: center; font-weight: 700; border: 2px solid #222; border-radius: 6px; background-color: #111; color: black; font-size: 15pt; }} QProgressBar::chunk {{ background-color: {rainbow}; border-radius: 4px; }}"
            )
            pbar.setFormat(f"💻 {T_LOAD} %p%")
            pbar.setValue(20)
            pbar.show()
            QApplication.processEvents()

        
        build_log_path = None
        try:
            # 3. BEFEHL ZUSAMMENBAUEN
            system = platform.system()
            terminal_opened = False
            exec_cmd = ""
            is_s4_script = proj_name == "S4"

            if s3_path:
                s3_dir = os.path.dirname(s3_path)
                exe_name = os.path.basename(s3_path)

                s3_cmd = f"./{exe_name} menu"
                if is_s4_script:
                    s3_cmd = f"./{exe_name}"
                if use_sudo and system == "Linux":
                    s3_cmd = f"sudo {s3_cmd}"

                if system == "Windows":
                    from windows_msys2_setup import bash_environment

                    msys2_root = os.environ.get("MSYS2_ROOT", r"C:\msys64")
                    bash_candidates = [
                        os.environ.get("MSYS2_BASH"),
                        os.path.join(msys2_root, "usr", "bin", "bash.exe"),
                        r"C:\msys64\usr\bin\bash.exe",
                        r"C:\tools\msys64\usr\bin\bash.exe",
                    ]
                    msys2_bash = next(
                        (
                            os.path.normpath(candidate)
                            for candidate in bash_candidates
                            if candidate and os.path.isfile(candidate)
                        ),
                        None,
                    )

                    if not msys2_bash:
                        raise FileNotFoundError(
                            _terminal_text("no_msys2")
                        )

                    s3_dir_bash = os.path.normpath(s3_dir).replace("\\", "/")
                    s3_dir_bash_q = "'" + s3_dir_bash.replace("'", "'\\''") + "'"
                    exe_name_q = "'" + exe_name.replace("'", "'\\''") + "'"

                    # Auch beim Start unter Windows/MSYS2 Logs im Startordner
                    # des Patch Managers anlegen. Zuvor wurde nur der Linux-
                    # Terminalzweig protokolliert, weshalb hier kein Ordner entstand.
                    log_dir = getattr(self, "build_log_dir", None) or os.path.join(os.path.dirname(os.path.abspath(__file__)), "build_logs")
                    os.makedirs(log_dir, exist_ok=True)
                    log_stamp = QDateTime.currentDateTime().toString("yyyyMMdd_HHmmss")
                    build_log_path = os.path.abspath(os.path.join(
                        log_dir, f"{proj_name.lower()}_{log_stamp}.log"
                    ))
                    # Datei sofort anlegen, damit auch dann ein sichtbares Log
                    # existiert, wenn MSYS2 kein `script`-Programm mitbringt.
                    with open(build_log_path, "w", encoding="utf-8", errors="replace") as log_file:
                        log_file.write(
                            _terminal_text("shell_header", project=proj_name) + "\n"
                            + _terminal_text("shell_start", time=QDateTime.currentDateTime().toString("yyyy-MM-dd HH:mm:ss")) + "\n"
                            + _terminal_text("shell_directory", path=s3_dir) + "\n"
                            + "=" * 72 + "\n"
                        )
                    log_path_bash = build_log_path.replace("\\", "/")
                    log_path_bash_q = "'" + log_path_bash.replace("'", "'\\''") + "'"
                    quoted_s3_cmd = "'" + s3_cmd.replace("'", "'\\''") + "'"
                    run_cmd = f"cd {s3_dir_bash_q} && {s3_cmd}"
                    quoted_run_cmd = "'" + run_cmd.replace("'", "'\\''") + "'"
                    bash_cmd = (
                        "export MSYSTEM=UCRT64; "
                        "export PATH=/ucrt64/bin:/usr/bin:/bin; "
                        f"cd {s3_dir_bash_q} || exit 2; "
                        "if command -v script >/dev/null 2>&1; then "
                        f"script -q -e -c {quoted_run_cmd} {log_path_bash_q}; result=$?; "
                        "else "
                        f"printf '%s\\n' {shlex.quote(_terminal_text('shell_no_recording'))}; "
                        f"printf '%s\\n' {shlex.quote(_terminal_text('shell_missing_msys2'))} >> {log_path_bash_q}; "
                        f"{s3_cmd}; result=$?; "
                        "fi; "
                        f"printf '\\nSIMPLEBUILD_FINISHED:exit=%s\\n' \"$result\" >> {log_path_bash_q}; "
                        f'echo; printf {shlex.quote(_terminal_text("shell_finished") + chr(10))} "$result"; '
                        f"printf '%s\\n' {shlex.quote(_terminal_text('shell_log', path=log_path_bash))}; "
                        "exec bash -i"
                    )

                    subprocess.Popen(
                        [msys2_bash, "--login", "-i", "-c", bash_cmd],
                        env=bash_environment(),
                        creationflags=subprocess.CREATE_NEW_CONSOLE,
                    )
                    terminal_opened = True

                elif system == "Linux":
                    # Shell-Befehl als Argumente aufbauen, nicht als
                    # zusätzlich verschachtelten, gequoteten Befehl.
                    exec_cmd = (
                        f"cd {shlex.quote(s3_dir)} && "
                        f"{s3_cmd}"
                    )

            elif system == "Windows":
                subprocess.Popen(
                    ["cmd"],
                    creationflags=subprocess.CREATE_NEW_CONSOLE,
                )
                terminal_opened = True

            if system == "Linux" and not terminal_opened:
                terminals = [
                    ("x-terminal-emulator", "debian"),
                    ("gnome-terminal", "gnome"),
                    ("konsole", "kde"),
                    ("xfce4-terminal", "xfce"),
                    ("mate-terminal", "mate"),
                    ("lxterminal", "lx"),
                    ("xterm", "xterm"),
                    ("kgx", "gnome"),
                    ("ptyxis", "gnome"),
                    ("tilix", "tilix"),
                    ("kitty", "kitty"),
                    ("alacritty", "alacritty"),
                    ("wezterm", "wezterm"),
                    ("foot", "foot"),
                ]

                terminal_errors = []

                for term, kind in terminals:
                    terminal_path = shutil.which(term)
                    if not terminal_path:
                        continue

                    # Persistentes Terminalprotokoll: `script` erhält ein echtes
                    # Pseudo-TTY, damit die interaktiven SimpleBuild-Menüs weiterhin
                    # Eingaben annehmen können. Falls `script` fehlt, bleibt das
                    # bisherige Startverhalten unverändert.
                    # Protokolle immer im Verzeichnis ablegen, aus dem der
                    # Patch Manager gestartet wurde (nicht im Home-Cache).
                    log_dir = getattr(self, "build_log_dir", None) or os.path.join(os.path.dirname(os.path.abspath(__file__)), "build_logs")
                    os.makedirs(log_dir, exist_ok=True)
                    log_stamp = QDateTime.currentDateTime().toString("yyyyMMdd_HHmmss")
                    build_log_path = os.path.abspath(os.path.join(
                        log_dir, f"{proj_name.lower()}_{log_stamp}.log"
                    ))
                    with open(build_log_path, "w", encoding="utf-8", errors="replace") as log_file:
                        log_file.write(
                            _terminal_text("shell_header", project=proj_name) + "\n"
                            + _terminal_text("shell_start", time=QDateTime.currentDateTime().toString("yyyy-MM-dd HH:mm:ss")) + "\n"
                            + _terminal_text("shell_directory", path=s3_dir) + "\n"
                            + "=" * 72 + "\n"
                        )
                    quoted_log_path = shlex.quote(build_log_path)
                    quoted_exec_cmd = shlex.quote(exec_cmd)
                    shell_command = (
                        f"cd {shlex.quote(s3_dir)} && "
                        "if command -v script >/dev/null 2>&1; then "
                        f"script -q -e -c {quoted_exec_cmd} {quoted_log_path}; result=$?; "
                        "else "
                        f"{exec_cmd}; result=$?; "
                        f"printf '%s\\n' {shlex.quote(_terminal_text('shell_no_recording'))}; "
                        f"printf '%s\\n' {shlex.quote(_terminal_text('shell_missing_linux'))} >> {quoted_log_path}; "
                        "fi; "
                        f"printf '\\nSIMPLEBUILD_FINISHED:exit=%s\\n' \"$result\" >> {quoted_log_path}; "
                        f'echo; printf {shlex.quote(_terminal_text("shell_finished") + chr(10))} "$result"; '
                        f"printf '%s\\n' {shlex.quote(_terminal_text('shell_log', path=build_log_path))}; "
                        "exec bash"
                    )

                    if kind == "debian":
                        args = [
                            terminal_path, "-e", "bash", "-lc",
                            shell_command,
                        ]
                    elif kind in ("gnome", "mate", "kde"):
                        args = [
                            terminal_path, "--", "bash", "-lc",
                            shell_command,
                        ]
                    elif kind == "xfce":
                        args = [
                            terminal_path, "--command",
                            f"bash -lc {shlex.quote(shell_command)}",
                        ]
                    elif kind == "lx":
                        args = [
                            terminal_path, "-e",
                            f"bash -lc {shlex.quote(shell_command)}",
                        ]
                    elif kind == "xterm":
                        args = [
                            terminal_path, "-e", "bash", "-lc",
                            shell_command,
                        ]
                    elif kind == "tilix":
                        args = [
                            terminal_path, "-e",
                            f"bash -lc {shlex.quote(shell_command)}",
                        ]
                    elif kind == "kitty":
                        args = [terminal_path, "bash", "-lc", shell_command]
                    elif kind == "alacritty":
                        args = [
                            terminal_path, "-e", "bash", "-lc",
                            shell_command,
                        ]
                    elif kind == "wezterm":
                        args = [
                            terminal_path, "start", "--",
                            "bash", "-lc", shell_command,
                        ]
                    elif kind == "foot":
                        args = [terminal_path, "bash", "-lc", shell_command]
                    else:
                        args = [
                            terminal_path, "-e", "bash", "-lc",
                            shell_command,
                        ]

                    try:
                        subprocess.Popen(args, start_new_session=True)
                        terminal_opened = True
                        break
                    except OSError as exc:
                        terminal_errors.append(f"{term}: {exc}")

                if not terminal_opened:
                    details = "\n".join(terminal_errors)
                    raise RuntimeError(
                        _terminal_text("no_terminal")
                        + (f"\n{details}" if details else "")
                    )

            if "safe_play" in globals():
                safe_play("complete.oga")
            if pbar:
                # 100 % bedeutet hier nur: Terminalstart abgeschlossen.
                # Der eigentliche Build läuft im externen Terminal.
                pbar.setValue(100)
                pbar.setFormat(f"🖥️ {T_DONE}")
            if hasattr(self, "append_info") and hasattr(self, "info_text"):
                self.append_info(
                    self.info_text,
                    f"🖥️ [{QTime.currentTime().toString('HH:mm:ss')}] " + _terminal_text("terminal_started", project=proj_name, directory=(os.path.dirname(s3_path) if s3_path else os.path.dirname(os.path.realpath(__file__))), log=(_terminal_text("log_path", path=build_log_path) if build_log_path else "")),
                    "info",
                )

        except Exception as e:
            if "safe_play" in globals():
                safe_play("dialog-error.oga")
            if pbar:
                pbar.setFormat("❌ " + _terminal_text("error"))
            if hasattr(self, "append_info"):
                self.append_info(
                    self.info_text,
                    "❌ " + _terminal_text("exception", error=str(e)),
                    "error",
                )


            # 5. RESET NACH 3 SEKUNDEN
            if pbar:
                QTimer.singleShot(
                    3000,
                    (
                        self.pbar_idle
                        if hasattr(self, "pbar_idle")
                        else lambda: pbar.setValue(0)
                    ),
                )

    def restart_application_with_info(
        self, checked=False, progress_callback=None, info_widget=None
    ):
        """
        Sichert alle Daten und startet das Tool plattformübergreifend neu.
        Final-Label wird vorher ausgeblendet.
        """

        # --- Final Label ausblenden ---
        if hasattr(self, "hide_final_label"):
            self.hide_final_label()
        elif hasattr(self, "final_label") and self.final_label:
            self.final_label.hide()

        from PyQt6.QtWidgets import QMessageBox, QApplication
        from PyQt6.QtCore import QTimer  # FIX: QTimer Import hinzugefügt
        import sys
        import os
        import subprocess

        # 1. Sprache & Texte sicherstellen
        lang_key = getattr(self, "LANG", "de").lower()
        lang_pack = (
            globals()
            .get("TEXTS", {})
            .get(lang_key, globals().get("TEXTS", {}).get("en", {}))
        )

        # 2. Dialog aufbauen
        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Icon.Question)
        msg.setWindowTitle(lang_pack.get("restart_tool", "Neustart"))
        msg.setText(
            lang_pack.get(
                "restart_tool_question", "Möchten Sie das Tool jetzt neu starten?"
            )
        )

        yes_btn = msg.addButton(
            lang_pack.get("yes", "Ja"), QMessageBox.ButtonRole.YesRole
        )
        no_btn = msg.addButton(
            lang_pack.get("no", "Nein"), QMessageBox.ButtonRole.NoRole
        )

        msg.exec()

        if msg.clickedButton() == yes_btn:
            def launch():
                # Sound abspielen
                # Neustart-Sound
                sound_manager = getattr(self, "sound_manager", None)
                if sound_manager and sound_manager.enabled:
                    sound_manager.exit_sound.play()
                    QApplication.processEvents()

                # --- KRITISCHES SPEICHERN VOR NEUSTART ---
                try:
                    # Falls self.cfg existiert, stellen wir sicher, dass die aktuellen UI-Werte drin sind
                    if hasattr(self, "cfg"):
                        # Manuelle Synchronisation der wichtigsten Felder (Sicherheitsnetz)
                        if hasattr(self, "patch_modifier"):
                            self.cfg["patch_modifier"] = self.patch_modifier
                        if hasattr(self, "EMUREPO"):
                            self.cfg["EMUREPO"] = self.EMUREPO
                        if hasattr(self, "LANG"):
                            self.cfg["language"] = self.LANG.upper()

                        # Speichern (Silent=True, da wir eh beenden)
                        if "save_config" in globals():
                            globals()["save_config"](
                                self.cfg, gui_instance=self, silent=True
                            )

                    # WICHTIG: Gib dem OS kurz Zeit, die Datei physisch zu schreiben
                    QApplication.processEvents()

                except Exception as e:
                    print(f"⚠️ Save error before restart: {e}")

                # --- PLATTFORMÜBERGREIFENDER NEUSTART ---
                try:
                    python_exe = sys.executable
                    # FIX: Variable einheitlich auf 'script' benannt
                    script = os.path.realpath(sys.argv[0])
                    cmd_args = sys.argv[1:]

                    # Starte neuen Prozess
                    if os.name == "nt":
                        # FIX: 'script_path' zu 'script' korrigiert
                        subprocess.Popen(
                            [python_exe, script] + cmd_args,
                            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP,
                            close_fds=True,
                            shell=False,
                        )
                    else:
                        # FIX: 'script_path' zu 'script' korrigiert
                        subprocess.Popen(
                            [python_exe, script] + cmd_args,
                            cwd=os.path.dirname(script),
                            start_new_session=True,
                            close_fds=True
                        )

                    # Beende aktuelle Instanz sauber
                    QApplication.processEvents()
                    QTimer.singleShot(800, QApplication.quit)
                
                except Exception as e:
                    QMessageBox.critical(self, _build_menu_text(self, 'restart_failed'), str(e))
                    return False
            return when_idle(self, launch)
        else:
            # Bei "Nein" Fortschrittsbalken (falls vorhanden) auf 100 setzen
            if progress_callback:
                try:
                    progress_callback(100)
                except:
                    pass

    def restart_application_elevated(self, *args, **kwargs):
        """Startet das Tool mit erhöhten Rechten neu."""
        import os
        import sys
        import shutil
        import platform
        import subprocess

        from PyQt6.QtWidgets import QApplication, QMessageBox
        from PyQt6.QtCore import QTimer

        lang = str(getattr(self, "LANG", "de")).lower()[:2]
        is_de = lang == "de"

        perform_update = bool(kwargs.get("perform_update", False))

        extra_args = (
            ["--perform-update"]
            if perform_update and "--perform-update" not in sys.argv
            else []
        )

        # Prüfen, ob der aktuelle Prozess bereits erhöhte Rechte besitzt.
        already_elevated = False

        if os.name == "nt":
            try:
                import ctypes
                already_elevated = bool(
                    ctypes.windll.shell32.IsUserAnAdmin()
                )
            except Exception:
                already_elevated = False

        elif hasattr(os, "geteuid"):
            already_elevated = os.geteuid() == 0

        
        if already_elevated:
            if perform_update:
                # Der laufende Prozess hat bereits erhöhte Rechte.
                return "already_elevated"

            QMessageBox.information(

                self,
                _build_menu_text(self, 'admin_information'),
                (
                    _build_menu_text(self, 'admin_already')
                ),
            )
            return True

        # Bei einem manuellen Admin-Neustart erst bestätigen lassen.
        if not perform_update:
            msg_box = QMessageBox(self)
            msg_box.setWindowTitle(
                _build_menu_text(self, 'admin_title')
            )
            msg_box.setText(
                _build_menu_text(self, 'admin_question')
            )

            yes_button = msg_box.addButton(
                _build_menu_text(self, 'admin_yes'),
                QMessageBox.ButtonRole.YesRole,
            )
            no_button = msg_box.addButton(
                _build_menu_text(self, 'admin_no'),
                QMessageBox.ButtonRole.NoRole,
            )

            msg_box.setDefaultButton(no_button)
            msg_box.setEscapeButton(no_button)
            msg_box.exec()

            if msg_box.clickedButton() != yes_button:
                return False

        def launch():
            script = os.path.realpath(sys.argv[0])
            cwd = os.path.dirname(script) or os.path.dirname(os.path.realpath(__file__))

            try:
                if os.name == "nt":
                    import ctypes

                    # Windows: Neustart über UAC.
                    if getattr(sys, "frozen", False):
                        executable = sys.executable
                        params = subprocess.list2cmdline(
                            sys.argv[1:] + extra_args
                        )
                    else:
                        executable = sys.executable
                        params = subprocess.list2cmdline(
                            [script] + sys.argv[1:] + extra_args
                        )

                    result = ctypes.windll.shell32.ShellExecuteW(
                        None,
                        "runas",
                        executable,
                        params,
                        cwd,
                        1,
                    )

                    if result <= 32:
                        raise RuntimeError(
                            "ShellExecuteW Fehlercode: "
                            f"{result}\n"
                            f"Python: {sys.executable}\n"
                            f"Skript: {script}\n"
                            f"Argumente: {params}\n"
                            f"Arbeitsverzeichnis: {cwd}"
                        )

                elif platform.system() == "Linux":
                    # Linux: Rechteerhöhung über PolicyKit.
                    pkexec = shutil.which("pkexec")

                    if not pkexec:
                        QMessageBox.warning(
                            self,
                            _build_menu_text(self, 'admin_unavailable'),
                            (
                                _build_menu_text(self, 'admin_pkexec_missing')
                            ),
                        )
                        return False

                    # Für die grafische Sitzung benötigte Variablen übernehmen.
                    env_args = []

                    for key in (
                        "DISPLAY",
                        "XAUTHORITY",
                        "WAYLAND_DISPLAY",
                        "XDG_RUNTIME_DIR",
                        "QT_QPA_PLATFORM",
                        "DBUS_SESSION_BUS_ADDRESS",
                    ):
                        value = os.environ.get(key)
                        if value:
                            env_args.append(f"{key}={value}")

                    if getattr(sys, "frozen", False):
                        command = (
                            [sys.executable] + sys.argv[1:] + extra_args
                        )
                    else:
                        command = (
                            [sys.executable, script]
                            + sys.argv[1:]
                            + extra_args
                        )

                    subprocess.Popen(
                        [pkexec, "env"] + env_args + command,
                        cwd=cwd,
                    )

                else:
                    QMessageBox.warning(
                        self,
                        _build_menu_text(self, 'admin_unsupported'),
                        (
                            _build_menu_text(self, 'admin_platform')
                        ),
                    )
                    return False

                # Die bisherige GUI erst nach erfolgreichem Anstoßen beenden.
                QTimer.singleShot(500, QApplication.quit)
                return True

            except Exception as exc:
                QMessageBox.critical(
                    self,
                    _build_menu_text(self, 'restart_failed'),
                    str(exc),
                )
                return False

        return when_idle(self, launch)

    def restart_application(self, *args, **kwargs):
        """Startet die Anwendung neu und zeigt kurz den Neon-Status an."""

        return when_idle(self, self._restart_when_idle)

    def _restart_when_idle(self):
        # --- Final Label ausblenden ---
        if hasattr(self, "hide_final_label"):
            self.hide_final_label()
        elif hasattr(self, "final_label") and self.final_label:
            self.final_label.hide()

        import subprocess
        import sys
        import os
        from PyQt6.QtWidgets import QApplication

        # --- Progress-Bar Feedback (Neon-Design) ---
        pbar = getattr(self, "progress_bar", None)
        lang = str(getattr(self, "LANG", "de")).lower()[:2]
        reboot_txt = _build_menu_text(self, 'restarting')

        if pbar:
            # Dein spezifisches Stylesheet (Dunkel, 20px, Neon-Gradient)
            rainbow = (
                "qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0, "
                "stop:0 #FF00FF, stop:0.5 #00FFFF, stop:1 #39FF14)"
            )
            pbar.setStyleSheet(f"""
                QProgressBar {{
                    border: 2px solid #444444;
                    border-radius: 8px;
                    background-color: #0A0A0A;
                    color: black;
                    text-align: center;
                    font-weight: 900;
                    font-size: 20px;
                    min-height: 35px;
                }}
                QProgressBar::chunk {{
                    background-color: {rainbow};
                    border-radius: 6px;
                }}
            """)
            pbar.setValue(100)
            pbar.setFormat(reboot_txt)
            pbar.show()
            QApplication.processEvents()

        # Speichern vor dem Exit
        try:
            if hasattr(self, "cfg"):
                self.cfg["language"] = getattr(self, "LANG", "DE").upper()
                if "save_config" in globals():
                    # Zugriff auf die globale save_config Funktion
                    globals()["save_config"](self.cfg)
        except:
            pass

        # Sound abspielen
        # Neustart-Sound
        sound_manager = getattr(self, "sound_manager", None)
        if sound_manager and sound_manager.enabled:
            sound_manager.exit_sound.play()
            QApplication.processEvents()

        # PFAD-FIX für Windows (Leerzeichen in 'Program Files' etc.)
        python = sys.executable
        script = os.path.realpath(sys.argv[0]) # Nutzt sys.argv[0] für den korrekten Skript-Einstiegspunkt
        
        # --- FIX FÜR WINDOWS NEUSTART (Entkopplung des Prozesses) ---
        creation_flags = 0
        if platform.system() == "Windows":
            # Verhindert, dass der neue Prozess an der sterbenden alten CMD-Instanz hängen bleibt
            creation_flags = subprocess.CREATE_NEW_PROCESS_GROUP

        try:
            subprocess.Popen(
                [python, script] + sys.argv[1:],
                cwd=os.path.dirname(script),
                creationflags=creation_flags
            )
        except (OSError, ValueError):
            try:
                subprocess.Popen([python, script], cwd=os.path.dirname(script),
                                 creationflags=creation_flags)
            except (OSError, ValueError) as exc:
                QMessageBox.critical(self, _build_menu_text(self, 'restart_failed'), str(exc))
                return False
        from PyQt6.QtCore import QTimer
        QTimer.singleShot(800 if sound_manager and sound_manager.enabled else 0, QApplication.quit)
        return True
