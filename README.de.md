# OSCam Patch Manager — Entwicklung 2.7.0

> **Entwicklungsversion, nicht veröffentlicht.** Nicht über eine stabile Installation kopieren. Die Produktivversion 2.6.1 und ihre Benutzerdaten bleiben getrennt.

Der OSCam Patch Manager unterstützt Patch-Erstellung und -Prüfung, lokale Anwendung, Backups, Build-Aktionen sowie signierte Updates. Die GUI enthält sechs Oberflächensprachen und 80 Farbschemata. Schreibende Operationen verwenden Vorschau, Freigabe und die jeweils vorhandenen Integritäts- und Rollbackprüfungen.

## Plattform- und Python-Status

Für CPython 3.10 bis 3.15 gibt es Hash-Locks für Windows x64, Linux x64 und die Qt-freie CLI auf Linux ARM64. Die tatsächliche Laufzeitprüfung ist je Plattform getrennt zu betrachten. ARM32 bleibt gesperrt.

### Ubuntu 22.04 und WSL

Für die Patch-Erstellung ist natives Git ab 2.40 erforderlich. Der Startcheck prüft beide Merge-Verfahren mit echten Git-Objekten. Prüfe mit `git --version` und `apt-cache policy git` die aktive Version und den verfügbaren Paketstand. Git 2.34.1 genügt nicht. Bei zu altem APT-Angebot ein geprüftes neueres Git über PATH bereitstellen. Die Anwendung fügt keine Paketquellen hinzu.

Mit `python3 main.py --cli --json doctor --strict` prüfst du die Git-Auswahl in einem temporären Repository. Bei fehlendem oder inkompatiblem Git meldet die CLI Exitcode 3. Ohne `--strict` zeigt sie nur die gefundenen Programme an. Die Kennung armv8l ist keine Freigabe für ARM64.

Für eine GUI-Installation zusätzlich `python3 main.py --cli --json doctor --strict --gui` mit dem vorgesehenen Python ausführen. Das prüft GUI-Importe und native Bibliotheken ohne Fenster. QtMultimedia benötigt unter Ubuntu 22.04 libpulse0 (libpulse.so.0). Bei fehlenden Voraussetzungen meldet die Prüfung Exitcode 3. Die hörbare Ausgabe ist separat zu prüfen. Der Installer kontrolliert die SHA256 der vollständigen Paketliste, prüft die Wheels mit pip und testet die Laufzeit vor dem Austausch der Programmdateien. Paketlisten unverändert belassen.

Für den Windows-Installer einen kurzen Zielordner wie `C:\OPM270` wählen. Der aufgelöste Pfad darf mit Laufwerk und Trennzeichen höchstens 76 UTF-16-Einheiten lang sein. So bleiben auch die längsten Qt-Dateien bei der Installation und Rücknahme erreichbar. Windows-Einstellungen müssen dafür nicht geändert werden.

Für die GUI müssen neben den Python-Paketen auch die Systembibliotheken für Qt und WebEngine verfügbar sein. Fehlende Bibliotheken ermittelt der Erststarter für das aktive Anzeigesystem. Zu den benötigten Paketen gehören libnspr4, libnss3, libasound2 und libxkbfile1. X11 benötigt je nach Installation weitere XCB-Bibliotheken. Eine Installation erfordert deine Zustimmung.

## Frische Linux-x64-Entwicklungsumgebung

Im separaten Entwicklungsverzeichnis und mit der tatsächlich verwendeten CPython-Version:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --require-hashes --only-binary=:all: -r requirements-lock-py314-linux-x64.txt
python -m pip check
```

Den Lock-Dateinamen an die aktive Python-Version und Plattform anpassen. `requirements.txt` ist kein freigegebener Installationspfad für 2.7.0. Keine Abhängigkeit außerhalb des Locks manuell nachinstallieren.

## Sichere Installer-Migration

Der 2.7.0-Installer erstellt eine separate `.venv`, prüft sie vor dem Austausch und installiert ausschließlich mit `--require-hashes --only-binary=:all:`. Die bisherige Runtime wird unter `.installer-backups/` behalten. Ein privates Journal erlaubt reguläre Wiederherstellung nach Abbruch; Platzmangel, manipulierte Locks oder unsichere Symlinks/Rechte brechen fail-closed ab. Benutzerkonfiguration, Backups und vorhandene Startdateien werden nicht als Teil der venv ersetzt.

Die Quellcommit-Bindung und das Installationspaket müssen vor einer künftigen Freigabe gemeinsam auf denselben final geprüften Commit zeigen. Bis dahin den Installer nur in einer separaten Testkopie verwenden; kein Upgrade der stabilen 2.6.1 durchführen. `installer.py` nicht direkt von einem veränderlichen GitHub-Branch laden; für 2.6.1 ausschließlich das signierte und SHA256-geprüfte Release-ZIP verwenden.

## Start

```bash
python main.py
```

Für CLI-/Headless-Befehle:

```bash
python cli.py --help
```

## Daten und Einstellungen

Benutzereinstellungen liegen getrennt vom Programmcode in den plattformspezifischen Benutzerordnern. Die Legacy-Migration kopiert nur anerkannte reguläre Dateien, überschreibt kein Ziel und löscht keine Quelle. Vor einem Update persönliche Backups behalten.

## Abnahme

Die Vollregression vom 17.12.2026 bestand mit 465 Tests und 42 Unterfällen, 507 JUnit-Fällen und Exitcode 0. Die Sprachprüfung umfasst sechs GUI-/CLI-Sprachen, 80 Designs und sechs unveröffentlichte Changelogs. Das ist keine native Windows-/ARM-Abnahme und keine Veröffentlichungsfreigabe. Details: `reports/phase6/localization_docs_20261217/PHASE6_LANGUAGE_DOCS_REPORT.md`.
