"""Static init.d service selection and read-only risk checks. Never send process signals."""
from dataclasses import dataclass
from pathlib import PurePosixPath as Path
import hashlib
import re
import stat
import time

import cam_access as cam
from cam_inventory import resolve, process_configs


@dataclass(frozen=True)
class Service:
    binary: str
    restart: bool
    by_name: bool
    config: str = ''
    pidfile: str = ''
    cleanup: str = ''


# Fingerprint of the reviewed shell logic shared by the five reference scripts.
# Only comment headers, display version and the verified CAM suffix may differ.
_REFERENCE = 'b688461e32f703cd05d2726ba8e49091664906fb7bc3a28b6d6be5589c944971'


def identify(script, raw):
    """Match complete known semantics, never just a killall substring."""
    if not raw.startswith(b'#!/bin/sh\n') or b'\0' in raw or len(raw)>131072:
        return None
    name=Path(script).name.removeprefix('softcam.')
    if cam.CAM.fullmatch(name):
        body=re.sub(rb'(?m)^#(?![!])[^\n]*\n',b'',raw)
        body=re.sub(rb'(?m)^CAMNAME="[a-zA-Z0-9._ -]+"$',b'CAMNAME=""',body)
        marker=b'filepath="/etc/tuxbox/config/$CAM/'+name.encode()+b'"'
        if marker in body and hashlib.sha256(body.replace(marker,b'filepath=""')).hexdigest()==_REFERENCE:
            folder='/etc/tuxbox/config/'+name
            return Service('/usr/bin/'+name,True,True,folder,'/var/tmp/'+name+'.pid',folder+'/'+name)

    # Also accept simple image-independent scripts with a literal executable,
    # an exact stop target and an optional stop/start restart branch.
    match=re.fullmatch(
        rb'#!/bin/sh\n\s*case\s+"\$1"\s+in\s+'
        rb'start\)\s*(?:exec\s+)?(?P<exe>/[A-Za-z0-9_./+-]+)\s*;;\s*'
        rb'stop\)\s*(?:/bin/|/usr/bin/)?killall\s+(?P<name>[A-Za-z0-9_.-]+)\s*;;\s*'
        rb'(?P<restart>restart\)\s*"\$0"\s+stop\s*(?:;|\n)\s*"\$0"\s+start\s*;;\s*)?'
        rb'esac\s*',raw)
    if match:
        binary=match['exe'].decode()
        if cam.binary_path(binary) and Path(binary).name==match['name'].decode():
            return Service(binary,bool(match['restart']),True)
    return None


def _snapshot(fs, spec):
    """Bind the confirmation to one tree, including PID reuse and name collisions."""
    name=Path(spec.binary).name
    # One SFTP scan supplies both the process tree and name collision check.
    pids=[pid for pid in fs.listdir('/proc') if re.fullmatch('[1-9][0-9]{0,8}',pid)]
    cam.check('1' in pids and len(pids)<=4096,'state_unknown')
    rows=[]
    for pid in pids:
        base='/proc/'+pid+'/'
        try:
            with fs.open(base+'stat','rb') as f:
                data=f.read(4096)
            head,sep,tail=data.rpartition(b') ')
            fields=tail.split()
            cam.check(sep and len(fields)>=20 and head.startswith(pid.encode()+b' ('),'state_unknown')
            comm=head.split(b'(',1)[1]
            named=comm in (name.encode(),name.encode()[:15])
            try:
                exe=fs.readlink(base+'exe')
            except FileNotFoundError:
                cam.check(not named and pid!='1','state_unknown')
                continue
            if named or Path(exe).name==name or exe==spec.binary+' (deleted)':
                cam.check(exe==spec.binary and named,'native_conflict')
                if spec.config:
                    with fs.open(base+'cmdline','rb') as f:
                        cam.check(set(process_configs(f))=={spec.config},'native_conflict')
                rows.append((pid,fields[1].decode(),fields[19]))
        except FileNotFoundError:
            cam.check(pid!='1','state_unknown')
    ids={row[0] for row in rows}
    roots=[pid for pid,parent,_ in rows if parent not in ids]
    cam.check(not rows or (len(roots)==1 and '1' not in ids),'native_conflict')
    root=roots[0] if roots else None
    parents={pid:parent for pid,parent,_ in rows}
    for pid in ids:
        seen=set()
        while pid!=root:
            cam.check(pid in parents and pid not in seen,'native_conflict')
            seen.add(pid)
            pid=parents[pid]
    selected=None
    if spec.pidfile:
        # Resolve the directory, including /var/tmp -> /var/volatile/tmp.
        path=Path(spec.pidfile)
        actual=str(Path(resolve(fs,str(path.parent)))/path.name)
        try:
            attr=fs.lstat(actual)
        except FileNotFoundError:
            cam.check(not rows,'native_conflict')
        else:
            cam.check(stat.S_ISREG(attr.st_mode) and attr.st_uid==0 and not attr.st_mode&0o022,'native_conflict')
            with fs.open(actual,'rb') as f:
                value=f.read(32)
            cam.check(re.fullmatch(rb'[1-9][0-9]{0,8}\n?',value),'native_conflict')
            selected=value.strip().decode()
            cam.check(selected in ids and selected!='1','native_conflict')
    if spec.cleanup:
        try:
            fs.lstat(spec.cleanup)
        except FileNotFoundError:
            pass
        else:
            raise cam.CamError('native_cleanup')
    return root,tuple(sorted(rows)),selected


def execute(client,fs,profile,action,script,raw,spec,confirm,home=None):
    cam.check(spec.binary==profile.binary and script!=profile.binary,'cam_scope')
    cam.check(confirm is not None,'cam_scope')
    import cam_trust
    binding=cam_trust.inspect(client,fs,profile,script,raw)
    if spec.config:
        cam.check(not profile.directory or resolve(fs,profile.directory)==resolve(fs,spec.config),'native_conflict')
    before=_snapshot(fs,spec)
    if action=='start' and before[0]:return 'running'
    if action=='stop' and not before[0]:return 'stopped'
    if action=='restart':
        cam.check(before[0],'state_unknown')
        cam.check(spec.restart,'cam_scope')
    save=cam_trust.review(home,profile,binding,confirm,spec,before)
    cam.check(cam_trust.inspect(client,fs,profile,script,raw)==binding,'native_conflict')
    cam.check(cam.read_script(fs,script)==raw,'native_conflict')
    cam.check(_snapshot(fs,spec)==before,'native_conflict')
    if save:
        cam.core.atomic(cam_trust.record(home,profile),binding[0])
    code,_=cam.run_fixed(client,script+' '+action)
    cam.check(code==0,'service_error')
    # A number of image scripts exit 0 even after failure. Verify independently.
    for _ in range(12):
        try:
            after=_snapshot(fs,spec)
            if action=='stop' and not after[0]:return 'stopped'
            if action!='stop' and after[0]:
                if action=='start' or not { (r[0],r[2]) for r in before[1] }.intersection(
                        (r[0],r[2]) for r in after[1]):
                    return 'running'
        except cam.CamError as exc:
            if str(exc)=='native_cleanup':raise cam.CamError('state_unknown') from None
            if str(exc) not in ('native_conflict','state_unknown'):raise
        time.sleep(.35)
    raise cam.CamError('state_unknown')
