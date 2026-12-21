# Patch-Auswahl ab 2.7.3

Die folgende Beschreibung dokumentiert den vollständigen Erweiterungssatz und die frühere Auswahl. Für die aktuelle GUI gelten die drei Varianten in der [README](../README.de.md). Standard integriert keinen dieser lokalen Zusatzpatches. Speedy EMU 802 behält die gemeinsamen Korrekturen und entfernt die zusätzliche TVCAS/Conax-Integration aus dem geprüften Quellstand. Speedy EMU 803 verwendet den vollständigen Satz. Der originale Conax-Reader und der Nagra-Tiger-Code sind davon unabhängig.

## Historischer Stand bis 2.7.2

# Zusatzpatches für OSCam-Emu

Die automatische Patch-Erstellung integriert diese Diffs nach dem Abgleich von Streamboard und OSCam-Emu. Grundlage des Ports ist r12034 (`029e8818` mit EMU 802).

Die Auswahl **EMU-Version** gilt für „Patch erstellen“ und „Patch erneuern“. EMU 803 bleibt Standard. Beide Varianten enthalten alle lokalen Erweiterungen, einschließlich TVCAS und Conax. Die 802-Variante entspricht der geprüften EMU-802-Basis mit denselben Erweiterungen. Bei einem bereits integrierten EMU-803-Quellstand wird vor dem Wechsel zu 802 der mitgelieferte Emulator-Port geprüft. Eine nicht unterstützte Quellversion oder ein Konflikt bricht die Erzeugung vor dem Austausch des vorhandenen Patches ab.

- `oscam-emu-803.patch` übernimmt die TVCAS-/Conax-Unterstützung, die Initialisierung des EMU-Schlüsseldatenbank-Mutex ohne Stream Relay und die Änderungen an der Keyfile-Diagnostik aus dem gelieferten r11920-Patch. Der Aufruf prüft die Mindestlänge des ECM. Die Versionsänderung erfolgt im Generator nach erfolgreicher Anwendung aller Zusatzpatches.
- `oscam-cccam-emu.patch` übernimmt den gelieferten r12034-Port für den Import und das WebIF. Der Import ist standardmäßig deaktiviert. Die bisherigen Reconnect-Einstellungen gelten für importierte C-Reader nach dem Neuladen. Die Verzögerung begrenzt das bestehende TCP-Backoff. Die Versuchszahl pausiert den Reader nach aufeinanderfolgenden Fehlern bis zum Neuladen. Eine erfolgreiche Anmeldung setzt den Zähler zurück.
- `preimages.pack` enthält die Original-Blobs, deren vollständige Git-IDs in den Diffs stehen. Dadurch funktioniert der Drei-Wege-Abgleich auch bei neu geklonten oder umgeschriebenen Quell-Repositories.
- `oscam-cccam-webif.patch` macht den Dateimenüeintrag unabhängig von den Zugangsdaten sichtbar. Zum Öffnen und Speichern von `CCcam.cfg` im OSCam-Konfigurationsordner müssen ein WebIF-Benutzername und ein Passwort eingerichtet sein. Der Nur-Lese-Modus sperrt das Speichern. Bei einem abweichenden Importordner zeigt die Dateiseite einen Hinweis. Speichern aktualisiert die Datei, das anschließende Neuladen der Reader übernimmt die Einträge.
- `oscam-cccam-ecm-logging.patch` ergänzt die sechs Einstellungen unter **Config → Global → Logging**. Sie werden in `oscam.conf` unter `[global]` gespeichert. Leere Pfade deaktivieren die Aufzeichnung beziehungsweise ECMBIN. Die Bytebereiche sind nullbasiert und schließen den Endwert aus. ECMBIN verwendet die geänderten Einstellungen nach dem Neuladen der Reader. Kann der neue Index nicht geladen werden, bleibt der letzte gültige Index aktiv.
- `oscam-cccam-webif-icon.patch` bettet `IC_ecmbin_local.tpl` als PNG-Picon ein. Das WebIF zeigt es für den Reader mit `label = ecmbin_local`, wenn `httpshowpicons` aktiviert ist. Eine eigene gleichnamige Vorlage im Picon- oder Template-Ordner hat Vorrang.

Die ECM/CW-Aufzeichnung schreibt Textdateien mit der Endung `.ecmcw`. Der ECMBIN-Reader ist optional und wird über `protocol = ecmbin` und die reguläre Reader-Gruppenzuordnung in `oscam.server` aktiviert. Er liest `CAID@SRVID.bin` aus dem Bin-Ordner. Jeder Datensatz umfasst den konfigurierten ECM-Ausschnitt und 16 CW-Bytes im Binärformat. Die Textaufzeichnungen sind ein eigenes Format. Die separate EMM-Protokollierung nutzt weiterhin `emmlogdir`.

Bei einer Portierung der Zusatzpatches die Diffs mit `git diff --binary --full-index` erstellen. Die alten Blob-IDs aus den `index`-Zeilen (ohne die Null-ID neu angelegter Dateien) aus dem Basis-Repository mit `git pack-objects --stdout` nach `preimages.pack` exportieren. Anschließend `python -m unittest discover -s tests -v` im Hauptordner ausführen.
