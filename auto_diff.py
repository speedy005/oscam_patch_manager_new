"""Local patch export. Work only with a disposable Git directory and index."""
from dataclasses import dataclass
from hashlib import sha256
import os
from pathlib import Path
import re
import subprocess
import tempfile
from git_compat import PATCH_DIFF, select_git
from paths import checked_patch_path

MAX=8*1024*1024
PRIVATE=re.compile(r'(?i)(?:^|/)(?:\.|planung|sicherungen|freigabe|pruefnachweise|cam-verwaltung|portable|backup|oscam\.(?:conf|server|user)|ncam\.|id_rsa|id_ed25519|config\.json)|(?:password|credential|secret|token|keyring)|\.(?:log|pem|crt|key|p12|enc|ini|env|bak|sqlite|zip)$')
SECRET=re.compile(rb'(?i)(?:password|passwd|passphrase|api[_-]?key|secret|token|authorization|access[_-]?key|pwd|pass|user)\s*[:=]|BEGIN [A-Z ]*PRIVATE KEY|://[^\s/]+@|gh[pousr]_[a-z0-9]{20,}|github_pat_|(?:\d{1,3}\.){3}\d{1,3}')


class Problem(ValueError):
    pass


@dataclass(frozen=True)
class Preview:
    folder: Path
    mode: int
    extra: tuple
    head: str
    index: str
    data: bytes


def require(ok, reason='reject343'):
    if not ok:
        raise Problem(reason)


def safe(root,name):
    require(name and not PRIVATE.search(name) and not any(ord(ch)<32 for ch in name))
    require('\\' not in name and ':' not in name and all(x not in ('','.','..') for x in name.split('/')))
    path=checked_patch_path(root/name)
    if path.exists():
        require(path.stat().st_size<=MAX)


def preview(folder,mode,extra=()):
    root=Path(folder)
    require(root.is_absolute() and root.is_dir() and root.resolve()==root and mode in (0,1,2))
    git=root/'.git'
    index=checked_patch_path(git/'index')
    require(index.is_file() and index.stat().st_size<=MAX)
    require(not (git/'index.lock').exists() and (git/'objects').is_dir())
    checked_patch_path(git/'objects'/'probe')
    if (git/'objects'/'info').exists():
        checked_patch_path(git/'objects'/'info'/'alternates')
    require(not (git/'objects'/'info'/'alternates').exists())
    require(os.pathsep not in str(git))
    binary,_=select_git()
    require(binary is not None,'git343')
    env={k:v for k,v in os.environ.items() if not k.upper().startswith('GIT_')}
    env.update(GIT_OPTIONAL_LOCKS='0',GIT_TERMINAL_PROMPT='0',GIT_CONFIG_GLOBAL=os.devnull,
               GIT_CONFIG_NOSYSTEM='1',GIT_NO_REPLACE_OBJECTS='1',GIT_NO_LAZY_FETCH='1',LC_ALL='C')
    def run(*args, payload=b'',codes=(0,)):
        result=subprocess.run([binary.path,'-c','core.hooksPath='+os.devnull,'-c','core.fsmonitor=false',
                               '-c','core.quotePath=false','-c','core.autocrlf=false',*args],
                              cwd=root,env=env,input=payload,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,
                              timeout=15,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        require(result.returncode in codes,'git343')
        require(len(result.stdout)<=MAX)
        return result.stdout
    def revision():
        return run('--git-dir='+str(git),'rev-parse','--verify','HEAD^{commit}').decode('ascii').strip()
    head=revision()
    require(re.fullmatch('[a-f0-9]{40}|[a-f0-9]{64}',head),'git343')
    raw=index.read_bytes()
    with tempfile.TemporaryDirectory(prefix='opm-review-') as tmp:
        isolated=Path(tmp)/'git'
        run('init','--bare','--quiet','--template=','--object-format='+('sha1' if len(head)==40 else 'sha256'),str(isolated))
        env.update(GIT_DIR=str(isolated),GIT_WORK_TREE=str(root),
                   GIT_ALTERNATE_OBJECT_DIRECTORIES=str(git/'objects'))
        (isolated/'index').write_bytes(raw)
        require(not run('ls-files','-u','-z'),'git343')
        refs=((),('--cached',head),(head,))[mode]
        names=run('diff','--no-ext-diff','--no-textconv','--no-renames','--name-only','-z',*refs,'--').decode().split('\0')[:-1]
        require(len(names)+len(extra)<=200)
        for name in names:
            safe(root,name)
        data=run(*PATCH_DIFF,*refs,'--')
        if extra:
            require(mode!=1)
            others=set(run('ls-files','--others','--exclude-standard','-z').decode().split('\0'))
            for name in sorted(extra):
                safe(root,name)
                require(name in others and name not in names)
                data+=run('diff','--no-index','--no-ext-diff','--no-textconv','--binary','--full-index','--',
                          os.devnull,name,codes=(1,))
                require(len(data)<=MAX)
        require(data,'empty343')
        require(not SECRET.search(data) and b'GIT binary patch' not in data and b'Binary files ' not in data)
        require(not re.search(rb'(?m)^(?:old mode|new mode|new file mode|deleted file mode|index [^ ]+) (?:120000|160000)',data))
        require(all(c.isprintable() or c in '\n\r\t' for c in data.decode('utf8')))
        if mode!=0:
            run('read-tree',head)
        run('apply','--cached','--check','--whitespace=nowarn','-',payload=data)
        del env['GIT_DIR'],env['GIT_WORK_TREE'],env['GIT_ALTERNATE_OBJECT_DIRECTORIES']
        require(index.read_bytes()==raw and revision()==head,'conflict')
        return Preview(root,mode,tuple(extra),head,sha256(raw).hexdigest(),data)


def save(review,path):
    path=checked_patch_path(Path(path))
    require(path.suffix.lower()=='.patch' and path.name.lower()!='oscam-emu.patch', 'save_error')
    require(not any(part.lower()=='.git' for part in path.parts))
    require(preview(review.folder,review.mode,review.extra)==review,'conflict')
    with path.open('xb') as f:
        f.write(review.data)
        f.flush()
        os.fsync(f.fileno())
    require(sha256(path.read_bytes()).digest()==sha256(review.data).digest(),'save_error')
