# OSCam Patch Manager — 2.7.2

## AutoFix für OSCam r12081

Für r12081 die automatische OSCam-Basiswahl verwenden. Der geprüfte Commit auf Streamboard `master` ist `b1a9fb7cc9f2c8e0e567f1d8bce0469846550328`. Die manuelle Auswahl prüft auch gespeicherte Commits vor dem Checkout auf Zugehörigkeit zur master-Historie.

Mit AutoFix unterstützen die geprüften master-Stände von Speedy und oscam-mirror EMU 802 und 803. Die aktualisierten Speedy-Branches `emu-802` und `emu-803` erfordern jeweils die passende EMU-Version. Die [englische README](README.md) nennt alle geprüften Commits. Der separate, bestätigungspflichtige Upload aktualisiert beide Versionsbranches gemeinsam und lässt `master` unverändert.

Das WebIF behält die geschützte Textausgabe und die EMU-Einstellungen. Erst wenn die bisherigen Reader erfolgreich beendet sind, tauscht OSCam die Liste aus und lädt ECMBIN neu. Weitere Änderungen stehen im [Changelog](CHANGELOG.de.md).

Unter Windows Python 3.10–3.15 x64 verwenden und die BAT-Dateien mit CRLF speichern. Der Aufruf `"D:\oscam2\start_windows.bat" --check-only` funktioniert auch aus einem anderen Verzeichnis. Python liest requirements.txt neben first_start.py. Der Installer akzeptiert Zielpfade in Anführungszeichen.

Der OSCam Patch Manager unterstützt Patch-Erstellung und -Prüfung, lokale Anwendung, Backups, Build-Aktionen sowie signierte Updates. Die GUI enthält sechs Oberflächensprachen und 80 Farbschemata. Schreibende Operationen verwenden Vorschau, Freigabe und die jeweils vorhandenen Integritäts- und Rollbackprüfungen.

## Plattform- und Python-Status

Für CPython 3.10 bis 3.15 gibt es Hash-Locks für Windows x64, Linux x64 und die Qt-freie CLI auf Linux ARM64. Die tatsächliche Laufzeitprüfung ist je Plattform getrennt zu betrachten. ARM32 bleibt gesperrt.

### Ubuntu 22.04 und WSL

Für die Patch-Erstellung ist natives Git ab 2.40 erforderlich. Der Startcheck prüft beide Merge-Verfahren mit echten Git-Objekten. Prüfe mit `git --version` und `apt-cache policy git` die aktive Version und den verfügbaren Paketstand. Git 2.34.1 genügt nicht. Bei zu altem APT-Angebot ein geprüftes neueres Git über PATH bereitstellen. Die Anwendung fügt keine Paketquellen hinzu.

Mit `python3 main.py --cli --json doctor --strict` prüfst du die Git-Auswahl in einem temporären Repository. Bei fehlendem oder inkompatiblem Git meldet die CLI Exitcode 3. Ohne `--strict` zeigt sie nur die gefundenen Programme an. Die Kennung armv8l ist keine Freigabe für ARM64.

Für eine GUI-Installation zusätzlich `python3 main.py --cli --json doctor --strict --gui` mit dem vorgesehenen Python ausführen. Das prüft GUI-Importe und native Bibliotheken ohne Fenster. QtMultimedia benötigt unter Ubuntu 22.04 libpulse0 (libpulse.so.0). Bei fehlenden Voraussetzungen meldet die Prüfung Exitcode 3. Die hörbare Ausgabe ist separat zu prüfen. Der Installer kontrolliert die SHA256 der vollständigen Paketliste, prüft die Wheels mit pip und testet die Laufzeit vor dem Austausch der Programmdateien. Paketlisten unverändert belassen.

Für den Windows-Installer einen kurzen Zielordner wie `C:\OPM272` wählen. Der aufgelöste Pfad darf mit Laufwerk und Trennzeichen höchstens 76 UTF-16-Einheiten lang sein. So bleiben auch die längsten Qt-Dateien bei der Installation und Rücknahme erreichbar. Windows-Einstellungen müssen dafür nicht geändert werden.

Für die GUI müssen neben den Python-Paketen auch die Systembibliotheken für Qt und WebEngine verfügbar sein. Fehlende Bibliotheken ermittelt der Erststarter für das aktive Anzeigesystem. Zu den benötigten Paketen gehören libnspr4, libnss3, libasound2 und libxkbfile1. X11 benötigt je nach Installation weitere XCB-Bibliotheken. Eine Installation erfordert deine Zustimmung.

## Frische Linux-x64-Entwicklungsumgebung

Im separaten Entwicklungsverzeichnis und mit der tatsächlich verwendeten CPython-Version:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --require-hashes --only-binary=:all: -r requirements-lock-py314-linux-x64.txt
python -m pip check
```

Den Lock-Dateinamen an die aktive Python-Version und Plattform anpassen. `requirements.txt` ist kein freigegebener Installationspfad für 2.7.2. Keine Abhängigkeit außerhalb des Locks manuell nachinstallieren.

## Sichere Installer-Migration

Der 2.7.2-Installer erstellt eine separate `.venv`, prüft sie vor dem Austausch und installiert ausschließlich mit `--require-hashes --only-binary=:all:`. Die bisherige Runtime wird unter `.installer-backups/` behalten. Ein privates Journal erlaubt reguläre Wiederherstellung nach Abbruch; Platzmangel, manipulierte Locks oder unsichere Symlinks/Rechte brechen fail-closed ab. Benutzerkonfiguration, Backups und vorhandene Startdateien werden nicht als Teil der venv ersetzt.

Der Installer prüft den festgelegten Quellcommit und den zugehörigen Git-Baum. Verwende ausschließlich das veröffentlichte, signierte und per SHA256 geprüfte Vollpaket. Für die Aktualisierung von 2.7.1 auf 2.7.2 prüft der Updater das passende Delta. Lokale Testarchive bleiben von der Installation ausgeschlossen.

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
