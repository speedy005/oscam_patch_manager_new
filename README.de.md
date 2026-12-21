# OSCam Patch Manager — 2.7.4

## Änderungen in 2.7.4

- Unter Windows und Linux prüft der GitHub-Upload den fertigen r12082-Patch, ohne Erweiterungen wie oscam-cccam-emu.patch erneut anzuwenden.
- Vor dem gemeinsamen Upload werden beide Branches einzeln geprüft. Standard bleibt frei von Speedy-Erweiterungen. Speedy 802 enthält keine zusätzlichen TVCAS/Conax-Änderungen, Speedy 803 behält sie. Das gewählte WebIF-Design bleibt erhalten.

## Änderungen in 2.7.3

- Unter Windows können die Anwendung und der Git-Arbeitsordner oder temporäre Klone auf verschiedenen Laufwerken liegen. Git muss weiterhin den genauen Repository-Stamm bestätigen.
- Nach Synchronisierung, Checkout, Pull oder erfolgreicher Patch-Erstellung vergleicht die Anzeige den lokalen Commit erneut mit der geprüften Quelle. Bei abweichender Historie bleibt die Warnung sichtbar.
- Die Systemüberwachung blendet Linux-Loop-Geräte und deren Partitionen aus.
- Läuft die Wartezeit für eine Dateisperre unter Windows ab, schließt das Programm den wartenden Dateideskriptor und meldet die Zeitüberschreitung. Die bestehende Sperre bleibt erhalten.
- Projektsicherungen unter Windows prüfen die ursprünglichen Dateibytes. CRLF-Zeilenenden und Binärdaten bleiben beim Abgleich von Vorschau und Archiv erhalten. Auch die Übernahme vorhandener ZIP-Dateien, Patches und Einstellungen erfolgt bytegenau.
- Editor, Patch-Prüfung, lokale Kopien und ZIP-Export verwenden auch nach einem Wechsel der EMU-Version oder des WebIF-Designs den zuletzt erzeugten Patch im Benutzerdatenordner. Der Editor schützt zwischenzeitlich ersetzte Patches vor dem Überschreiben.

## Patch-Auswahl für r12081 und r12082

Die gespeicherte Auswahl gilt für Erstellen und Erneuern. Beim ersten Start einer Erstellung wird die Auswahl abgefragt. Im Header stehen Variante, tatsächliche Quelle, geprüfter Baum und Design. Nach einem Wechsel verwenden Editor, Kopierfunktionen und ZIP bis zur nächsten erfolgreichen Erstellung die zuletzt veröffentlichte Patchdatei.

| Variante | Quelle und Umfang | WebIF-CSS |
| --- | --- | --- |
| Standard | Geprüfter Mirror 802. Nach dem signiert geprüften Merge nur die erforderliche Formularkorrektur im WebIF. Keine Speedy-Extras. | Nur Original |
| Speedy EMU 802 | Gemeinsame Erweiterungen ohne zusätzlichen TVCAS/Conax-Emulator. Der ursprüngliche Conax-Smartcard-Reader bleibt erhalten. | Original oder eigenes CSS |
| Speedy EMU 803 | Gemeinsame Erweiterungen einschließlich zusätzlichem TVCAS/Conax-Emulator. | Original oder eigenes CSS |

Standard verwendet den geprüften Mirror im temporären Arbeitsordner. Speedy verwendet die konfigurierte Quelle. Bei Versionszweigen muss die Kennung passen. Standard und Speedy 802 benötigen die geprüften Quellen und AutoFix. Ein fehlendes oder ungültiges ausgewähltes CSS stoppt die Erstellung. Die signierten Konfliktregeln bleiben verbindlich.

Beide Speedy-Varianten enthalten CCcam.cfg-Import und WebIF-Editor, ECM/CW-Protokollierung, ECMBIN mit Symbol, geänderte Dateidiagnose und Mutex-Initialisierung auch ohne Stream Relay.

Bei den geprüften Speedy-Zweigen für r12081 unterscheidet sich nur EMU_VERSION. Die Kennung beeinflusst Versionsanzeige, Protokoll und Reader-Seriennummer. Zusätzliche Fehlerkorrekturen oder Kompatibilitätsvorteile sind nicht belegt.

Nagra-Tiger-Code ist bereits im OSCam-Reader von r12081 enthalten. Die Einbindung hängt vom Build ab. Karten und Geräte wurden nicht getestet.

## Geprüfter Übergang zu r12082

Bei r12082 müssen beide Git-Quellen übereinstimmen. Der Patch Manager prüft die geänderten Reader- und Testdateien, die Versionszeile und den Vorgänger, bevor er den geprüften Patch übernimmt. Die Versionsnummer im Header wird aus dem gewählten Quellbaum gelesen. Die signierten Regeln werden weiterhin ausschließlich auf ihrer ursprünglichen Basis geprüft. Bei den aktuellen Quellen bleibt die Originalunterstützung für Smartcards einschließlich des Nagra-Tiger-Codes erhalten. Konkrete Geräte und ältere Compiler wurden nicht getestet.

## AutoFix für OSCam r12081

Für r12081 die automatische OSCam-Basiswahl verwenden. Der geprüfte Commit auf Streamboard `master` ist `b1a9fb7cc9f2c8e0e567f1d8bce0469846550328`. Die manuelle Auswahl prüft auch gespeicherte Commits vor dem Checkout auf Zugehörigkeit zur master-Historie.

Mit AutoFix unterstützen die geprüften master-Stände von Speedy und oscam-mirror EMU 802 und 803. Die aktualisierten Speedy-Branches `emu-802` und `emu-803` erfordern jeweils die passende EMU-Version. Die [englische README](README.md) nennt alle geprüften Commits. Der separate, bestätigungspflichtige Upload aktualisiert beide Versionsbranches gemeinsam und lässt `master` unverändert.

Das WebIF behält die geschützte Textausgabe und die EMU-Einstellungen. Bei Speedy übernimmt OSCam die neue Liste und lädt ECMBIN erst nach erfolgreicher Reader-Bereinigung neu. Weitere Änderungen stehen im [Changelog](CHANGELOG.de.md).

Unter Windows Python 3.10–3.15 x64 verwenden und die BAT-Dateien mit CRLF speichern. Der Aufruf `"D:\oscam2\start_windows.bat" --check-only` funktioniert auch aus einem anderen Verzeichnis. Python liest requirements.txt neben first_start.py. Der Installer akzeptiert Zielpfade in Anführungszeichen.

Der OSCam Patch Manager unterstützt Patch-Erstellung und -Prüfung, lokale Anwendung, Backups, Build-Aktionen sowie signierte Updates. Die GUI enthält sechs Oberflächensprachen und 80 Farbschemata. Schreibende Operationen verwenden Vorschau, Freigabe und die jeweils vorhandenen Integritäts- und Rollbackprüfungen.

## Plattform- und Python-Status

Für CPython 3.10 bis 3.15 gibt es Hash-Locks für Windows x64, Linux x64 und die Qt-freie CLI auf Linux ARM64. Die tatsächliche Laufzeitprüfung ist je Plattform getrennt zu betrachten. ARM32 bleibt gesperrt.

### Ubuntu 22.04 und WSL

Für die Patch-Erstellung ist natives Git ab 2.40 erforderlich. Der Startcheck prüft beide Merge-Verfahren mit echten Git-Objekten. Prüfe mit `git --version` und `apt-cache policy git` die aktive Version und den verfügbaren Paketstand. Git 2.34.1 genügt nicht. Bei zu altem APT-Angebot ein geprüftes neueres Git über PATH bereitstellen. Die Anwendung fügt keine Paketquellen hinzu.

Mit `python3 main.py --cli --json doctor --strict` prüfst du die Git-Auswahl in einem temporären Repository. Bei fehlendem oder inkompatiblem Git meldet die CLI Exitcode 3. Ohne `--strict` zeigt sie nur die gefundenen Programme an. Die Kennung armv8l ist keine Freigabe für ARM64.

Für eine GUI-Installation zusätzlich `python3 main.py --cli --json doctor --strict --gui` mit dem vorgesehenen Python ausführen. Das prüft GUI-Importe und native Bibliotheken ohne Fenster. QtMultimedia benötigt unter Ubuntu 22.04 libpulse0 (libpulse.so.0). Bei fehlenden Voraussetzungen meldet die Prüfung Exitcode 3. Die hörbare Ausgabe ist separat zu prüfen. Der Installer kontrolliert die SHA256 der vollständigen Paketliste, prüft die Wheels mit pip und testet die Laufzeit vor dem Austausch der Programmdateien. Paketlisten unverändert belassen.

Für den Windows-Installer einen kurzen Zielordner wie `C:\OPM273` wählen. Der aufgelöste Pfad darf mit Laufwerk und Trennzeichen höchstens 76 UTF-16-Einheiten lang sein. So bleiben auch die längsten Qt-Dateien bei der Installation und Rücknahme erreichbar. Windows-Einstellungen müssen dafür nicht geändert werden.

Für die GUI müssen neben den Python-Paketen auch die Systembibliotheken für Qt und WebEngine verfügbar sein. Fehlende Bibliotheken ermittelt der Erststarter für das aktive Anzeigesystem. Zu den benötigten Paketen gehören libnspr4, libnss3, libasound2 und libxkbfile1. X11 benötigt je nach Installation weitere XCB-Bibliotheken. Eine Installation erfordert deine Zustimmung.

## Frische Linux-x64-Entwicklungsumgebung

Im separaten Entwicklungsverzeichnis und mit der tatsächlich verwendeten CPython-Version:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --require-hashes --only-binary=:all: -r requirements-lock-py314-linux-x64.txt
python -m pip check
```

Den Lock-Dateinamen an die aktive Python-Version und Plattform anpassen. `requirements.txt` ist kein freigegebener Installationspfad für 2.7.4. Keine Abhängigkeit außerhalb des Locks manuell nachinstallieren.

## Sichere Installer-Migration

Der 2.7.4-Installer erstellt eine separate `.venv`, prüft sie vor dem Austausch und installiert ausschließlich mit `--require-hashes --only-binary=:all:`. Die bisherige Runtime wird unter `.installer-backups/` behalten. Ein privates Journal erlaubt reguläre Wiederherstellung nach Abbruch; Platzmangel, manipulierte Locks oder unsichere Symlinks/Rechte brechen fail-closed ab. Benutzerkonfiguration, Backups und vorhandene Startdateien werden nicht als Teil der venv ersetzt.

Der Installer prüft den festgelegten Quellcommit und den zugehörigen Git-Baum. Verwende ausschließlich das veröffentlichte, signierte und per SHA256 geprüfte Vollpaket. Für die Aktualisierung von 2.7.3 auf 2.7.4 prüft der Updater das passende Delta. Lokale Testarchive bleiben von der Installation ausgeschlossen.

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
