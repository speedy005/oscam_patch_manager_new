# OSCam Patch Manager — 3.4.5

EMU 803 · https://github.com/speedy005/oscam-emu-803.git

Die installierte Version steht im Programmfenster und in `version.txt`. Bei einem Update bleibt die lokale `README.md` erhalten und kann eine ältere Version nennen.

## 3.4.5

„Patch Online laden“ bietet zusätzlich MOHAMED19OS/oscam-emu-patch als externe Quelle. Die Anzeige trennt Herkunft, Revision, EMU und SHA-256. Nur manuelles Speichern, keine automatische Anwendung oder Freigabe durch speedy005. Die Auswahl liest den Standardbranch eines festen GitHub-Repositorys anonym. Sie prüft Git-Blob, Größe, Patchkopf, Diff-Pfade und gegebenenfalls die zugehörige .sha256-Datei. SHA-256 belegt keine Vertrauenswürdigkeit. Das Ziel erhält einen eindeutigen externen Namen. Vorhandene Dateien bleiben erhalten. Unklare Varianten werden gesperrt.

Auf Anregung von Kurtaran speichert der Musikplayer Titel, Position, Lautstärke und Ein/Aus-Status. War er eingeschaltet, setzt er die Wiedergabe nach Neustart oder Update an der gespeicherten Stelle fort. „Alle Programm-Soundeffekte deaktivieren“ schaltet die Effekte unabhängig von der Musik stumm. In der Statusleiste auf die Soundanzeige klicken. Die Option ist standardmäßig aus und betrifft Start, Klicks, Revisionen, Updates, Erfolg und Fehler. Die Splash-Einstellung bleibt erhalten. Die Position wird alle zwei Sekunden und beim geregelten Beenden in Millisekunden gespeichert. Die Datei muss vorhanden und spulbar sein. Nach einem Ordnerwechsel wird nur ein eindeutiger Dateiname im lokalen Musikordner übernommen.

Die Beschriftungen im Hauptmenü bleiben einzeilig. Tastenhöhe und Schriftgröße sind je Skalierungsstufe einheitlich. Musik startet nur bei ausdrücklich gespeicherter Aktivierung. Ältere Sitzungen überschreiben die Entscheidung beim Beenden nicht mehr. Danke an Kurtaran für den Hinweis.

Der öffentliche GitHub-Modus zeigt die OSCam-Revision und die veröffentlichten Patchrevisionen für EMU 802 und 803 getrennt an. „Status prüfen“ unterscheidet fehlgeschlagene Workflows von ausstehenden Sicherheitsfreigaben. Eine unbekannte Revision erscheint als „?“. Ohne öffentlich bestätigte Freigabeanforderung bleibt der Freigabestatus unklar. Streamboard stammt aus der letzten Prüfung im Hauptfenster, oscam-git aus der aktuellen öffentlichen Abfrage.

Vor dem regulären Update von 3.4.4 auf 3.4.5 die Einstellungen sichern. Anschließend den Neustart bestätigen.

## 3.4.4

Bei jedem Programmstart mit aktivem Entwicklermodus und vor dem Öffnen prüft das GitHub Control Center den vorhandenen Schlüsselbund-Token, die Konto-ID und die Rechte. Die vier Menüs heißen OSCam Sync, OSCam EMU 802, OSCam EMU 803 und OSCam EMU Patch. OSCam Sync prüft oscam-git automatisch und protokolliert den Stand in der Systemkonsole. In jedem Menü lässt sich der letzte Lauf verfolgen. Die Synchronisierung von oscam-git erfolgt über oscam-sync. Für oscam-emu-patch sind nur lesende Aktionen freigeschaltet. Fehlende Zugriffsrechte lassen sich über einen Rechtsklick auf GitHub Actions und den Verbindungstest prüfen.

GitHub Control Center bündelt die private Revisionsprüfung und bestätigte Workflow-Starts. Die Systemkonsole zeigt Schritte, Links und verfügbare Jobprotokolle. Der separate Button „Patch-Automatik“ entfällt. Rechtsklick auf GitHub Actions öffnet Zugang, Regeln und Patch-Optionen. Nur für speedy005 mit aktiviertem Entwicklermodus und geprüftem Token. Die Folge startet Mirror, EMU 802, EMU 803 und Kettenprüfung. Tracking kann einen Prüf-PR öffnen. Für die jeweiligen Repositories werden Actions-Schreibrechte benötigt. Keine automatische Veröffentlichung. Jobprotokolle folgen nach Verfügbarkeit.

Im Multi-Architektur-Builder lassen sich Toolchains einzeln auswählen. Geprüfte Downloads werden wiederverwendet. Bei Rückstand von speedy OSCam Git blinkt der Status orange und zeigt beide Revisionen. Sobald die Quellen übereinstimmen, blinkt der grüne Status wieder im Takt der Baufrage. Die Höhe der Schaltflächen bleibt beim Wechsel der Aktionsfarbe gleich. Streamboard und GitHub werden getrennt angezeigt. Danke an Kurtaran für den Hinweis.

Im Multi-Architektur-Builder unter „Toolchains isoliert installieren“ einen eigenen Arbeitsordner wählen. Architektur markieren, bei Bedarf die Downloadgröße abrufen und die Liste vor der Installation prüfen. „?“ bedeutet fehlende Serverangaben. Die Größenangabe umfasst die Archive vor Abzug des lokalen Caches. Entpacken und Kompilieren erfordern zusätzlichen Platz. Windows verwendet WSL.

Nur ARM baut OpenSSL 3.5.10. Mipsel und SH4 enthalten veraltete Bibliotheken (1.0.0k und 0.9.8). GigaBlue benötigt das separate dynamische SDK mit OpenSSL 3.2.6. Nach Abbruch dieselbe Auswahl erneut starten. Vollständige, SHA-256-geprüfte Archive bleiben im SDK-Cache. Unvollständige Dateien werden neu geladen. Bestehende Zielordner werden nicht überschrieben.

Für das Update von 3.4.3 nach Veröffentlichung zuerst die Einstellungen sichern und die reguläre Updatefunktion verwenden. Der Schalter im Skalierungsdialog steuert das Banner. Die OSCam-Quellen, der lokale Checkout, EMU-Tracking und der veröffentlichte Patch sind getrennte Nachweise.

## Werkzeuge in 3.4.3

Danke an Del Piero für die vier Ideen aus seinem Manager 1.8.

- In der Receiver-Zentrale unter CAM-Verwaltung im Editor die aktuelle Fassung, einen lokalen Ordner oder ausgewählte Receiver-Dateien prüfen. Der Check betrachtet oscam.conf, oscam.server und oscam.user. Ein Klick auf einen Editorbefund springt zur Zeile. Warnungen sind keine vollständige Prüfung aller OSCam-Protokolle.
- Der CAM-Notfall-Doktor liest über die bestehende SSH-Verbindung Status und Dateiinformationen. Er führt keine Reparatur aus. Eine nicht belegbare Abhängigkeit muss auf der Box geprüft werden.
- Unter „Patch erstellen“ oder „Patch vergleichen“ Auto-Diff wählen. Arbeitskopie gegen Index, Index gegen HEAD oder alle Änderungen gegen HEAD vergleichen. Neue Dateien bewusst auswählen. Nur freigegebene Textänderungen lokal als neue Datei speichern. Vor Weitergabe stets die Vorschau auf vertrauliche Daten prüfen.
- Multi-Box Sync in der Profilübersicht verwendet gespeicherte Receiver und vorhandene init.d-Rollouts. Vorher Schlüsselbund und Hostschlüssel einrichten. Mindestens zwei getrennte Boxen wählen, optional eine gemeinsame CAM-Datei. Je Box Original sichern, bei Bedarf das Startskript bearbeiten und Dateien vergleichen. Konfigurationen nur im jeweiligen Ordner Konfiguration/Neu auswählen. Vorschau vormerken, Übersicht prüfen und jede Übertragung gesondert bestätigen. Nach Kontrolle des Ergebnisses den Dialog schließen, um zum nächsten Ziel zu gelangen.
- Erfolgreiche Ziele bleiben erhalten. Bei einem Fehler endet die Folge. Erst nach erneuter Identitätsprüfung die Wiederherstellung auf der betroffenen Box kontrollieren. Kein automatischer Slotwechsel.

## Update von 3.4.2 auf 3.4.3

Nach der Veröffentlichung in 3.4.2 die reguläre Updatefunktion verwenden. Die signierte Delta-Datei enthält die Änderungen seit 3.4.2. Fehlt das Delta, steht das signierte FULL bereit. Bei einem Prüffehler abbrechen. Einstellungen, Profile und Sicherungen vor dem Update separat sichern.

„Tool neu starten“ mit „Ja“ bestätigen. Der neue Prozess wartet auf das Ende der bisherigen Sitzung. „Abbrechen“ im Splashscreen überspringt die Animation und stoppt ihren Ton. Das Hauptfenster öffnet sich anschließend einmal. Kontrolliere dort die Version 3.4.3.

Die Schaltflächen im Hauptmenü sind so hoch wie „Patch erstellen“. Bei 50–200 % passen sich Schrift, Symbole und Abstände an. Die Überschrift der Live-Konsole steht etwas höher.

## Update und CAM-Verwaltung in 3.4.1

Ab 3.3.9 nach der Veröffentlichung die reguläre Updatefunktion verwenden. Vorher den Programmordner und das persönliche Profil separat sichern. Der Updater prüft die signierte Prüfsummenliste und die Signatur des ausgewählten Pakets. Bei fehlendem Delta steht das vollständige Paket zur Verfügung. Bei einem Prüffehler abbrechen. Nach dem Neustart Version, Profile und Sicherungen kontrollieren. Für 3.3.8 gilt weiterhin der unten beschriebene Erstübergang auf 3.3.9.

Unter `CAM-Verwaltung/<Receiver>/<Slot>/<CAM>/` liegen Original, Neu, Startskripte, Konfiguration, Arbeitskopien und Wiederherstellung. Konfigurationen bleiben verschlüsselt. Den Schlüssel im Systemschlüsselbund erhalten. Ohne ihn sind die Sicherungen nicht lesbar. Nicht zugeordnete Einzelstände bleiben getrennt. Altbestände erst prüfen und nach Bestätigung kopieren.

Vor dem ersten Einsatz Vollimage und lokalen Rückweg bereithalten. Hostschlüssel und aktiven Slot prüfen, sichern, vergleichen und nur den vorgesehenen init.d-Dienst freigeben. Ein zuvor gestoppter Dienst bleibt aus. Bei Teilfehlern prüft das Programm die Rücksetzung. Bei Verbindungsverlust oder abweichendem Ziel Journal behalten und die Dateien vor Ort abgleichen. Reale Receiver- und Multiboot-Abnahme steht aus.

## Patch erstellen und aktualisieren

Klassische Erstellung und GitHub-Vergleich bieten jeweils EMU 802 und 803. Die Zielversion wird vor dem Export geprüft. Größeres Updatefenster mit Balken, Prozentwert und Live-Protokoll. Nach erfolgreicher Installation kann der Neustart bestätigt oder abgelehnt werden.

| Repository | Aufgabe |
|---|---|
| [oscam-git](https://github.com/speedy005/oscam-git) | Basis des GitHub-Vergleichs |
| [oscam-emu-new](https://github.com/speedy005/oscam-emu-new) | Ziel für EMU 802 |
| [oscam-emu-803](https://github.com/speedy005/oscam-emu-803) | Ziel für EMU 803 |
| [oscam-emu-patch](https://github.com/speedy005/oscam-emu-patch) | Quelle fertiger Patches, kein automatischer Upload |

**Patch erneuern** steht am bisherigen Platz von „Patch-Status“. Wähle wie bei „Patch erstellen“ eines der vier Verfahren. Ein abweichender Vorgänger wird vor dem Ersetzen gesichert. „Revisionsstatus“ bleibt im Dialog verfügbar.

**Klassisch** behält die gewählte OSCam-Basis bei. Zwischen oscam-emu-new und oscam-emu-803 entscheidet die EMU-Taste über das Ziel. Der Tooltip zeigt Repository und Branch. Eigene Quellen bleiben erhalten. Bei einem Konflikt mit einer festen Revision oder einem individuellen Branch bitte zuerst die passende Quelle wählen. **GitHub-Vergleich** liest jeweils den master-Branch der Basis und des passenden Ziels. Beide Verfahren speichern lokal. Eine fehlende, mehrdeutige oder abweichende EMU_VERSION im Ziel verhindert den Export. Die gesperrte automatische Speedy-Integration bleibt gesperrt.

Das neue Installationsfenster steht ab dem Start von 3.2.9 zur Verfügung. Beim Wechsel von 3.2.8 läuft noch die bisherige Oberfläche. Schließen des Protokollfensters beendet keine laufende Installation.

## Receiver-Werkzeuge

Der Live-Check verarbeitet OSCam-Statusmeldungen mit abschließendem CDATA-Logblock und verwirft dessen Inhalt. Die Diagnose zeigt API-Pfad, HTTP-Code, Medientyp und Prüfschritt. XML-OK bestätigt die Verarbeitung. Nur anonyme Zähler lassen sich kopieren. HTTP bleibt auch mit Digest unverschlüsselt. Nur im vertrauten lokalen Netz verwenden.

Öffne **Receiver-Werkzeuge** direkt vor **Patch auswählen**. Gib die lokale IP und den WebIF-Port ein. **Live-Check** zeigt den Status im Profiltab. **Anonymisierten Status abrufen und kopieren** fragt den Receiver erneut ab und kopiert bei Erfolg nur die Anzahl der Clients, Reader und Verbindungszustände. Bei einem Fehler bleibt die Zwischenablage unverändert. Ein Rechtsklick auf den Hauptbutton öffnet die weiteren Aktionen.

**HTTPS bevorzugen.** Das Zertifikat muss vertrauenswürdig sein und die eingegebene IP abdecken. Der Manager wechselt nie automatisch zu HTTP.

**Receiver nur mit HTTP** – Öffne Receiver-Werkzeuge, wähle HTTP und trage die lokale IP und den Port aus dem Browser ein. Bei Bedarf Benutzername und Passwort eingeben. Bestätige das angezeigte Ziel für den einzelnen Abruf oder die Abfrage alle 30 Sekunden. HTTP ist unverschlüsselt. Dritte können Antworten manipulieren und bei Basic das Passwort mitlesen. Auch Digest ersetzt kein TLS. Nur im vertrauten lokalen Netz verwenden.

Der Manager antwortet auf Digest oder Basic erst nach einer Serveranforderung. Nur **Login speichern** legt Zugangsdaten im Systemschlüsselbund ab, getrennt nach Protokoll, IP und Port. Ohne sicheren Schlüsselbund bleibt die Eingabe temporär. Bei 401 Anmeldung prüfen, bei 403 WebIF-Rechte prüfen. Fehler, Profil-, Reiter- oder Anmeldedatenwechsel stoppen die Automatik. Nur die Kopiertaste schreibt bereinigte Zähler in die Zwischenablage. Der Browser meldet sich separat an. Die Receiver-Konfiguration bleibt unverändert.

Unter **Log-Datenschutz** ein Log einfügen und **Log anonymisieren** wählen. **Vorschau kopieren** übernimmt ausschließlich die Logzähler. Die Rohtexteingabe sperrt Kopieren und Ausschneiden. Nach einem Live-Check oder Tabwechsel bleiben die Logzähler erhalten. **Anonymisierten Status abrufen und kopieren** kopiert ausschließlich die frisch abgefragten Statuszähler. Ein fehlgeschlagener Abruf lässt die Zwischenablage unverändert.

Die Receiver-Werkzeuge speichern Größe und Position im Benutzerprofil. Unter Windows liegen die Sicherungen im Unterordner `Receiver-Sicherungen` der Projektzentrale auf D:. Für eine andere Zentrale auf D: kann `OSCAM_PROJECT_CENTER` gesetzt werden. Unter Linux bleibt der lokale Sicherungsordner erhalten. Profiländerungen sichern den vorherigen Stand lokal ohne Passwörter. Der Cleaner verschiebt alte temporäre Receiverdateien nach Bestätigung in Quarantäne. Der Generator erstellt eine neue oscam.conf mit zufälligen Zugangsdaten und Zugriff für localhost. Diese Datei vertraulich behandeln. Die Zugriffsliste beschränkt die Netzwerkbindung des Dienstes nicht.

Ein Klick aufs Banner öffnet die PNG-Vorschau mit Speichern und Zurücksetzen. Das Kontextmenü bietet auch den Build-Ordner und Style-Mix. Zu den fünf neuen Farbpaletten gehört Speedy005 Neon Green. Das Datum zeigt den Wochentag. Spanisch und Portugiesisch stehen in der Hauptsprachauswahl bereit.

Herzlichen Dank an **Delpiero** für seine Ideen und die neuen Funktionen, die er mit seiner Mod-Version beigesteuert hat!

Unter portable/output bleiben oscam-emu-802.patch und oscam-emu-803.patch getrennt. Bei mehreren Dateien die Quelle auswählen. Eine alte oscam-emu.patch bleibt auswählbar. „Patch zippen“ archiviert nur die gewählte Datei in oscam-emu.zip. Vor dem Ersetzen werden abweichende Dateien gesichert und geprüft. S3 Gorgone, S3 Speedy005 und NCam verwenden jeweils `support/patches` im eigenen Werkzeugordner, S4 verwendet `data/patches`. Beide EMUs werden im jeweiligen Ziel ausschließlich als `oscam-emu.patch` aktiviert. Vor dem Austausch wird der Vorgänger dort mit UTC-Zeit, Revision und EMU als `.bak` gesichert und zurückgelesen. Mehrere Sicherungsstände bleiben erhalten. Bei konkurrierenden Varianten oder unpassendem Filter die Auswahl zuerst klären. Fehlende Zielordner werden nicht erzeugt. Die Bereinigung entfernt nach Bestätigung die drei genannten Patch-Dateien und das ZIP, keine Sicherungen.

Prüfe Signatur und SHA-256 des passenden Installer-ZIPs und entpacke es in einen leeren Ordner. Starte unter Windows `installer.bat` oder unter Linux `sh installer.sh`. Lass `installer-source.zip` neben `installer.py` liegen. Die Quellen sind enthalten. Für die Python-Abhängigkeiten kann Internetzugang erforderlich sein.

Der frei skalierbare Update-Dialog öffnet sich zentriert mit 800 × 600 logischen Pixeln, sofern genügend Platz vorhanden ist. Das Änderungsprotokoll lässt sich separat scrollen. Die Aktionsschaltflächen bleiben sichtbar.

Das Hauptfenster startet maximiert. Über „Wiederherstellen“ lässt es sich frei skalieren. F11 wechselt zwischen Vollbild und dem vorherigen Fensterzustand.

Der InfoScreen zeigt auch Fortschritte, Warnungen und Ergebnisse aus Dialogen. Prüfungen behalten den Verlauf. Zum Nachlesen nach oben scrollen und für die automatische Anzeige neuer Einträge ans Ende zurückkehren. Erkannte Zugangsdaten werden maskiert. Die Schrift folgt der Oberflächenskalierung.

## Fenster und Skalierung

Die minimale Fenstergröße beträgt in der Regel 320 × 180 logische Pixel. Ziehe am Fensterrand oder verwende die Windows-Maximierung. Beim Start berücksichtigt das Programm die verfügbare Arbeitsfläche. Die manuelle Oberflächenskalierung bleibt erhalten.

Für den Übergang von 3.3.8 zuerst das Programm schließen und die Installation einschließlich `backup/backup.zip` separat sichern. Der alte Update-Knopf kann beim Lesen der Installer-Historie mit Windows-Fehler 1920 abbrechen oder das Sicherungsarchiv ersetzen. Das signierte FULL 3.3.9 außerhalb der Installation prüfen und separat entpacken. Aus diesem geprüften Ordner mit der vorhandenen Python-Laufzeit `python main.py --cli --json update install "<Installationsordner>" --current 3.3.8 --latest 3.3.9` zur Vorschau aufrufen. Erst nach Prüfung des Ziels denselben Befehl mit `--confirm-token <confirmation_token>` ausführen. Dafür muss die signierte Version bereits verfügbar sein. Nach Erfolg über den bisherigen Starter öffnen. Für eine Neuinstallation das vollständige Release verwenden. Vorher die Installation sichern.

Im Programmordner startet `tests\windows_320.bat` die Tests mit einer lokalen OPM-Python-Laufzeit mit PyQt6. Die Tests simulieren beide Auflösungen bei 100 bis 200 Prozent in Schritten von 25 Prozent. Die native Darstellung separat prüfen.

## Frühere Versionen

Version 2.8.1 ergänzt Fork-Vergleich und Sync fork für den verifizierten Inhaber speedy005. Repository speedy005/oscam-emu-new und master wählen, Workflows laden, Änderungen prüfen und die Synchronisierung auf GitHub manuell bestätigen. Signiertes Delta von 2.8.0; unveränderter Signaturschlüssel.

Version 2.8.0 merkt auf Wunsch Actions-Einstellungen und speichert Token optional im Windows-Anmeldedatenspeicher. Signiertes Delta von 2.7.9 und Vollpaket verfügbar. Bei der Laufzeitreparatur werden die festgeschriebenen Pakete neu installiert. Alte Schlüssel erfordern weiterhin einen einmaligen manuellen Wechsel.

Version 2.7.9 dient dem Test des signierten Updates von 2.7.8. Signaturschlüssel und Funktionen bleiben unverändert. Ältere Clients mit dem früheren Schlüssel benötigen weiterhin den unten beschriebenen einmaligen manuellen Wechsel.

## Einmaliger manueller Wechsel auf 2.7.8

2.7.8 verwendet wegen Schlüsselwechsel einen neuen öffentlichen Ed25519-Schlüssel. Bestehende Versionen mit dem alten Schlüssel können diesen Release nicht automatisch installieren.

- Neues Vollpaket und dessen Signaturen anhand des vom Projektinhaber über einen vertrauenswürdigen, unabhängigen Kanal bestätigten neuen öffentlichen Schlüssels prüfen.
- Vor der manuellen Installation die bisherige Installation, Benutzereinstellungen und Arbeitsdaten sichern. Das verifizierte Vollpaket in einem getrennten Ordner testen; bevorzugt den bestehenden Installationspfad nach Sicherung aktualisieren, wenn die Legacy-Migration bereits abgeschlossen ist.
- Spätere Releases werden mit dem neuen Schlüssel signiert und weiterhin vom integrierten Updater geprüft. Signaturprüfungen bleiben aktiv.
- Das signierte Installer-ZIP dieser Version verwenden. Vor dem Entpacken Signatur und SHA-256 prüfen. Der Installer prüft Quellcommit, Git-Baum und Dateihashes.
- Vorhandene optionale Regelpakete mit alter Signatur müssen gegebenenfalls separat migriert und neu freigegeben werden. Keine Signaturprüfung umgehen.

## Standard-Patch erstellen

1. OSCam-Basis und OSCam-Emu-Ziel auswählen. Zielbranch und beide Commits prüfen.
2. **Patch erstellen** anklicken. Das Programm vergleicht die beiden Git-Bäume direkt und berücksichtigt Binärdateien. Bei identischen Bäumen meldet es „Keine Unterschiede“ und erzeugt keine neue Datei.
3. Vor dem Speichern prüft das Programm die Anwendung auf einer frischen Kopie der Basis, den exakten Zielbaum und die Möglichkeit der Rücknahme.
4. Der Patch liegt unter dem automatisch erzeugten Dateinamen direkt im Hauptordner der gestarteten Programmkopie. Der Ordner muss beschreibbar sein. Das Log zeigt den vollständigen Pfad.

Der automatische Header enthält Basis- und Ziel-Commit. Die Eingabefelder für Patch-Autor, Git-Autor und E-Mail bleiben verfügbar.

Die automatische Integration der Erweiterungen **Speedy 802** und **Speedy 803** bleibt deaktiviert. Der Standard-Patch bindet keine [Speedy-Zusatzpatches](oscam_patch_addons/README.md) automatisch ein. Die Patch-Erstellung löst keinen Upload aus. Weitere Informationen stehen in den [Release Notes](CHANGELOG.de.md).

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

Den bestehenden Lock-Dateinamen an die aktive Python-Version und Plattform anpassen. `requirements.txt` ist kein freigegebener Installationspfad. Keine Abhängigkeit außerhalb des Locks manuell nachinstallieren.

## Sichere Installer-Migration

Der Release-Installer erstellt eine separate `.venv`, prüft sie vor dem Austausch und installiert ausschließlich mit `--require-hashes --only-binary=:all:`. Die bisherige Runtime wird unter `.installer-backups/` behalten. Ein privates Journal erlaubt reguläre Wiederherstellung nach Abbruch; Platzmangel, manipulierte Locks oder unsichere Symlinks/Rechte brechen fail-closed ab. Benutzerkonfiguration, Backups und vorhandene Startdateien werden nicht als Teil der venv ersetzt.

Der Installer prüft den festgelegten Quellcommit und den zugehörigen Git-Baum. Der Updater prüft die Signatur von `SHA256SUMS`, die SHA256-Prüfsumme des gewählten ZIPs und dessen Ed25519-Signatur. Schlägt eine Integritätsprüfung fehl, bricht das Update ab.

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


## Optionale GitHub Actions

Der Button **GitHub Actions** öffnet standardmäßig den öffentlichen Modus ohne Token: veröffentlichte Dateien abrufen und öffentlichen Workflow-Status prüfen. Autorisierte Entwickler können optional eigene Workflows mit eigenem Token starten. Lokale Builds bleiben unverändert. [Einrichtung und Änderungsübersicht](GITHUB_ACTIONS.de.md).


## CAM / System · 3.3.1

Zuerst ein WebIf-Profil speichern. Nur vertrauenswürdige, dedizierte CAM-Dienste nutzen. SSH benötigt einen bekannten Hostschlüssel und SFTP für die Dateiprüfung. Bei init.d muss das Skript den Binärpfad enthalten und die Aktionen start und stop unterstützen. FTP ist unverschlüsselt. Vor Änderungen bestehende Datei lesen. Verschlüsselte Sicherungen in receiver/cam-backups benötigen den ursprünglichen Betriebssystem-Schlüsselbund. Kein automatischer Dienstneustart.
Style-Mix wechselt zum nächsten Design. Auto Backup kopiert auf Knopfdruck lokale PY-, INI-, JSON- und TXT-Dateien aus dem Programmordner ohne Unterordner in Zeitstempel-Ordner unter Auto-Backup im Programmverzeichnis. Die Kopien sind unverschlüsselt. Bestimmte geschützte Namen werden ausgelassen. System Cleaner verschiebt nach Bestätigung TMP-, BAK-, layout_info.txt- und snippet.txt-Dateien in Quarantäne unter receiver/Backups_delpiero im Benutzerprofil. Wiederherstellung durch manuelles Zurückkopieren.


Die SSH-Anmeldung benötigt ein eigenes Passwort und einen geprüften Eintrag in known_hosts. CAM-Dienste erkennen liest Metadaten über SSH und SFTP. Nur dedizierte, vertrauenswürdige Skripte mit eindeutigem absolutem CAM-Binärpfad verwenden. Für eigene Pfade init.d wählen und den absoluten Skriptpfad eingeben. Auswahl mit den CAM-Einstellungen speichern. Die Prozessprüfung benötigt Zugriff auf /proc. Bei unklarem Status keine automatische Wiederholung. Die Unterstützung einzelner Images muss praktisch geprüft werden.

Größere, skalierbare System-Werkzeuge und größerer Config-Editor. CAM-Verwaltung im aktiven Design. Anmeldetests für FTP, FTPS, SFTP und SSH. Auto Backup speichert ohne Unterordner in Auto-Backup im Programmverzeichnis, mit Zeitstempel und direktem Ordnerzugriff. Sichtbare HTML-Formatierung in der Konsole korrigiert. Separater SSH-Passworttest mit strenger Hostschlüsselprüfung. systemd-Dienste und init.d-Skripte erkennen, Auswahl oder eigenen Skriptpfad im Profil speichern und den tatsächlichen Prozessstatus prüfen. Vorhandene Konfigurationen auswählen. Beim Schließen speichern, verwerfen oder abbrechen. Automatische Sicherung und Schreibprüfung ohne CAM-Neustart. System-Werkzeuge → Emu Patch-Ordner öffnen (portable/output/). Hinweise zu den Freigaben für Addon-Integration und Ordner-Upload aktualisiert.


## 3.3.3

Custom Build Tools ermöglichen die Wahl des Arbeitsordners, das Kopieren von Dateien und bestätigte Skriptstarts mit Live-Protokoll. Drei CAM-Tabs, größerer Editor, Dateiauswahl und Verbindungsdiagnose. Unbekannte SSH-Fingerabdrücke vor der Sitzungsfreigabe unabhängig prüfen. Installationsmeldungen erscheinen im Updatefenster. Die Patch-Schaltflächen überlappen beim Design- und Sprachwechsel nicht mehr.
