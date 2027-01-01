"""Private, explicitly requested OSCam operations. No merge or release actions."""
import base64
import hashlib
from datetime import datetime
from html import escape
import re
from time import monotonic
from urllib.parse import urlsplit

import requests
import oscam_git_sync as sync
from console_privacy import scrub, MASK

TARGETS = {
    "mirror": ("oscam-sync", "sync-oscam.yml"),
    "802": ("oscam-emu-new", "sync-gitlab.yml"),
    "803": ("oscam-emu-803", "sync-gitlab.yml"),
    "health": ("oscam-sync", "chain-health.yml"),
}
ORDER = tuple(TARGETS)
REPOS = ("oscam-sync", "oscam-git", "oscam-emu-new", "oscam-emu-803", "oscam-emu-patch")
WORDS = {
    "de": ("Revisionen prüfen", "Koordiniert starten", "Tracking aktualisieren, ggf. Prüf-PR öffnen. Kein Merge oder Release.", "Lauf aktiv oder gesperrt", "Jobprotokoll nicht verfügbar", "Zugriff und Regeln"),
    "en": ("Check revisions", "Run in sequence", "Update tracking and possibly open a review PR. No merge or release.", "Run active or locked", "Job log unavailable", "Access and rules"),
    "it": ("Verifica revisioni", "Avvia in sequenza", "Aggiorna il tracking e apri una PR se necessario. Nessun merge o rilascio.", "Esecuzione attiva o bloccata", "Log non disponibile", "Accesso e regole"),
    "es": ("Comprobar revisiones", "Ejecutar en orden", "Actualizar seguimiento y abrir una PR si procede. Sin fusión ni publicación.", "Ejecución activa o bloqueada", "Registro no disponible", "Acceso y reglas"),
    "pt": ("Verificar revisões", "Executar em sequência", "Atualizar seguimento e abrir uma PR se necessário. Sem integração ou publicação.", "Execução ativa ou bloqueada", "Registo indisponível", "Acesso e regras"),
    "pl": ("Sprawdź rewizje", "Uruchom kolejno", "Aktualizacja gałęzi i ewentualne otwarcie PR. Bez scalania i publikacji.", "Uruchomiono lub zablokowano", "Dziennik niedostępny", "Dostęp i reguły"),
    "tr": ("Revizyonları denetle", "Sırayla çalıştır", "Takibi güncelle ve gerekirse PR aç. Birleştirme ve yayın yok.", "Çalışıyor veya kilitli", "Günlük kullanılamıyor", "Erişim ve kurallar"),
    "gr": ("Έλεγχος αναθεωρήσεων", "Εκτέλεση με σειρά", "Ενημέρωση παρακολούθησης και πιθανό άνοιγμα PR. Χωρίς συγχώνευση ή δημοσίευση.", "Ενεργό ή κλειδωμένο", "Μη διαθέσιμο αρχείο καταγραφής", "Πρόσβαση και κανόνες"),
}


def words(lang):
    return WORDS.get("gr" if lang == "el" else lang, WORDS["en"])


LOGS = {
    "de": "Letzten Lauf live verfolgen", "en": "Follow latest run",
    "it": "Segui l’ultima esecuzione", "es": "Seguir la última ejecución",
    "pt": "Acompanhar a última execução", "pl": "Śledź ostatnie uruchomienie",
    "tr": "Son çalışmayı izle", "gr": "Παρακολούθηση τελευταίας εκτέλεσης",
}


def select(controller):
    from PyQt6.QtWidgets import QMenu
    from PyQt6.QtCore import QPoint
    from patch_automation_dialogs import ask_confirmation
    owner = controller.owner
    labels = words(owner.LANG)
    menu = QMenu(owner)
    font = menu.font()
    font.setPointSizeF(max(8, 10 * owner.interface_scale.percent / 100))
    menu.setFont(font)
    actions = {}
    for title,repo in (("OSCam Sync","oscam-sync"),("OSCam EMU 802","oscam-emu-new"),
                       ("OSCam EMU 803","oscam-emu-803"),("OSCam EMU Patch","oscam-emu-patch")):
        sub = menu.addMenu(title)
        sub.setFont(font)
        actions[sub.addAction(labels[0])] = ("inspect",repo)
        actions[sub.addAction(LOGS.get(owner.LANG,LOGS["en"]))] = ("observe",repo)
        for key,(target,filename) in TARGETS.items():
            if target == repo:
                actions[sub.addAction(filename)] = (key,)
        if repo=="oscam-sync":
            actions[sub.addAction(labels[0]+" · 802 + 803 + Patch")] = ()
            actions[sub.addAction(labels[1])] = ORDER
    btn = controller.button
    choice = menu.exec(btn.mapToGlobal(QPoint(0, btn.height())))
    menu.deleteLater()
    if choice in actions:
        plan = actions[choice]
        if not plan or plan[0] in ("observe","inspect"):
            controller.start("admin",plan)
            return
        summary = "\n".join(f"speedy005/{TARGETS[k][0]} · {TARGETS[k][1]} @ master" for k in plan)
        if any(k in plan for k in ("802","803")):
            summary += "\n" + labels[2]
        if ask_confirmation(owner, "GitHub Control Center", controller.labels()[2]+"\n"+summary):
            controller.start("admin", plan)


def run_url(repo, run):
    if repo not in REPOS or type(run) is not int or run < 1:
        raise sync.SyncError("workflow")
    return f"https://github.com/speedy005/{repo}/actions/runs/{run}"


def safe_link(url):
    return any(re.fullmatch(r"https://github\.com/speedy005/"+repo+r"/actions/runs/[1-9][0-9]*", url)
               for repo in REPOS)


def render(owner, level, text, link="", stamp=None):
    color = {"ok":"#53e885","warn":"#ffb347","error":"#ff6363","log":"#dddddd"}.get(level,"#60dfff")
    clean = escape(scrub(text, owner.current_config))
    if link and safe_link(link):
        clean += f' <a style="color:#65baff" href="{link}">GitHub ↗</a>'
    stamp = stamp or datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S")
    owner.info_text.append_fragment(f'<span style="color:{color}">[{stamp}] {clean}</span>')


def safe_output(text, token):
    text = re.sub(r"\x1b\[[0-9;]*[a-zA-Z]", "", text.replace(token, MASK))
    if re.search(r"(?i)\b(?:env|set-env|export|add-mask)[: ]|\b[A-Z_][A-Z_0-9]*(?:KEY|PASS|AUTH|PWD|SIGNATURE)\s*[:=]|\bAKIA[A-Z0-9]{16}\b",text):
        return MASK
    text = re.sub(r"https?://\S+\?\S+", MASK, text)
    if re.search(r"(?i)authorization|password|credential|secret|token|cookie|github_pat_|bearer |private key|::add-mask::|::set-output|[A-Za-z0-9+/=_-]{48,}",text):
        return MASK
    return scrub(text)


def job_log(token, path, emit, alive):
    # The short-lived signed URL must never reach the console, netrc or a second redirect.
    headers = {"Authorization": "Bearer "+token, "X-GitHub-Api-Version":"2026-03-10"}
    opts = dict(timeout=(5,10), allow_redirects=False, auth=sync._explicit_auth, stream=True)
    with requests.get("https://api.github.com"+path, headers=headers, **opts) as response:
        if response.status_code != 302:
            raise sync.SyncError("logs")
        url = response.headers["Location"]
        parts = urlsplit(url)
        if parts.scheme!="https" or not re.fullmatch(r"[a-z0-9.-]+\.(?:blob\.core\.windows\.net|actions\.githubusercontent\.com)",parts.netloc):
            raise sync.SyncError("logs")
    with requests.get(url, **opts) as stream:
        if stream.status_code != 200:
            raise sync.SyncError("logs")
        size = 0
        pending = b""
        private = False
        for chunk in stream.iter_content(16384):
            if not alive():
                return
            size += len(chunk)
            if size > 8388608:
                raise sync.SyncError("logs")
            lines = (pending+chunk).split(b"\n")
            pending = lines.pop()
            if len(pending)>65536:
                raise sync.SyncError("logs")
            for raw in lines:
                line = raw.decode("utf8","replace").rstrip()
                private |= "-----BEGIN" in line
                if private:
                    private = "-----END" not in line
                    continue
                emit("error" if "##[error]" in line else "warn" if "##[warning]" in line else "log",
                     safe_output(line,token))
        if pending and not private and b"-----BEGIN" not in pending:
            emit("log",safe_output(pending.decode("utf8","replace"),token))


def jobs(token, root, run, cache, emit, alive, lang):
    for page in range(1,101):
        data = sync._api(token,"GET",root+f"/actions/runs/{run}/jobs",params={"per_page":100,"page":page})
        for row in data["jobs"]:
            jid = row["id"]
            if type(jid) is not int or jid < 1 or row["run_id"] != run:
                raise sync.SyncError("workflow")
            steps = row.get("steps",())
            for step in (row,*steps):
                key = (jid,step.get("number"))
                state = step.get("conclusion") or step["status"]
                if cache.get(key)==state:
                    continue
                cache[key]=state
                stamp = step.get("completed_at") or step.get("started_at") or ""
                level = {"success":"ok","failure":"error","cancelled":"warn","timed_out":"error"}.get(state,"info")
                progress = f"{key[1]}/{len(steps)}" if key[1] else ""
                emit(level,safe_output(f"#{run} · {jid} · {progress} · {stamp} · {step['name']} · {state}",token))
            if row["status"]=="completed" and jid not in cache and alive():
                try:
                    job_log(token,root+f"/actions/jobs/{jid}/logs",emit,alive)
                    cache[jid]=True
                except (requests.RequestException,KeyError,ValueError,sync.SyncError):
                    if jid not in cache:
                        emit("warn",f"{jid} · {words(lang)[4]}")
                    cache[jid]=False
        if page*100>=data["total_count"]:
            return
    raise sync.SyncError("workflow")


def preflight(token, key):
    repo, file = TARGETS[key]
    root = f"/repos/speedy005/{repo}"
    workflow = ".github/workflows/"+file
    wid = sync.verified_workflow(token, root, workflow)
    source = sync._api(None,"GET",root+"/contents/"+workflow,params={"ref":"master"})
    body = base64.b64decode(source["content"]).decode("utf8")
    if (source.get("encoding")!="base64" or not re.search(r"(?m)^on:\s*\n(?:[ \t].*\n)*?[ \t]+workflow_dispatch\s*:",body)
            or re.search(r"(?i)gh\s+(?:release|pr\s+merge|workflow\s+run)|create-release|action-gh-release|/dispatches|/releases|git\s+push[^\n]*(?:--tags|refs/tags|:master|refs/heads/master)|oscam-emu-patch\.git",body)):
        raise sync.SyncError("workflow")
    return root, workflow, wid, hashlib.sha256(body.encode()).digest()


def ensure_idle(token, root, wid):
    for status in ("in_progress","queued","waiting","pending","requested"):
        reply = sync._api(token,"GET",root+f"/actions/workflows/{wid}/runs",
                          params={"status":status,"per_page":1})
        if type(reply.get("total_count")) is not int or reply["total_count"]!=0 or reply.get("workflow_runs")!=[]:
            raise sync.SyncError("busy")


def dispatch(token, key, expected, emit, alive, stop, lang):
    root, workflow, wid, _ = expected
    repo, file = TARGETS[key]
    ensure_idle(token,root,wid)
    if not alive() or preflight(token,key)!=expected or not alive():
        raise sync.SyncError("cancelled")
    result = sync._api(token,"POST",root+f"/actions/workflows/{wid}/dispatches",payload={"ref":"master"})
    run = result.get("workflow_run_id")
    url = run_url(repo,run)
    prefix = f"{repo} · {file} · #{run}"
    emit("info",prefix,url)
    cache = {}
    deadline = monotonic()+900
    previous = None
    while alive() and monotonic()<deadline:
        row = sync._api(token,"GET",root+f"/actions/runs/{run}")
        if (row.get("id")!=run or row.get("workflow_id")!=wid or row.get("path")!=workflow
                or row.get("head_branch")!="master" or row.get("event")!="workflow_dispatch"
                or row.get("actor",{}).get("id")!=sync.ACCOUNT_ID
                or row.get("repository",{}).get("full_name")!=f"speedy005/{repo}"
                or not re.fullmatch("[0-9a-f]{40}",row.get("head_sha",""))):
            raise sync.SyncError("workflow")
        state = row["status"]
        if state not in ("queued","pending","requested","waiting","in_progress","completed"):
            raise sync.SyncError("workflow")
        if state!=previous:
            emit("info",f"{prefix} · {row['head_sha']} · {state}",url)
            previous=state
        try:
            jobs(token,root,run,cache,emit,alive,lang)
        except (sync.SyncError,KeyError,ValueError,TypeError):
            if not cache.get("warned"):
                emit("warn",words(lang)[4],url)
                cache["warned"]=True
        if state=="completed":
            conclusion = row.get("conclusion")
            if conclusion!="success":
                emit("error",prefix+" · "+safe_output(str(conclusion),token),url)
                raise sync.SyncError("failed")
            emit("ok",prefix+" · success",url)
            return
        stop.wait(4)
    raise sync.SyncError("timeout" if alive() else "cancelled")


def revisions(commit, emit, stop, *, patches_only=False):
    from emu_compatibility import metadata
    def report(_, text):
        repo = next((name for name in REPOS if name+" · " in text),None)
        run = re.search(r" · #([1-9][0-9]*) · ",text) if ".yml" in text else None
        link = run_url(repo,int(run[1])) if repo and run else ""
        emit("warn" if text.endswith("?") or "≠" in text else "info",text,link)
    if not patches_only:
        sync.chain_status(commit or "?"*40, report, stop)
    for version, repo, name in sync.EMU_TARGETS:
        if stop.is_set():
            return
        try:
            path = "/repos/speedy005/oscam-emu-patch"
            row = sync._api(None,"GET",path+"/contents/"+name,params={"ref":"master"})
            sha = row["sha"]
            if not re.fullmatch("[a-f0-9]{40}",sha):
                raise ValueError()
            if row.get("encoding")!="base64":
                row = sync._api(None,"GET",path+"/git/blobs/"+sha)
            data = base64.b64decode(row["content"])
            if hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()!=sha:
                raise ValueError()
            patch = metadata(data,name)
            if str(patch.emu)!=version:
                raise ValueError()
            emit("info",f"oscam-emu-patch · EMU {version} · r{patch.revision} · {sha}")
        except (ValueError,TypeError,sync.SyncError,KeyError):
            emit("warn",f"oscam-emu-patch · EMU {version} · ?")


def mirror_snapshot(emit,lang):
    from oscam_revision import inspect_revision, matched_online_sources, comparison_reason
    from paths import find_git_executable
    result = inspect_revision(None,find_git_executable(),require_master=True)
    label = "Streamboard ↔ speedy005/oscam-git"
    if matched_online_sources(result):
        emit("ok",f"{label} · r{result.remote_rev} · {result.remote}")
    else:
        emit("warn",f"{label} · {comparison_reason(result,lang)}")


def repository_action(token, action, repo, emit, alive, stop, lang):
    root = f"/repos/{sync.LOGIN}/{repo}"
    info = sync._api(token,"GET",root)
    if (info.get("full_name")!=f"{sync.LOGIN}/{repo}"
            or info.get("owner",{}).get("id")!=sync.ACCOUNT_ID
            or info.get("permissions",{}).get("push") is not True):
        raise sync.SyncError("permission")
    if not alive():
        return
    if repo=="oscam-sync":
        mirror_snapshot(emit,lang)
    if action=="inspect":
        from oscam_revision import inspect_revision, matched_online_sources, comparison_reason
        from paths import find_git_executable
        branch = info["default_branch"]
        if not re.fullmatch(r"[a-zA-Z0-9_-]+",branch):
            raise sync.SyncError("metadata")
        for ref in ([branch,sync.TRACKING] if repo in ("oscam-emu-new","oscam-emu-803") else [branch]):
            sha = sync._api(token,"GET",root+"/git/ref/heads/"+ref)["object"]["sha"]
            if not re.fullmatch("[a-f0-9]{40}",sha):
                raise sync.SyncError("metadata")
            emit("info",f"{repo} · {ref} · {sha}")
        if repo=="oscam-emu-patch":
            revisions(None,emit,stop,patches_only=True)
        elif repo!="oscam-sync":
            result = inspect_revision(None,find_git_executable(),require_master=True)
            if matched_online_sources(result):
                match = sha==result.remote
                emit("ok" if match else "warn",f"Streamboard · r{result.remote_rev} · {result.remote} "
                     + ("✓" if match else "≠ "+repo))
            else:
                emit("warn",comparison_reason(result,lang))
        return
    rows = sync._api(token,"GET",root+"/actions/runs",params={"per_page":1})["workflow_runs"]
    if not rows:
        emit("info",repo+" · —")
        return
    run = rows[0]["id"]
    link = run_url(repo,run)
    cache = {}
    deadline = monotonic()+900
    previous = None
    while alive() and monotonic()<deadline:
        row = sync._api(token,"GET",root+f"/actions/runs/{run}")
        if (row.get("id")!=run or row.get("repository",{}).get("full_name")!=f"{sync.LOGIN}/{repo}"
                or not re.fullmatch("[0-9a-f]{40}",row.get("head_sha",""))):
            raise sync.SyncError("workflow")
        state = row["status"]
        if state!=previous:
            emit("info",safe_output(f"{repo} · #{run} · {row['head_sha']} · {state}",token),link)
            previous=state
        jobs(token,root,run,cache,emit,alive,lang)
        if state=="completed":
            outcome = row.get("conclusion")
            emit("ok" if outcome=="success" else "error",safe_output(f"{repo} · #{run} · {outcome}",token),link)
            return
        stop.wait(4)
    if alive():
        raise sync.SyncError("timeout")


def execute(token, plan, emit, alive, stop, lang):
    from PyQt6.QtCore import QLockFile
    from paths import CONFIG_FILE
    individual = isinstance(plan,tuple) and len(plan)==2 and plan[0] in ("inspect","observe") and plan[1] in REPOS
    if not individual and plan not in ((),ORDER,*((k,) for k in ORDER)):
        raise sync.SyncError("workflow")
    lock = QLockFile(CONFIG_FILE+".oscam-sync.lock")
    lock.setStaleLockTime(0)
    if not lock.tryLock(0):
        raise sync.SyncError("busy")
    try:
        sync.verified_workflow(token)
        if not alive():
            return
        if individual:
            return repository_action(token,*plan,emit,alive,stop,lang)
        if not plan:
            from oscam_revision import inspect_revision, comparison_reason, lag_notice, matched_online_sources
            from paths import find_git_executable
            result = inspect_revision(None,find_git_executable(),require_master=True)
            if matched_online_sources(result):
                emit("ok",f"Streamboard = speedy005/oscam-git · r{result.remote_rev} · {result.remote}")
            else:
                emit("warn",lag_notice(result,lang) or comparison_reason(result,lang))
            revisions(result.remote, emit, stop)
            emit("info","✓ "+words(lang)[0])
            return
        emit("info"," → ".join(TARGETS[k][0]+"/"+TARGETS[k][1] for k in plan))
        checked = {}
        for k in plan:
            if not alive():
                return
            emit("info",f"GET · speedy005/{TARGETS[k][0]} · {TARGETS[k][1]}")
            checked[k] = preflight(token,k)
            ensure_idle(token,checked[k][0],checked[k][2])
        for key in plan:
            if not alive():
                return
            emit("info",f"speedy005/{TARGETS[key][0]} · {TARGETS[key][1]}")
            if key in ("802","803"):
                commit, revision = sync.verify_synced_revision()
                emit("ok",f"oscam-git · r{revision} · {commit}")
            current = checked[key]
            dispatch(token,key,current,emit,alive,stop,lang)
            if not alive():
                return
            if key=="health" and len(plan)==1:
                mirror_snapshot(emit,lang)
                emit("ok","chain-health.yml · ✓")
                return
            commit, revision = sync.verify_synced_revision()
            emit("ok",f"Streamboard = speedy005/oscam-git · r{revision} · {commit}")
            if key in ("802","803"):
                ref = sync._api(None,"GET",current[0]+"/git/ref/heads/"+sync.TRACKING)
                if ref["object"]["sha"]!=commit:
                    raise sync.SyncError("mirror")
                emit("ok",f"EMU {key} · {sync.TRACKING} · r{revision} · {commit}")
        revisions(commit,emit,stop)
        return commit,revision
    finally:
        lock.unlock()
