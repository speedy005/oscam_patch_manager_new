"""Authenticated developer-only access to the OSCam mirror workflow."""

import base64
from concurrent.futures import ThreadPoolExecutor
from queue import Empty, SimpleQueue
import re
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


def _explicit_auth(request):
    # Prevent requests from substituting credentials from a local netrc file.
    return request


def _api(token, method, path, *, payload=None, params=None):
    headers = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2026-03-10"}
    if token is not None:
        headers["Authorization"] = f"Bearer {token}"
    try:
        with requests.request(
            method, "https://api.github.com" + path, json=payload, params=params, headers=headers,
            timeout=(5, 10), allow_redirects=False, auth=_explicit_auth,
        ) as response:
            if response.status_code != 200:
                if response.status_code in (403, 429):
                    if (response.status_code == 429 or response.headers.get("X-RateLimit-Remaining") == "0"
                            or "Retry-After" in response.headers):
                        raise SyncError("rate", response.status_code)
                    if method == "POST":
                        raise SyncError("dispatch_denied", response.status_code)
                raise SyncError("http", response.status_code)
            return response.json()
    except (requests.RequestException, ValueError):
        raise SyncError("network") from None


def verified_workflow(token, repository=REPOSITORY, workflow_path=WORKFLOW):
    from sync_admin import TARGETS
    if (repository, workflow_path) not in {
            (f"/repos/{LOGIN}/{repo}", ".github/workflows/"+name) for repo,name in TARGETS.values()}:
        raise SyncError("workflow")
    if not token:
        raise SyncError("credentials")
    if not re.fullmatch(r"github_pat_[A-Za-z0-9_]+", token):
        raise SyncError("token_type")
    account = _api(token, "GET", "/user")
    if account.get("login") != LOGIN or account.get("id") != ACCOUNT_ID:
        raise SyncError("identity")
    repo = _api(token, "GET", repository)
    if (repo.get("full_name") != repository.removeprefix("/repos/")
            or repo.get("owner", {}).get("id") != ACCOUNT_ID
            or repo.get("default_branch") != REF):
        raise SyncError("identity")
    if repo.get("permissions", {}).get("push") is not True:
        raise SyncError("permission")
    endpoint = repository + "/actions/workflows/" + workflow_path.rsplit("/", 1)[1]
    workflow = _api(token, "GET", endpoint)
    identity = workflow.get("id")
    if (type(identity) is not int or identity < 1
            or workflow.get("path") != workflow_path or workflow.get("state") != "active"):
        raise SyncError("workflow")
    # The workflow is public. Read its definition without requiring a Contents
    # permission on the Actions token.
    source = _api(None, "GET", repository + "/contents/" + workflow_path, params={"ref": REF})
    if source.get("encoding") != "base64" or not re.search(
        rb"(?m)^[ \t]+workflow_dispatch[ \t]*:",
        base64.b64decode(source.get("content", "")),
    ):
        raise SyncError("workflow")
    return identity


def verify_synced_revision():
    from oscam_revision import inspect_revision
    from paths import find_git_executable

    # No local checkout is required to verify the two public tips. The workflow
    # still requires the canonical CS_VERSION declaration and two stable reads.
    result = inspect_revision(None, find_git_executable(), sync=True, require_master=True)
    if (result.state != "local" or not result.remote or not result.remote_rev
            or result.heads != (result.remote, result.remote)):
        raise SyncError("mirror")
    return result.remote, result.remote_rev


def dispatch_and_verify(token, report, stop, *, access=None):
    identity = verified_workflow(token)
    if stop.is_set() or (access is not None and not access.is_set()):
        return
    reply = _api(token, "POST", REPOSITORY + f"/actions/workflows/{identity}/dispatches",
                 payload={"ref": REF})
    run = reply.get("workflow_run_id")
    if type(run) is not int or run < 1:
        raise SyncError("workflow")
    report("dispatch", run)
    last_status = None
    deadline = monotonic() + 900
    while not stop.is_set() and monotonic() < deadline:
        status = _api(token, "GET", REPOSITORY + f"/actions/runs/{run}")
        if (status.get("id") != run or status.get("workflow_id") != identity
                or status.get("repository", {}).get("full_name") != REPOSITORY.removeprefix("/repos/")
                or status.get("path") != WORKFLOW
                or status.get("event") != "workflow_dispatch"
                or status.get("head_branch") != REF
                or status.get("actor", {}).get("id") != ACCOUNT_ID):
            raise SyncError("workflow")
        state = status.get("status")
        if state == "completed":
            conclusion = status.get("conclusion")
            if conclusion in {"success", "failure", "cancelled", "timed_out", "skipped", "action_required", "neutral", "stale"}:
                report("snapshot", f"sync-oscam.yml #{run} · {conclusion}")
            if conclusion != "success":
                raise SyncError("failed")
            result = verify_synced_revision()
            report("snapshot", f"oscam-git · {REF} · r{result[1]} · {result[0]}")
            chain_status(result[0], report, stop)
            return result
        if state != last_status and state in {"queued", "in_progress", "waiting", "pending"}:
            report("running" if state == "in_progress" else "queued", run)
            last_status = state
        stop.wait(4)
    if not stop.is_set():
        raise SyncError("timeout")


# The production schedules own tracking, PRs and publication. Only read their
# public state. Never reuse the mirror token for another repository.
EMU_TARGETS = (("802", "oscam-emu-new", "oscam-emu.patch"),
               ("803", "oscam-emu-803", "oscam-emu-803.patch"))
TRACKING = "oscam-gitlab"


def chain_status(commit, report, stop):
    deadline = monotonic() + 30

    def read(repo, path, **params):
        if stop.is_set() or monotonic() >= deadline:
            raise SyncError("cancelled")
        return _api(None, "GET", f"/repos/{LOGIN}/{repo}/{path}", params=params or None)

    def sha(value):
        if not re.fullmatch("[0-9a-f]{40}", value):
            raise SyncError("metadata")
        return value

    def show(label, query):
        if stop.is_set():
            return
        try:
            value = query()
        except (SyncError, ValueError, KeyError, TypeError, IndexError, AttributeError):
            value = "?"
        if not stop.is_set():
            report("snapshot", f"{label} · {value}")

    def latest(repo, filename, branch=REF, **filters):
        if branch:
            filters["branch"] = branch
        rows = read(repo, f"actions/workflows/{filename}/runs", per_page=1, **filters)
        if not rows["workflow_runs"]:
            return "—"
        row = rows["workflow_runs"][0]
        if (row["path"] != ".github/workflows/" + filename
                or row["repository"]["full_name"] != f"{LOGIN}/{repo}"
                or (branch and row["head_branch"] != branch)
                or ("head_sha" in filters and row["head_sha"] != filters["head_sha"])
                or type(row["id"]) is not int):
            raise SyncError("metadata")
        state = row["conclusion"] if row["status"] == "completed" else row["status"]
        if not re.fullmatch("[a-z_]{1,32}", state):
            raise SyncError("metadata")
        return f"#{row['id']} · {state} · {sha(row['head_sha'])[:12]}"

    def pulls(repo):
        rows = read(repo, "pulls", state="open", base=REF, head=f"{LOGIN}:{TRACKING}")
        ids = []
        for pr in rows:
            if (pr["head"]["repo"]["full_name"] != f"{LOGIN}/{repo}"
                    or pr["head"]["ref"] != TRACKING or pr["base"]["ref"] != REF
                    or type(pr["number"]) is not int):
                raise SyncError("metadata")
            ids.append(f"#{pr['number']} " + ("draft" if pr["draft"] else "open"))
        return ", ".join(ids) or "—"

    def tracking(repo):
        tip = sha(read(repo, "git/ref/heads/" + TRACKING)["object"]["sha"])
        return f"{tip[:12]} {'=' if tip == commit else '≠'} oscam-git@{commit[:12]}"

    def patch_run(repo):
        head = sha(read(repo, "git/ref/heads/" + REF)["object"]["sha"])
        return latest(repo, "create-patch.yml", head_sha=head)

    show("oscam-sync · chain-health.yml", lambda: latest("oscam-sync", "chain-health.yml"))
    for version, repo, filename in EMU_TARGETS:
        prefix = f"EMU {version} · {repo} · "
        show(prefix + TRACKING, lambda: tracking(repo))
        show(prefix + "sync-gitlab.yml", lambda: latest(repo, "sync-gitlab.yml"))
        show(prefix + "PR", lambda: pulls(repo))
        show(prefix + "phase6-observe.yml", lambda: latest(
            repo, "phase6-observe.yml", TRACKING, event="pull_request"))
        show(prefix + "create-patch.yml @master", lambda: patch_run(repo))
        show("oscam-emu-patch · " + filename + " · blob",
             lambda: sha(read("oscam-emu-patch", "contents/" + filename, ref=REF)["sha"])[:12])


# Label, tooltip, confirmation, queued, running, success, failure.
TEXT = {
    "es": ("GitHub Control Center", "Comprobar revisiones y controlar flujos de GitHub",
           "¿Iniciar los flujos seleccionados en GitHub?", "En cola", "En ejecución",
           "Réplica verificada", "Error de sincronización"),
    "pt": ("GitHub Control Center", "Verificar revisões e controlar fluxos do GitHub",
           "Iniciar os fluxos selecionados no GitHub?", "Em espera", "Em execução",
           "Espelho verificado", "Falha na sincronização"),
    "de": ("GitHub Control Center", "Streamboard und GitHub-Mirror synchronisieren",
           "OSCam-Synchronisierung auf GitHub starten?", "Lauf wartet", "Lauf aktiv",
           "Mirror bestätigt", "Synchronisierung fehlgeschlagen"),
    "en": ("GitHub Control Center", "Synchronize Streamboard and the GitHub mirror",
           "Start OSCam synchronization on GitHub?", "Run queued", "Run in progress",
           "Mirror verified", "Synchronization failed"),
    "it": ("GitHub Control Center", "Sincronizza Streamboard e il mirror GitHub",
           "Avviare la sincronizzazione OSCam su GitHub?", "Esecuzione in coda",
           "Esecuzione in corso", "Mirror verificato", "Sincronizzazione non riuscita"),
    "pl": ("GitHub Control Center", "Synchronizuj Streamboard i kopię GitHub",
           "Rozpocząć synchronizację OSCam na GitHub?", "Zadanie w kolejce",
           "Zadanie trwa", "Kopia zweryfikowana", "Synchronizacja nie powiodła się"),
    "tr": ("GitHub Control Center", "Streamboard ile GitHub aynasını eşitle",
           "GitHub’da OSCam eşitlemesi başlatılsın mı?", "Çalışma sırada",
           "Çalışma sürüyor", "Ayna doğrulandı", "Eşitleme başarısız"),
    "el": ("GitHub Control Center", "Συγχρονισμός Streamboard και αντιγράφου GitHub",
           "Να ξεκινήσει ο συγχρονισμός OSCam στο GitHub;", "Εκτέλεση σε αναμονή",
           "Εκτέλεση σε εξέλιξη", "Το αντίγραφο επαληθεύτηκε", "Αποτυχία συγχρονισμού"),
}


# Change token, connection test, remove token, confirmation, success, setup guidance.
TOKEN_TEXT = {
    "es": ("Introducir o cambiar el token", "Probar conexión", "Eliminar token",
           "¿Eliminar el token de GitHub guardado?", "Cuenta y flujo de trabajo verificados",
           "Token específico para speedy005/oscam-sync con permisos de lectura y escritura en Actions.",
           "Token de GitHub eliminado", "No se pudo eliminar el token de GitHub"),
    "pt": ("Introduzir ou alterar o token", "Testar ligação", "Eliminar token",
           "Eliminar o token do GitHub guardado?", "Conta e fluxo de trabalho verificados",
           "Token específico para speedy005/oscam-sync com permissões de leitura e escrita em Actions.",
           "Token do GitHub eliminado", "Não foi possível eliminar o token do GitHub"),
    "de": ("Token eingeben oder ändern", "Verbindung testen", "Token löschen",
           "Gespeichertes GitHub-Token löschen?", "Konto und Workflow geprüft",
           "Separates Fine-grained Token für speedy005/oscam-sync mit Actions: Lesen und Schreiben.",
           "GitHub-Token gelöscht", "GitHub-Token konnte nicht gelöscht werden"),
    "en": ("Enter or change token", "Test connection", "Delete token",
           "Delete the saved GitHub token?", "Account and workflow verified",
           "Use a separate fine-grained token for speedy005/oscam-sync with Actions: Read and write.",
           "GitHub token deleted", "Could not delete the GitHub token"),
    "it": ("Inserisci o modifica il token", "Verifica connessione", "Elimina il token",
           "Eliminare il token GitHub salvato?", "Account e workflow verificati",
           "Usa un token con autorizzazioni specifiche per speedy005/oscam-sync con Actions: lettura e scrittura.",
           "Token GitHub eliminato", "Impossibile eliminare il token GitHub"),
    "pl": ("Wprowadź lub zmień token", "Sprawdź połączenie", "Usuń token",
           "Usunąć zapisany token GitHub?", "Zweryfikowano konto i workflow",
           "Użyj osobnego tokena szczegółowego dla speedy005/oscam-sync z uprawnieniami Actions: odczyt i zapis.",
           "Usunięto token GitHub", "Nie udało się usunąć tokena GitHub"),
    "tr": ("Belirteç gir veya değiştir", "Bağlantıyı sına", "Belirteci sil",
           "Kayıtlı GitHub belirteci silinsin mi?", "Hesap ve iş akışı doğrulandı",
           "speedy005/oscam-sync için Actions okuma ve yazma izni olan ayrı bir ayrıntılı belirteç kullanın.",
           "GitHub belirteci silindi", "GitHub belirteci silinemedi"),
    "el": ("Εισαγωγή ή αλλαγή διακριτικού", "Δοκιμή σύνδεσης", "Διαγραφή διακριτικού",
           "Να διαγραφεί το αποθηκευμένο διακριτικό GitHub;", "Επαληθεύτηκαν ο λογαριασμός και η ροή εργασίας",
           "Χρησιμοποιήστε ξεχωριστό διακριτικό για το speedy005/oscam-sync με δικαιώματα Actions ανάγνωσης και εγγραφής.",
           "Το διακριτικό GitHub διαγράφηκε", "Η διαγραφή του διακριτικού GitHub απέτυχε"),
}


DEVELOPER_DISABLED = {
    "es": "Cuenta y flujo verificados. Activa el modo de desarrollador y guarda para mostrar GitHub Control Center.",
    "pt": "Conta e fluxo verificados. Ative o modo de programador e guarde para mostrar GitHub Control Center.",
    "de": "Konto und Workflow geprüft. Entwicklermodus aktivieren und speichern, um GitHub Control Center einzublenden.",
    "en": "Account and workflow verified. Enable developer mode and save to show GitHub Control Center.",
    "it": "Account e workflow verificati. Attiva la modalità sviluppatore e salva per mostrare GitHub Control Center.",
    "pl": "Zweryfikowano konto i workflow. Włącz tryb dewelopera i zapisz, aby wyświetlić GitHub Control Center.",
    "tr": "Hesap ve iş akışı doğrulandı. GitHub Control Center'i göstermek için geliştirici modunu etkinleştirip kaydedin.",
    "el": "Επαληθεύτηκαν ο λογαριασμός και η ροή εργασίας. Ενεργοποιήστε τη λειτουργία προγραμματιστή και αποθηκεύστε για να εμφανιστεί το GitHub Control Center.",
}


DEVELOPER_STATE = {
    "es": ("El modo de desarrollador está desactivado.", "Es necesario verificar la cuenta."),
    "pt": ("O modo de programador está desativado.", "É necessário verificar a conta."),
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
        self.access = Event()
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
        self.recheck = QTimer(owner)
        self.recheck.setInterval(300000)
        self.recheck.timeout.connect(self.revalidate)
        self.recheck.start()
        self.start("verify")

    def revalidate(self):
        if self.future is None and self.verified:
            self.verified = False
            self.update_visibility()
            if self.developer_enabled():
                self.start("refresh")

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
        if self.owner.current_config.get("developer_oscam_git_sync") is not True:
            return False
        # A stale window cannot re-enable a preference disabled in another window.
        from application_services import ConfigStore
        from paths import CONFIG_FILE
        try:
            return ConfigStore(CONFIG_FILE).read().get("developer_oscam_git_sync") is True
        except (OSError, RuntimeError, ValueError):
            return False

    def update_visibility(self):
        visible = self.developer_enabled() and self.verified
        self.button.setVisible(visible)
        control = getattr(self, "preference_control", None)
        if control is not None:
            control.setVisible(self.verified)
        grid = getattr(self.owner, "_options_grid_reflow", None)
        if grid is not None:
            grid.reflow()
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
        if not self.reveal_after_verification:
            self.access.clear()
            self.verified = False
        self.update_visibility()
        if self.developer_enabled() and not self.verified and self.future is None:
            self.start("verify")

    def start(self, mode, new_token=None):
        if mode not in ("menu","admin","verify","refresh","test","replace","delete"):
            return
        if self.future is not None or self.stop.is_set():
            return
        if mode in ("verify", "refresh", "sync", "admin", "menu") and not self.developer_enabled():
            self.verified = False
            self.access.clear()
            self.update_visibility()
            return
        if mode in ("menu","admin") and not self.verified:
            return
        if mode in ("delete", "replace", "test", "verify"):
            self.verified = False
            self.update_visibility()
        self.access.set()
        self.language = self.owner.LANG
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
        if mode == "admin":
            import sync_admin
            def alive():
                return not self.stop.is_set() and self.access.is_set() and self.developer_enabled()
            def emit(level, text, url=""):
                from datetime import datetime
                stamp = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S")
                while self.queue.qsize()>500 and not self.stop.wait(.05) and self.access.is_set():
                    pass
                if self.access.is_set() and not self.stop.is_set():
                    self.queue.put(("admin",(level,text,url,stamp)))
            return sync_admin.execute(vault.get(KEYRING_ITEM),new_token,emit,alive,self.stop,self.language)
        token = new_token or vault.get(KEYRING_ITEM)
        if mode in ("verify", "refresh", "test", "replace", "menu"):
            identity = verified_workflow(token)
            if new_token:
                vault.put(KEYRING_ITEM, new_token)
            return identity
        raise SyncError("workflow")

    def confirm(self):
        if not self.button.isHidden() and self.verified and self.future is None and self.developer_enabled():
            self.start("menu")

    def open_verified_menu(self):
        import sync_admin
        if (not self.stop.is_set() and self.verified and self.future is None
                and self.button.isVisible() and self.developer_enabled()):
            sync_admin.select(self)

    def log(self, message):
        if self.settings_status is not None:
            self.settings_status(message)
        self.owner.append_info(self.owner.info_text, message, "info")

    def poll(self):
        if self.future is None:
            return
        if not self.future.done() and self.queue.empty():
            return
        if self.mode in ("verify", "refresh", "sync", "admin", "menu") and not self.developer_enabled():
            self.access.clear()
            self.verified = False
            self.button.hide()
        for _ in range(80):
            try:
                status, run = self.queue.get_nowait()
            except Empty:
                break
            if not self.access.is_set():
                continue
            if status == "admin":
                from sync_admin import render
                render(self.owner,*run)
                continue
            if status == "snapshot":
                self.log(run)
                continue
            if status == "dispatch":
                self.log(f"{LOGIN}/oscam-sync · sync-oscam.yml @ {REF} · #{run}")
                continue
            self.log(f"{self.labels()[4 if status == 'running' else 3]} #{run}")
        if not self.future.done() or not self.queue.empty():
            return
        self.timer.stop()
        if not self.access.is_set():
            self.future = None
            self.button.setEnabled(True)
            if self.developer_enabled():
                self.start("verify")
            return
        try:
            result = self.future.result()
            if self.mode in ("verify", "refresh", "test", "replace", "menu"):
                self.verified = True
                self.update_visibility()
                if self.mode == "menu":
                    from PyQt6.QtCore import QTimer
                    QTimer.singleShot(0,self.open_verified_menu)
                elif self.mode not in ("verify", "refresh"):
                    self.log(self.token_labels()[4])
            elif self.mode == "delete":
                self.log(self.token_labels()[6])
            elif self.mode == "admin":
                from sync_admin import render
                if result:
                    render(self.owner,"ok","✓ "+self.labels()[5])
            elif result:
                commit, revision = result
                self.log(f"{self.labels()[5]} · r{revision} · {commit}")
        except Exception as error:
            if isinstance(error, SyncError) and error.args == ("busy",) and self.mode == "admin":
                from sync_admin import render, words
                render(self.owner,"warn",words(self.language)[3])
                return
            self.verified = False
            self.update_visibility()
            if self.mode in ("verify","refresh") and isinstance(error, SyncError) and error.args[:1] in (("credentials",),("identity",),("token_type",),("permission",)):
                self.future = None
                return
            message = self.token_labels()[7] if self.mode == "delete" else self.labels()[6]
            if (isinstance(error, SyncError) and len(error.args) == 2
                    and error.args[0] in ("http", "rate", "dispatch_denied")):
                message = f"{message} (HTTP {error.args[1]})"
            if isinstance(error, SyncError) and error.args:
                reason = error.args[0]
                if reason in {"permission", "identity", "credentials", "token_type", "workflow", "mirror", "timeout", "network"}:
                    message += f" · {reason}"
                if reason == "permission" and self.mode != "admin":
                    message += " · speedy005/oscam-sync · permissions.push"
                elif reason == "dispatch_denied":
                    message += " · POST workflow_dispatch · Actions: write?"
                elif reason == "rate":
                    message += " · GitHub API rate limit"
            if self.mode == "admin":
                from sync_admin import render
                render(self.owner,"error",message)
            else:
                self.log(message)
        else:
            # Mirror agreement alone says nothing about the local checkout.
            if self.mode in ("sync","admin") and result:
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
        self.recheck.stop()
        self.access.clear()
        self.stop.set()
        self.pool.shutdown(wait=False, cancel_futures=True)
