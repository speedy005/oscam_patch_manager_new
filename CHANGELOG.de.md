# OSCam Patch-Manager 3.4.5

- Die Beschriftungen im Hauptmenü bleiben einzeilig. Tastenhöhe und Schriftgröße sind je Skalierungsstufe einheitlich. Musik startet nur bei ausdrücklich gespeicherter Aktivierung. Ältere Sitzungen überschreiben die Entscheidung beim Beenden nicht mehr. Danke an Kurtaran für den Hinweis.
- Der öffentliche GitHub-Modus zeigt die OSCam-Revision und die veröffentlichten Patchrevisionen für EMU 802 und 803 getrennt an. „Status prüfen“ unterscheidet fehlgeschlagene Workflows von ausstehenden Sicherheitsfreigaben.
- Auf Anregung von Kurtaran speichert der Musikplayer Titel, Position, Lautstärke und Ein/Aus-Status. War er eingeschaltet, setzt er die Wiedergabe nach Neustart oder Update an der gespeicherten Stelle fort. „Alle Programm-Soundeffekte deaktivieren“ schaltet die Effekte unabhängig von der Musik stumm.
- „Patch Online laden“ bietet zusätzlich MOHAMED19OS/oscam-emu-patch als externe Quelle. Die Anzeige trennt Herkunft, Revision, EMU und SHA-256. Nur manuelles Speichern, keine automatische Anwendung oder Freigabe durch speedy005.

---

# OSCam Patch-Manager 3.4.4

- Im Multi-Architektur-Builder lassen sich Toolchains einzeln auswählen. Geprüfte Downloads werden wiederverwendet. Bei Rückstand von speedy OSCam Git blinkt der Status orange und zeigt beide Revisionen. Sobald die Quellen übereinstimmen, blinkt der grüne Status wieder im Takt der Baufrage. Die Höhe der Schaltflächen bleibt beim Wechsel der Aktionsfarbe gleich. Streamboard und GitHub werden getrennt angezeigt. Danke an Kurtaran für den Hinweis.
- GitHub Control Center bündelt die private Revisionsprüfung und bestätigte Workflow-Starts. Die Systemkonsole zeigt Schritte, Links und verfügbare Jobprotokolle. Der separate Button „Patch-Automatik“ entfällt.

---

# OSCam Patch-Manager 3.4.3

- OSCam-Konfiguration und Reader zeilenweise prüfen, CAMs lesend diagnostizieren und mit Multi-Box Sync jedes Ziel samt aktivem Slot einzeln bestätigen. Auto-Diff zeigt lokale Git-Änderungen vor dem Speichern als neuer Patch. Danke an Del Piero für die Ideen aus Version 1.8.

---

# OSCam Patch-Manager 3.4.2

- Die Schaltflächen im Hauptmenü sind so hoch wie „Patch erstellen“. Bei 50–200 % passen sich Schrift, Symbole und Abstände an. Die Überschrift der Live-Konsole steht etwas höher.

---

# OSCam Patch-Manager 3.4.1

- Abbrechen schließt den Splashscreen, stoppt den Ton sofort und öffnet die Hauptoberfläche auch nach einem Update genau einmal.
- Die Schaltflächen für Patch-Erstellung und Werkzeuge nutzen die ganze Zeile. Abstände und Höhen richten sich nach Skalierung, Symbolen und Beschriftung.

---

# OSCam Patch-Manager 3.4.0

- CAM, Startskript und verschlüsselte Konfigurationen werden pro Receiver und geprüftem Slot im Programmordner gesichert. Nach einem Austausch wird der vorherige Dienstzustand wiederhergestellt. Bei unklarem Rückweg bleibt das Journal erhalten.
- S3, S4 und NCam verwenden oscam-emu.patch für EMU 802 und 803. Der bisherige Patch bleibt als datierte .bak-Datei erhalten.
- Der Splash-Ton endet beim Abbrechen und beim regulären Übergang.

---

# OSCam Patch-Manager 3.3.9

- Beim Wechsel von 3.3.8 den geprüften Updater aus 3.3.9 separat starten. Der alte Update-Knopf kann an Installer-Sicherungen scheitern und die bisherige backup.zip ersetzen.
- Mit Delpiero: Übersicht für Receiver, Multiboot und CAM, anonyme Diagnose, Sicherungsverlauf, Speicherübersicht und lokaler WebIf-CSS-Designer.
- Beim Ausschalten stoppt die Musik sofort. Player und Hauptfenster zeigen dieselbe Titelauswahl.
- Die Updatesicherung lässt die Installer-Sicherungen unangetastet und bewahrt das vorherige Sicherungsarchiv auf.

---

# OSCam Patch-Manager 3.3.8

- Neustarts übernehmen die Startargumente zuverlässiger. Beim Profilwechsel werden Reiter und Port wiederhergestellt. Ein gesperrter Schlüsselbund löst keine Suche nach alten Anmeldedaten aus. Vor der CAM-Wiederherstellung wird der Dienststatus vor und nach der Sicherung geprüft.
- Die Fensterposition wird bei DPI-Wechseln korrigiert. Der CFG-Vergleich berücksichtigt weitere Dateiköpfe. Uploads werden nur bei passendem Ziel und Commit bestätigt.
- OSCam- und Patchrevision werden für EMU 802 und 803 getrennt angezeigt. Bei Abweichungen lässt sich die geprüfte Basis des veröffentlichten Patches bestätigen.

---

# OSCam Patch-Manager 3.3.7

- „Abbrechen“ im Startbildschirm beendet den Start, ohne das Hauptfenster zu öffnen.
- CAM-Rollout mit Dateivergleich, Sicherung und Wiederherstellung. Git-Sync zeigt den bestätigten Spiegelstand und die EMU-Folgestatus an. Die Soundwiedergabe und die Update-Fenster wurden überarbeitet.
- Danke an Delpiero für den CAM-Rollout-Prototyp und die Ideen für nummerierte Schritte, einen lokalen Arbeitsbereich und einen integrierten Startskript-Editor.

# OSCam Patch-Manager 3.3.6

- Kompaktere Updatefenster mit begrenzter Startgröße und hervorgehobener Überschrift.
- Der Builder speichert die Fenstergröße. Bei Installation oder Build kann er einen fehlenden Arbeitsordner nach Bestätigung anlegen. Ohne Pfadangabe schlägt er OSCam-Builder im persönlichen Ordner vor.
- Die CAM-Verwaltung zeigt SSH-Schlüsselkonflikte mit erwartetem und empfangenem Fingerabdruck im scrollbaren Statusbereich. Die Verbindung bleibt gesperrt.
- Nach dem Start wird der Audioausgang erneut geprüft. Beim Schließen über das Fenster und beim Update-Neustart erhält der Schlusston Zeit zum Abspielen.
- Auf Kurtarans Hinweis steht der Multi-Architektur-Builder in den Custom Build Tools jetzt ganz oben. Vielen Dank für das Feedback!
- Die Receiver-Zentrale unterstützt getrennte Multiboot-Profile. Über „Multiboot-Image hinzufügen“ erhält jedes Image eigene WebIf- und CAM-Einstellungen, Ports, Dienste und Pfade. SSH und SFTP erfordern je Image und Port den direkt am Receiver geprüften SHA256-Fingerabdruck. Logins können separat im Systemschlüsselbund gespeichert, geladen und gelöscht werden. FTP überträgt unverschlüsselt.
- Das aktive Image wird manuell ausgewählt. Für Image-Schlüssel und gespeicherte Logins ist ein entsperrter Systemschlüsselbund erforderlich. Unter Linux wird unter anderem Secret Service unterstützt. Beim Wechsel der Verbindung werden die Passwortfelder geleert.
- Im Basisprofil lassen sich geänderte SSH- und SFTP-Fingerabdrücke in einem Dialog vergleichen. Es erfolgt keine automatische Übernahme.
- Die Schaltfläche „EMU 802/803 hochladen“ ist ausgeblendet. Interne Funktionen und Schnittstellen bleiben erhalten.
- Die CAM-Suche erkennt systemd, init.d und laufende OSCam- und NCam-Prozesse auch bei dynamischen Pfaden. Eigene Skriptordner und manuelle Auswahl bleiben möglich. Die SFTP-Suche behandelt Zeitüberschreitungen. Die Statusprüfung liest den tatsächlichen Programmpfad.
- Das CAM-Fenster ist kompakter. Im Windows-Hörtest von 3.3.5 auf 3.3.6 waren Klicks und Soundeffekte nach dem automatischen Neustart sowie der Abschlusston beim Beenden hörbar.
- Bei erkannten nativen Diensten prüft die CAM-Steuerung Prozesszuordnung und PID-Datei, warnt vor killall und kontrolliert den Wiederanlauf. Gleichnamige Prozesse können betroffen sein. Bei abweichendem Verzeichniseigentümer ist einmaliges oder widerrufbares Vertrauen je Profil und Dienst möglich. Der Eigentümer könnte das Programm trotz Prüfung austauschen.
- Die CAM-Verwaltung zeigt erkannte Programme mit ihrem Prozessstatus an. Skript-, Programm- und Konfigurationspfade lassen sich per SFTP auswählen und je Image speichern. Mehrdeutige Konfigurationen erfordern eine Auswahl. Unsichere Skripte bleiben von der Steuerung ausgeschlossen.
- Beim Beenden und beim Update-Neustart speichert der Player die Position und gibt Musikdatei und Audioausgabe frei. Die Lautstärke bleibt erhalten.
- Auf Kurtarans Hinweis warnt der Multi-Architektur-Builder vor doppelten CFG-/EMU-Patches und widersprüchlichen Parametern für statische Bibliotheken. Er ändert nichts automatisch. Unter Windows verhindert eine reine Änderung der Zugriffszeit nicht mehr das Aufräumen alter Patch-Sicherungen.

---

# OSCam Patch-Manager 3.3.5

- Updatefenster mit übersichtlicher Versionsanzeige, Fortschritt und Installationsprotokoll.
- Systemzentrale und Receiver-Zentrale mit neuen Symbolen, anpassbaren Dialogen und übersetzten Namen in acht Sprachen.
- Der Builder passt die Spalten an die Fensterbreite an. Die Anleitung öffnet sich per Schaltfläche oder F1.
- Klicks und weitere Effekte prüfen nach dem Start und beim Gerätewechsel den Audioausgang erneut. Kurze Verzögerungen nach dem Update werden abgefangen.
- Bei automatischer Auswahl nutzt der Startbildschirm für „Impact“ ersatzweise chord.wav.

---

# OSCam Patch-Manager 3.3.4

- Danke an Kurtaran für das Feedback zur Fenstergröße. Updatebestätigung und Installationsprotokoll nutzen beim Öffnen und Monitorwechsel bis zu 75 % der verfügbaren Breite und 84 % der Höhe. Beide Fenster bleiben anpassbar.
- Unter System-Werkzeuge → Custom Build Tools öffnet sich der eigenständig entwickelte Multi-Architektur-Builder. Danke an Delpiero für die Inspiration. Die Credits nennen ihn jetzt auch beim Builder.
- Der Builder merkt sich Arbeits-, Quell- und Toolchain-Ordner, prüft Compiler und erkennt OSCam- und EMU-Versionen im gewählten Quellcode. Die bestehende Verknüpfung zum EMU-Repository bleibt erhalten. Der Builder wendet keine Patches automatisch an.
- ARM, Mipsel und SH4 lassen sich statisch oder dynamisch einzeln oder in einem Durchgang bauen. GigaBlue ist ein zusätzliches dynamisches Profil. Live-Protokoll, Fortschritt, Abbruch, Prüfung der Binärdateien und ZIP-Export stehen unter Linux und unter Windows mit WSL zur Verfügung.
- SDKs werden nach Bestätigung separat geladen und mit SHA-256 geprüft. Der Builder warnt vor veralteten OpenSSL-Versionen. Nur vertrauenswürdige Quellen und Werkzeuge verwenden.
- Die Oberfläche unterstützt acht Sprachen und 85 Designs. Die Builder-Schaltflächen, Tooltips und Meldungen sind lokalisiert. Externe Werkzeuge geben ihre Originalmeldungen aus.
- SSH und SFTP brechen bei einem Konflikt zwischen dem bestätigten Sitzungsschlüssel und dem gespeicherten Hostschlüssel vor der Anmeldung ab.

---

# OSCam Patch-Manager 3.3.3

Custom Build Tools ermöglichen die Wahl des Arbeitsordners, das Kopieren von Dateien und bestätigte Skriptstarts mit Live-Protokoll. Drei CAM-Tabs, größerer Editor, Dateiauswahl und Verbindungsdiagnose. Unbekannte SSH-Fingerabdrücke vor der Sitzungsfreigabe unabhängig prüfen. Installationsmeldungen erscheinen im Updatefenster. Die Patch-Schaltflächen überlappen beim Design- und Sprachwechsel nicht mehr.

---

# OSCam Patch-Manager 3.3.2

Größere, skalierbare System-Werkzeuge und größerer Config-Editor. CAM-Verwaltung im aktiven Design. Anmeldetests für FTP, FTPS, SFTP und SSH. Auto Backup speichert ohne Unterordner in Auto-Backup im Programmverzeichnis, mit Zeitstempel und direktem Ordnerzugriff. Sichtbare HTML-Formatierung in der Konsole korrigiert. Separater SSH-Passworttest mit strenger Hostschlüsselprüfung. systemd-Dienste und init.d-Skripte erkennen, Auswahl oder eigenen Skriptpfad im Profil speichern und den tatsächlichen Prozessstatus prüfen. Vorhandene Konfigurationen auswählen. Beim Schließen speichern, verwerfen oder abbrechen. Automatische Sicherung und Schreibprüfung ohne CAM-Neustart. System-Werkzeuge → Emu Patch-Ordner öffnen (portable/output/). Hinweise zu den Freigaben für Addon-Integration und Ordner-Upload aktualisiert.

---

# OSCam Patch-Manager 3.3.1

Receiver-Profile und Config-Editor über FTP/FTPS/SFTP mit verschlüsselter Sicherung und Rollback. SSH-Steuerung eines einzelnen CAM-Dienstes über systemd oder init.d. System-Werkzeuge mit Style-Mix, Auto Backup und System Cleaner mit Quarantäne.

---

# OSCam Patch-Manager 3.3.0

Getrennte EMU-Dateien mit Zielprüfung und Sicherung vor dem Ersetzen. oscam-emu-802.patch / oscam-emu-803.patch

EMU 803 · https://github.com/speedy005/oscam-emu-803.git

Die Funktionen des Entwicklungsstands 3.2.10 sind in 3.3.0 enthalten. Die türkischen Texte der Update-Schaltfläche und der Oberflächenskalierung wurden korrigiert. Das UPDATE gilt für 3.2.9.

---

# OSCam Patch-Manager 3.2.10

„Patch erneuern“ bietet wieder die vier lokalen Verfahren für EMU 802 und 803. Die klassische 803-Auswahl verwendet bei voreingestelltem 802-Repository das passende 803-Ziel. Festgelegte Revisionen und individuelle Branches werden nicht auf andere Quellen übertragen. Die Versionsprüfung bleibt aktiv.

---

# OSCam Patch-Manager 3.2.9

Klassische Erstellung und GitHub-Vergleich bieten jeweils EMU 802 und 803. Die Zielversion wird vor dem Export geprüft. Größeres Updatefenster mit Balken, Prozentwert und Live-Protokoll. Nach erfolgreicher Installation kann der Neustart bestätigt oder abgelehnt werden.

Die neuen Bedienelemente, Fortschrittsmeldungen, Versionsfehler und das Installationsprotokoll stehen in allen acht Sprachen zur Verfügung.

Der Updatebalken verwendet eine kontrastreiche Farbe des gewählten Designs. Bei der Updateprüfung zum Start erscheint die tatsächliche Fehlerursache genau einmal.

---

# OSCam Patch-Manager 3.2.8

Logvorschau und Live-Status haben getrennte Kopierfunktionen. Die Logzähler bleiben beim Live-Check und beim Tabwechsel erhalten. Rohtext lässt sich weder kopieren noch ausschneiden. Die Receiver-Werkzeuge speichern Fenstergröße und Position. Unter Windows liegen Profilsicherungen in Receiver-Sicherungen in der Projektzentrale auf D:.

---

# OSCam Patch-Manager 3.2.7

Receiver-Werkzeuge steht direkt vor Patch auswählen. Anonymisierten Status abrufen und kopieren übernimmt OSCam-Zähler ohne Namen, Adressen oder Sender. HTTPS unterstützt Digest und auf Anforderung Basic. TLS-Fehler, HTTP 401 und HTTP 403 haben eigene Meldungen. Beim Speichern des Profils bleibt die aktuelle Anmeldung im Arbeitsspeicher. Lokale HTTP-Anmeldung und die Abfrage alle 30 Sekunden erfordern eine ausdrückliche Bestätigung für den gewählten Receiver. HTTPS bevorzugen.

Der Live-Check verarbeitet OSCam-Statusmeldungen mit abschließendem CDATA-Logblock und verwirft dessen Inhalt. Die Diagnose zeigt API-Pfad, HTTP-Code, Medientyp und Prüfschritt. XML-OK bestätigt die Verarbeitung. Nur anonyme Zähler lassen sich kopieren. HTTP bleibt auch mit Digest unverschlüsselt. Nur im vertrauten lokalen Netz verwenden.

# OSCam Patch-Manager 3.2.6

Herzlichen Dank an Delpiero für seine Ideen und die neuen Funktionen, die er mit seiner Mod-Version beigesteuert hat!

- Receiverprofile verwalten, das WebIf im Browser öffnen und Clients und Reader live prüfen. Auf Wunsch speichert der Systemtresor die Zugangsdaten.
- Die Logvorschau zeigt nur Ereignistypen und Häufigkeiten. Vor Änderungen werden Profile gesichert. Der Cleaner verschiebt alte temporäre Dateien in Quarantäne.
- Der Generator erstellt eine lokale oscam.conf. Der Build-Ordner lässt sich direkt öffnen.
- Neu sind die Wochentagsanzeige, Style-Mix, vier Delpiero-Designs und Speedy005 Neon Green. Eigene Banner lassen sich vorab ansehen, speichern und auf das Original zurücksetzen.


---

# OSCam Patch-Manager 3.2.5

- Nach erfolgreicher Prüfung bleibt nur die letzte automatische Patch-Sicherung erhalten. Vor dem Entfernen älterer automatischer Sicherungen prüft das Programm SHA-256 und liest den neuen Patch zurück. Der InfoScreen zeigt Pfade, Bereinigungen und ZIP-Prüfungen.

# OSCam Patch-Manager 3.2.4

- Der Installer prüft den Quellcommit und den Git-Baum dieser Version. Das signierte Installer-ZIP enthält die geprüften Quellen. Für Python-Abhängigkeiten gelten weiterhin feste Hashwerte.
- Bei Linux-Neuinstallationen erhält der Statusordner von Anfang an private Zugriffsrechte. Vor dem Signieren werden Neuinstallationen unter Linux und Windows getestet.

# OSCam Patch-Manager 3.2.3

- Der InfoScreen zentriert Begrüßung, Copyright, Kopfzeile, Statistiken und Fortschritt unabhängig vom vorherigen Eintrag. Systeminformationen behalten ihre ursprüngliche Formatierung. Normale Protokollzeilen bleiben linksbündig.

# OSCam Patch-Manager 3.2.2

- Der frei skalierbare Update-Dialog öffnet sich zentriert mit 800 × 600 logischen Pixeln, sofern genügend Platz vorhanden ist. Das Änderungsprotokoll lässt sich separat scrollen. Die Aktionsschaltflächen bleiben sichtbar.
- Lange Beschriftungen und Schaltflächen haben im Build-Protokollverlauf, im Patch Doctor, im Musikplayer und in den Starteinstellungen mehr Platz.

# OSCam Patch-Manager 3.2.1

- Der InfoScreen zeigt auch Fortschritte, Warnungen und Ergebnisse aus Dialogen. Prüfungen behalten den Verlauf. Zum Nachlesen nach oben scrollen und für die automatische Anzeige neuer Einträge ans Ende zurückkehren. Erkannte Zugangsdaten werden maskiert. Die Schrift folgt der Oberflächenskalierung.
- Das Hauptfenster startet maximiert. Über „Wiederherstellen“ lässt es sich frei skalieren. F11 wechselt zwischen Vollbild und dem vorherigen Fensterzustand.

# OSCam Patch-Manager 3.2.0

- Hauptfenster, Patch-Vergleich, Musikplayer und Dialoge lassen sich verkleinern. Scrollleisten halten die Bedienelemente bei hoher DPI-Skalierung erreichbar. Hauptfenster, Patch-Vergleich und Musikplayer merken sich Größe und Position. F11 schaltet das Hauptfenster in den Vollbildmodus und zurück.

---

# OSCam Patch-Manager 3.1.9

- Die Copyright-Zeile bleibt auch nach einer [MUSIC]-Meldung zentriert.
- Ein Skalierungswechsel unterbricht das dreimalige synchrone Blinken nicht mehr. Die Revision blinkt auch bei ausgeblendetem Banner. Bei bestätigter aktueller Revision bleibt die Nummer danach rot und der Status grün und fett.

---

# OSCam Patch-Manager 3.1.8

- Die Live-Konsole skaliert einfachen Text, HTML und RichText einheitlich mit der Oberfläche. Farben, Fettschrift und Symbole bleiben erhalten.
- Das Banner „Was bauen wir heute?“ scrollt mit dem Fortschrittsbalken und lässt sich im Skalierungsdialog ausblenden. Die Revision blinkt auch bei ausgeblendetem Banner.

---

# OSCam Patch-Manager 3.1.7

- Für EMU 802/803 lassen sich gespeicherte Repositorys mit Ziel-Branch auswählen. GitHub-Berechtigungen und Branch-Schutz können auf Wunsch geprüft werden. Uploads bleiben gesperrt.
- Beide Patch-Methoden vermeiden doppelte Töne und beachten die Stummschaltung. Dialogabbruch und ein Vergleich ohne Unterschiede haben eigene Signale. Die Original-WAV-Dateien bleiben erhalten.
- Die Skalierung von 50 bis 200 % erfasst auch vorhandenen und neuen RichText in der Konsole, Revisionsanzeigen und adaptive Dialoge. Auf kleinen Bildschirmen sind Button-Texte besser lesbar und die Zeilenhöhen und Abstände gleichmäßiger.

---

# OSCam Patch-Manager 3.1.6

- Die Skalierung reicht jetzt von 50 bis 200 %. Die Automatik berücksichtigt die verfügbare Fläche, die logische DPI und Zeilenumbrüche. Dialoge und Schaltflächen passen sich auf kleinen Bildschirmen an die übersetzten Texte an. Gespeicherte Werte bleiben erhalten.
- Die Systemüberwachung prüft speedy OSCam Emu New direkt nach speedy OSCam Emu.
- Toneffekte beachten Stummschaltung und Lautstärke. Patch- und Update-Vorgänge melden ihr Ergebnis ohne doppelte Signale. Der Soundtest ist in allen sechs Sprachen verfügbar.
- Patch-Aktionen verwenden die Original-WAV-Dateien auch ohne GUI. Bei Stummschaltung bleibt die Ersatzwiedergabe aus. Der automatische Systemcheck beginnt ohne zusätzlichen Startton.

---

# OSCam Patch-Manager 3.1.5

- Ein einzelner fehlgeschlagener Test meldet das Netzwerk nicht mehr pauschal als offline. Zeitüberschreitung, fehlendes Git, verweigerter Zugriff und unbestätigte Ergebnisse werden unterschieden.
- Ein leerer Patch-Autor erscheint als „Nicht festgelegt“. Beide direkten Methoden verwenden dann „unknown“ im Header. Gespeicherte Namen bleiben erhalten.
- Das Protokoll kennzeichnet die gewählte Methode. Beide Dialoge zeigen die verfügbaren Varianten. „Patch-Status“ zeigt nur den letzten Stand und erzeugt keine Datei.
- Die klassische Methode vergleicht die vollständigen ausgewählten Commits. Der GitHub-Vergleich verwendet zwei feste master-Zweige und schließt .github, .gitlab und emu aus.

---

# OSCam Patch-Manager 3.1.4

- Nach dreimaligem synchronem Blinken bleibt die bestätigte Revisionsnummer rot und die Statusmeldung grün. Die gesamte Zeile ist fett.
- Die Dateiinformationen sind fett und farblich hervorgehoben. Die Dateigröße wird in KiB mit zwei Nachkommastellen angezeigt.

---

# OSCam Patch-Manager 3.1.3

- Die Revisionsprüfung läuft weiterhin im Hintergrund. Das Protokoll zeigt das erste Ergebnis und danach nur Änderungen des Status oder der Revision.
- Nach dem Erstellen oder Herunterladen eines Patches und nach der ZIP-Erstellung zeigt die Konsole die OSCam-Emu-Revision, die genaue Dateigröße in Byte, den Dateinamen und den vollständigen Speicherort farbig an.

---

# OSCam Patch-Manager 3.1.2

- Die Konsolenbuttons nutzen die verfügbare Zeilenbreite mit gleichmäßigen Abständen. Ordner- und Repository-Buttons stehen in vier gleich breiten Spalten. Die Breiten berücksichtigen die übersetzten Beschriftungen und die GUI-Skalierung.
- Die bestätigte OSCam-Revision erscheint in Konsole und Statusanzeige grün. Sie blinkt dreimal rot im Takt mit „Was bauen wir heute?“ und bleibt anschließend grün. Ein gemeinsamer Timer steuert alle drei Anzeigen.
- Portable Pfade und gespeicherte Ziele für S3, S3-Speedy, NCam Bonecrew und S4 werden bei Dateioperationen berücksichtigt. Die Bereinigung entfernt nur Patch und ZIP. Git-Wechsel prüfen lokale Änderungen. Kopieren und Archivieren prüfen die gewählten Commits.

---

# OSCam Patch-Manager 3.1.1

- Nach einem Update wartet die neue Oberfläche auf das Ende des alten Prozesses. Vollbild, gespeicherte Skalierung, Schriften und Button-Größen werden wie beim manuellen Start eingerichtet.
- Arbeitsordner, Ausgaben und Patch-Sicherungen liegen standardmäßig unter `portable/workspaces`, `portable/output` und `portable/backups` im Programmordner. Relative Einstellungen beziehen sich auf den Programmordner. Bestehende Daten und Zugangsdaten bleiben an ihrem bisherigen Ort.
- Die Revision und „Was bauen wir heute?“ blinken dreimal synchron mit einem gemeinsamen Timer. Nach jeder roten Phase wird nur eine bestätigte aktuelle Revision grün. Bei fehlendem Vergleich bleibt die Online-Revision orange.

---

# OSCam Patch-Manager 3.1.0

- Stimmen die geprüften Commits von Streamboard und speedy OSCam Git überein, zeigt die Anwendung die aktuelle OSCam-Revision grün an. Der lokale Stand wird separat angezeigt.
- Ist Streamboard nicht erreichbar, erscheint die geprüfte Online-Revision von speedy OSCam Git mit dem Hinweis „Streamboard-Vergleich nicht verfügbar“. Nur zwei unterschiedliche geprüfte Commits lösen die Synchronisationswarnung aus.
- Die Revision und „Was bauen wir heute?“ blinken in allen sechs Sprachen dreimal synchron.
- Beide Erstellungsmethoden speichern `oscam-emu.patch` im Datenordner der Anwendung. Vor dem Überschreiben einer abweichenden Datei wird im selben Ordner eine Sicherung erstellt und geprüft. Patch-Header, Revisionsangaben und Prüfungen bleiben unverändert.
- Die Dialoge „Patch erstellen“ und „Patch erneuern“ erklären die verfügbaren Aktionen in allen sechs Sprachen. Die Schaltflächen passen sich der Schriftgröße und der Textlänge an.

---

# OSCam Patch-Manager 3.0.9

- Die voreingestellte Mindestdauer des Splashscreens wurde von 22 auf 2 Sekunden verkürzt. Alle erforderlichen Startprüfungen laufen weiterhin vollständig durch.
- SpeedyNitro wurde vollständig entfernt.
- Das Speedy OSCam Build Tool wurde entfernt.
- Die Bereinigung entfernt alte Programmdateien nur bei übereinstimmender SHA-256-Prüfsumme. Eigene Dateien, geänderte Dateien und symbolische Links bleiben erhalten.
- Alle 201 automatisierten Tests wurden bestanden.

---

# OSCam Patch-Manager 3.0.8

- Beim Öffnen der Beenden-Abfrage startet kein wandernder Aufgabenbalken mehr. Die bestehende Abschlussanimation beginnt erst nach Bestätigung und Abschluss der Hintergrundaufgaben.
- Der Skalierungsregler ist größer und kontrastreicher: Prozentanzeige beim Ziehen, Vorschau beim Loslassen, eigene Rücksetzzeile und unveränderte Speicher-/Abbruchfunktion.

---

# OSCam Patch-Manager 3.0.7

- Mehr vertikaler Abstand zwischen der Überschrift „PATCH / ERSTELLEN“ und der ersten Button-Reihe. Die Anordnung der Buttons bleibt unverändert.

---

# OSCam Patch-Manager 3.0.6

- Die beiden normalen Qt-Soundmeldungen für revision und click erscheinen in 14 pt, farblich getrennt und zentriert unter dem Systemcheck-Abschluss; auch bei später eintreffenden Meldungen. Audiofehler bleiben im normalen Protokoll.
- Nach bestätigtem Beenden und Abschluss der Hintergrundaufgaben läuft der Regenbogenbalken sichtbar von links nach rechts, auch bei deaktiviertem Ton. Die Animation misst keine echte Aufgabenlaufzeit.

---

# OSCam Patch-Manager 3.0.5

- Die Konsolen-Werkzeugleiste passt sich der Fensterbreite an. Kontrollzentrum, Patch vergleichen, Erfolge und Hilfe bleiben zusammen; bei ausreichend Platz stehen alle neun Buttons in einer Zeile.

---

# OSCam Patch-Manager 3.0.4

- Qt-Ausnahme beim Öffnen des Programmordners und bei anderen Aktivitätsanzeigen behoben (QPainter-Import).

---

# OSCam Patch-Manager 3.0.3

- Die Copyright-Zeile und die Abschlussmeldung des Systemchecks sind explizit zentriert. Die vier normalen Qt-Audio-Ausgaben für info, login, start und success entfallen; die Töne und Fehlerdiagnosen bleiben erhalten.

---

# OSCam Patch-Manager 3.0.2

- Hilfe steht auf derselben Toolbar-Zeile direkt nach Erfolge. Alle zehn Kontrollzentrum-Modulfenster unterstützen größere Schrift, A−/A+, Standard (16 pt), eigene gespeicherte Schriftgröße und scrollbare Inhalte.

---

# OSCam Patch-Manager 3.0.1

- Das OSCam-Kontrollzentrum hat größere, skalierbare Schrift (16 pt, A−/A+, 12–24 pt), flexible Karten und gespeicherte Fenstergröße, Maximierung und Schriftgröße. Erfolge steht direkt neben Patch vergleichen; der KI-Assistent ist nicht mehr in der Oberfläche erreichbar.
- Systemcheck und Revisionsprüfung starten direkt nach der GUI-Initialisierung. Fünf bestehende Erreichbarkeitsprüfungen laufen parallel; die unverbindliche Mirror-Vorschau wird nach einer statt fünf Sekunden freigegeben. Synchrones Blinken weiterhin erst nach erfolgreicher Statusprüfung und beendetem Systemcheck.

---

# OSCam Patch-Manager 3.0.0

- Das Hilfezentrum besitzt eine größere Grundschrift (16 pt), A−/A+-Steuerung und eine Standardgröße. Fenstergröße, Maximierungszustand und Schriftgröße werden beim Schließen gespeichert und beim Öffnen wiederhergestellt. Die Größe wird an den verfügbaren Bildschirm angepasst.

---

# OSCam Patch-Manager 2.9.9

- Neues Offline-Hilfezentrum mit 12 Themen in allen sechs Sprachen, Volltextsuche und automatischer Sprachübernahme. Hilfe-Button neben Erfolge, mit aktivem Farbschema und klaren Hinweisen zu Einschränkungen.

---

# OSCam Patch-Manager 2.9.8

- Systemsounds werden über einen gemeinsamen Manager abgespielt. Windows-WAV- und lokale Linux-Audio-Fallbacks bei Ladefehlern; Soundtest über die TON-Anzeige. Die Fortschrittsanzeige bleibt unverändert.

---

# OSCam Patch-Manager 2.9.7

- Die gemeinsame Fortschrittsanzeige wird beim Anklicken sichtbar. Gebundene Aktionen melden nicht mehr automatisch 15 % oder 100 %. Tatsächliche Fortschrittsmeldungen haben Vorrang; unbekannter Fortschritt wird als Aktivität dargestellt.

---

# OSCam Patch-Manager 2.9.6

- Die Online-Revisionsprüfung startet früher. Der GitHub-Mirror wird parallel für einen gelben, ausdrücklich vorläufigen Anzeigestatus geprüft. Die vollständige Bestätigung beider Quellen bleibt erforderlich; synchrones Blinken unverändert.

---

# OSCam Patch-Manager 2.9.5

- Die Schaltfläche „Speedy OSCam Build Tool“ wurde entfernt. Die verbleibenden Schaltflächen werden im Raster automatisch angeordnet. Bestehende Sperren und Prüfvoraussetzungen bleiben unverändert.

- „Patch erneuern“ öffnet jetzt einen Auswahldialog mit Statusinformationen zur GitHub-Methode und deaktivierter klassischer Methode. Keine Patch-Erneuerung.

---

# OSCam Patch-Manager 2.9.4

- Die Pfadübersicht zeigt Konflikte zwischen aktivem Arbeitsordner und Programmordner direkt an. Beide vorhandenen Ordner lassen sich getrennt öffnen. Keine Änderung an gespeicherten Arbeits- oder Ausführungspfaden.

---

# OSCam Patch-Manager 2.9.3

- Die separate Konsolenmeldung zur lokalen Basis erscheint jetzt in 26 px, fett und orange statt 16 px. Nur Darstellung, keine Änderung der Pfade oder Revisionsprüfung.

---

# OSCam Patch-Manager 2.9.2

- Direkter Programmordner-Zugang unabhängig vom Startverzeichnis; Kontextmenüs für bestehende Ordner und Pfadübersicht. Separater Vergleich des Programmordner-HEADs mit dem letzten bestätigten Online-HEAD. Keine Umstellung der Ausführungspfade.

---

# OSCam Patch-Manager 2.9.1

- Kompakte grüne Revisionsanzeige neben Einstellungen; bestätigte Online-Revision ausdrücklich gekennzeichnet. Revisionsnummer und Starttext blinken dreimal synchron, mit roter Revisionsnummer. Farbiges Konsolenformat wiederhergestellt. Dialogschaltflächen untereinander, ohne abgeschnittene Beschriftungen.
- Neue schreibgeschützte Pfadübersicht: Programmordner und aktuell verwendete Datenpfade werden getrennt angezeigt. Keine automatische Pfadumstellung.

---

# OSCam Patch-Manager 2.9.0

- Neue lokale Git-Diagnose: Ordnerzustand und lesbarer HEAD werden getrennt von der letzten Online-Prüfung angezeigt. Die Meldung bei fehlendem Repository ist eindeutig. Kein Checkout, keine Änderung der Erstellungsmethoden.

---

# OSCam Patch-Manager 2.8.9

- Die bestehende Startanimation blinkt auch bei bestätigter Online-Basis ohne lokales Checkout. Online-Revision bleibt blau und der fehlende lokale Stand sichtbar; keine Änderung an Revisionsprüfung oder Patch-Erstellung.

---

# OSCam Patch-Manager 2.8.8

- Die Auswahl der Erstellungsmethode zeigt die zuletzt geprüfte Online-Basis und den lokalen HEAD getrennt an. Eine erneute reine Revisionsprüfung ist direkt aus dem Dialog möglich. Keine automatische Auswahl oder Änderung der Basis.

---

# OSCam Patch-Manager 2.8.7

- Bei bestätigter Online-Basis und fehlendem lokalem Checkout erscheint eine neutrale Information statt einer irreführenden Warnung. Keine Änderung der Git-Prüfungen oder lokalen Zustände.

---

# OSCam Patch-Manager 2.8.6

- Der bisherige Button EMU 802/803 hochladen öffnet eine reine Quellstand-Ansicht mit lokalem HEAD und Baum sowie den zuvor bekannten Archiv-Tags. Kein Upload, keine Branch-Änderung.

---

# OSCam Patch-Manager 2.8.5

- Der GitHub-kompatible lokale Modus speichert oscam-emu.patch jetzt im gemeinsamen Benutzerdatenordner, auf den die bestehenden Dateiwerkzeuge zugreifen. Vorhandene abweichende Dateien werden wie bisher gesichert.

---

# OSCam Patch-Manager 2.8.4

- Der GitHub-kompatible lokale Modus speichert als oscam-emu.patch; vorhandene abweichende Dateien werden vor dem Ersetzen gesichert. Die bisherige Standard-Methode bleibt unverändert.

---

# OSCam Patch-Manager 2.8.3

- Beim Klick auf „Patch erstellen“ zwischen der bisherigen Erstellung und einem GitHub-kompatiblen lokalen Vergleich wählen. Bestehender Header mit verifizierten Commit- und Baumdaten, unveränderte lokale Dateien, kein Upload und kein Workflow-Start.

---

# OSCam Patch-Manager 2.8.2

- Upstream-Status direkt im Entwicklermodus, getrennte Commit-Zähler, korrigierte Vergleichsrichtung und kürzere Buttons. Keine automatische Synchronisierung; keine zusätzlichen Token-Rechte.

---

# OSCam Patch-Manager 2.8.1

- Fork-Vergleich und Sync-fork-Browserbuttons für speedy005/oscam-emu-new:master nach authentifizierter Inhaberprüfung. Manuelle Bestätigung auf GitHub, keine zusätzlichen Schreibrechte. Signiertes Delta von 2.8.0.

---

# OSCam Patch-Manager 2.8.0

- Actions-Repository, Branch und Workflow merken; optionaler Token im Windows-Anmeldedatenspeicher; erzwungene Neuinstallation der festgeschriebenen Python-Pakete bei Reparatur; signiertes Delta von 2.7.9 und Vollpaket.

---

# OSCam Patch-Manager 2.7.9

- Wartungsrelease zum Test des signierten Updates von 2.7.8 auf 2.7.9. Keine Funktionsänderungen und kein Schlüsselwechsel.

---

# OSCam Patch-Manager 2.7.8 (2026-12-25)

- **Schlüsselwechsel:** 2.7.8 verwendet einen neuen öffentlichen Ed25519-Release-Schlüssel. Von 2.7.7 und älteren Versionen ist einmalig eine manuelle, verifizierte Installation erforderlich; die automatische Signaturprüfung bleibt unverändert aktiv.
- **GitHub Actions: öffentlicher Standardmodus.** Veröffentlichte Dateien über die vorhandene Download-Funktion abrufen und den öffentlichen Workflow-Status ohne GitHub-Konto oder Token prüfen. Öffentliche Anfragen können keine Workflows starten.
- **Optionaler Entwicklermodus.** Berechtigte Entwickler können vorhandene Workflows mit eigenem Token, Repository und Branch auswählen, ausdrücklich starten und anhand der bestätigten Run-ID überwachen. Kein Token wird mitgeliefert oder durch den Dialog gespeichert.
- Lokale Build- und Download-Funktionen sowie bestehende Upload-Funktionen bleiben unverändert. 27 Offline-Tests bestanden; die vorherige GitHub-Anbindung und der öffentliche Modus wurden vom Projektinhaber unter Windows erfolgreich ausprobiert. Version 2.7.8 wird als signierbarer Release-Kandidat vorbereitet.

---

# OSCam Patch-Manager 2.7.7 (2026-12-23)

- **Offizieller Updatepfad 2.7.4 → 2.7.7.** Der integrierte Updater installiert das Update direkt. Profile, Einstellungen und Zugangsdaten bleiben erhalten. Für Neuinstallationen ist die signierte Vollversion vorgesehen.
- **Patch erstellen** erzeugt einen Standard-Git-Patch einschließlich binärer Änderungen. Das Programm prüft die Anwendung, den exakten Zielbaum und die Möglichkeit der Rücknahme.
- Der automatische Header enthält beide Commits. Die Felder für Autor und E-Mail bleiben verfügbar. Der Patch behält seinen erzeugten Dateinamen und liegt im Hauptordner der gestarteten Programmkopie. Das Log zeigt den vollständigen Pfad.
- **Patch erneuern**, **Speedy 802** und **Speedy 803** bleiben deaktiviert. Für die Patch-Erstellung steht ausschließlich Standard zur Verfügung.

---

# OSCam Patch-Manager 2.7.6 (2026-12-23)

- Testversion für Standard-Git-Patches mit automatischem Header.

---

# OSCam Patch-Manager 2.7.4 (2026-12-21)

- Unter Windows und Linux prüft der GitHub-Upload den fertigen r12082-Patch, ohne Erweiterungen wie oscam-cccam-emu.patch erneut anzuwenden.
- Vor dem gemeinsamen Upload werden beide Branches einzeln geprüft. Standard bleibt frei von Speedy-Erweiterungen. Speedy 802 enthält keine zusätzlichen TVCAS/Conax-Änderungen, Speedy 803 behält sie. Das gewählte WebIF-Design bleibt erhalten.

---

# OSCam Patch-Manager 2.7.3 (2026-12-21)

- Unter Windows können die Anwendung und der Git-Arbeitsordner oder temporäre Klone auf verschiedenen Laufwerken liegen. Git muss weiterhin den genauen Repository-Stamm bestätigen.
- Nach Synchronisierung, Checkout, Pull oder erfolgreicher Patch-Erstellung vergleicht die Anzeige den lokalen Commit erneut mit der geprüften Quelle. Bei abweichender Historie bleibt die Warnung sichtbar.
- Die Systemüberwachung blendet Linux-Loop-Geräte und deren Partitionen aus.
- Läuft die Wartezeit für eine Dateisperre unter Windows ab, schließt das Programm den wartenden Dateideskriptor und meldet die Zeitüberschreitung. Die bestehende Sperre bleibt erhalten.
- Projektsicherungen unter Windows prüfen die ursprünglichen Dateibytes. CRLF-Zeilenenden und Binärdaten bleiben beim Abgleich von Vorschau und Archiv erhalten. Auch die Übernahme vorhandener ZIP-Dateien, Patches und Einstellungen erfolgt bytegenau.
- Editor, Patch-Prüfung, lokale Kopien und ZIP-Export verwenden auch nach einem Wechsel der EMU-Version oder des WebIF-Designs den zuletzt erzeugten Patch im Benutzerdatenordner. Der Editor schützt zwischenzeitlich ersetzte Patches vor dem Überschreiben.
- Die Auswahl wird gespeichert. Der Standard-Patch enthält nur die nötige WebIF-Formularkorrektur und keine Speedy-Extras. Eigenes CSS ist bei beiden Speedy-Varianten optional.

Standard · Originaler EMU-Stand 802 von oscam-mirror ohne lokale Erweiterungen und mit Original-CSS.

Speedy EMU 802 · Gemeinsame Erweiterungen ohne den zusätzlichen TVCAS/Conax-Emulator. Der originale Conax-Reader bleibt erhalten.

Speedy EMU 803 · Gemeinsame Erweiterungen und zusätzlicher TVCAS/Conax-Emulator.

Beide Speedy-Varianten enthalten CCcam.cfg-Import und WebIF-Editor, ECM/CW-Protokollierung, ECMBIN mit Symbol, geänderte Dateidiagnose und Mutex-Initialisierung auch ohne Stream Relay.

Nagra-Tiger-Code ist bereits im OSCam-Reader von r12081 enthalten. Die Einbindung hängt vom Build ab. Karten und Geräte wurden nicht getestet.

Bei den geprüften Speedy-Zweigen für r12081 unterscheidet sich nur EMU_VERSION. Die Kennung beeinflusst Versionsanzeige, Protokoll und Reader-Seriennummer. Zusätzliche Fehlerkorrekturen oder Kompatibilitätsvorteile sind nicht belegt.

- Bei r12082 müssen beide Git-Quellen übereinstimmen. Der Patch Manager prüft die geänderten Reader- und Testdateien, die Versionszeile und den Vorgänger, bevor er den geprüften Patch übernimmt.

Auf der passenden OSCam-Basis r12082 ließen sich alle 1001 Änderungsblöcke der fünf Patch-Kombinationen mit GNU `patch --fuzz=0` exakt anwenden. Es gab weder Zeilenversatz noch abgewiesene Blöcke. Der archivierte Patch aus 2.7.2 für r12081 passte auf r12081 exakt. Auf r12082 meldete GNU patch im Probelauf mit Standardeinstellungen `fuzz 2` in `globals.h`, weil sich die Kontextzeile `CS_VERSION` geändert hatte. Git und die strikte Prüfung lehnten den Patch ab. Erstellen Sie bei einer abweichenden Basis den Patch für den passenden Commit neu.

---

# OSCam Patch-Manager 2.7.2 (2026-12-21)

- Die OSCam-Revisionsauswahl folgt master. Gespeicherte oder eingegebene Commits außerhalb dieser Historie werden vor dem Checkout abgelehnt.
- AutoFix unterstützt den geprüften master von oscam-mirror für r12081. Für die aktualisierten Speedy-Branches emu-802 und emu-803 werden Commit, OSCam-Basis und Git-Baum exakt geprüft.

---

# OSCam Patch-Manager 2.7.1 (2026-12-21)

- AutoFix löst die vier Dateikonflikte für OSCam r12081 mit Speedy `master` (EMU 802 und 803). Bei einer abweichenden Quelle oder einem unbekannten Konflikt stoppt die Erstellung weiterhin.
- Beim Neuladen der Reader bleibt die Fehlerbehandlung von OSCam erhalten. ECMBIN wird erst nach erfolgreichem Austausch der Reader-Liste neu geladen. Das WebIF speichert die Konfiguration vor dem Neustart und schützt die Textausgabe.
- Die Windows-Startdateien verwenden CRLF, prüfen Python 3.10 bis 3.15 und reichen die Argumente weiter. Der Start funktioniert unabhängig vom Arbeitsverzeichnis. Auch in Anführungszeichen eingefügte Installationspfade werden erkannt.

---

# OSCam Patch-Manager 2.7.0 (2026-12-18)

- In den Datei- und Ordnerdialogen verwendet Qt bei passendem hicolor-Design das vorhandene PNG für das Computersymbol. So entfallen SVG-Pufferwarnungen unter WSLg.
- Der Windows-Installer nutzt kurze temporäre Pfade für Python und pip und prüft vorab, ob der Zielpfad auch für die Rücknahme ausreicht.
- Erststarter und Installer prüfen die GUI-Bibliotheken einschließlich QtMultimedia und PulseAudio unter Linux. Der Installer prüft die SHA256 der vollständigen Paketliste und die neue Laufzeit vor dem Austausch. Die CLI unterstützt zusätzlich `doctor --strict --gui`.
- Die CLI prüft mit `doctor --strict` Git ab 2.40 und beide Merge-Verfahren. Die Systemdiagnose unterscheidet armv8l von ARM64.
- Bei geprüften OSCam-Quellen für r12079 erstellen Speedy und Mirror EMU 802 und 803 ohne doppelte CCcam-Integration. Beide WebIF-Vorlagen bleiben erhalten. Unbekannte Konflikte stoppen den Build weiterhin.
- Die manuelle EMU-Auswahl prüft Quelle, Branch und Commit gemeinsam. Patch-Kopfzeilen sind sprachunabhängig. Projektsicherung und Wiederherstellung unter Windows sowie der Kontrast von Fehlermeldungen im Fortschrittsbalken wurden korrigiert.
- Die Kommandozeile (CLI) funktioniert ohne grafische Oberfläche. Im OSCam-Kontrollzentrum prüft Patch Doctor Patches anhand von Commits, Git-Objekten und SHA256, ohne Quelldateien zu ändern.
- Die Hauptoberfläche und das Kontrollzentrum passen sich der Bildschirmgröße an. Unter WSLg nutzt das Computersymbol bei passendem hicolor-Design die PNG-Variante, um SVG-Pufferwarnungen zu vermeiden.
- Unter Ubuntu 22.04 erkennt der Startcheck das Paket libxkbfile1. Git ab 2.40 mit beiden geprüften Merge-Verfahren bleibt erforderlich.
- SHA256-Abhängigkeits-Locks für Plattform und Python-Version ergänzt; Installation ist hashgebunden und auf Binärpakete beschränkt.
- Der Installer erstellt eine getrennte virtuelle Umgebung, prüft sie vor der Aktivierung, behält die bisherige Umgebung als Sicherung und kann unterbrochene Migrationen über ein persistentes Journal wiederherstellen.
- Benutzereinstellungen, Backups und Startdateien bleiben erhalten. Unsichere Symlinks, ungültige Locks, zu wenig Speicher und unsichere Rechte führen zum Abbruch.
- Beim gleichzeitigen Speichern von Einstellungen meldet die Vorschau einen Dateikonflikt und schützt bereits gespeicherte Änderungen.

---

# OSCam Patch-Manager 2.6.1 (2026-12-14)

- Beim Vorbereiten des gemeinsamen Uploads von EMU 802 und 803 bleiben die Zeilenenden der Git-Dateien auch unter Windows erhalten. Die Prüfung erkennt weiterhin Abweichungen zwischen dem Export und dem Git-Baum.
- Live Auto-Fix erkennt die bekannten Konflikte von Speedy master und Mirror master bei r12076 und r12077 unabhängig von der Sprache der Git-Meldungen. Eigene Diff-Einstellungen beeinflussen die Patch-Erstellung nicht mehr. Die 14 signierten Regeln und alle Herkunftsprüfungen bleiben unverändert.
- Unter „Systemstatus“ bleiben abgeschaltete und statische LEDs sowie das gewählte Blinkintervall nach Neustarts und Updates erhalten. Bei einem Speicherfehler kehrt der Regler zum letzten gespeicherten Wert zurück.
- Nach dem Start blinken die Revisionsanzeige und „Was bauen wir heute“ genau dreimal gemeinsam. Bei jedem Aufleuchten ertönt ein kurzer Ton. Ein Sprachwechsel wiederholt die Töne nicht.
- Startton, Lautstärke und Tonprofile bleiben auch beim Wechsel des Designs erhalten. Unter Windows setzt die Hintergrundmusik beim richtigen Titel und an der gespeicherten Position fort, auch bei älteren Pfadangaben.

---

# OSCam Patch-Manager 2.6.0 (2026-12-13)

- Die Patch-Erstellung für r12077 unterstützt speedy005/master, emu-802, emu-803 und oscam-mirror/master. EMU 802 und 803 behalten die CacheEx-Korrekturen auch mit eigenem WebIF-CSS.
- Bei unterschiedlichen Git-Ständen unterscheidet die Prüfung zwischen verzögerter Synchronisierung und verzweigter Historie. Unbestätigte Kombinationen bleiben gesperrt.
- Die Bereinigung nennt die betroffenen Dateien und Ordner, verhindert parallele Aufrufe und meldet das Ergebnis einmal. Bei abgebrochener Neuerstellung bleiben der bisherige Patch und die .alt-Sicherung erhalten.

---

# OSCam Patch-Manager 2.5.9 (2026-12-13)

- Bei der Patcherstellung und beim Anlegen des lokalen Git-Repositorys erscheint jede Protokollmeldung nur einmal.
- Die Fortschrittsanzeige verarbeitet Prozentwerte bei Git-Aktionen und Uploads korrekt.
- Beim gemeinsamen Upload von EMU 802 und 803 werden die geprüften Speedy- und Mirror-Stände von r12073 bis r12076 mit und ohne WebIF-CSS erkannt. Bereits enthaltene CCcam-Erweiterungen werden nicht erneut angewendet.

---

# OSCam Patch-Manager 2.5.8 (2026-12-13)

- Die Patcherstellung für EMU 802 und 803 unterstützt die geprüften Quellstände von speedy005/master und oscam-mirror bis r12076. Die WebIF-Änderungen für HTTP-Keep-Alive bleiben erhalten. Unbekannte Konflikte stoppen die Erstellung.
- Die EMU-Branch-Auswahl wird dem passenden Repository zugeordnet. Bei widersprüchlicher Versionsauswahl bleiben der bisherige Patch und die Sicherung erhalten.
- Der Systemcheck und das Dashboard erkennen Windows 11 zuverlässiger. Das große Protokollfenster blendet interne Layout- und Klickdiagnosen aus. Git- und Compiler-Ausgaben bleiben vollständig sichtbar.

---

# OSCam Patch-Manager 2.5.7 (2026-12-13)

- Live Auto-Fix erkennt den geprüften Stand von oscam-mirror/oscam-emu auf r12076. Drei neue Regeln lösen die Konflikte im WebIF, bei CCcam und beim ECM-Logging nur für die bestätigten Quellstände. Alle elf bisherigen Regeln bleiben erhalten. Unbekannte Konflikte stoppen die Patcherstellung.
- Die automatische Git-Prüfung erkennt neue Commits auch bei gleicher OSCam-Revision und unterscheidet DNS-, Netzwerk-, Zeitlimit- und Abruffehler.
- Die Patch-Automatik erstellt und erneuert Patches für EMU 802 und 803 auf r12076 mit oder ohne WebIF-CSS. Nach Bestätigung prüft sie im Hintergrund Anwendung, Ziel-Tree, Rücknahme und Testkompilierung.
- Das Inventar schützt 68 Funktionsdateien. Bei Konflikten, Quellwechseln oder fehlgeschlagenen Prüfungen bleiben Patch und Sicherung erhalten. Updates lassen eigene Patches und persönliche Einstellungen unverändert. Beim Start wird die LED-Einstellung nur gelesen.
- Seasonal Effects & Holiday Edition bietet acht Motive mit eigenen Grafiken und übersetzten Grüßen. Datumsautomatik, manuelle Wahl und Ausschalten werden gespeichert. Beim Patchbau pausiert die Animation.
- Kontrastreiche Protokollfarben passen sich hellen und dunklen Designs an. Standard- und Fehlerausgabe behalten Zeitstempel und Leerzeilen. Dialoge, Tooltips und Fortschritt sind in sechs Sprachen verfügbar. Git- und Compilerdiagnosen bleiben im Original.

# OSCam Patch-Manager 2.5.6 (2026-12-12)

- Startabsturz unter Windows bei eigenständigen Voll-ZIP-Installationen behoben. Ohne optionale lokale Build Station verwendet der Build-Tool-Button den mitgelieferten Starter.
- Drei Konfliktregelentwürfe decken den reproduzierten EMU-Mirror-Import von OSCam r12049 beim Merge mit r12073 ab. Sie verlangen exakte Commits, Quell-Trees, Merge-Basis, Git-Stufen und erwartete Ergebnisse.
- Der gemeldete Konflikt wurde mit dem Mirror-Master-Commit bcce1a42 exakt reproduziert. Der vollständige Konflikt-Tree und alle drei Git-Stufen stimmen überein. Andere Quellcommits werden auch bei identischen Git-Stufen abgewiesen.

# OSCam Patch-Manager 2.5.5 (2026-12-12)

- Live Auto-Fix unterstützt zwei verifizierte historische WebIF-Konfliktmuster für EMU 802 und 803. Unbekannte Konflikte brechen die Patcherstellung weiterhin ab.
- Das Konfliktprotokoll nennt Quell-URL ohne Zugangsdaten, Branch, gewählten Commit und Git-Merge-Basis.
- Die unabhängig geprüften EMU-802- und EMU-803-Branch-Stände auf r12073 lassen sich direkt auswählen. Die Herkunftsprüfung lehnt ungeprüfte Commits weiterhin ab.

# OSCam Patch-Manager 2.5.4 (2026-12-11)

- Der Patch Manager verlangt Git 2.40 oder neuer und prüft beide benötigten Merge-Verfahren. Kompatible Installationen werden automatisch ausgewählt. Falls keine vorhanden ist, bietet der Starter nach Bestätigung eine Git-Installation oder ein Update an.
- Unter Ubuntu 22.04 prüft der Starter die APT-Paketquellen vorab und erklärt die nächsten Schritte, wenn kein ausreichend neues Git verfügbar ist.

# OSCam Patch-Manager 2.5.3 (2026-12-08)

- Die Einstellungen erlauben Eingabe, Verbindungstest, Änderung und Löschung eines separaten Fine-grained Tokens für OSCam Git Sync. Verifizierte Tokens liegen ausschließlich im System-Schlüsselspeicher.
- Beim Patch-Anwenden werden Git-Objekte und Checkout getrennt. Bekannte Konflikte können über ein signiertes Regelarchiv aufgelöst werden. OSCam Git Sync ist für das verifizierte Entwicklerkonto vorgesehen.
- OSCam r12073 wird mit einer geprüften Auflösung für drei kollidierende Dateien unterstützt. Die neue Upstream-Nice-Initialisierung und die ECM-Aufzeichnung bleiben erhalten.
- Die geprüfte WebIF-Konfliktauflösung greift auch bei OSCam r12065. Sie prüft Git-Konfliktstufen, Dateimodi und den Ergebnis-Blob unabhängig von der Revisionsnummer. Bei unbekannten Konflikten bricht die Patch-Erstellung ab.

---

# OSCam Patch-Manager 2.5.2 (2026-12-08)

- Der Online-Updater verarbeitet Download, Signaturprüfung, Backup, Installation und Rollback im Hintergrund. Die GUI bleibt reaktionsfähig und zeigt den Download-Fortschritt an. Der Windows-Online-Test bestätigte den Neustart und einen kontrollierten Abbruch bei Zeitüberschreitung.

---

# OSCam Patch-Manager 2.5.1 (2026-12-08)

- Neue Dateien für Patch-Erstellung und -Anwendung (`oscam_patch_addons/oscam-r12064-webif-resolution.patch`).
- Patch-Erstellung und -Anwendung überarbeitet (`oscam_source_integration.py`, `patch_operations.py`).

---

# OSCam Patch-Manager 2.5.0 (2026-12-08)

- Die automatische Patch-Erstellung unterstützt OSCam r12064 für EMU 802 und 803. Die geprüfte WebIF-Auflösung bewahrt die Upstream-Änderungen an Reader-Speicherung, Maskierung und API-Ausgabe sowie CCcam-Import, ECM-Logging und ECMBIN.
- Ein vollständiger Streamboard-Clone hat jetzt bis zu 120 Sekunden Zeit.

---

# OSCam Patch-Manager 2.4.9 (2026-12-08)

- Die standardmäßig deaktivierte Option „WebIF-Design in Patch integrieren“ übernimmt ausgewähltes GitHub- oder lokales CSS beim Erstellen und Erneuern des regulären EMU-802-/803-Patches. Die Auswahl wird in config.json gespeichert.
- Der CSS-Austausch im Quellordner und die Auswahl von Quellordner und OSCam-/EMU-Variante wurden aus WebIF Styles entfernt.
- WebIF Styles lädt GitHub- und lokale CSS-Dateien. Receiver-Profile unterstützen FTP, FTPS und SFTP, einen geschützten Passwortspeicher, verschlüsselte Backups und die optionale Aktivierung über httpcss.
- Die Receiver-Profile lassen sich anlegen, bearbeiten, duplizieren und löschen. Die Profilanzahl wird angezeigt und das zuletzt ausgewählte Profil wird beim nächsten Start wieder geöffnet.
- Die maximierbare HTML/CSS-Vorschau zeigt Status, Reader, Services, Konfiguration und Logs für GitHub-Styles und lokale CSS-Dateien. Banner werden eingebettet. Der Vorschau-Renderer blockiert externe Zugriffe und führt kein JavaScript aus.
- Die Starter prüfen unter Windows, Linux und WSL2 Python, Git und die Programmabhängigkeiten. Fehlende Pakete werden nach Bestätigung installiert. Qt WebEngine wird passend zum Qt-Patchlevel eingerichtet.
- Signierte Updates halten die installierte Versionsdatei synchron und erhalten ausführbare Shell-Starter. Ein Rollback stellt die vorige Versionsdatei wieder her.
- Der Windows-Erststarter verwendet kürzere Pfade für die Python-Laufzeit und temporäre Paketdateien. Qt WebEngine lässt sich damit ohne Änderung der Windows-Einstellung für lange Pfade einrichten.
- Alle Programmstarter prüfen die Abhängigkeiten vor dem Öffnen der GUI, auch der direkte Python-Aufruf und der Neustart nach einem Update. Fehlerhafte Modulimporte lassen sich nach Bestätigung reparieren.
- Die Receiver-Ordnerauswahl erkennt erreichbare Standardordner für OSCam, iCAM und EMU per FTP oder SFTP. Eigene Pfade bleiben möglich. Der CSS-Upload erfordert eine Bestätigung des Zielordners.
- Receiver-Profile zeigen an, ob ein Passwort gespeichert ist. Ein leeres Passwortfeld erhält das gespeicherte Passwort. Das Fenster WebIF Styles lässt sich vergrößern und maximieren.
- Receiver-Profile und WebIF-Styles-Auswahlen werden in config.json gespeichert. Bestehende Profile werden übernommen und Passwörter bleiben im System-Schlüsselspeicher. FTP-Meldungen nennen den fehlgeschlagenen Schritt. Server ohne MLSD können LIST verwenden.
- Receiver-Verzeichnispfade mit und ohne abschließenden Schrägstrich werden akzeptiert. FTP und SFTP verwenden einheitliche Pfade für Konfiguration, Uploads und Backups.
- Live-Tests per FTP und SFTP am Receiver bestätigten CSS-Upload, verschlüsselte Backups, httpcss und bytegenaue Wiederherstellung in getrennten Testordnern. OSCam wurde dabei nicht neu gestartet.

---

# OSCam Patch-Manager 2.4.8 (2026-12-08)

- Einheitliche, kontrastreiche Icons für die Schaltflächen im Hauptfenster und in Dialogen. Die Icons skalieren mit der Oberfläche und bleiben bei hellen und dunklen Farbschemata sowie beim Überfahren mit der Maus erkennbar.

---

# OSCam Patch-Manager 2.4.7 (2026-12-07)

- Ein neuer Button vor „Skalierung“ zeigt die aktive EMU-Version. Die gespeicherte Auswahl 802 oder 803 gilt für „Patch erstellen“ und „Patch erneuern“. Standard bleibt 803. Beide Varianten enthalten die lokalen OSCam-Erweiterungen.
- „Patch nach S3 Patches“ sichert den bisherigen S3-Patch und übernimmt den zuletzt erzeugten Patch. Der Versionswechsel mit Neustarts, die Patch-Aktionen und Ziel-Trees sowie S3-Kopie und Sicherung wurden unter Windows und Linux geprüft.
- GitHub-Patchdateien für EMU 802 und 803 werden getrennt verwaltet. Nur ein 803-Upload aktualisiert auch den bisherigen Standardlink. „Patch Online laden“ bietet beide Varianten an und prüft Version, Vollständigkeit und Diff-Format.
- Der bestehende GitHub-Quellupload prüft EMU 802 und 803 gegen dieselbe OSCam-Basis und aktualisiert nach Bestätigung atomar beide Quellbranches. Der Workflow erzeugt daraus alle drei Patchdateien. Der Upload lässt master und die Standard-Downloadlinks unverändert.
- Die Herkunftsprüfung erkennt die integrierte OSCam-Revision auch nach reinen GitHub-Workflow-Commits. Ältere Revisionen und unverifizierte Quellcodeänderungen werden weiterhin abgelehnt.
- Patch-Erstellung, Quellupload und GitHub-Workflow vergleichen Streamboard und GitHub-Mirror und verwenden für beide EMU-Varianten dieselbe nachweislich aktuelle OSCam-Basis. Veraltete, abweichende oder nicht prüfbare Basisstände brechen den Upload ab. Bei einem Upstream-Wechsel vor dem Workflow-Push bleiben die bisherigen Patchdateien erhalten.
- Der Patchbau für OSCam r12049 löst den geprüften WebIF-Konflikt automatisch. Die Upstream-Maskierung und alle sechs ECM-Logging-Felder bleiben erhalten. Unbekannte Dateistände werden weiterhin abgelehnt. EMU 802 und 803 wurden angewendet und jeweils mit und ohne SSL kompiliert.

---

# OSCam Patch-Manager 2.4.6 (2026-12-06)

- Die Abweichung beim Ziel-Tree beim Anwenden eines Patches unter Windows behoben. Der Git-Index übernimmt die Dateimodi, auch bei neuen Dateien, direkt aus dem Patch. Die exakte Ziel-Tree-Prüfung bleibt aktiv.
- Standard- und EMU-Patches wurden unter Windows und Linux erfolgreich erstellt und angewendet. Der tatsächliche Git-Tree stimmte jeweils mit dem erwarteten Ziel-Tree überein.

---

# OSCam Patch-Manager 2.4.5 (2026-12-06)

- Den JSON-Konfigurations-Fallback bei der Patch-Erstellung korrigiert. Ein lokaler `json`-Import konnte den Vorgang abbrechen, bevor `oscam-emu.patch` geschrieben wurde.
- Die Abschlussmeldung der GUI korrigiert. Nach einem Abbruch gibt es keine Erfolgsmeldung, keinen Sprung auf 100 % und keinen Versuch, den fehlenden Patch zu öffnen.

---

# OSCam Patch-Manager 2.4.4 (2026-12-06)

- Sechs neue globale Optionen unter **Config → Global → Logging** im WebIF von r12034. OSCam speichert sie im Abschnitt `[global]` der `oscam.conf`.
- **ECM/CW-Aufzeichnung.** `Ecmcw log dir`, `Record ecm start byte` und `Record ecm end byte` legen den Ausgabeordner und den ECM-Bytebereich für Textaufzeichnungen fest.
- **ECMBIN-Reader.** `Bin folder`, `Ecmbin start byte` und `Ecmbin end byte` legen den Eingabeordner für Binärdateien und den Bytebereich fest. Änderungen werden nach dem Neuladen der Reader wirksam.
- Das EMM-Logging verwendet weiterhin die bestehende Einstellung `emmlogdir` und denselben Ausgabepfad.
- Die automatische Integration des CCcam-WebIF-Patches wurde über die Qt-Funktionen Erstellen und Erneuern ohne doppelte Änderungen geprüft. Standard, EMU und AIO bestanden die Live-Tests über HTTP, SSL bestand den Live-Test über HTTPS.
- Das Dateimenü zeigt CCcam.cfg, sobald die Importfunktion einkompiliert ist. Anzeigen und Speichern der Datei im OSCam-Konfigurationsordner setzen WebIF-Zugangsdaten voraus. Der Nur-Lese-Modus sperrt das Speichern.

---

# OSCam Patch-Manager 2.4.3 (2026-12-06)

- Startbildschirm überarbeitet (`dialogs_splash.py`).
- Patch-Erstellung und -Anwendung überarbeitet (`oscam-emu.patch`, `oscam_patch_addons/README.md`, `oscam_patch_addons/preimages.pack`, `oscam_source_integration.py`).
- Neue Dateien für Patch-Erstellung und -Anwendung (`oscam_patch_addons/oscam-cccam-webif.patch`).

---

# OSCam Patch-Manager 2.4.2 (2026-12-06)

- Dokumentation überarbeitet (`README.md`).

---

# OSCam Patch-Manager 2.3.9 (2026-12-06)

- Der Startbildschirm übernimmt die aktuelle App-Version in allen sechs Designs aus `APP_VERSION`. Im Matrix-Design behält die Versionszeile ihre Position und Farben. In Nebula bleibt sie außerhalb des bewegten Logos sichtbar.

---

# OSCam Patch-Manager 2.3.8 (2026-12-06)

## OSCam r12034 und EMU 803

- Die Patch-Erstellung integriert TVCAS-/Conax-Unterstützung und den CCcam.cfg-Import automatisch per Git-Drei-Wege-Abgleich auf dem gewählten Quellstand. Sie erkennt bereits vorhandene Änderungen und behält bei einem Konflikt den zuletzt validierten Patch.
- Nach erfolgreicher Anwendung beider Zusatzpatches hebt der Generator EMU 802 auf EMU 803 an. Er vergleicht den angewendeten Patch mit dem erwarteten Git-Tree, bevor er die Ausgabedatei ersetzt.
- Der CCcam.cfg-Import lässt sich in der globalen Konfiguration aktivieren. Nach dem Neuladen gelten die eingestellten Reconnect-Grenzen für importierte C-Reader.

## Signierte Desktop-Updates

- Vor der Installation prüft der Updater mit dem fest hinterlegten öffentlichen Ed25519-Schlüssel die Signatur des SHA256-Manifests, die SHA256-Prüfsumme des ZIPs und dessen Signatur. Er wählt ein Delta für die installierte Version oder verwendet das signierte Voll-ZIP, falls kein kompatibles Delta verfügbar ist.
- Signierte Löschlisten gelten für die angegebene Ausgangsversion und entfernen nur dafür zugelassene Dateien mit unverändertem Inhalt. Bei einem Installationsfehler stellt der Rollback entfernte und ersetzte Dateien wieder her.

---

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
