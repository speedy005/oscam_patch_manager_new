"""Public, anonymous GETs. No dependency on the private workflow controller."""
import base64
import hashlib
import json
import re
from concurrent.futures import ThreadPoolExecutor
from urllib.request import Request, build_opener
from github_actions_service import (API, API_VERSION, ActionsError, MAX_RESPONSE,
                                    PublicGitHubActionsService, _NoRedirect)
from patch_names import published_patch_version

TEXT = {
'de': 'Veröffentlicht|Sicherheitsfreigabe ausstehend|Workflow fehlgeschlagen|Freigabestatus unklar|Erfolgreich|In Arbeit|Kein Lauf|Nicht verfügbar|Aktion erforderlich|Abgebrochen|Zeitlimit überschritten|Übersprungen',
'en': 'Published|Security approval pending|Workflow failed|Approval status unknown|Succeeded|In progress|No run|Unavailable|Action required|Cancelled|Timed out|Skipped',
'es': 'Publicado|Aprobación de seguridad pendiente|Falló el flujo|Aprobación sin confirmar|Correcto|En curso|Sin ejecuciones|No disponible|Acción necesaria|Cancelado|Tiempo agotado|Omitido',
'pt': 'Publicado|Aprovação de segurança pendente|Falha no fluxo|Aprovação por confirmar|Sucesso|Em curso|Sem execuções|Indisponível|Ação necessária|Cancelado|Tempo esgotado|Ignorado',
'it': 'Pubblicato|In attesa di approvazione di sicurezza|Flusso non riuscito|Approvazione non confermata|Riuscito|In corso|Nessuna esecuzione|Non disponibile|Azione richiesta|Annullato|Tempo scaduto|Saltato',
'gr': 'Δημοσιευμένο|Εκκρεμεί έγκριση ασφαλείας|Αποτυχία ροής|Άγνωστη κατάσταση έγκρισης|Επιτυχία|Σε εξέλιξη|Καμία εκτέλεση|Μη διαθέσιμο|Απαιτείται ενέργεια|Ακυρώθηκε|Λήξη χρόνου|Παραλείφθηκε',
'pl': 'Opublikowano|Oczekiwanie na zgodę zabezpieczeń|Błąd przepływu|Nieznany stan zatwierdzenia|Sukces|W toku|Brak uruchomień|Niedostępne|Wymagane działanie|Anulowano|Limit czasu|Pominięto',
'tr': 'Yayımlanan|Güvenlik onayı bekleniyor|İş akışı başarısız|Onay durumu bilinmiyor|Başarılı|Devam ediyor|Çalıştırma yok|Kullanılamıyor|İşlem gerekli|İptal edildi|Süre doldu|Atlandı',
}
PATCH='oscam-emu-patch'
MIRROR='oscam-git'
TARGETS=((802,'oscam-emu-new','oscam-emu.patch'),(803,'oscam-emu-803','oscam-emu-803.patch'))
ERRORS=(ActionsError,OSError,ValueError,TypeError,KeyError,AttributeError,RuntimeError)

def read(repo,path):
    if repo not in (PATCH,MIRROR,TARGETS[0][1],TARGETS[1][1]) or not re.fullmatch(
            r'git/ref/heads/master|contents/(?:globals\.h|oscam-emu(?:-803)?\.patch)\?ref=[a-f0-9]{40}|git/blobs/[a-f0-9]{40}|actions/runs/[1-9][0-9]*/pending_deployments',path):
        raise ValueError('endpoint')
    url=f'{API}/repos/speedy005/{repo}/{path}'
    req=Request(url,headers={'Accept':'application/vnd.github+json','X-GitHub-Api-Version':API_VERSION,
                             'User-Agent':'OSCam-Public-Status'},method='GET')
    with build_opener(_NoRedirect()).open(req,timeout=6) as reply:
        raw=reply.read(MAX_RESPONSE+1)
        if reply.getcode()!=200 or len(raw)>MAX_RESPONSE:
            raise ValueError('response')
    return json.loads(raw)

def head(repo):
    ref=read(repo,'git/ref/heads/master')
    sha=ref['object']['sha']
    if ref['ref']!='refs/heads/master' or ref['object']['type']!='commit' or not re.fullmatch('[a-f0-9]{40}',sha):
        raise ValueError('ref')
    return sha

def blob(repo,name,commit):
    row=read(repo,'contents/'+name+'?ref='+commit)
    sha=row['sha']
    if row['path']!=name or row['type']!='file' or not re.fullmatch('[a-f0-9]{40}',sha):
        raise ValueError('file')
    if row.get('encoding')!='base64':
        row=read(repo,'git/blobs/'+sha)
    if row['encoding']!='base64' or row['sha']!=sha:
        raise ValueError('encoding')
    data=base64.b64decode(''.join(row['content'].split()),validate=True)
    if hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()!=sha:
        raise ValueError('blob')
    return data

def current():
    from oscam_revision import revision_at
    commit=head(MIRROR)
    header=blob(MIRROR,'globals.h',commit).decode('utf-8-sig')
    return 'r'+revision_at(lambda *_:header,commit,sync=True)

def published(name,emu,commit):
    data=blob(PATCH,name,commit)
    v,variant=published_patch_version(data)
    if variant!=emu or b'\ndiff --git ' not in data or not re.fullmatch('[0-9]{1,10}',v.split('-')[1]):
        raise ValueError('patch')
    return 'r'+v.split('-')[1]

def state(run,repo):
    if run is None:
        return 6
    if run.status=='completed':
        return {'failure':2,'startup_failure':2,'success':4,'action_required':8,
                'cancelled':9,'timed_out':10,'skipped':11}.get(run.conclusion,7)
    if run.status in ('waiting','pending','requested'):
        pending=read(repo,f'actions/runs/{run.id}/pending_deployments')
        if isinstance(pending,list) and any(
                isinstance(p,dict) and isinstance(p.get('reviewers'),list)
                and any(isinstance(r,dict) and r.get('type') in ('User','Team')
                        and isinstance(r.get('reviewer'),dict) and r['reviewer'].get('id')
                        for r in p['reviewers']) for p in pending):
            return 1
        return 3
    return 5 if run.status in ('queued','in_progress') else 7

def report(language,primary):
    words=TEXT.get('gr' if language=='el' else language,TEXT['en']).split('|')
    def safe(task,default):
        try:return task()
        except ERRORS:return default
    def workflow(repo,service):
        run=service.latest_run('create-patch.yml','master')
        return run,safe(lambda:state(run,repo),3)
    with ThreadPoolExecutor(max_workers=3) as pool:
        mirror=pool.submit(safe,current,'?')
        release=pool.submit(safe,lambda:head(PATCH),None)
        runs=[pool.submit(safe,lambda repo=repo,service=service:workflow(repo,service),(None,7))
              for (_,repo,_),service in zip(TARGETS,(primary,PublicGitHubActionsService('speedy005/oscam-emu-803',timeout=6)))]
        commit=release.result()
        patches=[pool.submit(safe,lambda n=n,v=v:published(n,v,commit) if commit else '?','?')
                 for v,_,n in TARGETS]
        lines=['OSCam (speedy005/oscam-git) · '+mirror.result()]
        url=primary.web_url
        for (v,_,_),patch,job in zip(TARGETS,patches,runs):
            run,status=job.result()
            if run and v==802:url=run.url
            label=f'#{run.id} · ' if run else ''
            lines.append(f'EMU {v} · {words[0]}: {patch.result()} · {label}{words[status]}')
        return '\n'.join(lines),url
