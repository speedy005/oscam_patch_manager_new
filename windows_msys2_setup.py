
# -*- coding: utf-8 -*-
"""Simplebuild Launcher – Ausbaustufe 3.

Plattformen:
    Windows + WSL2/Ubuntu
    Linux mit unterstütztem Terminal-Emulator

Tools:
    s3 / s3_gorgone
    s3_simplebuild / s3_speedy005
    s4
    ncam

Sicherheit:
    - Keine automatischen reset/clean/checkout/pull-Operationen.
    - Keine automatische Änderung von Git-Remote-URLs.
    - Keine automatische Paketinstallation.
    - Keine automatische Löschung von Logs.
    - Keine Klone in nicht leere, unbekannte Verzeichnisse.
    - Diagnosefunktionen starten keine Builds.
    - Mehrdeutige Startskripte führen zum Abbruch.

Build-Status:
    Der Status wird anhand der Build-Logs geschätzt.
    Ein fehlender Endmarker beweist nicht, dass ein Build noch läuft.
"""

from __future__ import annotations

import base64
import os
import platform
import sys
import re
import shlex
import shutil
import subprocess
import tempfile
import time
import uuid

from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

from contextvars import ContextVar
from functools import wraps

def display_release():
    """Correct legacy Python's Windows 10 label only on Windows 11 clients."""
    release = platform.release()
    if platform.system() != "Windows" or release not in ("10", "11"):
        return release
    try:
        version = sys.getwindowsversion()
        if version.product_type != 1:  # domain controllers and servers
            return "Server" if release == "11" else release
        major, minor, build = version.platform_version
        if (major, minor) == (10, 0) and build >= 22000:
            return "11"
    except (AttributeError, OSError, TypeError, ValueError):
        pass
    return release


def display_platform():
    """Keep the original build and architecture suffix in exported reports."""
    raw = platform.platform()
    if platform.system() == "Windows" and raw.startswith(("Windows-10-", "Windows-11-")):
        return "Windows-" + display_release() + "-" + raw.split("-", 2)[2]
    return raw


_LAUNCHER_LANGUAGE = ContextVar('launcher_language', default='de')
_LAUNCHER_TEXTS = {
    'de': {
        'WSL wird nur unter Windows benötigt.': 'WSL wird nur unter Windows benötigt.',
        'wsl.exe wurde nicht gefunden.': 'wsl.exe wurde nicht gefunden.',
        'Soll die Installation von WSL2 und Ubuntu angefordert werden?': 'Soll die Installation von WSL2 und Ubuntu angefordert werden?',
        'WSL2 und Ubuntu': 'WSL2 und Ubuntu',
        'Installation abgebrochen. WSL/Ubuntu wurde nicht installiert.': 'Installation abgebrochen. WSL/Ubuntu wurde nicht installiert.',
        'WSL/Ubuntu konnte nicht zur Installation angefordert werden.': 'WSL/Ubuntu konnte nicht zur Installation angefordert werden.',
        'WSL ist nicht eingerichtet oder nicht verfügbar.': 'WSL ist nicht eingerichtet oder nicht verfügbar.',
        'WSL-Distributionen konnten nicht gelesen werden.': 'WSL-Distributionen konnten nicht gelesen werden.',
        'Ubuntu wurde in WSL nicht gefunden.': 'Ubuntu wurde in WSL nicht gefunden.',
        'Der WSL-Status konnte nicht ermittelt werden.': 'Der WSL-Status konnte nicht ermittelt werden.',
        'Ubuntu konnte nicht eindeutig erkannt werden.': 'Ubuntu konnte nicht eindeutig erkannt werden.',
        'Ubuntu wird auf WSL2 umgestellt.': 'Ubuntu wird auf WSL2 umgestellt.',
        'WSL2 und Ubuntu sind verfügbar.': 'WSL2 und Ubuntu sind verfügbar.',
        'Die Repository-URL ist leer oder ungültig.': 'Die Repository-URL ist leer oder ungültig.',
        'Git wurde nicht gefunden. Keine Installation ausgeführt.': 'Git wurde nicht gefunden. Keine Installation ausgeführt.',
        'WARNUNG: Repository-Identität kann nicht geprüft werden.': 'WARNUNG: Repository-Identität kann nicht geprüft werden.',
        'Gib destination oder base_dir an.': 'Gib destination oder base_dir an.',
        'GUI-Abfrage nicht verfügbar: {exc}': 'GUI-Abfrage nicht verfügbar: {exc}',
        'Jetzt installieren? [j/N]: ': 'Jetzt installieren? [j/N]: ',
        'WSL/Ubuntu wurde zur Installation angefordert. Schließe die Einrichtung ab und starte das Modul erneut.': 'WSL/Ubuntu wurde zur Installation angefordert. Schließe die Einrichtung ab und starte das Modul erneut.',
        'Ubuntu ist noch nicht vollständig eingerichtet. Öffne Ubuntu und schließe die Ersteinrichtung ab.': 'Ubuntu ist noch nicht vollständig eingerichtet. Öffne Ubuntu und schließe die Ersteinrichtung ab.',
        'Unbekannte WSL-Version: {ubuntu_line!r}': 'Unbekannte WSL-Version: {ubuntu_line!r}',
        'Keine lesbare origin-URL im Repository: {destination}': 'Keine lesbare origin-URL im Repository: {destination}',
        'Repository-Identität stimmt nicht überein.\nZiel: {destination}\nVorhanden: {current_url}\nErwartet: {expected_url}': 'Repository-Identität stimmt nicht überein.\nZiel: {destination}\nVorhanden: {current_url}\nErwartet: {expected_url}',
        'WARNUNG: Lokale Änderungen oder unversionierte Dateien gefunden; sie werden nicht verändert.': 'WARNUNG: Lokale Änderungen oder unversionierte Dateien gefunden; sie werden nicht verändert.',
        'Das Ziel ist keine Verzeichnisstruktur: {dest}': 'Das Ziel ist keine Verzeichnisstruktur: {dest}',
        'Verwende Quellen ohne Git-Metadaten: {dest}': 'Verwende Quellen ohne Git-Metadaten: {dest}',
        'Starte: ': 'Starte: ',
        'Zeitlimit überschritten: ': 'Zeitlimit überschritten: ',
        'Befehl konnte nicht gestartet werden: ': 'Befehl konnte nicht gestartet werden: ',
        'Befehl fehlgeschlagen (Exit-Code ': 'Befehl fehlgeschlagen (Exit-Code ',
        '(keine Ausgabe)': '(keine Ausgabe)',
        'Mehrere mögliche Startskripte gefunden. Abbruch:\n': 'Mehrere mögliche Startskripte gefunden. Abbruch:\n',
        'Prüfe Repository: ': 'Prüfe Repository: ',
        'WARNUNG: Fetch fehlgeschlagen: ': 'WARNUNG: Fetch fehlgeschlagen: ',
        'Nicht leeres, unbekanntes Zielverzeichnis: ': 'Nicht leeres, unbekanntes Zielverzeichnis: ',
        '. Es wurde nichts verändert.': '. Es wurde nichts verändert.',
        'Ziel wurde während der Prüfung verändert: ': 'Ziel wurde während der Prüfung verändert: ',
        ' ist bereit: ': ' ist bereit: ',
        'Logdatei nicht gefunden: ': 'Logdatei nicht gefunden: ',
        'Windows-Pfad konnte nicht konvertiert werden: ': 'Windows-Pfad konnte nicht konvertiert werden: ',
        '\nAusgabe: ': '\nAusgabe: ',
        'WSL konnte nicht gestartet werden: ': 'WSL konnte nicht gestartet werden: ',
        'Unbekanntes Tool ': 'Unbekanntes Tool ',
        '. Erlaubt: ': '. Erlaubt: ',
        'Plattform: ': 'Plattform: ',
        'nicht gefunden': 'nicht gefunden',
        'WSL verfügbar: ': 'WSL verfügbar: ',
        'Terminal-Emulatoren: ': 'Terminal-Emulatoren: ',
        'Gib base_dir oder destination an.': 'Gib base_dir oder destination an.',
        'Diagnose: ': 'Diagnose: ',
        'Ziel: ': 'Ziel: ',
        'Zielverzeichnis fehlt; Diagnose beendet.': 'Zielverzeichnis fehlt; Diagnose beendet.',
        'Startskript: ': 'Startskript: ',
        'Lokale Änderungen/unversionierte Dateien gefunden.': 'Lokale Änderungen/unversionierte Dateien gefunden.',
        'Git-Arbeitsverzeichnis ist sauber.': 'Git-Arbeitsverzeichnis ist sauber.',
        'Kein eindeutiges Startskript für ': 'Kein eindeutiges Startskript für ',
        ' gefunden.': ' gefunden.',
        'Terminal gestartet: ': 'Terminal gestartet: ',
        'Kein Terminal konnte gestartet werden.\n': 'Kein Terminal konnte gestartet werden.\n',
        'Kein unterstützter Emulator gefunden.': 'Kein unterstützter Emulator gefunden.',
        'WSL-Quellpfad: ': 'WSL-Quellpfad: ',
        'Startbefehl: ': 'Startbefehl: ',
        'WSL-Startdatei: ': 'WSL-Startdatei: ',
        'Terminal: klassische Windows-Konsole (Fallback)': 'Terminal: klassische Windows-Konsole (Fallback)',
        'WSL-Prozess gestartet, PID=': 'WSL-Prozess gestartet, PID=',
        "Der unterstützte Menüparameter ist 'menu'.": "Der unterstützte Menüparameter ist 'menu'.",
        'FEHLER: Startdatei fehlt: ': 'FEHLER: Startdatei fehlt: ',
        'Repository-Ordner nicht erreichbar.': 'Repository-Ordner nicht erreichbar.',
        'FEHLER: util-linux script fehlt.': 'FEHLER: util-linux script fehlt.',
        'Logdatei: ': 'Logdatei: ',
        'Bitte util-linux separat installieren.': 'Bitte util-linux separat installieren.',
        'Terminal-Sitzung beendet (Exit-Code: %s)': 'Terminal-Sitzung beendet (Exit-Code: %s)',
        'Build-Log': 'Build-Log',
        'Start: ': 'Start: ',
        'Quellpfad: ': 'Quellpfad: ',
        'Befehl: ': 'Befehl: ',
        'STARTFEHLER: ': 'STARTFEHLER: ',
        'Build-Log: ': 'Build-Log: ',
        'Zielverzeichnis existiert nicht.': 'Zielverzeichnis existiert nicht.',
        'Ziel ist kein Verzeichnis.': 'Ziel ist kein Verzeichnis.',
        'Kein eindeutiges Startskript gefunden.': 'Kein eindeutiges Startskript gefunden.',
        'Git wurde nicht gefunden.': 'Git wurde nicht gefunden.',
        'origin fehlt oder stimmt nicht mit der konfigurierten Repository-URL überein.': 'origin fehlt oder stimmt nicht mit der konfigurierten Repository-URL überein.',
        'Heuristische Suche; Treffer sind keine garantierte Root-Cause-Diagnose.': 'Heuristische Suche; Treffer sind keine garantierte Root-Cause-Diagnose.',
        'Tool-Aliase': 'Tool-Aliase',
        'Getrennte S3-Ziele': 'Getrennte S3-Ziele',
        'Git-URL-Normalisierung': 'Git-URL-Normalisierung',
        'Build-Statusmarker': 'Build-Statusmarker',
        'Selbsttest erfolgreich.': 'Selbsttest erfolgreich.',
        'SELBSTTEST FEHLGESCHLAGEN: ': 'SELBSTTEST FEHLGESCHLAGEN: ',
        'Simplebuild Launcher – Ausbaustufe 3': 'Simplebuild Launcher – Ausbaustufe 3',
        'Der Selbsttest startet keine Builds und verändert keine Repositorys.': 'Der Selbsttest startet keine Builds und verändert keine Repositorys.',
        'Simplebuild Diagnosebericht': 'Simplebuild Diagnosebericht',
        'Erstellt: ': 'Erstellt: ',
    },
    'en': {
        'WSL wird nur unter Windows benötigt.': 'WSL is only required on Windows.',
        'wsl.exe wurde nicht gefunden.': 'wsl.exe was not found.',
        'Soll die Installation von WSL2 und Ubuntu angefordert werden?': 'Request installation of WSL2 and Ubuntu?',
        'WSL2 und Ubuntu': 'WSL2 and Ubuntu',
        'Installation abgebrochen. WSL/Ubuntu wurde nicht installiert.': 'Installation cancelled. WSL/Ubuntu was not installed.',
        'WSL/Ubuntu konnte nicht zur Installation angefordert werden.': 'Could not request WSL/Ubuntu installation.',
        'WSL ist nicht eingerichtet oder nicht verfügbar.': 'WSL is not configured or unavailable.',
        'WSL-Distributionen konnten nicht gelesen werden.': 'Could not read WSL distributions.',
        'Ubuntu wurde in WSL nicht gefunden.': 'Ubuntu was not found in WSL.',
        'Der WSL-Status konnte nicht ermittelt werden.': 'Could not determine WSL status.',
        'Ubuntu konnte nicht eindeutig erkannt werden.': 'Ubuntu could not be identified unambiguously.',
        'Ubuntu wird auf WSL2 umgestellt.': 'Converting Ubuntu to WSL2.',
        'WSL2 und Ubuntu sind verfügbar.': 'WSL2 and Ubuntu are available.',
        'Die Repository-URL ist leer oder ungültig.': 'The repository URL is empty or invalid.',
        'Git wurde nicht gefunden. Keine Installation ausgeführt.': 'Git was not found. No installation performed.',
        'WARNUNG: Repository-Identität kann nicht geprüft werden.': 'WARNING: Repository identity cannot be verified.',
        'Gib destination oder base_dir an.': 'Specify destination or base_dir.',
        'GUI-Abfrage nicht verfügbar: {exc}': 'GUI prompt unavailable: {exc}',
        'Jetzt installieren? [j/N]: ': 'Install now? [y/N]: ',
        'WSL/Ubuntu wurde zur Installation angefordert. Schließe die Einrichtung ab und starte das Modul erneut.': 'WSL/Ubuntu installation has been requested. Complete the setup and restart the module.',
        'Ubuntu ist noch nicht vollständig eingerichtet. Öffne Ubuntu und schließe die Ersteinrichtung ab.': 'Ubuntu setup is incomplete. Open Ubuntu and complete the initial setup.',
        'Unbekannte WSL-Version: {ubuntu_line!r}': 'Unknown WSL version: {ubuntu_line!r}',
        'Keine lesbare origin-URL im Repository: {destination}': 'No readable origin URL in repository: {destination}',
        'Repository-Identität stimmt nicht überein.\nZiel: {destination}\nVorhanden: {current_url}\nErwartet: {expected_url}': 'Repository identity mismatch.\nDestination: {destination}\nActual: {current_url}\nExpected: {expected_url}',
        'WARNUNG: Lokale Änderungen oder unversionierte Dateien gefunden; sie werden nicht verändert.': 'WARNING: Local changes or untracked files found; they will not be modified.',
        'Das Ziel ist keine Verzeichnisstruktur: {dest}': 'The destination is not a directory: {dest}',
        'Verwende Quellen ohne Git-Metadaten: {dest}': 'Using sources without Git metadata: {dest}',
        'Starte: ': 'Starting: ',
        'Zeitlimit überschritten: ': 'Time limit exceeded: ',
        'Befehl konnte nicht gestartet werden: ': 'Could not start command: ',
        'Befehl fehlgeschlagen (Exit-Code ': 'Command failed (exit code ',
        '(keine Ausgabe)': '(no output)',
        'Mehrere mögliche Startskripte gefunden. Abbruch:\n': 'Multiple possible startup scripts found. Aborting:\n',
        'Prüfe Repository: ': 'Checking repository: ',
        'WARNUNG: Fetch fehlgeschlagen: ': 'WARNING: Fetch failed: ',
        'Nicht leeres, unbekanntes Zielverzeichnis: ': 'Non-empty, unknown destination directory: ',
        '. Es wurde nichts verändert.': '. Nothing was modified.',
        'Ziel wurde während der Prüfung verändert: ': 'Destination changed during verification: ',
        ' ist bereit: ': ' is ready: ',
        'Logdatei nicht gefunden: ': 'Log file not found: ',
        'Windows-Pfad konnte nicht konvertiert werden: ': 'Could not convert Windows path: ',
        '\nAusgabe: ': '\nOutput: ',
        'WSL konnte nicht gestartet werden: ': 'Could not start WSL: ',
        'Unbekanntes Tool ': 'Unknown tool ',
        '. Erlaubt: ': '. Allowed: ',
        'Plattform: ': 'Platform: ',
        'nicht gefunden': 'not found',
        'WSL verfügbar: ': 'WSL available: ',
        'Terminal-Emulatoren: ': 'Terminal emulators: ',
        'Gib base_dir oder destination an.': 'Specify base_dir or destination.',
        'Diagnose: ': 'Diagnostics: ',
        'Ziel: ': 'Destination: ',
        'Zielverzeichnis fehlt; Diagnose beendet.': 'Destination directory missing; diagnostics finished.',
        'Startskript: ': 'Startup script: ',
        'Lokale Änderungen/unversionierte Dateien gefunden.': 'Local changes/untracked files found.',
        'Git-Arbeitsverzeichnis ist sauber.': 'Git working directory is clean.',
        'Kein eindeutiges Startskript für ': 'No unique startup script for ',
        ' gefunden.': ' found.',
        'Terminal gestartet: ': 'Terminal started: ',
        'Kein Terminal konnte gestartet werden.\n': 'No terminal could be started.\n',
        'Kein unterstützter Emulator gefunden.': 'No supported emulator found.',
        'WSL-Quellpfad: ': 'WSL source path: ',
        'Startbefehl: ': 'Startup command: ',
        'WSL-Startdatei: ': 'WSL startup file: ',
        'Terminal: klassische Windows-Konsole (Fallback)': 'Terminal: classic Windows console (fallback)',
        'WSL-Prozess gestartet, PID=': 'WSL process started, PID=',
        "Der unterstützte Menüparameter ist 'menu'.": "The supported menu parameter is 'menu'.",
        'FEHLER: Startdatei fehlt: ': 'ERROR: Startup file missing: ',
        'Repository-Ordner nicht erreichbar.': 'Repository directory inaccessible.',
        'FEHLER: util-linux script fehlt.': 'ERROR: util-linux script is missing.',
        'Logdatei: ': 'Log file: ',
        'Bitte util-linux separat installieren.': 'Please install util-linux separately.',
        'Terminal-Sitzung beendet (Exit-Code: %s)': 'Terminal session ended (exit code: %s)',
        'Build-Log': 'Build log',
        'Start: ': 'Start: ',
        'Quellpfad: ': 'Source path: ',
        'Befehl: ': 'Command: ',
        'STARTFEHLER: ': 'STARTUP ERROR: ',
        'Build-Log: ': 'Build log: ',
        'Zielverzeichnis existiert nicht.': 'Destination directory does not exist.',
        'Ziel ist kein Verzeichnis.': 'Destination is not a directory.',
        'Kein eindeutiges Startskript gefunden.': 'No unique startup script found.',
        'Git wurde nicht gefunden.': 'Git was not found.',
        'origin fehlt oder stimmt nicht mit der konfigurierten Repository-URL überein.': 'origin is missing or does not match the configured repository URL.',
        'Heuristische Suche; Treffer sind keine garantierte Root-Cause-Diagnose.': 'Heuristic search; matches do not guarantee identification of the root cause.',
        'Tool-Aliase': 'Tool aliases',
        'Getrennte S3-Ziele': 'Separate S3 destinations',
        'Git-URL-Normalisierung': 'Git URL normalization',
        'Build-Statusmarker': 'Build status markers',
        'Selbsttest erfolgreich.': 'Self-test successful.',
        'SELBSTTEST FEHLGESCHLAGEN: ': 'SELF-TEST FAILED: ',
        'Simplebuild Launcher – Ausbaustufe 3': 'Simplebuild Launcher – development stage 3',
        'Der Selbsttest startet keine Builds und verändert keine Repositorys.': 'The self-test does not start builds or modify repositories.',
        'Simplebuild Diagnosebericht': 'Simplebuild diagnostic report',
        'Erstellt: ': 'Created: ',
    },
    'it': {
        'WSL wird nur unter Windows benötigt.': 'WSL è necessario solo su Windows.',
        'wsl.exe wurde nicht gefunden.': 'wsl.exe non trovato.',
        'Soll die Installation von WSL2 und Ubuntu angefordert werden?': "Richiedere l'installazione di WSL2 e Ubuntu?",
        'WSL2 und Ubuntu': 'WSL2 e Ubuntu',
        'Installation abgebrochen. WSL/Ubuntu wurde nicht installiert.': 'Installazione annullata. WSL/Ubuntu non è stato installato.',
        'WSL/Ubuntu konnte nicht zur Installation angefordert werden.': "Impossibile richiedere l'installazione di WSL/Ubuntu.",
        'WSL ist nicht eingerichtet oder nicht verfügbar.': 'WSL non è configurato o non è disponibile.',
        'WSL-Distributionen konnten nicht gelesen werden.': 'Impossibile leggere le distribuzioni WSL.',
        'Ubuntu wurde in WSL nicht gefunden.': 'Ubuntu non trovato in WSL.',
        'Der WSL-Status konnte nicht ermittelt werden.': 'Impossibile determinare lo stato di WSL.',
        'Ubuntu konnte nicht eindeutig erkannt werden.': 'Impossibile identificare Ubuntu in modo univoco.',
        'Ubuntu wird auf WSL2 umgestellt.': 'Conversione di Ubuntu a WSL2.',
        'WSL2 und Ubuntu sind verfügbar.': 'WSL2 e Ubuntu sono disponibili.',
        'Die Repository-URL ist leer oder ungültig.': "L'URL del repository è vuoto o non valido.",
        'Git wurde nicht gefunden. Keine Installation ausgeführt.': 'Git non trovato. Nessuna installazione eseguita.',
        'WARNUNG: Repository-Identität kann nicht geprüft werden.': "ATTENZIONE: impossibile verificare l'identità del repository.",
        'Gib destination oder base_dir an.': 'Specificare destination o base_dir.',
        'GUI-Abfrage nicht verfügbar: {exc}': 'Finestra di conferma non disponibile: {exc}',
        'Jetzt installieren? [j/N]: ': 'Installare ora? [s/N]: ',
        'WSL/Ubuntu wurde zur Installation angefordert. Schließe die Einrichtung ab und starte das Modul erneut.': "È stata richiesta l'installazione di WSL/Ubuntu. Completa la configurazione e riavvia il modulo.",
        'Ubuntu ist noch nicht vollständig eingerichtet. Öffne Ubuntu und schließe die Ersteinrichtung ab.': 'La configurazione di Ubuntu è incompleta. Apri Ubuntu e completa la configurazione iniziale.',
        'Unbekannte WSL-Version: {ubuntu_line!r}': 'Versione WSL sconosciuta: {ubuntu_line!r}',
        'Keine lesbare origin-URL im Repository: {destination}': 'Nessun URL origin leggibile nel repository: {destination}',
        'Repository-Identität stimmt nicht überein.\nZiel: {destination}\nVorhanden: {current_url}\nErwartet: {expected_url}': 'Identità del repository non corrispondente.\nDestinazione: {destination}\nAttuale: {current_url}\nPrevisto: {expected_url}',
        'WARNUNG: Lokale Änderungen oder unversionierte Dateien gefunden; sie werden nicht verändert.': 'ATTENZIONE: modifiche locali o file non tracciati rilevati; non saranno modificati.',
        'Das Ziel ist keine Verzeichnisstruktur: {dest}': 'La destinazione non è una directory: {dest}',
        'Verwende Quellen ohne Git-Metadaten: {dest}': 'Utilizzo di sorgenti senza metadati Git: {dest}',
        'Starte: ': 'Avvio: ',
        'Zeitlimit überschritten: ': 'Tempo limite superato: ',
        'Befehl konnte nicht gestartet werden: ': 'Impossibile avviare il comando: ',
        'Befehl fehlgeschlagen (Exit-Code ': 'Comando non riuscito (codice di uscita ',
        '(keine Ausgabe)': '(nessun output)',
        'Mehrere mögliche Startskripte gefunden. Abbruch:\n': 'Trovati più script di avvio possibili. Operazione annullata:\n',
        'Prüfe Repository: ': 'Verifica del repository: ',
        'WARNUNG: Fetch fehlgeschlagen: ': 'ATTENZIONE: fetch non riuscito: ',
        'Nicht leeres, unbekanntes Zielverzeichnis: ': 'Directory di destinazione sconosciuta e non vuota: ',
        '. Es wurde nichts verändert.': '. Non è stato modificato nulla.',
        'Ziel wurde während der Prüfung verändert: ': 'Destinazione modificata durante la verifica: ',
        ' ist bereit: ': ' è pronto: ',
        'Logdatei nicht gefunden: ': 'File di log non trovato: ',
        'Windows-Pfad konnte nicht konvertiert werden: ': 'Impossibile convertire il percorso Windows: ',
        '\nAusgabe: ': '\nOutput: ',
        'WSL konnte nicht gestartet werden: ': 'Impossibile avviare WSL: ',
        'Unbekanntes Tool ': 'Strumento sconosciuto ',
        '. Erlaubt: ': '. Consentiti: ',
        'Plattform: ': 'Piattaforma: ',
        'nicht gefunden': 'non trovato',
        'WSL verfügbar: ': 'WSL disponibile: ',
        'Terminal-Emulatoren: ': 'Emulatori di terminale: ',
        'Gib base_dir oder destination an.': 'Specificare base_dir o destination.',
        'Diagnose: ': 'Diagnostica: ',
        'Ziel: ': 'Destinazione: ',
        'Zielverzeichnis fehlt; Diagnose beendet.': 'Directory di destinazione mancante; diagnostica terminata.',
        'Startskript: ': 'Script di avvio: ',
        'Lokale Änderungen/unversionierte Dateien gefunden.': 'Trovate modifiche locali/file non tracciati.',
        'Git-Arbeitsverzeichnis ist sauber.': 'La directory di lavoro Git è pulita.',
        'Kein eindeutiges Startskript für ': 'Nessuno script di avvio univoco per ',
        ' gefunden.': ' trovato.',
        'Terminal gestartet: ': 'Terminale avviato: ',
        'Kein Terminal konnte gestartet werden.\n': 'Impossibile avviare un terminale.\n',
        'Kein unterstützter Emulator gefunden.': 'Nessun emulatore supportato trovato.',
        'WSL-Quellpfad: ': 'Percorso sorgente WSL: ',
        'Startbefehl: ': 'Comando di avvio: ',
        'WSL-Startdatei: ': 'File di avvio WSL: ',
        'Terminal: klassische Windows-Konsole (Fallback)': 'Terminale: console Windows classica (alternativa)',
        'WSL-Prozess gestartet, PID=': 'Processo WSL avviato, PID=',
        "Der unterstützte Menüparameter ist 'menu'.": "Il parametro di menu supportato è 'menu'.",
        'FEHLER: Startdatei fehlt: ': 'ERRORE: File di avvio mancante: ',
        'Repository-Ordner nicht erreichbar.': 'Directory del repository non accessibile.',
        'FEHLER: util-linux script fehlt.': 'ERRORE: Manca script di util-linux.',
        'Logdatei: ': 'File di registro: ',
        'Bitte util-linux separat installieren.': 'Installare util-linux separatamente.',
        'Terminal-Sitzung beendet (Exit-Code: %s)': 'Sessione terminale terminata (codice di uscita: %s)',
        'Build-Log': 'Registro di compilazione',
        'Start: ': 'Avvio: ',
        'Quellpfad: ': 'Percorso sorgente: ',
        'Befehl: ': 'Comando: ',
        'STARTFEHLER: ': 'ERRORE DI AVVIO: ',
        'Build-Log: ': 'Registro di compilazione: ',
        'Zielverzeichnis existiert nicht.': 'La directory di destinazione non esiste.',
        'Ziel ist kein Verzeichnis.': 'La destinazione non è una directory.',
        'Kein eindeutiges Startskript gefunden.': 'Nessuno script di avvio univoco trovato.',
        'Git wurde nicht gefunden.': 'Git non è stato trovato.',
        'origin fehlt oder stimmt nicht mit der konfigurierten Repository-URL überein.': "origin manca o non corrisponde all'URL del repository configurato.",
        'Heuristische Suche; Treffer sind keine garantierte Root-Cause-Diagnose.': "Ricerca euristica; i risultati non garantiscono l'identificazione della causa principale.",
        'Tool-Aliase': 'Alias degli strumenti',
        'Getrennte S3-Ziele': 'Destinazioni S3 separate',
        'Git-URL-Normalisierung': 'Normalizzazione URL Git',
        'Build-Statusmarker': 'Marcatori di stato della compilazione',
        'Selbsttest erfolgreich.': 'Autotest riuscito.',
        'SELBSTTEST FEHLGESCHLAGEN: ': 'AUTOTEST NON RIUSCITO: ',
        'Simplebuild Launcher – Ausbaustufe 3': 'Simplebuild Launcher – fase di sviluppo 3',
        'Der Selbsttest startet keine Builds und verändert keine Repositorys.': "L'autotest non avvia compilazioni né modifica repository.",
        'Simplebuild Diagnosebericht': 'Rapporto diagnostico Simplebuild',
        'Erstellt: ': 'Creato: ',
    },
    'gr': {
        'WSL wird nur unter Windows benötigt.': 'Το WSL απαιτείται μόνο στα Windows.',
        'wsl.exe wurde nicht gefunden.': 'Το wsl.exe δεν βρέθηκε.',
        'Soll die Installation von WSL2 und Ubuntu angefordert werden?': 'Να ζητηθεί η εγκατάσταση του WSL2 και του Ubuntu;',
        'WSL2 und Ubuntu': 'WSL2 και Ubuntu',
        'Installation abgebrochen. WSL/Ubuntu wurde nicht installiert.': 'Η εγκατάσταση ακυρώθηκε. Το WSL/Ubuntu δεν εγκαταστάθηκε.',
        'WSL/Ubuntu konnte nicht zur Installation angefordert werden.': 'Δεν ήταν δυνατή η αίτηση εγκατάστασης του WSL/Ubuntu.',
        'WSL ist nicht eingerichtet oder nicht verfügbar.': 'Το WSL δεν έχει ρυθμιστεί ή δεν είναι διαθέσιμο.',
        'WSL-Distributionen konnten nicht gelesen werden.': 'Δεν ήταν δυνατή η ανάγνωση των διανομών WSL.',
        'Ubuntu wurde in WSL nicht gefunden.': 'Το Ubuntu δεν βρέθηκε στο WSL.',
        'Der WSL-Status konnte nicht ermittelt werden.': 'Δεν ήταν δυνατός ο προσδιορισμός της κατάστασης WSL.',
        'Ubuntu konnte nicht eindeutig erkannt werden.': 'Δεν ήταν δυνατή η σαφής αναγνώριση του Ubuntu.',
        'Ubuntu wird auf WSL2 umgestellt.': 'Μετατροπή του Ubuntu σε WSL2.',
        'WSL2 und Ubuntu sind verfügbar.': 'Το WSL2 και το Ubuntu είναι διαθέσιμα.',
        'Die Repository-URL ist leer oder ungültig.': 'Η διεύθυνση URL του αποθετηρίου είναι κενή ή μη έγκυρη.',
        'Git wurde nicht gefunden. Keine Installation ausgeführt.': 'Το Git δεν βρέθηκε. Δεν πραγματοποιήθηκε εγκατάσταση.',
        'WARNUNG: Repository-Identität kann nicht geprüft werden.': 'ΠΡΟΕΙΔΟΠΟΙΗΣΗ: Δεν μπορεί να επαληθευτεί η ταυτότητα του αποθετηρίου.',
        'Gib destination oder base_dir an.': 'Καθορίστε destination ή base_dir.',
        'GUI-Abfrage nicht verfügbar: {exc}': 'Το παράθυρο επιβεβαίωσης δεν είναι διαθέσιμο: {exc}',
        'Jetzt installieren? [j/N]: ': 'Εγκατάσταση τώρα; [ν/Ο]: ',
        'WSL/Ubuntu wurde zur Installation angefordert. Schließe die Einrichtung ab und starte das Modul erneut.': 'Ζητήθηκε η εγκατάσταση του WSL/Ubuntu. Ολοκληρώστε τη ρύθμιση και επανεκκινήστε τη μονάδα.',
        'Ubuntu ist noch nicht vollständig eingerichtet. Öffne Ubuntu und schließe die Ersteinrichtung ab.': 'Η ρύθμιση του Ubuntu δεν έχει ολοκληρωθεί. Ανοίξτε το Ubuntu και ολοκληρώστε την αρχική ρύθμιση.',
        'Unbekannte WSL-Version: {ubuntu_line!r}': 'Άγνωστη έκδοση WSL: {ubuntu_line!r}',
        'Keine lesbare origin-URL im Repository: {destination}': 'Δεν υπάρχει αναγνώσιμο URL origin στο αποθετήριο: {destination}',
        'Repository-Identität stimmt nicht überein.\nZiel: {destination}\nVorhanden: {current_url}\nErwartet: {expected_url}': 'Η ταυτότητα του αποθετηρίου δεν συμφωνεί.\nΠροορισμός: {destination}\nΥπάρχον: {current_url}\nΑναμενόμενο: {expected_url}',
        'WARNUNG: Lokale Änderungen oder unversionierte Dateien gefunden; sie werden nicht verändert.': 'ΠΡΟΕΙΔΟΠΟΙΗΣΗ: Βρέθηκαν τοπικές αλλαγές ή μη καταγεγραμμένα αρχεία· δεν θα τροποποιηθούν.',
        'Das Ziel ist keine Verzeichnisstruktur: {dest}': 'Ο προορισμός δεν είναι κατάλογος: {dest}',
        'Verwende Quellen ohne Git-Metadaten: {dest}': 'Χρήση πηγών χωρίς μεταδεδομένα Git: {dest}',
        'Starte: ': 'Εκκίνηση: ',
        'Zeitlimit überschritten: ': 'Υπέρβαση χρονικού ορίου: ',
        'Befehl konnte nicht gestartet werden: ': 'Αδυναμία εκκίνησης εντολής: ',
        'Befehl fehlgeschlagen (Exit-Code ': 'Η εντολή απέτυχε (κωδικός εξόδου ',
        '(keine Ausgabe)': '(χωρίς έξοδο)',
        'Mehrere mögliche Startskripte gefunden. Abbruch:\n': 'Βρέθηκαν πολλαπλά πιθανά σενάρια εκκίνησης. Διακοπή:\n',
        'Prüfe Repository: ': 'Έλεγχος αποθετηρίου: ',
        'WARNUNG: Fetch fehlgeschlagen: ': 'ΠΡΟΕΙΔΟΠΟΙΗΣΗ: Αποτυχία fetch: ',
        'Nicht leeres, unbekanntes Zielverzeichnis: ': 'Άγνωστος, μη κενός κατάλογος προορισμού: ',
        '. Es wurde nichts verändert.': '. Δεν τροποποιήθηκε τίποτα.',
        'Ziel wurde während der Prüfung verändert: ': 'Ο προορισμός άλλαξε κατά τον έλεγχο: ',
        ' ist bereit: ': ' είναι έτοιμο: ',
        'Logdatei nicht gefunden: ': 'Το αρχείο καταγραφής δεν βρέθηκε: ',
        'Windows-Pfad konnte nicht konvertiert werden: ': 'Αδυναμία μετατροπής διαδρομής Windows: ',
        '\nAusgabe: ': '\nΈξοδος: ',
        'WSL konnte nicht gestartet werden: ': 'Αδυναμία εκκίνησης WSL: ',
        'Unbekanntes Tool ': 'Άγνωστο εργαλείο ',
        '. Erlaubt: ': '. Επιτρεπόμενα: ',
        'Plattform: ': 'Πλατφόρμα: ',
        'nicht gefunden': 'δεν βρέθηκε',
        'WSL verfügbar: ': 'WSL διαθέσιμο: ',
        'Terminal-Emulatoren: ': 'Εξομοιωτές τερματικού: ',
        'Gib base_dir oder destination an.': 'Καθορίστε base_dir ή destination.',
        'Diagnose: ': 'Διάγνωση: ',
        'Ziel: ': 'Προορισμός: ',
        'Zielverzeichnis fehlt; Diagnose beendet.': 'Λείπει ο κατάλογος προορισμού· η διάγνωση ολοκληρώθηκε.',
        'Startskript: ': 'Σενάριο εκκίνησης: ',
        'Lokale Änderungen/unversionierte Dateien gefunden.': 'Βρέθηκαν τοπικές αλλαγές/μη καταγεγραμμένα αρχεία.',
        'Git-Arbeitsverzeichnis ist sauber.': 'Ο κατάλογος εργασίας Git είναι καθαρός.',
        'Kein eindeutiges Startskript für ': 'Δεν υπάρχει μοναδικό σενάριο εκκίνησης για ',
        ' gefunden.': ' δεν βρέθηκε.',
        'Terminal gestartet: ': 'Το τερματικό ξεκίνησε: ',
        'Kein Terminal konnte gestartet werden.\n': 'Δεν ήταν δυνατή η εκκίνηση τερματικού.\n',
        'Kein unterstützter Emulator gefunden.': 'Δεν βρέθηκε υποστηριζόμενος εξομοιωτής.',
        'WSL-Quellpfad: ': 'Διαδρομή πηγής WSL: ',
        'Startbefehl: ': 'Εντολή εκκίνησης: ',
        'WSL-Startdatei: ': 'Αρχείο εκκίνησης WSL: ',
        'Terminal: klassische Windows-Konsole (Fallback)': 'Τερματικό: κλασική κονσόλα Windows (εναλλακτική)',
        'WSL-Prozess gestartet, PID=': 'Η διεργασία WSL ξεκίνησε, PID=',
        "Der unterstützte Menüparameter ist 'menu'.": "Η υποστηριζόμενη παράμετρος μενού είναι 'menu'.",
        'FEHLER: Startdatei fehlt: ': 'ΣΦΑΛΜΑ: Λείπει το αρχείο εκκίνησης: ',
        'Repository-Ordner nicht erreichbar.': 'Ο κατάλογος αποθετηρίου δεν είναι προσβάσιμος.',
        'FEHLER: util-linux script fehlt.': 'ΣΦΑΛΜΑ: Λείπει το script του util-linux.',
        'Logdatei: ': 'Αρχείο καταγραφής: ',
        'Bitte util-linux separat installieren.': 'Εγκαταστήστε το util-linux ξεχωριστά.',
        'Terminal-Sitzung beendet (Exit-Code: %s)': 'Η συνεδρία τερματικού ολοκληρώθηκε (κωδικός εξόδου: %s)',
        'Build-Log': 'Καταγραφή μεταγλώττισης',
        'Start: ': 'Έναρξη: ',
        'Quellpfad: ': 'Διαδρομή πηγής: ',
        'Befehl: ': 'Εντολή: ',
        'STARTFEHLER: ': 'ΣΦΑΛΜΑ ΕΚΚΙΝΗΣΗΣ: ',
        'Build-Log: ': 'Καταγραφή μεταγλώττισης: ',
        'Zielverzeichnis existiert nicht.': 'Ο κατάλογος προορισμού δεν υπάρχει.',
        'Ziel ist kein Verzeichnis.': 'Ο προορισμός δεν είναι κατάλογος.',
        'Kein eindeutiges Startskript gefunden.': 'Δεν βρέθηκε μοναδικό σενάριο εκκίνησης.',
        'Git wurde nicht gefunden.': 'Το Git δεν βρέθηκε.',
        'origin fehlt oder stimmt nicht mit der konfigurierten Repository-URL überein.': 'Το origin λείπει ή δεν αντιστοιχεί στη διαμορφωμένη διεύθυνση URL του αποθετηρίου.',
        'Heuristische Suche; Treffer sind keine garantierte Root-Cause-Diagnose.': 'Ευρετική αναζήτηση· τα ευρήματα δεν εγγυώνται τον εντοπισμό της βασικής αιτίας.',
        'Tool-Aliase': 'Ψευδώνυμα εργαλείων',
        'Getrennte S3-Ziele': 'Ξεχωριστοί προορισμοί S3',
        'Git-URL-Normalisierung': 'Κανονικοποίηση URL Git',
        'Build-Statusmarker': 'Δείκτες κατάστασης μεταγλώττισης',
        'Selbsttest erfolgreich.': 'Ο αυτοέλεγχος ολοκληρώθηκε επιτυχώς.',
        'SELBSTTEST FEHLGESCHLAGEN: ': 'ΑΠΟΤΥΧΙΑ ΑΥΤΟΕΛΕΓΧΟΥ: ',
        'Simplebuild Launcher – Ausbaustufe 3': 'Simplebuild Launcher – στάδιο ανάπτυξης 3',
        'Der Selbsttest startet keine Builds und verändert keine Repositorys.': 'Ο αυτοέλεγχος δεν ξεκινά μεταγλωττίσεις ούτε τροποποιεί αποθετήρια.',
        'Simplebuild Diagnosebericht': 'Αναφορά διαγνωστικού ελέγχου Simplebuild',
        'Erstellt: ': 'Δημιουργήθηκε: ',
    },
    'pl': {
        'WSL wird nur unter Windows benötigt.': 'WSL jest wymagany tylko w systemie Windows.',
        'wsl.exe wurde nicht gefunden.': 'Nie znaleziono wsl.exe.',
        'Soll die Installation von WSL2 und Ubuntu angefordert werden?': 'Czy zlecić instalację WSL2 i Ubuntu?',
        'WSL2 und Ubuntu': 'WSL2 i Ubuntu',
        'Installation abgebrochen. WSL/Ubuntu wurde nicht installiert.': 'Anulowano instalację. Nie zainstalowano WSL/Ubuntu.',
        'WSL/Ubuntu konnte nicht zur Installation angefordert werden.': 'Nie można zlecić instalacji WSL/Ubuntu.',
        'WSL ist nicht eingerichtet oder nicht verfügbar.': 'WSL nie jest skonfigurowany lub jest niedostępny.',
        'WSL-Distributionen konnten nicht gelesen werden.': 'Nie można odczytać dystrybucji WSL.',
        'Ubuntu wurde in WSL nicht gefunden.': 'Nie znaleziono Ubuntu w WSL.',
        'Der WSL-Status konnte nicht ermittelt werden.': 'Nie można ustalić stanu WSL.',
        'Ubuntu konnte nicht eindeutig erkannt werden.': 'Nie można jednoznacznie rozpoznać Ubuntu.',
        'Ubuntu wird auf WSL2 umgestellt.': 'Konwertowanie Ubuntu do WSL2.',
        'WSL2 und Ubuntu sind verfügbar.': 'WSL2 i Ubuntu są dostępne.',
        'Die Repository-URL ist leer oder ungültig.': 'Adres URL repozytorium jest pusty lub nieprawidłowy.',
        'Git wurde nicht gefunden. Keine Installation ausgeführt.': 'Nie znaleziono Git. Nie wykonano instalacji.',
        'WARNUNG: Repository-Identität kann nicht geprüft werden.': 'OSTRZEŻENIE: Nie można zweryfikować tożsamości repozytorium.',
        'Gib destination oder base_dir an.': 'Podaj destination lub base_dir.',
        'GUI-Abfrage nicht verfügbar: {exc}': 'Okno potwierdzenia niedostępne: {exc}',
        'Jetzt installieren? [j/N]: ': 'Zainstalować teraz? [t/N]: ',
        'WSL/Ubuntu wurde zur Installation angefordert. Schließe die Einrichtung ab und starte das Modul erneut.': 'Zlecono instalację WSL/Ubuntu. Zakończ konfigurację i uruchom moduł ponownie.',
        'Ubuntu ist noch nicht vollständig eingerichtet. Öffne Ubuntu und schließe die Ersteinrichtung ab.': 'Konfiguracja Ubuntu nie została ukończona. Otwórz Ubuntu i zakończ konfigurację początkową.',
        'Unbekannte WSL-Version: {ubuntu_line!r}': 'Nieznana wersja WSL: {ubuntu_line!r}',
        'Keine lesbare origin-URL im Repository: {destination}': 'Brak czytelnego adresu URL origin w repozytorium: {destination}',
        'Repository-Identität stimmt nicht überein.\nZiel: {destination}\nVorhanden: {current_url}\nErwartet: {expected_url}': 'Niezgodna tożsamość repozytorium.\nCel: {destination}\nObecny: {current_url}\nOczekiwany: {expected_url}',
        'WARNUNG: Lokale Änderungen oder unversionierte Dateien gefunden; sie werden nicht verändert.': 'OSTRZEŻENIE: Znaleziono lokalne zmiany lub nieśledzone pliki; nie zostaną zmodyfikowane.',
        'Das Ziel ist keine Verzeichnisstruktur: {dest}': 'Cel nie jest katalogiem: {dest}',
        'Verwende Quellen ohne Git-Metadaten: {dest}': 'Używanie źródeł bez metadanych Git: {dest}',
        'Starte: ': 'Uruchamianie: ',
        'Zeitlimit überschritten: ': 'Przekroczono limit czasu: ',
        'Befehl konnte nicht gestartet werden: ': 'Nie można uruchomić polecenia: ',
        'Befehl fehlgeschlagen (Exit-Code ': 'Polecenie nie powiodło się (kod wyjścia ',
        '(keine Ausgabe)': '(brak danych wyjściowych)',
        'Mehrere mögliche Startskripte gefunden. Abbruch:\n': 'Znaleziono kilka możliwych skryptów startowych. Przerwano:\n',
        'Prüfe Repository: ': 'Sprawdzanie repozytorium: ',
        'WARNUNG: Fetch fehlgeschlagen: ': 'OSTRZEŻENIE: Fetch nie powiódł się: ',
        'Nicht leeres, unbekanntes Zielverzeichnis: ': 'Niepusty, nieznany katalog docelowy: ',
        '. Es wurde nichts verändert.': '. Nic nie zostało zmienione.',
        'Ziel wurde während der Prüfung verändert: ': 'Cel zmienił się podczas weryfikacji: ',
        ' ist bereit: ': ' jest gotowy: ',
        'Logdatei nicht gefunden: ': 'Nie znaleziono pliku dziennika: ',
        'Windows-Pfad konnte nicht konvertiert werden: ': 'Nie można przekonwertować ścieżki Windows: ',
        '\nAusgabe: ': '\nDane wyjściowe: ',
        'WSL konnte nicht gestartet werden: ': 'Nie można uruchomić WSL: ',
        'Unbekanntes Tool ': 'Nieznane narzędzie ',
        '. Erlaubt: ': '. Dozwolone: ',
        'Plattform: ': 'Platforma: ',
        'nicht gefunden': 'nie znaleziono',
        'WSL verfügbar: ': 'WSL dostępny: ',
        'Terminal-Emulatoren: ': 'Emulatory terminala: ',
        'Gib base_dir oder destination an.': 'Podaj base_dir lub destination.',
        'Diagnose: ': 'Diagnostyka: ',
        'Ziel: ': 'Cel: ',
        'Zielverzeichnis fehlt; Diagnose beendet.': 'Brak katalogu docelowego; zakończono diagnostykę.',
        'Startskript: ': 'Skrypt startowy: ',
        'Lokale Änderungen/unversionierte Dateien gefunden.': 'Znaleziono lokalne zmiany/nieśledzone pliki.',
        'Git-Arbeitsverzeichnis ist sauber.': 'Katalog roboczy Git jest czysty.',
        'Kein eindeutiges Startskript für ': 'Brak jednoznacznego skryptu startowego dla ',
        ' gefunden.': ' — nie znaleziono.',
        'Terminal gestartet: ': 'Uruchomiono terminal: ',
        'Kein Terminal konnte gestartet werden.\n': 'Nie można uruchomić terminala.\n',
        'Kein unterstützter Emulator gefunden.': 'Nie znaleziono obsługiwanego emulatora.',
        'WSL-Quellpfad: ': 'Ścieżka źródłowa WSL: ',
        'Startbefehl: ': 'Polecenie startowe: ',
        'WSL-Startdatei: ': 'Plik startowy WSL: ',
        'Terminal: klassische Windows-Konsole (Fallback)': 'Terminal: klasyczna konsola Windows (awaryjnie)',
        'WSL-Prozess gestartet, PID=': 'Uruchomiono proces WSL, PID=',
        "Der unterstützte Menüparameter ist 'menu'.": "Obsługiwany parametr menu to 'menu'.",
        'FEHLER: Startdatei fehlt: ': 'BŁĄD: Brak pliku startowego: ',
        'Repository-Ordner nicht erreichbar.': 'Katalog repozytorium jest niedostępny.',
        'FEHLER: util-linux script fehlt.': 'BŁĄD: Brak script z util-linux.',
        'Logdatei: ': 'Plik dziennika: ',
        'Bitte util-linux separat installieren.': 'Zainstaluj util-linux oddzielnie.',
        'Terminal-Sitzung beendet (Exit-Code: %s)': 'Sesja terminala zakończona (kod wyjścia: %s)',
        'Build-Log': 'Dziennik kompilacji',
        'Start: ': 'Start: ',
        'Quellpfad: ': 'Ścieżka źródłowa: ',
        'Befehl: ': 'Polecenie: ',
        'STARTFEHLER: ': 'BŁĄD URUCHOMIENIA: ',
        'Build-Log: ': 'Dziennik kompilacji: ',
        'Zielverzeichnis existiert nicht.': 'Katalog docelowy nie istnieje.',
        'Ziel ist kein Verzeichnis.': 'Cel nie jest katalogiem.',
        'Kein eindeutiges Startskript gefunden.': 'Nie znaleziono jednoznacznego skryptu startowego.',
        'Git wurde nicht gefunden.': 'Nie znaleziono Git.',
        'origin fehlt oder stimmt nicht mit der konfigurierten Repository-URL überein.': 'Brakuje origin lub nie odpowiada skonfigurowanemu adresowi URL repozytorium.',
        'Heuristische Suche; Treffer sind keine garantierte Root-Cause-Diagnose.': 'Wyszukiwanie heurystyczne; wyniki nie gwarantują ustalenia przyczyny źródłowej.',
        'Tool-Aliase': 'Aliasy narzędzi',
        'Getrennte S3-Ziele': 'Oddzielne cele S3',
        'Git-URL-Normalisierung': 'Normalizacja adresów URL Git',
        'Build-Statusmarker': 'Znaczniki stanu kompilacji',
        'Selbsttest erfolgreich.': 'Autotest zakończony pomyślnie.',
        'SELBSTTEST FEHLGESCHLAGEN: ': 'AUTOTEST NIE POWIÓDŁ SIĘ: ',
        'Simplebuild Launcher – Ausbaustufe 3': 'Simplebuild Launcher – etap rozwoju 3',
        'Der Selbsttest startet keine Builds und verändert keine Repositorys.': 'Autotest nie uruchamia kompilacji ani nie modyfikuje repozytoriów.',
        'Simplebuild Diagnosebericht': 'Raport diagnostyczny Simplebuild',
        'Erstellt: ': 'Utworzono: ',
    },
    'tr': {
        'WSL wird nur unter Windows benötigt.': 'WSL yalnızca Windows üzerinde gereklidir.',
        'wsl.exe wurde nicht gefunden.': 'wsl.exe bulunamadı.',
        'Soll die Installation von WSL2 und Ubuntu angefordert werden?': 'WSL2 ve Ubuntu kurulumu istensin mi?',
        'WSL2 und Ubuntu': 'WSL2 ve Ubuntu',
        'Installation abgebrochen. WSL/Ubuntu wurde nicht installiert.': 'Kurulum iptal edildi. WSL/Ubuntu kurulmadı.',
        'WSL/Ubuntu konnte nicht zur Installation angefordert werden.': 'WSL/Ubuntu kurulumu istenemedi.',
        'WSL ist nicht eingerichtet oder nicht verfügbar.': 'WSL yapılandırılmamış veya kullanılamıyor.',
        'WSL-Distributionen konnten nicht gelesen werden.': 'WSL dağıtımları okunamadı.',
        'Ubuntu wurde in WSL nicht gefunden.': 'WSL içinde Ubuntu bulunamadı.',
        'Der WSL-Status konnte nicht ermittelt werden.': 'WSL durumu belirlenemedi.',
        'Ubuntu konnte nicht eindeutig erkannt werden.': 'Ubuntu kesin olarak tanımlanamadı.',
        'Ubuntu wird auf WSL2 umgestellt.': "Ubuntu WSL2'ye dönüştürülüyor.",
        'WSL2 und Ubuntu sind verfügbar.': 'WSL2 ve Ubuntu kullanılabilir.',
        'Die Repository-URL ist leer oder ungültig.': "Depo URL'si boş veya geçersiz.",
        'Git wurde nicht gefunden. Keine Installation ausgeführt.': 'Git bulunamadı. Kurulum yapılmadı.',
        'WARNUNG: Repository-Identität kann nicht geprüft werden.': 'UYARI: Depo kimliği doğrulanamıyor.',
        'Gib destination oder base_dir an.': 'destination veya base_dir belirtin.',
        'GUI-Abfrage nicht verfügbar: {exc}': 'Onay penceresi kullanılamıyor: {exc}',
        'Jetzt installieren? [j/N]: ': 'Şimdi kurulsun mu? [e/H]: ',
        'WSL/Ubuntu wurde zur Installation angefordert. Schließe die Einrichtung ab und starte das Modul erneut.': 'WSL/Ubuntu kurulumu istendi. Kurulumu tamamlayıp modülü yeniden başlatın.',
        'Ubuntu ist noch nicht vollständig eingerichtet. Öffne Ubuntu und schließe die Ersteinrichtung ab.': "Ubuntu kurulumu tamamlanmadı. Ubuntu'yu açın ve ilk kurulumu tamamlayın.",
        'Unbekannte WSL-Version: {ubuntu_line!r}': 'Bilinmeyen WSL sürümü: {ubuntu_line!r}',
        'Keine lesbare origin-URL im Repository: {destination}': "Depoda okunabilir origin URL'si yok: {destination}",
        'Repository-Identität stimmt nicht überein.\nZiel: {destination}\nVorhanden: {current_url}\nErwartet: {expected_url}': 'Depo kimliği uyuşmuyor.\nHedef: {destination}\nMevcut: {current_url}\nBeklenen: {expected_url}',
        'WARNUNG: Lokale Änderungen oder unversionierte Dateien gefunden; sie werden nicht verändert.': 'UYARI: Yerel değişiklikler veya izlenmeyen dosyalar bulundu; bunlar değiştirilmeyecek.',
        'Das Ziel ist keine Verzeichnisstruktur: {dest}': 'Hedef bir dizin değil: {dest}',
        'Verwende Quellen ohne Git-Metadaten: {dest}': 'Git meta verileri olmayan kaynaklar kullanılıyor: {dest}',
        'Starte: ': 'Başlatılıyor: ',
        'Zeitlimit überschritten: ': 'Zaman sınırı aşıldı: ',
        'Befehl konnte nicht gestartet werden: ': 'Komut başlatılamadı: ',
        'Befehl fehlgeschlagen (Exit-Code ': 'Komut başarısız oldu (çıkış kodu ',
        '(keine Ausgabe)': '(çıktı yok)',
        'Mehrere mögliche Startskripte gefunden. Abbruch:\n': 'Birden fazla olası başlatma betiği bulundu. İptal ediliyor:\n',
        'Prüfe Repository: ': 'Depo denetleniyor: ',
        'WARNUNG: Fetch fehlgeschlagen: ': 'UYARI: Fetch başarısız oldu: ',
        'Nicht leeres, unbekanntes Zielverzeichnis: ': 'Boş olmayan, bilinmeyen hedef dizin: ',
        '. Es wurde nichts verändert.': '. Hiçbir şey değiştirilmedi.',
        'Ziel wurde während der Prüfung verändert: ': 'Hedef doğrulama sırasında değişti: ',
        ' ist bereit: ': ' hazır: ',
        'Logdatei nicht gefunden: ': 'Günlük dosyası bulunamadı: ',
        'Windows-Pfad konnte nicht konvertiert werden: ': 'Windows yolu dönüştürülemedi: ',
        '\nAusgabe: ': '\nÇıktı: ',
        'WSL konnte nicht gestartet werden: ': 'WSL başlatılamadı: ',
        'Unbekanntes Tool ': 'Bilinmeyen araç ',
        '. Erlaubt: ': '. İzin verilenler: ',
        'Plattform: ': 'Platform: ',
        'nicht gefunden': 'bulunamadı',
        'WSL verfügbar: ': 'WSL kullanılabilir: ',
        'Terminal-Emulatoren: ': 'Terminal emülatörleri: ',
        'Gib base_dir oder destination an.': 'base_dir veya destination belirtin.',
        'Diagnose: ': 'Tanılama: ',
        'Ziel: ': 'Hedef: ',
        'Zielverzeichnis fehlt; Diagnose beendet.': 'Hedef dizin eksik; tanılama tamamlandı.',
        'Startskript: ': 'Başlatma betiği: ',
        'Lokale Änderungen/unversionierte Dateien gefunden.': 'Yerel değişiklikler/izlenmeyen dosyalar bulundu.',
        'Git-Arbeitsverzeichnis ist sauber.': 'Git çalışma dizini temiz.',
        'Kein eindeutiges Startskript für ': 'Benzersiz başlatma betiği bulunamadı: ',
        ' gefunden.': ' — bulunamadı.',
        'Terminal gestartet: ': 'Terminal başlatıldı: ',
        'Kein Terminal konnte gestartet werden.\n': 'Hiçbir terminal başlatılamadı.\n',
        'Kein unterstützter Emulator gefunden.': 'Desteklenen emülatör bulunamadı.',
        'WSL-Quellpfad: ': 'WSL kaynak yolu: ',
        'Startbefehl: ': 'Başlatma komutu: ',
        'WSL-Startdatei: ': 'WSL başlatma dosyası: ',
        'Terminal: klassische Windows-Konsole (Fallback)': 'Terminal: klasik Windows konsolu (yedek)',
        'WSL-Prozess gestartet, PID=': 'WSL işlemi başlatıldı, PID=',
        "Der unterstützte Menüparameter ist 'menu'.": "Desteklenen menü parametresi 'menu' değeridir.",
        'FEHLER: Startdatei fehlt: ': 'HATA: Başlatma dosyası eksik: ',
        'Repository-Ordner nicht erreichbar.': 'Depo dizinine erişilemiyor.',
        'FEHLER: util-linux script fehlt.': 'HATA: util-linux script eksik.',
        'Logdatei: ': 'Günlük dosyası: ',
        'Bitte util-linux separat installieren.': 'Lütfen util-linux paketini ayrıca kurun.',
        'Terminal-Sitzung beendet (Exit-Code: %s)': 'Terminal oturumu sona erdi (çıkış kodu: %s)',
        'Build-Log': 'Derleme günlüğü',
        'Start: ': 'Başlangıç: ',
        'Quellpfad: ': 'Kaynak yolu: ',
        'Befehl: ': 'Komut: ',
        'STARTFEHLER: ': 'BAŞLATMA HATASI: ',
        'Build-Log: ': 'Derleme günlüğü: ',
        'Zielverzeichnis existiert nicht.': 'Hedef dizin mevcut değil.',
        'Ziel ist kein Verzeichnis.': 'Hedef bir dizin değil.',
        'Kein eindeutiges Startskript gefunden.': 'Benzersiz başlatma betiği bulunamadı.',
        'Git wurde nicht gefunden.': 'Git bulunamadı.',
        'origin fehlt oder stimmt nicht mit der konfigurierten Repository-URL überein.': "origin eksik veya yapılandırılmış depo URL'siyle eşleşmiyor.",
        'Heuristische Suche; Treffer sind keine garantierte Root-Cause-Diagnose.': 'Sezgisel arama; eşleşmeler temel nedenin kesin olarak belirlendiğini göstermez.',
        'Tool-Aliase': 'Araç takma adları',
        'Getrennte S3-Ziele': 'Ayrı S3 hedefleri',
        'Git-URL-Normalisierung': 'Git URL normalleştirme',
        'Build-Statusmarker': 'Derleme durum işaretçileri',
        'Selbsttest erfolgreich.': 'Öz sınama başarılı.',
        'SELBSTTEST FEHLGESCHLAGEN: ': 'ÖZ SINAMA BAŞARISIZ: ',
        'Simplebuild Launcher – Ausbaustufe 3': 'Simplebuild Launcher – geliştirme aşaması 3',
        'Der Selbsttest startet keine Builds und verändert keine Repositorys.': 'Öz sınama derleme başlatmaz veya depoları değiştirmez.',
        'Simplebuild Diagnosebericht': 'Simplebuild tanılama raporu',
        'Erstellt: ': 'Oluşturuldu: ',
    },
}


def normalize_launcher_language(language):
    value = str(language).strip().lower().replace("-", "_").split("_", 1)[0]
    if value == "el":
        value = "gr"
    return value if value in _LAUNCHER_TEXTS else "en"


def _launcher_text(message):
    return _LAUNCHER_TEXTS[_LAUNCHER_LANGUAGE.get()].get(message, message)



def _launcher_install_confirmed(answer):
    positive = {
        "de": {"j", "ja"},
        "en": {"y", "yes"},
        "it": {"s", "si", "sì"},
        "gr": {"ν", "ναι"},
        "pl": {"t", "tak"},
        "tr": {"e", "evet"},
    }
    value = str(answer).strip().lower()
    return value in (
        positive[_LAUNCHER_LANGUAGE.get()]
        | {"j", "ja", "y", "yes"}
    )


def _localized_launcher(function):
    @wraps(function)
    def wrapped(*args, language=None, **kwargs):
        if language is None:
            return function(*args, **kwargs)
        token = _LAUNCHER_LANGUAGE.set(normalize_launcher_language(language))
        try:
            return function(*args, **kwargs)
        finally:
            _LAUNCHER_LANGUAGE.reset(token)
    return wrapped




# ---------------------------------------------------------------------------
# Konfiguration
# ---------------------------------------------------------------------------

REPOSITORIES = {
    "s3": "https://github.com/gorgone/s3_releases.git",
    "s3_gorgone": "https://github.com/gorgone/s3_releases.git",
    "s3_simplebuild": (
        "https://github.com/speedy005/speedy005-S3-Simplebuild.git"
    ),
    "s3_speedy005": (
        "https://github.com/speedy005/speedy005-S3-Simplebuild.git"
    ),
    "s4": "https://git.streamboard.tv/common/simplebuild4.git",
    "ncam": "https://github.com/speedy005/s3_ncam_bonecrew_test.git",
}

TOOL_DIRECTORIES = {
    "s3": "s3",
    "s3_gorgone": "s3",
    "s3_simplebuild": "s3_speedy005",
    "s3_speedy005": "s3_speedy005",
    "s4": "s4",
    "ncam": "s3_ncam_bonecrew",
}

TOOL_ALIASES = {
    "s3": "s3_gorgone",
    "s3_gorgone": "s3_gorgone",
    "s3_simplebuild": "s3_speedy005",
    "s3_speedy005": "s3_speedy005",
    "s4": "s4",
    "ncam": "ncam",
}

WSL_DISTRO = "Ubuntu"
LOG_DIRECTORY_NAME = "build_logs"

# Bei False bleibt ein Repository auch dann verwendbar, wenn fetch scheitert.
# Bei True wird der Fehler weitergereicht; lokale Dateien werden nicht geändert.
FETCH_FAILURE_IS_FATAL = False

BUILD_LOG_PATTERN = re.compile(
    r"^(?P<tool>.+)_build_(?P<stamp>\d{8}_\d{6}_\d+)_"
    r"(?P<id>[a-f0-9]+)\.log$"
)


# ---------------------------------------------------------------------------
# Allgemeine Hilfsfunktionen
# ---------------------------------------------------------------------------

def _log_func(log=None):
    return log if callable(log) else print


def _log(log, message):
    try:
        log(str(message))
    except Exception:
        print(str(message))


def _normalise_tool(tool: str) -> str:
    name = str(tool).strip().lower()
    if name not in TOOL_ALIASES:
        raise ValueError(
            f"{_launcher_text('Unbekanntes Tool ')}{name!r}{_launcher_text('. Erlaubt: ')}{', '.join(sorted(TOOL_ALIASES))}"
        )
    return TOOL_ALIASES[name]


def bash_environment():
    """Return an independent environment for legacy MSYS2 UCRT64 launches."""
    env = os.environ.copy()
    env["MSYSTEM"] = "UCRT64"
    env["CHERE_INVOKING"] = "1"
    return env


def bash_quote(value) -> str:
    return shlex.quote(str(value))


def _is_windows() -> bool:
    return platform.system().lower() == "windows"


def _command_display(command) -> str:
    return subprocess.list2cmdline([str(x) for x in command])


def _run(
    command,
    *,
    log=None,
    check=True,
    cwd=None,
    capture=True,
    env=None,
    timeout=None,
):
    """Führt einen Prozess aus und protokolliert dessen Ausgabe."""
    log = _log_func(log)
    command = [str(x) for x in command]
    _log(log, _launcher_text('Starte: ') + _command_display(command))

    try:
        result = subprocess.run(
            command,
            cwd=str(cwd) if cwd else None,
            env=env,
            text=True,
            stdout=subprocess.PIPE if capture else None,
            stderr=subprocess.STDOUT if capture else None,
            errors="replace",
            check=False,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError(
            f"{_launcher_text('Zeitlimit überschritten: ')}{_command_display(command)}"
        ) from exc
    except OSError as exc:
        raise RuntimeError(
            f"{_launcher_text('Befehl konnte nicht gestartet werden: ')}{_command_display(command)}\n{exc}"
        ) from exc

    output = (result.stdout or "").strip() if capture else ""
    if output:
        _log(log, output)

    if check and result.returncode != 0:
        raise RuntimeError(
            f"{_launcher_text('Befehl fehlgeschlagen (Exit-Code ')}{result.returncode}):\n{_command_display(command)}\n{output or _launcher_text('(keine Ausgabe)')}"
        )
    return result


def _clean_wsl_output(value) -> str:
    return (
        (value or "")
        .replace("\x00", "")
        .replace("\ufeff", "")
        .replace("\r", "")
        .strip()
    )


def _normalise_repo_url(url: str) -> str:
    """Normalisiert gängige HTTPS-, SSH- und Git-Remote-URLs."""
    value = (url or "").strip()
    if not value:
        return ""

    if value.startswith("git@") and ":" in value:
        host_path = value.split("@", 1)[1]
        host, path = host_path.split(":", 1)
    else:
        parsed = urlparse(value)
        host = parsed.hostname or parsed.netloc
        path = parsed.path

    host = host.lower().rstrip(".")
    path = path.strip("/").removesuffix(".git").lower()
    if not host or not path:
        return ""
    return f"{host}/{path}"


# ---------------------------------------------------------------------------
# WSL2 und Ubuntu
# ---------------------------------------------------------------------------

def _find_wsl() -> str:
    if not _is_windows():
        raise RuntimeError(_launcher_text('WSL wird nur unter Windows benötigt.'))

    candidates = [
        shutil.which("wsl.exe"),
        str(
            Path(os.environ.get("WINDIR", r"C:\Windows"))
            / "System32" / "wsl.exe"
        ),
    ]
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            return candidate

    raise RuntimeError(_launcher_text('wsl.exe wurde nicht gefunden.'))


def _wsl(arguments, *, log=None, check=True, capture=True):
    return _run(
        [_find_wsl(), *arguments],
        log=log,
        check=check,
        capture=capture,
    )


def _ask_install_wsl(log, reason: str) -> bool:
    question = (
        f"{reason}\n\n"
        + _launcher_text("Soll die Installation von WSL2 und Ubuntu angefordert werden?")
    )
    try:
        import tkinter as tk
        from tkinter import messagebox

        root = tk.Tk()
        root.withdraw()
        try:
            root.attributes("-topmost", True)
        except Exception:
            pass
        try:
            return bool(messagebox.askyesno(
                _launcher_text('WSL2 und Ubuntu'),
                question,
                parent=root,
                icon="question",
            ))
        finally:
            root.destroy()
    except Exception as exc:
        _log(log, _launcher_text('GUI-Abfrage nicht verfügbar: {exc}').format(exc=exc))
        print(question)
        try:
            answer = input(_launcher_text('Jetzt installieren? [j/N]: ')).strip().lower()
        except (EOFError, KeyboardInterrupt):
            return False
        return _launcher_install_confirmed(answer)


def _request_wsl_install(log, reason: str) -> None:
    if not _ask_install_wsl(log, reason):
        raise RuntimeError(
            _launcher_text('Installation abgebrochen. WSL/Ubuntu wurde nicht installiert.')
        )

    result = _run(
        [_find_wsl(), "--install", "-d", WSL_DISTRO],
        log=log,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(
            _launcher_text('WSL/Ubuntu konnte nicht zur Installation angefordert werden.')
        )
    raise RuntimeError(
        _launcher_text('WSL/Ubuntu wurde zur Installation angefordert. Schließe die Einrichtung ab und starte das Modul erneut.')
    )


@_localized_launcher
def ensure_wsl(log=None) -> None:
    if not _is_windows():
        return

    log = _log_func(log)
    wsl_exe = _find_wsl()

    status = _run([wsl_exe, "--status"], log=log, check=False)
    if status.returncode != 0:
        _request_wsl_install(log, _launcher_text('WSL ist nicht eingerichtet oder nicht verfügbar.'))

    result = _wsl(["--list", "--quiet"], log=log, check=False)
    if result.returncode != 0:
        raise RuntimeError(_launcher_text('WSL-Distributionen konnten nicht gelesen werden.'))

    distros = [
        line.strip().lstrip("*").strip()
        for line in _clean_wsl_output(result.stdout).splitlines()
        if line.strip()
    ]
    if not any(x.lower() == WSL_DISTRO.lower() for x in distros):
        _request_wsl_install(log, _launcher_text('Ubuntu wurde in WSL nicht gefunden.'))

    result = _wsl(["--list", "--verbose"], log=log, check=False)
    if result.returncode != 0:
        raise RuntimeError(_launcher_text('Der WSL-Status konnte nicht ermittelt werden.'))

    ubuntu_line = next(
        (
            line.strip()
            for line in _clean_wsl_output(result.stdout).splitlines()
            if line.strip().lstrip("*").split()
            and line.strip().lstrip("*").split()[0].lower()
            == WSL_DISTRO.lower()
        ),
        "",
    )
    if not ubuntu_line:
        raise RuntimeError(_launcher_text('Ubuntu konnte nicht eindeutig erkannt werden.'))

    columns = ubuntu_line.lstrip("*").split()
    if not columns or columns[-1] not in {"1", "2"}:
        raise RuntimeError(_launcher_text('Unbekannte WSL-Version: {ubuntu_line!r}').format(ubuntu_line=ubuntu_line))

    if columns[-1] != "2":
        _log(log, _launcher_text('Ubuntu wird auf WSL2 umgestellt.'))
        _wsl(["--set-version", WSL_DISTRO, "2"], log=log)

    ready = _wsl(
        ["-d", WSL_DISTRO, "--exec", "bash", "-lc", "printf WSL_READY"],
        log=log,
        check=False,
    )
    if ready.returncode != 0 or "WSL_READY" not in _clean_wsl_output(ready.stdout):
        raise RuntimeError(
            _launcher_text('Ubuntu ist noch nicht vollständig eingerichtet. Öffne Ubuntu und schließe die Ersteinrichtung ab.')
        )

    _log(log, _launcher_text('WSL2 und Ubuntu sind verfügbar.'))


# ---------------------------------------------------------------------------
# Zielordner und Startskripte
# ---------------------------------------------------------------------------

def get_tool_destination(base_dir, tool: str) -> Path:
    return (
        Path(base_dir).expanduser().resolve()
        / TOOL_DIRECTORIES[_normalise_tool(tool)]
    )


def _script_candidates(tool: str):
    return ("s4",) if _normalise_tool(tool) == "s4" else ("s3",)


def _find_script(root: Path, tool: str):
    root = Path(root).expanduser().resolve()
    matches = [
        (root / name).resolve()
        for name in _script_candidates(tool)
        if (root / name).is_file()
    ]

    if any(not script.is_relative_to(root) for script in matches):
        return None  # Do not launch an identically named script from another checkout.
    if len(matches) > 1:
        raise RuntimeError(
            _launcher_text('Mehrere mögliche Startskripte gefunden. Abbruch:\n') + '\n'.join((str(x) for x in matches))
        )
    return matches[0] if matches else None


# ---------------------------------------------------------------------------
# Repository-Prüfung
# ---------------------------------------------------------------------------

def _git_command(git: str, destination: Path, *args):
    return [git, "-C", str(destination), *args]


def _git_status(git: str, destination: Path, log=None) -> str:
    result = _run(
        _git_command(
            git, destination, "status", "--porcelain=v1",
            "--untracked-files=normal",
        ),
        log=log,
    )
    return result.stdout or ""


def _inspect_repository(git, destination, expected_url, log=None):
    _run(
        _git_command(git, destination, "rev-parse", "--is-inside-work-tree"),
        log=log,
    )

    remote = _run(
        _git_command(git, destination, "remote", "get-url", "origin"),
        log=log,
        check=False,
    )
    current_url = (remote.stdout or "").strip() if remote.returncode == 0 else ""

    if not current_url:
        raise RuntimeError(
            _launcher_text('Keine lesbare origin-URL im Repository: {destination}').format(destination=destination)
        )

    current = _normalise_repo_url(current_url)
    expected = _normalise_repo_url(expected_url)
    if not current or not expected or current != expected:
        raise RuntimeError(
            _launcher_text('Repository-Identität stimmt nicht überein.\nZiel: {destination}\nVorhanden: {current_url}\nErwartet: {expected_url}').format(destination=destination, current_url=current_url, expected_url=expected_url)
        )

    status = _git_status(git, destination, log)
    if status:
        _log(
            log,
            _launcher_text('WARNUNG: Lokale Änderungen oder unversionierte Dateien gefunden; sie werden nicht verändert.'),
        )
        _log(log, status)

    branch = _run(
        _git_command(git, destination, "branch", "--show-current"),
        log=log,
    )
    commit = _run(
        _git_command(git, destination, "rev-parse", "--short", "HEAD"),
        log=log,
    )
    _log(log, f"Branch: {(branch.stdout or '').strip() or '(detached HEAD)'}")
    _log(log, f"Commit: {(commit.stdout or '').strip()}")
    return current_url


@_localized_launcher
def ensure_repository(tool, destination, log=None, repo_url=None) -> Path:
    log = _log_func(log)
    canonical = _normalise_tool(tool)
    selected_url = (repo_url or REPOSITORIES[canonical]).strip()

    if not selected_url or not _normalise_repo_url(selected_url):
        raise ValueError(_launcher_text('Die Repository-URL ist leer oder ungültig.'))

    dest = Path(destination).expanduser().resolve()
    git = shutil.which("git") or shutil.which("git.exe")
    if not git:
        raise RuntimeError(_launcher_text('Git wurde nicht gefunden. Keine Installation ausgeführt.'))

    if dest.exists() and not dest.is_dir():
        raise RuntimeError(_launcher_text('Das Ziel ist keine Verzeichnisstruktur: {dest}').format(dest=dest))

    if dest.exists() and (dest / ".git").exists():
        _log(log, f"{_launcher_text('Prüfe Repository: ')}{dest}")
        _inspect_repository(git, dest, selected_url, log)

        # Fetch aktualisiert Remote-Referenzen, nicht ausgecheckte Dateien.
        # --prune wird bewusst nicht verwendet.
        try:
            _run(
                _git_command(git, dest, "fetch", "origin"),
                log=log,
            )
        except RuntimeError as exc:
            _log(log, f"{_launcher_text('WARNUNG: Fetch fehlgeschlagen: ')}{exc}")
            if FETCH_FAILURE_IS_FATAL:
                raise
        return dest

    if dest.exists() and any(dest.iterdir()):
        script = _find_script(dest, canonical)
        if script is None:
            raise RuntimeError(
                f"{_launcher_text('Nicht leeres, unbekanntes Zielverzeichnis: ')}{dest}{_launcher_text('. Es wurde nichts verändert.')}"
            )
        _log(log, _launcher_text('Verwende Quellen ohne Git-Metadaten: {dest}').format(dest=dest))
        _log(log, _launcher_text('WARNUNG: Repository-Identität kann nicht geprüft werden.'))
        return dest

    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and any(dest.iterdir()):
        raise RuntimeError(f"{_launcher_text('Ziel wurde während der Prüfung verändert: ')}{dest}")

    _run(
        [git, "clone", "--depth", "1", selected_url, str(dest)],
        log=log,
    )
    _inspect_repository(git, dest, selected_url, log)
    return dest


@_localized_launcher
def prepare_tool(
    tool,
    destination=None,
    log=None,
    repo_url=None,
    *,
    base_dir=None,
) -> Path:
    log = _log_func(log)
    canonical = _normalise_tool(tool)

    if destination is None:
        if base_dir is None:
            raise ValueError(_launcher_text('Gib destination oder base_dir an.'))
        destination = get_tool_destination(base_dir, canonical)

    if _is_windows():
        ensure_wsl(log=log)

    result = ensure_repository(
        canonical, destination, log=log, repo_url=repo_url
    )
    _log(log, f"{canonical}{_launcher_text(' ist bereit: ')}{result}")
    return result


# ---------------------------------------------------------------------------
# Diagnose
# ---------------------------------------------------------------------------

@_localized_launcher
def diagnose_system(log=None) -> dict:
    """Diagnostiziert die lokale Umgebung ohne Builds oder Installationen."""
    log = _log_func(log)
    report = {
        "timestamp": datetime.now().astimezone().isoformat(),
        "platform": display_platform(),
        "python": platform.python_version(),
        "git": shutil.which("git") or shutil.which("git.exe"),
        "wsl": None,
        "native_terminals": {},
    }

    _log(log, f"{_launcher_text('Plattform: ')}{report['platform']}")
    _log(log, f"Python: {report['python']}")
    _log(log, f"Git: {report['git'] or _launcher_text('nicht gefunden')}")

    if _is_windows():
        try:
            result = _run(
                [_find_wsl(), "--list", "--verbose"],
                log=log,
                check=False,
            )
            report["wsl"] = {
                "available": result.returncode == 0,
                "output": _clean_wsl_output(result.stdout),
                "returncode": result.returncode,
            }
        except Exception as exc:
            report["wsl"] = {"available": False, "error": str(exc)}
        _log(log, f"{_launcher_text('WSL verfügbar: ')}{report['wsl']['available']}")
    else:
        for name in (
            "x-terminal-emulator",
            "gnome-terminal",
            "konsole",
            "xfce4-terminal",
        ):
            report["native_terminals"][name] = shutil.which(name)
        report["script"] = shutil.which("script")
        _log(log, f"{_launcher_text('Terminal-Emulatoren: ')}{report['native_terminals']}")
        _log(log, f"script: {report['script'] or _launcher_text('nicht gefunden')}")

    return report


@_localized_launcher
def diagnose_tool(tool, base_dir=None, destination=None, log=None) -> dict:
    """Prüft ein Tool, ohne es zu klonen, zu fetchen oder zu starten."""
    log = _log_func(log)
    canonical = _normalise_tool(tool)

    if destination is None:
        if base_dir is None:
            raise ValueError(_launcher_text('Gib base_dir oder destination an.'))
        destination = get_tool_destination(base_dir, canonical)

    dest = Path(destination).expanduser().resolve()
    result = {
        "tool": canonical,
        "destination": str(dest),
        "exists": dest.exists(),
        "repository": "nicht geprüft",
        "script": None,
        "git_status": None,
        "origin": None,
        "errors": [],
    }

    _log(log, f"{_launcher_text('Diagnose: ')}{canonical}")
    _log(log, f"{_launcher_text('Ziel: ')}{dest}")

    if not dest.exists():
        result["repository"] = "fehlt"
        result["errors"].append(_launcher_text('Zielverzeichnis existiert nicht.'))
        _log(log, _launcher_text('Zielverzeichnis fehlt; Diagnose beendet.'))
        return result

    if not dest.is_dir():
        result["repository"] = "kein Verzeichnis"
        result["errors"].append(_launcher_text('Ziel ist kein Verzeichnis.'))
        return result

    try:
        script = _find_script(dest, canonical)
        result["script"] = str(script) if script else None
        if script:
            _log(log, f"{_launcher_text('Startskript: ')}{script}")
        else:
            result["errors"].append(_launcher_text('Kein eindeutiges Startskript gefunden.'))
    except Exception as exc:
        result["errors"].append(str(exc))

    git = shutil.which("git") or shutil.which("git.exe")
    if (dest / ".git").exists():
        if not git:
            result["repository"] = "Git fehlt"
            result["errors"].append(_launcher_text('Git wurde nicht gefunden.'))
        else:
            try:
                remote = _run(
                    _git_command(git, dest, "remote", "get-url", "origin"),
                    log=log,
                    check=False,
                )
                result["origin"] = (
                    (remote.stdout or "").strip()
                    if remote.returncode == 0 else None
                )

                expected = REPOSITORIES[canonical]
                if (
                    not result["origin"]
                    or _normalise_repo_url(result["origin"])
                    != _normalise_repo_url(expected)
                ):
                    result["repository"] = "Identität nicht bestätigt"
                    result["errors"].append(
                        _launcher_text('origin fehlt oder stimmt nicht mit der konfigurierten Repository-URL überein.')
                    )
                else:
                    result["repository"] = "Git-Remote stimmt überein"

                status = _git_status(git, dest, log)
                result["git_status"] = status
                if status:
                    _log(log, _launcher_text('Lokale Änderungen/unversionierte Dateien gefunden.'))
                else:
                    _log(log, _launcher_text('Git-Arbeitsverzeichnis ist sauber.'))
            except Exception as exc:
                result["errors"].append(str(exc))
    else:
        result["repository"] = "ohne Git-Metadaten"
        _log(log, _launcher_text('WARNUNG: Repository-Identität kann nicht geprüft werden.'))

    return result


# ---------------------------------------------------------------------------
# Build-Logs und Statusübersicht
# ---------------------------------------------------------------------------

def _log_directory() -> Path:
    return Path(__file__).resolve().parent / LOG_DIRECTORY_NAME


def list_build_logs(tool=None) -> list[dict]:
    """Listet vorhandene Logs auf. Löscht oder verändert keine Dateien."""
    log_dir = _log_directory()
    if not log_dir.is_dir():
        return []

    canonical = _normalise_tool(tool) if tool is not None else None
    entries = []

    for path in log_dir.glob("*.log"):
        match = BUILD_LOG_PATTERN.match(path.name)
        if not match:
            # Fremde oder ältere Logformate bleiben sichtbar.
            if canonical is None or path.name.startswith(canonical + "_"):
                try:
                    entries.append({
                        "tool": canonical or "unbekannt",
                        "path": str(path),
                        "modified": path.stat().st_mtime,
                        "status": "Format nicht erkannt",
                        "exit_code": None,
                    })
                except OSError:
                    continue
            continue

        tool_name = match.group("tool")
        if canonical is not None and tool_name != canonical:
            continue

        try:
            content = path.read_text(encoding="utf-8", errors="replace")
            modified = path.stat().st_mtime
        except OSError:
            continue

        status, exit_code = _status_from_log(content)
        entries.append({
            "tool": tool_name,
            "path": str(path),
            "modified": modified,
            "status": status,
            "exit_code": exit_code,
        })

    return sorted(entries, key=lambda item: item["modified"], reverse=True)


def _status_from_log(content: str) -> tuple[str, int | None]:
    """Ermittelt Status nur anhand expliziter Logmarker."""
    matches = re.findall(
        r"SIMPLEBUILD_FINISHED:exit=(-?\d+)",
        content,
    )
    if matches:
        exit_code = int(matches[-1])
        return (
            ("erfolgreich beendet" if exit_code == 0 else "fehlgeschlagen"),
            exit_code,
        )

    if "SIMPLEBUILD_STARTED" in content:
        return "läuft oder unerwartet beendet – nicht eindeutig feststellbar", None

    return "Status nicht feststellbar", None


def get_build_status(tool=None) -> list[dict]:
    """Gibt den aus den Logs ermittelten Status zurück.

    Ein fehlender Endmarker wird nicht als Beweis für einen laufenden Build
    interpretiert.
    """
    return list_build_logs(tool)



def _normalize_build_error_text(text):
    import unicodedata

    value = str(text).casefold().replace("ı", "i")

    return "".join(
        character
        for character in unicodedata.normalize("NFD", value)
        if not unicodedata.combining(character)
    )


def _localized_build_error_patterns():
    keys = (
        "FEHLER: Startdatei fehlt: ",
        "FEHLER: util-linux script fehlt.",
        "STARTFEHLER: ",
    )

    return tuple(sorted({
        _normalize_build_error_text(
            translations[key].split(":", 1)[0] + ":"
        )
        for translations in _LAUNCHER_TEXTS.values()
        for key in keys
    }))


@_localized_launcher
def analyse_build_log(log_path) -> dict:
    """Liefert eine einfache, heuristische Fehleranalyse eines Logs."""
    path = Path(log_path).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(f"{_launcher_text('Logdatei nicht gefunden: ')}{path}")

    content = path.read_text(encoding="utf-8", errors="replace")
    lines = content.splitlines()
    patterns = (
        "error:",
        "fatal:",
        "failed",
        "failure",
        "no such file",
        "permission denied",
        "command not found",
        "not found",
        "undefined reference",
        "cannot",
        "fehler",
        "fehlgeschlagen",
    )

    hits = []
    for index, line in enumerate(lines, start=1):
        lower = line.lower()
        if (any((pattern in lower for pattern in patterns)) or any(pattern in _normalize_build_error_text(lower) for pattern in _localized_build_error_patterns())):
            hits.append({"line": index, "text": line[:1000]})

    status, exit_code = _status_from_log(content)
    return {
        "path": str(path),
        "status": status,
        "exit_code": exit_code,
        "line_count": len(lines),
        "matches": hits,
        "note": (
            _launcher_text('Heuristische Suche; Treffer sind keine garantierte Root-Cause-Diagnose.')
        ),
    }


@_localized_launcher
def write_diagnostic_report(report, destination=None) -> Path:
    """Schreibt einen einfachen Diagnosebericht als Textdatei."""
    target = (
        Path(destination).expanduser().resolve()
        if destination is not None
        else _log_directory() / (
            "diagnose_" + datetime.now().strftime("%Y%m%d_%H%M%S_%f") + ".txt"
        )
    )
    target.parent.mkdir(parents=True, exist_ok=True)

    lines = [
        _launcher_text('Simplebuild Diagnosebericht'),
        f"{_launcher_text('Erstellt: ')}{datetime.now().astimezone().isoformat()}",
        "=" * 70,
    ]
    for key, value in report.items():
        lines.append(f"{key}: {value}")

    with target.open("x", encoding="utf-8", errors="replace") as file:
        file.write("\n".join(lines) + "\n")
    return target


# ---------------------------------------------------------------------------
# Pfadkonvertierung
# ---------------------------------------------------------------------------

def _wsl_path(path: Path, log=None) -> str:
    if not _is_windows():
        return str(Path(path).expanduser().resolve())

    log = _log_func(log)
    windows_path = str(Path(path).expanduser().resolve())
    encoded = base64.b64encode(windows_path.encode("utf-8")).decode("ascii")

    result = _run(
        [
            _find_wsl(), "-d", WSL_DISTRO, "--exec", "bash", "-lc",
            'decoded=$(printf "%s" "$1" | base64 -d) && wslpath -a "$decoded"',
            "wslpath", encoded,
        ],
        log=log,
        check=False,
    )
    converted = _clean_wsl_output(result.stdout)

    if result.returncode != 0 or not converted.startswith("/"):
        raise RuntimeError(
            ('{0}'.format((_launcher_text('Windows-Pfad konnte nicht konvertiert werden: '))) + '{0}'.format((windows_path)) + '{0}'.format((_launcher_text('\nAusgabe: '))) + '{0!r}'.format((converted)))
        )
    return converted


# ---------------------------------------------------------------------------
# Build-Start und interaktives Logging
# ---------------------------------------------------------------------------

def _start_command(tool: str) -> str:
    return "./s4" if _normalise_tool(tool) == "s4" else "./s3 menu"


def _create_build_log(tool: str, source: Path, log) -> Path:
    canonical = _normalise_tool(tool)
    directory = _log_directory()
    directory.mkdir(parents=True, exist_ok=True)

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    unique = uuid.uuid4().hex[:8]
    path = directory / f"{canonical}_build_{stamp}_{unique}.log"

    with path.open("x", encoding="utf-8", errors="replace") as file:
        file.write(f"{canonical} {_launcher_text('Build-Log')}\n")
        file.write(f"{_launcher_text('Start: ')}{datetime.now().astimezone().isoformat()}\n")
        file.write(f"{_launcher_text('Quellpfad: ')}{source}\n")
        file.write(f"{_launcher_text('Befehl: ')}{_start_command(canonical)}\n")
        file.write("=" * 78 + "\n")

    _log(log, f"{_launcher_text('Build-Log: ')}{path}")
    return path


def _build_shell_command(tool, script_dir, script_name, log_path) -> str:
    canonical = _normalise_tool(tool)
    start = _start_command(canonical)

    inner = (
        f"cd {bash_quote(script_dir)} || exit 90; "
        f"if [ ! -f {bash_quote('./' + script_name)} ]; then "
        f"echo {bash_quote(_launcher_text('FEHLER: Startdatei fehlt: ') + script_name)}; "
        "exit 91; fi; "
        f"chmod +x {bash_quote(script_name)} || exit 92; "
        "printf '\\nSIMPLEBUILD_STARTED\\n'; "
        f"{start}; result=$?; "
        "printf '\\nSIMPLEBUILD_FINISHED:exit=%s\\n' \"$result\"; "
        "exit \"$result\""
    )

    # -a erhält den vorhandenen Logkopf. -e liefert den Exit-Code weiter.
    # Die abschließende Shell bleibt offen, ohne den Build-Status zu fälschen.
    return (
        f"cd {bash_quote(script_dir)} || {{ echo {bash_quote(_launcher_text('Repository-Ordner nicht erreichbar.'))}; exec bash; }}; "
        "if ! command -v script >/dev/null 2>&1; then "
        f"echo {bash_quote(_launcher_text('FEHLER: util-linux script fehlt.'))}; "
        f"echo {bash_quote(_launcher_text('Logdatei: ') + log_path)}; "
        f"echo {bash_quote(_launcher_text('Bitte util-linux separat installieren.'))}; exec bash; fi; "
        f"script -q -e -a -c {bash_quote(inner)} {bash_quote(log_path)}; "
        "script_result=$?; "
        f"printf {bash_quote(chr(10) + _launcher_text('Terminal-Sitzung beendet (Exit-Code: %s)') + chr(10))} "
        "\"$script_result\"; exec bash"
    )


def _launch_native_linux(tool, source, log):
    canonical = _normalise_tool(tool)
    script = _find_script(source, canonical)
    if script is None:
        raise FileNotFoundError(
            f"{_launcher_text('Kein eindeutiges Startskript für ')}{canonical}{_launcher_text(' gefunden.')}"
        )

    log_path = _create_build_log(canonical, source, log)
    shell = _build_shell_command(
        canonical, str(script.parent), script.name, str(log_path)
    )

    terminals = [
        ("x-terminal-emulator", ["-e", "bash", "-lc", shell]),
        ("gnome-terminal", ["--", "bash", "-lc", shell]),
        ("konsole", ["-e", "bash", "-lc", shell]),
        (
            "xfce4-terminal",
            ["--command", f"bash -lc {shlex.quote(shell)}"],
        ),
    ]

    errors = []
    for executable, args in terminals:
        path = shutil.which(executable)
        if not path:
            continue
        try:
            process = subprocess.Popen(
                [path, *args],
                start_new_session=True,
                close_fds=True,
            )
            _log(log, f"{_launcher_text('Terminal gestartet: ')}{path}, PID={process.pid}")
            _log(log, f"{_launcher_text('Build-Log: ')}{log_path}")
            return
        except OSError as exc:
            errors.append(f"{executable}: {exc}")

    raise RuntimeError(
        _launcher_text('Kein Terminal konnte gestartet werden.\n') + ('\n'.join(errors) if errors else _launcher_text('Kein unterstützter Emulator gefunden.'))
    )


@_localized_launcher
def launch_tool_menu(tool: str, source: Path, log=None) -> None:
    """Startet ein interaktives Menü in einem neuen Terminal."""
    log = _log_func(log)
    canonical = _normalise_tool(tool)
    source = Path(source).expanduser().resolve()

    script = _find_script(source, canonical)
    if script is None:
        raise FileNotFoundError(
            f"{_launcher_text('Kein eindeutiges Startskript für ')}{canonical} in {source}{_launcher_text(' gefunden.')}"
        )

    if not _is_windows():
        _launch_native_linux(canonical, source, log)
        return

    ensure_wsl(log=log)
    wsl_dir = _wsl_path(script.parent, log)
    log_path = _create_build_log(canonical, source, log)
    wsl_log = _wsl_path(log_path, log)

    shell = _build_shell_command(
        canonical, wsl_dir, script.name, wsl_log
    )
    command = [
        _find_wsl(), "-d", WSL_DISTRO, "--", "bash", "-lc", shell
    ]

    _log(log, f"Tool: {canonical}")
    _log(log, f"{_launcher_text('WSL-Quellpfad: ')}{wsl_dir}")
    _log(log, f"{_launcher_text('Startbefehl: ')}{_start_command(canonical)}")
    _log(log, f"{_launcher_text('Build-Log: ')}{log_path}")

    wt_exe = shutil.which("wt.exe")
    if not wt_exe:
        wt_candidate = (
            Path(os.environ.get("LOCALAPPDATA", ""))
            / "Microsoft" / "WindowsApps" / "wt.exe"
        )
        if wt_candidate.is_file():
            wt_exe = str(wt_candidate)

    launcher_path = None

    try:
        if wt_exe:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                newline="\n",
                suffix=".sh",
                prefix="oscam_launcher_",
                delete=False,
            ) as launcher:
                launcher.write("#!/usr/bin/env bash\n")
                launcher.write(shell)
                launcher_path = Path(launcher.name)

            wsl_launcher = _wsl_path(launcher_path, log)

            launch_command = [
                wt_exe, "-w", "new",
                _find_wsl(), "-d", WSL_DISTRO,
                "--exec", "bash", wsl_launcher,
            ]
            _log(log, f"Terminal: Windows Terminal ({wt_exe})")
            _log(log, f"{_launcher_text('WSL-Startdatei: ')}{wsl_launcher}")
            process = subprocess.Popen(launch_command)
        else:
            _log(log, _launcher_text('Terminal: klassische Windows-Konsole (Fallback)'))
            process = subprocess.Popen(
                command,
                creationflags=getattr(subprocess, "CREATE_NEW_CONSOLE", 0),
            )
    except OSError as exc:
        if launcher_path is not None:
            launcher_path.unlink(missing_ok=True)
        try:
            with log_path.open("a", encoding="utf-8") as file:
                file.write(f"\n{_launcher_text('STARTFEHLER: ')}{exc}\n")
        except OSError:
            pass
        raise RuntimeError(f"{_launcher_text('WSL konnte nicht gestartet werden: ')}{exc}") from exc

    _log(log, f"{_launcher_text('WSL-Prozess gestartet, PID=')}{process.pid}")


# ---------------------------------------------------------------------------
# Gemeinsamer Einstiegspunkt und Rückwärtskompatibilität
# ---------------------------------------------------------------------------

@_localized_launcher
def run_tool(
    tool,
    base_dir,
    *,
    destination=None,
    repo_url=None,
    log=None,
) -> Path:
    log = _log_func(log)
    canonical = _normalise_tool(tool)
    target = (
        Path(destination).expanduser().resolve()
        if destination is not None
        else get_tool_destination(base_dir, canonical)
    )
    source = prepare_tool(
        canonical, target, log=log, repo_url=repo_url
    )
    launch_tool_menu(canonical, source, log=log)
    return source


@_localized_launcher
def launch_simplebuild(tool_path, menu_arg="menu", log=None) -> None:
    path = Path(tool_path).expanduser().resolve()
    if menu_arg != "menu":
        raise ValueError(_launcher_text("Der unterstützte Menüparameter ist 'menu'."))

    source = path if path.is_dir() else path.parent
    lower = str(source).lower()

    if "simplebuild4" in lower or "s4" in lower:
        tool = "s4"
    elif "ncam" in lower or "bonecrew" in lower:
        tool = "ncam"
    elif "speedy005" in lower or "s3_simplebuild" in lower:
        tool = "s3_speedy005"
    else:
        tool = "s3_gorgone"

    launch_tool_menu(tool, source, log=log)


@_localized_launcher
def run_simplebuild(tool: str, base_dir, log=None) -> Path:
    return run_tool(tool, base_dir, log=log)


# ---------------------------------------------------------------------------
# Selbsttest
# ---------------------------------------------------------------------------

@_localized_launcher
def self_test(log=None) -> bool:
    """Prüft Konfiguration und Hilfsfunktionen, startet aber keine Builds."""
    log = _log_func(log)
    checks = []

    try:
        aliases = {
            "s3": "s3_gorgone",
            "s3_gorgone": "s3_gorgone",
            "s3_simplebuild": "s3_speedy005",
            "s3_speedy005": "s3_speedy005",
            "s4": "s4",
            "ncam": "ncam",
        }
        for alias, expected in aliases.items():
            assert _normalise_tool(alias) == expected
        checks.append(_launcher_text('Tool-Aliase'))

        assert TOOL_DIRECTORIES["s3_gorgone"] != TOOL_DIRECTORIES["s3_speedy005"]
        checks.append(_launcher_text('Getrennte S3-Ziele'))

        assert _normalise_repo_url(
            "https://github.com/example/repo.git"
        ) == _normalise_repo_url(
            "git@github.com:example/repo.git"
        )
        checks.append(_launcher_text('Git-URL-Normalisierung'))

        assert _status_from_log(
            "SIMPLEBUILD_STARTED\nSIMPLEBUILD_FINISHED:exit=0"
        ) == ("erfolgreich beendet", 0)
        assert _status_from_log(
            "SIMPLEBUILD_STARTED\nSIMPLEBUILD_FINISHED:exit=2"
        ) == ("fehlgeschlagen", 2)
        checks.append(_launcher_text('Build-Statusmarker'))

        for item in checks:
            _log(log, f"OK: {item}")
        _log(log, _launcher_text('Selbsttest erfolgreich.'))
        return True

    except Exception as exc:
        _log(log, f"{_launcher_text('SELBSTTEST FEHLGESCHLAGEN: ')}{exc}")
        return False


if __name__ == "__main__":
    print(_launcher_text('Simplebuild Launcher – Ausbaustufe 3'))
    print("=" * 50)
    print(_launcher_text('Der Selbsttest startet keine Builds und verändert keine Repositorys.'))
    raise SystemExit(0 if self_test() else 1)
