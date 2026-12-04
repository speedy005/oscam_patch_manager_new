# OSCam Patch-Manager 2.3.6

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

- Das ZIP behält `oscam_patch_manager_new-master/` als gemeinsamen Stammordner. Die Versionsdatei für den GitHub-Updatecheck lautet `2.3.6`.
- Bestehende Speedy-Verzeichnisse und Einstellungen bleiben durch den Desktop-Updater geschützt. Der neue Button lädt sein SHA256-gepinntes PYZ aus dem aktualisierbaren Programmteil `oscam_build_station/release_bootstrap/`.
