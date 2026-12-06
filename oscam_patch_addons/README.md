# Zusatzpatches für OSCam-Emu

Die automatische Patch-Erstellung integriert diese Diffs nach dem Abgleich von Streamboard und OSCam-Emu. Grundlage des Ports ist r12034 (`029e8818` mit EMU 802).

- `oscam-emu-803.patch` übernimmt die TVCAS-/Conax-Unterstützung, die Initialisierung des EMU-Schlüsseldatenbank-Mutex ohne Stream Relay und die Änderungen an der Keyfile-Diagnostik aus dem gelieferten r11920-Patch. Der Aufruf prüft die Mindestlänge des ECM. Die Versionsänderung erfolgt im Generator nach beiden Zusatzpatches.
- `oscam-cccam-emu.patch` übernimmt den gelieferten r12034-Port für den Import und das WebIF. Der Import ist standardmäßig deaktiviert. Die bisherigen Reconnect-Einstellungen gelten für importierte C-Reader nach dem Neuladen. Die Verzögerung begrenzt das bestehende TCP-Backoff. Die Versuchszahl pausiert den Reader nach aufeinanderfolgenden Fehlern bis zum Neuladen. Eine erfolgreiche Anmeldung setzt den Zähler zurück.
- `preimages.pack` enthält die Original-Blobs, deren vollständige Git-IDs in den Diffs stehen. Dadurch funktioniert der Drei-Wege-Abgleich auch bei neu geklonten oder umgeschriebenen Quell-Repositories.

Bei einer Portierung der Zusatzpatches die Diffs mit `git diff --binary --full-index` erstellen. Die alten Blob-IDs aus den `index`-Zeilen (ohne die Null-ID neu angelegter Dateien) aus dem Basis-Repository mit `git pack-objects --stdout` nach `preimages.pack` exportieren. Anschließend `python -m unittest discover -s tests -v` im Hauptordner ausführen.
