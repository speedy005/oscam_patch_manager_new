"""Read-only CAM checks. Findings never contain arbitrary receiver text."""
import re
from typing import NamedTuple

FILES = ('oscam.conf', 'oscam.server', 'oscam.user')
SECTIONS = {'global','webif','monitor','newcamd','camd35','cs378x','cccam','reader',
            'account','dvbapi','cache','anticasc','lcd','gbox','serial','radegast','camd33'}


class Finding(NamedTuple):
    file: str
    line: int
    context: str
    reason: str
    error: bool

    def render(self, labels):
        return f"{'✗' if self.error else '⚠'} {self.file}:{self.line} {self.context} · {labels[self.reason]}"


def inspect_config(name, raw):
    if name not in FILES:
        return [Finding('—', 0, '', 'unknown343', False)]
    if not raw or len(raw)>1048576 or b'\0' in raw:
        return [Finding(name, 1, '', 'encoding343', True)]
    try:
        lines = raw.decode('utf-8-sig').splitlines()
    except UnicodeDecodeError as exc:
        return [Finding(name, raw.count(b'\n',0,exc.start)+1, '', 'encoding343', True)]
    result, sections, labels, bindings = [], [], set(), set()
    def note(i, reason, field='', error=False):
        result.append(Finding(name, i, field, reason+'343', error))
    for i, line in enumerate(lines, 1):
        line=line.strip()
        if not line or line.startswith(('#',';')):
            continue
        if line.startswith('['):
            m=re.fullmatch(r'\[([a-zA-Z0-9_-]+)\]\s*(?:[#;].*)?',line)
            if not m:
                note(i,'syntax',error=True)
                continue
            section=m[1].lower()
            sections.append((section,i,{}))
            if section not in SECTIONS:
                note(i,'unknown')
            continue
        key, sep, value=line.partition('=')
        key=key.strip().lower()
        if not sections or not sep or not re.fullmatch(r'[\w.-]+',key):
            note(i,'syntax')
            continue
        section, _, fields=sections[-1]
        if key in ('label','port','httpport','serverip','protocol','user'):
            if key in fields:
                note(i,'repeat',key)
            fields[key]=(i,re.split(r'\s+#',value,1)[0].strip())
    if not sections:
        note(1,'syntax',error=True)
    expected={'oscam.server':'reader','oscam.user':'account'}.get(name)
    if expected and not any(section==expected for section,_,_ in sections):
        note(1,'syntax','['+expected+']')
    if len(sections)>4096:
        return [Finding(name,0,'','encoding343',True)]
    for section, start, fields in sections:
        if section=='reader':
            i,label=fields.get('label',(start,''))
            if not label or label.casefold() in labels:
                note(i,'label','[reader] label',not label)
            labels.add(label.casefold())
            if not fields.get('protocol',(0,''))[1]:
                note(start,'syntax','[reader] protocol')
        if section=='account' and not fields.get('user',(0,''))[1]:
            note(start,'syntax','[account] user')
        for field in ('port','httpport'):
            if field not in fields:
                continue
            i, raw_value=fields[field]
            if section not in SECTIONS:
                continue
            context=f'[{section}] {field}'
            entries=raw_value.split(';') if '@' in raw_value else re.split('[,;]',raw_value)
            for entry in entries:
                port=entry.split('@',1)[0].strip()
                if not port:
                    note(i,'port',context,True)
                elif not re.fullmatch(r'\+?[0-9]+',port):
                    note(i,'unknown',context)
                elif len(port)>6 or int(port)>65535:
                    note(i,'port',context,True)
                elif int(port):
                    binding=(section,field,fields.get('serverip',(0,''))[1],int(port))
                    if binding in bindings:
                        note(i,'repeat',context)
                    bindings.add(binding)
                if '@' in entry:
                    note(i,'unknown',context)
    return result[:100] if len(result)<=100 else result[:99]+[Finding(name,0,'','unknown343',any(x.error for x in result))]


def audit(files):
    return [issue for n in FILES for issue in
            (inspect_config(n,files[n]) if n in files else [Finding(n,0,'','missing343',False)])]


def local_files(folder):
    from paths import checked_patch_path
    from receiver_tools import bounded
    return {n:bounded(checked_patch_path(folder/n),1048576) for n in FILES
            if (folder/n).exists() or (folder/n).is_symlink()}


def diagnose(client,fs,p,t):
    from cam_access import service_state, binary_status, list_configs, transfer
    from cam_store import detect
    from cam_rollout import read_remote, elf, LIMITS
    lines=[]
    def record(label,probe):
        try:
            value=probe()
        except Exception:
            value=t['cam_file'] if label==t['binary'] else t['unknown343']
        lines.append(label+' · '+value)
    record('Multiboot',lambda:str(detect(client)))
    record(t['service'],lambda:t[service_state(client,fs,p)])
    record('/proc',lambda:t[binary_status(fs,p.binary)])
    def script():
        from cam_native import identify
        from cam_access import script_path
        if p.manager!='init.d':
            return t['unknown343']
        path=script_path(p.service)
        _,raw=read_remote(fs,path,LIMITS['script'])
        spec=identify(path,raw)
        return '✓' if spec and spec.binary==p.binary else t['roll_script']
    record(t['roll_startup'],script)
    def binary():
        meta,data=read_remote(fs,p.binary,LIMITS['cam'])
        abi,libs=elf(data)
        from cam_access import run_fixed
        machines={'x86_64':62,'i686':3,'aarch64':183,'armv7l':40,'armv6l':40,
                  'mips':8,'mipsel':8,'mips64':8,'sh4':42,'riscv64':243}
        arch=t['unknown343']
        try:
            rc,name=run_fixed(client,'uname -m')
            if rc==0 and name.strip() in machines:
                expected=machines[name.strip()]
                if abi[2]==expected:
                    arch='✓'
                elif (expected,abi[2]) not in ((62,3),(183,40)):
                    arch=t['roll_elf']
        except Exception:
            pass
        required={lib for k,lib in libs if k==1}
        detail=f"ELF{abi[0]} · e_machine={abi[2]} · {meta['mode']:04o} · {arch}"
        if len(required)>64:
            return detail+' · '+t['unknown343']
        found=0
        for lib in sorted(required):
            if not re.fullmatch(rb'lib[A-Za-z0-9_+.-]{1,90}\.so(?:\.[A-Za-z0-9.-]+)?',lib):
                continue
            for folder in ('/lib','/usr/lib','/lib64','/usr/lib64'):
                try:
                    import stat
                    if stat.S_ISREG(fs.lstat(folder+'/'+lib.decode('ascii')).st_mode):
                        found+=1
                        break
                except OSError:
                    pass
        return detail+f" · DT_NEEDED {found}/{len(required)}"+(' · '+t['unknown343'] if required else '')
    record(t['binary'],binary)
    record(t['audit'],lambda:str(len(list_configs(transfer.SFTPFiles(fs),p))))
    return '\n'.join(lines)


def remote(home,p,password,action,t):
    import cam_access as cam
    with cam.FileLock(home/'cam.lock',timeout=0), cam.ssh_session(p,password) as client, cam.service_files(client) as fs:
        if action=='doctor':
            return diagnose(client,fs,p,t)
        files=cam.transfer.SFTPFiles(fs)
        names=cam.list_configs(files,p)
        return audit({n:cam.read_config(files,p.path(n)) for n in names if n in FILES})
