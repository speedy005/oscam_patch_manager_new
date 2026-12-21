"""Authenticated developer-only access to the OSCam mirror workflow."""

import base64
from concurrent.futures import ThreadPoolExecutor
from queue import Empty, SimpleQueue
import re
import subprocess
import tempfile
from threading import Event
from time import monotonic

import requests

ACCOUNT_ID = 67871007
LOGIN = "speedy005"
REPOSITORY = "/repos/speedy005/oscam-sync"
WORKFLOW = ".github/workflows/sync-oscam.yml"
REF = "master"
KEYRING_ITEM = "developer:oscam-git-sync"


class SyncError(RuntimeError):
    pass


def _api(token, method, path, *, payload=None, params=None):
    headers = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2026-03-10"}
    if token is not None:
        headers["Authorization"] = f"Bearer {token}"
    try:
        with requests.request(
            method, "https://api.github.com" + path, json=payload, params=params, headers=headers,
            timeout=(5, 10), allow_redirects=False,
        ) as response:
            if response.status_code != 200:
                raise SyncError("http", response.status_code)
            return response.json()
    except (requests.RequestException, ValueError):
        raise SyncError("network") from None


def verified_workflow(token):
    if not token:
        raise SyncError("credentials")
    if not re.fullmatch(r"github_pat_[A-Za-z0-9_]+", token):
        raise SyncError("token_type")
    account = _api(token, "GET", "/user")
    if account.get("login") != LOGIN or account.get("id") != ACCOUNT_ID:
        raise SyncError("identity")
    repo = _api(token, "GET", REPOSITORY)
    if (repo.get("full_name") != REPOSITORY.removeprefix("/repos/")
            or repo.get("owner", {}).get("id") != ACCOUNT_ID
            or repo.get("default_branch") != REF):
        raise SyncError("identity")
    endpoint = REPOSITORY + "/actions/workflows/sync-oscam.yml"
    workflow = _api(token, "GET", endpoint)
    identity = workflow.get("id")
    if (type(identity) is not int or identity < 1
            or workflow.get("path") != WORKFLOW or workflow.get("state") != "active"):
        raise SyncError("workflow")
    # The workflow is public. Read its definition without requiring a Contents
    # permission on the Actions token.
    source = _api(None, "GET", REPOSITORY + "/contents/" + WORKFLOW, params={"ref": REF})
    if source.get("encoding") != "base64" or not re.search(
        rb"(?m)^[ \t]+workflow_dispatch[ \t]*:",
        base64.b64decode(source.get("content", "")),
    ):
        raise SyncError("workflow")
    return identity


def verify_synced_revision():
    from oscam_source_integration import OSCAM_UPSTREAMS, resolve_current_oscam_base
    from paths import find_git_executable

    with tempfile.TemporaryDirectory(prefix="oscam-sync-check-") as directory:
        git = find_git_executable()

        def run(*args):
            return subprocess.check_output(
                [git, *args], cwd=directory, text=True, timeout=30,
                stdin=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            ).strip()

        run("init", "--quiet")
        observations = []
        commit, _ = resolve_current_oscam_base(directory, git, observations.append)
        heads = [run("ls-remote", "--exit-code", url, "HEAD") for url in OSCAM_UPSTREAMS]
        if heads != [f"{commit}\tHEAD"] * len(OSCAM_UPSTREAMS) or any(
            not entry.endswith(commit) for entry in observations if " HEAD:" in entry
        ):
            raise SyncError("mirror")
        globals_h = run("show", f"{commit}:globals.h")
        revision = re.search(r'(?m)^#define\s+CS_VERSION\s+"[^"]*-(\d+)"', globals_h)
        if revision is None:
            raise SyncError("mirror")
        return commit, revision.group(1)


def dispatch_and_verify(token, report, stop):
    identity = verified_workflow(token)
    if stop.is_set():
        return
    reply = _api(token, "POST", REPOSITORY + f"/actions/workflows/{identity}/dispatches",
                 payload={"ref": REF})
    run = reply.get("workflow_run_id")
    if type(run) is not int or run < 1:
        raise SyncError("workflow")
    last_status = None
    deadline = monotonic() + 900
    while not stop.is_set() and monotonic() < deadline:
        status = _api(token, "GET", REPOSITORY + f"/actions/runs/{run}")
        if (status.get("id") != run or status.get("workflow_id") != identity
                or status.get("event") != "workflow_dispatch"
                or status.get("head_branch") != REF
                or status.get("actor", {}).get("id") != ACCOUNT_ID):
            raise SyncError("workflow")
        state = status.get("status")
        if state == "completed":
            if status.get("conclusion") != "success":
                raise SyncError("failed")
            return verify_synced_revision()
        if state != last_status and state in {"queued", "in_progress", "waiting", "pending"}:
            report("running" if state == "in_progress" else "queued", run)
            last_status = state
        stop.wait(4)
    if not stop.is_set():
        raise SyncError("timeout")


# Label, tooltip, confirmation, queued, running, success, failure.
TEXT = {
    "de": ("OSCam Git Sync", "Streamboard und GitHub-Mirror synchronisieren",
           "OSCam-Synchronisierung auf GitHub starten?", "Lauf wartet", "Lauf aktiv",
           "Mirror bestätigt", "Synchronisierung fehlgeschlagen"),
    "en": ("OSCam Git Sync", "Synchronize Streamboard and the GitHub mirror",
           "Start OSCam synchronization on GitHub?", "Run queued", "Run in progress",
           "Mirror verified", "Synchronization failed"),
    "it": ("OSCam Git Sync", "Sincronizza Streamboard e il mirror GitHub",
           "Avviare la sincronizzazione OSCam su GitHub?", "Esecuzione in coda",
           "Esecuzione in corso", "Mirror verificato", "Sincronizzazione non riuscita"),
    "pl": ("OSCam Git Sync", "Synchronizuj Streamboard i kopię GitHub",
           "Rozpocząć synchronizację OSCam na GitHub?", "Zadanie w kolejce",
           "Zadanie trwa", "Kopia zweryfikowana", "Synchronizacja nie powiodła się"),
    "tr": ("OSCam Git Sync", "Streamboard ile GitHub aynasını eşitle",
           "GitHub’da OSCam eşitlemesi başlatılsın mı?", "Çalışma sırada",
           "Çalışma sürüyor", "Ayna doğrulandı", "Eşitleme başarısız"),
    "el": ("OSCam Git Sync", "Συγχρονισμός Streamboard και αντιγράφου GitHub",
           "Να ξεκινήσει ο συγχρονισμός OSCam στο GitHub;", "Εκτέλεση σε αναμονή",
           "Εκτέλεση σε εξέλιξη", "Το αντίγραφο επαληθεύτηκε", "Αποτυχία συγχρονισμού"),
}


# Change token, connection test, remove token, confirmation, success, setup guidance.
TOKEN_TEXT = {
    "de": ("Token eingeben oder ändern", "Verbindung testen", "Token löschen",
           "Gespeichertes Git-Sync-Token löschen?", "Konto und Workflow geprüft",
           "Separates Fine-grained Token für speedy005/oscam-sync mit Actions: Lesen und Schreiben.",
           "Git-Sync-Token gelöscht", "Git-Sync-Token konnte nicht gelöscht werden"),
    "en": ("Enter or change token", "Test connection", "Delete token",
           "Delete the saved Git Sync token?", "Account and workflow verified",
           "Use a separate fine-grained token for speedy005/oscam-sync with Actions: Read and write.",
           "Git Sync token deleted", "Could not delete the Git Sync token"),
    "it": ("Inserisci o modifica il token", "Verifica connessione", "Elimina il token",
           "Eliminare il token Git Sync salvato?", "Account e workflow verificati",
           "Usa un token con autorizzazioni specifiche per speedy005/oscam-sync con Actions: lettura e scrittura.",
           "Token Git Sync eliminato", "Impossibile eliminare il token Git Sync"),
    "pl": ("Wprowadź lub zmień token", "Sprawdź połączenie", "Usuń token",
           "Usunąć zapisany token Git Sync?", "Zweryfikowano konto i workflow",
           "Użyj osobnego tokena szczegółowego dla speedy005/oscam-sync z uprawnieniami Actions: odczyt i zapis.",
           "Usunięto token Git Sync", "Nie udało się usunąć tokena Git Sync"),
    "tr": ("Belirteç gir veya değiştir", "Bağlantıyı sına", "Belirteci sil",
           "Kayıtlı Git Sync belirteci silinsin mi?", "Hesap ve iş akışı doğrulandı",
           "speedy005/oscam-sync için Actions okuma ve yazma izni olan ayrı bir ayrıntılı belirteç kullanın.",
           "Git Sync belirteci silindi", "Git Sync belirteci silinemedi"),
    "el": ("Εισαγωγή ή αλλαγή διακριτικού", "Δοκιμή σύνδεσης", "Διαγραφή διακριτικού",
           "Να διαγραφεί το αποθηκευμένο διακριτικό Git Sync;", "Επαληθεύτηκαν ο λογαριασμός και η ροή εργασίας",
           "Χρησιμοποιήστε ξεχωριστό διακριτικό για το speedy005/oscam-sync με δικαιώματα Actions ανάγνωσης και εγγραφής.",
           "Το διακριτικό Git Sync διαγράφηκε", "Η διαγραφή του διακριτικού Git Sync απέτυχε"),
}


DEVELOPER_DISABLED = {
    "de": "Konto und Workflow geprüft. Entwicklermodus aktivieren und speichern, um OSCam Git Sync einzublenden.",
    "en": "Account and workflow verified. Enable developer mode and save to show OSCam Git Sync.",
    "it": "Account e workflow verificati. Attiva la modalità sviluppatore e salva per mostrare OSCam Git Sync.",
    "pl": "Zweryfikowano konto i workflow. Włącz tryb dewelopera i zapisz, aby wyświetlić OSCam Git Sync.",
    "tr": "Hesap ve iş akışı doğrulandı. OSCam Git Sync'i göstermek için geliştirici modunu etkinleştirip kaydedin.",
    "el": "Επαληθεύτηκαν ο λογαριασμός και η ροή εργασίας. Ενεργοποιήστε τη λειτουργία προγραμματιστή και αποθηκεύστε για να εμφανιστεί το OSCam Git Sync.",
}


DEVELOPER_STATE = {
    "de": ("Entwicklermodus ist deaktiviert.", "Kontoprüfung erforderlich."),
    "en": ("Developer mode is disabled.", "Account verification is required."),
    "it": ("La modalità sviluppatore è disattivata.", "È richiesta la verifica dell’account."),
    "pl": ("Tryb dewelopera jest wyłączony.", "Wymagana jest weryfikacja konta."),
    "tr": ("Geliştirici modu kapalı.", "Hesap doğrulaması gerekiyor."),
    "el": ("Η λειτουργία προγραμματιστή είναι απενεργοποιημένη.", "Απαιτείται επαλήθευση λογαριασμού."),
}


class SyncController:
    def __init__(self, owner, button):
        from PyQt6.QtCore import QTimer

        self.owner = owner
        self.button = button
        self.button.hide()
        self.stop = Event()
        self.queue = SimpleQueue()
        self.pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix="oscam-git-sync")
        self.timer = QTimer(owner)
        self.timer.setInterval(150)
        self.timer.timeout.connect(self.poll)
        self.future = None
        self.mode = None
        self.settings_status = None
        self.verified = False
        self.reveal_after_verification = False
        self.refresh_text()
        self.start("verify")

    def labels(self):
        language = "el" if self.owner.LANG == "gr" else self.owner.LANG
        return TEXT.get(language, TEXT["en"])

    def token_labels(self):
        language = "el" if self.owner.LANG == "gr" else self.owner.LANG
        return TOKEN_TEXT.get(language, TOKEN_TEXT["en"])

    def developer_disabled_text(self):
        language = "el" if self.owner.LANG == "gr" else self.owner.LANG
        return DEVELOPER_DISABLED.get(language, DEVELOPER_DISABLED["en"])

    def developer_state_text(self, enabled):
        language = "el" if self.owner.LANG == "gr" else self.owner.LANG
        if self.verified:
            return self.token_labels()[4] if enabled else self.developer_disabled_text()
        return DEVELOPER_STATE.get(language, DEVELOPER_STATE["en"])[int(enabled)]

    def refresh_text(self):
        label, tooltip, *_ = self.labels()
        self.button.setText(label)
        self.button.setToolTip(tooltip)

    def developer_enabled(self):
        return self.owner.current_config.get("developer_oscam_git_sync") is True

    def update_visibility(self):
        visible = self.developer_enabled() and self.verified
        self.button.setVisible(visible)
        if visible and self.reveal_after_verification:
            self.reveal_after_verification = False
            from PyQt6.QtCore import QTimer

            QTimer.singleShot(0, self.reveal_button)

    def reveal_button(self):
        from PyQt6.QtWidgets import QScrollArea

        if not self.button.isVisible():
            return
        for area in self.owner.findChildren(QScrollArea):
            container = area.widget()
            if container is not None and container.isAncestorOf(self.button):
                area.ensureWidgetVisible(self.button)
                break

    def configuration_changed(self):
        self.reveal_after_verification = self.developer_enabled()
        self.update_visibility()
        if self.developer_enabled() and not self.verified and self.future is None:
            self.start("verify")

    def start(self, mode, new_token=None):
        if self.future is not None or self.stop.is_set():
            return
        if (mode in ("verify", "sync")
                and self.owner.current_config.get("developer_oscam_git_sync") is not True):
            self.button.hide()
            return
        if mode in ("delete", "replace"):
            self.verified = False
            self.update_visibility()
        self.mode = mode
        self.button.setEnabled(False)
        self.future = self.pool.submit(self.run, mode, new_token)
        self.timer.start()

    def run(self, mode, new_token):
        from webif_style_transfer import Vault

        vault = Vault()
        if mode == "delete":
            vault.delete(KEYRING_ITEM)
            return
        token = new_token or vault.get(KEYRING_ITEM)
        if mode in ("verify", "test", "replace"):
            identity = verified_workflow(token)
            if new_token:
                vault.put(KEYRING_ITEM, new_token)
            return identity
        return dispatch_and_verify(token, lambda *status: self.queue.put(status), self.stop)

    def confirm(self):
        from patch_automation_dialogs import ask_confirmation

        if self.button.isHidden() or self.future is not None:
            return
        if ask_confirmation(self.owner, self.labels()[0], self.labels()[2]):
            self.start("sync")

    def log(self, message):
        if self.settings_status is not None:
            self.settings_status(message)
        self.owner.append_info(self.owner.info_text, message, "info")

    def poll(self):
        while True:
            try:
                status, run = self.queue.get_nowait()
            except Empty:
                break
            self.log(f"{self.labels()[4 if status == 'running' else 3]} #{run}")
        if not self.future.done():
            return
        self.timer.stop()
        try:
            result = self.future.result()
            if self.mode in ("verify", "test", "replace"):
                self.verified = True
                self.update_visibility()
                if self.mode != "verify":
                    self.log(self.token_labels()[4])
            elif self.mode == "delete":
                self.log(self.token_labels()[6])
            elif result:
                commit, revision = result
                self.log(f"{self.labels()[5]} · r{revision} · {commit}")
        except Exception as error:
            self.verified = False
            self.update_visibility()
            if isinstance(error, SyncError) and error.args == ("credentials",) and self.mode == "verify":
                self.future = None
                self.request_token()
                return
            message = self.token_labels()[7] if self.mode == "delete" else self.labels()[6]
            if isinstance(error, SyncError) and len(error.args) == 2 and error.args[0] == "http":
                message = f"{message} (HTTP {error.args[1]})"
            self.log(message)
        else:
            # Mirror agreement alone says nothing about the local checkout.
            if self.mode == "sync" and result:
                self.owner.start_oscam_update_check()
        finally:
            if not self.timer.isActive():
                self.future = None
                self.button.setEnabled(True)

    def request_token(self):
        from patch_automation_dialogs import request_password

        if self.future is not None:
            return
        label = self.token_labels()
        token, accepted = request_password(self.owner, label[0], label[5])
        if accepted and token.strip():
            self.start("replace", token.strip())

    def confirm_delete(self):
        from patch_automation_dialogs import ask_confirmation

        if self.future is not None:
            return
        label = self.token_labels()
        if ask_confirmation(self.owner, label[2], label[3]):
            self.start("delete")

    def close(self):
        self.timer.stop()
        self.stop.set()
        self.pool.shutdown(wait=False, cancel_futures=True)
