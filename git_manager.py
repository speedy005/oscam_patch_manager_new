"""OSCam Patch Manager module fragment: Git executable, repository, branch, and tree operations."""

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


_GIT_MANAGER_TEXTS = {'de': {'missing': 'Git wurde nicht gefunden.\n'
                   '\n'
                   "Bitte Git installieren und sicherstellen, dass 'git' im PATH verfügbar ist.",
        'start': 'Git konnte nicht gestartet werden.\n\nGit-Pfad:\n{git_executable}',
        'timeout': 'Der Git-Befehl wurde wegen eines Timeouts abgebrochen.',
        'start_error': 'Fehler beim Starten von Git:\n{exc}',
        'command_failed': 'Git-Befehl fehlgeschlagen:\n\n{command_text}\n\n{error_text}',
        'execute_failed': 'Git konnte nicht ausgeführt werden.\n\n{error_text}',
        'no_repo': 'Kein Git-Repository angegeben.',
        'repo_missing': 'Git-Repository existiert nicht:\n{repo_dir}',
        'no_ref': 'Kein Git-Ref angegeben.',
        'invalid_commit': 'Ungültige Git-Commit-ID für Ref:\n{ref}\n\nErgebnis:\n{commit}',
        'no_url': 'Git-Repository-URL fehlt.',
        'unreachable': 'Git-Repository ist nicht erreichbar.\nRepository: {url}\nTimeout: {timeout}s\n{exc}',
        'default_branch': 'Default-Branch konnte nicht ermittelt werden.\n'
                          'Repository: {url}\n'
                          "Git meldet keinen gültigen HEAD-Branch und weder 'master' noch 'main' konnten "
                          'gefunden werden.',
        'no_directory': 'Git-Repository-Verzeichnis fehlt.',
        'no_remote_name': 'Git-Remote-Name fehlt.',
        'no_remote_url': "Git-URL für Remote '{name}' fehlt.",
        'remote_list': 'Vorhandene Git-Remotes konnten nicht ermittelt werden.\n'
                       'Repository: {repo_dir}\n'
                       '{exc}',
        'remote_update': "Git-Remote '{name}' konnte nicht aktualisiert werden.\nURL: {url}\n{exc}",
        'remote_add': "Git-Remote '{name}' konnte nicht angelegt werden.\nURL: {url}\n{exc}",
        'no_remote': 'Git-Remote fehlt.',
        'no_branch': 'Git-Branch fehlt.',
        'invalid_branch': 'Ungültiger Git-Branchname: {branch!r}',
        'fetch_failed': 'Git-Fetch fehlgeschlagen.\n'
                        'Remote: {remote}\n'
                        'Branch: {branch}\n'
                        'Timeout: {timeout}s\n'
                        '{exc}',
        'fetch_ref': 'Der gefetchte Branch konnte nicht aufgelöst werden.\n'
                     'Remote: {remote}\n'
                     'Branch: {branch}\n'
                     'Ref: {ref}\n'
                     '{exc}',
        'invalid_remote_commit': 'Ungültiger Commit für {remote}/{branch}:\n{value}',
        'no_reference': 'Git-Referenz fehlt.',
        'resolve_ref': 'Git-Referenz konnte nicht aufgelöst werden.\n'
                       'Repository: {repo_dir}\n'
                       'Ref: {ref}\n'
                       '{exc}',
        'invalid_sha': 'Ungültiger Git-Commit-SHA.\nRef: {ref}\nErgebnis: {value}',
        'empty': '(leer)'},
 'en': {'missing': "Git was not found.\n\nPlease install Git and ensure that 'git' is available in PATH.",
        'start': 'Git could not be started.\n\nGit path:\n{git_executable}',
        'timeout': 'The Git command was aborted due to a timeout.',
        'start_error': 'Error starting Git:\n{exc}',
        'command_failed': 'Git command failed:\n\n{command_text}\n\n{error_text}',
        'execute_failed': 'Git could not be executed.\n\n{error_text}',
        'no_repo': 'No Git repository specified.',
        'repo_missing': 'Git repository does not exist:\n{repo_dir}',
        'no_ref': 'No Git ref specified.',
        'invalid_commit': 'Invalid Git commit ID for ref:\n{ref}\n\nResult:\n{commit}',
        'no_url': 'Git repository URL is missing.',
        'unreachable': 'Git repository is unreachable.\nRepository: {url}\nTimeout: {timeout}s\n{exc}',
        'default_branch': 'Could not determine the default branch.\n'
                          'Repository: {url}\n'
                          "Git reports no valid HEAD branch and neither 'master' nor 'main' could be found.",
        'no_directory': 'Git repository directory is missing.',
        'no_remote_name': 'Git remote name is missing.',
        'no_remote_url': "Git URL for remote '{name}' is missing.",
        'remote_list': 'Could not determine existing Git remotes.\nRepository: {repo_dir}\n{exc}',
        'remote_update': "Could not update Git remote '{name}'.\nURL: {url}\n{exc}",
        'remote_add': "Could not create Git remote '{name}'.\nURL: {url}\n{exc}",
        'no_remote': 'Git remote is missing.',
        'no_branch': 'Git branch is missing.',
        'invalid_branch': 'Invalid Git branch name: {branch!r}',
        'fetch_failed': 'Git fetch failed.\nRemote: {remote}\nBranch: {branch}\nTimeout: {timeout}s\n{exc}',
        'fetch_ref': 'Could not resolve the fetched branch.\n'
                     'Remote: {remote}\n'
                     'Branch: {branch}\n'
                     'Ref: {ref}\n'
                     '{exc}',
        'invalid_remote_commit': 'Invalid commit for {remote}/{branch}:\n{value}',
        'no_reference': 'Git reference is missing.',
        'resolve_ref': 'Could not resolve Git reference.\nRepository: {repo_dir}\nRef: {ref}\n{exc}',
        'invalid_sha': 'Invalid Git commit SHA.\nRef: {ref}\nResult: {value}',
        'empty': '(empty)'},
 'it': {'missing': "Git non trovato.\n\nInstallare Git e verificare che 'git' sia disponibile nel PATH.",
        'start': 'Impossibile avviare Git.\n\nPercorso Git:\n{git_executable}',
        'timeout': 'Il comando Git è stato interrotto per timeout.',
        'start_error': "Errore durante l'avvio di Git:\n{exc}",
        'command_failed': 'Comando Git non riuscito:\n\n{command_text}\n\n{error_text}',
        'execute_failed': 'Impossibile eseguire Git.\n\n{error_text}',
        'no_repo': 'Nessun repository Git specificato.',
        'repo_missing': 'Il repository Git non esiste:\n{repo_dir}',
        'no_ref': 'Nessun riferimento Git specificato.',
        'invalid_commit': 'ID commit Git non valido per il riferimento:\n{ref}\n\nRisultato:\n{commit}',
        'no_url': "Manca l'URL del repository Git.",
        'unreachable': 'Repository Git non raggiungibile.\nRepository: {url}\nTimeout: {timeout}s\n{exc}',
        'default_branch': 'Impossibile determinare il branch predefinito.\n'
                          'Repository: {url}\n'
                          "Git non segnala un branch HEAD valido e non è stato trovato né 'master' né "
                          "'main'.",
        'no_directory': 'Manca la directory del repository Git.',
        'no_remote_name': 'Manca il nome del remote Git.',
        'no_remote_url': "Manca l'URL Git per il remote '{name}'.",
        'remote_list': 'Impossibile determinare i remote Git esistenti.\nRepository: {repo_dir}\n{exc}',
        'remote_update': "Impossibile aggiornare il remote Git '{name}'.\nURL: {url}\n{exc}",
        'remote_add': "Impossibile creare il remote Git '{name}'.\nURL: {url}\n{exc}",
        'no_remote': 'Manca il remote Git.',
        'no_branch': 'Manca il branch Git.',
        'invalid_branch': 'Nome del branch Git non valido: {branch!r}',
        'fetch_failed': 'Git fetch non riuscito.\n'
                        'Remote: {remote}\n'
                        'Branch: {branch}\n'
                        'Timeout: {timeout}s\n'
                        '{exc}',
        'fetch_ref': 'Impossibile risolvere il branch scaricato.\n'
                     'Remote: {remote}\n'
                     'Branch: {branch}\n'
                     'Ref: {ref}\n'
                     '{exc}',
        'invalid_remote_commit': 'Commit non valido per {remote}/{branch}:\n{value}',
        'no_reference': 'Manca il riferimento Git.',
        'resolve_ref': 'Impossibile risolvere il riferimento Git.\nRepository: {repo_dir}\nRef: {ref}\n{exc}',
        'invalid_sha': 'SHA del commit Git non valido.\nRef: {ref}\nRisultato: {value}',
        'empty': '(vuoto)'},
 'gr': {'missing': 'Το Git δεν βρέθηκε.\n'
                   '\n'
                   "Εγκαταστήστε το Git και βεβαιωθείτε ότι το 'git' είναι διαθέσιμο στο PATH.",
        'start': 'Αδυναμία εκκίνησης του Git.\n\nΔιαδρομή Git:\n{git_executable}',
        'timeout': 'Η εντολή Git διακόπηκε λόγω υπέρβασης χρόνου.',
        'start_error': 'Σφάλμα εκκίνησης του Git:\n{exc}',
        'command_failed': 'Η εντολή Git απέτυχε:\n\n{command_text}\n\n{error_text}',
        'execute_failed': 'Αδυναμία εκτέλεσης του Git.\n\n{error_text}',
        'no_repo': 'Δεν καθορίστηκε αποθετήριο Git.',
        'repo_missing': 'Το αποθετήριο Git δεν υπάρχει:\n{repo_dir}',
        'no_ref': 'Δεν καθορίστηκε αναφορά Git.',
        'invalid_commit': 'Μη έγκυρο ID commit Git για την αναφορά:\n{ref}\n\nΑποτέλεσμα:\n{commit}',
        'no_url': 'Λείπει η διεύθυνση URL του αποθετηρίου Git.',
        'unreachable': 'Το αποθετήριο Git δεν είναι προσβάσιμο.\n'
                       'Αποθετήριο: {url}\n'
                       'Όριο χρόνου: {timeout}s\n'
                       '{exc}',
        'default_branch': 'Αδυναμία προσδιορισμού του προεπιλεγμένου κλάδου.\n'
                          'Αποθετήριο: {url}\n'
                          "Το Git δεν αναφέρει έγκυρο κλάδο HEAD και δεν βρέθηκε ούτε 'master' ούτε 'main'.",
        'no_directory': 'Λείπει ο κατάλογος του αποθετηρίου Git.',
        'no_remote_name': 'Λείπει το όνομα του απομακρυσμένου αποθετηρίου Git.',
        'no_remote_url': "Λείπει η διεύθυνση Git για το remote '{name}'.",
        'remote_list': 'Αδυναμία εντοπισμού των υπαρχόντων Git remotes.\nΑποθετήριο: {repo_dir}\n{exc}',
        'remote_update': "Αδυναμία ενημέρωσης του Git remote '{name}'.\nURL: {url}\n{exc}",
        'remote_add': "Αδυναμία δημιουργίας του Git remote '{name}'.\nURL: {url}\n{exc}",
        'no_remote': 'Λείπει το Git remote.',
        'no_branch': 'Λείπει ο κλάδος Git.',
        'invalid_branch': 'Μη έγκυρο όνομα κλάδου Git: {branch!r}',
        'fetch_failed': 'Η λήψη Git απέτυχε.\n'
                        'Remote: {remote}\n'
                        'Κλάδος: {branch}\n'
                        'Όριο χρόνου: {timeout}s\n'
                        '{exc}',
        'fetch_ref': 'Αδυναμία επίλυσης του κλάδου που λήφθηκε.\n'
                     'Remote: {remote}\n'
                     'Κλάδος: {branch}\n'
                     'Ref: {ref}\n'
                     '{exc}',
        'invalid_remote_commit': 'Μη έγκυρο commit για {remote}/{branch}:\n{value}',
        'no_reference': 'Λείπει η αναφορά Git.',
        'resolve_ref': 'Αδυναμία επίλυσης της αναφοράς Git.\nΑποθετήριο: {repo_dir}\nRef: {ref}\n{exc}',
        'invalid_sha': 'Μη έγκυρο SHA commit Git.\nRef: {ref}\nΑποτέλεσμα: {value}',
        'empty': '(κενό)'},
 'pl': {'missing': "Nie znaleziono Git.\n\nZainstaluj Git i upewnij się, że 'git' jest dostępny w PATH.",
        'start': 'Nie można uruchomić Git.\n\nŚcieżka Git:\n{git_executable}',
        'timeout': 'Polecenie Git przerwano z powodu przekroczenia limitu czasu.',
        'start_error': 'Błąd podczas uruchamiania Git:\n{exc}',
        'command_failed': 'Polecenie Git nie powiodło się:\n\n{command_text}\n\n{error_text}',
        'execute_failed': 'Nie można wykonać Git.\n\n{error_text}',
        'no_repo': 'Nie określono repozytorium Git.',
        'repo_missing': 'Repozytorium Git nie istnieje:\n{repo_dir}',
        'no_ref': 'Nie określono referencji Git.',
        'invalid_commit': 'Nieprawidłowy identyfikator commitu Git dla referencji:\n'
                          '{ref}\n'
                          '\n'
                          'Wynik:\n'
                          '{commit}',
        'no_url': 'Brak adresu URL repozytorium Git.',
        'unreachable': 'Repozytorium Git jest niedostępne.\n'
                       'Repozytorium: {url}\n'
                       'Limit czasu: {timeout}s\n'
                       '{exc}',
        'default_branch': 'Nie można ustalić domyślnej gałęzi.\n'
                          'Repozytorium: {url}\n'
                          "Git nie zgłasza prawidłowej gałęzi HEAD i nie znaleziono ani 'master', ani "
                          "'main'.",
        'no_directory': 'Brak katalogu repozytorium Git.',
        'no_remote_name': 'Brak nazwy zdalnego repozytorium Git.',
        'no_remote_url': "Brak adresu URL Git dla zdalnego repozytorium '{name}'.",
        'remote_list': 'Nie można ustalić istniejących zdalnych repozytoriów Git.\n'
                       'Repozytorium: {repo_dir}\n'
                       '{exc}',
        'remote_update': "Nie można zaktualizować zdalnego repozytorium Git '{name}'.\nURL: {url}\n{exc}",
        'remote_add': "Nie można utworzyć zdalnego repozytorium Git '{name}'.\nURL: {url}\n{exc}",
        'no_remote': 'Brak zdalnego repozytorium Git.',
        'no_branch': 'Brak gałęzi Git.',
        'invalid_branch': 'Nieprawidłowa nazwa gałęzi Git: {branch!r}',
        'fetch_failed': 'Pobieranie Git nie powiodło się.\n'
                        'Remote: {remote}\n'
                        'Gałąź: {branch}\n'
                        'Limit czasu: {timeout}s\n'
                        '{exc}',
        'fetch_ref': 'Nie można rozpoznać pobranej gałęzi.\n'
                     'Remote: {remote}\n'
                     'Gałąź: {branch}\n'
                     'Ref: {ref}\n'
                     '{exc}',
        'invalid_remote_commit': 'Nieprawidłowy commit dla {remote}/{branch}:\n{value}',
        'no_reference': 'Brak referencji Git.',
        'resolve_ref': 'Nie można rozpoznać referencji Git.\nRepozytorium: {repo_dir}\nRef: {ref}\n{exc}',
        'invalid_sha': 'Nieprawidłowy SHA commitu Git.\nRef: {ref}\nWynik: {value}',
        'empty': '(puste)'},
 'tr': {'missing': 'Git bulunamadı.\n'
                   '\n'
                   "Git'i yükleyin ve 'git' komutunun PATH içinde bulunduğundan emin olun.",
        'start': 'Git başlatılamadı.\n\nGit yolu:\n{git_executable}',
        'timeout': 'Git komutu zaman aşımı nedeniyle durduruldu.',
        'start_error': 'Git başlatılırken hata oluştu:\n{exc}',
        'command_failed': 'Git komutu başarısız oldu:\n\n{command_text}\n\n{error_text}',
        'execute_failed': 'Git çalıştırılamadı.\n\n{error_text}',
        'no_repo': 'Git deposu belirtilmedi.',
        'repo_missing': 'Git deposu mevcut değil:\n{repo_dir}',
        'no_ref': 'Git referansı belirtilmedi.',
        'invalid_commit': 'Referans için geçersiz Git commit kimliği:\n{ref}\n\nSonuç:\n{commit}',
        'no_url': "Git deposu URL'si eksik.",
        'unreachable': 'Git deposuna erişilemiyor.\nDepo: {url}\nZaman aşımı: {timeout}s\n{exc}',
        'default_branch': 'Varsayılan dal belirlenemedi.\n'
                          'Depo: {url}\n'
                          "Git geçerli bir HEAD dalı bildirmiyor ve 'master' veya 'main' bulunamadı.",
        'no_directory': 'Git deposu dizini eksik.',
        'no_remote_name': 'Git uzak depo adı eksik.',
        'no_remote_url': "'{name}' uzak deposu için Git URL'si eksik.",
        'remote_list': 'Mevcut Git uzak depoları belirlenemedi.\nDepo: {repo_dir}\n{exc}',
        'remote_update': "Git uzak deposu '{name}' güncellenemedi.\nURL: {url}\n{exc}",
        'remote_add': "Git uzak deposu '{name}' oluşturulamadı.\nURL: {url}\n{exc}",
        'no_remote': 'Git uzak deposu eksik.',
        'no_branch': 'Git dalı eksik.',
        'invalid_branch': 'Geçersiz Git dal adı: {branch!r}',
        'fetch_failed': 'Git fetch başarısız oldu.\n'
                        'Uzak depo: {remote}\n'
                        'Dal: {branch}\n'
                        'Zaman aşımı: {timeout}s\n'
                        '{exc}',
        'fetch_ref': 'Getirilen dal çözümlenemedi.\nUzak depo: {remote}\nDal: {branch}\nRef: {ref}\n{exc}',
        'invalid_remote_commit': '{remote}/{branch} için geçersiz commit:\n{value}',
        'no_reference': 'Git referansı eksik.',
        'resolve_ref': 'Git referansı çözümlenemedi.\nDepo: {repo_dir}\nRef: {ref}\n{exc}',
        'invalid_sha': 'Geçersiz Git commit SHA değeri.\nRef: {ref}\nSonuç: {value}',
        'empty': '(boş)'}}


def _git_manager_language():
    """Read the saved application language without modifying configuration."""
    import os
    import json

    try:
        path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "config.json",
        )
        with open(path, "r", encoding="utf-8-sig") as handle:
            config = json.load(handle)

        if not isinstance(config, dict):
            return "de"

        language = str(
            config.get("language", "de")
        ).strip().lower()[:2]

        if language == "el":
            language = "gr"

        return language if language in _GIT_MANAGER_TEXTS else "de"

    except (OSError, ValueError, TypeError):
        return "de"


def _git_manager_text(key, **kwargs):
    language = _git_manager_language()
    return _GIT_MANAGER_TEXTS[language][key].format(**kwargs)


def find_git_executable():
    """
    Findet Git unter Windows und Linux.
    """

    # 1. PATH
    git_path = shutil.which("git")

    if git_path:
        return os.path.abspath(git_path)

    # 2. Windows
    if os.name == "nt":

        candidates = []

        program_files = os.environ.get("ProgramFiles")
        program_files_x86 = os.environ.get("ProgramFiles(x86)")
        local_app_data = os.environ.get("LOCALAPPDATA")

        if program_files:
            candidates.extend([
                os.path.join(
                    program_files,
                    "Git",
                    "cmd",
                    "git.exe"
                ),
                os.path.join(
                    program_files,
                    "Git",
                    "bin",
                    "git.exe"
                ),
            ])

        if program_files_x86:
            candidates.extend([
                os.path.join(
                    program_files_x86,
                    "Git",
                    "cmd",
                    "git.exe"
                ),
                os.path.join(
                    program_files_x86,
                    "Git",
                    "bin",
                    "git.exe"
                ),
            ])

        if local_app_data:
            candidates.extend([
                os.path.join(
                    local_app_data,
                    "Programs",
                    "Git",
                    "cmd",
                    "git.exe"
                ),
                os.path.join(
                    local_app_data,
                    "Programs",
                    "Git",
                    "bin",
                    "git.exe"
                ),
            ])

        for path in candidates:
            if os.path.isfile(path):
                return os.path.abspath(path)

    # 3. Linux / macOS
    else:

        candidates = [
            "/usr/bin/git",
            "/usr/local/bin/git",
            "/bin/git",
            "/opt/homebrew/bin/git",
        ]

        for path in candidates:
            if os.path.isfile(path):
                return os.path.abspath(path)

    raise RuntimeError(
        _git_manager_text('missing')
    )


# ============================================================
# GIT COMMAND
# ============================================================

def git_command(
    args,
    cwd=None,
    allowed_returncodes=(0,),
    timeout=600,
    env=None
):
    """
    Sicherer Git-Aufruf ohne shell=True.

    env:
        Optionales Environment für Git.
        Wird unter anderem für GIT_ASKPASS und
        temporäre GitHub-Credentials verwendet.
    """

    import os
    import subprocess

    git_executable = find_git_executable()

    command = [
        git_executable
    ] + [
        str(arg)
        for arg in args
    ]

    # ------------------------------------------------------------
    # Environment
    # ------------------------------------------------------------
    if env is None:
        env = os.environ.copy()

    try:

        result = subprocess.run(
            command,
            cwd=cwd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            stdin=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
            errors="replace",
            shell=False,
            timeout=timeout,
            env=env
        )

    except FileNotFoundError as exc:

        raise RuntimeError(
            _git_manager_text('start', git_executable=git_executable)
        ) from exc

    except subprocess.TimeoutExpired as exc:

        raise RuntimeError(
            _git_manager_text('timeout')
        ) from exc

    except OSError as exc:

        raise RuntimeError(
            _git_manager_text('start_error', exc=exc)
        ) from exc

    if result.returncode not in allowed_returncodes:

        stderr = (
            result.stderr or ""
        ).strip()

        stdout = (
            result.stdout or ""
        ).strip()

        error_text = (
            stderr
            or stdout
            or f"Git Returncode: {result.returncode}"
        )

        # --------------------------------------------------------
        # Sicherheitsfilter
        #
        # Falls ein Secret versehentlich in einer Git-Fehlermeldung
        # auftaucht, wird es vor der Weitergabe entfernt.
        # --------------------------------------------------------
        try:

            token = str(
                env.get(
                    "OSC_GITHUB_TOKEN",
                    ""
                )
                or ""
            )

            username = str(
                env.get(
                    "OSC_GITHUB_USERNAME",
                    ""
                )
                or ""
            )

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

        except Exception:
            pass

        raise RuntimeError(
            _git_manager_text('command_failed', command_text=' '.join(command), error_text=error_text)
        )

    return result


# ============================================================
# KOMPATIBILITÄTS-ALIAS
# ============================================================

def _git_command(
    args,
    cwd=None,
    allowed_returncodes=(0,),
    timeout=600,
    env=None
):
    """
    Kompatibilitäts-Wrapper für ältere Funktionen,
    die noch _git_command() verwenden.
    """

    return git_command(
        args,
        cwd=cwd,
        allowed_returncodes=allowed_returncodes,
        timeout=timeout,
        env=env,
    )


# ============================================================
# GIT VERFÜGBARKEIT
# ============================================================

def check_git_available():

    git_executable = find_git_executable()

    result = subprocess.run(
        [
            git_executable,
            "--version"
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        stdin=subprocess.DEVNULL,
        text=True,
        encoding="utf-8",
        errors="replace",
        shell=False,
        timeout=30
    )

    if result.returncode != 0:

        error_text = (
            result.stderr
            or result.stdout
            or "Unbekannter Fehler"
        ).strip()

        raise RuntimeError(
            _git_manager_text('execute_failed', error_text=error_text)
        )

    return (
        git_executable,
        result.stdout.strip()
    )


# ============================================================
# GIT COMMIT-ID
# ============================================================

def git_commit_id(repo_dir, ref):
    """
    Liefert die vollständige 40-stellige Commit-ID
    eines Git-Refs.

    Beispiel:

        git_commit_id(repo, "master")
        git_commit_id(repo, "origin/master")
        git_commit_id(repo, "FETCH_HEAD")
    """

    if not repo_dir:
        raise RuntimeError(
            _git_manager_text('no_repo')
        )

    if not os.path.isdir(repo_dir):
        raise RuntimeError(
            _git_manager_text('repo_missing', repo_dir=str(repo_dir))
        )

    if not ref:
        raise RuntimeError(
            _git_manager_text('no_ref')
        )

    result = git_command(
        [
            "rev-parse",
            "--verify",
            f"{ref}^{{commit}}"
        ],
        cwd=repo_dir
    )

    commit = (
        result.stdout or ""
    ).strip()

    # Sicherheit:
    # Eine gültige SHA-1 Commit-ID besteht aus
    # genau 40 Hex-Zeichen.
    if not re.fullmatch(
        r"[0-9a-fA-F]{40}",
        commit
    ):
        raise RuntimeError(
            _git_manager_text('invalid_commit', ref=ref, commit=commit)
        )

    return commit.lower()


# ============================================================
# OSCAM VERSION AUS globals.h
# ============================================================

def get_oscam_version(repo_dir, commit):

    if not repo_dir or not commit:
        return ""

    try:

        result = git_command(
            [
                "show",
                f"{commit}:globals.h"
            ],
            cwd=repo_dir
        )

        content = result.stdout or ""

    except Exception:
        return ""

    patterns = [
        r'#define\s+CS_VERSION\s+"([^"]+)"',
        r'#define\s+OSCAM_VERSION\s+"([^"]+)"',
        r'#define\s+VERSION\s+"([^"]+)"',
    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            content
        )

        if match:
            return match.group(1).strip()

    return ""

def _git_remote_default_branch(url, timeout=30):
    """
    Ermittelt den Default-Branch eines Git-Repositorys.

    Priorität:
        1. git ls-remote --symref <url> HEAD
        2. Fallback auf 'master'
        3. Fallback auf 'main'

    Bei Netzwerk-/Verbindungsfehlern wird nicht unnötig mehrfach
    gegen den Server verbunden.
    """

    import re

    # ---------------------------------------------------------
    # URL prüfen
    # ---------------------------------------------------------

    if not url or not str(url).strip():
        raise RuntimeError(
            _git_manager_text('no_url')
        )

    url = str(url).strip()

    # ---------------------------------------------------------
    # Default-Branch über HEAD ermitteln
    # ---------------------------------------------------------

    try:
        result = _git_command(
            [
                "ls-remote",
                "--symref",
                url,
                "HEAD"
            ],
            timeout=timeout
        )

    except Exception as exc:
        raise RuntimeError(
            _git_manager_text('unreachable', url=url, timeout=timeout, exc=exc)
        ) from exc

    # ---------------------------------------------------------
    # HEAD auswerten
    # ---------------------------------------------------------

    output = (
        (result.stdout or "")
        + "\n"
        + (result.stderr or "")
    )

    match = re.search(
        r"ref:\s+refs/heads/([^\s]+)\s+HEAD",
        output
    )

    if match:
        branch = match.group(1).strip()

        if branch:
            return branch

    # ---------------------------------------------------------
    # Fallback:
    # HEAD war erreichbar, aber der Default-Branch konnte
    # daraus nicht ermittelt werden.
    #
    # Jetzt darf master/main geprüft werden.
    # ---------------------------------------------------------

    for candidate in ("master", "main"):

        try:
            result = _git_command(
                [
                    "ls-remote",
                    "--heads",
                    url,
                    f"refs/heads/{candidate}"
                ],
                timeout=timeout
            )

        except Exception:
            # Kein zweiter großer Fehlertext notwendig.
            # Wenn HEAD funktioniert hat, versuchen wir den
            # nächsten Kandidaten.
            continue

        if (
            result.returncode == 0
            and (result.stdout or "").strip()
        ):
            return candidate

    # ---------------------------------------------------------
    # Repository erreichbar, aber Branch unbekannt
    # ---------------------------------------------------------

    raise RuntimeError(
        _git_manager_text('default_branch', url=url)
    )

def _git_add_remote(repo_dir, name, url):
    """
    Fügt einen Git-Remote hinzu oder aktualisiert dessen URL.

    Existiert der Remote bereits:
        git remote set-url

    Existiert er noch nicht:
        git remote add
    """

    # ---------------------------------------------------------
    # Eingaben prüfen
    # ---------------------------------------------------------

    if not repo_dir:
        raise RuntimeError(
            _git_manager_text('no_directory')
        )

    if not name or not str(name).strip():
        raise RuntimeError(
            _git_manager_text('no_remote_name')
        )

    if not url or not str(url).strip():
        raise RuntimeError(
            _git_manager_text('no_remote_url', name=name)
        )

    name = str(name).strip()
    url = str(url).strip()

    # ---------------------------------------------------------
    # Vorhandene Remotes abfragen
    # ---------------------------------------------------------

    try:
        result = _git_command(
            ["remote"],
            cwd=repo_dir
        )
    except Exception as exc:
        raise RuntimeError(
            _git_manager_text('remote_list', repo_dir=repo_dir, exc=exc)
        ) from exc

    names = {
        line.strip()
        for line in (result.stdout or "").splitlines()
        if line.strip()
    }

    # ---------------------------------------------------------
    # Remote aktualisieren
    # ---------------------------------------------------------

    if name in names:

        try:
            _git_command(
                [
                    "remote",
                    "set-url",
                    name,
                    url
                ],
                cwd=repo_dir
            )

        except Exception as exc:
            raise RuntimeError(
                _git_manager_text('remote_update', name=name, url=url, exc=exc)
            ) from exc

    # ---------------------------------------------------------
    # Remote neu anlegen
    # ---------------------------------------------------------

    else:

        try:
            _git_command(
                [
                    "remote",
                    "add",
                    name,
                    url
                ],
                cwd=repo_dir
            )

        except Exception as exc:
            raise RuntimeError(
                _git_manager_text('remote_add', name=name, url=url, exc=exc)
            ) from exc

def _git_fetch_branch(repo_dir, remote, branch, timeout=30):
    """
    Lädt exakt einen Branch von einem Git-Remote.

    Gibt den lokalen Remote-Ref zurück:
        refs/remotes/<remote>/<branch>

    Fehler werden mit Repository/Remote/Branch verständlich
    weitergereicht.
    """

    import re

    # ---------------------------------------------------------
    # Eingaben prüfen
    # ---------------------------------------------------------

    if not repo_dir:
        raise RuntimeError(
            _git_manager_text('no_directory')
        )

    if not remote:
        raise RuntimeError(
            _git_manager_text('no_remote')
        )

    if not branch:
        raise RuntimeError(
            _git_manager_text('no_branch')
        )

    # Branch-Namen dürfen keine problematischen Steuerzeichen
    # enthalten.
    if "\n" in branch or "\r" in branch:
        raise RuntimeError(
            _git_manager_text('invalid_branch', branch=branch)
        )

    # ---------------------------------------------------------
    # Refs erzeugen
    # ---------------------------------------------------------

    refspec = (
        f"+refs/heads/{branch}:"
        f"refs/remotes/{remote}/{branch}"
    )

    ref = (
        f"refs/remotes/{remote}/{branch}"
    )

    # ---------------------------------------------------------
    # Fetch
    # ---------------------------------------------------------

    try:
        _git_command(
            [
                "fetch",
                "--no-tags",
                "--prune",
                remote,
                refspec
            ],
            cwd=repo_dir,
            timeout=timeout
        )

    except Exception as exc:
        raise RuntimeError(
            _git_manager_text('fetch_failed', remote=remote, branch=branch, timeout=timeout, exc=exc)
        ) from exc

    # ---------------------------------------------------------
    # Prüfen, ob der Remote-Ref wirklich vorhanden ist
    # ---------------------------------------------------------

    try:
        proc = _git_command(
            [
                "rev-parse",
                "--verify",
                ref
            ],
            cwd=repo_dir,
            timeout=10
        )

        commit = (proc.stdout or "").strip()

    except Exception as exc:
        raise RuntimeError(
            _git_manager_text('fetch_ref', remote=remote, branch=branch, ref=ref, exc=exc)
        ) from exc

    # ---------------------------------------------------------
    # SHA prüfen
    # ---------------------------------------------------------

    if not re.fullmatch(
        r"[0-9a-fA-F]{40}",
        commit
    ):
        raise RuntimeError(
            _git_manager_text('invalid_remote_commit', remote=remote, branch=branch, value=commit or _git_manager_text('empty'))
        )

    return ref

def _git_tree_sha(repo_dir, ref):
    """
    Ermittelt den vollständigen Commit-SHA einer Git-Referenz.

    Beispiel:
        refs/remotes/origin/master
        -> 39e78a4688b3... (40 Zeichen)

    Es wird kein Netzwerkzugriff durchgeführt.
    """

    import re

    if not repo_dir:
        raise RuntimeError(
            _git_manager_text('no_directory')
        )

    if not ref or not str(ref).strip():
        raise RuntimeError(
            _git_manager_text('no_reference')
        )

    ref = str(ref).strip()

    try:
        result = _git_command(
            [
                "rev-parse",
                "--verify",
                ref
            ],
            cwd=repo_dir,
            timeout=10
        )

    except Exception as exc:
        raise RuntimeError(
            _git_manager_text('resolve_ref', repo_dir=repo_dir, ref=ref, exc=exc)
        ) from exc

    sha = (
        result.stdout or ""
    ).strip().splitlines()[0] if (
        result.stdout or ""
    ).strip() else ""

    if not re.fullmatch(
        r"[0-9a-fA-F]{40}",
        sha
    ):
        raise RuntimeError(
            _git_manager_text('invalid_sha', ref=ref, value=sha or _git_manager_text('empty'))
        )

    return sha.lower()

