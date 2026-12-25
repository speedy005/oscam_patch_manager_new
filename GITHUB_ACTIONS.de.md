# GitHub Actions: öffentliche und private Nutzung

## Öffentlich (Standard)

1. Anwendung starten und **GitHub Actions** im Bereich **PATCH / ERSTELLEN**
   öffnen. Der öffentliche Modus ist standardmäßig aktiv.
2. **Veröffentlichte Datei laden** öffnet die bereits vorhandene
   Download- und Quellenauswahl des Programms. Die gewünschte öffentliche
   Quelle wie bisher auswählen.
3. **Status prüfen** liest den letzten öffentlich sichtbaren Lauf des
   Release-Workflows aus `speedy005/oscam-emu-new` (Branch `master`).
   **Auf GitHub öffnen** zeigt den Lauf bzw. die öffentliche Actions-Seite.

Dieser Modus fragt keine Zugangsdaten ab, benutzt keine alten Token,
sendet keine Authorization-Header und startet keinen Workflow. Ein grüner
Status bedeutet nur, dass GitHub den angezeigten Lauf als erfolgreich meldet;
er ist kein Beweis, dass eine neue Datei veröffentlicht wurde. Die
Verfügbarkeit einer Datei wird weiterhin beim Download geprüft.
Ein API-Ratenlimit oder Statusfehler blockiert den bestehenden Download nicht.
Der lokale Modus ist weiterhin über die bisherigen Buttons im Hauptfenster
verfügbar.

## Entwicklermodus (optional)

1. **GitHub Actions → Entwicklermodus (eigener Token)** wählen.
2. Eigenes Repository oder ein Repository, für das Schreibrechte vorliegen,
   und den gewünschten Branch/Tag eintragen. Repository und Branch aus der
   bereits vorhandenen GitHub-Konfiguration werden als Vorschlag übernommen.
3. Einen eigenen Fine-grained Personal Access Token mit **Actions: Read and
   write** für dieses Repository eintragen. Alternativ kann ein eigener Token
   über die lokale Umgebungsvariable `GITHUB_ACTIONS_TOKEN` bereitgestellt
   werden. Der frühere Upload-Token wird bewusst nicht mehr automatisch
   übernommen. Ab 2.8.0 kann der Token ausdrücklich und ausschließlich in der Windows-Anmeldeinformationsverwaltung gespeichert werden.
4. **Workflows laden**, den gewünschten Workflow auswählen und
   **Workflow starten** ausdrücklich bestätigen. Das JSON-Eingabefeld kann
   leer bleiben, um die Standardwerte des Workflows zu verwenden.
5. Die bestätigte Run-ID und der Status werden alle zehn Sekunden überprüft.
   GitHub öffnet auf Wunsch die Details des ausgewählten Laufs.

Der Workflow muss existieren, aktiviert sein und `workflow_dispatch`
unterstützen. Ein öffentliches Repository verleiht Fremden keine Schreibrechte.
Wer eigene Workflows starten möchte, braucht sein eigenes Repository oder
explizit erteilte Zugriffsrechte. Bereits im jeweiligen Remote-Workflow
hinterlegte Secrets bleiben davon unabhängig.

Den persönlichen Token niemals in der ZIP-Datei, in Git, in Screenshots,
in öffentlichen Logs oder in einer gemeinsam genutzten Konfigurationsdatei
weitergeben. Der optionale Actions-Token ist an das Repository gebunden; die ältere Upload-Funktion bleibt unverändert.
Nur dieses saubere Quellcodearchiv verteilen, nicht den persönlichen
AppData-Ordner.

Beim Schließen des Entwicklermodus läuft ein gestarteter Workflow auf GitHub
weiter. Bei 204-Antworten ohne Run-ID oder einem Verbindungsfehler beim Start
GitHub direkt prüfen, bevor ein weiterer Start versucht wird.

## Neue Einstellungen in 2.8.0

- **Einstellungen merken** speichert Repository, Branch/Tag und die ausgewählte Workflow-ID im privaten Benutzerprofil; JSON-Eingaben und Token werden nicht in dieser Datei gespeichert.
- **Token sicher speichern** bestätigt die Ablage für das aktuelle Repository in der Windows-Anmeldeinformationsverwaltung. **Token laden** und **Token entfernen** beziehen sich nur auf dieses Repository.
- Bei einer Änderung des Repository-Felds wird der bisher eingegebene Token geleert.
- Unter Linux bleibt die manuelle Token-Eingabe verfügbar; die sichere Token-Speicherung ist in diesem Release nur für Windows implementiert.

## Änderungen gegenüber der ersten GitHub-Actions-Version

- `github_actions_dialog.py`: öffentlicher Standarddialog mit Download,
  öffentlichem Status und bewusstem Wechsel zum Entwicklermodus;
  keine automatische Übernahme des früher gespeicherten Upload-Tokens.
- `github_actions_service.py`: getrennte öffentliche Lese- und
  authentifizierte Entwickler-Schnittstellen. Öffentliche HTTP-Anfragen
  sind ausschließlich GET-Anfragen ohne Authorization, auch wenn auf
  dem Rechner Token-Umgebungsvariablen gesetzt sind.
- `tests/test_github_actions.py`: zusätzliche Tests der öffentlichen
  Schnittstelle, der Zugriffstrennung und der Fehlerbehandlung.
- `gui.py`: der zuvor hinzugefügte GitHub-Actions-Button bleibt unverändert.
  Lokale Build-Funktion, Download-Logik, CLI und Upload-Funktionen
  sind unverändert.

Keine automatische Ausführung, kein neuer Server und keine neue
Python-Abhängigkeit. Die bestehende Remote-YAML wird nicht geändert.
Aktualisierungen werden weiterhin durch die bereits eingerichteten
Workflow-Auslöser oder autorisierte Entwickler veröffentlicht.

## Tests

```sh
python -m unittest discover -s tests -v
```

27 Offline-Tests erfolgreich, einschließlich eines simulierten lokalen
Builds; Python-Syntaxprüfung für alle 109 Python-Dateien erfolgreich.
Die neue Oberfläche wurde nicht live unter Windows gerendert, weil
PyQt6 in der Prüfmaschine nicht installiert ist. Es wurde kein echter
Remote-Workflow gestartet. Bitte auf Windows testen, bevor die Version
öffentlich verteilt wird.

Offizielle API-Dokumentation:
https://docs.github.com/en/rest/actions/workflow-runs
https://docs.github.com/en/rest/actions/workflows

## 2.8.1: Fork-Synchronisierung für den Projektinhaber

Im Entwicklermodus `speedy005/oscam-emu-new` und Branch `master`
wählen. Den eigenen Actions-Token laden/eintragen und **Workflows laden**.
Nur wenn GitHub über die authentifizierte Identitätsabfrage den Login
`speedy005` bestätigt, werden zwei weitere Buttons eingeblendet:

- **Upstream-Änderungen prüfen**: öffnet den Vergleich auf GitHub.
  Basis: `speedy005/oscam-emu-new:master`; Vergleich:
  `MOHAMED19OS/oscam-emu:master`. Insbesondere Änderungen an
  `.github/workflows` vor dem Merge kontrollieren.
- **Sync fork auf GitHub öffnen**: öffnet den Fork auf Branch `master`.
  Mit dem berechtigten Konto im Browser anmelden und den GitHub-Dialog
  manuell bestätigen. Bei Konflikten abbrechen und keine eigenen Commits
  verwerfen. Ein normales Merge kann auch geschützte Workflow-Dateien ändern.

Die Anwendung prüft die Identität erneut vor beiden Browseraktionen.
Token-, Repository- oder Branch-Wechsel blenden die Buttons wieder aus;
Workflows erneut laden. Der öffentliche Modus bleibt unverändert.
Keine automatische Synchronisierung, keine zusätzlichen Schreibrechte,
kein Token in Browser-URLs. Die UI-Sichtbarkeit ersetzt nicht die
GitHub-Zugriffskontrolle; die Browser-Anmeldung ist separat.

## 2.8.2: Upstream-Status im Entwicklermodus

Nach der Inhaberprüfung über **Workflows laden** stehen drei kurze Buttons bereit:

- **Upstream prüfen:** liest den öffentlichen Commit-Vergleich direkt in den
  Dialog, ohne einen Browser zu öffnen. Neue Upstream-Commits und eigene
  Fork-Commits werden getrennt angezeigt. Die Basis ist dein Fork, die
  Vergleichsseite sein Upstream. Ein übereinstimmender Commit-Stand ist
  keine Garantie für konfliktfreie nächste Synchronisierungen.
- **Vergleich öffnen:** öffnet auf ausdrückliche Bestätigung die
  GitHub-Vergleichsseite in dieser Richtung.
- **Sync Fork:** öffnet nach Bestätigung den Fork; der eigentliche Merge
  muss manuell auf GitHub bestätigt werden.

Die Identität wird vor jeder Aktion erneut geprüft. Die öffentliche
Statusabfrage wird ohne Authorization-Header ausgeführt und benötigt
keine zusätzlichen Token-Berechtigungen. Bei API-Fehler, Ratenlimit,
unerwartetem Fork-Elternrepository oder unbekanntem Status werden keine
Nullwerte erfunden. Die Anzeige lässt sich erneut prüfen; nach einem
Repository-/Token-/Branchwechsel werden alte Zahlen entfernt. Bei
Öffnen der Sync-Seite wird die alte Statusanzeige zurückgesetzt.

Die Anzeige ist eine Momentaufnahme. Vor einem Merge immer die
Änderungen an eigenen Dateien und insbesondere .github/workflows prüfen.
Bei Konflikten keine eigenen Commits verwerfen. Keine automatische
Synchronisierung und keine neuen Remote-Schreibzugriffe.
