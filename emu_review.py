"""Read-only selection of stored GitHub targets and explicit access checks."""
import json
import re
from urllib.parse import quote
from urllib.request import Request, build_opener

from github_actions_service import (API, API_VERSION, MAX_RESPONSE, ActionsError,
                                    _NoRedirect, normalize_repository)

# Target, branch, button, idle, busy, missing credentials, unknown, read, push,
# protected, unprotected, scope of the check.
_TEXT = {
    "de": ("Repository", "Ziel-Branch", "Berechtigungen prüfen", "Noch nicht geprüft",
           "Prüfung läuft …", "Kein GitHub-Token konfiguriert.",
           "Zugriff oder Branch nicht bestätigt.", "Kein Schreibrecht im Repository",
           "Schreibrecht im Repository", "Branch geschützt", "Branch nicht geschützt",
           "Nur Ansicht. Die Prüfung liest GitHub-Rechte und Branch-Schutz. Upload bleibt gesperrt."),
    "en": ("Repository", "Target branch", "Check permissions", "Not checked yet",
           "Checking …", "No GitHub token configured.", "Access or branch not confirmed.",
           "No repository write access", "Repository write access", "Branch protected",
           "Branch unprotected", "Read only. The check reads GitHub permissions and branch protection. Upload remains disabled."),
    "it": ("Repository", "Branch di destinazione", "Verifica autorizzazioni", "Non ancora verificato",
           "Verifica in corso …", "Token GitHub non configurato.", "Accesso o branch non confermato.",
           "Nessun diritto di scrittura nel repository", "Scrittura consentita nel repository",
           "Branch protetto", "Branch non protetto",
           "Sola lettura. La verifica legge i permessi GitHub e la protezione del branch. Il caricamento resta disabilitato."),
    "pl": ("Repozytorium", "Gałąź docelowa", "Sprawdź uprawnienia", "Jeszcze nie sprawdzono",
           "Sprawdzanie …", "Nie skonfigurowano tokenu GitHub.", "Nie potwierdzono dostępu lub gałęzi.",
           "Brak prawa zapisu w repozytorium", "Prawo zapisu w repozytorium",
           "Gałąź chroniona", "Gałąź bez ochrony",
           "Tylko odczyt. Sprawdzane są uprawnienia GitHub i ochrona gałęzi. Wysyłanie pozostaje zablokowane."),
    "tr": ("Depo", "Hedef dal", "İzinleri denetle", "Henüz denetlenmedi",
           "Denetleniyor …", "GitHub erişim belirteci ayarlanmamış.", "Erişim veya dal doğrulanamadı.",
           "Depoya yazma izni yok", "Depoya yazma izni var", "Dal korumalı", "Dal korumasız",
           "Salt okunur. GitHub izinleri ve dal koruması denetlenir. Yükleme devre dışı kalır."),
    "gr": ("Αποθετήριο", "Κλάδος προορισμού", "Έλεγχος δικαιωμάτων", "Δεν έγινε ακόμη έλεγχος",
           "Έλεγχος …", "Δεν έχει οριστεί διακριτικό GitHub.", "Δεν επιβεβαιώθηκε η πρόσβαση ή ο κλάδος.",
           "Χωρίς δικαίωμα εγγραφής στο αποθετήριο", "Δικαίωμα εγγραφής στο αποθετήριο",
           "Προστατευμένος κλάδος", "Κλάδος χωρίς προστασία",
           "Μόνο ανάγνωση. Ελέγχονται τα δικαιώματα GitHub και η προστασία κλάδου. Η μεταφόρτωση παραμένει αποκλεισμένη."),
}


def labels(lang):
    return _TEXT.get("gr" if lang == "el" else lang, _TEXT["en"])


def target(repository, branch):
    if not isinstance(repository, str) or not isinstance(branch, str):
        raise ValueError
    if not repository.isprintable() or not branch.isprintable():
        raise ValueError
    repo = normalize_repository(repository)
    branch = branch.strip()
    if (not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._/-]{0,199}", branch)
            or ".." in branch or any(not part or part.startswith(".") or part.endswith((".", ".lock"))
                                     for part in branch.split("/"))):
        raise ValueError
    return repo, branch


def choices(config, profile, actions, current):
    """Deduplicate equivalent URLs, retaining distinct saved branches."""
    found = {}
    configured = set()

    def add(repo, branch, *, fallback=False):
        try:
            name, ref = target(repo, branch or "master")
        except (ActionsError, ValueError):
            return
        key = name.casefold()
        if fallback and key in configured:
            return
        found.setdefault((key, ref), (name, ref))
        configured.add(key)

    add(config.get("emu_repo_url"), config.get("emu_branch"))
    add(config.get("repo_url"), config.get("branch"))
    add(actions.get("repository"), actions.get("ref"))
    for key in ("patch_emu_repo_url", "emu_repo_url", "EMUREPO"):
        add(profile.get(key), profile.get("emu_branch"), fallback=True)
    add(current, "master", fallback=True)
    return list(found.values())


def saved_targets(owner, current):
    from application_services import ConfigStore, ServiceError
    from paths import APP_PATHS, GITHUB_CONF_FILE

    def read(path):
        try:
            return ConfigStore(path).read()
        except ServiceError:
            return {}

    config = read(GITHUB_CONF_FILE)
    actions = read(APP_PATHS.config_dir / "github_actions_preferences.json")
    return choices(config, getattr(owner, "current_config", None) or {}, actions, current)


def check_access(repo, branch, *, read_token=None, opener=None):
    """Return repository role and branch protection, never an upload authorization."""
    try:
        repo, branch = target(repo, branch)
        if read_token is None:
            from application_services import ConfigStore
            from paths import GITHUB_CONF_FILE
            token = ConfigStore(GITHUB_CONF_FILE).read().get("token")
        else:
            token = read_token()
        if not isinstance(token, str) or not token.strip():
            return "missing"
        token = token.strip()
        if not token.isascii() or not token.isprintable() or " " in token:
            return None
        fetch = opener or build_opener(_NoRedirect()).open
        root = f"{API}/repos/{repo}"

        def get(url):
            request = Request(url, method="GET", headers={
                "Authorization": "Bearer " + token, "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": API_VERSION, "User-Agent": "OSCamPatchManager"})
            with fetch(request, timeout=8) as response:
                if response.status != 200 or response.geturl() != url:
                    raise ValueError
                data = response.read(MAX_RESPONSE + 1)
            if len(data) > MAX_RESPONSE:
                raise ValueError
            return json.loads(data)

        metadata = get(root)
        if (metadata.get("full_name", "").casefold() != repo.casefold()
                or metadata.get("archived") is not False or metadata.get("disabled") is not False):
            return None
        write = metadata.get("permissions", {}).get("push")
        if type(write) is not bool:
            return None
        info = get(root + "/branches/" + quote(branch, safe=""))
        if info.get("name") != branch or type(info.get("protected")) is not bool:
            return None
        return write, info["protected"]
    except Exception:
        # Never pass HTTP diagnostics, headers or configuration data to the GUI.
        return None


def result_text(lang, result):
    text = labels(lang)
    if result == "missing":
        return text[5]
    if result is None:
        return text[6]
    write, protected = result
    return text[8 if write else 7] + " · " + text[9 if protected else 10]
