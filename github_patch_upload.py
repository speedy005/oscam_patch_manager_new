"""OSCam Patch Manager module fragment: Patch upload and related GitHub helpers."""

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

from git_manager import git_command
from patch_format import load_github_config, published_patch_version
from paths import PATCH_FILE
from translations import TEXTS
from workers import safe_play
from gui_diagnostic_text import diagnostic
from application_services import ServiceError

_GITHUB_PATCH_ERROR_TEXTS = {'de': {'https_required': 'Die GitHub Repository-URL muss mit https:// beginnen.',
        'patch_file_undefined': 'PATCH_FILE ist nicht definiert.',
        'token_security_error': 'Sicherheitsfehler: GitHub-Token wurde in der Remote-URL erkannt.'},
 'en': {'https_required': 'The GitHub repository URL must start with https://.',
        'patch_file_undefined': 'PATCH_FILE is not defined.',
        'token_security_error': 'Security error: A GitHub token was detected in the remote URL.'},
 'it': {'https_required': "L'URL del repository GitHub deve iniziare con https://.",
        'patch_file_undefined': 'PATCH_FILE non è definito.',
        'token_security_error': "Errore di sicurezza: è stato rilevato un token GitHub nell'URL remoto."},
 'gr': {'https_required': 'Η διεύθυνση URL του αποθετηρίου GitHub πρέπει να αρχίζει με https://.',
        'patch_file_undefined': 'Το PATCH_FILE δεν έχει οριστεί.',
        'token_security_error': 'Σφάλμα ασφαλείας: εντοπίστηκε διακριτικό GitHub στην απομακρυσμένη '
                                'διεύθυνση URL.'},
 'pl': {'https_required': 'Adres URL repozytorium GitHub musi zaczynać się od https://.',
        'patch_file_undefined': 'PATCH_FILE nie jest zdefiniowany.',
        'token_security_error': 'Błąd bezpieczeństwa: wykryto token GitHub w zdalnym adresie URL.'},
 'tr': {'https_required': "GitHub depo URL'si https:// ile başlamalıdır.",
        'patch_file_undefined': 'PATCH_FILE tanımlanmamış.',
        'token_security_error': "Güvenlik hatası: Uzak depo URL'sinde GitHub erişim belirteci algılandı."}}

def _github_patch_error_text(language, key):
    lang = str(language or "de").strip().lower()[:2]

    if lang == "el":
        lang = "gr"

    if lang not in _GITHUB_PATCH_ERROR_TEXTS:
        lang = "en"

    return _GITHUB_PATCH_ERROR_TEXTS[lang][key]


def github_upload_patch_file(
    gui_instance=None,
    info_widget=None,
    progress_callback=None
):
    """
    Lädt PATCH_FILE unter dem Dateinamen der geprüften EMU-Version hoch.
    EMU 803 aktualisiert zusätzlich den bisherigen Standardpatch.

    Sicherheit:
    - GitHub-Token wird NICHT in die Repository-URL geschrieben.
    - Token landet NICHT in .git/config.
    - Authentifizierung erfolgt temporär über GIT_ASKPASS.
    - GIT_TERMINAL_PROMPT=0 verhindert interaktive Abfragen.
    - Token wird nicht absichtlich geloggt.
    - Temporäre ASKPASS-Dateien werden nach dem Upload gelöscht.

    Windows-sicher:
    - Repository wird mit --no-checkout geklont.
    - Problematische Linux-/Unix-Pfade werden unter Windows
      nicht ausgecheckt.
    - Der Index wird aus HEAD übernommen, ohne das Repository auszuchecken.
    - Kein run_bash().
    - Git wird über git_command() ausgeführt.
    """

    from PyQt6.QtWidgets import QTextEdit, QApplication

    import os
    import sys
    import shutil
    import tempfile
    import datetime
    import time
    import stat

    # ------------------------------------------------------------
    # Final Label verstecken
    # ------------------------------------------------------------
    if gui_instance and hasattr(
        gui_instance,
        "hide_final_label"
    ):
        try:
            gui_instance.hide_final_label()
        except Exception:
            pass

    # ------------------------------------------------------------
    # Widget / Sprache
    # ------------------------------------------------------------
    widget = (
        info_widget
        if isinstance(info_widget, QTextEdit)
        else getattr(
            gui_instance,
            "info_text",
            None
        )
    )

    pbar = getattr(
        gui_instance,
        "progress_bar",
        None
    )

    lang = str(
        getattr(gui_instance, "LANG", "de")
    ).lower()[:2]

    progress_texts = {'de': {'start': '⏳ Start...', 'credentials': '❌ Zugangsdaten fehlen', 'missing': '❌ Patch fehlt', 'temp': '📁 Temporäres Verzeichnis...', 'repo': '📥 GitHub-Repository...', 'config': '⚙️ Git-Konfiguration...', 'copy': '📄 Patch kopieren...', 'prepare': '📦 Patch vorbereiten...', 'upload': '🚀 GitHub-Upload...', 'success': '✅ Patch erfolgreich hochgeladen', 'error': '❌ Upload-Fehler'}, 'en': {'start': '⏳ Starting...', 'credentials': '❌ Credentials missing', 'missing': '❌ Patch missing', 'temp': '📁 Temporary directory...', 'repo': '📥 GitHub repository...', 'config': '⚙️ Git configuration...', 'copy': '📄 Copying patch...', 'prepare': '📦 Preparing patch...', 'upload': '🚀 GitHub upload...', 'success': '✅ Patch successfully uploaded', 'error': '❌ Upload error'}, 'it': {'start': '⏳ Avvio...', 'credentials': '❌ Credenziali mancanti', 'missing': '❌ Patch mancante', 'temp': '📁 Directory temporanea...', 'repo': '📥 Repository GitHub...', 'config': '⚙️ Configurazione Git...', 'copy': '📄 Copia della patch...', 'prepare': '📦 Preparazione della patch...', 'upload': '🚀 Caricamento su GitHub...', 'success': '✅ Patch caricata con successo', 'error': '❌ Errore di caricamento'}, 'gr': {'start': '⏳ Έναρξη...', 'credentials': '❌ Λείπουν τα διαπιστευτήρια', 'missing': '❌ Δεν βρέθηκε το patch', 'temp': '📁 Προσωρινός κατάλογος...', 'repo': '📥 Αποθετήριο GitHub...', 'config': '⚙️ Ρύθμιση Git...', 'copy': '📄 Αντιγραφή patch...', 'prepare': '📦 Προετοιμασία patch...', 'upload': '🚀 Μεταφόρτωση στο GitHub...', 'success': '✅ Το patch μεταφορτώθηκε με επιτυχία', 'error': '❌ Σφάλμα μεταφόρτωσης'}, 'pl': {'start': '⏳ Uruchamianie...', 'credentials': '❌ Brak danych logowania', 'missing': '❌ Brak pliku patch', 'temp': '📁 Katalog tymczasowy...', 'repo': '📥 Repozytorium GitHub...', 'config': '⚙️ Konfiguracja Git...', 'copy': '📄 Kopiowanie patch...', 'prepare': '📦 Przygotowywanie patch...', 'upload': '🚀 Przesyłanie do GitHub...', 'success': '✅ Patch został pomyślnie przesłany', 'error': '❌ Błąd przesyłania'}, 'tr': {'start': '⏳ Başlatılıyor...', 'credentials': '❌ Giriş bilgileri eksik', 'missing': '❌ Patch dosyası bulunamadı', 'temp': '📁 Geçici dizin...', 'repo': '📥 GitHub deposu...', 'config': '⚙️ Git yapılandırması...', 'copy': '📄 Patch kopyalanıyor...', 'prepare': '📦 Patch hazırlanıyor...', 'upload': "🚀 GitHub'a yükleniyor...", 'success': '✅ Patch başarıyla yüklendi', 'error': '❌ Yükleme hatası'}}
    progress_text = progress_texts.get(lang, progress_texts["en"])

    # ------------------------------------------------------------
    # ProgressBar
    # ------------------------------------------------------------
    rainbow = (
        "qlineargradient("
        "x1:0, y1:0, x2:1, y2:0, "
        "stop:0.0 #FF0000, "
        "stop:0.2 #FF7F00, "
        "stop:0.4 #FFFF00, "
        "stop:0.6 #00FF00, "
        "stop:0.8 #0000FF, "
        "stop:1.0 #8B00FF"
        ")"
    )

    style_rb = f"""
        QProgressBar {{
            text-align: center;
            font-weight: 900;
            border: 2px solid #222;
            border-radius: 6px;
            background-color: #111;
            color: black;
            font-size: 14pt;
        }}

        QProgressBar::chunk {{
            background: {rainbow};
            border-radius: 4px;
        }}
    """

    style_err = """
        QProgressBar {
            text-align: center;
            font-weight: 900;
            border: 2px solid #500;
            border-radius: 6px;
            background-color: #111;
            color: #FF0000;
            font-size: 12pt;
        }

        QProgressBar::chunk {
            background-color: #800;
        }
    """

    def set_progress(
        value,
        is_err=False,
        text=None
    ):
        try:

            if pbar:

                pbar.setStyleSheet(
                    style_err
                    if is_err
                    else style_rb
                )

                pbar.setValue(
                    int(value)
                )

                if text:
                    pbar.setFormat(text)
                else:
                    pbar.setFormat("%p%")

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

    # ------------------------------------------------------------
    # Sound – Windows + Linux
    # ------------------------------------------------------------
    def play_sound(success=True):

        sound_file = (
            "complete.oga"
            if success
            else "dialog-error.oga"
        )

        safe_play_func = globals().get("safe_play")

        # Vorhandenen plattformübergreifenden Player verwenden
        if callable(safe_play_func):
            try:
                safe_play_func(sound_file)
                return
            except Exception:
                pass

        # Windows-Fallback
        if sys.platform == "win32":
            try:
                import winsound

                winsound.MessageBeep(
                    winsound.MB_OK
                    if success
                    else winsound.MB_ICONHAND
                )
            except Exception:
                pass

    # ------------------------------------------------------------
    # Logging
    # ------------------------------------------------------------
    def log(
        message,
        level="info",
        **kwargs
    ):

        try:

            # -----------------------------------------------
            # TEXTS-Key
            # -----------------------------------------------
            if (
                isinstance(message, str)
                and "TEXTS" in globals()
            ):

                lang_dict = TEXTS.get(
                    lang,
                    TEXTS.get("en", {})
                )

                if message in lang_dict:

                    text_template = (
                        lang_dict[message]
                    )

                    try:
                        text = text_template.format(
                            **kwargs
                        )
                    except Exception:
                        text = text_template

                else:
                    text = message

            else:
                text = str(message)

            # -----------------------------------------------
            # Sicherheitsfilter für Credentials
            # -----------------------------------------------
            github_token = kwargs.get(
                "_github_token",
                ""
            )

            github_username = kwargs.get(
                "_github_username",
                ""
            )

            if github_token:
                text = text.replace(
                    github_token,
                    "***TOKEN***"
                )

            if (
                github_username
                and github_token
            ):

                text = text.replace(
                    f"{github_username}:{github_token}",
                    f"{github_username}:***TOKEN***"
                )

            # -----------------------------------------------
            # GUI
            # -----------------------------------------------
            if (
                gui_instance
                and hasattr(
                    gui_instance,
                    "append_info"
                )
            ):

                gui_instance.append_info(
                    widget,
                    text,
                    level
                )

            try:
                QApplication.processEvents()
            except Exception:
                pass

        except Exception:
            pass

    # ------------------------------------------------------------
    # Windows-sicheres Cleanup
    # ------------------------------------------------------------
    def cleanup_directory(
        path,
        retries=5
    ):

        if not path:
            return

        if not os.path.exists(path):
            return

        last_error = None

        for attempt in range(retries):

            try:

                # -------------------------------------------
                # Schreibschutz entfernen
                # -------------------------------------------
                for root, dirs, files in os.walk(
                    path,
                    topdown=False
                ):

                    for filename in files:

                        filename_path = os.path.join(
                            root,
                            filename
                        )

                        try:
                            os.chmod(
                                filename_path,
                                0o666
                            )
                        except Exception:
                            pass

                    for dirname in dirs:

                        dirname_path = os.path.join(
                            root,
                            dirname
                        )

                        try:
                            os.chmod(
                                dirname_path,
                                0o777
                            )
                        except Exception:
                            pass

                shutil.rmtree(path)

                if not os.path.exists(path):
                    return

            except Exception as exc:

                last_error = exc

                try:
                    QApplication.processEvents()
                except Exception:
                    pass

                time.sleep(0.5)

        if last_error:

            raise RuntimeError(
                f"{TEXTS.get(lang, TEXTS['en']).get('github_temp_git_cleanup_error', 'Could not delete temporary Git directory:')}\n\n"
                f"{path}\n\n"
                f"{last_error}"
            )

    # ------------------------------------------------------------
    # Sichere ASKPASS-Erzeugung
    # ------------------------------------------------------------
    askpass_dir = None
    askpass_script = None
    askpass_launcher = None

    def create_askpass():

        nonlocal askpass_dir
        nonlocal askpass_script
        nonlocal askpass_launcher

        askpass_dir = tempfile.mkdtemp(
            prefix="oscam_git_auth_",
            dir=temp_parent
        )

        # --------------------------------------------------------
        # Das Skript enthält KEIN Token.
        # Das Token wird nur aus der Environment gelesen.
        # --------------------------------------------------------
        askpass_script = os.path.join(
            askpass_dir,
            "askpass.py"
        )

        askpass_code = r'''import os
import sys

prompt = " ".join(sys.argv[1:]).lower()

if "username" in prompt or "user" in prompt:
    value = os.environ.get(
        "OSC_GITHUB_USERNAME",
        ""
    )
else:
    value = os.environ.get(
        "OSC_GITHUB_TOKEN",
        ""
    )

sys.stdout.write(value)
'''

        with open(
            askpass_script,
            "w",
            encoding="utf-8"
        ) as f:

            f.write(
                askpass_code
            )

        # --------------------------------------------------------
        # Windows
        # --------------------------------------------------------
        if os.name == "nt":

            askpass_launcher = os.path.join(
                askpass_dir,
                "askpass.cmd"
            )

            launcher_code = (
                "@echo off\r\n"
                f'"{sys.executable}" '
                f'"{askpass_script}" %*\r\n'
            )

            with open(
                askpass_launcher,
                "w",
                encoding="utf-8"
            ) as f:

                f.write(
                    launcher_code
                )

        # --------------------------------------------------------
        # Linux / macOS
        # --------------------------------------------------------
        else:

            askpass_launcher = os.path.join(
                askpass_dir,
                "askpass.sh"
            )

            launcher_code = (
                "#!/bin/sh\n"
                f'exec "{sys.executable}" '
                f'"{askpass_script}" "$@"\n'
            )

            with open(
                askpass_launcher,
                "w",
                encoding="utf-8"
            ) as f:

                f.write(
                    launcher_code
                )

            os.chmod(
                askpass_launcher,
                stat.S_IRUSR
                | stat.S_IWUSR
                | stat.S_IXUSR
            )

        return askpass_launcher

    # ------------------------------------------------------------
    # ASKPASS Cleanup
    # ------------------------------------------------------------
    def cleanup_askpass():

        nonlocal askpass_dir

        try:

            if (
                askpass_dir
                and os.path.isdir(
                    askpass_dir
                )
            ):

                shutil.rmtree(
                    askpass_dir,
                    ignore_errors=True
                )

        except Exception:
            pass

        askpass_dir = None


    # ------------------------------------------------------------
    # Startsound – Windows + Linux
    # ------------------------------------------------------------
    def play_start_sound():
        safe_play_func = globals().get("safe_play")

        if callable(safe_play_func):
            try:
                safe_play_func("complete.oga")
                return
            except Exception:
                pass

        # Windows-Fallback
        if sys.platform == "win32":
            try:
                import winsound
                winsound.MessageBeep(
                    winsound.MB_ICONASTERISK
                )
            except Exception:
                pass

    # ------------------------------------------------------------
    # Start
    # ------------------------------------------------------------
    temp_parent = None

    # Credentials werden nur innerhalb dieser Funktion gehalten.
    username = ""
    token = ""

    # Environment wird später wieder bereinigt.
    git_env = None

    play_start_sound()

    set_progress(
        5,
        text=progress_text["start"]
    )

    try:


        # ========================================================
        # GitHub Config
        # ========================================================
        cfg = load_github_config()

        if not isinstance(cfg, dict):
            raise RuntimeError(
                TEXTS.get(lang, TEXTS['en']).get("github_invalid_config", "GitHub configuration is invalid.")
            )

        repo_url = str(
            cfg.get("repo_url") or ""
        ).strip()

        branch = str(
            cfg.get("branch") or "master"
        ).strip()

        username = str(
            cfg.get("username") or ""
        ).strip()

        token = str(
            cfg.get("token") or ""
        ).strip()

        user_name = str(
            cfg.get("user_name") or ""
        ).strip()

        user_email = str(
            cfg.get("user_email") or ""
        ).strip()

        # ========================================================
        # Credentials prüfen
        # ========================================================
        if (
            not repo_url
            or not username
            or not token
        ):

            log(
                "github_credentials_missing",
                "error"
            )

            set_progress(
                100,
                is_err=True,
                text=progress_text["credentials"]
            )

            play_sound(False)
            return False

        # ========================================================
        # Repository URL prüfen
        # ========================================================
        if not repo_url.startswith(
            "https://"
        ):

            raise RuntimeError(
                _github_patch_error_text(lang, 'https_required')
            )

        # ========================================================
        # Patch prüfen
        # ========================================================
        patch_file = (
            getattr(gui_instance, "PATCH_FILE", None)
            or PATCH_FILE
        )

        if not patch_file:

            raise RuntimeError(
                _github_patch_error_text(lang, 'patch_file_undefined')
            )

        patch_file = os.path.abspath(
            os.path.expanduser(
                str(patch_file)
            )
        )

        if not os.path.isfile(
            patch_file
        ):

            log(
                "github_patch_file_missing",
                "error",
                patch_file=patch_file
            )

            set_progress(
                100,
                is_err=True,
                text=progress_text["missing"]
            )

            play_sound(False)
            return False

        with open(patch_file, "rb") as source:
            patch_data = source.read()
        _, emu_version = published_patch_version(patch_data)
        if emu_version is None:
            raise RuntimeError(TEXTS.get(lang, TEXTS["en"])["patch_variant_invalid"])
        patch_version = patch_data.split(b"\n", 1)[0].decode("utf-8-sig").strip()
        variant_name = f"oscam-emu-{emu_version}.patch"
        patch_names = (variant_name, "oscam-emu.patch") if emu_version == 803 else (variant_name,)

        # ========================================================
        # Temporären Parent erzeugen
        # ========================================================
        set_progress(
            15,
            text=progress_text["temp"]
        )

        plugin_dir = globals().get(
            "PLUGIN_DIR"
        )

        if plugin_dir:
            plugin_dir = os.path.abspath(
                os.path.expanduser(
                    str(plugin_dir)
                )
            )

            try:
                os.makedirs(
                    plugin_dir,
                    exist_ok=True
                )
            except Exception:
                plugin_dir = None

        temp_parent = tempfile.mkdtemp(
            prefix="oscam_patch_upload_",
            dir=plugin_dir
            if plugin_dir
            else None
        )

        temp_repo = os.path.join(
            temp_parent,
            "repo"
        )

        # ========================================================
        # Sichere Git Environment
        # ========================================================
        git_env = os.environ.copy()

        git_env[
            "GIT_TERMINAL_PROMPT"
        ] = "0"

        git_env[
            "GIT_ASKPASS_REQUIRE"
        ] = "force"

        # Token NICHT in URL.
        git_env[
            "OSC_GITHUB_USERNAME"
        ] = username

        git_env[
            "OSC_GITHUB_TOKEN"
        ] = token

        # ========================================================
        # ASKPASS erzeugen
        # ========================================================
        create_askpass()

        git_env[
            "GIT_ASKPASS"
        ] = askpass_launcher

        # ========================================================
        # Repository klonen
        #
        # --no-checkout verhindert unter Windows:
        #
        # invalid path ...
        #
        # Es wird KEIN vollständiger Working Tree ausgecheckt.
        # ========================================================
        set_progress(
            25,
            text=progress_text["repo"]
        )

        log(
            "github_clone_status",
            "info"
        )

        git_command(
            [
                "clone",
                "-c", "core.autocrlf=false",
                "-c", "core.eol=lf",
                "--no-checkout",
                "--branch",
                branch,
                repo_url,
                temp_repo,
            ],
            cwd=temp_parent,
            timeout=600,
            env=git_env
        )

        # ========================================================
        # Sicherheitsprüfung:
        # Remote darf keinen Token enthalten.
        # ========================================================
        try:

            remote_result = git_command(
                [
                    "remote",
                    "get-url",
                    "origin"
                ],
                cwd=temp_repo,
                env=git_env
            )

            remote_url = str(
                remote_result or ""
            ).strip()

            if token and token in remote_url:

                raise RuntimeError(
                    _github_patch_error_text(lang, 'token_security_error')
                )

        except TypeError:
            # Falls git_command() keinen env-Parameter
            # akzeptiert, wird die Prüfung später über
            # git config durchgeführt.
            pass

        # ========================================================
        # Git Config
        # ========================================================
        set_progress(
            45,
            text=progress_text["config"]
        )

        if user_name:

            git_command(
                [
                    "config",
                    "user.name",
                    user_name
                ],
                cwd=temp_repo,
                env=git_env
            )

        if user_email:

            git_command(
                [
                    "config",
                    "user.email",
                    user_email
                ],
                cwd=temp_repo,
                env=git_env
            )

        # ========================================================
        # Nur Patch-Datei erzeugen
        # ========================================================
        set_progress(
            55,
            text=progress_text["copy"]
        )

        destination_patch = os.path.join(temp_repo, variant_name)
        with open(destination_patch, "wb") as destination:
            destination.write(patch_data)

        git_command(["apply", "--numstat", "--", destination_patch], cwd=temp_parent, env=git_env)
        git_command(["read-tree", "HEAD"], cwd=temp_repo, env=git_env)
        blob = git_command(
            ["hash-object", "-w", "--no-filters", "--", destination_patch], cwd=temp_repo, env=git_env
        ).stdout.strip()
        set_progress(
            70,
            text=progress_text["prepare"]
        )

        for name in patch_names:
            git_command(
                ["update-index", "--add", "--cacheinfo", f"100644,{blob},{name}"],
                cwd=temp_repo, env=git_env
            )

        # ========================================================
        # Commit
        # ========================================================
        commit_msg = (
            f"{patch_version} | "
            f"{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )

        git_command(
            [
                "commit",
                "-m",
                commit_msg,
                "--allow-empty"
            ],
            cwd=temp_repo,
            env=git_env
        )

        # ========================================================
        # Push
        # ========================================================
        set_progress(
            85,
            text=progress_text["upload"]
        )

        log(
            "github_upload_status",
            "warning",
            files=", ".join(patch_names)
        )

        # --------------------------------------------------------
        # Bewusst KEIN --force.
        #
        # Da wir nur eine einzelne Datei synchronisieren,
        # sollte ein normaler Push zuerst versucht werden.
        # --------------------------------------------------------
        # Final push goes through the shared token-bound service. The button
        # click is the GUI approval; the service rechecks HEAD/remote and uses
        # a non-force fast-forward push with temporary AskPass credentials.
        new_commit = git_command(["rev-parse", "--verify", "HEAD"], cwd=temp_repo, env=git_env).stdout.strip()
        from github_upload_service import GitHubUploadService
        upload_service = GitHubUploadService()
        upload_plan = upload_service.preview(temp_repo, repo_url, {branch: new_commit})
        upload_result = upload_service.upload(
            temp_repo, repo_url, {branch: new_commit}, upload_plan["confirmation_token"],
            username=username, token=token,
        )
        if not upload_result.get("verified"):
            raise RuntimeError(diagnostic(lang, "GitHub upload final verification failed."))

        # ========================================================
        # Erfolg
        # ========================================================
        log(
            "github_patch_uploaded",
            "success",
            patch_version=patch_version
        )

        # GitHub-Ziel und hochgeladene Datei anzeigen
        log(
            "==========================================",
            "success"
        )
        log(
            "github_upload_success_header",
            "success"
        )
        log(
            "github_repository_label",
            "success",
            repo_url=repo_url
        )
        log(
            "github_branch_label",
            "success",
            branch=branch
        )
        log(
            "github_file_label",
            "success",
            files=", ".join(patch_names)
        )
        log(
            "github_version_label",
            "success",
            patch_version=patch_version
        )
        log(
            "github_url_label",
            "success",
            url=f"{repo_url.rstrip('/')}/blob/{branch}/{variant_name}"
        )
        log(
            "==========================================",
            "success"
        )

        set_progress(
            100,
            text=progress_text["success"]
        )

        play_sound(True)

        return True

    # ============================================================
    # Fehler
    # ============================================================
    except Exception as exc:

        error_text = str(
            exc
        ).strip()

        if isinstance(exc, ServiceError):
            error_text = diagnostic(lang, error_text)
        if not error_text:
            error_text = diagnostic(lang, "Unknown error")

        # --------------------------------------------------------
        # Token niemals im Log anzeigen
        # --------------------------------------------------------
        if token:

            error_text = error_text.replace(
                token,
                "***TOKEN***"
            )

        if username and token:

            error_text = error_text.replace(
                f"{username}:{token}",
                f"{username}:***TOKEN***"
            )

        log(
            "github_upload_error_detail",
            "error",
            error=error_text
        )

        set_progress(
            100,
            is_err=True,
            text=progress_text["error"]
        )

        play_sound(False)

        return False

    # ============================================================
    # Cleanup
    # ============================================================
    finally:

        # --------------------------------------------------------
        # ASKPASS-Dateien löschen
        # --------------------------------------------------------
        try:
            cleanup_askpass()
        except Exception:
            pass

        # --------------------------------------------------------
        # Environment bereinigen
        # --------------------------------------------------------
        try:

            if git_env is not None:

                git_env.pop(
                    "OSC_GITHUB_TOKEN",
                    None
                )

                git_env.pop(
                    "OSC_GITHUB_USERNAME",
                    None
                )

                git_env.pop(
                    "GIT_ASKPASS",
                    None
                )

        except Exception:
            pass

        # --------------------------------------------------------
        # Temporäres Repository löschen
        # --------------------------------------------------------
        if temp_parent:

            try:

                if os.path.exists(
                    temp_parent
                ):

                    cleanup_directory(
                        temp_parent,
                        retries=5
                    )

            except Exception as cleanup_error:

                # Token aus Cleanup-Fehler entfernen
                cleanup_text = str(
                    cleanup_error
                )

                if token:

                    cleanup_text = (
                        cleanup_text.replace(
                            token,
                            "***TOKEN***"
                        )
                    )

                log(
                    f"{TEXTS.get(lang, TEXTS['en']).get('github_temp_upload_cleanup_warning', 'Could not delete temporary upload directory:')}\n"
                    f"{cleanup_text}",
                    "warning"
                )

        # --------------------------------------------------------
        # Lokale Referenzen auf Credentials löschen
        # --------------------------------------------------------
        username = ""
        token = ""
        git_env = None





# ============================================================
# GIT-FUNKTIONEN
# Diese Funktionen müssen VOR create_patch() stehen
# ============================================================

