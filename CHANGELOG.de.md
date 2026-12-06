# OSCam Patch-Manager 2.3.7

## OSCam r12033 – Quellcodeintegration und GitHub-Upload

- Automatische Drei-Wege-Integration erhält Upstream-Quellcodeänderungen und EMU-Anpassungen. Verifizierte Referenzen unterstützen den getesteten Fall getrennter Git-Historien; Merge-Konflikte führen zum sicheren Abbruch.
- Patch-Anwendung und Upload prüfen den exakten Quell-Tree und Basiscommit. GitHub-Uploads erhalten die OSCam-Abstammung, README, Banner und Workflows; bei identischen Trees werden unnötige Uploads vermieden oder fehlende Abstammungen ergänzt.
- Git-Zeilenenden sowie WebIF-TLS-Handshake und Request-Verarbeitung mit begrenzten Wartezeiten korrigiert; EMU-Request-Limit: 204800 Bytes.
- Windows-GUI, Standard- und CacheEX-AIO-Builds, fünf Uploader-Sicherheitstests und produktiver Upload mit unabhängiger Verifizierung erfolgreich geprüft. Revision `2.26.12-12033-802`; Patch-Größe von rund 456 KB auf 364,76 KB reduziert.

## Update-Dialog

- Der scrollbare Update-Dialog lädt die Versionshinweise von GitHub in der eingestellten Programmsprache. Fehlt die passende Übersetzung, werden die englischen Hinweise angezeigt. Das Update bleibt auch ohne Changelog verfügbar.

## Patch-Erstellung, Import und Anwendung

- OSCam-Quellpatches behandeln Gitlink-Blöcke mit Modus 160000 unabhängig vom Namen. Das Submodul `wiki` und weitere vorhandene Submodule behalten ihren Stand.
- Normale Quellcode-, Modus- und Binäränderungen bleiben erhalten. Gitlink-only-Patches und erkannte Typwechsel werden abgelehnt.
- Schlägt die Übernahme eines gepatchten Repositorys fehl, stellt der Rollback die vorherige Arbeitskopie wieder her.

## SpeedyNitro 0.1.3

- Der Windows-Button unterstützt die signierten Updatepfade von 0.1.1 und 0.1.2. Er zeigt Fortschritt und Fehler und öffnet nach erfolgreicher HTTP-Prüfung den Browser.
- Die Zielprüfung bindet Signatur, Commit, Archiv, Manifest und Startprozess. Die Update-Transaktion sichert Programm und Daten und unterstützt Wiederherstellung sowie Rollback.
- Das signierte 0.1.3 behebt die Dashboard-Ressourcenpfade sowie Navigation und Sprachwechsel. SHA256-geprüfte Vu+-ARM-Toolchains erhalten die benötigten OpenSSL- und libatomic-Abhängigkeiten automatisch.

## Update-Kompatibilität

- Das ZIP behält `oscam_patch_manager_new-master/` als gemeinsamen Stammordner. Die Versionsdatei für den GitHub-Updatecheck lautet `2.3.7`.
- Bestehende Speedy-Verzeichnisse und Einstellungen bleiben durch den Desktop-Updater geschützt. Der neue Button lädt sein SHA256-gepinntes PYZ aus dem aktualisierbaren Programmteil `oscam_build_station/release_bootstrap/`.
