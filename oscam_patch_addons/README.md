# Zusatzpatches für OSCam-Emu

## Funktionsumfang von 2.7.7

**Patch erstellen** erzeugt ausschließlich einen Standard-Patch aus der gewählten OSCam-Basis und dem gewählten OSCam-Emu-Ziel. Das Programm vergleicht die Git-Bäume einschließlich der Binärdateien und prüft das Ergebnis. Der Patch wird im Hauptordner der gestarteten Programmkopie gespeichert. Das Log zeigt den vollständigen Pfad.

**Patch erneuern**, **Speedy 802** und **Speedy 803** bleiben deaktiviert. Der Standardablauf verwendet die nachfolgend beschriebenen Zusatzpatches nicht automatisch. Ihre Dateien bleiben im Paket enthalten.

## Offizieller Updatepfad 2.7.4 → 2.7.7

Den integrierten Updater direkt aus Version 2.7.4 starten. Das signierte Delta gilt nur für diese Ausgangsversion. Eine Zwischenversion ist nicht erforderlich. Für Neuinstallationen das signierte Vollpaket 2.7.7 verwenden. Die Zusatzpatches in diesem Ordner sind keine Programmupdates.

[Installationshinweise](../README.de.md) · [Release Notes](../CHANGELOG.de.md)

## Historische Zusatzpatches

Die folgenden Angaben dokumentieren frühere Varianten auf Basis von r12034. Sie beschreiben keine in 2.7.7 freigeschalteten Funktionen.

- `oscam-emu-803.patch` übernimmt die TVCAS-/Conax-Unterstützung, die Initialisierung des EMU-Schlüsseldatenbank-Mutex ohne Stream Relay und die Änderungen an der Keyfile-Diagnostik aus dem gelieferten r11920-Patch. Der Aufruf prüft die Mindestlänge des ECM. Die Versionsänderung erfolgt im Generator nach erfolgreicher Anwendung aller Zusatzpatches.
- `oscam-cccam-emu.patch` übernimmt den gelieferten r12034-Port für den Import und das WebIF. Der Import ist standardmäßig deaktiviert. Die bisherigen Reconnect-Einstellungen gelten für importierte C-Reader nach dem Neuladen. Die Verzögerung begrenzt das bestehende TCP-Backoff. Die Versuchszahl pausiert den Reader nach aufeinanderfolgenden Fehlern bis zum Neuladen. Eine erfolgreiche Anmeldung setzt den Zähler zurück.
- `preimages.pack` enthält die Original-Blobs, deren vollständige Git-IDs in den Diffs stehen. Dadurch funktioniert der Drei-Wege-Abgleich auch bei neu geklonten oder umgeschriebenen Quell-Repositories.
- `oscam-cccam-webif.patch` macht den Dateimenüeintrag unabhängig von den Zugangsdaten sichtbar. Zum Öffnen und Speichern von `CCcam.cfg` im OSCam-Konfigurationsordner müssen ein WebIF-Benutzername und ein Passwort eingerichtet sein. Der Nur-Lese-Modus sperrt das Speichern. Bei einem abweichenden Importordner zeigt die Dateiseite einen Hinweis. Speichern aktualisiert die Datei, das anschließende Neuladen der Reader übernimmt die Einträge.
- `oscam-cccam-ecm-logging.patch` ergänzt die sechs Einstellungen unter **Config → Global → Logging**. Sie werden in `oscam.conf` unter `[global]` gespeichert. Leere Pfade deaktivieren die Aufzeichnung beziehungsweise ECMBIN. Die Bytebereiche sind nullbasiert und schließen den Endwert aus. ECMBIN verwendet die geänderten Einstellungen nach dem Neuladen der Reader. Kann der neue Index nicht geladen werden, bleibt der letzte gültige Index aktiv.
- `oscam-cccam-webif-icon.patch` bettet `IC_ecmbin_local.tpl` als PNG-Picon ein. Das WebIF zeigt es für den Reader mit `label = ecmbin_local`, wenn `httpshowpicons` aktiviert ist. Eine eigene gleichnamige Vorlage im Picon- oder Template-Ordner hat Vorrang.

Die ECM/CW-Aufzeichnung schreibt Textdateien mit der Endung `.ecmcw`. Der ECMBIN-Reader ist optional und wird über `protocol = ecmbin` und die reguläre Reader-Gruppenzuordnung in `oscam.server` aktiviert. Er liest `CAID@SRVID.bin` aus dem Bin-Ordner. Jeder Datensatz umfasst den konfigurierten ECM-Ausschnitt und 16 CW-Bytes im Binärformat. Die Textaufzeichnungen sind ein eigenes Format. Die separate EMM-Protokollierung nutzt weiterhin `emmlogdir`.

Bei einer Portierung der Zusatzpatches die Diffs mit `git diff --binary --full-index` erstellen. Die alten Blob-IDs aus den `index`-Zeilen (ohne die Null-ID neu angelegter Dateien) aus dem Basis-Repository mit `git pack-objects --stdout` nach `preimages.pack` exportieren. Anschließend `python -m unittest discover -s tests -v` im Hauptordner ausführen.
