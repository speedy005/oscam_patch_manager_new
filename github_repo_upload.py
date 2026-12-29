"""OSCam Patch Manager module fragment: Repository upload and remote integration."""

# Explicit module imports (kept broad for compatibility with legacy callbacks).
import ctypes
import glob
import importlib.util
import io
import json
import locale
import os
import platform
import random
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import zipfile
from PyQt6.QtCore import QDateTime, QEasingCurve, QObject, QPoint, QPropertyAnimation, QRect, QSize, QThread, QTime, QTimer, QUrl, Qt, pyqtProperty, pyqtSignal
from PyQt6.QtGui import QColor, QFont, QIcon, QPainter, QPen, QPolygon, QTextCursor
from PyQt6.QtWidgets import QApplication, QCheckBox, QDialog, QDialogButtonBox, QFileDialog, QFormLayout, QFrame, QGraphicsColorizeEffect, QGridLayout, QGroupBox, QHBoxLayout, QLabel, QLayout, QLineEdit, QMessageBox, QProgressBar, QPushButton, QSizePolicy, QSlider, QTextEdit, QVBoxLayout, QWidget, QWidgetItem
from datetime import datetime, timezone

from git_compat import PATCH_DIFF

from translations import TEXTS
from workers import safe_play
from gui_diagnostic_text import diagnostic
from application_services import ServiceError
from patch_format import load_github_config
from oscam_source_integration import EMU_VERSIONS, resolve_current_oscam_base
from oscam_upload_pair import prepare_pair
from paths import PATCH_EMU_GIT_DIR, PATCH_FILE

# ===================== GITHUB UPLOAD OSCAM-EMU FOLDER =====================

_GITHUB_REPO_TEXTS = {'de': {'unknown_git_error': 'Unbekannter Git-Fehler',
        'prepare': '⏳ GitHub-Upload wird vorbereitet...',
        'invalid_config': 'GitHub-Konfiguration ist ungültig.',
        'credentials_missing': 'GitHub Username oder Token fehlt in der Config.',
        'identity_missing': 'Git user.name oder user.email fehlt in der Config.',
        'source_missing': 'Quellordner existiert nicht: {source_dir}',
        'invalid_branch': 'Ungültiger Git-Branch.',
        'configured_branch_invalid': 'Der konfigurierte Git-Branch ist ungültig.',
        'not_repository': 'Der OSCam-Emu-Quellordner ist kein Git-Repository.',
        'not_repository_root': 'Der konfigurierte Quellordner ist nicht die Repository-Wurzel.',
        'source_modified': 'Das Quellrepository enthält inhaltliche Änderungen. Upload aus '
                           'Sicherheitsgründen abgebrochen.',
        'untracked_check_failed': 'Unversionierte Dateien konnten nicht geprüft werden.',
        'untracked_present': 'Das Quellrepository enthält unversionierte Dateien. Bitte zuerst prüfen.',
        'source_commit_failed': 'Quell-Commit konnte nicht ermittelt werden.',
        'wiki_check_failed': 'Wiki-Submodul konnte nicht geprüft werden.',
        'check_target': '🔎 GitHub-Ziel wird geprüft...',
        'source_label': 'Quelle: {source_dir}',
        'target_label': 'GitHub-Ziel: {target_url}',
        'branch_label': 'Branch: {branch}',
        'branch_missing': "Der GitHub-Branch '{branch}' existiert nicht. Es wird kein neuer Branch "
                          'automatisch angelegt.',
        'clone_progress': '📥 GitHub-Repository wird temporär geklont...',
        'remote_changed_clone': 'GitHub wurde während des Klonens verändert. Bitte Upload erneut starten.',
        'prepare_source': '📦 OSCam-Emu-Quellstand wird vorbereitet...',
        'archive_path_invalid': 'Ungültiger Pfad im Quellarchiv.',
        'already_current': 'ℹ️ Keine Änderungen – GitHub ist bereits aktuell.',
        'nothing_to_upload': 'Keine Änderungen zum Hochladen.',
        'staged_check_failed': 'Änderungen im temporären Klon konnten nicht geprüft werden.',
        'create_commit': '📝 Upload-Commit wird erstellt...',
        'check_before_push': '🔐 GitHub-Stand wird vor dem Push erneut geprüft...',
        'remote_changed_push': 'GitHub wurde zwischenzeitlich verändert. Der Push wurde zum Schutz vor '
                               'Überschreiben abgebrochen.',
        'push_progress': '🚀 Änderungen werden zu GitHub übertragen...',
        'verify_upload': '🔍 Upload wird überprüft...',
        'verification_failed': 'Push wurde ausgeführt, aber die abschließende GitHub-Prüfung stimmt nicht '
                               'mit dem lokalen Commit überein.',
        'commit_label': 'GitHub-Commit: {final_sha}',
        'source_unchanged': 'Das lokale Quellrepository wurde nicht verändert.',
        'upload_error': 'Upload-Fehler: {message}'},
 'en': {'unknown_git_error': 'Unknown Git error',
        'prepare': '⏳ Preparing GitHub upload...',
        'invalid_config': 'GitHub configuration is invalid.',
        'credentials_missing': 'GitHub username or token is missing from the configuration.',
        'identity_missing': 'Git user.name or user.email is missing from the configuration.',
        'source_missing': 'Source directory does not exist: {source_dir}',
        'invalid_branch': 'Invalid Git branch.',
        'configured_branch_invalid': 'The configured Git branch is invalid.',
        'not_repository': 'The OSCam-Emu source directory is not a Git repository.',
        'not_repository_root': 'The configured source directory is not the repository root.',
        'source_modified': 'The source repository contains content changes. Upload aborted for safety.',
        'untracked_check_failed': 'Untracked files could not be checked.',
        'untracked_present': 'The source repository contains untracked files. Please review them first.',
        'source_commit_failed': 'Could not determine the source commit.',
        'wiki_check_failed': 'Could not check the wiki submodule.',
        'check_target': '🔎 Checking GitHub target...',
        'source_label': 'Source: {source_dir}',
        'target_label': 'GitHub target: {target_url}',
        'branch_label': 'Branch: {branch}',
        'branch_missing': "The GitHub branch '{branch}' does not exist. No new branch will be created "
                          'automatically.',
        'clone_progress': '📥 Temporarily cloning GitHub repository...',
        'remote_changed_clone': 'GitHub changed during cloning. Please restart the upload.',
        'prepare_source': '📦 Preparing OSCam-Emu source snapshot...',
        'archive_path_invalid': 'Invalid path in the source archive.',
        'already_current': 'ℹ️ No changes – GitHub is already up to date.',
        'nothing_to_upload': 'No changes to upload.',
        'staged_check_failed': 'Could not check changes in the temporary clone.',
        'create_commit': '📝 Creating upload commit...',
        'check_before_push': '🔐 Rechecking GitHub state before push...',
        'remote_changed_push': 'GitHub has changed in the meantime. Push aborted to prevent overwriting.',
        'push_progress': '🚀 Pushing changes to GitHub...',
        'verify_upload': '🔍 Verifying upload...',
        'verification_failed': 'Push was performed, but the final GitHub verification does not match the '
                               'local commit.',
        'commit_label': 'GitHub commit: {final_sha}',
        'source_unchanged': 'The local source repository was not modified.',
        'upload_error': 'Upload error: {message}'},
 'it': {'unknown_git_error': 'Errore Git sconosciuto',
        'prepare': '⏳ Preparazione del caricamento su GitHub...',
        'invalid_config': 'La configurazione GitHub non è valida.',
        'credentials_missing': 'Nome utente o token GitHub mancante nella configurazione.',
        'identity_missing': 'Git user.name o user.email mancante nella configurazione.',
        'source_missing': 'La cartella sorgente non esiste: {source_dir}',
        'invalid_branch': 'Branch Git non valido.',
        'configured_branch_invalid': 'Il branch Git configurato non è valido.',
        'not_repository': 'La cartella sorgente OSCam-Emu non è un repository Git.',
        'not_repository_root': 'La cartella sorgente configurata non è la radice del repository.',
        'source_modified': 'Il repository sorgente contiene modifiche al contenuto. Caricamento interrotto '
                           'per sicurezza.',
        'untracked_check_failed': 'Impossibile verificare i file non tracciati.',
        'untracked_present': 'Il repository sorgente contiene file non tracciati. Verificarli prima di '
                             'procedere.',
        'source_commit_failed': 'Impossibile determinare il commit sorgente.',
        'wiki_check_failed': 'Impossibile verificare il sottomodulo wiki.',
        'check_target': '🔎 Verifica della destinazione GitHub...',
        'source_label': 'Origine: {source_dir}',
        'target_label': 'Destinazione GitHub: {target_url}',
        'branch_label': 'Branch: {branch}',
        'branch_missing': "Il branch GitHub '{branch}' non esiste. Non verrà creato automaticamente un nuovo "
                          'branch.',
        'clone_progress': '📥 Clonazione temporanea del repository GitHub...',
        'remote_changed_clone': 'GitHub è stato modificato durante la clonazione. Riavviare il caricamento.',
        'prepare_source': '📦 Preparazione dello stato sorgente OSCam-Emu...',
        'archive_path_invalid': "Percorso non valido nell'archivio sorgente.",
        'already_current': 'ℹ️ Nessuna modifica – GitHub è già aggiornato.',
        'nothing_to_upload': 'Nessuna modifica da caricare.',
        'staged_check_failed': 'Impossibile verificare le modifiche nel clone temporaneo.',
        'create_commit': '📝 Creazione del commit di caricamento...',
        'check_before_push': '🔐 Nuova verifica dello stato GitHub prima del push...',
        'remote_changed_push': 'GitHub è stato modificato nel frattempo. Push interrotto per evitare '
                               'sovrascritture.',
        'push_progress': '🚀 Invio delle modifiche a GitHub...',
        'verify_upload': '🔍 Verifica del caricamento...',
        'verification_failed': 'Il push è stato eseguito, ma la verifica finale di GitHub non corrisponde al '
                               'commit locale.',
        'commit_label': 'Commit GitHub: {final_sha}',
        'source_unchanged': 'Il repository sorgente locale non è stato modificato.',
        'upload_error': 'Errore di caricamento: {message}'},
 'gr': {'unknown_git_error': 'Άγνωστο σφάλμα Git',
        'prepare': '⏳ Προετοιμασία μεταφόρτωσης στο GitHub...',
        'invalid_config': 'Η διαμόρφωση GitHub δεν είναι έγκυρη.',
        'credentials_missing': 'Λείπει το όνομα χρήστη ή το διακριτικό GitHub από τη διαμόρφωση.',
        'identity_missing': 'Λείπει το Git user.name ή user.email από τη διαμόρφωση.',
        'source_missing': 'Ο φάκελος προέλευσης δεν υπάρχει: {source_dir}',
        'invalid_branch': 'Μη έγκυρος κλάδος Git.',
        'configured_branch_invalid': 'Ο διαμορφωμένος κλάδος Git δεν είναι έγκυρος.',
        'not_repository': 'Ο φάκελος προέλευσης OSCam-Emu δεν είναι αποθετήριο Git.',
        'not_repository_root': 'Ο διαμορφωμένος φάκελος προέλευσης δεν είναι η ρίζα του αποθετηρίου.',
        'source_modified': 'Το αποθετήριο προέλευσης περιέχει αλλαγές περιεχομένου. Η μεταφόρτωση ακυρώθηκε '
                           'για λόγους ασφαλείας.',
        'untracked_check_failed': 'Δεν ήταν δυνατός ο έλεγχος των μη παρακολουθούμενων αρχείων.',
        'untracked_present': 'Το αποθετήριο προέλευσης περιέχει μη παρακολουθούμενα αρχεία. Ελέγξτε τα '
                             'πρώτα.',
        'source_commit_failed': 'Δεν ήταν δυνατός ο προσδιορισμός του commit προέλευσης.',
        'wiki_check_failed': 'Δεν ήταν δυνατός ο έλεγχος της υπομονάδας wiki.',
        'check_target': '🔎 Έλεγχος προορισμού GitHub...',
        'source_label': 'Προέλευση: {source_dir}',
        'target_label': 'Προορισμός GitHub: {target_url}',
        'branch_label': 'Κλάδος: {branch}',
        'branch_missing': "Ο κλάδος GitHub '{branch}' δεν υπάρχει. Δεν θα δημιουργηθεί αυτόματα νέος κλάδος.",
        'clone_progress': '📥 Προσωρινή κλωνοποίηση του αποθετηρίου GitHub...',
        'remote_changed_clone': 'Το GitHub άλλαξε κατά την κλωνοποίηση. Ξεκινήστε ξανά τη μεταφόρτωση.',
        'prepare_source': '📦 Προετοιμασία στιγμιότυπου πηγαίου κώδικα OSCam-Emu...',
        'archive_path_invalid': 'Μη έγκυρη διαδρομή στο αρχείο προέλευσης.',
        'already_current': 'ℹ️ Καμία αλλαγή – το GitHub είναι ήδη ενημερωμένο.',
        'nothing_to_upload': 'Δεν υπάρχουν αλλαγές προς μεταφόρτωση.',
        'staged_check_failed': 'Δεν ήταν δυνατός ο έλεγχος αλλαγών στον προσωρινό κλώνο.',
        'create_commit': '📝 Δημιουργία commit μεταφόρτωσης...',
        'check_before_push': '🔐 Επανέλεγχος της κατάστασης GitHub πριν από το push...',
        'remote_changed_push': 'Το GitHub άλλαξε στο μεταξύ. Το push ακυρώθηκε για την αποφυγή '
                               'αντικατάστασης δεδομένων.',
        'push_progress': '🚀 Αποστολή αλλαγών στο GitHub...',
        'verify_upload': '🔍 Επαλήθευση μεταφόρτωσης...',
        'verification_failed': 'Το push εκτελέστηκε, αλλά η τελική επαλήθευση GitHub δεν συμφωνεί με το '
                               'τοπικό commit.',
        'commit_label': 'Commit GitHub: {final_sha}',
        'source_unchanged': 'Το τοπικό αποθετήριο προέλευσης δεν τροποποιήθηκε.',
        'upload_error': 'Σφάλμα μεταφόρτωσης: {message}'},
 'pl': {'unknown_git_error': 'Nieznany błąd Git',
        'prepare': '⏳ Przygotowywanie przesyłania do GitHub...',
        'invalid_config': 'Konfiguracja GitHub jest nieprawidłowa.',
        'credentials_missing': 'Brak nazwy użytkownika lub tokenu GitHub w konfiguracji.',
        'identity_missing': 'Brak Git user.name lub user.email w konfiguracji.',
        'source_missing': 'Katalog źródłowy nie istnieje: {source_dir}',
        'invalid_branch': 'Nieprawidłowa gałąź Git.',
        'configured_branch_invalid': 'Skonfigurowana gałąź Git jest nieprawidłowa.',
        'not_repository': 'Katalog źródłowy OSCam-Emu nie jest repozytorium Git.',
        'not_repository_root': 'Skonfigurowany katalog źródłowy nie jest katalogiem głównym repozytorium.',
        'source_modified': 'Repozytorium źródłowe zawiera zmiany treści. Przesyłanie przerwano ze względów '
                           'bezpieczeństwa.',
        'untracked_check_failed': 'Nie udało się sprawdzić nieśledzonych plików.',
        'untracked_present': 'Repozytorium źródłowe zawiera nieśledzone pliki. Najpierw je sprawdź.',
        'source_commit_failed': 'Nie udało się ustalić commitu źródłowego.',
        'wiki_check_failed': 'Nie udało się sprawdzić podmodułu wiki.',
        'check_target': '🔎 Sprawdzanie celu GitHub...',
        'source_label': 'Źródło: {source_dir}',
        'target_label': 'Cel GitHub: {target_url}',
        'branch_label': 'Gałąź: {branch}',
        'branch_missing': "Gałąź GitHub '{branch}' nie istnieje. Nowa gałąź nie zostanie utworzona "
                          'automatycznie.',
        'clone_progress': '📥 Tymczasowe klonowanie repozytorium GitHub...',
        'remote_changed_clone': 'GitHub zmienił się podczas klonowania. Uruchom przesyłanie ponownie.',
        'prepare_source': '📦 Przygotowywanie stanu źródłowego OSCam-Emu...',
        'archive_path_invalid': 'Nieprawidłowa ścieżka w archiwum źródłowym.',
        'already_current': 'ℹ️ Brak zmian – GitHub jest już aktualny.',
        'nothing_to_upload': 'Brak zmian do przesłania.',
        'staged_check_failed': 'Nie udało się sprawdzić zmian w tymczasowym klonie.',
        'create_commit': '📝 Tworzenie commitu do przesłania...',
        'check_before_push': '🔐 Ponowne sprawdzanie stanu GitHub przed push...',
        'remote_changed_push': 'GitHub zmienił się w międzyczasie. Push przerwano, aby zapobiec nadpisaniu.',
        'push_progress': '🚀 Przesyłanie zmian do GitHub...',
        'verify_upload': '🔍 Weryfikowanie przesyłania...',
        'verification_failed': 'Push wykonano, ale końcowa weryfikacja GitHub nie odpowiada lokalnemu '
                               'commitowi.',
        'commit_label': 'Commit GitHub: {final_sha}',
        'source_unchanged': 'Lokalne repozytorium źródłowe nie zostało zmienione.',
        'upload_error': 'Błąd przesyłania: {message}'},
 'tr': {'unknown_git_error': 'Bilinmeyen Git hatası',
        'prepare': '⏳ GitHub yüklemesi hazırlanıyor...',
        'invalid_config': 'GitHub yapılandırması geçersiz.',
        'credentials_missing': 'Yapılandırmada GitHub kullanıcı adı veya erişim belirteci eksik.',
        'identity_missing': 'Yapılandırmada Git user.name veya user.email eksik.',
        'source_missing': 'Kaynak klasör mevcut değil: {source_dir}',
        'invalid_branch': 'Geçersiz Git dalı.',
        'configured_branch_invalid': 'Yapılandırılan Git dalı geçersiz.',
        'not_repository': 'OSCam-Emu kaynak klasörü bir Git deposu değil.',
        'not_repository_root': 'Yapılandırılan kaynak klasör deponun kök dizini değil.',
        'source_modified': 'Kaynak depo içerik değişiklikleri içeriyor. Yükleme güvenlik nedeniyle iptal '
                           'edildi.',
        'untracked_check_failed': 'İzlenmeyen dosyalar kontrol edilemedi.',
        'untracked_present': 'Kaynak depo izlenmeyen dosyalar içeriyor. Önce bunları kontrol edin.',
        'source_commit_failed': 'Kaynak commit belirlenemedi.',
        'wiki_check_failed': 'Wiki alt modülü kontrol edilemedi.',
        'check_target': '🔎 GitHub hedefi kontrol ediliyor...',
        'source_label': 'Kaynak: {source_dir}',
        'target_label': 'GitHub hedefi: {target_url}',
        'branch_label': 'Dal: {branch}',
        'branch_missing': "'{branch}' GitHub dalı mevcut değil. Otomatik olarak yeni dal oluşturulmayacak.",
        'clone_progress': '📥 GitHub deposu geçici olarak klonlanıyor...',
        'remote_changed_clone': 'Klonlama sırasında GitHub değişti. Yüklemeyi yeniden başlatın.',
        'prepare_source': '📦 OSCam-Emu kaynak anlık görüntüsü hazırlanıyor...',
        'archive_path_invalid': 'Kaynak arşivinde geçersiz yol.',
        'already_current': 'ℹ️ Değişiklik yok – GitHub zaten güncel.',
        'nothing_to_upload': 'Yüklenecek değişiklik yok.',
        'staged_check_failed': 'Geçici klondaki değişiklikler kontrol edilemedi.',
        'create_commit': "📝 Yükleme commit'i oluşturuluyor...",
        'check_before_push': '🔐 Push öncesinde GitHub durumu yeniden kontrol ediliyor...',
        'remote_changed_push': 'GitHub bu sırada değişti. Üzerine yazmayı önlemek için push iptal edildi.',
        'push_progress': "🚀 Değişiklikler GitHub'a gönderiliyor...",
        'verify_upload': '🔍 Yükleme doğrulanıyor...',
        'verification_failed': 'Push gerçekleştirildi ancak son GitHub doğrulaması yerel commit ile '
                               'eşleşmiyor.',
        'commit_label': 'GitHub commit: {final_sha}',
        'source_unchanged': 'Yerel kaynak depo değiştirilmedi.',
        'upload_error': 'Yükleme hatası: {message}'}}

def _github_repo_text(language, text_key, **kwargs):
    lang = str(language or "de").strip().lower()[:2]
    if lang == "el":
        lang = "gr"
    if lang not in _GITHUB_REPO_TEXTS:
        lang = "en"
    return _GITHUB_REPO_TEXTS[lang][text_key].format(**kwargs)


def github_upload_oscam_emu_folder(
    gui_instance=None,
    info_widget=None,
    progress_callback=None
):
    """
    Prepare both branches from the applied and validated OSCam patch.
    """

    import os
    import shutil
    import subprocess
    import tempfile

    from PyQt6.QtWidgets import QApplication, QMessageBox, QTextEdit, QWidget

    target_url = "https://github.com/speedy005/Oscam-emu.git"
    branches = ("master", *(f"emu-{version}" for version in EMU_VERSIONS))
    workflow_path = b".github/workflows/create-patch.yml"
    emu_header = "module-emulator-osemu.h"
    lang = str(getattr(gui_instance, "LANG", "de")).lower()[:2]
    texts = TEXTS.get("gr" if lang == "el" else lang, TEXTS["en"])
    source_dir = os.path.abspath(os.path.expanduser(str(PATCH_EMU_GIT_DIR or "")))

    widget = info_widget or getattr(gui_instance, "info_text", None)
    pbar = getattr(gui_instance, "progress_bar", None)
    is_de = lang == "de"

    temp_root = None
    askpass_dir = None
    env = None
    last_progress = 0

    def tr(key, de_text, en_text):
        try:
            value = TEXTS.get(lang, {}).get(key)
            if value:
                return value
        except Exception:
            pass
        return de_text if is_de else en_text

    def log(message, level="info"):
        try:
            if gui_instance and hasattr(gui_instance, "append_info"):
                gui_instance.append_info(widget, str(message), level)
            elif isinstance(widget, QTextEdit):
                color = {
                    "success": "#39FF14",
                    "warning": "orange",
                    "error": "red"
                }.get(level, "gray")
                widget.append(
                    f'<span style="color:{color}">{message}</span>'
                )
        except Exception:
            pass

        try:
            QApplication.processEvents()
        except Exception:
            pass

    def progress(value, message=None, error=False):
        nonlocal last_progress
        last_progress = value

        try:
            if pbar:
                color = "#FF0000" if error else "#00FFFF"
                pbar.setStyleSheet(
                    "QProgressBar {"
                    "border:2px solid #444;border-radius:8px;"
                    "background:#0A0A0A;color:white;"
                    "text-align:center;font-weight:bold;"
                    "min-height:35px;}"
                    f"QProgressBar::chunk {{background:{color};}}"
                )
                pbar.setValue(int(value))
                pbar.setFormat(message or f"{value}%")
                pbar.show()
        except Exception:
            pass

        if progress_callback:
            try:
                progress_callback(value)
            except Exception:
                pass

        try:
            QApplication.processEvents()
        except Exception:
            pass

    def run_git(args, cwd, check=True):
        result = subprocess.run(
            ["git"] + list(args),
            cwd=cwd,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace", timeout=600,
        )
        if check and result.returncode != 0:
            message = (result.stderr or result.stdout or _github_repo_text(getattr(gui_instance, "LANG", "de"), 'unknown_git_error')).strip()
            raise RuntimeError(message)
        return result

    def remote_refs(cwd):
        refs = {f"refs/heads/{branch}": branch for branch in branches}
        result = run_git(["ls-remote", "--refs", target_url, *refs], cwd)
        return {
            refs[ref]: sha for sha, ref in
            (line.split() for line in result.stdout.splitlines())
        }

    def verify_remote(cwd):
        for args in (["remote", "get-url", "origin"],
                     ["remote", "get-url", "--push", "--all", "origin"]):
            url = run_git(args, cwd).stdout.strip().removesuffix("/").removesuffix(".git")
            if url.casefold() != target_url.removesuffix(".git").casefold():
                raise RuntimeError(texts["emu_sources_wrong_remote"])

    def confirm_upload():
        parent = gui_instance if isinstance(gui_instance, QWidget) else None
        dialog = QMessageBox(QMessageBox.Icon.Question, texts["github_upload_emu"],
                             texts["emu_sources_confirm"], parent=parent)
        buttons = QMessageBox.StandardButton
        dialog.setStandardButtons(buttons.Yes | buttons.No)
        dialog.setDefaultButton(buttons.No)
        dialog.button(buttons.Yes).setText(texts["yes"])
        dialog.button(buttons.No).setText(texts["no"])
        return dialog.exec() == buttons.Yes

    def cleanup():
        nonlocal temp_root, askpass_dir, env

        if env is not None:
            for key in (
                "OSC_GITHUB_USERNAME",
                "OSC_GITHUB_TOKEN",
                "GIT_USERNAME",
                "GIT_ASKPASS"
            ):
                env.pop(key, None)

        if temp_root and os.path.isdir(temp_root):
            shutil.rmtree(temp_root, ignore_errors=True)

        if askpass_dir and os.path.isdir(askpass_dir):
            shutil.rmtree(askpass_dir, ignore_errors=True)

        temp_root = None
        askpass_dir = None
        env = None

    def play_sound(success):
        try:
            safe_play("complete.oga" if success else "dialog-error.oga")
        except Exception:
            pass

    from patch_plan import PATCH_CHOICES, approval_message
    if not {"speedy-802", "speedy-803"}.issubset(PATCH_CHOICES):
        log(approval_message(lang, upload=True), "error")
        return False

    try:
        if gui_instance and hasattr(gui_instance, "hide_final_label"):
            try:
                gui_instance.hide_final_label()
            except Exception:
                pass

        progress(5, _github_repo_text(getattr(gui_instance, "LANG", "de"), 'prepare'))

        cfg = load_github_config()
        if not isinstance(cfg, dict):
            raise RuntimeError(_github_repo_text(getattr(gui_instance, "LANG", "de"), 'invalid_config'))

        username = str(cfg.get("username") or "").strip()
        token = str(cfg.get("token") or "").strip()
        user_name = str(cfg.get("user_name") or "").strip()
        user_email = str(cfg.get("user_email") or "").strip()

        if not username or not token:
            raise RuntimeError(_github_repo_text(getattr(gui_instance, "LANG", "de"), 'credentials_missing'))

        if not user_name or not user_email:
            raise RuntimeError(_github_repo_text(getattr(gui_instance, "LANG", "de"), 'identity_missing'))

        if not source_dir or not os.path.isdir(source_dir):
            raise RuntimeError(_github_repo_text(getattr(gui_instance, "LANG", "de"), 'source_missing', source_dir=source_dir))

        # Sicherstellen, dass die Quelle tatsächlich ein Git-Repository ist.
        source_top = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            cwd=source_dir,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        if source_top.returncode != 0:
            raise RuntimeError(_github_repo_text(getattr(gui_instance, "LANG", "de"), 'not_repository'))

        if os.path.realpath(source_top.stdout.strip()) != os.path.realpath(source_dir):
            raise RuntimeError(_github_repo_text(getattr(gui_instance, "LANG", "de"), 'not_repository_root'))

        # Inhaltliche Änderungen und unversionierte Dateien nicht stillschweigend hochladen.
        diff_check = subprocess.run(
            ["git", "diff", "--ignore-space-at-eol", "--quiet", "HEAD", "--"],
            cwd=source_dir
        )
        if diff_check.returncode != 0:
            raise RuntimeError(
                _github_repo_text(getattr(gui_instance, "LANG", "de"), 'source_modified')
            )

        untracked = subprocess.run(
            ["git", "ls-files", "--others", "--exclude-standard"],
            cwd=source_dir,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        if untracked.returncode != 0:
            raise RuntimeError(_github_repo_text(getattr(gui_instance, "LANG", "de"), 'untracked_check_failed'))
        if untracked.stdout.strip():
            raise RuntimeError(
                _github_repo_text(getattr(gui_instance, "LANG", "de"), 'untracked_present')
            )

        source_head = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=source_dir,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        if source_head.returncode != 0:
            raise RuntimeError(_github_repo_text(getattr(gui_instance, "LANG", "de"), 'source_commit_failed'))
        source_head = source_head.stdout.strip()

        import re

        from patch_names import active
        from paths import APP_PATHS
        from portable_patch_files import selected_patch
        patch_bytes = selected_patch(active(APP_PATHS, gui_instance), gui_instance)
        patch_header = patch_bytes.split(b"diff --git ", 1)[0]

        def required_header_sha(name):
            matches = re.findall(
                rb"(?m)^" + re.escape(name)
                + rb": ([0-9a-f]{40})\r?$",
                patch_header
            )
            if len(matches) != 1:
                raise RuntimeError(
                    diagnostic(lang, "Missing or ambiguous patch header") + ": "
                    + name.decode("ascii")
                )
            return matches[0].decode("ascii")

        expected_source_tree = required_header_sha(
            b"patch validated tree"
        )

        expected_source_base = required_header_sha(
            b"patch base commit"
        )

        source_info = subprocess.run(
            ["git", "show", "-s", "--format=%T%n%P", source_head],
            cwd=source_dir,
            capture_output=True,
            text=True,
            check=True,
            timeout=60
        ).stdout.strip().splitlines()

        if source_info != [expected_source_tree, expected_source_base]:
            raise RuntimeError(
                diagnostic(lang, "Upload stopped. Source tree or OSCam base differs from the verified patch.")
            )

        log(diagnostic(lang, "Validated source tree and OSCam base confirmed."), "success")

        # ASKPASS ausschließlich im temporären Verzeichnis.
        temp_root = tempfile.mkdtemp(prefix="oscam_emu_upload_")
        askpass_dir = os.path.join(temp_root, "askpass")
        os.makedirs(askpass_dir)

        askpass_script = os.path.join(askpass_dir, "askpass.py")
        with open(askpass_script, "w", encoding="utf-8") as handle:
            handle.write(
                "import os, sys\n"
                "p = ' '.join(sys.argv[1:]).lower()\n"
                "if 'username' in p or 'user' in p:\n"
                "    print(os.environ.get('OSC_GITHUB_USERNAME', ''), end='')\n"
                "else:\n"
                "    print(os.environ.get('OSC_GITHUB_TOKEN', ''), end='')\n"
            )

        if os.name == "nt":
            askpass = os.path.join(askpass_dir, "askpass.cmd")
            with open(askpass, "w", encoding="utf-8") as handle:
                handle.write(
                    "@echo off\r\n"
                    f'"{sys.executable}" "{askpass_script}" %*\r\n'
                )
        else:
            askpass = os.path.join(askpass_dir, "askpass.sh")
            with open(askpass, "w", encoding="utf-8") as handle:
                handle.write(
                    "#!/bin/sh\n"
                    f'exec "{sys.executable}" "{askpass_script}" "$@"\n'
                )
            os.chmod(askpass, 0o700)

        env = os.environ.copy()
        env.update({
            "OSC_GITHUB_USERNAME": username,
            "OSC_GITHUB_TOKEN": token,
            "GIT_USERNAME": username,
            "GIT_ASKPASS": askpass,
            "GIT_ASKPASS_REQUIRE": "force",
            "GIT_TERMINAL_PROMPT": "0"
        })

        progress(15, _github_repo_text(getattr(gui_instance, "LANG", "de"), 'check_target'))
        log(_github_repo_text(getattr(gui_instance, "LANG", "de"), 'source_label', source_dir=source_dir))
        log(_github_repo_text(getattr(gui_instance, "LANG", "de"), 'target_label', target_url=target_url))
        initial = remote_refs(temp_root)
        if "master" not in initial:
            raise RuntimeError(_github_repo_text(lang, "branch_missing", branch="master"))

        repo_dir = os.path.join(temp_root, "github_worktree")
        progress(25, _github_repo_text(lang, "clone_progress"))
        run_git(["clone", "--no-checkout", "--branch", "master", target_url, repo_dir], temp_root)
        verify_remote(repo_dir)
        for branch in branches:
            head = run_git(["rev-parse", "--verify", f"refs/remotes/origin/{branch}"],
                           repo_dir, check=False)
            cloned = head.stdout.strip() if head.returncode == 0 else None
            if cloned != initial.get(branch):
                raise RuntimeError(_github_repo_text(lang, "remote_changed_clone"))

        master = initial["master"]
        workflow = run_git(["show", f"{master}:{workflow_path.decode()}"], repo_dir, check=False)
        if workflow.returncode or not all(
            marker in workflow.stdout
            for marker in ("refs/heads/emu-802", "refs/heads/emu-803", "OSCam-Base", "verify_upstream_heads")
        ):
            raise RuntimeError(texts["emu_sources_workflow_missing"])

        def verify_patch_base():
            active_base, _ = resolve_current_oscam_base(repo_dir, log=log)
            if active_base != expected_source_base:
                raise RuntimeError(tr(
                    "emu_sources_stale_base",
                    "Der Patch basiert auf {built}, aktuell bestätigt ist {current}. "
                    "Bitte den Patch mit automatischer Basiswahl neu erstellen und anwenden.",
                    "The patch was built on {built}, but the verified current base is {current}. "
                    "Create and apply a new patch using automatic base selection.",
                ).format(built=expected_source_base, current=active_base))

        verify_patch_base()
        progress(40, _github_repo_text(lang, "prepare_source"))
        run_git(["fetch", "--no-tags", "--no-recurse-submodules", source_dir, source_head], repo_dir)
        try:
            variant_trees = prepare_pair(repo_dir, expected_source_base, expected_source_tree, patch_bytes)
        except ValueError as exc:
            raise RuntimeError(f"{texts['emu_sources_tree_mismatch']} ({exc})") from exc
        if set(variant_trees) != set(EMU_VERSIONS) or expected_source_tree not in variant_trees.values():
            raise RuntimeError(texts["emu_sources_tree_mismatch"])
        # Legacy pairs differ only in EMU_VERSION. Variant patches have two
        # independently verified layouts, including different feature sets.
        if not any(line.startswith(b"patch variant:") for line in patch_header.splitlines()):
            pair_difference = run_git(
                ["diff", "--name-only", variant_trees[802], variant_trees[803]], repo_dir
            ).stdout.splitlines()
            if pair_difference != [emu_header]:
                raise RuntimeError(texts["emu_sources_tree_mismatch"])

        versions = []
        for ref in (expected_source_base, expected_source_tree):
            globals_header = run_git(["show", f"{ref}:globals.h"], repo_dir).stdout
            definitions = re.findall(r"(?m)^[ \t]*#[ \t]*define[ \t]+CS_VERSION\b([^\r\n]*)",
                                     globals_header)
            if len(definitions) != 1 or not re.fullmatch(r'"[0-9]+\.[0-9]+\.[0-9]+-[0-9]+"',
                                                          definitions[0].strip()):
                raise RuntimeError(texts["emu_sources_tree_mismatch"])
            versions.append(definitions[0].strip())
        if versions[0] != versions[1]:
            raise RuntimeError(texts["emu_sources_tree_mismatch"])

        def tree_entries(tree):
            raw = subprocess.check_output(
                ["git", "ls-tree", "-r", "-z", tree], cwd=repo_dir, env=env, timeout=60
            )
            return {path: metadata for metadata, path in
                    (entry.split(b"\t", 1) for entry in raw.split(b"\0") if entry)}

        def protected(path):
            return path in (b"README.md", b"oscam-emu-banner.png") or path.startswith(b".github/")

        progress(65, _github_repo_text(lang, "create_commit"))
        master_entries = tree_entries(master)
        prepared = {}
        needs_push = False
        for version, tree in variant_trees.items():
            branch = f"emu-{version}"
            old = initial.get(branch)
            parent = old or master
            entries = tree_entries(parent)
            expected = tree_entries(tree)
            if any(path.startswith(b".github/") for path in entries):
                expected = {path: meta for path, meta in expected.items() if not path.startswith(b".github/")}
            expected.update({path: meta for path, meta in entries.items() if protected(path)})
            # Push workflows are loaded from the updated branch. Copy only
            # this workflow from master so both refs run the dual workflow.
            expected[workflow_path] = master_entries[workflow_path]
            run_git(["read-tree", "--empty"], repo_dir)
            index_data = b"".join(meta + b"\t" + path + b"\0"
                                  for path, meta in sorted(expected.items()))
            subprocess.run(
                ["git", "update-index", "-z", "--index-info"], cwd=repo_dir, env=env,
                input=index_data, capture_output=True, check=True, timeout=60
            )
            upload_tree = run_git(["write-tree"], repo_dir).stdout.strip()
            if tree_entries(upload_tree) != expected:
                raise RuntimeError(texts["emu_sources_tree_mismatch"])
            # Use the same exclusions and LF normalization as create-patch.yml.
            diff = subprocess.check_output(
                ["git", *PATCH_DIFF, "--ignore-cr-at-eol", expected_source_base, upload_tree,
                 "--", ".", ":(exclude).github/**", ":(exclude).gitlab/**"],
                cwd=repo_dir, env=env, timeout=60,
            )
            if not diff:
                raise RuntimeError(texts["emu_sources_tree_mismatch"])
            validation_patch = os.path.join(temp_root, f"emu-{version}.patch")
            with open(validation_patch, "wb") as handle:
                handle.write(diff.replace(b"\r\n", b"\n").replace(b"\r", b"\n"))
            run_git(["read-tree", expected_source_base], repo_dir)
            run_git(["apply", "--cached", "--check", "--", validation_patch], repo_dir)

            ancestor = run_git(["merge-base", "--is-ancestor", expected_source_base, parent],
                               repo_dir, check=False)
            if ancestor.returncode not in (0, 1):
                raise RuntimeError(texts["emu_sources_tree_mismatch"])
            parent_tree = run_git(["rev-parse", f"{parent}^{{tree}}"], repo_dir).stdout.strip()
            parents = ["-p", parent]
            if ancestor.returncode:
                parents.extend(("-p", expected_source_base))
            prepared[branch] = (upload_tree, parents)
            recorded_base = run_git(
                ["show", "-s", "--format=%(trailers:key=OSCam-Base,valueonly,unfold)", parent], repo_dir
            ).stdout.strip()
            if not old or upload_tree != parent_tree or ancestor.returncode or recorded_base != expected_source_base:
                needs_push = True

        if not needs_push:
            progress(100, texts["emu_sources_current"])
            log(texts["emu_sources_current"], "success")
            play_sound(True)
            return True

        if not confirm_upload():
            progress(0, texts["emu_sources_cancelled"])
            log(texts["emu_sources_cancelled"])
            return False

        # If either tree changed, both heads must participate in the atomic push.
        pending = {}
        for branch, (tree, parents) in prepared.items():
            commit = run_git(
                ["-c", f"user.name={user_name}", "-c", f"user.email={user_email}",
                 "commit-tree", tree, *parents, "-m", f"Update {branch} source",
                 "-m", f"OSCam-Base: {expected_source_base}"],
                repo_dir,
            ).stdout.strip()
            run_git(["merge-base", "--is-ancestor", expected_source_base, commit], repo_dir)
            pending[branch] = commit

        progress(80, _github_repo_text(lang, "check_before_push"))
        verify_remote(repo_dir)
        if remote_refs(temp_root) != initial:
            raise RuntimeError(_github_repo_text(lang, "remote_changed_push"))

        progress(90, _github_repo_text(lang, "push_progress"))
        verify_patch_base()
        from github_upload_service import GitHubUploadService
        upload_service = GitHubUploadService()
        upload_plan = upload_service.preview(repo_dir, target_url, pending)
        expected_heads = {branch: initial.get(branch) for branch in pending}
        if upload_plan["expected_remote_heads"] != expected_heads:
            raise RuntimeError(_github_repo_text(lang, "remote_changed_push"))
        upload_result = upload_service.upload(
            repo_dir, target_url, pending, upload_plan["confirmation_token"],
            username=username, token=token,
        )
        if not upload_result.get("verified"):
            raise RuntimeError(_github_repo_text(lang, "verification_failed"))

        progress(96, _github_repo_text(lang, "verify_upload"))

        progress(100, texts["emu_sources_uploaded"])
        log(texts["emu_sources_uploaded"], "success")
        for branch, commit in pending.items():
            log(f"{branch}: {commit}", "success")
        play_sound(True)
        return True

    except Exception as exc:
        message = diagnostic(lang, str(exc)) if isinstance(exc, ServiceError) else str(exc)
        try:
            if "token" in locals() and token:
                message = message.replace(token, "***TOKEN***")
            if "username" in locals() and username and token:
                message = message.replace(
                    f"{username}:{token}",
                    f"{username}:***TOKEN***"
                )
        except Exception:
            pass

        progress(
            last_progress,
            tr(
                "github_upload_failed",
                "❌ GitHub-Upload fehlgeschlagen",
                "❌ GitHub upload failed"
            ),
            error=True
        )
        log(_github_repo_text(getattr(gui_instance, "LANG", "de"), 'upload_error', message=message), "error")
        play_sound(False)
        return False

    finally:
        cleanup()


# =====================
# GITHUB CONFIG DIALOG
# =====================

# Kompatibilitäts-Export: Die GUI verwendet run_bash aus diesem Modul.
# Die Implementierung liegt zentral in patch_format, damit sie nicht dupliziert wird.
from patch_format import run_bash  # noqa: E402
