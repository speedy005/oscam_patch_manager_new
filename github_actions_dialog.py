"""Explicit, optional GitHub Actions launcher for the desktop GUI."""
from __future__ import annotations

import json
import os
import sys

from PyQt6.QtCore import QThread, QTimer, Qt, QUrl
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtWidgets import (
    QComboBox, QDialog, QFormLayout, QHBoxLayout, QLabel, QLineEdit,
    QMessageBox, QPushButton, QPlainTextEdit, QVBoxLayout,
)

from github_actions_service import (ActionsError, ForkStatusUnavailable, GitHubActionsService, PublicGitHubActionsService,
                                    normalize_repository, validate_inputs, validate_ref,
                                    is_fork_target, FORK_WEB_URL, FORK_COMPARE_URL)
from github_actions_preferences import ActionsPreferences, ActionsVault


class _RequestThread(QThread):
    def __init__(self, operation, parent):
        super().__init__(parent)
        self.operation = operation
        self.result = None
        self.error = None

    def run(self):
        try:
            self.result = self.operation()
        except ActionsError as exc:
            self.error = str(exc)
        except Exception:
            self.error = "Unexpected GitHub Actions error."


from gui_screen_fit import ScreenDialog


class GitHubActionsDialog(ScreenDialog):
    def __init__(self, parent, config=None):
        super().__init__(parent)
        self.de = str(getattr(parent, "LANG", "en")).lower() == "de"
        self.setWindowTitle(self.t("GitHub Actions – Entwicklermodus", "GitHub Actions – Developer mode"))
        self.resize(690, 640)
        self._worker = None
        self._callback = None
        self._dispatch_request = False
        self._service = None
        self._run_id = None
        self._url = None
        self._tracking = False
        self._fork_owner_verified = False
        config = config or {}
        self._preferences = None
        self._saved = {}
        self._settings_error = False
        try:
            self._preferences = ActionsPreferences()
            self._saved = self._preferences.load()
        except ActionsError:
            self._settings_error = True
        self.repo = QLineEdit(str(self._saved.get("repository") or config.get("emu_repo_url") or ""))
        self.repo.setPlaceholderText("owner/repository")
        self.ref = QLineEdit(str(self._saved.get("ref") or config.get("emu_branch") or "master"))
        # Never reuse the legacy upload token. Only the explicit Actions
        # environment variable or a saved credential for this exact repository.
        token = os.environ.get("GITHUB_ACTIONS_TOKEN") or ""
        if not token and self._saved and sys.platform == "win32":
            try:
                token = ActionsVault().get(self._saved["repository"]) or ""
            except ActionsError:
                self._settings_error = True
        self.token = QLineEdit(token)
        self.token.setEchoMode(QLineEdit.EchoMode.Password)
        self.token.setPlaceholderText("GitHub access token")
        self.workflows = QComboBox()
        self.inputs = QPlainTextEdit()
        self.inputs.setPlaceholderText(self.t("Optional: JSON-Objekt, sonst Workflow-Standardwerte", "Optional: JSON object, otherwise workflow defaults"))
        self.inputs.setMinimumHeight(72)
        self.inputs.setMaximumHeight(110)
        form = QFormLayout()
        form.addRow("Repository", self.repo)
        form.addRow(self.t("Branch / Tag", "Branch / tag"), self.ref)
        form.addRow("Token", self.token)
        form.addRow("Workflow", self.workflows)
        form.addRow(self.t("Eingaben", "Inputs"), self.inputs)
        self.load_button = QPushButton(self.t("Workflows laden", "Load workflows"))
        self.start_button = QPushButton(self.t("Workflow starten", "Start workflow"))
        self.refresh_button = QPushButton(self.t("Status aktualisieren", "Refresh status"))
        self.open_button = QPushButton(self.t("Auf GitHub öffnen", "Open on GitHub"))
        self.close_button = QPushButton(self.t("Schließen", "Close"))
        self.save_settings_button = QPushButton(self.t("Einstellungen merken", "Remember settings"))
        self.clear_settings_button = QPushButton(self.t("Auswahl zurücksetzen", "Forget selection"))
        self.save_token_button = QPushButton(self.t("Token sicher speichern", "Save token securely"))
        self.load_token_button = QPushButton(self.t("Token laden", "Load saved token"))
        self.remove_token_button = QPushButton(self.t("Token entfernen", "Remove saved token"))
        self.fork_status_button = QPushButton(self.t("Upstream prüfen", "Check upstream"))
        self.fork_compare_button = QPushButton(self.t("Vergleich öffnen", "Open comparison"))
        self.fork_sync_button = QPushButton(self.t("Sync Fork", "Sync Fork"))
        self.fork_status = QLabel()
        self.fork_status.setTextFormat(Qt.TextFormat.PlainText)
        self.fork_status.setWordWrap(True)
        self._reset_fork_status()
        self.fork_hint = QLabel(self.t(
            "speedy005 · master – Synchronisierung nur nach manueller Bestätigung auf GitHub.",
            "speedy005 · master – Synchronization requires manual confirmation on GitHub."
        ))
        self.fork_hint.setWordWrap(True)
        self.status = QLabel(self.t(
            "Wähle ein Repository und lade seine Workflows. Der lokale Build bleibt unverändert.",
            "Choose a repository and load its workflows. Local builds are unchanged."
        ))
        self.status.setTextFormat(Qt.TextFormat.PlainText)
        self.status.setWordWrap(True)
        hint = QLabel(self.t(
            "Nur ein eigenes oder freigegebenes Repository verwenden. Eigener Token: Actions – Read and write. "
            "Token-Speicherung ist freiwillig und nur in der Windows-Anmeldeinformationsverwaltung möglich. JSON-Eingaben werden nie gespeichert.",
            "Use only your own repository or one you are authorized to manage. Your token needs Actions – Read and write. "
            "Optional token storage uses Windows Credential Manager only. JSON inputs are never saved."
        ))
        hint.setWordWrap(True)
        layout = self.make_content()
        layout.addLayout(form)
        layout.addWidget(hint)
        prefs_row = QHBoxLayout()
        for button in (self.save_settings_button, self.clear_settings_button):
            prefs_row.addWidget(button)
        layout.addLayout(prefs_row)
        token_row = QHBoxLayout()
        for button in (self.save_token_button, self.load_token_button, self.remove_token_button):
            token_row.addWidget(button)
        layout.addLayout(token_row)
        row = QHBoxLayout()
        row.addWidget(self.load_button)
        row.addWidget(self.start_button)
        layout.addLayout(row)
        fork_row = QHBoxLayout()
        fork_row.addWidget(self.fork_status_button)
        fork_row.addWidget(self.fork_compare_button)
        fork_row.addWidget(self.fork_sync_button)
        layout.addLayout(fork_row)
        layout.addWidget(self.fork_status)
        layout.addWidget(self.fork_hint)
        layout.addWidget(self.status)
        row = QHBoxLayout()
        for button in (self.refresh_button, self.open_button, self.close_button):
            row.addWidget(button)
        layout.addLayout(row)
        self._timer = QTimer(self)
        self._timer.setInterval(10000)
        self._timer.timeout.connect(self.refresh)
        self.load_button.clicked.connect(self.load_workflows)
        self.start_button.clicked.connect(self.start_workflow)
        self.refresh_button.clicked.connect(self.refresh)
        self.open_button.clicked.connect(self.open_run)
        self.close_button.clicked.connect(self.reject)
        self.repo.textChanged.connect(self._repository_changed)
        self.token.textChanged.connect(self.invalidate)
        self.ref.textChanged.connect(self._clear_fork_verification)
        self.fork_status_button.clicked.connect(self.check_fork_status)
        self.fork_compare_button.clicked.connect(lambda: self._open_fork_page(compare=True))
        self.fork_sync_button.clicked.connect(lambda: self._open_fork_page(compare=False))
        self.save_settings_button.clicked.connect(self._save_settings)
        self.clear_settings_button.clicked.connect(self._clear_settings)
        self.save_token_button.clicked.connect(self._save_token)
        self.load_token_button.clicked.connect(self._load_token)
        self.remove_token_button.clicked.connect(self._remove_token)
        if self._settings_error:
            self.status.setText(self.t("Gespeicherte Einstellungen oder Token nicht verfügbar. Manuelle Eingabe bleibt möglich.",
                                       "Saved settings or token unavailable. Manual entry remains possible."))
        self.workflows.currentIndexChanged.connect(self.sync_buttons)
        self.sync_buttons()

    def t(self, de, en):
        return de if self.de else en

    def sync_buttons(self, *_):
        busy = self._worker is not None
        locked = busy or self._tracking
        for widget in (self.repo, self.token, self.ref, self.inputs, self.workflows):
            widget.setEnabled(not locked)
        eligible = (self._fork_owner_verified and self._service is not None
                    and bool(self.token.text().strip())
                    and is_fork_target(self.repo.text(), self.ref.text()))
        for widget in (self.fork_status_button, self.fork_compare_button, self.fork_sync_button, self.fork_status, self.fork_hint):
            widget.setVisible(eligible)
            widget.setEnabled(eligible and not locked)
        self.load_button.setEnabled(not locked)
        self.start_button.setEnabled(not locked and self._service is not None
                                     and self.workflows.currentData() is not None)
        self.refresh_button.setEnabled(not busy and self._run_id is not None)
        self.open_button.setEnabled(self._url is not None)
        self.close_button.setEnabled(not busy)
        for button in (self.save_settings_button, self.clear_settings_button):
            button.setEnabled(not locked and self._preferences is not None)
        for button in (self.save_token_button, self.load_token_button, self.remove_token_button):
            button.setEnabled(not locked and sys.platform == "win32")

    def _repository_changed(self, *_):
        # A credential for one repository must not follow edits to another.
        self.token.clear()
        self.invalidate()

    def _save_settings(self):
        try:
            self._saved = self._preferences.save(self.repo.text(), self.ref.text(), self.workflows.currentData())
            self.status.setText(self.t("Actions-Einstellungen gespeichert.", "Actions settings saved."))
        except ActionsError as exc:
            self.status.setText(str(exc))

    def _clear_settings(self):
        try:
            self._preferences.clear()
            self._saved = {}
            self.status.setText(self.t("Auswahl vergessen. Gespeicherte Token separat entfernen.",
                                       "Selection forgotten. Remove saved tokens separately."))
        except ActionsError as exc:
            self.status.setText(str(exc))

    def _save_token(self):
        try:
            repository = normalize_repository(self.repo.text())
            if QMessageBox.question(self, "GitHub Actions",
                    self.t("Token für dieses Repository sicher speichern?", "Save token securely for this repository?")
                    + "\n" + repository,
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                    QMessageBox.StandardButton.No) != QMessageBox.StandardButton.Yes:
                return
            ActionsVault().put(repository, self.token.text())
            self.status.setText(self.t("Token sicher gespeichert. Einstellungen separat merken.",
                                       "Token stored securely. Remember settings separately."))
        except ActionsError as exc:
            self.status.setText(str(exc))

    def _load_token(self):
        try:
            token = ActionsVault().get(self.repo.text())
            self.token.setText(token or "")
            self.status.setText(self.t("Token geladen.", "Token loaded.") if token else
                                self.t("Kein gespeicherter Token.", "No saved token."))
        except ActionsError as exc:
            self.status.setText(str(exc))

    def _remove_token(self):
        try:
            repository = normalize_repository(self.repo.text())
            if QMessageBox.question(self, "GitHub Actions",
                    self.t("Gespeicherten Token entfernen?", "Remove saved token?") + "\n" + repository,
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                    QMessageBox.StandardButton.No) != QMessageBox.StandardButton.Yes:
                return
            ActionsVault().delete(repository)
            self.token.clear()
            self.status.setText(self.t("Gespeicherter Token entfernt.", "Saved token removed."))
        except ActionsError as exc:
            self.status.setText(str(exc))

    def _reset_fork_status(self):
        self.fork_status.setText(self.t("Upstream-Status: noch nicht geprüft.",
                                        "Upstream status: not checked yet."))

    def _clear_fork_verification(self, *_):
        self._reset_fork_status()
        self._fork_owner_verified = False
        self.sync_buttons()

    def invalidate(self, *_):
        self._reset_fork_status()
        self._fork_owner_verified = False
        self._timer.stop()
        self._service = None
        self._run_id = None
        self._url = None
        self._tracking = False
        self.workflows.clear()
        self.sync_buttons()

    def _launch(self, operation, callback, *, dispatch=False):
        if self._worker is not None:
            return
        worker = _RequestThread(operation, self)
        self._worker = worker

        self._callback = callback
        self._dispatch_request = dispatch
        worker.finished.connect(self._request_done, Qt.ConnectionType.QueuedConnection)
        self.sync_buttons()
        worker.start()

    def _request_done(self):
        worker, callback = self._worker, self._callback
        self._worker = None
        self._callback = None
        try:
            if worker.error:
                self._reset_fork_status()
                self._fork_owner_verified = False
                self._timer.stop()
                self._tracking = False
                suffix = self.t(
                    " Prüfe GitHub vor einem erneuten Start; die Anfrage könnte bereits angenommen worden sein.",
                    " Check GitHub before retrying; the request may already have been accepted."
                ) if self._dispatch_request else ""
                self.status.setText(worker.error + suffix)
            else:
                callback(worker.result)
        finally:
            self._dispatch_request = False
            worker.deleteLater()
            self.sync_buttons()

    def load_workflows(self):
        if self._worker is not None or self._tracking:
            return
        self.invalidate()
        try:
            service = GitHubActionsService(self.repo.text(), self.token.text())
        except ActionsError as exc:
            self.status.setText(str(exc))
            return
        self.status.setText(self.t("Workflows werden geladen …", "Loading workflows …"))

        ref = self.ref.text()
        def load():
            workflows = service.list_workflows()
            try:
                owner = service.can_open_fork_sync(ref)
            except ActionsError:
                # An optional identity check must not break normal Actions use.
                owner = False
            return workflows, owner

        def loaded(result):
            workflows, owner = result
            self._service = service
            self._fork_owner_verified = owner
            self._url = service.web_url
            for workflow in workflows:
                if workflow.state == "active":
                    self.workflows.addItem(f"{workflow.name} — {workflow.path}", workflow.id)
            # Do not implicitly choose a workflow if more than one exists.
            if self.workflows.count() > 1:
                self.workflows.setCurrentIndex(-1)
            if str(self._saved.get("repository", "")).casefold() == service.repository.casefold():
                remembered = self.workflows.findData(self._saved.get("workflow_id"))
                if remembered >= 0:
                    self.workflows.setCurrentIndex(remembered)
            self.status.setText(self.t(
                "Aktive Workflows geladen. Wähle einen Workflow mit workflow_dispatch.",
                "Active workflows loaded. Choose a workflow with workflow_dispatch."
            ) if self.workflows.count() else self.t("Keine aktiven Workflows.", "No active workflows."))

        self._launch(load, loaded)

    def _fork_ready(self):
        return (self._worker is None and not self._tracking and self._fork_owner_verified
                and self._service is not None and is_fork_target(self.repo.text(), self.ref.text())
                and bool(self.token.text().strip()))

    def check_fork_status(self):
        if not self._fork_ready():
            return
        service, ref = self._service, self.ref.text()
        self._reset_fork_status()
        self.status.setText(self.t("Upstream-Status wird geprüft …", "Checking upstream status …"))
        self._fork_owner_verified = False

        def check():
            try:
                return service.read_fork_status(ref), False
            except ForkStatusUnavailable:
                return None, True

        def checked(response):
            result, unavailable = response
            self._fork_owner_verified = unavailable or result is not None
            if unavailable:
                self.fork_status.setText(self.t("Upstream-Status nicht verfügbar. Später erneut prüfen.",
                                                "Upstream status unavailable. Retry later."))
                self.status.setText(self.t("Öffentliche GitHub-Abfrage fehlgeschlagen. Keine Änderung.",
                                           "Public GitHub query failed. No changes."))
                return
            if result is None:
                self.status.setText(self.t("Fork-Funktion nicht freigegeben.", "Fork feature not authorized."))
                return
            descriptions = {
                "identical": self.t("Identischer Stand.", "Identical history."),
                "ahead": self.t("Keine neuen Upstream-Commits.", "No new upstream commits."),
                "behind": self.t("Neue Upstream-Commits verfügbar.", "New upstream commits available."),
                "diverged": self.t("Beide Seiten haben Änderungen. Vor dem Sync manuell vergleichen.",
                                   "Both sides have changes. Review manually before syncing."),
            }
            self.fork_status.setText(
                self.t("Neue Upstream-Commits", "New upstream commits") + f": {result.upstream_new}  |  " +
                self.t("Eigene Commits", "Fork-only commits") + f": {result.own_commits}\n" +
                descriptions[result.state]
            )
            self.status.setText(self.t("Vergleich gelesen. Keine Synchronisierung ausgeführt.",
                                       "Comparison read. No synchronization performed."))

        self._launch(check, checked)

    def _open_fork_page(self, *, compare):
        if not self._fork_ready():
            return
        service, ref = self._service, self.ref.text()
        self._fork_owner_verified = False
        self.status.setText(self.t("GitHub-Identität wird erneut geprüft …", "Rechecking GitHub identity …"))

        def verified(owner):
            self._fork_owner_verified = owner
            if not owner:
                self.status.setText(self.t("Fork-Funktion nicht freigegeben.", "Fork feature not authorized."))
                return
            if compare:
                instruction = self.t(
                    "Prüfe auf GitHub die Basis speedy005/oscam-emu-new:master und den Vergleich "
                    "MOHAMED19OS/oscam-emu:master. Prüfe besonders Änderungen an .github/workflows.",
                    "On GitHub verify speedy005/oscam-emu-new:master as base and "
                    "MOHAMED19OS/oscam-emu:master as compare. Review .github/workflows changes."
                )
            else:
                instruction = self.t(
                    "GitHub öffnet deinen Fork. Melde dich dort als speedy005 an. Prüfe zuerst die "
                    "Upstream-Änderungen und bestätige anschließend Sync fork. Bei Konflikten abbrechen; "
                    "niemals eigene Commits verwerfen. Ein Merge kann Workflows ändern.",
                    "GitHub opens your fork. Sign in there as speedy005. Review upstream changes first, "
                    "then confirm Sync fork. Stop on conflicts; never discard your own commits. "
                    "A merge can change workflows."
                )
            answer = QMessageBox.question(
                self, "GitHub", instruction,
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if answer == QMessageBox.StandardButton.Yes:
                opened = QDesktopServices.openUrl(QUrl(FORK_COMPARE_URL if compare else FORK_WEB_URL))
                if not compare:
                    # Browser-side synchronization may change the state; never show stale numbers.
                    self._reset_fork_status()
                self.status.setText(self.t(
                    "GitHub geöffnet. Keine Synchronisierung im Programm ausgeführt.",
                    "GitHub opened. No synchronization performed by the application."
                ) if opened else self.t("Browser konnte nicht geöffnet werden.", "Could not open browser."))
            else:
                self.status.setText(self.t("Abgebrochen. Keine Änderung.", "Cancelled. No changes."))

        self._launch(lambda: service.can_open_fork_sync(ref), verified)

    def start_workflow(self):
        if self._worker is not None or self._tracking or not self._service:
            return
        service = self._service
        workflow_id = self.workflows.currentData()
        if workflow_id is None:
            return
        try:
            ref = validate_ref(self.ref.text())
            raw = self.inputs.toPlainText().strip()
            inputs = json.loads(raw) if raw else {}
            validate_inputs(inputs)
        except (ValueError, ActionsError):
            self.status.setText(self.t("Ungültiger Branch/Tag oder JSON-Eingaben.", "Invalid branch/tag or JSON inputs."))
            return
        answer = QMessageBox.question(
            self, "GitHub Actions",
            self.t("Diesen Workflow auf GitHub starten?", "Start this workflow on GitHub?")
            + f"\n\n{service.repository}\n{self.workflows.currentText()}\n{ref}",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        self._run_id = None
        self._url = service.web_url
        self.status.setText(self.t("Start wird angefordert …", "Requesting workflow dispatch …"))

        def started(result):
            self._url = result.url
            self._run_id = result.run_id
            if result.run_id is None:
                self.status.setText(self.t(
                    "Start angenommen, aber keine Run-ID erhalten. Prüfe den Lauf direkt auf GitHub.",
                    "Dispatch accepted, but no run ID was returned. Check the run directly on GitHub."
                ))
                return
            self._tracking = True
            self.status.setText(self.t("Start angenommen. Run", "Dispatch accepted. Run") + f" #{result.run_id}")
            self._timer.start()
            QTimer.singleShot(0, self.refresh)

        self._launch(lambda: service.dispatch(workflow_id, ref, inputs), started, dispatch=True)

    def refresh(self):
        if self._worker is not None or self._run_id is None or self._service is None:
            return
        service, run_id = self._service, self._run_id

        def updated(run):
            self._url = run.url
            self.status.setText(f"Run #{run.id}: {run.status}" + (f" — {run.conclusion}" if run.conclusion else ""))
            if run.status == "completed":
                self._timer.stop()
                self._tracking = False

        self._launch(lambda: service.get_run(run_id), updated)

    def open_run(self):
        if self._url:
            QDesktopServices.openUrl(QUrl(self._url))

    def reject(self):
        if self._worker is not None:
            return
        self._timer.stop()
        self.token.clear()
        super().reject()

    def closeEvent(self, event):
        if self._worker is not None:
            event.ignore()
        else:
            self._timer.stop()
            super().closeEvent(event)


# Published GitHub resources are public; these are repository names, not secrets.
PUBLIC_REPOSITORY = "speedy005/oscam-emu-new"
PUBLIC_WORKFLOW = "create-patch.yml"
PUBLIC_BRANCH = "master"


PUBLIC_TEXT = {'es': {'GitHub Actions – Public mode': 'GitHub Actions – Modo público',
        'Public mode · No token required': 'Modo público · Sin token',
        'Retrieve publicly published files using the existing downloader. Public workflow status can be checked without signing in. This mode never starts workflows.': 'Consulta '
                                                                                                                                                                        'las '
                                                                                                                                                                        'revisiones '
                                                                                                                                                                        'publicadas '
                                                                                                                                                                        'sin '
                                                                                                                                                                        'iniciar '
                                                                                                                                                                        'sesión '
                                                                                                                                                                        'ni '
                                                                                                                                                                        'ejecutar '
                                                                                                                                                                        'flujos. '
                                                                                                                                                                        'Las '
                                                                                                                                                                        'descargas '
                                                                                                                                                                        'usan '
                                                                                                                                                                        'el '
                                                                                                                                                                        'método '
                                                                                                                                                                        'habitual.',
        'Download published file': 'Descargar archivo publicado',
        'Public workflow status: not checked yet.': 'Estado público sin comprobar',
        'Check status': 'Comprobar estado',
        'Open on GitHub': 'Abrir en GitHub',
        'Local creation remains available through the existing buttons in the main window.': 'La creación local sigue disponible en la '
                                                                                             'ventana principal.',
        'Developer mode (own token)': 'Modo desarrollador (token propio)',
        'Close': 'Cerrar',
        'Loading public workflow status …': 'Consultando el estado público…'},
 'pt': {'GitHub Actions – Public mode': 'GitHub Actions – Modo público',
        'Public mode · No token required': 'Modo público · Sem token',
        'Retrieve publicly published files using the existing downloader. Public workflow status can be checked without signing in. This mode never starts workflows.': 'Consulte '
                                                                                                                                                                        'as '
                                                                                                                                                                        'revisões '
                                                                                                                                                                        'publicadas '
                                                                                                                                                                        'sem '
                                                                                                                                                                        'iniciar '
                                                                                                                                                                        'sessão '
                                                                                                                                                                        'nem '
                                                                                                                                                                        'executar '
                                                                                                                                                                        'fluxos. '
                                                                                                                                                                        'As '
                                                                                                                                                                        'transferências '
                                                                                                                                                                        'usam '
                                                                                                                                                                        'o '
                                                                                                                                                                        'método '
                                                                                                                                                                        'habitual.',
        'Download published file': 'Transferir ficheiro publicado',
        'Public workflow status: not checked yet.': 'Estado público por verificar',
        'Check status': 'Verificar estado',
        'Open on GitHub': 'Abrir no GitHub',
        'Local creation remains available through the existing buttons in the main window.': 'A criação local continua disponível na '
                                                                                             'janela principal.',
        'Developer mode (own token)': 'Modo programador (token próprio)',
        'Close': 'Fechar',
        'Loading public workflow status …': 'A consultar o estado público…'},
 'it': {'GitHub Actions – Public mode': 'GitHub Actions – Modalità pubblica',
        'Public mode · No token required': 'Modalità pubblica · Nessun token',
        'Retrieve publicly published files using the existing downloader. Public workflow status can be checked without signing in. This mode never starts workflows.': 'Consulta '
                                                                                                                                                                        'le '
                                                                                                                                                                        'revisioni '
                                                                                                                                                                        'pubblicate '
                                                                                                                                                                        'senza '
                                                                                                                                                                        'accesso '
                                                                                                                                                                        'né '
                                                                                                                                                                        'avvio '
                                                                                                                                                                        'di '
                                                                                                                                                                        'flussi. '
                                                                                                                                                                        'Il '
                                                                                                                                                                        'download '
                                                                                                                                                                        'resta '
                                                                                                                                                                        'invariato.',
        'Download published file': 'Scarica file pubblicato',
        'Public workflow status: not checked yet.': 'Stato pubblico non verificato',
        'Check status': 'Verifica stato',
        'Open on GitHub': 'Apri su GitHub',
        'Local creation remains available through the existing buttons in the main window.': 'La creazione locale resta disponibile nella '
                                                                                             'finestra principale.',
        'Developer mode (own token)': 'Modalità sviluppatore (token proprio)',
        'Close': 'Chiudi',
        'Loading public workflow status …': 'Verifica dello stato pubblico…'},
 'gr': {'GitHub Actions – Public mode': 'GitHub Actions – Δημόσια λειτουργία',
        'Public mode · No token required': 'Δημόσια λειτουργία · Χωρίς διακριτικό',
        'Retrieve publicly published files using the existing downloader. Public workflow status can be checked without signing in. This mode never starts workflows.': 'Ελέγξτε '
                                                                                                                                                                        'τις '
                                                                                                                                                                        'δημοσιευμένες '
                                                                                                                                                                        'αναθεωρήσεις '
                                                                                                                                                                        'χωρίς '
                                                                                                                                                                        'σύνδεση '
                                                                                                                                                                        'ή '
                                                                                                                                                                        'εκκίνηση '
                                                                                                                                                                        'ροών. '
                                                                                                                                                                        'Η '
                                                                                                                                                                        'λήψη '
                                                                                                                                                                        'παραμένει '
                                                                                                                                                                        'ίδια.',
        'Download published file': 'Λήψη δημοσιευμένου αρχείου',
        'Public workflow status: not checked yet.': 'Δεν έγινε έλεγχος κατάστασης',
        'Check status': 'Έλεγχος κατάστασης',
        'Open on GitHub': 'Άνοιγμα στο GitHub',
        'Local creation remains available through the existing buttons in the main window.': 'Η τοπική δημιουργία παραμένει διαθέσιμη στο '
                                                                                             'κύριο παράθυρο.',
        'Developer mode (own token)': 'Προγραμματιστής (προσωπικό διακριτικό)',
        'Close': 'Κλείσιμο',
        'Loading public workflow status …': 'Έλεγχος δημόσιας κατάστασης…'},
 'pl': {'GitHub Actions – Public mode': 'GitHub Actions – Tryb publiczny',
        'Public mode · No token required': 'Tryb publiczny · Bez tokenu',
        'Retrieve publicly published files using the existing downloader. Public workflow status can be checked without signing in. This mode never starts workflows.': 'Sprawdź '
                                                                                                                                                                        'opublikowane '
                                                                                                                                                                        'rewizje '
                                                                                                                                                                        'bez '
                                                                                                                                                                        'logowania '
                                                                                                                                                                        'i '
                                                                                                                                                                        'uruchamiania '
                                                                                                                                                                        'zadań. '
                                                                                                                                                                        'Sposób '
                                                                                                                                                                        'pobierania '
                                                                                                                                                                        'pozostaje '
                                                                                                                                                                        'bez '
                                                                                                                                                                        'zmian.',
        'Download published file': 'Pobierz opublikowany plik',
        'Public workflow status: not checked yet.': 'Nie sprawdzono stanu',
        'Check status': 'Sprawdź stan',
        'Open on GitHub': 'Otwórz w GitHub',
        'Local creation remains available through the existing buttons in the main window.': 'Tworzenie lokalne nadal jest dostępne w '
                                                                                             'głównym oknie.',
        'Developer mode (own token)': 'Tryb programisty (własny token)',
        'Close': 'Zamknij',
        'Loading public workflow status …': 'Sprawdzanie stanu publicznego…'},
 'tr': {'GitHub Actions – Public mode': 'GitHub Actions – Genel mod',
        'Public mode · No token required': 'Genel mod · Belirteç gerekmez',
        'Retrieve publicly published files using the existing downloader. Public workflow status can be checked without signing in. This mode never starts workflows.': 'Oturum '
                                                                                                                                                                        'açmadan '
                                                                                                                                                                        'veya '
                                                                                                                                                                        'iş '
                                                                                                                                                                        'akışı '
                                                                                                                                                                        'başlatmadan '
                                                                                                                                                                        'yayımlanan '
                                                                                                                                                                        'revizyonları '
                                                                                                                                                                        'kontrol '
                                                                                                                                                                        'edin. '
                                                                                                                                                                        'İndirme '
                                                                                                                                                                        'yöntemi '
                                                                                                                                                                        'değişmez.',
        'Download published file': 'Yayımlanan dosyayı indir',
        'Public workflow status: not checked yet.': 'Genel durum denetlenmedi',
        'Check status': 'Durumu denetle',
        'Open on GitHub': 'GitHub’da aç',
        'Local creation remains available through the existing buttons in the main window.': 'Yerel oluşturma ana pencerede '
                                                                                             'kullanılabilir.',
        'Developer mode (own token)': 'Geliştirici modu (kendi belirteciniz)',
        'Close': 'Kapat',
        'Loading public workflow status …': 'Genel durum denetleniyor…'}}
PUBLIC_TEXT["el"] = PUBLIC_TEXT["gr"]


class PublicActionsDialog(ScreenDialog):
    """Default mode. Only a public GET is possible; no token field or dispatch."""

    DOWNLOAD = 2
    DEVELOPER = 3

    def __init__(self, parent):
        super().__init__(parent)
        self.language = str(getattr(parent, "LANG", "en")).lower()
        self.setWindowTitle(self.t("GitHub Actions – Öffentlicher Modus", "GitHub Actions – Public mode"))
        self._worker = None
        self._service = PublicGitHubActionsService(PUBLIC_REPOSITORY, timeout=6)
        self._url = self._service.web_url
        layout = self.make_content()
        heading = QLabel(self.t("Öffentlicher Modus · Kein Token nötig", "Public mode · No token required"))
        font = heading.font()
        font.setBold(True)
        heading.setFont(font)
        layout.addWidget(heading)
        self.description = QLabel(self.t(
            "Öffentlich bereitgestellte Dateien über den bestehenden Download abrufen. "
            "Der öffentliche Workflow-Status kann ohne Anmeldung geprüft werden. "
            "Dieser Modus startet keine Workflows.",
            "Retrieve publicly published files using the existing downloader. "
            "Public workflow status can be checked without signing in. "
            "This mode never starts workflows."
        ))
        self.description.setWordWrap(True)
        layout.addWidget(self.description)
        self.download_button = QPushButton(self.t("Veröffentlichte Datei laden", "Download published file"))
        layout.addWidget(self.download_button)
        self.status = QLabel(self.t("Öffentlicher Workflow-Status: noch nicht geprüft.", "Public workflow status: not checked yet."))
        self.status.setTextFormat(Qt.TextFormat.PlainText)
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        row = QHBoxLayout()
        self.status_button = QPushButton(self.t("Status prüfen", "Check status"))
        self.open_button = QPushButton(self.t("Auf GitHub öffnen", "Open on GitHub"))
        row.addWidget(self.status_button)
        row.addWidget(self.open_button)
        layout.addLayout(row)
        local_hint = QLabel(self.t(
            "Lokale Erstellung bleibt über die vorhandenen Buttons im Hauptfenster verfügbar.",
            "Local creation remains available through the existing buttons in the main window."
        ))
        local_hint.setWordWrap(True)
        layout.addWidget(local_hint)
        row = QHBoxLayout()
        self.developer_button = QPushButton(self.t("Entwicklermodus (eigener Token)", "Developer mode (own token)"))
        self.close_button = QPushButton(self.t("Schließen", "Close"))
        row.addWidget(self.developer_button)
        row.addWidget(self.close_button)
        layout.addLayout(row)
        self.download_button.clicked.connect(lambda: self._choose(self.DOWNLOAD))
        self.developer_button.clicked.connect(lambda: self._choose(self.DEVELOPER))
        self.close_button.clicked.connect(self.reject)
        self.status_button.clicked.connect(self.check_status)
        self.open_button.clicked.connect(self.open_run)
        self.download_button.setDefault(True)

    def t(self, de, en):
        return de if self.language == "de" else PUBLIC_TEXT.get(self.language, {}).get(en, en)

    def _choose(self, result):
        if self._worker is None:
            self.done(result)

    def _sync_buttons(self):
        idle = self._worker is None
        for button in (self.download_button, self.developer_button, self.status_button, self.close_button):
            button.setEnabled(idle)

    def check_status(self):
        if self._worker is not None:
            return
        self.status.setText(self.t("Öffentlicher Workflow-Status wird geladen …", "Loading public workflow status …"))
        self._url = self._service.web_url
        from public_revisions import report
        worker = _RequestThread(lambda: report(self.language, self._service), self)
        self._worker = worker
        worker.finished.connect(self._status_done, Qt.ConnectionType.QueuedConnection)
        self._sync_buttons()
        worker.start()

    def _status_done(self):
        worker = self._worker
        self._worker = None
        try:
            from public_revisions import TEXT
            if worker.error:
                self.status.setText(TEXT.get("gr" if self.language=="el" else self.language, TEXT["en"]).split("|")[7])
            else:
                message, self._url = worker.result
                from oscam_revision import lag_notice, matched_online_sources
                result = getattr(self.parent(), "_oscam_revision_result", None)
                if lag_notice(result, self.language) or matched_online_sources(result):
                    upstream = result.lag_revisions[0] if lag_notice(result, self.language) else result.remote_rev
                    message = f"Streamboard · r{upstream}\n" + message
                self.status.setText(message)
        finally:
            worker.deleteLater()
            self._sync_buttons()

    def open_run(self):
        QDesktopServices.openUrl(QUrl(self._url))

    def reject(self):
        if self._worker is None:
            super().reject()

    def closeEvent(self, event):
        if self._worker is not None:
            event.ignore()
        else:
            super().closeEvent(event)


def show_github_actions(parent):
    public = PublicActionsDialog(parent)
    try:
        result = public.exec()
    finally:
        public.deleteLater()
    if result == PublicActionsDialog.DOWNLOAD:
        # Reuse the established public-source selection and download UI. No
        # credentials from the Actions dialogue are passed to it.
        return parent.handle_online_patch_button()
    if result == PublicActionsDialog.DEVELOPER:
        # Read legacy configuration only after the user deliberately opens
        # developer mode. Reuse repository/ref suggestions, never its token.
        from patch_format import load_github_config
        config = load_github_config()
        suggestions = {key: config.get(key) for key in ("emu_repo_url", "emu_branch")}
        dialog = GitHubActionsDialog(parent, suggestions)
        try:
            return dialog.exec()
        finally:
            dialog.deleteLater()
    return result
